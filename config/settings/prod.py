"""Preproducción y producción (perfil prod): PostgreSQL 17.

Todos los valores sensibles se leen de variables de entorno. Ninguna contraseña ni
SECRET_KEY real se escribe en el repositorio. Si falta una variable obligatoria,
la aplicación no arranca (KeyError), para no correr en producción con valores por defecto.
"""
import os

from .base import *  # noqa: F401,F403

DEBUG = os.environ.get("DEBUG", "False").lower() == "true"

SECRET_KEY = os.environ["SECRET_KEY"]

ALLOWED_HOSTS = os.environ["ALLOWED_HOSTS"].split(",")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": os.environ["DB_HOST"],
        "PORT": os.environ.get("DB_PORT", "5432"),
        "NAME": os.environ["DB_NAME"],
        "USER": os.environ["DB_USER"],
        "PASSWORD": os.environ["DB_PASSWORD"],
    }
}

# Detrás de Nginx con HTTPS
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
