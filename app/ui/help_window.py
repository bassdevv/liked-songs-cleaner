"""Ventana "¿Cómo usar?"."""
import webbrowser
from tkinter import ttk

from .. import APP_NAME, APP_VERSION, AUTHOR, AUTHOR_URL
from ..cleaner import REDIRECT_URI
from . import widgets

DASHBOARD_URL = "https://developer.spotify.com/dashboard"

# (título del paso, [líneas])
HELP_STEPS = [
    ("1. Crea una app en Spotify (solo la primera vez)", [
        "Entra al Dashboard de Spotify e inicia sesion.",
        "Presiona \"Create app\" y ponle cualquier nombre y descripcion.",
        f"En \"Redirect URIs\" agrega exactamente: {REDIRECT_URI}",
        "En \"Which API/SDKs\" marca \"Web API\" y guarda.",
        "En \"Settings\" copia el Client ID y el Client Secret.",
    ]),
    ("2. Busca tus canciones", [
        "Pega el Client ID y el Client Secret en esta ventana.",
        "Presiona \"Buscar canciones\". Se abre el navegador: acepta los permisos.",
        "Si cerraste el navegador, presiona \"Abrir navegador de nuevo\".",
    ]),
    ("3. Borra", [
        "Presiona \"Borrar todo\" y escribe BORRAR para confirmar.",
        "Puedes frenar el proceso con \"Detener\".",
    ]),
    ("4. Quitar el acceso (opcional)", [
        "Cuando termines, puedes quitarle el acceso a tu cuenta en "
        "spotify.com/account/apps (boton \"Quitar acceso\").",
    ]),
]


def show_help(parent):
    """Muestra las instrucciones. Si ya están abiertas, las trae al frente."""
    window = widgets.open_window(parent, f"Como usar {APP_NAME}", key="help")
    if window is None:
        return

    frame = ttk.Frame(window, padding=24)
    frame.pack()

    ttk.Label(frame, text=f"Como usar {APP_NAME}", style="Title.TLabel").pack(anchor="w")
    widgets.make_link(frame, DASHBOARD_URL, lambda: webbrowser.open(DASHBOARD_URL)).pack(
        anchor="w", pady=(4, 12))

    area, steps = widgets.scrollable_area(frame, height=330)
    area.pack(fill="x")
    _build_steps(steps)

    ttk.Button(frame, text="Entendido", style="Accent.TButton",
               command=window.destroy).pack(pady=(18, 0))
    _build_footer(frame)
    window.bind("<Escape>", lambda _: window.destroy())
    widgets.show_window(window, parent)


def _build_steps(parent):
    """Agrega los pasos y la nota final."""
    for i, (title, lines) in enumerate(HELP_STEPS):
        ttk.Label(parent, text=title, style="Step.TLabel").pack(
            anchor="w", pady=(0 if i == 0 else 16, 4))
        for line in lines:
            ttk.Label(parent, text=f"•  {line}", style="Muted.TLabel",
                      wraplength=440).pack(anchor="w", padx=(8, 0), pady=1)

    ttk.Label(parent, text="La app no guarda nada: cada vez que la abras debes "
                           "ingresar el Client ID y el Client Secret.",
              style="Muted.TLabel", wraplength=450).pack(anchor="w", pady=(18, 0))


def _build_footer(parent):
    """Agrega versión, autor y aviso de no afiliación."""
    ttk.Separator(parent).pack(fill="x", pady=(18, 10))
    ttk.Label(parent, text=f"{APP_NAME} v{APP_VERSION} · Licencia MIT",
              style="Small.TLabel").pack()
    widgets.make_link(parent, f"Hecho por {AUTHOR} (GitHub)",
                      lambda: webbrowser.open(AUTHOR_URL), small=True).pack()
    ttk.Label(parent, text="No esta afiliado ni respaldado por Spotify.",
              style="Small.TLabel").pack()
