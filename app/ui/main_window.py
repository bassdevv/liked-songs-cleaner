"""Ventana principal."""
import threading
import tkinter as tk
from tkinter import ttk

from .. import APP_NAME, legal
from ..cleaner import REDIRECT_URI, LikedSongsCleaner
from . import theme, widgets
from .background import BackgroundRunner
from .confirm_dialog import ask_delete_confirmation
from .document_window import show_document
from .help_window import show_help
from .message_dialog import ask_yes_no, show_message

# Si la Redirect URI está mal, Spotify no redirige y la app no puede detectarlo
REDIRECT_HINT = f"¿Spotify muestra un error? Revisa que la Redirect URI sea {REDIRECT_URI}"


class App(tk.Tk):
    """Ventana principal de la app."""

    def __init__(self):
        """Crea la ventana y sus controles."""
        theme.enable_dpi_awareness()
        super().__init__()
        self.title(APP_NAME)
        self.resizable(False, False)
        theme.set_app_icon(self)
        theme.apply(self)

        self.cleaner = None
        self.tracks = []
        self.stop_event = threading.Event()
        self.working = False
        self.authorizing = False  # esperando la autorización en el navegador
        self.runner = BackgroundRunner(self, on_error=self._show_error,
                                       on_finish=lambda: self._set_working(False))

        frame = ttk.Frame(self, padding=24)
        frame.pack()
        self._build_header(frame)
        self._build_credentials(frame)
        self._build_progress(frame)
        self._build_terms(frame)
        self._build_buttons(frame)

        theme.dark_title_bar(self)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # Construcción de la interfaz

    def _build_header(self, parent):
        """Título, botón "¿Cómo usar?" y descripción."""
        top = ttk.Frame(parent)
        top.pack(fill="x")
        ttk.Label(top, text=APP_NAME, style="Title.TLabel").pack(side="left")
        ttk.Button(top, text="¿Cómo usar?", style="Help.TButton",
                   command=lambda: show_help(self)).pack(side="right")
        ttk.Label(parent, text="Elimina todas tus canciones de \"Me gusta\" en Spotify.",
                  style="Muted.TLabel").pack(anchor="w", pady=(0, 18))

    def _build_credentials(self, parent):
        """Campos de credenciales y Redirect URI."""
        box = ttk.LabelFrame(parent, text=" Tu app del Dashboard de Spotify for Developers ",
                             padding=12)
        box.pack(fill="x", pady=(0, 18))

        self.client_id = tk.StringVar()
        self.client_secret = tk.StringVar()
        # Hay que conservar la referencia: si se pierde, el campo queda vacío
        self.redirect_uri = tk.StringVar(value=REDIRECT_URI)

        widgets.add_field(box, 0, "Client ID:", self.client_id)
        widgets.add_field(box, 1, "Client Secret:", self.client_secret, show="*")
        widgets.add_field(box, 2, "Redirect URI:", self.redirect_uri, state="readonly")

    def _build_progress(self, parent):
        """Estado, barra de progreso y detalle."""
        self.status = ttk.Label(parent, text="Acepta los terminos y presiona \"Buscar canciones\".")
        self.status.pack(anchor="w")
        self.progress = ttk.Progressbar(parent, maximum=1)
        self.progress.pack(fill="x", pady=10)
        self.detail = ttk.Label(parent, text="", style="Muted.TLabel", wraplength=470)
        self.detail.pack(anchor="w")

    def _build_terms(self, parent):
        """Casilla de aceptación de los Términos y la Política de privacidad."""
        row = ttk.Frame(parent)
        row.pack(anchor="w", pady=(18, 0))

        self.accepted = tk.BooleanVar(value=False)
        self.accepted.trace_add("write", lambda *_: self._refresh_fetch_button())
        ttk.Checkbutton(row, text="Acepto los", variable=self.accepted).pack(side="left")
        widgets.make_link(row, "Términos de uso",
                          lambda: show_document(self, legal.TERMS)).pack(side="left")
        ttk.Label(row, text="y la").pack(side="left", padx=4)
        widgets.make_link(row, "Política de privacidad",
                          lambda: show_document(self, legal.PRIVACY)).pack(side="left")

    def _build_buttons(self, parent):
        """Botones Buscar canciones, Borrar todo y Detener."""
        row = ttk.Frame(parent)
        row.pack(pady=(14, 0))
        self.btn_fetch = ttk.Button(row, text="Buscar canciones", command=self._on_fetch,
                                    style="Accent.TButton", state="disabled")
        self.btn_delete = ttk.Button(row, text="Borrar todo", command=self._on_delete,
                                     style="Danger.TButton", state="disabled")
        self.btn_stop = ttk.Button(row, text="Detener", command=self._on_stop,
                                   state="disabled")
        for button in (self.btn_fetch, self.btn_delete, self.btn_stop):
            button.pack(side="left", padx=5)

    # Actualización de la interfaz

    def _set_status(self, text):
        """Cambia el texto de estado."""
        self.status.configure(text=text)

    def _set_progress(self, current, total, detail):
        """Actualiza la barra de progreso y el texto de detalle."""
        self.progress.configure(maximum=max(total, 1), value=current)
        self.detail.configure(text=detail)

    def _set_working(self, working, can_stop=False):
        """Activa o desactiva los botones según haya una tarea en curso."""
        self.working = working
        self.btn_delete.configure(state="normal" if not working and self.tracks else "disabled")
        self.btn_stop.configure(state="normal" if working and can_stop else "disabled")
        self._refresh_fetch_button()

    def _set_authorizing(self, authorizing):
        """Entra o sale del modo de espera de la autorización."""
        self.authorizing = authorizing
        if authorizing:
            self.detail.configure(text=REDIRECT_HINT)
        elif self.detail.cget("text") == REDIRECT_HINT:
            self.detail.configure(text="")
        self._refresh_fetch_button()

    def _refresh_fetch_button(self):
        """Actualiza el texto y el estado del botón Buscar."""
        if self.authorizing:
            self.btn_fetch.configure(text="Abrir navegador de nuevo", state="normal")
        else:
            enabled = self.accepted.get() and not self.working
            self.btn_fetch.configure(text="Buscar canciones",
                                     state="normal" if enabled else "disabled")

    def _show_error(self, error):
        """Muestra el error en el estado y en un diálogo."""
        self._set_status("Ocurrio un error.")
        show_message(self, error, kind="error")

    def _start(self, task, *args, can_stop=False):
        """Desactiva los botones y ejecuta task en segundo plano."""
        self._set_working(True, can_stop)
        self.runner.run(task, *args)

    # Acciones de los botones

    def _on_fetch(self):
        """Botón Buscar: inicia la lectura, o reabre el navegador si ya se espera
        la autorización."""
        if self.authorizing:
            self.cleaner.open_authorization_page()
            return
        if not self.accepted.get():
            return

        client_id = self.client_id.get().strip()
        client_secret = self.client_secret.get().strip()
        if not client_id or not client_secret:
            show_message(self, "Ingresa el Client ID y el Client Secret de tu app del "
                               "Dashboard de Spotify.", kind="warning", title="Faltan datos")
            return

        self.tracks = []
        self.stop_event.clear()
        self._set_status("Comprobando credenciales...")
        self._start(self._fetch_task, client_id, client_secret, can_stop=True)

    def _on_delete(self):
        """Botón Borrar todo: pide confirmación e inicia el borrado."""
        if not ask_delete_confirmation(self, len(self.tracks)):
            self._set_status("Operacion cancelada.")
            return

        self.stop_event.clear()
        self._set_status("Eliminando canciones...")
        self._start(self._delete_task, can_stop=True)

    def _on_stop(self):
        """Botón Detener: cancela la autorización o el borrado."""
        self.stop_event.set()
        self._set_status("Deteniendo...")

    def _on_close(self):
        """Pide confirmación antes de cerrar si hay una tarea en curso."""
        if self.working and not ask_yes_no(
                self, "Hay un proceso en curso. Si sales ahora, se detendra.",
                title="¿Salir de todas formas?", yes_text="Salir", no_text="Seguir"):
            return
        self.stop_event.set()
        self.destroy()

    # Tareas (corren en otro hilo)

    def _fetch_task(self, client_id, client_secret):
        """Autentica y lee las canciones. Si las credenciales no cambiaron, reutiliza
        la conexión para no abrir el navegador otra vez."""
        ui = self.runner.ui
        if (self.cleaner is None or self.cleaner.client_id != client_id
                or self.cleaner.client_secret != client_secret):
            self.cleaner = LikedSongsCleaner(client_id, client_secret)

        try:
            authorized = self.cleaner.authenticate(should_stop=self.stop_event.is_set,
                                                   on_waiting=self._auth_waiting)
        finally:
            ui(self._set_authorizing, False)
        if not authorized:
            ui(self._set_status, "Autenticacion cancelada.")
            return

        ui(self._set_working, True)  # la lectura no se puede detener
        ui(self._set_status, "Leyendo biblioteca...")
        self.tracks = self.cleaner.fetch_tracks(on_progress=self._fetch_progress)

        if self.tracks:
            ui(self._set_status, f"Se encontraron {len(self.tracks)} canciones.")
        else:
            ui(self._set_status, "No hay canciones guardadas.")

    def _auth_waiting(self):
        """Se llama al abrir el navegador."""
        self.runner.ui(self._set_status, "Autoriza la app en el navegador...")
        self.runner.ui(self._set_authorizing, True)

    def _fetch_progress(self, current, total):
        """Muestra el avance de la lectura."""
        self.runner.ui(self._set_progress, current, total,
                       f"{current} de {total} canciones leidas")

    def _delete_task(self):
        """Borra las canciones y muestra el resultado."""
        deleted = self.cleaner.delete_tracks(
            self.tracks,
            on_progress=self._delete_progress,
            should_stop=self.stop_event.is_set,
        )
        self.tracks = self.tracks[deleted:]

        if self.stop_event.is_set():
            text = f"Detenido. Se eliminaron {deleted} canciones."
        else:
            text = f"Proceso finalizado. Se eliminaron {deleted} canciones."
        self.runner.ui(self._set_status, text)
        self.runner.ui(show_message, self, text, "info")

    def _delete_progress(self, current, total, remaining):
        """Muestra el avance del borrado."""
        self.runner.ui(self._set_progress, current, total,
                       f"{current} de {total} eliminadas - restante aprox: {remaining}s")
