"""Resolución de ejecutables FFmpeg en ejecución normal y empaquetada."""

import os
import shutil
import subprocess
import sys
from typing import List, Optional


class BinaryManager:
    """Localiza ffmpeg/ffprobe y configura la ejecución sin consola."""

    CREATE_NO_WINDOW = (
        getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    )

    def __init__(self, project_dir: Optional[str] = None) -> None:
        if project_dir is None:
            project_dir = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )
        self.project_dir = os.path.abspath(project_dir)

    def resolve(self, executable_name: str) -> str:
        """Busca el binario en core/ y después en el PATH del sistema."""
        roots: List[str] = []
        if getattr(sys, "frozen", False):
            executable_dir = os.path.dirname(os.path.abspath(sys.executable))
            roots.append(executable_dir)
            bundle_dir = getattr(sys, "_MEIPASS", None)
            if bundle_dir:
                roots.append(bundle_dir)
        else:
            roots.append(self.project_dir)

        for root in roots:
            candidate = os.path.join(root, "core", executable_name)
            if os.path.isfile(candidate):
                return candidate

        return shutil.which(executable_name) or executable_name
