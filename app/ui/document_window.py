"""Ventana de los documentos legales."""
import tkinter as tk
from tkinter import ttk

from .. import legal
from . import theme, widgets


def show_document(parent, document):
    """Muestra un documento de legal.py. Si ya está abierto, lo trae al frente."""
    title, description, sections = document
    window = widgets.open_window(parent, title, key=f"doc:{title}")
    if window is None:
        return

    frame = ttk.Frame(window, padding=24)
    frame.pack(fill="both", expand=True)

    ttk.Label(frame, text=title, style="Title.TLabel").pack(anchor="w")
    ttk.Label(frame, text=f"Última actualización: {legal.LAST_UPDATED}",
              style="Small.TLabel").pack(anchor="w", pady=(2, 10))
    ttk.Label(frame, text=description, style="Muted.TLabel", wraplength=500,
              justify="left").pack(anchor="w", pady=(0, 14))

    box = tk.Frame(frame, bg=theme.SURFACE, highlightthickness=1,
                   highlightbackground=theme.BORDER)
    box.pack(fill="both", expand=True)
    text = tk.Text(box, width=60, height=17, wrap="word", bg=theme.SURFACE, fg=theme.MUTED,
                   font=theme.FONT, relief="flat", borderwidth=0, highlightthickness=0,
                   padx=20, pady=16, spacing2=3, cursor="arrow")
    scrollbar = ttk.Scrollbar(box, command=text.yview)
    text.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    text.pack(side="left", fill="both", expand=True)
    _fill_text(text, sections)

    ttk.Button(frame, text="Cerrar", command=window.destroy).pack(anchor="e", pady=(16, 0))
    window.bind("<Escape>", lambda _: window.destroy())
    widgets.show_window(window, parent)


def _fill_text(text, sections):
    """Escribe las cláusulas en el cuadro de texto."""
    text.tag_configure("clause", font=("Segoe UI", 10, "bold"), foreground=theme.TEXT,
                       spacing1=14, spacing3=4)
    text.tag_configure("first", spacing1=0)
    text.tag_configure("body", lmargin1=18, lmargin2=18)

    for i, (heading, body) in enumerate(sections):
        tags = ("clause", "first") if i == 0 else ("clause",)
        text.insert("end", f"{heading}\n", tags)
        text.insert("end", body + ("\n" if i < len(sections) - 1 else ""), "body")
    text.configure(state="disabled")
