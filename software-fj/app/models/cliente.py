"""Modelo de cliente del sistema."""

from __future__ import annotations

from app.models.entidad import Entidad
from app.models.estados import EstadoCliente
from app.utils.validaciones import validar_correo, validar_documento, validar_nombre, validar_telefono


class Cliente(Entidad):
    """Representa a un cliente del negocio."""

    def __init__(self, nombre: str, documento: str, correo: str, telefono: str) -> None:
        super().__init__()
        self._nombre = ""
        self._documento = ""
        self._correo = ""
        self._telefono = ""
        self._estado = EstadoCliente.ACTIVO
        self.nombre = nombre
        self.documento = documento
        self.correo = correo
        self.telefono = telefono
        self.validar()

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, value: str) -> None:
        validar_nombre(value)
        self._nombre = value.strip()

    @property
    def documento(self) -> str:
        return self._documento

    @documento.setter
    def documento(self, value: str) -> None:
        validar_documento(value)
        self._documento = value.strip()

    @property
    def correo(self) -> str:
        return self._correo

    @correo.setter
    def correo(self, value: str) -> None:
        validar_correo(value)
        self._correo = value.strip().lower()

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, value: str) -> None:
        validar_telefono(value)
        self._telefono = value.strip()

    @property
    def estado(self) -> str:
        return self._estado.value

    def validar(self) -> None:
        validar_nombre(self._nombre)
        validar_documento(self._documento)
        validar_correo(self._correo)
        validar_telefono(self._telefono)

    def mostrar(self) -> str:
        return f"{self._nombre} - {self._documento} - {self._correo}"

    def to_dict(self) -> dict[str, str]:
        """Convierte el cliente a un diccionario simple para la interfaz."""
        return {
            "id": self.id,
            "nombre": self._nombre,
            "documento": self._documento,
            "correo": self._correo,
            "telefono": self._telefono,
            "fecha_creacion": self.fecha_creacion,
        }
