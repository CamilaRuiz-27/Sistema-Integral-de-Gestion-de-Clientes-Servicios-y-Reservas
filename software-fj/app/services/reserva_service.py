"""Servicio de negocio para el ciclo de vida de reservas."""

from __future__ import annotations

from app.models.reserva import Reserva
from app.models.servicio import Servicio
from app.repositories.reserva_repository import ReservaRepository
from app.repositories.servicio_repository import ServicioRepository
from app.services.historial_service import HistorialService
from app.utils.excepciones import ReservaError, ServicioNoDisponibleError
from app.utils.logger import Logger
from app.utils.validaciones import validar_duracion


class ReservaService:
    """Encapsula las reglas de negocio alrededor de reservas."""

    def __init__(
        self,
        reserva_repository: ReservaRepository,
        servicio_repository: ServicioRepository,
        historial_service: HistorialService,
        logger: Logger,
    ) -> None:
        self._reserva_repository = reserva_repository
        self._servicio_repository = servicio_repository
        self._historial_service = historial_service
        self._logger = logger

    def crear_reserva(self, cliente, servicio: Servicio, duracion: float) -> Reserva:
        if cliente is None or servicio is None:
            raise ReservaError("Cliente y servicio son obligatorios")
        if servicio not in self._servicio_repository.list():
            raise ServicioNoDisponibleError("El servicio ya no está disponible para reservas")
        if not servicio.esta_disponible_para_reserva():
            raise ServicioNoDisponibleError(f"El servicio '{servicio.nombre}' no está disponible o no tiene stock")

        max_duracion = 365.0 if servicio.duration_unit.lower() == "días" else 24.0
        validar_duracion(duracion, max_duracion)

        reserva = Reserva(cliente=cliente, servicio=servicio, duracion=duracion)
        reserva.validar()
        reserva.reservar_stock()
        self._reserva_repository.add(reserva)
        self._historial_service.registrar("Reservas", f"Reserva creada: {servicio.nombre}")
        self._logger.log_event("Reserva", f"Reserva creada: {servicio.nombre}")
        return reserva

    def confirmar_reserva(self, reserva: Reserva) -> Reserva:
        reserva.confirmar()
        self._historial_service.registrar("Reservas", f"Reserva confirmada: {reserva.cliente.nombre}")
        self._logger.log_event("Reserva", f"Reserva confirmada: {reserva.cliente.nombre}")
        return reserva

    def cancelar_reserva(self, reserva: Reserva) -> Reserva:
        reserva.cancelar()
        self._historial_service.registrar("Reservas", f"Reserva cancelada: {reserva.cliente.nombre}")
        self._logger.log_event("Reserva", f"Reserva cancelada: {reserva.cliente.nombre}")
        return reserva

    def completar_reserva(self, reserva: Reserva) -> Reserva:
        reserva.completar()
        self._historial_service.registrar("Reservas", f"Reserva finalizada: {reserva.cliente.nombre}")
        self._logger.log_event("Reserva", f"Reserva finalizada: {reserva.cliente.nombre}")
        return reserva

    def buscar_reservas(self, texto: str) -> list[Reserva]:
        return self._reserva_repository.buscar_por_cliente_o_servicio(texto)
