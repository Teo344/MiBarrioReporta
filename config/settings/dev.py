"""Entorno local (perfil dev): la computadora de cada integrante, con SQLite."""
import os

from .base import *  # noqa: F401,F403

DEBUG = True

# Clave solo para desarrollo local; en producción se lee de una variable de entorno.
SECRET_KEY = os.environ.get("SECRET_KEY", "solo-para-desarrollo-local-no-usar-en-produccion")

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",  # noqa: F405
    }
}
