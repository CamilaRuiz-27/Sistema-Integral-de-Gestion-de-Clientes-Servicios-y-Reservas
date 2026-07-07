"""Excepciones personalizadas del sistema."""


class AppError(Exception):
    """Excepción base para todo el dominio de la aplicación."""


class ValidationError(AppError):
    """Errores generados por validaciones de datos."""


class DomainError(AppError):
    """Errores generados por reglas de negocio."""


class ClienteError(ValidationError):
    """Base para errores específicos de cliente."""


class ClienteInvalidoError(ClienteError):
    """Se lanza cuando los datos de un cliente son inválidos."""


class DocumentoDuplicadoError(ClienteError):
    """Se lanza cuando el documento ya existe en el sistema."""


class CorreoInvalidoError(ClienteError):
    """Se lanza cuando el correo no cumple el formato esperado."""


class TelefonoInvalidoError(ClienteError):
    """Se lanza cuando el teléfono es inválido."""


class CostoInvalidoError(ValidationError):
    """Se lanza cuando el costo de un servicio es inválido."""


class CampoVacioError(ValidationError):
    """Se lanza cuando un campo obligatorio está vacío."""


class ValorNegativoError(ValidationError):
    """Se lanza cuando un valor es negativo."""


class ServicioError(DomainError):
    """Base para errores de servicios."""


class ServicioNoDisponibleError(ServicioError):
    """Se lanza cuando el servicio no está disponible."""


class StockInsuficienteError(ServicioNoDisponibleError):
    """Se lanza cuando no hay stock suficiente para la reserva solicitada."""


class ReservaError(DomainError):
    """Se lanza cuando ocurre un problema con una reserva."""


class DuracionInvalidaError(ValidationError):
    """Se lanza cuando la duración asignada a la reserva es inválida."""


class EstadoInvalidoError(ValidationError):
    """Se lanza cuando el estado no es válido."""
