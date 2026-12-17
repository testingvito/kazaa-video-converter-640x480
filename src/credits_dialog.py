"""Ventana modal de créditos y enlaces del proyecto."""

import tkinter as tk
import webbrowser
from tkinter import ttk

from src.config import AppConfig


class CreditsDialog(tk.Toplevel):
    """Muestra los créditos de TestingVito y enlaces de apoyo."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent)
        self.title("Acerca de / Créditos")
        self.geometry("380x230")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        frame = ttk.Frame(self, padding=20)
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
            text=(
                "Si esta herramienta te fue útil para tus videos retro,\n"
                "puedes apoyar el proyecto invitándome un café."
            ),
            justify="center",
        ).pack(pady=(0, 16))

        buttons = ttk.Frame(frame)
        buttons.pack(fill="x")
        ttk.Button(
            buttons,
            text="☕ Invítame un café (PayPal)",
            command=lambda: webbrowser.open(AppConfig.PAYPAL_URL),
        ).pack(side="left", expand=True, padx=(0, 6))
        ttk.Button(
            buttons,
            text="GitHub",
            command=lambda: webbrowser.open(AppConfig.GITHUB_URL),
        ).pack(side="left", padx=(0, 6))
        ttk.Button(buttons, text="Cerrar", command=self.destroy).pack(side="right")
