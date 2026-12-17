"""Modelos de datos de la aplicación."""

from dataclasses import dataclass
from typing import List


@dataclass
class ConversionJob:
    """Parámetros de una cola de conversión."""

    files: List[str]
    output_dir: str
    aspect_mode: str
    video_bitrate: str
    audio_bitrate: str
