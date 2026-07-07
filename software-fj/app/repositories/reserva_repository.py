"""Repositorio para administrar reservas en memoria."""

from __future__ import annotations

from app.models.reserva import Reserva
from app.repositories.base_repository import AbstractRepository
from app.models.estados import EstadoReserva


class ReservaRepository(AbstractRepository[Reserva]):
    """Operaciones específicas del repositorio de reservas."""

    def buscar_por_cliente_o_servicio(self, texto: str) -> list[Reserva]:
        texto = texto.strip().lower()
        if not texto:
            return self.list()
        return self.filter(
            lambda reserva: texto in reserva.cliente.nombre.lower() or texto in reserva.servicio.nombre.lower()
        )

    def filtrar_por_estado(self, estado: EstadoReserva | str) -> list[Reserva]:
        estado_valor = estado.value if hasattr(estado, "value") else str(estado)
        return self.filter(lambda reserva: reserva.estado == estado_valor)
