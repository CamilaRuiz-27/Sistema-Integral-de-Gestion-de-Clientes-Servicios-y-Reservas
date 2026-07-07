# Software FJ

Software FJ es una aplicación de escritorio desarrollada en Python con Tkinter para la gestión operativa de clientes, servicios, reservas, usuarios y reportes. El proyecto está orientado a demostrar una arquitectura por capas, reglas de negocio claras y una interfaz funcional para entornos locales.

## Descripción general

Software FJ permite controlar de forma centralizada las operaciones básicas de una pequeña organización o centro de servicios. La aplicación ofrece:

- Gestión de clientes con validación de datos.
- Administración de servicios con disponibilidad y stock.
- Creación y seguimiento del ciclo de vida de reservas.
- Autenticación simulada con roles y permisos.
- Historial de eventos y métricas básicas en un dashboard.

## Objetivo del proyecto

Proporcionar una solución de escritorio sencilla, mantenible y extensible para la gestión de operaciones comerciales, sin depender de una base de datos externa. El sistema almacena los datos en memoria y está pensado como una base sólida para futuras integraciones.

## Características principales

- Interfaz gráfica desarrollada con Tkinter y ttk.
- Autenticación con roles de Administrador y Colaborador.
- Validaciones de negocio para clientes, servicios y reservas.
- Manejo de excepciones personalizadas y logging persistente.
- Dashboard con indicadores operativos básicos.
- Pruebas unitarias automatizadas para validar reglas importantes.

## Arquitectura

El proyecto está organizado siguiendo una estructura modular por capas:

- app/models: entidades de dominio y reglas de negocio.
- app/repositories: almacenamiento en memoria y búsquedas.
- app/services: lógica de servicio y coordinación de operaciones.
- app/controllers: fachada principal del sistema.
- app/auth: autenticación, roles y permisos.
- app/views: interfaz gráfica.
- app/utils: validaciones, excepciones y logger.
- tests: suite de pruebas unitarias.

## Estructura del proyecto

- main.py: punto de entrada de la aplicación.
- app/: código principal de la aplicación.
- docs/: documentación técnica y funcional.
- tests/: pruebas unitarias.
- app/logs/eventos.log: registro persistente de eventos y errores.

## Requisitos

- Python 3.12 o superior.
- Tkinter disponible en la instalación de Python.
- Entorno virtual recomendado para evitar conflictos de dependencias.

## Instalación

1. Clonar o descargar este repositorio.
2. Ingresar al directorio del proyecto.
3. Crear y activar un entorno virtual (opcional, pero recomendado).
4. Ejecutar la aplicación con:

```bash
python3 main.py
```

## Ejecución

Una vez iniciada la aplicación, puede ingresar con las credenciales de prueba:

- Administrador: admin / admin123
- Colaborador: colaborador / user123

## Pruebas

Para ejecutar la suite de pruebas:

```bash
python3 -m unittest discover -s tests -v
```

## Manejo de calidad

El proyecto incorpora buenas prácticas de desarrollo orientadas a la mantenibilidad:

- Separación de responsabilidades por capas.
- Uso de clases y objetos para modelar el dominio.
- Excepciones específicas para reglas de negocio.
- Registro de eventos para auditoría y seguimiento.
- Cobertura de pruebas para módulos clave.

## Notas de diseño

- El sistema no utiliza una base de datos externa; los datos se mantienen en memoria durante la ejecución.
- Está preparado para evolucionar hacia persistencia real en archivos, JSON o una base de datos.
- La arquitectura actual facilita la incorporación de nuevas funcionalidades sin romper el flujo existente.

## Documentación adicional

- Documentación general: docs/documentacion.md

