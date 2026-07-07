"""Servicio de autenticación con roles y permisos definidos."""

from __future__ import annotations

from app.auth.permisos import PERMISOS_POR_ROL
from app.auth.roles import Rol
from app.auth.usuario import Usuario
from app.repositories.usuario_repository import UsuarioRepository


class AuthService:
    """Gestiona sesiones, permisos y usuarios preconfigurados."""

    def __init__(self, usuarios: list[Usuario] | None = None, usuarios_repository: UsuarioRepository | None = None) -> None:
        if usuarios_repository is not None:
            self._usuario_repository = usuarios_repository
        else:
            usuarios_iniciales = usuarios if usuarios is not None else [
                Usuario("admin", "admin123", Rol.ADMINISTRADOR, "Administrador Demo"),
                Usuario("colaborador", "user123", Rol.COLABORADOR, "Colaborador Demo"),
            ]
            self._usuario_repository = UsuarioRepository(usuarios_iniciales)
        self.intentos_fallidos = 0
        self.usuario_actual: Usuario | None = None

    @property
    def usuarios(self) -> list[Usuario]:
        return self._usuario_repository.list()

    def registrar_usuario(self, username: str, password: str, rol: Rol, nombre: str) -> Usuario:
        if self._usuario_repository.buscar_por_username(username) is not None:
            raise ValueError(f"El usuario '{username}' ya existe")
        usuario = Usuario(username=username, password=password, rol=rol, nombre=nombre)
        self._usuario_repository.add(usuario)
        return usuario

    def iniciar_sesion(self, username: str, password: str) -> Usuario | None:
        usuario = self._usuario_repository.buscar_por_username(username)
        if usuario is None or usuario.password != password:
            self.intentos_fallidos += 1
            return None
        self.usuario_actual = usuario
        self.intentos_fallidos = 0
        return usuario

    def puede_acceder(self, usuario: Usuario | None, modulo: str) -> bool:
        if usuario is None:
            return False
        return modulo in PERMISOS_POR_ROL.get(usuario.rol, set())

    def obtener_modulos_disponibles(self, usuario: Usuario | None) -> list[str]:
        if usuario is None:
            return []
        return sorted(PERMISOS_POR_ROL.get(usuario.rol, set()))
