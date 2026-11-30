"""Punto de entrada de Liked Songs Cleaner."""
import tkinter as tk
from tkinter import messagebox

try:
    from app.ui import App
except ImportError as error:
    tk.Tk().withdraw()
    messagebox.showerror(
        "Liked Songs Cleaner",
        f"Falta una dependencia ({error.name}).\n\n"
        "Instalalas con:\npip install -r requirements.txt",
    )
    raise SystemExit(1)


if __name__ == "__main__":
    App().mainloop()
