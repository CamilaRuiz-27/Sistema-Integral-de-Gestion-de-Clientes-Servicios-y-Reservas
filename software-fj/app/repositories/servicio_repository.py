"""Repositorio para administrar servicios en memoria."""

from __future__ import annotations

from app.models.servicio import Servicio
from app.repositories.base_repository import AbstractRepository


class ServicioRepository(AbstractRepository[Servicio]):
    """Operaciones específicas del repositorio de servicios."""

    def buscar_por_nombre(self, nombre: str) -> Servicio | None:
        nombre = nombre.strip().lower()
        return self.find(lambda servicio: servicio.nombre.lower() == nombre)

    def buscar(self, texto: str) -> list[Servicio]:
        texto = texto.strip().lower()
        if not texto:
            return self.list()
        return self.filter(
            lambda servicio: texto in servicio.nombre.lower() or texto in servicio.categoria.lower()
        )

    def servicios_disponibles(self) -> list[Servicio]:
        return self.filter(lambda servicio: servicio.esta_disponible_para_reserva())
