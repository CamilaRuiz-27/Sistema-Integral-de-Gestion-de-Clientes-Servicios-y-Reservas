"""Sistema de logging para registrar eventos y errores del software."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional


class Logger:
    """Gestor de eventos y errores con persistencia en archivo."""

    def __init__(self, log_path: Optional[Path] = None) -> None:
        self.log_path = log_path or Path(__file__).resolve().parents[1] / "logs" / "eventos.log"
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.log_path.touch(exist_ok=True)

        self._logger = logging.getLogger("software_fj")
        self._logger.setLevel(logging.INFO)
        self._logger.propagate = False

        if not self._logger.handlers:
            formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
            file_handler = logging.FileHandler(self.log_path, encoding="utf-8")
            file_handler.setFormatter(formatter)
            self._logger.addHandler(file_handler)

    def log_event(self, event_type: str, description: str) -> None:
        """Registra un evento normal del sistema."""
        self._logger.info("%s | %s", event_type, description)

    def log_error(self, event_type: str, description: str) -> None:
        """Registra un error controlado del sistema."""
        self._logger.error("%s | %s", event_type, description)

    def log_exception(self, event_type: str, description: str, exc: Exception) -> None:
        """Registra una excepción con su detalle."""
        self._logger.exception("%s | %s | %s", event_type, description, exc)


def get_logger() -> Logger:
    """Devuelve una instancia reutilizable del logger."""
    return Logger()
