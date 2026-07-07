"""Definición de roles para la autenticación simulada."""

from __future__ import annotations

from enum import Enum


class Rol(str, Enum):
    """Roles soportados por la aplicación."""

    ADMINISTRADOR = "Administrador"
    COLABORADOR = "Colaborador"
