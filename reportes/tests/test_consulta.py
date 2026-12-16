"""Pruebas de HU-04: consultar mi reporte por código (RF-04, CU02)."""
import pytest
from django.urls import reverse

from catalogos.models import Calle, Categoria
from gestores.models import Gestor
from reportes import services
from reportes.domain import Estado

pytestmark = pytest.mark.django_db

CONSULTA = reverse("reportes:consulta")
NO_ENCONTRADO = "No encontramos un reporte con ese código"


@pytest.fixture
def reporte():
    return services.crear_reporte(
        categoria=Categoria.objects.create(nombre="Bache"),
        calle=Calle.objects.create(nombre="Calle de ejemplo 1"),
        referencia="Frente a la tienda",
        descripcion="Hay un bache grande frente a la tienda.",
        contacto_nombre="Luis Contacto",
        contacto_telefono="0991234567",
    )


@pytest.fixture
def gestor():
    return Gestor.objects.create_user(correo="ana@example.com", nombre="Ana Gestora", password="Barrio.Cuendina1")


def consultar(client, codigo):
    return client.post(CONSULTA, {"codigo": codigo})


def test_la_pagina_de_consulta_se_muestra(client):
    respuesta = client.get(CONSULTA)
    assert respuesta.status_code == 200
    assert "Código de seguimiento" in respuesta.content.decode()


def test_codigo_existente_muestra_estado_prioridad_apoyos_e_historial(client, reporte, gestor):
    services.cambiar_estado(reporte, Estado.APROBADO, gestor=gestor, comentario="Verificado en sitio")
    html = consultar(client, reporte.codigo).content.decode()
    assert reporte.codigo in html
    assert "Aprobado" in html  # estado
    assert "Normal" in html  # prioridad
    assert "Apoyos de vecinos" in html
    assert "Verificado en sitio" in html  # historial
    assert "Bache en Calle de ejemplo 1" in html


def test_no_muestra_datos_de_contacto_ni_del_gestor(client, reporte, gestor):
    services.cambiar_estado(reporte, Estado.APROBADO, gestor=gestor, comentario="Verificado")
    html = consultar(client, reporte.codigo).content.decode()
    for privado in ["Luis Contacto", "0991234567", "Ana Gestora", "ana@example.com"]:
        assert privado not in html


def test_el_historial_va_en_orden(client, reporte, gestor):
    for estado, comentario in [(Estado.APROBADO, "Primero"), (Estado.EN_PROCESO, "Segundo"), (Estado.RESUELTO, "Tercero")]:
        services.cambiar_estado(reporte, estado, gestor=gestor, comentario=comentario)
    html = consultar(client, reporte.codigo).content.decode()
    assert html.index("Primero") < html.index("Segundo") < html.index("Tercero")


def test_el_codigo_no_distingue_mayusculas_ni_espacios(client, reporte):
    respuesta = consultar(client, f"  {reporte.codigo.lower()} ")
    assert respuesta.context["reporte"] == reporte


@pytest.mark.parametrize("codigo", ["ZZZZZZZZ", "", "x" * 300])
def test_rechazo_codigo_inexistente_muestra_el_mensaje_y_ningun_otro_dato(client, reporte, codigo):
    respuesta = consultar(client, codigo)
    html = respuesta.content.decode()
    assert NO_ENCONTRADO in html
    assert "reporte" not in respuesta.context
    assert reporte.codigo not in html
    assert "Historial" not in html


def test_el_codigo_no_viaja_en_la_url(client, reporte):
    assert 'method="post"' in client.get(CONSULTA).content.decode()
    assert client.get(CONSULTA, {"codigo": reporte.codigo}).context.get("reporte") is None


def test_la_barra_enlaza_a_la_consulta(client):
    assert f'href="{CONSULTA}"' in client.get(CONSULTA).content.decode()
