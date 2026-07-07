"""Servicio para registrar y consultar eventos en el historial del sistema."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from app.utils.logger import Logger


class HistorialService:
    """Registra eventos y ofrece consultas sobre el historial."""

    def __init__(self, historial: list[dict[str, str]], logger: Logger) -> None:
        self._historial = historial
        self._logger = logger

    def _normalizar_categoria(self, categoria: str) -> str:
        texto = (categoria or "").strip()
        if not texto:
            return "Sistema"
        clave = texto.lower()
        if clave in {"clientes", "cliente"}:
            return "Clientes"
        if clave in {"servicios", "servicio", "catalogo"}:
            return "Servicios"
        if clave in {"reservas", "reserva", "booking"}:
            return "Reservas"
        if clave in {"usuarios", "usuario", "auth", "autenticacion", "login", "logout", "sesion"}:
            return "Usuarios"
        if clave in {"errores", "error", "erro", "exception", "excepcion", "advertencias", "advertencia", "warning", "warn"}:
            return "Errores"
        if clave in {"sistema", "system", "operacion", "operaciones"}:
            return "Sistema"
        return texto

    def _coincide_filtro(self, entrada: dict[str, str], filtro: str | None) -> bool:
        if not filtro or filtro == "Todos":
            return True
        filtro_normalizado = self._normalizar_categoria(filtro)
        categoria = self._normalizar_categoria(entrada["categoria"])
        detalle = entrada["detalle"].lower()

        if filtro_normalizado == "Clientes":
            return categoria == "Clientes" or "cliente" in detalle
        if filtro_normalizado == "Servicios":
            return categoria == "Servicios" or "servicio" in detalle
        if filtro_normalizado == "Reservas":
            return categoria == "Reservas" or "reserva" in detalle
        if filtro_normalizado == "Usuarios":
            return categoria == "Usuarios" or any(token in detalle for token in ("usuario", "usuario", "login", "logout", "sesion", "auth"))
        if filtro_normalizado == "Errores":
            return categoria == "Errores" or any(token in detalle for token in ("error", "erro", "fallo", "fallida", "advertencia"))
        if filtro_normalizado == "Sistema":
            return categoria == "Sistema" or "sistema" in detalle
        return categoria == filtro_normalizado

    def registrar(self, categoria: str, detalle: str) -> dict[str, str]:
        entrada = {
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "categoria": self._normalizar_categoria(categoria),
            "detalle": detalle,
        }
        self._historial.append(entrada)
        self._logger.log_event(entrada["categoria"], detalle)
        return entrada

    def obtener(self, filtro: str | None = None) -> list[dict[str, str]]:
        resultados = [item for item in self._historial if self._coincide_filtro(item, filtro)]
        return sorted(resultados, key=lambda item: item["fecha"], reverse=True)

    def ultima_actividad(self) -> str:
        if not self._historial:
            return "Sin actividad registrada"
        return self._historial[-1]["detalle"]
