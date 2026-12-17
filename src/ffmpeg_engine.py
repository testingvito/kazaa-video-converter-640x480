"""Motor de conversión por lotes basado en FFmpeg."""

import os
import subprocess
import threading
from typing import Callable, List, Optional

from src.binary_manager import BinaryManager
from src.config import AppConfig
from src.models import ConversionJob


LogCallback = Callable[[str], None]
StatusCallback = Callable[[str, Optional[float]], None]
ActionCallback = Callable[[], None]


class FFmpegEngine:
    """Ejecuta FFmpeg y comunica progreso y errores mediante callbacks."""

    def __init__(self, binary_manager: BinaryManager) -> None:
        self.binary_manager = binary_manager
        self._cancel_event = threading.Event()
        self._process_lock = threading.Lock()
        self._current_process: Optional[subprocess.Popen] = None

    def reset_cancellation(self) -> None:
        """Prepara el motor para una nueva cola."""
        self._cancel_event.clear()

    def cancel(self) -> None:
        """Solicita cancelar y termina el proceso activo, si existe."""
        self._cancel_event.set()
        with self._process_lock:
            process = self._current_process
            if process is not None and process.poll() is None:
                try:
                    process.terminate()
                except OSError:
                    pass

    def get_video_duration(self, filepath: str) -> Optional[float]:
        """Obtiene la duración del archivo con ffprobe."""
        command = [
            self.binary_manager.resolve("ffprobe.exe"),
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            filepath,
        ]
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=True,
                creationflags=BinaryManager.CREATE_NO_WINDOW,
            )
            return float(result.stdout.strip())
        except (OSError, subprocess.SubprocessError, ValueError):
            return None

    @staticmethod
    def build_video_filter(aspect_mode: str) -> str:
        """Crea el filtro 640x480 con píxel cuadrado."""
        width, height = AppConfig.RESOLUTION
        if aspect_mode == "letterbox":
            return (
                f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,"
                "setsar=1"
            )
        return (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},"
            "setsar=1"
        )

    def _build_command(
        self, job: ConversionJob, filepath: str, output_path: str
    ) -> List[str]:
        """Construye los argumentos de FFmpeg para un video."""
        return [
            self.binary_manager.resolve("ffmpeg.exe"),
            "-y",
            "-i",
            filepath,
            "-vf",
            self.build_video_filter(job.aspect_mode),
            "-aspect",
            AppConfig.ASPECT_RATIO,
            "-pix_fmt",
            "yuv420p",
            "-c:v",
            "mpeg1video",
            "-b:v",
            job.video_bitrate,
            "-r",
            AppConfig.FRAME_RATE,
            "-c:a",
            "mp2",
            "-b:a",
            job.audio_bitrate,
            "-ar",
            AppConfig.AUDIO_SAMPLE_RATE,
            "-f",
            "mpeg",
            output_path,
        ]

    def _start_process(self, command: List[str]) -> Optional[subprocess.Popen]:
        """Inicia el proceso de forma sincronizada con la cancelación."""
        with self._process_lock:
            if self._cancel_event.is_set():
                return None
            process = subprocess.Popen(
                command,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=BinaryManager.CREATE_NO_WINDOW,
            )
            self._current_process = process
            return process

    def _release_process(self, process: subprocess.Popen) -> None:
        """Desasocia del motor el proceso que terminó."""
        with self._process_lock:
            if self._current_process is process:
                self._current_process = None

    def run_batch(
        self,
        job: ConversionJob,
        on_log: LogCallback,
        on_status: StatusCallback,
        on_missing_binary: ActionCallback,
    ) -> bool:
        """Convierte todos los archivos y devuelve si la cola fue cancelada."""
        total = len(job.files)
        for index, filepath in enumerate(job.files, start=1):
            if self._cancel_event.is_set():
                break

            filename = os.path.basename(filepath)
            name_without_extension = os.path.splitext(filename)[0]
            target_dir = job.output_dir or os.path.dirname(filepath)
            os.makedirs(target_dir, exist_ok=True)
            output_path = os.path.join(
                target_dir, f"{name_without_extension}_640x480.mpg"
            )

            on_status(
                f"Procesando ({index}/{total}): {filename}",
                ((index - 1) / total) * 100,
            )
            on_log(f"--- [{index}/{total}] Iniciando: {filename}")
            duration = self.get_video_duration(filepath)
            command = self._build_command(job, filepath, output_path)
            process: Optional[subprocess.Popen] = None
            process_finished = False

            try:
                process = self._start_process(command)
                if process is None:
                    break

                if process.stderr is not None:
                    for line in process.stderr:
                        if self._cancel_event.is_set():
                            break
                        match = AppConfig.PROGRESS_PATTERN.search(line)
                        if match and duration and duration > 0:
                            hours, minutes, seconds = map(float, match.groups())
                            elapsed = hours * 3600 + minutes * 60 + seconds
                            file_progress = min(elapsed / duration, 1.0)
                            overall_progress = (
                                (index - 1 + file_progress) / total
                            ) * 100
                            on_status(
                                f"Convirtiendo ({index}/{total}): {filename} "
                                f"({int(file_progress * 100)}%)",
                                overall_progress,
                            )

                return_code = process.wait()
                process_finished = True
                if self._cancel_event.is_set():
                    on_log("[!] Proceso detenido.")
                    break
                if return_code == 0:
                    on_log(f"[OK] Guardado (640x480 4:3): {output_path}")
                else:
                    on_log(f"[ERROR] Falló la conversión de: {filename}")
            except FileNotFoundError:
                on_log(
                    "[ERROR] No se encontró 'ffmpeg.exe' o 'ffprobe.exe' en la "
                    "carpeta core/ ni en el PATH."
                )
                on_missing_binary()
                break
            except (OSError, subprocess.SubprocessError, ValueError) as error:
                on_log(f"[ERROR] {error}")
            finally:
                if process is not None:
                    if not process_finished and process.poll() is None:
                        try:
                            process.terminate()
                        except OSError:
                            pass
                        process.wait()
                    self._release_process(process)

        return self._cancel_event.is_set()
