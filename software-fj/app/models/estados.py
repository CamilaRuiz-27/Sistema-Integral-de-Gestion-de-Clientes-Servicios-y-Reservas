"""Enumeraciones para estados del dominio."""

from __future__ import annotations

from enum import Enum


class EstadoCliente(str, Enum):
    """Estados disponibles para un cliente."""

    ACTIVO = "Activo"
    INACTIVO = "Inactivo"


class EstadoServicio(str, Enum):
    """Estados de disponibilidad de un servicio."""

    ACTIVADO = "Activo"
    DESACTIVADO = "Inactivo"


class EstadoReserva(str, Enum):
    """Resultados posibles para el ciclo de vida de una reserva."""

    PENDIENTE = "Pendiente"
    CONFIRMADA = "Confirmada"
    EN_CURSO = "En Curso"
    FINALIZADA = "Finalizada"
    CANCELADA = "Cancelada"
    PROCESADA = "Procesada"
