"""Interfaz gráfica principal en Tkinter para el sistema de gestión."""

from __future__ import annotations

from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk
import os

from app.auth.autenticacion import Autenticacion
from app.auth.permisos import PERMISOS_POR_ROL
from app.auth.roles import Rol
from app.auth.usuario import Usuario
from app.controllers.sistema import Sistema
from app.models.alquiler_equipo import AlquilerEquipo
from app.models.asesoria import AsesoriaEspecializada
from app.models.cliente import Cliente
from app.models.reserva import Reserva
from app.models.reserva_sala import ReservaSala
from app.models.servicio import Servicio
from app.utils.excepciones import (
    ClienteInvalidoError,
    CorreoInvalidoError,
    DocumentoDuplicadoError,
    ReservaError,
    ServicioNoDisponibleError,
    TelefonoInvalidoError,
)
from app.utils.validaciones import validar_correo, validar_documento, validar_nombre
from app.views.theme import apply_global_theme


class SoftwareFJApp:
    """Aplicación empresarial con una única ventana y secciones por procesos."""

    def __init__(self, root: tk.Tk, sistema: Sistema) -> None:
        self.root = root
        self.sistema = sistema
        self.auth = Autenticacion(usuarios_repository=self.sistema.usuario_repository)
        self.version = "3.0"
        self.seccion_actual = "login"
        self.usuario_actual: Usuario | None = None
        self.client_editing_client: Cliente | None = None
        self.catalog_editing_service: Servicio | None = None
        self.service_editing_service: Servicio | None = None
        self.reservation_editing_reserva: Reserva | None = None

        self.root.title("Software ERP de Gestión Empresarial")
        self.root.geometry("1400x860")
        self.root.minsize(1200, 760)
        self.root.configure(bg="#f3f6fb")
        self._configurar_estilo()
        self.logo_image = self._load_logo()
        self._crear_layout()
        self.root.bind("<Return>", self._submit_current_action)
        self.root.bind("<Escape>", self._cancel_current_action)
        self._mostrar_login()
        self._update_clock()

    def _configurar_estilo(self) -> None:
        apply_global_theme(self.root)
        self.root.option_add("*TCombobox*Listbox*SelectBackground", "#dbeafe")
        self.root.option_add("*TCombobox*Listbox*SelectForeground", "#12314b")

    def _load_logo(self):
        """Carga el logo desde assets/images/logo.png si existe, devuelve PhotoImage o None."""
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        posibles = [
            os.path.join(root_dir, "app", "assets", "images", "logo.png"),
            os.path.join(root_dir, "assets", "images", "logo.png"),
        ]
        for path in posibles:
            if not os.path.exists(path):
                continue
            try:
                try:
                    from PIL import Image, ImageTk
                except ImportError:
                    img = tk.PhotoImage(file=path)
                    return img
                image = Image.open(path)
                max_width, max_height = 160, 48
                image.thumbnail((max_width, max_height), Image.LANCZOS)
                return ImageTk.PhotoImage(image)
            except Exception:
                continue
        return None

    def _aplicar_estilo_boton(self, boton: ttk.Button, style: str = "Secondary.TButton") -> None:
        boton.configure(style=style)
        boton.configure(cursor="hand2")

    def _submit_current_action(self, event=None) -> None:
        if self.seccion_actual == "login":
            self._iniciar_sesion()
        elif self.seccion_actual == "clientes":
            self._guardar_cliente()
        elif self.seccion_actual == "catalogo":
            self._guardar_catalogo()
        elif self.seccion_actual == "servicios":
            self._guardar_servicio_gestion()
        elif self.seccion_actual == "reservas":
            self._crear_reserva()

    def _cancel_current_action(self, event=None) -> None:
        if self.seccion_actual == "login":
            self.login_password_var.set("")
        elif self.seccion_actual == "clientes":
            self._limpiar_cliente_form()
        elif self.seccion_actual == "catalogo":
            self._limpiar_catalogo()
        elif self.seccion_actual == "servicios" and hasattr(self, "service_editing_service"):
            self.service_editing_service = None
            if hasattr(self, "service_price_var"):
                self.service_price_var.set("1.0")
                self.service_status_var.set("Sin selección")

    def _crear_layout(self) -> None:
        self.root.grid_columnconfigure(0, weight=0)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_rowconfigure(2, weight=0)

        sidebar = ttk.Frame(self.root, padding=22, style="Sidebar.TFrame")
        sidebar.grid(row=0, column=0, rowspan=3, sticky="nsew")
        sidebar.grid_columnconfigure(0, weight=1)

        ttk.Label(sidebar, text="Software ERP de Gestión Empresarial", style="SidebarTitle.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 6))
        ttk.Label(sidebar, text="Clientes, servicios, reservas y reportes", style="SidebarSubtitle.TLabel").grid(row=1, column=0, sticky="w", pady=(0, 20))

        self.menu_buttons: dict[str, ttk.Button] = {}
        self.sidebar_buttons_frame = ttk.Frame(sidebar, style="Sidebar.TFrame")
        self.sidebar_buttons_frame.grid(row=2, column=0, sticky="ew")
        self._actualizar_menu_lateral()

        header = ttk.Frame(self.root, padding=(20, 16), style="Card.TFrame")
        header.grid(row=0, column=1, sticky="nsew")
        header.grid_columnconfigure(0, weight=1)
        header.grid_columnconfigure(1, weight=0)
        if self.logo_image:
            logo_lbl = ttk.Label(header, image=self.logo_image, style="Card.TFrame")
            logo_lbl.image = self.logo_image
            logo_lbl.grid(row=0, column=0, sticky="w")
            ttk.Label(header, text="Software ERP", style="Header.TLabel", foreground="#0f172a").grid(row=0, column=1, sticky="w", padx=(8,0))
        else:
            ttk.Label(header, text="Software ERP", style="Header.TLabel", foreground="#0f172a").grid(row=0, column=0, sticky="w")
        self.header_meta = ttk.Label(header, text="Gestión empresarial · reservas · reportes", foreground="#2563eb", font=("Segoe UI", 10, "bold"))
        self.header_meta.grid(row=1, column=0, sticky="w", pady=(6, 0))
        self.header_user_label = ttk.Label(header, text="", foreground="#56708f")
        self.header_user_label.grid(row=1, column=1, sticky="e", pady=(6, 0))
        self.header_role_label = ttk.Label(header, text="", foreground="#56708f")
        self.header_role_label.grid(row=2, column=0, sticky="w", pady=(2, 0))
        self.clock_label = ttk.Label(header, text="", foreground="#56708f")
        self.clock_label.grid(row=2, column=1, sticky="e", pady=(2, 0))

        self.content_body = ttk.Frame(self.root, padding=20, style="Card.TFrame")
        self.content_body.grid(row=1, column=1, sticky="nsew")
        self.content_body.grid_columnconfigure(0, weight=1)
        self.content_body.grid_rowconfigure(0, weight=1)

        self.status_bar = ttk.Frame(self.root, padding=(16, 8), style="Status.TFrame")
        self.status_bar.grid(row=2, column=1, sticky="ew")
        self.status_bar.grid_columnconfigure(0, weight=1)
        self.status_bar.grid_columnconfigure(1, weight=0)
        self.status_label = ttk.Label(self.status_bar, text="Listo para operar", foreground="#35536f")
        self.status_label.grid(row=0, column=0, sticky="w")
        self.footer_label = ttk.Label(self.status_bar, text=f"Versión {self.version}", style="Footer.TLabel")
        self.footer_label.grid(row=0, column=1, sticky="e")

    def _navegar(self, seccion: str) -> None:
        if seccion == "logout":
            self._cerrar_sesion()
            return
        if seccion == "salir":
            self._confirmar_salida()
            return
        self._mostrar_seccion(seccion)

    def _actualizar_menu_lateral(self) -> None:
        if not hasattr(self, "sidebar_buttons_frame"):
            return
        for child in self.sidebar_buttons_frame.winfo_children():
            child.destroy()
        self.menu_buttons = {}
        if self.usuario_actual is None:
            return
        opciones: list[tuple[str, str, str]] = [
            ("Inicio", "dashboard", "🏠"),
            ("Clientes", "clientes", "👥"),
            ("Servicios", "servicios", "🛠"),
            ("Reservas", "reservas", "📅"),
            ("Reportes", "reportes", "📈"),
            ("Historial", "historial", "📝"),
            ("Usuarios", "usuarios", "👤"),
            ("Roles", "roles", "🔐"),
            ("Configuración", "configuracion", "⚙️"),
            ("Cerrar sesión", "logout", "🔒"),
        ]
        visible_opciones = [
            (f"{icon} {label}", key)
            for label, key, icon in opciones
            if key == "logout" or self.auth.puede_acceder(self.usuario_actual, key)
        ]
        for index, (text, key) in enumerate(visible_opciones):
            btn = ttk.Button(self.sidebar_buttons_frame, text=text, command=lambda section=key: self._navegar(section), style="Sidebar.TButton", width=24)
            self._aplicar_estilo_boton(btn, "Sidebar.TButton")
            btn.grid(row=index, column=0, pady=4, sticky="ew")
            self.menu_buttons[key] = btn

    def _mostrar_login(self) -> None:
        self.seccion_actual = "login"
        self._resaltar_menu("")
        for child in self.content_body.winfo_children():
            child.destroy()
        panel = ttk.Frame(self.content_body, padding=28)
        panel.pack(fill="both", expand=True)
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(0, weight=1)

        card = ttk.LabelFrame(panel, text="Inicio de sesión", padding=(24, 24))
        card.grid(row=0, column=0, sticky="nsew")
        card.grid_columnconfigure(1, weight=1)
        if self.logo_image:
            logo_card = ttk.Label(card, image=self.logo_image, style="Card.TFrame")
            logo_card.image = self.logo_image
            logo_card.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))
        ttk.Label(card, text="Software FJ", style="Header.TLabel").grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 8))
        ttk.Label(card, text="Acceso empresarial seguro", foreground="#56708f").grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 16))
        ttk.Label(card, text="Nombre de usuario").grid(row=3, column=0, sticky="w", padx=4, pady=6)
        self.login_username_var = tk.StringVar(value="admin")
        ttk.Entry(card, textvariable=self.login_username_var, width=28).grid(row=3, column=1, sticky="ew", padx=4, pady=6)
        ttk.Label(card, text="Contraseña").grid(row=4, column=0, sticky="w", padx=4, pady=6)
        self.login_password_var = tk.StringVar()
        ttk.Entry(card, textvariable=self.login_password_var, width=28, show="*").grid(row=4, column=1, sticky="ew", padx=4, pady=6)
        ttk.Button(card, text="Iniciar sesión", command=self._iniciar_sesion, style="Accent.TButton").grid(row=5, column=0, columnspan=2, sticky="ew", pady=(16, 12))
        ttk.Button(card, text="Salir", command=self._confirmar_salida, style="Ghost.TButton").grid(row=6, column=0, columnspan=2, sticky="ew")

        info = ttk.LabelFrame(panel, text="Usuarios de prueba", padding=(16, 12))
        info.grid(row=0, column=1, sticky="nsew", padx=(16, 0))
        ttk.Label(info, text="Administrador\nUsuario: admin\nContraseña: admin123", justify="left").pack(anchor="w", pady=(0, 8))
        ttk.Label(info, text="Colaborador\nUsuario: colaborador\nContraseña: user123", justify="left").pack(anchor="w")
        self._set_status("Ingrese sus credenciales para continuar", "info")
        self._actualizar_barra_superior()

    def _mostrar_seccion(self, seccion: str) -> None:
        if self.usuario_actual is None:
            self._mostrar_login()
            return
        if not self.auth.puede_acceder(self.usuario_actual, seccion):
            self._registrar_intento_sin_permiso(seccion)
            self._set_status("No tiene permisos para realizar esta acción.", "warning")
            self._mostrar_seccion("dashboard")
            return
        self.seccion_actual = seccion
        self._resaltar_menu(seccion)
        for child in self.content_body.winfo_children():
            child.destroy()

        if seccion == "dashboard":
            self._render_dashboard()
        elif seccion == "clientes":
            self._render_clientes()
        elif seccion == "catalogo":
            self._render_catalogo_servicios()
        elif seccion == "servicios":
            self._render_gestion_servicios()
        elif seccion == "reservas":
            self._render_reservas()
        elif seccion == "historial":
            self._render_historial()
        elif seccion == "reportes":
            self._render_reportes()
        elif seccion == "usuarios":
            self._render_usuarios()
        elif seccion == "roles":
            self._render_roles()
        else:
            self._render_configuracion()

    def _resaltar_menu(self, seccion: str) -> None:
        for button in self.menu_buttons.values():
            button.state(["!pressed"])
        if seccion in self.menu_buttons:
            self.menu_buttons[seccion].state(["pressed"])

    def _actualizar_barra_superior(self) -> None:
        if self.usuario_actual is None:
            self.header_user_label.configure(text="")
            self.header_role_label.configure(text="")
            return
        self.header_user_label.configure(text=self.usuario_actual.nombre)
        self.header_role_label.configure(text=self.usuario_actual.rol.value)

    def _iniciar_sesion(self) -> None:
        usuario = self.auth.iniciar_sesion(self.login_username_var.get().strip(), self.login_password_var.get())
        if usuario is None:
            self.login_password_var.set("")
            self._set_status("Credenciales inválidas. Intente nuevamente.", "warning")
            self.sistema.registrar_historial("Errores", "Intento de inicio de sesión fallido")
            return
        self.usuario_actual = usuario
        self.sistema.registrar_historial("Usuarios", f"Inicio de sesión: {usuario.nombre} ({usuario.rol.value})")
        self._actualizar_barra_superior()
        self._actualizar_menu_lateral()
        self._mostrar_seccion("dashboard")
        self._set_status(f"Bienvenido, {usuario.nombre}", "success")

    def _cerrar_sesion(self) -> None:
        if self.usuario_actual is not None:
            self.sistema.registrar_historial("Usuarios", f"Cierre de sesión: {self.usuario_actual.nombre} ({self.usuario_actual.rol.value})")
        self.usuario_actual = None
        self._actualizar_barra_superior()
        self._actualizar_menu_lateral()
        self._mostrar_login()
        self._set_status("Sesión cerrada", "warning")

    def _registrar_intento_sin_permiso(self, seccion: str) -> None:
        if self.usuario_actual is None:
            return
        self.sistema.registrar_historial("Errores", f"Intento sin permisos por {self.usuario_actual.nombre}: {seccion}")

    def _verificar_permiso(self, permiso: str, accion: str | None = None) -> bool:
        if self.usuario_actual is None:
            self._set_status("Debe iniciar sesión para continuar", "warning")
            return False
        if self.auth.puede_acceder(self.usuario_actual, permiso):
            return True
        self._registrar_intento_sin_permiso(accion or permiso)
        self._set_status("No tiene permisos para realizar esta acción.", "warning")
        return False

    def _update_clock(self) -> None:
        self.clock_label.configure(text=datetime.now().strftime("%d/%m/%Y  %H:%M:%S"))
        self.root.after(1000, self._update_clock)

    def _set_status(self, message: str, kind: str = "info") -> None:
        self.status_label.configure(text=message)
        if kind == "success":
            self.status_label.configure(foreground="#2f855a")
        elif kind == "warning":
            self.status_label.configure(foreground="#c05621")
        elif kind == "error":
            self.status_label.configure(foreground="#c53030")
        else:
            self.status_label.configure(foreground="#35536f")

    def _render_dashboard(self) -> None:
        panel = ttk.Frame(self.content_body, padding=20)
        panel.pack(fill="both", expand=True)
        for index in range(3):
            panel.grid_columnconfigure(index, weight=1)
        for index in range(4):
            panel.grid_rowconfigure(index, weight=1)

        bienvenida = ttk.Frame(panel, padding=(18, 18), style="Card.TFrame")
        bienvenida.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 18))
        bienvenida.grid_columnconfigure(0, weight=1)
        ttk.Label(bienvenida, text="Panel ejecutivo", style="Header.TLabel").grid(row=0, column=0, sticky="w")
        subtitulo = "Visión estratégica del negocio" if self.usuario_actual and self.usuario_actual.rol == Rol.ADMINISTRADOR else "Resumen operativo para tu jornada"
        ttk.Label(bienvenida, text=subtitulo, foreground="#56708f").grid(row=1, column=0, sticky="w", pady=(8, 0))
        if self.usuario_actual is not None:
            detalles = f"Usuario: {self.usuario_actual.nombre} · Rol: {self.usuario_actual.rol.value}"
            ttk.Label(bienvenida, text=detalles, foreground="#56708f").grid(row=2, column=0, sticky="w", pady=(6, 0))

        reporte = self.sistema.obtener_reportes()
        activos = sum(1 for cliente in self.sistema.clientes if cliente.estado == "Activo")
        metrics = [
            ("Clientes registrados", reporte["clientes"], "#2563eb", "👥"),
            ("Clientes activos", activos, "#1d4ed8", "✅"),
            ("Servicios registrados", reporte["servicios"], "#0f766e", "🧾"),
            ("Servicios disponibles", reporte["servicios_disponibles"], "#2f855a", "✔️"),
            ("Reservas pendientes", reporte.get("reservas_pendientes", 0), "#f59e0b", "⏳"),
            ("Reservas confirmadas", reporte.get("reservas_en_curso", 0), "#8b5cf6", "📌"),
            ("Reservas finalizadas", reporte.get("reservas_finalizadas", 0), "#22c55e", "🏁"),
            ("Reservas canceladas", reporte["reservas_canceladas"], "#ef4444", "❌"),
            ("Ingresos acumulados", f"${reporte.get('ingresos_acumulados', 0):.2f}", "#16a34a", "💰"),
        ]
        for index, (text, value, color, icon) in enumerate(metrics):
            card = ttk.Frame(panel, padding=16, style="Card.TFrame")
            row = 1 + (index // 3)
            column = index % 3
            card.grid(row=row, column=column, padx=8, pady=8, sticky="nsew")
            ttk.Label(card, text=f"{icon} {text}", style="Section.TLabel").pack(anchor="w")
            ttk.Label(card, text=str(value), font=("Segoe UI", 18, "bold"), foreground=color).pack(anchor="w", pady=(12, 0))

        activity = ttk.Frame(panel, padding=16, style="Card.TFrame")
        activity.grid(row=4, column=0, columnspan=3, sticky="nsew", pady=(8, 0))
        ttk.Label(activity, text="Última actividad", style="Section.TLabel").pack(anchor="w")
        event_text = self.sistema.obtener_ultima_actividad()
        if self.usuario_actual and self.usuario_actual.rol == Rol.COLABORADOR:
            ultimas_reservas = [reserva for reserva in self.sistema.reservas if reserva.estado in {"Pendiente", "Confirmada"}]
            event_text = (
                "No hay reservas recientes" if not ultimas_reservas else
                "\n".join([f"{reserva.cliente.nombre} - {reserva.servicio.nombre} ({reserva.estado})" for reserva in ultimas_reservas[-5:]])
            )
        ttk.Label(activity, text=event_text, foreground="#35536f", wraplength=980).pack(anchor="w", pady=(10, 0))

    def _render_clientes(self) -> None:
        panel = ttk.Frame(self.content_body, padding=12)
        panel.pack(fill="both", expand=True)
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=1)

        left = ttk.LabelFrame(panel, text="Datos del cliente", padding=(12, 12))
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 12))
        left.grid_columnconfigure(1, weight=1)
        ttk.Label(left, text="Nombre completo").grid(row=0, column=0, sticky="w", padx=4, pady=6)
        self.client_name_var = tk.StringVar()
        self.client_name_entry = ttk.Entry(left, textvariable=self.client_name_var, width=32)
        self.client_name_entry.grid(row=0, column=1, sticky="ew", padx=4, pady=6)
        ttk.Label(left, text="Número de documento").grid(row=1, column=0, sticky="w", padx=4, pady=6)
        self.client_document_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.client_document_var, width=32).grid(row=1, column=1, sticky="ew", padx=4, pady=6)
        ttk.Label(left, text="Correo electrónico").grid(row=2, column=0, sticky="w", padx=4, pady=6)
        self.client_email_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.client_email_var, width=32).grid(row=2, column=1, sticky="ew", padx=4, pady=6)
        ttk.Label(left, text="Teléfono de contacto").grid(row=3, column=0, sticky="w", padx=4, pady=6)
        self.client_phone_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.client_phone_var, width=32).grid(row=3, column=1, sticky="ew", padx=4, pady=6)

        self.client_feedback: dict[str, ttk.Label] = {}
        self.client_feedback["nombre"] = ttk.Label(left, text="", foreground="#56708f")
        self.client_feedback["nombre"].grid(row=0, column=2, padx=(8, 0), sticky="w")
        self.client_feedback["documento"] = ttk.Label(left, text="", foreground="#56708f")
        self.client_feedback["documento"].grid(row=1, column=2, padx=(8, 0), sticky="w")
        self.client_feedback["correo"] = ttk.Label(left, text="", foreground="#56708f")
        self.client_feedback["correo"].grid(row=2, column=2, padx=(8, 0), sticky="w")
        self.client_feedback["telefono"] = ttk.Label(left, text="", foreground="#56708f")
        self.client_feedback["telefono"].grid(row=3, column=2, padx=(8, 0), sticky="w")

        buttons = ttk.Frame(left)
        buttons.grid(row=4, column=0, columnspan=3, sticky="w", pady=(16, 0))
        self.client_save_button = ttk.Button(buttons, text="Guardar", command=self._guardar_cliente, style="Accent.TButton")
        self.client_save_button.pack(side="left", padx=4)
        ttk.Button(buttons, text="Limpiar", command=self._limpiar_cliente_form).pack(side="left", padx=4)
        self.client_delete_button = ttk.Button(buttons, text="Eliminar", command=self._eliminar_cliente_actual)
        self.client_delete_button.pack(side="left", padx=4)
        self.client_delete_button.state(["disabled"])
        if not self.auth.puede_acceder(self.usuario_actual, "eliminar_cliente"):
            self.client_delete_button.state(["disabled"])

        self.client_search_var = tk.StringVar()
        search_area = ttk.Frame(panel)
        search_area.grid(row=0, column=1, sticky="e", pady=(0, 8))
        ttk.Entry(search_area, textvariable=self.client_search_var, width=28).pack(side="left")
        ttk.Button(search_area, text="Buscar", command=self._refresh_clientes_tree).pack(side="left", padx=4)

        right = ttk.LabelFrame(panel, text="Clientes registrados", padding=(12, 12))
        right.grid(row=1, column=0, columnspan=2, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(0, weight=1)
        columns = ("id", "nombre", "documento", "correo", "telefono")
        self.client_empty_label = ttk.Label(right, text="", foreground="#56708f", wraplength=520)
        self.client_empty_label.grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.client_tree = ttk.Treeview(right, columns=columns, show="headings", height=14)
        self.client_tree.grid(row=1, column=0, sticky="nsew")
        for col in columns:
            self.client_tree.heading(col, text=col.capitalize())
            self.client_tree.column(col, width=120, anchor="center")
        self.client_tree.bind("<<TreeviewSelect>>", self._seleccionar_cliente)
        scrollbar = ttk.Scrollbar(right, orient="vertical", command=self.client_tree.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.client_tree.configure(yscrollcommand=scrollbar.set)

        self.client_search_var.trace_add("write", lambda *_: self._refresh_clientes_tree())
        self.client_name_var.trace_add("write", lambda *_: self._validar_cliente_form())
        self.client_document_var.trace_add("write", lambda *_: self._validar_cliente_form())
        self.client_email_var.trace_add("write", lambda *_: self._validar_cliente_form())
        self.client_phone_var.trace_add("write", lambda *_: self._validar_cliente_form())
        self._refresh_clientes_tree()
        self._validar_cliente_form()

    def _validar_cliente_form(self) -> None:
        errors = []
        try:
            validar_nombre(self.client_name_var.get())
            self._set_cliente_feedback("nombre", "✓", "#2f855a")
        except Exception as exc:
            errors.append(str(exc))
            self._set_cliente_feedback("nombre", str(exc), "#c53030")
        try:
            validar_documento(self.client_document_var.get())
            self._set_cliente_feedback("documento", "✓", "#2f855a")
        except Exception as exc:
            errors.append(str(exc))
            self._set_cliente_feedback("documento", str(exc), "#c53030")
        try:
            validar_correo(self.client_email_var.get())
            self._set_cliente_feedback("correo", "✓", "#2f855a")
        except Exception as exc:
            errors.append(str(exc))
            self._set_cliente_feedback("correo", str(exc), "#c53030")
        try:
            if not self.client_phone_var.get().strip():
                raise ValueError("El teléfono es obligatorio")
            int(self.client_phone_var.get())
            self._set_cliente_feedback("telefono", "✓", "#2f855a")
        except ValueError as exc:
            errors.append(str(exc))
            self._set_cliente_feedback("telefono", str(exc), "#c53030")
        self.client_save_button.state(["!disabled"] if not errors else ["disabled"])

    def _set_cliente_feedback(self, key: str, text: str, color: str) -> None:
        if hasattr(self, "client_feedback"):
            self.client_feedback[key].configure(text=text, foreground=color)

    def _guardar_cliente(self) -> None:
        try:
            if self.client_editing_client is None:
                self.sistema.registrar_cliente(self.client_name_var.get(), self.client_document_var.get(), self.client_email_var.get(), self.client_phone_var.get())
                self._set_status("Cliente creado correctamente", "success")
            else:
                self.sistema.editar_cliente(self.client_editing_client, self.client_name_var.get(), self.client_document_var.get(), self.client_email_var.get(), self.client_phone_var.get())
                self._set_status("Cliente actualizado correctamente", "success")
            self._limpiar_cliente_form()
            self._refresh_clientes_tree()
        except (ClienteInvalidoError, CorreoInvalidoError, DocumentoDuplicadoError, TelefonoInvalidoError) as exc:
            self._set_status(str(exc), "error")
            self.sistema.logger.log_exception("UI", "Error en cliente", exc)

    def _limpiar_cliente_form(self) -> None:
        self.client_editing_client = None
        self.client_name_var.set("")
        self.client_document_var.set("")
        self.client_email_var.set("")
        self.client_phone_var.set("")
        self.client_save_button.configure(text="Guardar")
        self.client_delete_button.state(["disabled"])
        self._validar_cliente_form()

    def _seleccionar_cliente(self, event) -> None:
        selection = self.client_tree.selection()
        if not selection:
            return
        item = selection[0]
        values = self.client_tree.item(item, "values")
        cliente = next((cliente for cliente in self.sistema.clientes if cliente.id.startswith(values[0])), None)
        if cliente is None:
            return
        self.client_editing_client = cliente
        self.client_name_var.set(cliente.nombre)
        self.client_document_var.set(cliente.documento)
        self.client_email_var.set(cliente.correo)
        self.client_phone_var.set(cliente.telefono)
        self.client_save_button.configure(text="Actualizar")
        self.client_delete_button.state(["!disabled"])
        self._validar_cliente_form()

    def _eliminar_cliente_actual(self) -> None:
        if not self._verificar_permiso("eliminar_cliente", "eliminar cliente"):
            return
        if self.client_editing_client is None:
            messagebox.showwarning("Aviso", "Seleccione un cliente para eliminar")
            return
        if messagebox.askyesno("Confirmar", f"¿Eliminar a {self.client_editing_client.nombre}?"):
            try:
                self.sistema.eliminar_cliente(self.client_editing_client)
                self._set_status("Cliente eliminado correctamente", "warning")
            except Exception as exc:
                self._set_status(str(exc), "error")
                self.sistema.logger.log_exception("UI", "Error al eliminar cliente", exc)
            self._limpiar_cliente_form()
            self._refresh_clientes_tree()

    def _refresh_clientes_tree(self) -> None:
        if not hasattr(self, "client_tree"):
            return
        for row in self.client_tree.get_children():
            self.client_tree.delete(row)
        texto = self.client_search_var.get().strip() if hasattr(self, "client_search_var") else ""
        clientes = self.sistema.buscar_clientes(texto)
        if not clientes:
            self.client_empty_label.configure(text="No se encontraron clientes que coincidan con la búsqueda.")
        else:
            self.client_empty_label.configure(text="")
        for cliente in clientes:
            self.client_tree.insert("", "end", values=(cliente.id[:8], cliente.nombre, cliente.documento, cliente.correo, cliente.telefono))

    def _render_catalogo_servicios(self) -> None:
        panel = ttk.Frame(self.content_body, padding=12)
        panel.pack(fill="both", expand=True)
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=1)

        if not self.auth.puede_acceder(self.usuario_actual, "modificar_catalogo"):
            left = ttk.LabelFrame(panel, text="Consulta de servicios", padding=(12, 12))
            left.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 12))
            ttk.Label(left, text="Solo puede consultar el catálogo de servicios.", foreground="#56708f").pack(anchor="w")
            ttk.Label(left, text="No tiene permisos para modificar el catálogo.", foreground="#c05621").pack(anchor="w", pady=(8, 0))
            right = ttk.LabelFrame(panel, text="Catálogo disponible", padding=(12, 12))
            right.grid(row=0, column=1, sticky="nsew")
            right.grid_columnconfigure(0, weight=1)
            right.grid_rowconfigure(0, weight=1)
            self.catalog_tree = ttk.Treeview(right, columns=("id", "nombre", "categoria", "detalle", "stock"), show="headings", height=15)
            self.catalog_tree.grid(row=0, column=0, sticky="nsew")
            for col in ("id", "nombre", "categoria", "detalle", "stock"):
                self.catalog_tree.heading(col, text=col.capitalize())
                self.catalog_tree.column(col, width=120, anchor="center")
            scrollbar = ttk.Scrollbar(right, orient="vertical", command=self.catalog_tree.yview)
            scrollbar.grid(row=0, column=1, sticky="ns")
            self.catalog_tree.configure(yscrollcommand=scrollbar.set)
            self._refresh_catalogo_tree()
            return

        left = ttk.LabelFrame(panel, text="Nuevo servicio del catálogo", padding=(12, 12))
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 12))
        left.grid_columnconfigure(1, weight=1)
        ttk.Label(left, text="Nombre del servicio").grid(row=0, column=0, sticky="w", padx=4, pady=6)
        self.catalog_name_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.catalog_name_var, width=32).grid(row=0, column=1, sticky="ew", padx=4, pady=6)
        ttk.Label(left, text="Tipo de servicio").grid(row=1, column=0, sticky="w", padx=4, pady=6)
        self.catalog_category_var = tk.StringVar(value="Sala")
        ttk.Combobox(left, textvariable=self.catalog_category_var, values=["Sala", "Equipo", "Asesoría"], state="readonly", width=24).grid(row=1, column=1, sticky="ew", padx=4, pady=6)
        ttk.Label(left, text="Descripción breve").grid(row=2, column=0, sticky="w", padx=4, pady=6)
        self.catalog_detail_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.catalog_detail_var, width=32).grid(row=2, column=1, sticky="ew", padx=4, pady=6)
        buttons = ttk.Frame(left)
        buttons.grid(row=3, column=0, columnspan=2, sticky="w", pady=(16, 0))
        ttk.Button(buttons, text="Guardar", command=self._guardar_catalogo, style="Accent.TButton").pack(side="left", padx=4)
        ttk.Button(buttons, text="Limpiar", command=self._limpiar_catalogo).pack(side="left", padx=4)
        ttk.Button(buttons, text="Eliminar", command=self._eliminar_catalogo).pack(side="left", padx=4)

        right = ttk.LabelFrame(panel, text="Catálogo actual", padding=(12, 12))
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(0, weight=1)
        self.catalog_search_var = tk.StringVar()
        search = ttk.Frame(right)
        search.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Entry(search, textvariable=self.catalog_search_var, width=28).pack(side="left")
        ttk.Button(search, text="Buscar", command=self._refresh_catalogo_tree).pack(side="left", padx=4)
        columns = ("id", "nombre", "categoria", "detalle", "stock")
        self.catalog_tree = ttk.Treeview(right, columns=columns, show="headings", height=14)
        self.catalog_tree.grid(row=1, column=0, sticky="nsew")
        for col in columns:
            self.catalog_tree.heading(col, text=col.capitalize())
            self.catalog_tree.column(col, width=120, anchor="center")
        self.catalog_tree.bind("<<TreeviewSelect>>", self._seleccionar_catalogo)
        scrollbar = ttk.Scrollbar(right, orient="vertical", command=self.catalog_tree.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.catalog_tree.configure(yscrollcommand=scrollbar.set)
        self._refresh_catalogo_tree()

    def _guardar_catalogo(self) -> None:
        if not self._verificar_permiso("modificar_catalogo", "modificar el catálogo"):
            return
        try:
            if self.catalog_editing_service is None:
                categoria = self.catalog_category_var.get()
                if categoria == "Sala":
                    servicio = ReservaSala(nombre=self.catalog_name_var.get(), precio_base=1.0, disponible=True, stock_total=3)
                elif categoria == "Equipo":
                    servicio = AlquilerEquipo(nombre=self.catalog_name_var.get(), precio_base=1.0, disponible=True, stock_total=10)
                else:
                    servicio = AsesoriaEspecializada(nombre=self.catalog_name_var.get(), precio_base=1.0, disponible=True, nivel=1, stock_total=4)
                servicio.categoria = categoria
                servicio.detalle = self.catalog_detail_var.get().strip()
                self.sistema.agregar_servicio(servicio)
                self._set_status("Servicio agregado al catálogo", "success")
            else:
                self.catalog_editing_service.nombre = self.catalog_name_var.get()
                self.catalog_editing_service.categoria = self.catalog_category_var.get()
                self.catalog_editing_service.detalle = self.catalog_detail_var.get().strip()
                self._set_status("Catálogo actualizado", "success")
            self._limpiar_catalogo()
            self._refresh_catalogo_tree()
        except Exception as exc:
            self._set_status(str(exc), "error")
            self.sistema.logger.log_exception("UI", "Error en catálogo", exc)

    def _limpiar_catalogo(self) -> None:
        self.catalog_editing_service = None
        self.catalog_name_var.set("")
        self.catalog_category_var.set("Sala")
        self.catalog_detail_var.set("")
        self._refresh_catalogo_tree()

    def _seleccionar_catalogo(self, event) -> None:
        selection = self.catalog_tree.selection()
        if not selection:
            return
        item = selection[0]
        values = self.catalog_tree.item(item, "values")
        servicio = next((servicio for servicio in self.sistema.servicios if servicio.id.startswith(values[0])), None)
        if servicio is None:
            return
        self.catalog_editing_service = servicio
        self.catalog_name_var.set(servicio.nombre)
        self.catalog_category_var.set(getattr(servicio, "categoria", self._categoria_de_servicio(servicio)))
        self.catalog_detail_var.set(getattr(servicio, "detalle", ""))

    def _eliminar_catalogo(self) -> None:
        if not self._verificar_permiso("modificar_catalogo", "modificar el catálogo"):
            return
        if self.catalog_editing_service is None:
            messagebox.showwarning("Aviso", "Seleccione un servicio del catálogo")
            return
        if messagebox.askyesno("Confirmar", f"¿Eliminar {self.catalog_editing_service.nombre} del catálogo?"):
            try:
                self.sistema.eliminar_servicio(self.catalog_editing_service)
                self._set_status("Servicio eliminado del catálogo", "warning")
            except Exception as exc:
                self._set_status(str(exc), "error")
                self.sistema.logger.log_exception("UI", "Error al eliminar catálogo", exc)
            self._limpiar_catalogo()
            self._refresh_catalogo_tree()

    def _refresh_catalogo_tree(self) -> None:
        if not hasattr(self, "catalog_tree"):
            return
        for row in self.catalog_tree.get_children():
            self.catalog_tree.delete(row)
        texto = self.catalog_search_var.get().strip() if hasattr(self, "catalog_search_var") else ""
        servicios = [servicio for servicio in self.sistema.servicios if texto.lower() in servicio.nombre.lower() or texto == ""]
        for servicio in servicios:
            self.catalog_tree.insert("", "end", values=(servicio.id[:8], servicio.nombre, self._categoria_de_servicio(servicio), servicio.detalle, f"{servicio.stock_disponible}/{servicio.stock_total}"))

    def _render_gestion_servicios(self) -> None:
        panel = ttk.Frame(self.content_body, padding=12)
        panel.pack(fill="both", expand=True)
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=1)

        left = ttk.LabelFrame(panel, text="Configuración de servicio", padding=(12, 12))
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 12))
        left.grid_columnconfigure(1, weight=1)
        ttk.Label(left, text="Tipo de servicio").grid(row=0, column=0, sticky="w", padx=4, pady=6)
        self.service_category_var = tk.StringVar(value="Sala")
        self.service_category_combo = ttk.Combobox(left, textvariable=self.service_category_var, values=["Sala", "Equipo", "Asesoría"], state="readonly", width=24)
        self.service_category_combo.grid(row=0, column=1, sticky="ew", padx=4, pady=6)
        ttk.Label(left, text="Servicio disponible").grid(row=1, column=0, sticky="w", padx=4, pady=6)
        self.service_name_var = tk.StringVar()
        self.service_name_combo = ttk.Combobox(left, textvariable=self.service_name_var, state="readonly", width=24)
        self.service_name_combo.grid(row=1, column=1, sticky="ew", padx=4, pady=6)
        ttk.Label(left, text="Precio base").grid(row=2, column=0, sticky="w", padx=4, pady=6)
        self.service_price_var = tk.StringVar(value="1.0")
        ttk.Entry(left, textvariable=self.service_price_var, width=20).grid(row=2, column=1, sticky="ew", padx=4, pady=6)
        ttk.Label(left, text="Stock total").grid(row=3, column=0, sticky="w", padx=4, pady=6)
        self.service_stock_var = tk.StringVar(value="1")
        ttk.Entry(left, textvariable=self.service_stock_var, width=20).grid(row=3, column=1, sticky="ew", padx=4, pady=6)

        self.service_status_var = tk.StringVar(value="Sin selección")
        ttk.Label(left, text="Estado actual").grid(row=4, column=0, sticky="w", padx=4, pady=6)
        ttk.Label(left, textvariable=self.service_status_var, foreground="#2f855a").grid(row=4, column=1, sticky="w", padx=4, pady=6)

        buttons = ttk.Frame(left)
        buttons.grid(row=5, column=0, columnspan=2, sticky="w", pady=(16, 0))
        ttk.Button(buttons, text="Guardar", command=self._guardar_servicio_gestion, style="Accent.TButton").pack(side="left", padx=4)
        self.service_activate_button = ttk.Button(buttons, text="Activar", command=lambda: self._cambiar_estado_servicio(True))
        self.service_activate_button.pack(side="left", padx=4)
        self.service_deactivate_button = ttk.Button(buttons, text="Desactivar", command=lambda: self._cambiar_estado_servicio(False))
        self.service_deactivate_button.pack(side="left", padx=4)
        ttk.Button(buttons, text="Eliminar", command=self._eliminar_servicio_gestion).pack(side="left", padx=4)

        right = ttk.LabelFrame(panel, text="Servicios configurados", padding=(12, 12))
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(0, weight=1)
        columns = ("id", "nombre", "categoria", "precio", "estado")
        self.service_manage_tree = ttk.Treeview(right, columns=columns, show="headings", height=15)
        self.service_manage_tree.grid(row=0, column=0, sticky="nsew")
        for col in columns:
            self.service_manage_tree.heading(col, text=col.capitalize())
            self.service_manage_tree.column(col, width=110, anchor="center")
        scrollbar = ttk.Scrollbar(right, orient="vertical", command=self.service_manage_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.service_manage_tree.configure(yscrollcommand=scrollbar.set)

        self.service_category_var.trace_add("write", lambda *_: self._sync_service_combo())
        self.service_name_var.trace_add("write", lambda *_: self._seleccionar_servicio_gestion())
        self._refresh_servicio_gestion()

    def _sync_service_combo(self) -> None:
        categoria = self.service_category_var.get()
        servicios = [servicio for servicio in self.sistema.servicios if self._categoria_de_servicio(servicio) == categoria]
        nombres = [servicio.nombre for servicio in servicios]
        self.service_name_combo["values"] = nombres
        if nombres and (not self.service_name_var.get() or self.service_name_var.get() not in nombres):
            self.service_name_var.set(nombres[0])
        self._seleccionar_servicio_gestion()

    def _seleccionar_servicio_gestion(self) -> None:
        servicio = next((item for item in self.sistema.servicios if item.nombre == self.service_name_var.get()), None)
        if servicio is None:
            self.service_editing_service = None
            self.service_status_var.set("Sin selección")
            self.service_activate_button.state(["disabled"])
            self.service_deactivate_button.state(["disabled"])
            return
        self.service_editing_service = servicio
        self.service_price_var.set(str(servicio.precio_base))
        self.service_stock_var.set(str(servicio.stock_total))
        self.service_status_var.set("Disponible" if servicio.disponible else "No disponible")
        self.service_activate_button.state(["disabled"] if servicio.disponible else ["!disabled"])
        self.service_deactivate_button.state(["!disabled"] if servicio.disponible else ["disabled"])

    def _guardar_servicio_gestion(self) -> None:
        if not self._verificar_permiso("servicios", "administrar servicios"):
            return
        if self.service_editing_service is None:
            self._set_status("Seleccione un servicio para configurar", "warning")
            return
        try:
            precio = float(self.service_price_var.get())
            stock_total = int(self.service_stock_var.get())
            self.sistema.editar_servicio(self.service_editing_service, self.service_editing_service.nombre, precio, self.service_editing_service.disponible, stock_total)
            self._set_status("Precio actualizado", "success")
            self._refresh_servicio_gestion()
        except Exception as exc:
            self._set_status(str(exc), "error")
            self.sistema.logger.log_exception("UI", "Error al editar servicio", exc)

    def _cambiar_estado_servicio(self, disponible: bool) -> None:
        if not self._verificar_permiso("servicios", "administrar servicios"):
            return
        if self.service_editing_service is None:
            self._set_status("Seleccione un servicio para cambiar el estado", "warning")
            return
        try:
            self.sistema.cambiar_estado_servicio(self.service_editing_service, disponible)
            self._set_status(f"Servicio {'activado' if disponible else 'desactivado'}", "success")
        except Exception as exc:
            self._set_status(str(exc), "error")
        self._refresh_servicio_gestion()

    def _eliminar_servicio_gestion(self) -> None:
        if not self._verificar_permiso("servicios", "administrar servicios"):
            return
        if self.service_editing_service is None:
            self._set_status("Seleccione un servicio a eliminar", "warning")
            return
        if messagebox.askyesno("Confirmar", f"¿Eliminar la configuración de {self.service_editing_service.nombre}?"):
            try:
                self.sistema.eliminar_servicio(self.service_editing_service)
                self._set_status("Configuración eliminada", "warning")
            except Exception as exc:
                self._set_status(str(exc), "error")
                self.sistema.logger.log_exception("UI", "Error al eliminar servicio", exc)
            self._refresh_servicio_gestion()

    def _refresh_servicio_gestion(self) -> None:
        if not hasattr(self, "service_manage_tree"):
            return
        for row in self.service_manage_tree.get_children():
            self.service_manage_tree.delete(row)
        for servicio in self.sistema.servicios:
            self.service_manage_tree.insert("", "end", values=(servicio.id[:8], servicio.nombre, self._categoria_de_servicio(servicio), f"{servicio.precio_base:.2f}", f"{servicio.stock_disponible}/{servicio.stock_total}"))
        self._sync_service_combo()

    def _render_reservas(self) -> None:
        panel = ttk.Frame(self.content_body, padding=12)
        panel.pack(fill="both", expand=True)
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=1)

        left = ttk.LabelFrame(panel, text="Crear reserva", padding=(12, 12))
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 12))
        left.grid_columnconfigure(1, weight=1)
        ttk.Label(left, text="Cliente asociado").grid(row=0, column=0, sticky="w", padx=4, pady=6)
        self.reservation_client_var = tk.StringVar()
        self.client_combo = ttk.Combobox(left, textvariable=self.reservation_client_var, state="readonly", width=24)
        self.client_combo.grid(row=0, column=1, sticky="ew", padx=4, pady=6)
        ttk.Label(left, text="Servicio solicitado").grid(row=1, column=0, sticky="w", padx=4, pady=6)
        self.reservation_service_var = tk.StringVar()
        self.service_combo = ttk.Combobox(left, textvariable=self.reservation_service_var, state="readonly", width=24)
        self.service_combo.grid(row=1, column=1, sticky="ew", padx=4, pady=6)
        
        # Dynamic duration label that changes based on service type
        self.duration_label = ttk.Label(left, text="Duración (horas)")
        self.duration_label.grid(row=2, column=0, sticky="w", padx=4, pady=6)
        self.reservation_duration_var = tk.StringVar(value="1")
        ttk.Entry(left, textvariable=self.reservation_duration_var, width=20).grid(row=2, column=1, sticky="ew", padx=4, pady=6)
        
        ttk.Button(left, text="Crear reserva", command=self._crear_reserva, style="Accent.TButton").grid(row=3, column=0, sticky="ew", pady=(16, 0))
        self.reservation_cancel_button = ttk.Button(left, text="Cancelar reserva", command=self._cancelar_reserva)
        self.reservation_cancel_button.grid(row=3, column=1, sticky="ew", padx=(8, 0), pady=(16, 0))
        self.reservation_cancel_button.state(["disabled"])
        self.reservation_complete_button = ttk.Button(left, text="Finalizar reserva", command=self._completar_reserva)
        self.reservation_complete_button.grid(row=3, column=2, sticky="ew", padx=(8, 0), pady=(16, 0))
        self.reservation_complete_button.state(["disabled"])

        self.summary_label = ttk.Label(left, text="Seleccione cliente y servicio", foreground="#56708f", wraplength=320)
        self.summary_label.grid(row=4, column=0, columnspan=3, sticky="w", pady=(12, 0))
        self.reservation_selected_reserva: Reserva | None = None

        right = ttk.LabelFrame(panel, text="Reservas registradas", padding=(12, 12))
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(0, weight=1)
        columns = ("id", "cliente", "servicio", "duracion", "precio", "estado")
        self.reservation_tree = ttk.Treeview(right, columns=columns, show="headings", height=15)
        self.reservation_tree.grid(row=0, column=0, sticky="nsew")
        for col in columns:
            self.reservation_tree.heading(col, text=col.capitalize())
            self.reservation_tree.column(col, width=110, anchor="center")
        scrollbar = ttk.Scrollbar(right, orient="vertical", command=self.reservation_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.reservation_tree.configure(yscrollcommand=scrollbar.set)
        self.reservation_tree.bind("<<TreeviewSelect>>", self._seleccionar_reserva)

        self.client_combo.bind("<<ComboboxSelected>>", lambda *_: self._actualizar_resumen_reserva())
        self.service_combo.bind("<<ComboboxSelected>>", lambda *_: self._actualizar_resumen_reserva())
        self.reservation_duration_var.trace_add("write", lambda *_: self._actualizar_resumen_reserva())
        self._reload_reservation_values()
        self._actualizar_resumen_reserva()
        self._refresh_reservas_tree()

    def _reload_reservation_values(self) -> None:
        self.client_combo["values"] = [cliente.nombre for cliente in self.sistema.clientes]
        self.service_combo["values"] = [servicio.nombre for servicio in self.sistema.servicios]

    def _actualizar_resumen_reserva(self) -> None:
        cliente = next((item for item in self.sistema.clientes if item.nombre == self.reservation_client_var.get()), None)
        servicio = next((item for item in self.sistema.servicios if item.nombre == self.reservation_service_var.get()), None)
        
        if cliente is None or servicio is None:
            self.summary_label.configure(text="Seleccione cliente y servicio para ver el resumen")
            self.duration_label.configure(text="Duración (horas)")
            return
        
        # Actualizar la etiqueta de duración basada en el tipo de servicio
        duration_unit = servicio.duration_unit if hasattr(servicio, 'duration_unit') else "horas"
        self.duration_label.configure(text=f"Duración ({duration_unit})")
        
        # Calcular el costo usando el método real del servicio
        try:
            duracion = float(self.reservation_duration_var.get())
            precio = servicio.calcular_costo(duracion=duracion)
        except (ValueError, TypeError):
            precio = 0.0
        
        estado = "Disponible" if servicio.esta_disponible_para_reserva() else "Sin stock o inactivo"
        
        # Mostrar información detallada
        resumen = f"Cliente: {cliente.nombre}\n"
        resumen += f"Servicio: {servicio.nombre}\n"
        resumen += f"Precio por {duration_unit}: ${servicio.precio_base:.2f}\n"
        resumen += f"Stock disponible: {servicio.stock_disponible}/{servicio.stock_total}\n"
        resumen += f"Costo estimado: ${precio:.2f}\n"
        resumen += f"Estado: {estado}"
        
        self.summary_label.configure(text=resumen)

    def _crear_reserva(self) -> None:
        try:
            cliente = next((item for item in self.sistema.clientes if item.nombre == self.reservation_client_var.get()), None)
            servicio = next((item for item in self.sistema.servicios if item.nombre == self.reservation_service_var.get()), None)
            if cliente is None:
                raise ReservaError("Debe seleccionar un cliente")
            if servicio is None:
                raise ReservaError("Debe seleccionar un servicio")
            duracion = float(self.reservation_duration_var.get())
            reserva = self.sistema.crear_reserva(cliente, servicio, duracion)
            self._set_status("Reserva creada correctamente", "success")
            self._mostrar_seccion(self.seccion_actual)
            self.reservation_editing_reserva = reserva
        except (ReservaError, ServicioNoDisponibleError, ValueError) as exc:
            self._set_status(str(exc), "error")
            self.sistema.logger.log_exception("UI", "Error al crear reserva", exc)

    def _refresh_reservas_tree(self) -> None:
        if not hasattr(self, "reservation_tree"):
            return
        for row in self.reservation_tree.get_children():
            self.reservation_tree.delete(row)
        for reserva in self.sistema.reservas:
            precio = reserva.servicio.calcular_costo(reserva.duracion)
            self.reservation_tree.insert(
                "",
                "end",
                values=(
                    reserva.id[:8],
                    reserva.cliente.nombre,
                    reserva.servicio.nombre,
                    f"{reserva.duracion} {reserva.servicio.duration_unit}",
                    f"${precio:.2f}",
                    reserva.estado,
                ),
            )

    def _cancelar_reserva(self) -> None:
        if not self._verificar_permiso("cancelar_reserva", "cancelar reserva"):
            return
        if self.reservation_selected_reserva is None:
            self._set_status("Seleccione una reserva para cancelar", "warning")
            return
        if messagebox.askyesno("Confirmar", "¿Desea cancelar esta reserva?"):
            try:
                self.sistema.cancelar_reserva(self.reservation_selected_reserva)
                self._set_status("Reserva cancelada correctamente", "warning")
                self._mostrar_seccion(self.seccion_actual)
                self.reservation_selected_reserva = None
            except Exception as exc:
                self._set_status(str(exc), "error")
                self.sistema.logger.log_exception("UI", "Error al cancelar reserva", exc)

    def _completar_reserva(self) -> None:
        if not self._verificar_permiso("cancelar_reserva", "completar reserva"):
            return
        if self.reservation_selected_reserva is None:
            self._set_status("Seleccione una reserva activa para finalizar", "warning")
            return
        if messagebox.askyesno("Confirmar", "¿Desea marcar esta reserva como completada?"):
            try:
                self.sistema.completar_reserva(self.reservation_selected_reserva)
                self._set_status("Reserva completada correctamente", "success")
                self._mostrar_seccion(self.seccion_actual)
                self.reservation_selected_reserva = None
            except Exception as exc:
                self._set_status(str(exc), "error")
                self.sistema.logger.log_exception("UI", "Error al completar reserva", exc)

    def _seleccionar_reserva(self, event=None) -> None:
        selection = self.reservation_tree.selection()
        if not selection:
            return
        item = selection[0]
        values = self.reservation_tree.item(item, "values")
        reserva = next((reserva for reserva in self.sistema.reservas if reserva.id.startswith(values[0])), None)
        if reserva is None:
            return
        self.reservation_selected_reserva = reserva
        if reserva.estado in {"Pendiente", "Confirmada", "En Curso", "Procesada"}:
            self.reservation_cancel_button.state(["!disabled"])
            self.reservation_complete_button.state(["!disabled"])
        else:
            self.reservation_cancel_button.state(["disabled"])
            self.reservation_complete_button.state(["disabled"])

    def _render_historial(self) -> None:
        panel = ttk.Frame(self.content_body, padding=12)
        panel.pack(fill="both", expand=True)
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(0, weight=0)
        panel.grid_rowconfigure(1, weight=1)
        ttk.Label(panel, text="Registro de auditoría", style="Section.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 10))
        filter_frame = ttk.Frame(panel)
        filter_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        filter_frame.grid_columnconfigure(1, weight=1)
        ttk.Label(filter_frame, text="Categoría").grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.history_filter_var = tk.StringVar(value="Todos")
        ttk.Combobox(filter_frame, textvariable=self.history_filter_var, values=["Todos", "Clientes", "Servicios", "Reservas", "Usuarios", "Sistema", "Errores"], state="readonly", width=18).grid(row=0, column=1, sticky="w")
        ttk.Label(filter_frame, text="Texto").grid(row=0, column=2, sticky="w", padx=(16, 8))
        self.history_search_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.history_search_var, width=28).grid(row=0, column=3, sticky="w")
        ttk.Button(filter_frame, text="Filtrar", command=self._refresh_historial).grid(row=0, column=4, sticky="w", padx=6)

        self.history_empty_label = ttk.Label(panel, text="", foreground="#56708f", wraplength=900)
        self.history_empty_label.grid(row=2, column=0, sticky="w", pady=(0, 8))

        self.history_tree = ttk.Treeview(panel, columns=("fecha", "categoria", "detalle"), show="headings", height=18)
        self.history_tree.grid(row=3, column=0, sticky="nsew")
        for col in ("fecha", "categoria", "detalle"):
            self.history_tree.heading(col, text=col.capitalize())
            self.history_tree.column(col, width=180, anchor="w")
        scrollbar = ttk.Scrollbar(panel, orient="vertical", command=self.history_tree.yview)
        scrollbar.grid(row=3, column=1, sticky="ns")
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        self.history_filter_var.trace_add("write", lambda *_: self._refresh_historial())
        self.history_search_var.trace_add("write", lambda *_: self._refresh_historial())
        self._refresh_historial()

    def _refresh_historial(self) -> None:
        if not hasattr(self, "history_tree"):
            return
        for row in self.history_tree.get_children():
            self.history_tree.delete(row)
        entradas = self.sistema.obtener_historial(self.history_filter_var.get()) if hasattr(self, "history_filter_var") else self.sistema.historial
        texto = self.history_search_var.get().strip().lower() if hasattr(self, "history_search_var") else ""
        entradas_filtradas = []
        for entrada in entradas:
            if texto and texto not in entrada["detalle"].lower() and texto not in entrada["categoria"].lower() and texto not in entrada["fecha"].lower():
                continue
            entradas_filtradas.append(entrada)
        if not entradas_filtradas:
            self.history_empty_label.configure(text="No hay registros para la selección actual.")
            self.history_empty_label.grid()
        else:
            self.history_empty_label.configure(text="")
            self.history_empty_label.grid_remove()
        for entrada in entradas_filtradas:
            self.history_tree.insert("", "end", values=(entrada["fecha"], entrada["categoria"], entrada["detalle"]))

    def _render_reportes(self) -> None:
        panel = ttk.Frame(self.content_body, padding=16)
        panel.pack(fill="both", expand=True)
        for index in range(2):
            panel.grid_columnconfigure(index, weight=1)
        ttk.Label(panel, text="Reportes ejecutivos", style="Header.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 16))
        reporte = self.sistema.obtener_reportes()
        items = [
            ("Clientes registrados", reporte["clientes"]),
            ("Servicios disponibles", reporte["servicios_disponibles"]),
            ("Stock disponible", reporte.get("stock_disponible", 0)),
            ("Reservas activas", reporte["reservas_activas"]),
            ("Reservas finalizadas", reporte.get("reservas_finalizadas", 0)),
            ("Reservas canceladas", reporte["reservas_canceladas"]),
            ("Ingresos acumulados", f"${reporte.get('ingresos_acumulados', 0):.2f}"),
            ("Servicio más solicitado", reporte["servicio_mas_solicitado"]),
        ]
        for index, (title, value) in enumerate(items):
            card = ttk.Frame(panel, padding=16, style="Card.TFrame")
            row = 1 + (index // 2)
            column = index % 2
            card.grid(row=row, column=column, padx=8, pady=8, sticky="nsew")
            ttk.Label(card, text=title, foreground="#56708f").pack(anchor="w")
            ttk.Label(card, text=str(value), font=("Segoe UI", 16, "bold"), foreground="#12314b").pack(anchor="w", pady=(10, 0))

    def _render_usuarios(self) -> None:
        panel = ttk.Frame(self.content_body, padding=16)
        panel.pack(fill="both", expand=True)
        panel.grid_columnconfigure(0, weight=2)
        panel.grid_columnconfigure(1, weight=1)

        overview = ttk.Frame(panel, padding=16, style="Card.TFrame")
        overview.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        ttk.Label(overview, text="Gestión de usuarios", style="Header.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(overview, text="Lista y roles de los usuarios habilitados en el sistema.", foreground="#56708f").grid(row=1, column=0, sticky="w", pady=(8, 0))

        self.users_tree = ttk.Treeview(panel, columns=("usuario", "nombre", "rol"), show="headings", height=12)
        self.users_tree.grid(row=1, column=0, sticky="nsew", padx=(0, 12), pady=(0, 12))
        for col, label in [("usuario", "Usuario"), ("nombre", "Nombre"), ("rol", "Rol")]:
            self.users_tree.heading(col, text=label)
            self.users_tree.column(col, width=140, anchor="center")
        scrollbar = ttk.Scrollbar(panel, orient="vertical", command=self.users_tree.yview)
        scrollbar.grid(row=1, column=0, sticky="nse", padx=(0, 0), pady=(0, 12))
        self.users_tree.configure(yscrollcommand=scrollbar.set)

        summary = ttk.Frame(panel, padding=16, style="Card.TFrame")
        summary.grid(row=1, column=1, sticky="nsew", pady=(0, 12))
        summary.grid_columnconfigure(0, weight=1)
        ttk.Label(summary, text="Agregar usuario", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(summary, text="Complete los datos para crear un usuario nuevo.", foreground="#56708f").grid(row=1, column=0, sticky="w", pady=(6, 10))

        self.user_username_var = tk.StringVar()
        self.user_name_var = tk.StringVar()
        self.user_password_var = tk.StringVar()
        self.user_role_var = tk.StringVar(value=Rol.COLABORADOR.value)

        ttk.Label(summary, text="Usuario").grid(row=2, column=0, sticky="w", pady=(0, 2))
        ttk.Entry(summary, textvariable=self.user_username_var).grid(row=3, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(summary, text="Nombre").grid(row=4, column=0, sticky="w", pady=(0, 2))
        ttk.Entry(summary, textvariable=self.user_name_var).grid(row=5, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(summary, text="Contraseña").grid(row=6, column=0, sticky="w", pady=(0, 2))
        ttk.Entry(summary, textvariable=self.user_password_var, show="*").grid(row=7, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(summary, text="Rol").grid(row=8, column=0, sticky="w", pady=(0, 2))
        ttk.Combobox(summary, textvariable=self.user_role_var, values=[rol.value for rol in Rol], state="readonly").grid(row=9, column=0, sticky="ew", pady=(0, 10))
        ttk.Button(summary, text="Guardar usuario", command=self._guardar_usuario, style="Accent.TButton").grid(row=10, column=0, sticky="ew")

        roles_count = {rol.value: 0 for rol in Rol}
        for usuario in self.sistema.listar_usuarios():
            roles_count[usuario.rol.value] = roles_count.get(usuario.rol.value, 0) + 1
        ttk.Label(summary, text="Resumen de roles", style="Section.TLabel").grid(row=11, column=0, sticky="w", pady=(16, 6))
        for index, (rol_name, count) in enumerate(roles_count.items(), start=12):
            ttk.Label(summary, text=f"{rol_name}: {count}", foreground="#35536f").grid(row=index, column=0, sticky="w", pady=(8 if index == 12 else 4, 0))

        self._refresh_users_tree()

    def _guardar_usuario(self) -> None:
        username = self.user_username_var.get().strip()
        nombre = self.user_name_var.get().strip()
        password = self.user_password_var.get().strip()
        rol_value = self.user_role_var.get().strip()
        if not username or not nombre or not password:
            self._set_status("Complete usuario, nombre y contraseña", "warning")
            return
        try:
            rol = Rol(rol_value)
        except ValueError:
            self._set_status("Rol inválido", "error")
            return
        try:
            self.sistema.registrar_usuario(username, password, rol, nombre)
        except ValueError as exc:
            self._set_status(str(exc), "error")
            return
        self.user_username_var.set("")
        self.user_name_var.set("")
        self.user_password_var.set("")
        self.user_role_var.set(Rol.COLABORADOR.value)
        self._refresh_users_tree()
        self._set_status(f"Usuario '{username}' creado correctamente", "success")

    def _refresh_users_tree(self) -> None:
        if not hasattr(self, "users_tree"):
            return
        for row in self.users_tree.get_children():
            self.users_tree.delete(row)
        for usuario in self.sistema.listar_usuarios():
            self.users_tree.insert("", "end", values=(usuario.username, usuario.nombre, usuario.rol.value))

    def _render_roles(self) -> None:
        panel = ttk.Frame(self.content_body, padding=16)
        panel.pack(fill="both", expand=True)
        panel.grid_columnconfigure(0, weight=1)

        header = ttk.Frame(panel, padding=16, style="Card.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ttk.Label(header, text="Perfiles de acceso", style="Header.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(header, text="Definición de roles y sus permisos asociados.", foreground="#56708f").grid(row=1, column=0, sticky="w", pady=(8, 0))

        for index, rol in enumerate(Rol):
            rol_frame = ttk.Frame(panel, padding=16, style="Card.TFrame")
            rol_frame.grid(row=1 + index, column=0, sticky="ew", pady=8)
            ttk.Label(rol_frame, text=rol.value, style="Section.TLabel").grid(row=0, column=0, sticky="w")
            permisos = sorted(PERMISOS_POR_ROL.get(rol, []))
            ttk.Label(rol_frame, text=", ".join(permisos), foreground="#35536f", wraplength=920).grid(row=1, column=0, sticky="w", pady=(8, 0))

    def _render_configuracion(self) -> None:
        panel = ttk.Frame(self.content_body, padding=12)
        panel.pack(fill="both", expand=True)
        panel.grid_columnconfigure(0, weight=1)
        config = ttk.LabelFrame(panel, text="Configuración general", padding=(12, 12))
        config.grid(row=0, column=0, sticky="nsew")
        ttk.Label(config, text="Versión", foreground="#56708f").grid(row=0, column=0, sticky="w", padx=4, pady=6)
        ttk.Label(config, text=self.version, font=("Segoe UI", 13, "bold")).grid(row=0, column=1, sticky="w", padx=10)
        ttk.Label(config, text="Estado", foreground="#56708f").grid(row=1, column=0, sticky="w", padx=4, pady=6)
        ttk.Label(config, text="Operación en línea", font=("Segoe UI", 13, "bold"), foreground="#2f855a").grid(row=1, column=1, sticky="w", padx=10)
        ttk.Label(config, text="Base de datos", foreground="#56708f").grid(row=2, column=0, sticky="w", padx=4, pady=6)
        ttk.Label(config, text="Compartida por todos los módulos", font=("Segoe UI", 13, "bold")).grid(row=2, column=1, sticky="w", padx=10)

    def _confirmar_salida(self) -> None:
        if messagebox.askyesno("Confirmar", "¿Desea salir de la aplicación?"):
            self.root.destroy()

    def _categoria_de_servicio(self, servicio: Servicio) -> str:
        return getattr(servicio, "categoria", "Sala" if isinstance(servicio, ReservaSala) else "Equipo" if isinstance(servicio, AlquilerEquipo) else "Asesoría")
