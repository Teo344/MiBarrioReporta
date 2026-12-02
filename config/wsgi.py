"""Punto de entrada WSGI (lo usa Gunicorn en preproducción y producción)."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.prod")

application = get_wsgi_application()
