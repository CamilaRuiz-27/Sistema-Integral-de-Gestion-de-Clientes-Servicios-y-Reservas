import unittest

from app.auth.roles import Rol
from app.auth.usuario import Usuario
from app.repositories.usuario_repository import UsuarioRepository
from app.services.usuario_service import UsuarioService


class UserServiceTests(unittest.TestCase):
    def test_registrar_usuario_agrega_nuevo_al_final(self):
        repository = UsuarioRepository()
        service = UsuarioService(repository)

        admin = service.registrar_usuario("admin", "admin123", Rol.ADMINISTRADOR, "Administrador")
        juan = service.registrar_usuario("juan", "juan123", Rol.COLABORADOR, "Juan")

        self.assertEqual(len(repository.list()), 2)
        self.assertEqual(repository.list()[0], admin)
        self.assertEqual(repository.list()[1], juan)

        pedro = service.registrar_usuario("pedro", "pedro123", Rol.COLABORADOR, "Pedro")

        self.assertEqual(len(repository.list()), 3)
        self.assertEqual(repository.list()[-1], pedro)
        self.assertEqual(repository.list()[-2].username, "juan")

    def test_buscar_usuario_por_username(self):
        repository = UsuarioRepository([
            Usuario("maria", "maria123", Rol.COLABORADOR, "María"),
        ])
        service = UsuarioService(repository)

        usuario = service.buscar_por_username("maria")

        self.assertIsNotNone(usuario)
        self.assertEqual(usuario.nombre, "María")
