"""Interfaz Tkinter para configurar y ejecutar conversiones."""

import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from typing import List, Optional

from src.binary_manager import BinaryManager
from src.config import AppConfig
from src.credits_dialog import CreditsDialog
from src.ffmpeg_engine import FFmpegEngine
from src.models import ConversionJob


class KazaaConverterGUI:
    """Gestiona la interfaz y conecta los controles con FFmpegEngine."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(AppConfig.TITLE)
        self.root.geometry(AppConfig.WINDOW_SIZE)
        self.root.minsize(*AppConfig.MIN_WINDOW_SIZE)

        self.engine = FFmpegEngine(BinaryManager())
        self.is_converting = False
        self.input_mode: tk.StringVar = tk.StringVar(value="file")
        self.input_path: tk.StringVar = tk.StringVar()
        self.output_dir: tk.StringVar = tk.StringVar()
        self.aspect_mode: tk.StringVar = tk.StringVar(value="letterbox")
        self.video_bitrate: tk.StringVar = tk.StringVar(value="1500k")
        self.audio_bitrate: tk.StringVar = tk.StringVar(value="128k")
        self.status_label: Optional[ttk.Label] = None
        self.progress_bar: Optional[ttk.Progressbar] = None
        self.log_text: Optional[scrolledtext.ScrolledText] = None
        self.btn_convert: Optional[ttk.Button] = None
        self.btn_cancel: Optional[ttk.Button] = None

        self.create_widgets()

    def create_widgets(self) -> None:
        """Construye la ventana principal."""
        padding = {"padx": 12, "pady": 6}
        frame_input = ttk.LabelFrame(self.root, text="1. Origen (MP4)", padding=10)
        frame_input.pack(fill="x", **padding)

        mode_row = ttk.Frame(frame_input)
        mode_row.pack(fill="x", pady=(0, 6))
        ttk.Radiobutton(
            mode_row,
            text="Archivo individual",
            variable=self.input_mode,
            value="file",
        ).pack(side="left", padx=(0, 15))
        ttk.Radiobutton(
            mode_row,
            text="Carpeta completa (lote)",
            variable=self.input_mode,
            value="folder",
        ).pack(side="left")

        path_row = ttk.Frame(frame_input)
        path_row.pack(fill="x")
        ttk.Entry(path_row, textvariable=self.input_path).pack(
            side="left", fill="x", expand=True, padx=(0, 8)
        )
        ttk.Button(path_row, text="Examinar...", command=self.browse_input).pack(
            side="right"
        )

        frame_output = ttk.LabelFrame(
            self.root, text="2. Carpeta de destino (opcional)", padding=10
        )
        frame_output.pack(fill="x", **padding)
        output_row = ttk.Frame(frame_output)
        output_row.pack(fill="x")
        ttk.Entry(output_row, textvariable=self.output_dir).pack(
            side="left", fill="x", expand=True, padx=(0, 8)
        )
        ttk.Button(
            output_row, text="Seleccionar...", command=self.browse_output
        ).pack(side="right")
        ttk.Label(
            frame_output,
            text="Si lo dejas vacío, se guardará en la misma carpeta del video original.",
            foreground="gray",
        ).pack(anchor="w", pady=(4, 0))

        frame_options = ttk.LabelFrame(
            self.root,
            text="3. Parámetros MPG estrictos 640x480 (4:3, SAR 1:1)",
            padding=10,
        )
        frame_options.pack(fill="x", **padding)
        ttk.Label(frame_options, text="Ajuste 4:3:").grid(
            row=0, column=0, sticky="w", padx=(0, 6)
        )
        ttk.Combobox(
            frame_options,
            textvariable=self.aspect_mode,
            values=AppConfig.ASPECT_MODES,
            state="readonly",
            width=12,
        ).grid(row=0, column=1, sticky="w", padx=(0, 20))
        ttk.Label(frame_options, text="Bitrate video:").grid(
            row=0, column=2, sticky="w", padx=(0, 6)
        )
        ttk.Combobox(
            frame_options,
            textvariable=self.video_bitrate,
            values=AppConfig.VIDEO_BITRATES,
            state="readonly",
            width=10,
        ).grid(row=0, column=3, sticky="w", padx=(0, 20))
        ttk.Label(frame_options, text="Audio MP2:").grid(
            row=0, column=4, sticky="w", padx=(0, 6)
        )
        ttk.Combobox(
            frame_options,
            textvariable=self.audio_bitrate,
            values=AppConfig.AUDIO_BITRATES,
            state="readonly",
            width=10,
        ).grid(row=0, column=5, sticky="w")

        frame_progress = ttk.LabelFrame(self.root, text="4. Progreso", padding=10)
        frame_progress.pack(fill="both", expand=True, **padding)
        self.status_label = ttk.Label(frame_progress, text="Listo para convertir.")
        self.status_label.pack(anchor="w")
        self.progress_bar = ttk.Progressbar(
            frame_progress, mode="determinate", maximum=100
        )
        self.progress_bar.pack(fill="x", pady=(6, 8))
        self.log_text = scrolledtext.ScrolledText(
            frame_progress, height=9, state="disabled", font=("Consolas", 9)
        )
        self.log_text.pack(fill="both", expand=True)

        button_row = ttk.Frame(self.root)
        button_row.pack(fill="x", padx=12, pady=(0, 12))
        self.btn_convert = ttk.Button(
            button_row,
            text="Convertir a MPG 640x480",
            command=self.start_conversion,
        )
        self.btn_convert.pack(side="left", padx=(0, 8))
        self.btn_cancel = ttk.Button(
            button_row,
            text="Cancelar",
            command=self.cancel_conversion,
            state="disabled",
        )
        self.btn_cancel.pack(side="left")
        ttk.Button(
            button_row, text="Créditos", command=self.show_credits, width=10
        ).pack(side="right")

    def show_credits(self) -> None:
        """Abre la ventana modal de créditos."""
        CreditsDialog(self.root)

    def log(self, message: str) -> None:
        """Encola una línea del log para actualizar Tkinter en su hilo."""
        self.root.after(0, self._append_log, message)

    def _append_log(self, message: str) -> None:
        """Añade una línea al registro visible."""
        if self.log_text is None:
            return
        self.log_text.config(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def set_status(self, text: str, progress: Optional[float] = None) -> None:
        """Actualiza el texto y el progreso en el hilo de Tk."""
        def update() -> None:
            if self.status_label is not None:
                self.status_label.config(text=text)
            if progress is not None and self.progress_bar is not None:
                self.progress_bar["value"] = progress

        self.root.after(0, update)

    def browse_input(self) -> None:
        """Selecciona un MP4 o una carpeta de entrada."""
        if self.input_mode.get() == "file":
            path = filedialog.askopenfilename(
                title="Seleccionar video MP4",
                filetypes=[
                    ("Videos MP4", "*.mp4 *.MP4"),
                    ("Todos los archivos", "*.*"),
                ],
            )
        else:
            path = filedialog.askdirectory(
                title="Seleccionar carpeta con videos MP4"
            )
        if path:
            self.input_path.set(path)

    def browse_output(self) -> None:
        """Selecciona la carpeta de destino."""
        path = filedialog.askdirectory(title="Seleccionar carpeta de destino")
        if path:
            self.output_dir.set(path)

    def _collect_files(self, source: str) -> List[str]:
        """Devuelve los MP4 seleccionados para la conversión."""
        if self.input_mode.get() == "file":
            return [source]
        return [
            os.path.join(source, filename)
            for filename in sorted(os.listdir(source))
            if filename.lower().endswith(".mp4")
            and os.path.isfile(os.path.join(source, filename))
        ]

    def start_conversion(self) -> None:
        """Valida las opciones y lanza el trabajo en un hilo de fondo."""
        source = self.input_path.get().strip()
        if not source or not os.path.exists(source):
            messagebox.showwarning(
                "Ruta inválida", "Selecciona un archivo MP4 o una carpeta válida."
            )
            return

        files = self._collect_files(source)
        if not files:
            messagebox.showinfo(
                "Sin archivos",
                "No se encontraron archivos .mp4 en la carpeta seleccionada.",
            )
            return

        job = ConversionJob(
            files=files,
            output_dir=self.output_dir.get().strip(),
            aspect_mode=self.aspect_mode.get(),
            video_bitrate=self.video_bitrate.get(),
            audio_bitrate=self.audio_bitrate.get(),
        )
        self.is_converting = True
        self.engine.reset_cancellation()
        if self.btn_convert is not None:
            self.btn_convert.config(state="disabled")
        if self.btn_cancel is not None:
            self.btn_cancel.config(state="normal")
        if self.progress_bar is not None:
            self.progress_bar["value"] = 0

        thread = threading.Thread(
            target=self.run_conversion, args=(job,), daemon=True
        )
        thread.start()

    def cancel_conversion(self) -> None:
        """Solicita al motor detener la conversión activa."""
        if self.is_converting:
            self.engine.cancel()
            self.log("[!] Cancelación solicitada por el usuario...")

    def run_conversion(self, job: ConversionJob) -> None:
        """Ejecuta el lote y notifica a Tkinter al terminar."""
        cancelled = self.engine.run_batch(
            job,
            on_log=self.log,
            on_status=self.set_status,
            on_missing_binary=self._show_missing_binary,
        )
        self.root.after(0, self.finish_batch, cancelled)

    def _show_missing_binary(self) -> None:
        """Muestra el error de configuración en el hilo de Tk."""
        self.root.after(
            0,
            lambda: messagebox.showerror(
                "FFmpeg no encontrado",
                "Asegúrate de tener ffmpeg.exe y ffprobe.exe dentro de la "
                "carpeta 'core' o agregados al PATH.",
            ),
        )

    def finish_batch(self, cancelled: bool) -> None:
        """Restaura los controles y presenta el resultado del lote."""
        self.is_converting = False
        if self.btn_convert is not None:
            self.btn_convert.config(state="normal")
        if self.btn_cancel is not None:
            self.btn_cancel.config(state="disabled")
        if cancelled:
            self.set_status("Conversión cancelada.")
        else:
            self.set_status("¡Conversión finalizada!", 100)
            messagebox.showinfo("Completado", "La cola de conversión ha terminado.")
