"""Términos de uso y Política de privacidad."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

LAST_UPDATED = "29 de noviembre de 2026"
CONTACT = "https://github.com/bassdevv"

# (título, descripción, [(subtítulo, texto), ...])
TERMS = ("Términos de uso",
         "Estos Términos de uso regulan el uso de Liked Songs Cleaner. Al marcar la casilla de aceptación declaras haberlos leído y aceptado.", [
    ("1. Aceptación",
     "Al usar Liked Songs Cleaner (\"la app\") aceptas estos Términos de uso y la "
     "Política de privacidad. Si no estás de acuerdo, no uses la app."),
    ("2. Qué hace la app",
     "La app elimina las canciones de tu lista \"Me gusta\" de Spotify usando la API "
     "oficial de Spotify y una app que tú mismo creas en el Dashboard de Spotify. "
     "La eliminación es irreversible: ni la app ni Spotify ofrecen una forma de deshacerla."),
    ("3. Relación con Spotify",
     "La app no está afiliada, asociada ni respaldada por Spotify. No se hace ninguna "
     "garantía ni declaración en nombre de Spotify. Spotify no tiene obligación de dar "
     "soporte ni mantenimiento a la app."),
    ("4. Sin garantía",
     "La app se entrega \"tal cual\" y \"según disponibilidad\", sin garantías de ningún "
     "tipo, expresas o implícitas, incluidas las de comerciabilidad, idoneidad para un "
     "fin particular y no infracción."),
    ("5. Responsabilidad",
     "El autor es el responsable de la app. En la máxima medida permitida por la ley, ni "
     "el autor ni terceros, incluido Spotify, serán responsables por daños de ningún tipo, "
     "incluida la pérdida de canciones u otros datos. Usas la app bajo tu propio riesgo."),
    ("6. Uso permitido",
     "Debes usar la app solo con tu propia cuenta, para uso personal, y cumpliendo los "
     "Términos de uso de Spotify y sus Developer Terms. Está prohibido modificar, "
     "descompilar, hacer ingeniería inversa o crear obras derivadas de la plataforma, "
     "el servicio o el contenido de Spotify."),
    ("7. Tus credenciales",
     "Eres responsable de tu Client ID y tu Client Secret. No los compartas ni los publiques."),
    ("8. Licencia del código",
     "El código de la app se distribuye bajo la licencia MIT. Esa licencia no otorga "
     "ningún derecho sobre Spotify, su marca ni su contenido."),
    ("9. Cambios",
     "Estos términos pueden actualizarse. La versión vigente es la incluida en la app."),
    ("10. Contacto", CONTACT),
])

PRIVACY = ("Política de privacidad",
           "Esta Política de privacidad describe qué información utiliza Liked Songs Cleaner, con qué finalidad y con quién se comunica.", [
    ("1. Información general",
     "Liked Songs Cleaner no recopila, guarda ni comparte tus datos personales. "
     "No tiene servidores propios, analítica ni publicidad."),
    ("2. Datos que utiliza la app",
     "Mientras la ventana está abierta, la app usa: el Client ID y el Client Secret que "
     "ingresas, el token de acceso que entrega Spotify y la lista de identificadores de "
     "tus canciones de \"Me gusta\". Todo esto existe solo en la memoria del equipo y se "
     "descarta al cerrar la app. No se escribe nada en disco."),
    ("3. Comunicaciones",
     "La app solo se comunica con los servidores de Spotify (accounts.spotify.com y "
     "api.spotify.com) y con un servidor temporal en tu propio equipo (127.0.0.1:8888) "
     "que recibe la autorización del navegador. No envía datos al autor ni a terceros."),
    ("4. Permisos solicitados",
     "user-library-read, para leer tus canciones de \"Me gusta\", y user-library-modify, "
     "para eliminarlas. No pide acceso a tu correo, playlists ni historial."),
    ("5. Spotify",
     "El uso de tu cuenta de Spotify se rige por la Política de privacidad de Spotify: "
     "spotify.com/legal/privacy-policy"),
    ("6. Revocación del acceso",
     "Puedes quitarle el acceso a tu cuenta en cualquier momento en "
     "spotify.com/account/apps, con el botón \"Quitar acceso\"."),
    ("7. Cambios", "Esta política puede actualizarse. La versión vigente es la incluida en la app."),
    ("8. Contacto", CONTACT),
])


def to_markdown(document):
    """Convierte un documento a Markdown."""
    title, description, sections = document
    lines = [f"# {title}", "", f"*Última actualización: {LAST_UPDATED}*", "",
             f"> {description}", ""]
    for heading, text in sections:
        lines += [f"## {heading}", "", text, ""]
    return "\n".join(lines)


# Genera TERMINOS.md y PRIVACIDAD.md. La app no lo ejecuta: los .md quedan
# desactualizados hasta que corras, desde la carpeta principal del proyecto:
#     python -m app.legal
if __name__ == "__main__":
    for filename, document in (("TERMINOS.md", TERMS), ("PRIVACIDAD.md", PRIVACY)):
        (PROJECT_ROOT / filename).write_text(to_markdown(document), encoding="utf-8")
        print("Generado", filename)
