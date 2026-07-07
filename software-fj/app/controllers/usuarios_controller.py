"""Controlador de usuarios para exponer operaciones al frontend."""

from __future__ import annotations

from app.auth.roles import Rol
from app.auth.usuario import Usuario
from app.services.usuario_service import UsuarioService


class UsuarioController:
    """Delegador simple para las operaciones de usuarios."""

    def __init__(self, usuario_service: UsuarioService) -> None:
        self._usuario_service = usuario_service

    def registrar_usuario(self, username: str, password: str, rol: Rol, nombre: str) -> Usuario:
        return self._usuario_service.registrar_usuario(username, password, rol, nombre)

    def listar_usuarios(self) -> list[Usuario]:
        return self._usuario_service.listar_usuarios()

    def buscar_por_username(self, username: str) -> Usuario | None:
        return self._usuario_service.buscar_por_username(username)
