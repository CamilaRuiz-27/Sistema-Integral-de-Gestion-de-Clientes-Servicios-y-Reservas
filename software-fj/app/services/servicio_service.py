"""Servicio de negocio para servicios."""

from __future__ import annotations

from app.models.servicio import Servicio
from app.repositories.servicio_repository import ServicioRepository
from app.services.historial_service import HistorialService
from app.utils.excepciones import ServicioNoDisponibleError
from app.utils.logger import Logger


class ServicioService:
    """Encapsula reglas y gestión de servicios."""

    def __init__(
        self,
        servicio_repository: ServicioRepository,
        historial_service: HistorialService,
        logger: Logger,
    ) -> None:
        self._servicio_repository = servicio_repository
        self._historial_service = historial_service
        self._logger = logger

    def agregar_servicio(self, servicio: Servicio) -> Servicio:
        servicio.validar()
        self._servicio_repository.add(servicio)
        self._historial_service.registrar("Servicios", f"Servicio creado: {servicio.nombre}")
        self._logger.log_event("Servicio", f"Servicio agregado: {servicio.nombre}")
        return servicio

    def editar_servicio(
        self,
        servicio: Servicio,
        nombre: str,
        precio_base: float,
        disponible: bool,
        stock_total: int | None = None,
    ) -> Servicio:
        servicio.nombre = nombre
        servicio.precio_base = precio_base
        servicio.disponible = disponible
        if stock_total is not None:
            servicio.stock_total = stock_total
        self._historial_service.registrar("Servicios", f"Servicio actualizado: {servicio.nombre}")
        self._logger.log_event("Servicio", f"Servicio actualizado: {servicio.nombre}")
        return servicio

    def eliminar_servicio(self, servicio: Servicio) -> None:
        self._servicio_repository.remove(servicio)
        self._historial_service.registrar("Servicios", f"Servicio eliminado: {servicio.nombre}")
        self._logger.log_event("Servicio", f"Servicio eliminado: {servicio.nombre}")

    def cambiar_estado_servicio(self, servicio: Servicio, disponible: bool) -> Servicio:
        if servicio.disponible == disponible:
            raise ServicioNoDisponibleError(
                "El servicio ya está activo" if disponible else "El servicio ya está desactivado"
            )
        servicio.disponible = disponible
        accion = "activado" if disponible else "desactivado"
        self._historial_service.registrar("Servicios", f"Servicio {accion}: {servicio.nombre}")
        self._logger.log_event("Servicio", f"Servicio {accion}: {servicio.nombre}")
        return servicio

    def buscar_servicios(self, texto: str) -> list[Servicio]:
        return self._servicio_repository.buscar(texto)

    def listar_servicios_disponibles(self) -> list[Servicio]:
        return self._servicio_repository.servicios_disponibles()
