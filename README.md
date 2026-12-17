# Kazaa Video Converter 2000s - Edición 640x480 (Trinitron FD)

Herramientas para convertir videos MP4 a MPG clásico de **640×480**, con relación de aspecto de imagen 4:3 y píxel cuadrado (**SAR 1:1**). La salida utiliza video **MPEG-1** y audio **MP2**, con ajustes pensados para equipos retro como un Pentium III y monitores CRT, incluido el Sony Multiscan CPD-E100 FD Trinitron.

## Scripts

- `kazaa_converter_640x480_gui.py`: interfaz gráfica en Tkinter, con barra de progreso, selección de archivo o carpeta y conversión por lotes. Permite elegir entre letterbox y recorte, además de ajustar los bitrates.
- `kazaa_640x480.py`: versión rápida con una ventana para seleccionar un MP4 y comenzar la conversión.

Los archivos de salida se guardan junto al video original y reciben el sufijo `_640x480.mpg`.

## Requisitos y configuración de FFmpeg

Se necesita FFmpeg disponible de una de estas formas:

1. Coloca `ffmpeg.exe` y `ffprobe.exe` dentro de la carpeta `core/`, junto a los scripts; o
2. Agrega FFmpeg al `PATH` de Windows.

La interfaz gráfica busca los ejecutables primero en `core/` y luego en el `PATH`. La versión rápida necesita `ffmpeg.exe` (no usa `ffprobe.exe`) y también busca primero en `core/` y luego en el `PATH`.

Los binarios no se incluyen en este repositorio. Descarga FFmpeg de una fuente de confianza y asegúrate de que `ffmpeg.exe` y `ffprobe.exe` correspondan a tu sistema.

## Uso

Con Python instalado, ejecuta desde la carpeta del proyecto:

```powershell
python kazaa_converter_640x480_gui.py
```

O ejecuta la versión rápida:

```powershell
python kazaa_640x480.py
```

## Créditos y apoyo

Desarrollado por **TestingVito**.

Si este proyecto te resulta útil, puedes apoyar su desarrollo mediante PayPal: <https://www.paypal.com/paypalme/vcarreno1983>.
