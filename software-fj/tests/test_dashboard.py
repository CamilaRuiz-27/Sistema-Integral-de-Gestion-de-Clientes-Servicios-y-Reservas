import unittest

from app.controllers.sistema import Sistema


class DashboardTests(unittest.TestCase):
    def test_ultima_actividad_devuelve_el_ultimo_evento(self) -> None:
        sistema = Sistema()
        sistema.registrar_historial("Clientes", "Cliente creado: Juan")
        sistema.registrar_historial("Reservas", "Reserva creada: Sala")

        self.assertEqual(sistema.obtener_ultima_actividad(), "Reserva creada: Sala")


if __name__ == "__main__":
    unittest.main()
