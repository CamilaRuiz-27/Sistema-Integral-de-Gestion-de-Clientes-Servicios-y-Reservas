"""Repositorio para administrar clientes en memoria."""

from __future__ import annotations

from app.models.cliente import Cliente
from app.repositories.base_repository import AbstractRepository


class ClienteRepository(AbstractRepository[Cliente]):
    """Operaciones específicas del repositorio de clientes."""

    def buscar_por_documento(self, documento: str) -> Cliente | None:
        documento = documento.strip()
        return self.find(lambda cliente: cliente.documento == documento)

    def existe_documento(self, documento: str) -> bool:
        return self.buscar_por_documento(documento) is not None

    def _normalizar_texto(self, valor: str) -> str:
        return "".join(caracter for caracter in (valor or "").lower() if caracter.isalnum())

    def buscar(self, texto: str) -> list[Cliente]:
        texto_normalizado = self._normalizar_texto(texto)
        if not texto_normalizado:
            return self.list()
        return self.filter(
            lambda cliente: (
                texto_normalizado in self._normalizar_texto(cliente.nombre)
                or texto_normalizado in self._normalizar_texto(cliente.documento)
                or texto_normalizado in self._normalizar_texto(cliente.correo)
                or texto_normalizado in self._normalizar_texto(cliente.telefono)
            )
        )
