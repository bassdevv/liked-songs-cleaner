"""Liked Songs Cleaner."""
import sys
from pathlib import Path

APP_NAME = "Liked Songs Cleaner"
APP_VERSION = "1.0.0"
AUTHOR = "bassdevv"
AUTHOR_URL = "https://github.com/bassdevv"

# Compilado con PyInstaller, los recursos quedan en sys._MEIPASS.
ASSETS_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)) / "assets"
