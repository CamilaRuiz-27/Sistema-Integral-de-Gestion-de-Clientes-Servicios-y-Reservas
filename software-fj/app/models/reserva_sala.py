"""Servicio de reserva de sala."""

from __future__ import annotations

from app.models.servicio import Servicio


class ReservaSala(Servicio):
    """Reserva de una sala para reuniones o sesiones."""

    def __init__(self, nombre: str, precio_base: float, disponible: bool = True, categoria: str = "Sala", detalle: str = "", stock_total: int = 3) -> None:
        super().__init__(nombre, precio_base, disponible, categoria, detalle, stock_total)

    @property
    def duration_unit(self) -> str:
        return "horas"

    def calcular_costo(self, duracion: float = 1, descuento: float = 0.0, impuesto: float = 0.0) -> float:
        costo = self.precio_base * duracion
        costo -= descuento
        costo += impuesto
        return round(max(costo, 0), 2)

    def descripcion(self) -> str:
        return f"Reserva de sala: {self.nombre} - ${self.precio_base:.2f} por hora"
