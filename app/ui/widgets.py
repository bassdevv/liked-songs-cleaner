"""Componentes reutilizables de la interfaz."""
import tkinter as tk
from tkinter import ttk

from . import theme

# Ventanas abiertas por key, para no duplicarlas
_open_windows = {}


def add_field(parent, row, label, variable, **options):
    """Agrega una fila con etiqueta y campo de texto."""
    ttk.Label(parent, text=label, style="Muted.TLabel").grid(
        row=row, column=0, sticky="w", pady=4)
    ttk.Entry(parent, textvariable=variable, width=45, **options).grid(
        row=row, column=1, padx=(10, 0), pady=4)


def make_link(parent, text, command, small=False):
    """Crea un enlace que ejecuta command al hacer clic."""
    link = ttk.Label(parent, text=text, cursor="hand2",
                     style="SmallLink.TLabel" if small else "Link.TLabel")
    link.bind("<Button-1>", lambda _: command())
    return link


def scrollable_area(parent, height):
    """Crea un área con scroll vertical. Devuelve (contenedor, interior)."""
    container = ttk.Frame(parent)
    canvas = tk.Canvas(container, height=height, bg=theme.BG, highlightthickness=0,
                       borderwidth=0)
    scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    inner = ttk.Frame(canvas)
    canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    def on_resize(_event):
        """Ajusta la zona desplazable al contenido."""
        canvas.configure(width=inner.winfo_reqwidth(), scrollregion=canvas.bbox("all"))

    def on_wheel(event):
        """Desplaza con la rueda del mouse."""
        canvas.yview_scroll(int(-event.delta / 120) * 3, "units")

    inner.bind("<Configure>", on_resize)
    # La rueda solo actúa con el puntero encima
    container.bind("<Enter>", lambda _: canvas.bind_all("<MouseWheel>", on_wheel))
    container.bind("<Leave>", lambda _: canvas.unbind_all("<MouseWheel>"))

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y", padx=(8, 0))
    return container, inner


def open_window(parent, title, key=None):
    """Crea una ventana secundaria. Si ya hay una abierta con la misma key,
    la trae al frente y devuelve None."""
    existing = _open_windows.get(key)
    if key and existing and existing.winfo_exists():
        existing.lift()
        return None

    window = tk.Toplevel(parent, bg=theme.BG)
    window.title(title)
    window.resizable(False, False)
    window.transient(parent)
    if key:
        _open_windows[key] = window
    return window


def show_window(window, parent):
    """Oscurece la barra de título y centra la ventana."""
    theme.dark_title_bar(window)
    theme.center(window, parent)
