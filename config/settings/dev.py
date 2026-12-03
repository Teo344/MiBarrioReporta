"""Entorno local (perfil dev): la computadora de cada integrante, con SQLite."""
import os

from .base import *  # noqa: F401,F403

DEBUG = True

# Clave solo para desarrollo local; en producción se lee de una variable de entorno.
SECRET_KEY = os.environ.get("SECRET_KEY", "solo-para-desarrollo-local-no-usar-en-produccion")

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

# Permite `python manage.py cargar_datos_ejemplo` (3 gestores para probar en Swagger UI).
CARGAR_DATOS_EJEMPLO = True

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",  # noqa: F405
    }
}

# Registros: en local se ve todo el detalle de la app gestores (DEBUG).
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": "{levelname} {asctime} {name}: {message}", "style": "{"},
    },
    "handlers": {
        "consola": {"class": "logging.StreamHandler", "formatter": "simple"},
    },
    "root": {"handlers": ["consola"], "level": "INFO"},
    "loggers": {
        "gestores": {"handlers": ["consola"], "level": "DEBUG", "propagate": False},
    },
}
