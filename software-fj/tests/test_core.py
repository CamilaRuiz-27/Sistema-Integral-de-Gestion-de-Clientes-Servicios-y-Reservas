import unittest

from app.models.cliente import Cliente
from app.models.reserva_sala import ReservaSala
from app.models.alquiler_equipo import AlquilerEquipo
from app.models.asesoria import AsesoriaEspecializada
from app.models.reserva import Reserva
from app.models.servicio import Servicio
from app.controllers.sistema import Sistema
from app.utils.excepciones import (
    ClienteInvalidoError,
    DocumentoDuplicadoError,
    CorreoInvalidoError,
    DuracionInvalidaError,
    ReservaError,
    ServicioNoDisponibleError,
)


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.sistema = Sistema()

    def test_cliente_valido_se_registra(self):
        cliente = self.sistema.registrar_cliente(
            nombre="Ana Torres",
            documento="12345678",
            correo="ana@example.com",
            telefono="987654321",
        )
        self.assertEqual(cliente.documento, "12345678")
        self.assertEqual(len(self.sistema.clientes), 1)

    def test_documento_duplicado_lanza_excepcion(self):
        self.sistema.registrar_cliente(
            nombre="Ana Torres",
            documento="12345678",
            correo="ana@example.com",
            telefono="987654321",
        )
        with self.assertRaises(DocumentoDuplicadoError):
            self.sistema.registrar_cliente(
                nombre="Luis Perez",
                documento="12345678",
                correo="luis@example.com",
                telefono="912345678",
            )

    def test_correo_invalido_lanza_excepcion(self):
        with self.assertRaises(CorreoInvalidoError):
            Cliente(nombre="Ana", documento="11111111", correo="correo-malo", telefono="123")

    def test_reserva_se_confirma_y_registra(self):
        cliente = self.sistema.registrar_cliente(
            nombre="Ana Torres",
            documento="12345678",
            correo="ana@example.com",
            telefono="987654321",
        )
        servicio = ReservaSala(nombre="Sala de juntas", precio_base=100.0, disponible=True)
        self.sistema.servicios.append(servicio)
        reserva = self.sistema.crear_reserva(cliente, servicio, duracion=2)
        reserva.confirmar()
        self.assertEqual(reserva.estado, "Confirmada")
        self.assertEqual(len(self.sistema.reservas), 1)

    def test_reserva_invalida_no_puede_confirmar(self):
        cliente = self.sistema.registrar_cliente(
            nombre="Ana Torres",
            documento="12345678",
            correo="ana@example.com",
            telefono="987654321",
        )
        servicio = AlquilerEquipo(nombre="Portátil", precio_base=50.0, disponible=True)
        self.sistema.servicios.append(servicio)
        with self.assertRaises(DuracionInvalidaError):
            self.sistema.crear_reserva(cliente, servicio, duracion=0)

    def test_servicio_deshabilitado_no_permite_reserva(self):
        cliente = self.sistema.registrar_cliente(
            nombre="Ana Torres",
            documento="12345678",
            correo="ana@example.com",
            telefono="987654321",
        )
        servicio = ReservaSala(nombre="Sala de juntas", precio_base=100.0, disponible=False)
        self.sistema.servicios.append(servicio)
        with self.assertRaises(ServicioNoDisponibleError):
            self.sistema.crear_reserva(cliente, servicio, duracion=2)

    def test_historial_registra_eventos(self):
        self.sistema.registrar_historial("Clientes", "Cliente creado")
        self.assertGreaterEqual(len(self.sistema.historial), 1)

    def test_buscar_clientes_por_nombre_documento_correo_y_telefono(self):
        cliente = self.sistema.registrar_cliente(
            nombre="Juan Carlos Pérez",
            documento="12345678",
            correo="juan.carlos@example.com",
            telefono="987654321",
        )
        self.sistema.registrar_cliente(
            nombre="María López",
            documento="87654321",
            correo="maria@example.com",
            telefono="123456789",
        )

        self.assertIn(cliente, self.sistema.buscar_clientes("juan"))
        self.assertIn(cliente, self.sistema.buscar_clientes("JUAN"))
        self.assertIn(cliente, self.sistema.buscar_clientes("12345678"))
        self.assertIn(cliente, self.sistema.buscar_clientes("example.com"))
        self.assertIn(cliente, self.sistema.buscar_clientes("654321"))
        self.assertEqual(len(self.sistema.buscar_clientes("   ")), 2)

    def test_buscar_clientes_por_documento_con_separadores(self):
        cliente = self.sistema.registrar_cliente(
            nombre="Carlos Mendoza",
            documento="12345678",
            correo="carlos@example.com",
            telefono="987654321",
        )

        self.assertIn(cliente, self.sistema.buscar_clientes("12 345678"))
        self.assertIn(cliente, self.sistema.buscar_clientes("123-45678"))

    def test_completar_reserva_calcula_ingreso_para_todos_los_servicios(self):
        cliente = self.sistema.registrar_cliente(
            nombre="Ana Torres",
            documento="12345683",
            correo="ana3@example.com",
            telefono="987654323",
        )
        pruebas = [
            (ReservaSala(nombre="Sala de juntas", precio_base=100.0, disponible=True), 2, 200.0),
            (AlquilerEquipo(nombre="Portátil", precio_base=50.0, disponible=True), 3, 150.0),
            (AsesoriaEspecializada(nombre="Asesoría legal", precio_base=80.0, disponible=True, nivel=2), 2, 320.0),
        ]

        for servicio, duracion, esperado in pruebas:
            self.sistema.servicios.append(servicio)
            reserva = self.sistema.crear_reserva(cliente, servicio, duracion=duracion)
            reserva.completar()
            self.assertEqual(reserva.costo_final, esperado)
            self.assertEqual(reserva.ingreso_generado, esperado)

    def test_historial_filtra_por_categoria_usuarios(self):
        self.sistema.registrar_historial("Sistema", "Usuario autenticado")
        resultados = self.sistema.obtener_historial("Usuarios")

        self.assertEqual(len(resultados), 1)
        self.assertEqual(resultados[0]["categoria"], "Sistema")

    def test_reserva_usa_polimorfismo_para_calcular_costo(self):
        class ServicioDemo(Servicio):
            def calcular_costo(self, duracion: float = 1, descuento: float = 0.0, impuesto: float = 0.0) -> float:
                return round(duracion * 7.5, 2)

            def descripcion(self) -> str:
                return "Servicio demo"

        cliente = self.sistema.registrar_cliente(
            nombre="Ana Torres",
            documento="12345679",
            correo="ana2@example.com",
            telefono="987654322",
        )
        servicio = ServicioDemo(nombre="Demo", precio_base=2.0, disponible=True)
        self.sistema.servicios.append(servicio)
        reserva = self.sistema.crear_reserva(cliente, servicio, duracion=2)
        reserva.confirmar()

        self.assertEqual(reserva.costo_final, 15.0)

    def test_cancelar_reserva_rehabilita_servicio(self):
        cliente = self.sistema.registrar_cliente(
            nombre="Luis Perez",
            documento="12345680",
            correo="luis2@example.com",
            telefono="912345679",
        )
        servicio = ReservaSala(nombre="Sala de juntas", precio_base=100.0, disponible=True)
        self.sistema.servicios.append(servicio)
        reserva = self.sistema.crear_reserva(cliente, servicio, duracion=2)
        reserva.confirmar()
        reserva.cancelar()

        self.assertEqual(reserva.estado, "Cancelada")
        self.assertTrue(servicio.disponible)

    def test_completar_reserva_desde_estado_pendiente(self):
        cliente = self.sistema.registrar_cliente(
            nombre="Carla Ruiz",
            documento="12345681",
            correo="carla@example.com",
            telefono="912345680",
        )
        servicio = ReservaSala(nombre="Sala ejecutiva", precio_base=120.0, disponible=True)
        self.sistema.servicios.append(servicio)
        reserva = self.sistema.crear_reserva(cliente, servicio, duracion=3)

        reserva.completar()

        self.assertEqual(reserva.estado, "Finalizada")

    def test_completar_reserva_desde_estado_procesada(self):
        cliente = self.sistema.registrar_cliente(
            nombre="Carla Ruiz",
            documento="12345681",
            correo="carla@example.com",
            telefono="912345680",
        )
        servicio = ReservaSala(nombre="Sala ejecutiva", precio_base=120.0, disponible=True)
        self.sistema.servicios.append(servicio)
        reserva = self.sistema.crear_reserva(cliente, servicio, duracion=3)
        reserva.confirmar()
        reserva.procesar()
        reserva.completar()

        self.assertEqual(reserva.estado, "Finalizada")

    def test_stock_no_permite_reservas_excedentes(self):
        cliente = self.sistema.registrar_cliente(
            nombre="Marta Vega",
            documento="12345682",
            correo="marta@example.com",
            telefono="912345681",
        )
        servicio = ReservaSala(nombre="Sala pequeña", precio_base=90.0, disponible=True, stock_total=1)
        self.sistema.servicios.append(servicio)

        self.sistema.crear_reserva(cliente, servicio, duracion=1)

        with self.assertRaises(ServicioNoDisponibleError):
            self.sistema.crear_reserva(cliente, servicio, duracion=1)


if __name__ == "__main__":
    unittest.main()
