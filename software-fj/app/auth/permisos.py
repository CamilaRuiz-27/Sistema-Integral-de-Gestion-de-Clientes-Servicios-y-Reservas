"""Permisos y módulos habilitados según el rol."""

from __future__ import annotations

from app.auth.roles import Rol

PERMISOS_POR_ROL: dict[Rol, set[str]] = {
    Rol.ADMINISTRADOR: {
        "dashboard",
        "clientes",
        "servicios",
        "reservas",
        "reportes",
        "historial",
        "usuarios",
        "roles",
        "configuracion",
        "logout",
        "crear_cliente",
        "editar_cliente",
        "eliminar_cliente",
        "crear_reserva",
        "cancelar_reserva",
        "modificar_catalogo",
        "administrar_servicios",
        "ver_reportes",
        "ver_historial",
        "administrar_usuarios",
    },
    Rol.COLABORADOR: {
        "dashboard",
        "clientes",
        "reservas",
        "reportes",
        "logout",
        "crear_cliente",
        "editar_cliente",
        "buscar_cliente",
        "crear_reserva",
        "cancelar_reserva",
        "ver_disponibilidad",
        "ver_reportes",
    },
}
