"""Modelo de reserva del sistema."""

from __future__ import annotations

from datetime import datetime

from app.models.entidad import Entidad
from app.models.estados import EstadoReserva
from app.models.servicio import Servicio
from app.utils.excepciones import ReservaError, ServicioNoDisponibleError
from app.utils.validaciones import validar_duracion, validar_estado
from app.utils.logger import get_logger


class Reserva(Entidad):
    """Representa una reserva de un servicio por un cliente."""

    def __init__(self, cliente, servicio: Servicio, duracion: float, estado: EstadoReserva | str = EstadoReserva.PENDIENTE, fecha: str | None = None) -> None:
        super().__init__()
        self._cliente = cliente
        self._servicio = servicio
        self._duracion = duracion
        self._estado = EstadoReserva(estado) if not isinstance(estado, EstadoReserva) else estado
        self._fecha = fecha or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._costo_final = 0.0
        self._stock_reservado = False
        self._logger = get_logger()

    @property
    def cliente(self):
        return self._cliente

    @property
    def servicio(self) -> Servicio:
        return self._servicio

    @property
    def duracion(self) -> float:
        return self._duracion

    @property
    def estado(self) -> str:
        return self._estado.value

    @property
    def fecha(self) -> str:
        return self._fecha

    @property
    def costo_final(self) -> float:
        return self._costo_final

    @property
    def ingreso_generado(self) -> float:
        return self._costo_final if self._estado == EstadoReserva.FINALIZADA else 0.0

    @property
    def esta_finalizada(self) -> bool:
        return self._estado == EstadoReserva.FINALIZADA

    def validar(self) -> None:
        if self._cliente is None:
            raise ReservaError("La reserva debe tener un cliente asociado")
        if self._servicio is None:
            raise ReservaError("La reserva debe tener un servicio asociado")
        validar_duracion(self._duracion)
        validar_estado(self._estado)

    def _calcular_costo_final(self) -> float:
        return self._servicio.calcular_costo(duracion=self._duracion)

    def _sync_costo_final(self) -> None:
        self._costo_final = self._calcular_costo_final()

    def reservar_stock(self) -> None:
        """Consume una unidad del stock del servicio asociado."""
        if self._servicio is None:
            raise ReservaError("La reserva debe tener un servicio asociado")
        self._servicio.reservar_stock()
        self._stock_reservado = True

    def liberar_stock(self) -> None:
        """Devuelve la unidad de stock si la reserva se canceló o completó."""
        if self._stock_reservado and self._servicio is not None:
            self._servicio.liberar_stock()
            self._stock_reservado = False

    def confirmar(self) -> float:
        """Confirma la reserva y actualiza el costo final."""
        if self._estado != EstadoReserva.PENDIENTE:
            raise ReservaError("La reserva debe estar pendiente para confirmarse")
        try:
            self.validar()
            if not self._servicio.esta_disponible_para_reserva() and not self._stock_reservado:
                raise ServicioNoDisponibleError("El servicio seleccionado no está disponible")
        except Exception as exc:
            self._logger.log_error("Reserva", f"No se pudo confirmar la reserva: {exc}")
            raise ReservaError("La reserva no es válida para confirmar") from exc
        else:
            self._estado = EstadoReserva.CONFIRMADA
            self._sync_costo_final()
            self._logger.log_event("Reserva", f"Reserva confirmada para {self._cliente.nombre}")
            return self._costo_final
        finally:
            self._logger.log_event("Reserva", f"Estado final: {self._estado.value}")

    def cancelar(self) -> None:
        """Cancela la reserva si está pendiente, confirmada o en curso."""
        if self._estado in {EstadoReserva.CANCELADA, EstadoReserva.FINALIZADA}:
            raise ReservaError(f"No se puede cancelar una reserva en estado {self._estado.value}")
        if self._estado not in {EstadoReserva.PENDIENTE, EstadoReserva.CONFIRMADA, EstadoReserva.EN_CURSO, EstadoReserva.PROCESADA}:
            raise ReservaError("La reserva no se puede cancelar en este estado")

        try:
            self.validar()
        except (ReservaError, ServicioNoDisponibleError) as exc:
            self._logger.log_error("Reserva", f"No se pudo cancelar la reserva: {exc}")
            raise ReservaError("La reserva no se puede cancelar en este estado") from exc
        else:
            self._estado = EstadoReserva.CANCELADA
            self.liberar_stock()
            self._logger.log_event("Reserva", f"Reserva cancelada para {self._cliente.nombre}")
        finally:
            self._logger.log_event("Reserva", f"Estado final: {self._estado.value}")

    def procesar(self) -> None:
        """Inicia la reserva y la pone en curso."""
        if self._estado not in {EstadoReserva.CONFIRMADA, EstadoReserva.PROCESADA}:
            raise ReservaError("La reserva debe estar confirmada para iniciar su procesamiento")
        self._estado = EstadoReserva.EN_CURSO
        self._logger.log_event("Reserva", f"Reserva iniciada para {self._cliente.nombre}")

    def completar(self) -> None:
        """Marca la reserva como finalizada desde cualquier estado activo."""
        if self._estado in {EstadoReserva.CANCELADA, EstadoReserva.FINALIZADA}:
            raise ReservaError(f"No se puede completar una reserva en estado {self._estado.value}")
        if self._estado not in {EstadoReserva.PENDIENTE, EstadoReserva.CONFIRMADA, EstadoReserva.EN_CURSO, EstadoReserva.PROCESADA}:
            raise ReservaError("La reserva no se puede completar en este estado")
        self._sync_costo_final()
        self._estado = EstadoReserva.FINALIZADA
        self.liberar_stock()
        self._logger.log_event("Reserva", f"Reserva finalizada para {self._cliente.nombre}")

    def mostrar(self) -> str:
        return f"Reserva {self.id}: {self._cliente.nombre} / {self._servicio.nombre} / {self._estado.value}"

    def to_dict(self) -> dict[str, object]:
        """Convierte la reserva a un diccionario simple para la interfaz."""
        return {
            "id": self.id,
            "cliente": self._cliente.nombre,
            "servicio": self._servicio.nombre,
            "duracion": self._duracion,
            "duracion_unit": self._servicio.duration_unit if self._servicio else "unidad",
            "estado": self._estado.value,
            "fecha": self._fecha,
            "costo_final": self._costo_final,
            "stock_disponible": self._servicio.stock_disponible if self._servicio else 0,
            "stock_total": self._servicio.stock_total if self._servicio else 0,
        }
