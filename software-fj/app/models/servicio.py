"""Clase abstracta base para los servicios ofrecidos."""

from __future__ import annotations

from abc import ABC, abstractmethod

from app.models.entidad import Entidad
from app.models.estados import EstadoServicio
from app.utils.excepciones import ServicioNoDisponibleError, StockInsuficienteError
from app.utils.validaciones import validar_precio


class Servicio(Entidad, ABC):
    """Define el contrato común para todos los servicios."""

    def __init__(self, nombre: str, precio_base: float, disponible: bool = True, categoria: str = "", detalle: str = "", stock_total: int = 1) -> None:
        super().__init__()
        self._nombre = ""
        self._precio_base = 0.0
        self._estado = EstadoServicio.ACTIVADO
        self._categoria = ""
        self._detalle = ""
        self._stock_total = 1
        self._stock_disponible = 1
        self.nombre = nombre
        self.precio_base = precio_base
        self.disponible = disponible
        self.categoria = categoria
        self.detalle = detalle
        self.stock_total = stock_total
        self.stock_disponible = stock_total

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, value: str) -> None:
        if not value or not str(value).strip():
            raise ValueError("El nombre del servicio es obligatorio")
        self._nombre = str(value).strip()

    @property
    def precio_base(self) -> float:
        return self._precio_base

    @precio_base.setter
    def precio_base(self, value: float) -> None:
        validar_precio(float(value))
        self._precio_base = float(value)

    @property
    def disponible(self) -> bool:
        return self._estado == EstadoServicio.ACTIVADO and self._stock_disponible > 0

    @disponible.setter
    def disponible(self, value: bool) -> None:
        self._estado = EstadoServicio.ACTIVADO if bool(value) else EstadoServicio.DESACTIVADO

    @property
    def estado(self) -> str:
        return self._estado.value

    @property
    def stock_total(self) -> int:
        return self._stock_total

    @stock_total.setter
    def stock_total(self, value: int) -> None:
        valor = int(value)
        if valor <= 0:
            raise ValueError("El stock total debe ser mayor a cero")
        self._stock_total = valor
        self._stock_disponible = min(self._stock_disponible, valor)

    @property
    def stock_disponible(self) -> int:
        return self._stock_disponible

    @stock_disponible.setter
    def stock_disponible(self, value: int) -> None:
        valor = int(value)
        if valor < 0:
            raise ValueError("El stock disponible no puede ser negativo")
        self._stock_disponible = min(valor, self._stock_total)

    @property
    def categoria(self) -> str:
        return self._categoria

    @categoria.setter
    def categoria(self, value: str) -> None:
        self._categoria = str(value).strip()

    @property
    def detalle(self) -> str:
        return self._detalle

    @detalle.setter
    def detalle(self, value: str) -> None:
        self._detalle = str(value).strip() if value else ""

    @property
    def duration_unit(self) -> str:
        """Retorna la unidad de duración para este servicio (horas, días, etc)."""
        return "horas"

    def esta_disponible_para_reserva(self) -> bool:
        """Indica si el servicio admite nuevas reservas según su estado y stock."""
        return self._estado == EstadoServicio.ACTIVADO and self._stock_disponible > 0

    def reservar_stock(self) -> None:
        """Consume una unidad de stock para una nueva reserva."""
        if not self.esta_disponible_para_reserva():
            raise StockInsuficienteError("No hay stock disponible para esta reserva")
        self._stock_disponible -= 1

    def liberar_stock(self) -> None:
        """Devuelve una unidad de stock cuando una reserva se cancela o finaliza."""
        self._stock_disponible = min(self._stock_total, self._stock_disponible + 1)

    @abstractmethod
    def calcular_costo(self, duracion: float = 1, descuento: float = 0.0, impuesto: float = 0.0) -> float:
        """Debe calcular el costo del servicio usando una duración común."""

    @abstractmethod
    def descripcion(self) -> str:
        """Debe describir el servicio."""

    def mostrar(self) -> str:
        return self.descripcion()

    def validar(self) -> None:
        validar_precio(self._precio_base)
        if self._stock_total <= 0:
            raise ServicioNoDisponibleError("El stock total debe ser mayor a cero")
        if self._stock_disponible < 0:
            raise ServicioNoDisponibleError("El stock disponible no puede ser negativo")
