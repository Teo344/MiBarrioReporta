"""Punto de entrada ASGI (no se usa por ahora; se deja por convención de Django)."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.prod")

application = get_asgi_application()
