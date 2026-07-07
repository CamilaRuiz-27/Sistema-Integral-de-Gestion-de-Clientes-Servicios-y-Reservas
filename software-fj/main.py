"""Punto de entrada de la aplicación Software FJ."""

from __future__ import annotations

import tkinter as tk

from app.controllers.sistema import Sistema
from app.views.interfaz import SoftwareFJApp


def main() -> None:
    sistema = Sistema()
    sistema.simular_operaciones()
    root = tk.Tk()
    SoftwareFJApp(root, sistema)
    root.mainloop()


if __name__ == "__main__":
    main()
