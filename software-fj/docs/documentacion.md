# Documentación del Sistema Software FJ

## Descripción general

Software FJ es una aplicación de gestión empresarial desarrollada en Python con Tkinter. Está diseñada para administrar clientes, servicios, reservas, historial y reportes en un entorno de escritorio.

## Objetivos del sistema

- Gestionar clientes con validación de datos.
- Administrar servicios de distintos tipos con disponibilidad y stock.
- Controlar el ciclo de vida de las reservas.
- Ofrecer roles diferenciados con permisos.
- Registrar eventos y errores para auditoría.
- Mostrar métricas e historial en una interfaz visual.

## Arquitectura

El proyecto está organizado en capas claras:

- `app/models`: entidades de dominio y reglas de negocio.
- `app/repositories`: almacenamiento en memoria y búsquedas.
- `app/services`: lógica de negocio y coordinación de operaciones.
- `app/controllers`: fachada del sistema que expone operaciones.
- `app/auth`: control de autenticación, roles y permisos.
- `app/views`: interfaz Tkinter.
- `app/utils`: validaciones, excepciones personalizadas y logger.

## Modelo de dominio

### Entidades principales

- `Entidad`: clase abstracta base con identificador y fecha de creación.
- `Cliente`: representa a un cliente con nombre, documento, correo y teléfono.
- `Servicio`: clase abstracta base para servicios, con stock, precio y disponibilidad.
- `Reserva`: representa la reserva de un servicio por un cliente y controla estados.

### Servicios derivados

- `ReservaSala`: servicio para reservas de sala.
- `AlquilerEquipo`: servicio para alquiler de equipamiento.
- `AsesoriaEspecializada`: servicio con nivel y cálculo de costo específico.

## Lógica y reglas de negocio

### Servicios

- Los servicios validan nombre, precio, stock y estado.
- Gestionan stock disponible y total.
- Determinan disponibilidad según estado y stock.
- Implementan cálculo de costo polimórfico.

### Reservas

- Las reservas tienen estados como Pendiente, Confirmada, En Curso, Finalizada y Cancelada.
- El ciclo de vida está regulado por métodos `confirmar`, `cancelar`, `procesar` y `completar`.
- La reserva consume stock al crearse y lo libera al cancelarse o finalizarse.
- El costo final se sincroniza con el servicio asociado.

### Clientes

- Se valida que los datos del cliente sean correctos.
- Se detectan documentos duplicados.
- Se ofrece búsqueda parcial e insensible a mayúsculas.

## Permisos y roles

### Roles disponibles

- `Administrador`: acceso a todos los módulos, incluida la gestión de usuarios.
- `Colaborador`: acceso operativo centrado en clientes, reservas y reportes básicos.

### Control de permisos

- Los permisos se definen en `app/auth/permisos.py`.
- El acceso a cada sección de la interfaz se controla mediante el rol del usuario.

## Interfaz de usuario

- La UI está construida con Tkinter y `ttk`.
- La navegación se realiza mediante un menú lateral.
- Cada sección muestra un panel con datos y controles específicos.
- Se usan tablas (`Treeview`) para clientes, servicios, reservas, historial y usuarios.
- Se muestra un estado en la barra inferior y mensajes de validación.

## Reportes y métricas

- El dashboard muestra indicadores clave como clientes registrados, servicios disponibles, reservas activas y ingresos.
- El historial registra eventos del sistema y permite filtrado por categoría.
- Los reportes resumen información relevante para la gestión.

## Manejo de excepciones y logging

- Se usan excepciones personalizadas para validar datos y reglas de negocio.
- Los errores y eventos se registran en `app/logs/eventos.log`.
- El sistema mantiene su funcionamiento después de errores capturados.

## Ejecución

1. Asegurar Python 3.12+.
2. Ejecutar `python3 main.py`.
3. Iniciar sesión con credenciales de prueba.

### Credenciales de ejemplo

- Administrador: `admin` / `admin123`
- Colaborador: `colaborador` / `user123`

## Pruebas

Para ejecutar la suite de pruebas:

```bash
python3 -m unittest discover -s tests -v
```

## Estructura del proyecto

- `main.py`: punto de entrada.
- `app/`: código de aplicación.
- `docs/`: documentación del proyecto.
- `tests/`: pruebas unitarias.

## Consideraciones finales

Software FJ es un sistema educativo que ilustra una arquitectura por capas en Python con un dominio orientado a objetos. La aplicación está preparada para gestionar clientes, servicios y reservas con un flujo de trabajo completo y roles diferenciados.
