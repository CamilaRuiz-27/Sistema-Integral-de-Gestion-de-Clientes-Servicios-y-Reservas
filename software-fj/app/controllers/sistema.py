"""Controlador central del sistema de gestión."""

from __future__ import annotations

from typing import Any

from app.auth.roles import Rol
from app.auth.usuario import Usuario
from app.controllers.usuarios_controller import UsuarioController
from app.models.cliente import Cliente
from app.models.reserva import Reserva
from app.models.servicio import Servicio
from app.repositories.cliente_repository import ClienteRepository
from app.repositories.reserva_repository import ReservaRepository
from app.repositories.servicio_repository import ServicioRepository
from app.repositories.usuario_repository import UsuarioRepository
from app.services.cliente_service import ClienteService
from app.services.dashboard_service import DashboardService
from app.services.historial_service import HistorialService
from app.services.reserva_service import ReservaService
from app.services.servicio_service import ServicioService
from app.services.usuario_service import UsuarioService
from app.utils.logger import get_logger


class Sistema:
    """Fachada principal que delega en servicios y repositorios."""

    def __init__(self) -> None:
        self.clientes: list[Cliente] = []
        self.reservas: list[Reserva] = []
        self.servicios: list[Servicio] = []
        self.historial: list[dict[str, str]] = []
        self.logger = get_logger()

        self.cliente_repository = ClienteRepository(self.clientes)
        self.servicio_repository = ServicioRepository(self.servicios)
        self.reserva_repository = ReservaRepository(self.reservas)
        self.usuario_repository = UsuarioRepository([
            Usuario("admin", "admin123", Rol.ADMINISTRADOR, "Administrador Demo"),
            Usuario("colaborador", "user123", Rol.COLABORADOR, "Colaborador Demo"),
        ])

        self.historial_service = HistorialService(self.historial, self.logger)
        self.cliente_service = ClienteService(self.cliente_repository, self.historial_service, self.logger)
        self.servicio_service = ServicioService(self.servicio_repository, self.historial_service, self.logger)
        self.usuario_service = UsuarioService(self.usuario_repository)
        self.usuario_controller = UsuarioController(self.usuario_service)
        self.reserva_service = ReservaService(
            self.reserva_repository,
            self.servicio_repository,
            self.historial_service,
            self.logger,
        )
        self.dashboard_service = DashboardService(
            self.cliente_repository,
            self.servicio_repository,
            self.reserva_repository,
        )

    def registrar_historial(self, categoria: str, detalle: str) -> dict[str, str]:
        return self.historial_service.registrar(categoria, detalle)

    def obtener_historial(self, filtro: str | None = None) -> list[dict[str, str]]:
        return self.historial_service.obtener(filtro)

    def obtener_ultima_actividad(self) -> str:
        return self.historial_service.ultima_actividad()

    def registrar_cliente(self, nombre: str, documento: str, correo: str, telefono: str) -> Cliente:
        return self.cliente_service.registrar_cliente(nombre, documento, correo, telefono)

    def editar_cliente(self, cliente: Cliente, nombre: str, documento: str, correo: str, telefono: str) -> Cliente:
        return self.cliente_service.editar_cliente(cliente, nombre, documento, correo, telefono)

    def eliminar_cliente(self, cliente: Cliente) -> None:
        self.cliente_service.eliminar_cliente(cliente)

    def agregar_servicio(self, servicio: Servicio) -> Servicio:
        return self.servicio_service.agregar_servicio(servicio)

    def editar_servicio(self, servicio: Servicio, nombre: str, precio_base: float, disponible: bool, stock_total: int | None = None) -> Servicio:
        return self.servicio_service.editar_servicio(servicio, nombre, precio_base, disponible, stock_total)

    def eliminar_servicio(self, servicio: Servicio) -> None:
        self.servicio_service.eliminar_servicio(servicio)

    def cambiar_estado_servicio(self, servicio: Servicio, disponible: bool) -> Servicio:
        return self.servicio_service.cambiar_estado_servicio(servicio, disponible)

    def crear_reserva(self, cliente: Cliente, servicio: Servicio, duracion: float) -> Reserva:
        return self.reserva_service.crear_reserva(cliente, servicio, duracion)

    def confirmar_reserva(self, reserva: Reserva) -> Reserva:
        return self.reserva_service.confirmar_reserva(reserva)

    def cancelar_reserva(self, reserva: Reserva) -> Reserva:
        return self.reserva_service.cancelar_reserva(reserva)

    def completar_reserva(self, reserva: Reserva) -> Reserva:
        return self.reserva_service.completar_reserva(reserva)

    def registrar_usuario(self, username: str, password: str, rol: Rol, nombre: str) -> Usuario:
        return self.usuario_controller.registrar_usuario(username, password, rol, nombre)

    def listar_usuarios(self) -> list[Usuario]:
        return self.usuario_controller.listar_usuarios()

    def buscar_clientes(self, texto: str) -> list[Cliente]:
        return self.cliente_service.buscar_clientes(texto)

    def buscar_reservas(self, texto: str) -> list[Reserva]:
        return self.reserva_service.buscar_reservas(texto)

    def obtener_reportes(self) -> dict[str, Any]:
        return self.dashboard_service.obtener_reportes()

    def simular_operaciones(self) -> None:
        """Genera datos de ejemplo para demostrar el funcionamiento del sistema."""
        try:
            self.registrar_cliente("Ana Torres", "12345678", "ana@example.com", "987654321")
            self.registrar_cliente("Luis Pérez", "87654321", "luis@example.com", "912345678")
            from app.models.alquiler_equipo import AlquilerEquipo
            from app.models.asesoria import AsesoriaEspecializada
            from app.models.reserva_sala import ReservaSala

            self.agregar_servicio(ReservaSala(
                nombre="Sala de juntas",
                precio_base=100.0,
                disponible=True,
                detalle="Sala para 10 personas con equipamiento",
            ))
            self.agregar_servicio(AlquilerEquipo(
                nombre="Portátil",
                precio_base=50.0,
                disponible=True,
                detalle="Laptop profesional con especificaciones altas",
            ))
            self.agregar_servicio(AsesoriaEspecializada(
                nombre="Asesoría legal",
                precio_base=80.0,
                disponible=True,
                nivel=2,
                detalle="Asesoramiento en derecho corporativo",
            ))
            self.crear_reserva(self.clientes[0], self.servicios[0], 2)
            self.crear_reserva(self.clientes[1], self.servicios[1], 3)
            self.confirmar_reserva(self.reservas[0])
            self.confirmar_reserva(self.reservas[1])
            self.reservas[0].procesar()
            self.cancelar_reserva(self.reservas[1])
            self.registrar_historial("Sistema", "Se completaron las operaciones de demostración")
        except Exception as exc:
            self.logger.log_exception("Simulación", "Error en la simulación", exc)
