"""Representación de los usuarios simulados del sistema."""

from __future__ import annotations

from dataclasses import dataclass

from app.auth.roles import Rol


@dataclass
class Usuario:
    """Usuario ficticio utilizado para demostrar permisos."""

    username: str
    password: str
    rol: Rol
    nombre: str
