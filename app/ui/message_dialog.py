"""Diálogos de mensaje con el tema de la app."""
import tkinter as tk
from tkinter import ttk

from . import theme, widgets

# tipo -> (color, título por defecto)
KINDS = {
    "error": (theme.DANGER, "Ocurrio un error"),
    "warning": (theme.WARNING, "Atencion"),
    "info": (theme.ACCENT, "Listo"),
}


def show_message(parent, message, kind="error", title=None):
    """Muestra un mensaje. Sin title, el primer párrafo del mensaje se usa como título."""
    title, body = _split_title(message, title, KINDS[kind][1])
    dialog, buttons = _build(parent, kind, title, body)

    ok = ttk.Button(buttons, text="Aceptar", command=dialog.destroy,
                    style="Accent.TButton" if kind == "info" else "TButton")
    ok.pack(side="right")
    dialog.bind("<Return>", lambda _: dialog.destroy())
    dialog.bind("<Escape>", lambda _: dialog.destroy())

    _show_modal(dialog, parent, ok)


def ask_yes_no(parent, message, title, yes_text="Si", no_text="No"):
    """Hace una pregunta. Devuelve True si se elige yes_text."""
    dialog, buttons = _build(parent, "warning", title, message)
    answer = tk.BooleanVar(value=False)

    def choose_yes():
        """Responde que sí."""
        answer.set(True)
        dialog.destroy()

    yes = ttk.Button(buttons, text=yes_text, style="Danger.TButton", command=choose_yes)
    yes.pack(side="right")
    no = ttk.Button(buttons, text=no_text, command=dialog.destroy)
    no.pack(side="right", padx=(0, 8))
    dialog.bind("<Escape>", lambda _: dialog.destroy())

    _show_modal(dialog, parent, no)  # foco en la opción segura
    return answer.get()


def _split_title(message, title, default_title):
    """Separa el título del cuerpo del mensaje."""
    message = str(message).strip()
    if title:
        return title, message
    first, _, rest = message.partition("\n\n")
    if rest:
        return first.rstrip("."), rest
    return default_title, message


def _build(parent, kind, title, body):
    """Crea el diálogo con ícono, título y texto. Devuelve (ventana, fila de botones)."""
    color, _ = KINDS[kind]
    dialog = widgets.open_window(parent, title)

    frame = ttk.Frame(dialog, padding=24)
    frame.pack()
    content = ttk.Frame(frame)
    content.pack(fill="x")

    icon = tk.Canvas(content, width=40, height=40, bg=theme.BG, highlightthickness=0)
    icon.create_oval(2, 2, 38, 38, fill=color, outline="")
    _draw_symbol(icon, kind)
    icon.pack(side="left", anchor="n", padx=(0, 16))

    texts = ttk.Frame(content)
    texts.pack(side="left", fill="x")
    ttk.Label(texts, text=title, style="Step.TLabel", wraplength=340).pack(anchor="w")
    ttk.Label(texts, text=body, style="Muted.TLabel", wraplength=340,
              justify="left").pack(anchor="w", pady=(4, 0))

    buttons = ttk.Frame(frame)
    buttons.pack(anchor="e", pady=(20, 0))
    return dialog, buttons


def _draw_symbol(canvas, kind):
    """Dibuja ×, ! o ✓ según el tipo."""
    line = {"fill": "#ffffff", "width": 3.5, "capstyle": "round"}
    if kind == "error":
        canvas.create_line(14, 14, 26, 26, **line)
        canvas.create_line(26, 14, 14, 26, **line)
    elif kind == "warning":
        canvas.create_line(20, 11, 20, 23, **line)
        canvas.create_oval(18, 27, 22, 31, fill="#ffffff", outline="")
    else:
        canvas.create_line(12, 20, 18, 26, 28, 14, joinstyle="round", **line)


def _show_modal(dialog, parent, focus_widget):
    """Muestra el diálogo centrado y espera a que se cierre."""
    widgets.show_window(dialog, parent)
    dialog.grab_set()
    focus_widget.focus_set()
    parent.wait_window(dialog)
