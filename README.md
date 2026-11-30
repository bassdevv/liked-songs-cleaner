<p align="center"><img src="assets/icon.png" width="128" alt="Ícono de Liked Songs Cleaner"></p>

<h1 align="center">Liked Songs Cleaner</h1>

<p align="center">
  <img src="https://img.shields.io/badge/versión-1.0.0-3fb950" alt="Versión 1.0.0">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licencia-MIT-blue" alt="Licencia MIT"></a>
  <img src="https://img.shields.io/badge/plataforma-Windows-0078D6" alt="Windows">
  <br>
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/interfaz-Tkinter-2b2d31" alt="Tkinter">
  <img src="https://img.shields.io/badge/spotipy-2.23%2B-2b2d31" alt="spotipy">
  <img src="https://img.shields.io/badge/requests-2.31%2B-2b2d31" alt="requests">
  <img src="https://img.shields.io/badge/API-Spotify%20Web%20API-2b2d31" alt="Spotify Web API">
</p>

Aplicación de escritorio que **elimina todas las canciones de tu lista "Me gusta"** (Tus canciones guardadas) en Spotify.

> ⚠️ **Acción irreversible.** La app borra *todos* tus "Me gusta". Spotify no ofrece una forma de deshacerlo.

## ¿Por qué?

Spotify no tiene una opción para vaciar "Me gusta": hay que quitar las canciones una por una. Con cientos o miles de canciones guardadas, eso puede tomar horas. Esta app lo hace por ti en pocos minutos, por ejemplo si quieres empezar tu biblioteca desde cero.

Además, con muchas canciones guardadas Spotify a veces se buguea y se vuelve inutilizable, así que vaciar la lista también puede ayudar.

## Qué hace

1. **Se autentica** con tu cuenta de Spotify mediante OAuth: abre el navegador para que autorices la app.
2. **Lee tu biblioteca** completa de canciones guardadas, mostrando una barra de progreso.
3. **Pide confirmación**: debes escribir `BORRAR` para continuar.
4. **Elimina las canciones** en lotes de 40, mostrando progreso y tiempo restante estimado. Puedes detenerlo con el botón **Detener**.

### Manejo de errores

- **Credenciales incorrectas:** antes de abrir el navegador, la app comprueba con Spotify el Client ID y el Client Secret, y avisa cuál está mal.
- **Reintentos automáticos** (hasta 5, con espera creciente) ante cortes de red, límite de peticiones (`429`) y errores temporales del servidor (`5xx`).
- **Token expirado:** se renueva solo.
- **Cualquier otro error** se muestra en una ventana, indicando cuántas canciones alcanzó a borrar. Al volver a intentarlo continúa con las que quedan.

## 1. Crear una app en Spotify

Cada persona necesita su propia app de Spotify (es gratis):

1. Entra al [Spotify Developer Dashboard](https://developer.spotify.com/dashboard) y presiona **Create app**. Ponle cualquier nombre y descripción.
2. En **Redirect URIs**, agrega esta dirección (debe coincidir exactamente):
   ```
   http://127.0.0.1:8888/callback
   ```
3. En **Which API/SDKs are you planning to use?**, marca **Web API** y guarda.
4. En **Settings**, copia el **Client ID** y el **Client Secret**.

## 2. Usar la app

1. Abre `LikedSongsCleaner.exe` (o `python main.py`).
2. Pega tu **Client ID** y **Client Secret** en la ventana (no se guardan).
3. Presiona **Buscar canciones**. Se abre el navegador para que autorices la app.
4. Presiona **Borrar todo** y escribe `BORRAR` para confirmar.

## Ejecutar desde el código

Requiere Python 3.8 o superior.

```bash
pip install -r requirements.txt
python main.py
```

## Compilación

Crea un `.exe` para usar la app sin tener Python instalado. **Antes de compilar, elige una de estas dos formas:**

| Forma | Resultado | Ventajas | Desventajas |
|---|---|---|---|
| **Carpeta** (recomendada) | Una carpeta con `LikedSongsCleaner.exe` y los archivos que necesita. Para compartirla, comprímela en un `.zip` | Abre más rápido y los antivirus la marcan menos | Son varios archivos |
| **Un solo `.exe`** (onefile) | Un único archivo `LikedSongsCleaner.exe` | Más fácil de compartir | Tarda más en abrir (cada vez se descomprime en una carpeta temporal) y los antivirus lo marcan más |

### Opción recomendada: Nuitka

Nuitka traduce el código a C y lo compila a un ejecutable nativo. Suele generar menos falsos positivos en los antivirus que PyInstaller. La primera vez descarga un compilador de C automáticamente, y compilar tarda algunos minutos.

```bash
pip install nuitka
```

**Carpeta** (el resultado queda en `build/main.dist/`):

```bash
python -m nuitka --standalone --assume-yes-for-downloads --enable-plugin=tk-inter --windows-console-mode=disable --include-data-dir=assets=assets --windows-icon-from-ico=assets/icon.ico --output-filename=LikedSongsCleaner.exe --output-dir=build --product-name="Liked Songs Cleaner" --product-version=1.0.0 --file-version=1.0.0 --company-name=bassdevv --file-description="Liked Songs Cleaner" --copyright="MIT License - bassdevv" main.py
```

**Un solo `.exe`** (el resultado es `build/LikedSongsCleaner.exe`):

```bash
python -m nuitka --onefile --assume-yes-for-downloads --enable-plugin=tk-inter --windows-console-mode=disable --include-data-dir=assets=assets --windows-icon-from-ico=assets/icon.ico --output-filename=LikedSongsCleaner.exe --output-dir=build --product-name="Liked Songs Cleaner" --product-version=1.0.0 --file-version=1.0.0 --company-name=bassdevv --file-description="Liked Songs Cleaner" --copyright="MIT License - bassdevv" main.py
```

| Opción | Para qué |
|---|---|
| `--standalone` | Genera la carpeta. Incluye Python y las librerías: no hace falta tenerlos instalados |
| `--onefile` | Igual que `--standalone`, pero empaqueta todo en un solo `.exe` |
| `--assume-yes-for-downloads` | Descarga sin preguntar el compilador de C que necesita (solo la primera vez) |
| `--enable-plugin=tk-inter` | Incluye Tkinter, que usa la interfaz |
| `--windows-console-mode=disable` | No abre una consola junto a la ventana |
| `--include-data-dir=assets=assets` | Incluye el ícono y la página de autorización |
| `--windows-icon-from-ico` | Ícono del archivo `.exe` |
| `--product-name`, `--company-name`, etc. | Información de versión del `.exe` (clic derecho → Propiedades → Detalles) |

### Alternativa: PyInstaller

Más rápido de compilar, pero con más falsos positivos en los antivirus.

```bash
pip install pyinstaller
```

**Carpeta** (el resultado queda en `dist/LikedSongsCleaner/`):

```bash
python -m PyInstaller --onedir --noupx --windowed --name LikedSongsCleaner --icon assets/icon.ico --add-data "assets;assets" main.py
```

**Un solo `.exe`** (el resultado es `dist/LikedSongsCleaner.exe`):

```bash
python -m PyInstaller --onefile --noupx --windowed --name LikedSongsCleaner --icon assets/icon.ico --add-data "assets;assets" main.py
```

- `--onedir` genera la carpeta; `--onefile`, un solo `.exe`.
- `--noupx` evita comprimir el `.exe` con UPX, algo que los antivirus ven con sospecha.

### Antivirus y aviso de Windows

- **Falsos positivos:** los ejecutables creados con estas herramientas a veces son marcados por error por algún antivirus. Si pasa, se puede reportar como falso positivo (por ejemplo, a Microsoft en [microsoft.com/wdsi/filesubmission](https://www.microsoft.com/wdsi/filesubmission)).
- **"Windows protegió tu PC":** al abrir por primera vez un `.exe` descargado de internet sin firma digital, Windows SmartScreen muestra ese aviso. Para continuar: **Más información → Ejecutar de todas formas**. Solo una firma de código (de pago) lo elimina.

## Archivos

```
main.py              Punto de entrada: abre la ventana
app/
  __init__.py        Nombre, versión, autor y ubicación de assets/
  cleaner.py         Lógica para leer y borrar canciones (clase LikedSongsCleaner)
  legal.py           Textos de los Términos de uso y la Política de privacidad
  ui/
    main_window.py   Ventana principal (clase App)
    theme.py         Colores, estilos, ícono y barra de título oscura
    widgets.py       Piezas reutilizables: campos, enlaces, ventanas secundarias
    background.py    Ejecución de tareas en segundo plano (BackgroundRunner)
    confirm_dialog.py  Diálogo "Escribe BORRAR"
    document_window.py Ventana de Términos / Privacidad
    help_window.py   Ventana "¿Cómo usar?"
assets/
  icon.ico           Ícono para Windows y el .exe
  icon.png           Ícono para otros sistemas y este README
  auth_page.html     Página que ve el navegador después de autorizar
TERMINOS.md          Términos de uso (generado desde app/legal.py)
PRIVACIDAD.md        Política de privacidad (generado desde app/legal.py)
requirements.txt     Dependencias de Python
LICENSE              Licencia MIT
```

## Seguridad

- **La app no guarda nada en disco.** El Client ID, el Client Secret y el token de Spotify solo existen en memoria mientras la ventana está abierta.
- Por eso, cada vez que abres la app debes ingresar las credenciales y autorizar en el navegador.

## Privacidad

- La app no recopila, guarda ni envía datos a ningún servidor propio. Solo se comunica con Spotify.
- Solo pide los permisos necesarios: leer y modificar tu biblioteca (`user-library-read`, `user-library-modify`).
- **Para quitarle el acceso a tu cuenta**, entra a [spotify.com/account/apps](https://www.spotify.com/account/apps/) y presiona "Quitar acceso" en tu app.
- Cada persona usa su propia app del Dashboard de Spotify, para su uso personal.
- Se entrega sin garantía y su uso es bajo tu propia responsabilidad (ver [LICENSE](LICENSE)).

## Términos y privacidad

- [Términos de uso](TERMINOS.md)
- [Política de privacidad](PRIVACIDAD.md)

La app los muestra y pide aceptarlos antes de usarla. Los textos están en `app/legal.py`; si los cambias, regenera los `.md` con `python -m app.legal`.

## Autor y licencia

Hecho por [**bassdevv**](https://github.com/bassdevv).

Distribuido bajo la licencia MIT: puedes usarlo, modificarlo y compartirlo libremente, manteniendo el aviso de autor. Ver [LICENSE](LICENSE).

> Liked Songs Cleaner no está afiliado, asociado ni respaldado por Spotify. "Spotify" es una marca registrada de Spotify AB.
