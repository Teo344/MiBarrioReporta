"""Entorno de pruebas (perfil test): lo usa pytest, con SQLite en memoria."""
from .base import *  # noqa: F401,F403

DEBUG = False

SECRET_KEY = "solo-para-pruebas-automatizadas"

ALLOWED_HOSTS = ["testserver", "localhost"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

# Hash rápido solo para que las pruebas no tarden; producción usa PBKDF2 (valor por defecto).
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
