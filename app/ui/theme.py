"""Colores, estilos e ícono de la app."""
import ctypes
import sys
import tkinter as tk
from tkinter import ttk

from .. import ASSETS_DIR

BG = "#1e1f22"
SURFACE = "#2b2d31"     # campos, recuadros y botones
BORDER = "#3a3c42"
TEXT = "#e6e6e6"
MUTED = "#9a9ca3"       # texto secundario
ACCENT = "#3fb950"
DANGER = "#e5534b"
WARNING = "#d29922"
FONT = ("Segoe UI", 10)


def enable_dpi_awareness():
    """Evita el texto borroso en pantallas con escalado (Windows).
    Debe llamarse antes de crear la ventana."""
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass


def apply(root):
    """Aplica el tema oscuro a los controles de ttk."""
    root.configure(bg=BG)

    style = ttk.Style(root)
    style.theme_use("clam")  # el unico tema de ttk que permite cambiar todos los colores
    style.configure(".", background=BG, foreground=TEXT, font=FONT,
                    bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
                    troughcolor=SURFACE, focuscolor=BORDER)

    # Textos
    style.configure("Title.TLabel", font=("Segoe UI", 14, "bold"))
    style.configure("Step.TLabel", font=("Segoe UI", 10, "bold"))
    style.configure("Muted.TLabel", foreground=MUTED)
    style.configure("Danger.TLabel", foreground=DANGER)
    style.configure("Small.TLabel", foreground=MUTED, font=("Segoe UI", 8))
    style.configure("Link.TLabel", foreground=ACCENT, font=("Segoe UI", 10, "underline"))
    style.configure("SmallLink.TLabel", foreground=ACCENT, font=("Segoe UI", 8, "underline"))
    style.configure("TSeparator", background=BORDER)

    # Casilla
    style.configure("TCheckbutton", background=BG, foreground=TEXT,
                    indicatorbackground=SURFACE, indicatorforeground="#ffffff",
                    indicatorrelief="flat", upperbordercolor=BORDER, lowerbordercolor=BORDER,
                    indicatorsize=16, indicatormargin=(0, 0, 8, 0))
    style.map("TCheckbutton", background=[("active", BG)],
              indicatorbackground=[("selected", ACCENT), ("active", BORDER)])

    # Recuadros, campos y barra de progreso
    style.configure("TLabelframe", background=BG, bordercolor=BORDER)
    style.configure("TLabelframe.Label", background=BG, foreground=MUTED)
    style.configure("TEntry", fieldbackground=SURFACE, foreground=TEXT,
                    insertcolor=TEXT, padding=5)
    style.map("TEntry", fieldbackground=[("readonly", BG)],
              foreground=[("readonly", MUTED)], bordercolor=[("focus", ACCENT)])
    style.configure("Horizontal.TProgressbar", background=ACCENT, troughcolor=SURFACE,
                    bordercolor=SURFACE, lightcolor=ACCENT, darkcolor=ACCENT, thickness=10)

    # Barra de desplazamiento
    style.configure("Vertical.TScrollbar", background=SURFACE, troughcolor=BG,
                    bordercolor=BG, lightcolor=SURFACE, darkcolor=SURFACE,
                    arrowcolor=MUTED, gripcount=0)
    style.map("Vertical.TScrollbar", background=[("active", BORDER)])

    # Botones
    style.configure("TButton", background=SURFACE, foreground=TEXT, padding=(14, 7),
                    borderwidth=0)
    style.map("TButton", background=[("disabled", BG), ("active", BORDER)],
              foreground=[("disabled", BORDER)])
    style.configure("Help.TButton", padding=(10, 4))
    for name, color in (("Accent", ACCENT), ("Danger", DANGER)):
        style.configure(f"{name}.TButton", background=color, foreground="#ffffff",
                        font=("Segoe UI", 10, "bold"))
        style.map(f"{name}.TButton", background=[("disabled", SURFACE), ("active", color)],
                  foreground=[("disabled", BORDER)])


def set_app_icon(root):
    """Pone el ícono en todas las ventanas de la app."""
    try:
        if sys.platform == "win32":
            # Sin esto, la barra de tareas muestra el ícono de Python
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "bassdevv.LikedSongsCleaner")
            root.iconbitmap(default=str(ASSETS_DIR / "icon.ico"))
        else:
            root.iconphoto(True, tk.PhotoImage(file=str(ASSETS_DIR / "icon.png")))
    except Exception:
        pass


def dark_title_bar(window):
    """Oscurece la barra de título (Windows 10/11)."""
    if sys.platform != "win32":
        return
    try:
        window.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
        value = ctypes.c_int(1)
        # 20 = DWMWA_USE_IMMERSIVE_DARK_MODE
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(value),
                                                   ctypes.sizeof(value))
    except Exception:
        pass


def center(window, parent):
    """Centra window sobre parent."""
    window.update_idletasks()
    x = parent.winfo_rootx() + (parent.winfo_width() - window.winfo_width()) // 2
    y = parent.winfo_rooty() + (parent.winfo_height() - window.winfo_height()) // 2
    window.geometry(f"+{max(x, 0)}+{max(y, 0)}")
