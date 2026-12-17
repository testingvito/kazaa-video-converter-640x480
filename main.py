"""Punto de entrada de Kazaa Video Converter."""

import tkinter as tk

from src.gui import KazaaConverterGUI


def main() -> None:
    """Crea la ventana principal e inicia el bucle de Tk."""
    root = tk.Tk()
    KazaaConverterGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
