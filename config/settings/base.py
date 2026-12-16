"""Configuración común a todos los entornos.

Cada entorno tiene su archivo (dev, test, prod) que importa este y cambia solo lo necesario.
El entorno se elige con la variable DJANGO_SETTINGS_MODULE.
"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Terceros
    "rest_framework",
    "drf_spectacular",
    # Propias
    "gestores",
    "catalogos",
    "reportes",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "es-ec"
TIME_ZONE = "America/Guayaquil"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
# Estilos comunes a todas las pantallas (static/css/barrio.css).
STATICFILES_DIRS = [BASE_DIR / "static"]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Usuario personalizado: el gestor inicia sesión con su correo (CU09 y CU10).
AUTH_USER_MODEL = "gestores.Gestor"

# API REST y documentación (Swagger UI en /api/docs/)
REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    # Errores 400, 404 y 409 en formato ProblemDetail (RFC 7807).
    "EXCEPTION_HANDLER": "gestores.exceptions.manejar_errores",
}

# Solo la configuración dev permite cargar los datos de ejemplo (equivale a @Profile("dev")).
CARGAR_DATOS_EJEMPLO = False

SPECTACULAR_SETTINGS = {
    "TITLE": "Mi Barrio Reporta API",
    "DESCRIPTION": "API del avance 1: módulo de gestores (CU09).",
    "VERSION": "0.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

# Sesión del gestor (HU-08, RF-18): inicio de sesión con correo y contraseña; la sesión dura
# 30 minutos sin actividad, porque se renueva en cada petición.
LOGIN_URL = "panel:login"
LOGIN_REDIRECT_URL = "panel:bandeja"
LOGOUT_REDIRECT_URL = "panel:login"
SESSION_COOKIE_AGE = 30 * 60
SESSION_SAVE_EVERY_REQUEST = True
