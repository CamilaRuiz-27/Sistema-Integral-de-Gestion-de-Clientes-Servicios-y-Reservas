"""Base abstracta para todas las entidades del sistema."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from uuid import uuid4


class Entidad(ABC):
    """Define la estructura común de todas las entidades del negocio."""

    def __init__(self) -> None:
        self._id: str = uuid4().hex
        self._fecha_creacion: str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def id(self) -> str:
        """Retorna el identificador único de la entidad."""
        return self._id

    @property
    def fecha_creacion(self) -> str:
        """Retorna la fecha de creación de la entidad."""
        return self._fecha_creacion

    @abstractmethod
    def mostrar(self) -> str:
        """Debe devolver una vista legible de la entidad."""

    @abstractmethod
    def validar(self) -> None:
        """Debe validar el estado interno de la entidad."""
