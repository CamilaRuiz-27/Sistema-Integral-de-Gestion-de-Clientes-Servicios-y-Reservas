"""Funciones reutilizables para validar datos del sistema."""

from __future__ import annotations

import re
from typing import Any

from app.utils.excepciones import (
    CampoVacioError,
    ClienteInvalidoError,
    CostoInvalidoError,
    CorreoInvalidoError,
    DuracionInvalidaError,
    EstadoInvalidoError,
    TelefonoInvalidoError,
    ValorNegativoError,
)


def validar_campo_no_vacio(valor: Any, nombre_campo: str) -> None:
    """Valida que un campo obligatorio no esté vacío."""
    if valor is None or str(valor).strip() == "":
        raise CampoVacioError(f"El campo {nombre_campo} no puede estar vacío")


def validar_valor_no_negativo(valor: float, nombre_campo: str) -> None:
    """Valida que un valor numérico no sea negativo."""
    if valor < 0:
        raise ValorNegativoError(f"El valor de {nombre_campo} no puede ser negativo")


def validar_nombre(nombre: str) -> None:
    """Valida un nombre de persona."""
    validar_campo_no_vacio(nombre, "nombre")
    if not re.fullmatch(r"[A-Za-zÁÉÍÓÚáéíóúÑñ\s]{3,}", nombre):
        raise ClienteInvalidoError("El nombre debe contener al menos 3 letras")


def validar_correo(correo: str) -> None:
    """Valida un correo electrónico."""
    validar_campo_no_vacio(correo, "correo")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", correo):
        raise CorreoInvalidoError("El correo es inválido")


def validar_documento(documento: str) -> None:
    """Valida un documento de identidad."""
    validar_campo_no_vacio(documento, "documento")
    if not re.fullmatch(r"\d{6,12}", documento):
        raise ClienteInvalidoError("El documento debe contener solo números entre 6 y 12 dígitos")


def validar_telefono(telefono: str) -> None:
    """Valida un número telefónico."""
    validar_campo_no_vacio(telefono, "teléfono")
    if not re.fullmatch(r"\d{7,15}", telefono):
        raise TelefonoInvalidoError("El teléfono debe contener solo números")


def validar_precio(precio: float) -> None:
    """Valida un precio base."""
    validar_valor_no_negativo(precio, "precio")
    if precio <= 0:
        raise CostoInvalidoError("El precio debe ser mayor a cero")


def validar_horas(horas: float) -> None:
    """Valida una cantidad de horas."""
    validar_valor_no_negativo(horas, "horas")
    if horas <= 0:
        raise DuracionInvalidaError("Las horas deben ser mayores a cero")


def validar_duracion(duracion: float, max_duracion: float = 365.0) -> None:
    """Valida una duracion de reserva dentro del rango permitido."""
    validar_valor_no_negativo(duracion, "duración")
    if duracion <= 0:
        raise DuracionInvalidaError("La duración debe ser mayor a cero")
    if duracion > max_duracion:
        raise DuracionInvalidaError(f"La duración no puede exceder {max_duracion} unidades")


def validar_estado(estado: str) -> None:
    """Valida el estado de una reserva con soporte para el nuevo flujo."""
    if hasattr(estado, "value"):
        estado = estado.value
    validar_campo_no_vacio(estado, "estado")
    estados_validos = {"Pendiente", "Confirmada", "Cancelada", "Procesada", "En Curso", "Completada", "Finalizada"}
    if estado not in estados_validos:
        raise EstadoInvalidoError(f"El estado {estado} no es válido. Debe ser uno de: {estados_validos}")
