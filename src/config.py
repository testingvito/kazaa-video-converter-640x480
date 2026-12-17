"""Constantes compartidas por la aplicación."""

import re
from typing import List, Tuple


class AppConfig:
    """Configuración global de interfaz y conversión."""

    TITLE = "Kazaa Video Converter 2000s - Edición 640x480 (Trinitron FD)"
    WINDOW_SIZE = "680x550"
    MIN_WINDOW_SIZE: Tuple[int, int] = (620, 480)
    GITHUB_URL = "https://github.com/testingvito"
    PAYPAL_URL = "https://www.paypal.com/paypalme/vcarreno1983"
    RESOLUTION: Tuple[int, int] = (640, 480)
    ASPECT_RATIO = "4:3"
    FRAME_RATE = "29.97"
    AUDIO_SAMPLE_RATE = "44100"
    ASPECT_MODES: List[str] = ["letterbox", "crop"]
    VIDEO_BITRATES: List[str] = ["1150k", "1500k", "2000k", "2500k"]
    AUDIO_BITRATES: List[str] = ["128k", "160k", "192k"]
    PROGRESS_PATTERN = re.compile(r"time=(\d+):(\d+):(\d+\.\d+)")
