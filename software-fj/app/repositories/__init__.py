"""Repositorios de persistencia en memoria para el dominio."""

from app.repositories.cliente_repository import ClienteRepository
from app.repositories.reserva_repository import ReservaRepository
from app.repositories.servicio_repository import ServicioRepository

__all__ = [
    "ClienteRepository",
    "ReservaRepository",
    "ServicioRepository",
]
