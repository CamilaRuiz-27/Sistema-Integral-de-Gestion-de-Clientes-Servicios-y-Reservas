"""Repositorio para administrar usuarios del sistema."""

from __future__ import annotations

from app.auth.usuario import Usuario


class UsuarioRepository:
    """Mantiene la colección de usuarios en memoria usando append para altas."""

    def __init__(self, items: list[Usuario] | None = None) -> None:
        self._items = list(items or [])

    def add(self, usuario: Usuario) -> Usuario:
        self._items.append(usuario)
        return usuario

    def list(self) -> list[Usuario]:
        return list(self._items)

    def find(self, predicate) -> Usuario | None:
        return next((item for item in self._items if predicate(item)), None)

    def buscar_por_username(self, username: str) -> Usuario | None:
        return self.find(lambda usuario: usuario.username == username)

    def remove(self, usuario: Usuario) -> None:
        self._items.remove(usuario)
