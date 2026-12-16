"""Pruebas de HU-08: iniciar sesión como gestor (RF-09, CU10, RF-18)."""
import pytest
from django.conf import settings
from django.urls import reverse

from gestores.models import Gestor

pytestmark = pytest.mark.django_db

CONTRASENA = "Barrio.Cuendina1"
LOGIN = reverse("panel:login")
BANDEJA = reverse("panel:bandeja")
LOGOUT = reverse("panel:logout")


@pytest.fixture
def ana():
    return Gestor.objects.create_user(correo="ana@example.com", nombre="Ana Pérez", password=CONTRASENA)


def entrar(client, correo, password=CONTRASENA):
    return client.post(LOGIN, {"username": correo, "password": password})


def hay_sesion(client):
    return "_auth_user_id" in client.session


def test_la_pagina_de_login_se_muestra(client):
    respuesta = client.get(LOGIN)
    assert respuesta.status_code == 200
    assert "Correo" in respuesta.content.decode()
    assert "Contraseña" in respuesta.content.decode()


def test_cuenta_activa_con_datos_correctos_entra_a_la_bandeja(client, ana):
    respuesta = entrar(client, "ana@example.com")
    assert respuesta.status_code == 302
    assert respuesta.url == BANDEJA
    assert hay_sesion(client)
    assert client.get(BANDEJA).status_code == 200


def test_el_correo_no_distingue_mayusculas(client, ana):
    entrar(client, "  ANA@Example.com ")
    assert hay_sesion(client)


@pytest.mark.parametrize(
    "correo, password, desactivar",
    [
        ("ana@example.com", "otra-clave-123", False),  # contraseña incorrecta
        ("ana@example.com", CONTRASENA, True),  # cuenta desactivada
        ("nadie@example.com", CONTRASENA, False),  # correo que no existe
    ],
    ids=["contrasena-incorrecta", "cuenta-desactivada", "correo-inexistente"],
)
def test_rechazo_muestra_credenciales_invalidas_y_no_abre_sesion(client, ana, correo, password, desactivar):
    if desactivar:
        ana.activo = False
        ana.save()
    respuesta = entrar(client, correo, password)
    assert respuesta.status_code == 200
    assert "Credenciales inválidas" in respuesta.content.decode()
    assert not hay_sesion(client)


def test_la_respuesta_no_devuelve_la_contrasena(client, ana):
    respuesta = entrar(client, "ana@example.com", "otra-clave-123")
    assert "otra-clave-123" not in respuesta.content.decode()


def test_sin_sesion_el_panel_redirige_al_login(client):
    respuesta = client.get(BANDEJA)
    assert respuesta.status_code == 302
    assert respuesta.url == f"{LOGIN}?next={BANDEJA}"


def test_con_sesion_el_login_lleva_directo_a_la_bandeja(client, ana):
    client.force_login(ana)
    respuesta = client.get(LOGIN)
    assert respuesta.status_code == 302
    assert respuesta.url == BANDEJA


def test_cerrar_sesion_vuelve_al_login(client, ana):
    client.force_login(ana)
    respuesta = client.post(LOGOUT)
    assert respuesta.status_code == 302
    assert respuesta.url == LOGIN
    assert not hay_sesion(client)
    assert client.get(BANDEJA).status_code == 302


def test_cerrar_sesion_no_acepta_get(client, ana):
    client.force_login(ana)
    assert client.get(LOGOUT).status_code == 405
    assert hay_sesion(client)


def test_rf18_la_sesion_dura_30_minutos_y_se_renueva(client, ana):
    assert settings.SESSION_COOKIE_AGE == 30 * 60
    assert settings.SESSION_SAVE_EVERY_REQUEST is True
    entrar(client, "ana@example.com")
    cookie = client.get(BANDEJA).cookies[settings.SESSION_COOKIE_NAME]
    assert cookie["max-age"] == 30 * 60
