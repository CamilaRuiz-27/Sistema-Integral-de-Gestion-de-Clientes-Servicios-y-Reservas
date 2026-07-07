"""Servicio de negocio para usuarios del sistema."""

from __future__ import annotations

from app.auth.roles import Rol
from app.auth.usuario import Usuario
from app.repositories.usuario_repository import UsuarioRepository


class UsuarioService:
    """Gestiona altas, búsquedas y listado de usuarios."""

    def __init__(self, usuario_repository: UsuarioRepository) -> None:
        self._usuario_repository = usuario_repository

    def registrar_usuario(self, username: str, password: str, rol: Rol, nombre: str) -> Usuario:
        if self._usuario_repository.buscar_por_username(username) is not None:
            raise ValueError(f"El usuario '{username}' ya existe")

        usuario = Usuario(username=username, password=password, rol=rol, nombre=nombre)
        self._usuario_repository.add(usuario)
        return usuario

    def listar_usuarios(self) -> list[Usuario]:
        return self._usuario_repository.list()

    def buscar_por_username(self, username: str) -> Usuario | None:
        return self._usuario_repository.buscar_por_username(username)
