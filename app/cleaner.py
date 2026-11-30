"""Autenticación con Spotify y lectura y borrado de los "Me gusta"."""
import base64
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from string import Template
from urllib.parse import parse_qs, urlparse

import requests
import spotipy
from requests.adapters import HTTPAdapter
from spotipy.cache_handler import MemoryCacheHandler
from spotipy.oauth2 import SpotifyOAuth
from urllib3.util.retry import Retry

from . import ASSETS_DIR

LIBRARY_URL = "https://api.spotify.com/v1/me/library"
BATCH_SIZE = 40
REDIRECT_URI = "http://127.0.0.1:8888/callback"

AUTH_TIMEOUT = 180  # segundos para autorizar en el navegador

# Página que ve el usuario en el navegador al aceptar o rechazar la autorización.
AUTH_PAGE_FILE = ASSETS_DIR / "auth_page.html"
LOGO_FILE = ASSETS_DIR / "icon.png"

AUTH_PAGE_OK = {
    "kind": "ok",
    "icon": '<polyline points="20 6 9 17 4 12"/>',
    "title": "Autorización completada",
    "message": 'Ya puedes cerrar esta pestaña y volver a la app.',
}
AUTH_PAGE_ERROR = {
    "kind": "error",
    "icon": '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
    "title": "Autorización rechazada",
    "message": 'No se dio acceso a tu cuenta. Cierra esta pestaña y vuelve a intentarlo '
               'desde la app.',
}


def render_auth_page(values):
    """Arma el HTML de la página de autorización con el logo incrustado."""
    try:
        template = AUTH_PAGE_FILE.read_text(encoding="utf-8")
    except OSError:
        return f"<h2>{values['title']}</h2><p>{values['message']}</p>"

    # Va incrustado porque el servidor se cierra al responder y no podría servirlo aparte
    try:
        logo = "data:image/png;base64," + base64.b64encode(LOGO_FILE.read_bytes()).decode()
    except OSError:
        logo = ""  # la página oculta la imagen si está vacía
    return Template(template).safe_substitute(values, logo=logo)


class LikedSongsCleaner:
    """Lee y borra las canciones de "Me gusta" de una cuenta."""

    def __init__(self, client_id, client_secret):
        """Configura la conexión. La autenticación se hace en authenticate()."""
        if not client_id or not client_secret:
            raise RuntimeError("Ingresa el Client ID y el Client Secret.")

        self.client_id = client_id
        self.client_secret = client_secret
        self.auth = SpotifyOAuth(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=REDIRECT_URI,
            scope="user-library-read user-library-modify",
            # El token no se guarda en disco
            cache_handler=MemoryCacheHandler(),
        )
        self.spotify = spotipy.Spotify(auth_manager=self.auth)

    def authenticate(self, should_stop=None, on_waiting=None):
        """Obtiene el token, abriendo el navegador si hace falta.
        on_waiting() se llama al abrir el navegador. Devuelve False si se cancela
        con should_stop()."""
        if self.auth.validate_token(self.auth.get_cached_token()):
            return True

        # Con un Client ID inválido Spotify no redirige, así que se valida antes
        self.check_credentials()

        self.open_authorization_page()
        if on_waiting:
            on_waiting()
        query = self._wait_for_redirect(should_stop)
        if query is None:
            return False

        if "error" in query:
            raise RuntimeError(f"Spotify rechazo la autorizacion: {query['error'][0]}")
        # Canjea el código por el token
        try:
            self.auth.get_access_token(query["code"][0], as_dict=False, check_cache=False)
        except spotipy.SpotifyOauthError as error:
            raise RuntimeError(f"Spotify no entrego el acceso: {error}") from error
        return True

    def check_credentials(self):
        """Valida el Client ID y el Client Secret sin abrir el navegador."""
        try:
            response = requests.post(
                "https://accounts.spotify.com/api/token",
                data={"grant_type": "client_credentials"},
                auth=(self.client_id, self.client_secret),
                timeout=15,
            )
        except requests.RequestException as error:
            raise RuntimeError("No se pudo conectar con Spotify. Revisa tu conexion "
                               "a internet.") from error

        if response.ok:
            return
        try:
            description = response.json().get("error_description", "")
        except ValueError:
            description = ""

        if description == "Invalid client":
            raise RuntimeError("El Client ID no es valido.\n\nCopialo de nuevo desde "
                               "Settings en el Dashboard de Spotify.")
        if description == "Invalid client secret":
            raise RuntimeError("El Client Secret no es correcto.\n\nCopialo de nuevo desde "
                               "Settings en el Dashboard de Spotify (\"View client secret\").")
        raise RuntimeError(f"Spotify rechazo las credenciales ({response.status_code}: "
                           f"{description or response.text[:200]}).")

    def open_authorization_page(self):
        """Abre la página de autorización de Spotify en el navegador."""
        webbrowser.open(self.auth.get_authorize_url())

    @staticmethod
    def _wait_for_redirect(should_stop):
        """Espera la redirección de Spotify en un servidor local.
        Devuelve los parámetros recibidos (code o error), o None si se cancela."""
        received = {}

        class Handler(BaseHTTPRequestHandler):
            """Recibe la redirección del navegador."""

            def do_GET(self):
                """Guarda los parámetros y responde con la página de autorización."""
                query = parse_qs(urlparse(self.path).query)
                if "code" in query or "error" in query:
                    received.update(query)
                page = AUTH_PAGE_ERROR if "error" in query else AUTH_PAGE_OK
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(render_auth_page(page).encode("utf-8"))

            def log_message(self, *args):
                """Desactiva el registro: en el .exe no hay consola y fallaría."""

        port = urlparse(REDIRECT_URI).port
        try:
            server = HTTPServer(("127.0.0.1", port), Handler)
        except OSError as error:
            raise RuntimeError(f"El puerto {port} esta ocupado por otro programa.") from error

        server.timeout = 0.5  # para revisar should_stop() cada medio segundo
        deadline = time.time() + AUTH_TIMEOUT
        try:
            while not received:
                if should_stop and should_stop():
                    return None
                if time.time() > deadline:
                    raise RuntimeError("No se completo la autorizacion en el navegador a tiempo.")
                server.handle_request()
        finally:
            server.server_close()
        return received

    @staticmethod
    def _create_session():
        """Sesión HTTP que reintenta ante errores de red, 429 y 5xx."""
        retries = Retry(
            total=5,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["DELETE"],
        )
        session = requests.Session()
        session.mount("https://", HTTPAdapter(max_retries=retries))
        return session

    def fetch_tracks(self, on_progress=None):
        """Devuelve las URIs de todas las canciones de "Me gusta"."""
        tracks = []
        page = self.spotify.current_user_saved_tracks(limit=50)
        total = page["total"]

        while page:
            for item in page["items"]:
                track = item.get("track")
                if track and track.get("uri"):
                    tracks.append(track["uri"])

            if on_progress:
                on_progress(len(tracks), total)
            page = self.spotify.next(page) if page.get("next") else None

        return tracks

    def delete_tracks(self, tracks, on_progress=None, should_stop=None):
        """Borra las canciones por lotes y devuelve cuántas se borraron."""
        session = self._create_session()
        total = len(tracks)
        deleted = 0
        start_time = time.time()

        try:
            for start in range(0, total, BATCH_SIZE):
                if should_stop and should_stop():
                    break

                batch = tracks[start:start + BATCH_SIZE]

                # Renueva el token si expiró
                token = self.auth.get_access_token(as_dict=False)
                response = session.delete(
                    LIBRARY_URL,
                    headers={"Authorization": f"Bearer {token}"},
                    params={"uris": ",".join(batch)},
                    timeout=30,
                )
                response.raise_for_status()

                deleted += len(batch)
                remaining = (time.time() - start_time) / deleted * (total - deleted)
                if on_progress:
                    on_progress(deleted, total, int(remaining))

                time.sleep(0.2)

        except Exception as error:
            raise RuntimeError(
                f"{error}\n\nSe eliminaron {deleted} de {total}. Vuelve a intentarlo para continuar."
            ) from error

        return deleted
