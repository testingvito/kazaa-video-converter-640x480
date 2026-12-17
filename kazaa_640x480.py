import os
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox

def convertir_a_mpg(ruta_entrada, ruta_salida):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    ffmpeg_local = os.path.join(base_dir, "core", "ffmpeg.exe")
    ffmpeg = ffmpeg_local if os.path.isfile(ffmpeg_local) else "ffmpeg"

    # Filtro: escala manteniendo proporción y rellena con negro hasta 640x480
    filtro_video = (
        "scale=640:480:force_original_aspect_ratio=decrease,"
        "pad=640:480:(ow-iw)/2:(oh-ih)/2:black,"
        "setsar=1"
    )

    comando = [
        ffmpeg,
        "-y",                          # Sobrescribir si existe
        "-i", ruta_entrada,            # Archivo MP4 de entrada
        "-vf", filtro_video,           # Escalado 640x480 (4:3)
        "-aspect", "4:3",              # Relación de aspecto 4:3
        "-c:v", "mpeg1video",          # Códec clásico MPEG-1
        "-b:v", "1150k",               # Bitrate clásico VCD/Kazaa (sube a 1500k si quieres más nitidez)
        "-r", "29.97",                 # Framerate NTSC estándar de la época
        "-c:a", "mp2",                 # Audio MPEG-1 Layer II
        "-b:a", "128k",                # Bitrate clásico de audio MP2
        "-ar", "44100",                # Frecuencia 44.1 kHz
        "-f", "mpeg",                  # Contenedor MPG
        ruta_salida
    ]

    try:
        subprocess.run(comando, check=True)
        return True
    except FileNotFoundError:
        messagebox.showerror(
            "Error",
            "No se encontró 'ffmpeg.exe'. Colócalo en la carpeta core o agrégalo al PATH.",
        )
        return False
    except subprocess.CalledProcessError as e:
        messagebox.showerror("Error de conversión", f"Falló la conversión:\n{e}")
        return False

def seleccionar_y_convertir():
    root = tk.Tk()
    root.withdraw()

    archivo = filedialog.askopenfilename(
        title="Selecciona un video MP4",
        filetypes=[("Videos MP4", "*.mp4"), ("Todos los archivos", "*.*")]
    )
    if not archivo:
        return

    base, _ = os.path.splitext(archivo)
    salida = f"{base}_640x480.mpg"

    if convertir_a_mpg(archivo, salida):
        messagebox.showinfo("Listo", f"Video convertido correctamente:\n{salida}")

if __name__ == "__main__":
    seleccionar_y_convertir()