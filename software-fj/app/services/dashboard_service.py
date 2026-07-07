"""Servicio para generar reportes y métricas del sistema."""

from __future__ import annotations

from typing import Any

from app.models.estados import EstadoReserva
from app.repositories.cliente_repository import ClienteRepository
from app.repositories.reserva_repository import ReservaRepository
from app.repositories.servicio_repository import ServicioRepository


class DashboardService:
    """Calcula indicadores y métricas en el dominio."""

    def __init__(
        self,
        cliente_repository: ClienteRepository,
        servicio_repository: ServicioRepository,
        reserva_repository: ReservaRepository,
    ) -> None:
        self._cliente_repository = cliente_repository
        self._servicio_repository = servicio_repository
        self._reserva_repository = reserva_repository

    def obtener_reportes(self) -> dict[str, Any]:
        clientes = self._cliente_repository.list()
        servicios = self._servicio_repository.list()
        reservas = self._reserva_repository.list()

        servicios_disponibles = sum(1 for servicio in servicios if servicio.esta_disponible_para_reserva())
        servicios_ocupados = max(0, len(servicios) - servicios_disponibles)

        reservas_pendientes = sum(1 for r in reservas if r.estado == EstadoReserva.PENDIENTE.value)
        reservas_confirmadas = sum(1 for r in reservas if r.estado == EstadoReserva.CONFIRMADA.value)
        reservas_en_curso = sum(1 for r in reservas if r.estado == EstadoReserva.EN_CURSO.value)
        reservas_finalizadas = sum(1 for r in reservas if r.estado == EstadoReserva.FINALIZADA.value)
        reservas_canceladas = sum(1 for r in reservas if r.estado == EstadoReserva.CANCELADA.value)
        reservas_activas = reservas_pendientes + reservas_confirmadas + reservas_en_curso

        ingresos_acumulados = sum(reserva.ingreso_generado for reserva in reservas)
        conteo_servicios: dict[str, int] = {}
        for reserva in reservas:
            conteo_servicios[reserva.servicio.nombre] = conteo_servicios.get(reserva.servicio.nombre, 0) + 1
        servicio_mas_solicitado = max(conteo_servicios.items(), key=lambda item: item[1], default=("Ninguno", 0))[0]
        stock_total = sum(servicio.stock_total for servicio in servicios)
        stock_disponible = sum(servicio.stock_disponible for servicio in servicios)

        return {
            "clientes": len(clientes),
            "servicios": len(servicios),
            "servicios_disponibles": servicios_disponibles,
            "servicios_ocupados": servicios_ocupados,
            "reservas_pendientes": reservas_pendientes,
            "reservas_confirmadas": reservas_confirmadas,
            "reservas_en_curso": reservas_en_curso,
            "reservas_finalizadas": reservas_finalizadas,
            "reservas_canceladas": reservas_canceladas,
            "reservas_activas": reservas_activas,
            "ingresos_acumulados": ingresos_acumulados,
            "servicio_mas_solicitado": servicio_mas_solicitado,
            "stock_total": stock_total,
            "stock_disponible": stock_disponible,
        }
