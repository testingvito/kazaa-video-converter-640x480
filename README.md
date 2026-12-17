# Kazaa Video Converter 2000s - Edición 640x480 (Trinitron FD)

Conversor de MP4 a MPG clásico con imagen de **640×480**, relación 4:3 y píxel cuadrado (**SAR 1:1**). Genera video **MPEG-1** y audio **MP2**, pensado para equipos retro como Pentium III y monitores CRT, incluido el Sony Multiscan CPD-E100 FD Trinitron.

La interfaz gráfica permite convertir un archivo o procesar carpetas por lotes, muestra el progreso y ofrece los ajustes letterbox y crop.

## Estructura

```text
.
├── main.py
├── kazaa_640x480.py
└── src/
    ├── __init__.py
    ├── binary_manager.py
    ├── config.py
    ├── credits_dialog.py
    ├── ffmpeg_engine.py
    ├── gui.py
    └── models.py
```

- `main.py`: punto de entrada de la interfaz Tkinter.
- `src/config.py`: configuración global, resolución y bitrates.
- `src/models.py`: modelo de datos `ConversionJob`.
- `src/binary_manager.py`: resolución de FFmpeg en `core/`, PyInstaller o `PATH`.
- `src/ffmpeg_engine.py`: conversión por lotes, progreso y cancelación.
- `src/credits_dialog.py`: ventana modal con créditos y enlaces.
- `src/gui.py`: interfaz, validación de entradas y ejecución en segundo plano.
- `kazaa_640x480.py`: versión rápida independiente para convertir un archivo.

## Requisitos

- Python 3 con Tkinter.
- FFmpeg disponible de una de estas formas:
  1. Coloca `ffmpeg.exe` y `ffprobe.exe` dentro de `core/`, en la raíz del proyecto.
  2. Agrega los ejecutables al `PATH` de Windows.

La interfaz busca primero en `core/` y luego en el `PATH`. La versión rápida solo necesita `ffmpeg.exe`. Los binarios FFmpeg no se incluyen en el repositorio.

## Ejecución

Desde la raíz del proyecto, inicia la interfaz:

```powershell
python main.py
```

Para abrir la versión rápida:

```powershell
python kazaa_640x480.py
```

Los videos convertidos se guardan junto al original, con el sufijo `_640x480.mpg`, salvo que se elija otra carpeta en la interfaz.

## Empaquetar con PyInstaller

En Windows, instala PyInstaller y ejecuta desde la raíz del proyecto:

```powershell
pyinstaller --noconsole --onedir --name "KazaaVideoConverter640x480" --add-data "core;core" main.py
```

`BinaryManager` busca los ejecutables junto al programa empaquetado y dentro de `sys._MEIPASS`, antes de recurrir al `PATH`.

## Créditos y apoyo

Desarrollado por **TestingVito**.

Puedes apoyar el proyecto mediante PayPal: <https://www.paypal.com/paypalme/vcarreno1983>.
