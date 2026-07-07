"""Servicio de negocio para clientes."""

from __future__ import annotations

from app.models.cliente import Cliente
from app.repositories.cliente_repository import ClienteRepository
from app.services.historial_service import HistorialService
from app.utils.excepciones import DocumentoDuplicadoError
from app.utils.logger import Logger


class ClienteService:
    """Encapsula las reglas de negocio alrededor de clientes."""

    def __init__(
        self,
        cliente_repository: ClienteRepository,
        historial_service: HistorialService,
        logger: Logger,
    ) -> None:
        self._cliente_repository = cliente_repository
        self._historial_service = historial_service
        self._logger = logger

    def registrar_cliente(self, nombre: str, documento: str, correo: str, telefono: str) -> Cliente:
        if self._cliente_repository.existe_documento(documento):
            self._logger.log_error("Cliente", "Documento duplicado al registrar cliente")
            raise DocumentoDuplicadoError("El documento ya existe")

        cliente = Cliente(nombre=nombre, documento=documento, correo=correo, telefono=telefono)
        self._cliente_repository.add(cliente)
        self._historial_service.registrar("Clientes", f"Cliente creado: {cliente.nombre}")
        self._logger.log_event("Cliente", f"Cliente registrado: {cliente.nombre}")
        return cliente

    def editar_cliente(self, cliente: Cliente, nombre: str, documento: str, correo: str, telefono: str) -> Cliente:
        existente = self._cliente_repository.buscar_por_documento(documento)
        if existente is not None and existente is not cliente:
            self._logger.log_error("Cliente", "Documento duplicado al editar cliente")
            raise DocumentoDuplicadoError("El documento ya existe")

        cliente.nombre = nombre
        cliente.documento = documento
        cliente.correo = correo
        cliente.telefono = telefono
        self._historial_service.registrar("Clientes", f"Cliente actualizado: {cliente.nombre}")
        self._logger.log_event("Cliente", f"Cliente actualizado: {cliente.nombre}")
        return cliente

    def eliminar_cliente(self, cliente: Cliente) -> None:
        self._cliente_repository.remove(cliente)
        self._historial_service.registrar("Clientes", f"Cliente eliminado: {cliente.nombre}")
        self._logger.log_event("Cliente", f"Cliente eliminado: {cliente.nombre}")

    def buscar_clientes(self, texto: str) -> list[Cliente]:
        return self._cliente_repository.buscar(texto)
