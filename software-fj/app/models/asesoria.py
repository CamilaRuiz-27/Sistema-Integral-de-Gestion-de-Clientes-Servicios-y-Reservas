"""Servicio de asesoría especializada."""

from __future__ import annotations

from app.models.servicio import Servicio
from app.utils.validaciones import validar_horas


class AsesoriaEspecializada(Servicio):
    """Asesoría especializada para clientes."""

    def __init__(self, nombre: str, precio_base: float, disponible: bool = True, nivel: int = 1, categoria: str = "Asesoría", detalle: str = "", stock_total: int = 4) -> None:
        super().__init__(nombre, precio_base, disponible, categoria, detalle, stock_total)
        self._nivel = 1
        self.nivel = nivel

    @property
    def duration_unit(self) -> str:
        return "horas"

    @property
    def nivel(self) -> int:
        return self._nivel

    @nivel.setter
    def nivel(self, value: int) -> None:
        if int(value) not in {1, 2, 3}:
            raise ValueError("El nivel debe ser 1, 2 o 3")
        self._nivel = int(value)

    def calcular_costo(self, duracion: float = 1, descuento: float = 0.0, impuesto: float = 0.0) -> float:
        validar_horas(duracion)
        costo = self.precio_base * duracion * self._nivel
        costo -= descuento
        costo += impuesto
        return round(max(costo, 0), 2)

    def descripcion(self) -> str:
        return f"Asesoría {self._nivel}: {self.nombre} - ${self.precio_base:.2f} por hora"
