"""Diálogo de confirmación de borrado."""
import tkinter as tk
from tkinter import ttk

from . import widgets

CONFIRM_WORD = "BORRAR"


def ask_delete_confirmation(parent, count):
    """Pide escribir BORRAR para confirmar. Devuelve True si se confirmó."""
    dialog = widgets.open_window(parent, "Confirmar")

    frame = ttk.Frame(dialog, padding=24)
    frame.pack()
    ttk.Label(frame, text=f"Se eliminaran {count} canciones de \"Me gusta\".",
              style="Step.TLabel").pack(anchor="w")
    ttk.Label(frame, text="Esta accion no se puede deshacer.",
              style="Danger.TLabel").pack(anchor="w", pady=(4, 16))
    ttk.Label(frame, text=f"Escribe {CONFIRM_WORD} para confirmar:",
              style="Muted.TLabel").pack(anchor="w")

    typed = tk.StringVar()
    entry = ttk.Entry(frame, textvariable=typed, width=36)
    entry.pack(fill="x", pady=(6, 18))

    confirmed = tk.BooleanVar(value=False)

    def accept(_event=None):
        """Cierra confirmando si el texto es correcto."""
        if typed.get() == CONFIRM_WORD:
            confirmed.set(True)
            dialog.destroy()

    buttons = ttk.Frame(frame)
    buttons.pack(anchor="e")
    btn_delete = ttk.Button(buttons, text="Borrar", style="Danger.TButton",
                            command=accept, state="disabled")
    btn_delete.pack(side="right")
    ttk.Button(buttons, text="Cancelar", command=dialog.destroy).pack(side="right", padx=(0, 8))

    typed.trace_add("write", lambda *_: btn_delete.configure(
        state="normal" if typed.get() == CONFIRM_WORD else "disabled"))
    dialog.bind("<Return>", accept)
    dialog.bind("<Escape>", lambda _: dialog.destroy())

    widgets.show_window(dialog, parent)
    dialog.grab_set()
    entry.focus_set()
    parent.wait_window(dialog)
    return confirmed.get()
