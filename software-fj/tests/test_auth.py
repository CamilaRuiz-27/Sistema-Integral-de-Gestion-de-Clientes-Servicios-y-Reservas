import unittest

from app.auth.autenticacion import Autenticacion
from app.auth.roles import Rol
from app.auth.usuario import Usuario


class AuthTests(unittest.TestCase):
    def setUp(self) -> None:
        self.autenticacion = Autenticacion()

    def test_login_admin_con_credenciales_validas(self) -> None:
        usuario = self.autenticacion.iniciar_sesion("admin", "admin123")
        self.assertIsNotNone(usuario)
        self.assertEqual(usuario.rol, Rol.ADMINISTRADOR)

    def test_login_colaborador_con_credenciales_validas(self) -> None:
        usuario = self.autenticacion.iniciar_sesion("colaborador", "user123")
        self.assertIsNotNone(usuario)
        self.assertEqual(usuario.rol, Rol.COLABORADOR)

    def test_login_fallido_no_autentica_y_mantiene_intentos(self) -> None:
        usuario = self.autenticacion.iniciar_sesion("admin", "claveincorrecta")
        self.assertIsNone(usuario)
        self.assertEqual(self.autenticacion.intentos_fallidos, 1)

    def test_colaborador_tiene_acceso_a_reportes_basicos(self) -> None:
        usuario = Usuario("colaborador", "user123", Rol.COLABORADOR, "Colaborador Demo")
        self.assertTrue(self.autenticacion.puede_acceder(usuario, "reportes"))

    def test_administrador_tiene_acceso_a_reportes(self) -> None:
        usuario = Usuario("admin", "admin123", Rol.ADMINISTRADOR, "Admin Demo")
        self.assertTrue(self.autenticacion.puede_acceder(usuario, "reportes"))


if __name__ == "__main__":
    unittest.main()
