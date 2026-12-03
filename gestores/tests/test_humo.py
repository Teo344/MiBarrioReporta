"""Prueba de humo: confirma que el proyecto arranca y que la documentación de la API responde."""
from django.core.management import call_command
from django.urls import reverse


def test_configuracion_sin_errores():
    # Equivale a "python manage.py check": falla si hay errores de configuración.
    call_command("check")


def test_esquema_openapi_disponible(client):
    respuesta = client.get(reverse("schema"))
    assert respuesta.status_code == 200


def test_swagger_ui_disponible(client):
    respuesta = client.get(reverse("swagger-ui"))
    assert respuesta.status_code == 200
