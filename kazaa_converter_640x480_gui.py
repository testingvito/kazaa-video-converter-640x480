import os
import re
import subprocess
import threading
import webbrowser
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk


GITHUB_URL = "https://github.com/testingvito"
PAYPAL_URL = "https://www.paypal.com/paypalme/vcarreno1983"


def obtener_ruta_binario(nombre_exe):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    ruta_core = os.path.join(base_dir, "core", nombre_exe)
    if os.path.isfile(ruta_core):
        return ruta_core
    # Respaldo: si no está en core/, lo busca en el PATH del sistema
    return nombre_exe


class KazaaConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Kazaa Video Converter 2000s - Edición 640x480 (Trinitron FD)")
        self.root.geometry("680x550")
        self.root.minsize(620, 480)

        self.is_converting = False
        self.stop_requested = False
        self.current_process = None

        self.input_mode = tk.StringVar(value="file")
        self.input_path = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.aspect_mode = tk.StringVar(value="letterbox")
        self.video_bitrate = tk.StringVar(value="1500k")
        self.audio_bitrate = tk.StringVar(value="128k")

        self.create_widgets()

    def create_widgets(self):
        pad = {"padx": 12, "pady": 6}

        # 1. Selección de entrada
        frame_in = ttk.LabelFrame(self.root, text="1. Origen (MP4)", padding=10)
        frame_in.pack(fill="x", **pad)

        mode_row = ttk.Frame(frame_in)
        mode_row.pack(fill="x", pady=(0, 6))
        ttk.Radiobutton(
            mode_row, text="Archivo individual", variable=self.input_mode, value="file"
        ).pack(side="left", padx=(0, 15))
        ttk.Radiobutton(
            mode_row, text="Carpeta completa (lote)", variable=self.input_mode, value="folder"
        ).pack(side="left")

        path_row = ttk.Frame(frame_in)
        path_row.pack(fill="x")
        ttk.Entry(path_row, textvariable=self.input_path).pack(
            side="left", fill="x", expand=True, padx=(0, 8)
        )
        ttk.Button(path_row, text="Examinar...", command=self.browse_input).pack(side="right")

        # 2. Carpeta de salida
        frame_out = ttk.LabelFrame(self.root, text="2. Carpeta de destino (opcional)", padding=10)
        frame_out.pack(fill="x", **pad)

        out_row = ttk.Frame(frame_out)
        out_row.pack(fill="x")
        ttk.Entry(out_row, textvariable=self.output_dir).pack(
            side="left", fill="x", expand=True, padx=(0, 8)
        )
        ttk.Button(out_row, text="Seleccionar...", command=self.browse_output).pack(side="right")
        ttk.Label(
            frame_out,
            text="Si lo dejas vacío, se guardará en la misma carpeta del video original.",
            foreground="gray",
        ).pack(anchor="w", pady=(4, 0))

        # 3. Opciones de conversión
        frame_opt = ttk.LabelFrame(
            self.root, text="3. Parámetros MPG estrictos 640x480 (4:3, SAR 1:1)", padding=10
        )
        frame_opt.pack(fill="x", **pad)

        ttk.Label(frame_opt, text="Ajuste 4:3:").grid(row=0, column=0, sticky="w", padx=(0, 6))
        ttk.Combobox(
            frame_opt,
            textvariable=self.aspect_mode,
            values=["letterbox", "crop"],
            state="readonly",
            width=12,
        ).grid(row=0, column=1, sticky="w", padx=(0, 20))

        ttk.Label(frame_opt, text="Bitrate video:").grid(row=0, column=2, sticky="w", padx=(0, 6))
        ttk.Combobox(
            frame_opt,
            textvariable=self.video_bitrate,
            values=["1150k", "1500k", "2000k", "2500k"],
            state="readonly",
            width=10,
        ).grid(row=0, column=3, sticky="w", padx=(0, 20))

        ttk.Label(frame_opt, text="Audio MP2:").grid(row=0, column=4, sticky="w", padx=(0, 6))
        ttk.Combobox(
            frame_opt,
            textvariable=self.audio_bitrate,
            values=["128k", "160k", "192k"],
            state="readonly",
            width=10,
        ).grid(row=0, column=5, sticky="w")

        # 4. Progreso y controles
        frame_prog = ttk.LabelFrame(self.root, text="4. Progreso", padding=10)
        frame_prog.pack(fill="both", expand=True, **pad)

        self.status_label = ttk.Label(frame_prog, text="Listo para convertir.")
        self.status_label.pack(anchor="w")

        self.progress_bar = ttk.Progressbar(frame_prog, mode="determinate", maximum=100)
        self.progress_bar.pack(fill="x", pady=(6, 8))

        self.log_text = scrolledtext.ScrolledText(
            frame_prog, height=9, state="disabled", font=("Consolas", 9)
        )
        self.log_text.pack(fill="both", expand=True)

        # Botones inferiores
        btn_row = ttk.Frame(self.root)
        btn_row.pack(fill="x", padx=12, pady=(0, 12))

        self.btn_convert = ttk.Button(
            btn_row, text="Convertir a MPG 640x480", command=self.start_conversion
        )
        self.btn_convert.pack(side="left", padx=(0, 8))

        self.btn_cancel = ttk.Button(
            btn_row, text="Cancelar", command=self.cancel_conversion, state="disabled"
        )
        self.btn_cancel.pack(side="left")

        # Botón discreto de créditos a la derecha
        self.btn_credits = ttk.Button(
            btn_row, text="Créditos", command=self.show_credits, width=10
        )
        self.btn_credits.pack(side="right")

    def show_credits(self):
        win = tk.Toplevel(self.root)
        win.title("Acerca de / Créditos")
        win.geometry("380x230")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        frame = ttk.Frame(win, padding=20)
        frame.pack(fill="both", expand=True)

        ttk.Label(
            frame,
            text="Kazaa Video Converter 2000s",
            font=("Segoe UI", 12, "bold"),
        ).pack(pady=(0, 2))

        ttk.Label(
            frame,
            text="Edición 640×480 — Optimizado para CRT 4:3 (Trinitron FD)",
            foreground="gray",
        ).pack(pady=(0, 12))

        ttk.Label(
            frame,
            text="Desarrollado por TestingVito",
            font=("Segoe UI", 10),
        ).pack(pady=(0, 10))

        ttk.Label(
            frame,
            text="Si esta herramienta te fue útil para tus videos retro,\npuedes apoyar el proyecto invitándome un café.",
            justify="center",
        ).pack(pady=(0, 16))

        btns = ttk.Frame(frame)
        btns.pack(fill="x")

        ttk.Button(
            btns,
            text="☕ Invítame un café (PayPal)",
            command=lambda: webbrowser.open(PAYPAL_URL),
        ).pack(side="left", expand=True, padx=(0, 6))

        ttk.Button(
            btns,
            text="GitHub",
            command=lambda: webbrowser.open(GITHUB_URL),
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            btns,
            text="Cerrar",
            command=win.destroy,
        ).pack(side="right")

    def log(self, message):
        self.root.after(0, self._append_log, message)

    def _append_log(self, message):
        self.log_text.config(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def set_status(self, text, progress=None):
        def _update():
            self.status_label.config(text=text)
            if progress is not None:
                self.progress_bar["value"] = progress
        self.root.after(0, _update)

    def browse_input(self):
        if self.input_mode.get() == "file":
            path = filedialog.askopenfilename(
                title="Seleccionar video MP4",
                filetypes=[("Videos MP4", "*.mp4 *.MP4"), ("Todos los archivos", "*.*")],
            )
        else:
            path = filedialog.askdirectory(title="Seleccionar carpeta con videos MP4")
        if path:
            self.input_path.set(path)

    def browse_output(self):
        path = filedialog.askdirectory(title="Seleccionar carpeta de destino")
        if path:
            self.output_dir.set(path)

    def get_video_duration(self, filepath):
        try:
            cmd = [
                obtener_ruta_binario("ffprobe.exe"),
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                filepath,
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return float(result.stdout.strip())
        except Exception:
            return None

    def start_conversion(self):
        src = self.input_path.get().strip()
        if not src or not os.path.exists(src):
            messagebox.showwarning("Ruta inválida", "Selecciona un archivo MP4 o una carpeta válida.")
            return

        if self.input_mode.get() == "file":
            files = [src]
        else:
            files = [
                os.path.join(src, f)
                for f in sorted(os.listdir(src))
                if f.lower().endswith(".mp4") and os.path.isfile(os.path.join(src, f))
            ]

        if not files:
            messagebox.showinfo(
                "Sin archivos", "No se encontraron archivos .mp4 en la carpeta seleccionada."
            )
            return

        self.is_converting = True
        self.stop_requested = False
        self.btn_convert.config(state="disabled")
        self.btn_cancel.config(state="normal")
        self.progress_bar["value"] = 0

        thread = threading.Thread(target=self.run_batch, args=(files,), daemon=True)
        thread.start()

    def cancel_conversion(self):
        if self.is_converting:
            self.stop_requested = True
            if self.current_process and self.current_process.poll() is None:
                self.current_process.terminate()
            self.log("[!] Cancelación solicitada por el usuario...")

    def run_batch(self, files):
        total = len(files)
        out_base = self.output_dir.get().strip()
        time_pattern = re.compile(r"time=(\d+):(\d+):(\d+\.\d+)")

        # Estricto 640x480 con píxel cuadrado (SAR 1:1) para CRT 4:3 (Sony Trinitron E100)
        if self.aspect_mode.get() == "letterbox":
            vf = (
                "scale=640:480:force_original_aspect_ratio=decrease,"
                "pad=640:480:(ow-iw)/2:(oh-ih)/2:black,"
                "setsar=1"
            )
        else:
            vf = (
                "scale=640:480:force_original_aspect_ratio=increase,"
                "crop=640:480,"
                "setsar=1"
            )

        for idx, filepath in enumerate(files, start=1):
            if self.stop_requested:
                break

            filename = os.path.basename(filepath)
            name_no_ext = os.path.splitext(filename)[0]
            target_dir = out_base if out_base else os.path.dirname(filepath)
            os.makedirs(target_dir, exist_ok=True)
            output_path = os.path.join(target_dir, f"{name_no_ext}_640x480.mpg")

            self.set_status(f"Procesando ({idx}/{total}): {filename}", ((idx - 1) / total) * 100)
            self.log(f"--- [{idx}/{total}] Iniciando: {filename}")

            duration = self.get_video_duration(filepath)

            cmd = [
                obtener_ruta_binario("ffmpeg.exe"), "-y",
                "-i", filepath,
                "-vf", vf,
                "-aspect", "4:3",
                "-pix_fmt", "yuv420p",
                "-c:v", "mpeg1video",
                "-b:v", self.video_bitrate.get(),
                "-r", "29.97",
                "-c:a", "mp2",
                "-b:a", self.audio_bitrate.get(),
                "-ar", "44100",
                "-f", "mpeg",
                output_path,
            ]

            try:
                self.current_process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                )

                for line in self.current_process.stderr:
                    if self.stop_requested:
                        break
                    match = time_pattern.search(line)
                    if match and duration and duration > 0:
                        h, m, s = map(float, match.groups())
                        elapsed = h * 3600 + m * 60 + s
                        file_pct = min(elapsed / duration, 1.0)
                        overall_pct = ((idx - 1 + file_pct) / total) * 100
                        self.set_status(
                            f"Convirtiendo ({idx}/{total}): {filename} ({int(file_pct * 100)}%)",
                            overall_pct,
                        )

                self.current_process.wait()

                if self.stop_requested:
                    self.log("[!] Proceso detenido.")
                    break
                elif self.current_process.returncode == 0:
                    self.log(f"[OK] Guardado (640x480 4:3): {output_path}")
                else:
                    self.log(f"[ERROR] Falló la conversión de: {filename}")

            except FileNotFoundError:
                self.log("[ERROR] No se encontró 'ffmpeg.exe' o 'ffprobe.exe' en la carpeta core/ ni en el PATH.")
                self.root.after(
                    0,
                    lambda: messagebox.showerror(
                        "FFmpeg no encontrado",
                        "Asegúrate de tener ffmpeg.exe y ffprobe.exe dentro de la carpeta 'core' o agregados al PATH.",
                    ),
                )
                break
            except Exception as e:
                self.log(f"[ERROR] {e}")

        self.root.after(0, self.finish_batch)

    def finish_batch(self):
        self.is_converting = False
        self.current_process = None
        self.btn_convert.config(state="normal")
        self.btn_cancel.config(state="disabled")
        if self.stop_requested:
            self.set_status("Conversión cancelada.")
        else:
            self.set_status("¡Conversión finalizada!", 100)
            messagebox.showinfo("Completado", "La cola de conversión ha terminado.")


if __name__ == "__main__":
    root = tk.Tk()
    app = KazaaConverterApp(root)
    root.mainloop()