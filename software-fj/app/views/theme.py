"""Estilos globales para la interfaz de Software FJ."""

from __future__ import annotations

from tkinter import ttk

BG = "#f4f7fb"
SIDEBAR_BG = "#11324f"
CARD_BG = "#ffffff"
TEXT = "#243b53"
MUTED = "#6b7a8f"
PRIMARY = "#2563eb"
PRIMARY_DARK = "#1d4ed8"
SECONDARY = "#e8f0ff"
SUCCESS = "#2f855a"
WARNING = "#c05621"
ERROR = "#c53030"
BORDER = "#dbe4ee"
ROW_ALT = "#f8fbff"
FONT_FAMILY = "Segoe UI"
FONT_TITLE = (FONT_FAMILY, 18, "bold")
FONT_SUBTITLE = (FONT_FAMILY, 13, "bold")
FONT_BODY = (FONT_FAMILY, 11)
FONT_SMALL = (FONT_FAMILY, 10)


def apply_global_theme(root) -> None:
    """Aplica un conjunto de estilos coherentes a toda la interfaz."""
    style = ttk.Style(root)
    style.theme_use("clam")

    root.configure(bg=BG)
    root.option_add("*Font", FONT_BODY)
    root.option_add("*Label.Font", FONT_BODY)
    root.option_add("*Button.Font", FONT_BODY)
    root.option_add("*Entry.Font", FONT_BODY)
    root.option_add("*TCombobox*Listbox*Font", FONT_BODY)
    root.option_add("*TCombobox*Listbox*Background", CARD_BG)
    root.option_add("*TCombobox*Listbox*Foreground", TEXT)

    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG, foreground=TEXT, font=FONT_BODY)
    style.configure("Header.TLabel", font=FONT_TITLE, foreground="#12314b", background=BG)
    style.configure("SidebarTitle.TLabel", font=(FONT_FAMILY, 20, "bold"), foreground="white", background=SIDEBAR_BG)
    style.configure("SidebarSubtitle.TLabel", font=(FONT_FAMILY, 10, "bold"), foreground="#d8e8f8", background=SIDEBAR_BG)
    style.configure("Section.TLabel", font=FONT_SUBTITLE, foreground=TEXT, background=BG)
    style.configure("Muted.TLabel", foreground=MUTED, background=BG)
    style.configure("Card.TFrame", background=CARD_BG)
    style.configure("Sidebar.TFrame", background=SIDEBAR_BG)
    style.configure("Status.TFrame", background="#eef4ff")

    style.configure("TButton", padding=8, font=FONT_BODY, borderwidth=0)
    style.configure("Primary.TButton", background=PRIMARY, foreground="white", padding=8, borderwidth=0, relief="flat")
    style.map("Primary.TButton", background=[("active", PRIMARY_DARK), ("pressed", PRIMARY_DARK)], foreground=[("active", "white")])
    style.configure("Accent.TButton", background=PRIMARY, foreground="white", padding=8, borderwidth=0, relief="flat")
    style.map("Accent.TButton", background=[("active", PRIMARY_DARK), ("pressed", PRIMARY_DARK)], foreground=[("active", "white")])
    style.configure("Secondary.TButton", background=SECONDARY, foreground=PRIMARY, padding=8, borderwidth=0, relief="flat")
    style.map("Secondary.TButton", background=[("active", "#dce9ff"), ("pressed", "#dce9ff")], foreground=[("active", PRIMARY)])
    style.configure("Success.TButton", background=SUCCESS, foreground="white", padding=8, borderwidth=0, relief="flat")
    style.map("Success.TButton", background=[("active", "#2c6f4d"), ("pressed", "#2c6f4d")], foreground=[("active", "white")])
    style.configure("Danger.TButton", background=ERROR, foreground="white", padding=8, borderwidth=0, relief="flat")
    style.map("Danger.TButton", background=[("active", "#b01919"), ("pressed", "#b01919")], foreground=[("active", "white")])
    style.configure("Ghost.TButton", background=BG, foreground=TEXT, padding=8, borderwidth=0, relief="flat")
    style.map("Ghost.TButton", background=[("active", "#e8edf5"), ("pressed", "#e8edf5")], foreground=[("active", TEXT)])
    style.configure("Sidebar.TButton", background=SIDEBAR_BG, foreground="#e9f2fb", padding=12, font=(FONT_FAMILY, 11), relief="flat")
    style.map("Sidebar.TButton", background=[("active", "#1d4a6b"), ("pressed", "#1d4a6b")], foreground=[("active", "white")])
    style.configure("Card.TFrame", background=CARD_BG, borderwidth=1, relief="solid")
    style.configure("Footer.TLabel", background="#eef4ff", foreground=MUTED, font=FONT_SMALL)

    style.configure("TEntry", fieldbackground=CARD_BG, background=CARD_BG, foreground=TEXT, borderwidth=1, relief="solid")
    style.configure("TCombobox", fieldbackground=CARD_BG, background=CARD_BG, foreground=TEXT, borderwidth=1, relief="solid")
    style.map("TCombobox", fieldbackground=[("readonly", CARD_BG)], background=[("readonly", CARD_BG)])

    style.configure("TLabelframe", background=BG, borderwidth=1, relief="flat")
    style.configure("TLabelframe.Label", background=BG, foreground=TEXT, font=FONT_SUBTITLE)

    style.configure("Treeview", background=CARD_BG, fieldbackground=CARD_BG, foreground=TEXT, rowheight=26, borderwidth=0)
    style.configure("Treeview.Heading", background="#e9eef6", foreground=TEXT, relief="flat", font=FONT_SUBTITLE)
    style.map("Treeview.Heading", background=[("active", "#dfe8f4")])
    style.map("Treeview", background=[("selected", "#dbeafe")], foreground=[("selected", TEXT)])

    style.configure("TScrollbar", background="#e9eef6", troughcolor=BG, borderwidth=0)
