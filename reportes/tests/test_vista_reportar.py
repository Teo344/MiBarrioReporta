"""Pruebas de HU-01: reportar un problema sin cuenta (RF-01, RF-17, CU01)."""
import pytest
from django.urls import reverse

from catalogos.models import Calle, Categoria
from reportes import services
from reportes.domain import Estado, Prioridad
from reportes.models import Reporte

pytestmark = pytest.mark.django_db

REPORTAR = reverse("reportes:reportar")
CREADO = reverse("reportes:creado")


@pytest.fixture
def catalogo():
    return {
        "bache": Categoria.objects.create(nombre="Bache"),
        "inactiva": Categoria.objects.create(nombre="Categoría vieja", activo=False),
        "calle": Calle.objects.create(nombre="Calle de ejemplo 1"),
        "cruce": Calle.objects.create(nombre="Calle de ejemplo 2"),
        "cerrada": Calle.objects.create(nombre="Calle cerrada", activo=False),
    }


def datos(catalogo, **extra):
    return {
        "categoria": catalogo["bache"].pk,
        "calle": catalogo["calle"].pk,
        "interseccion": catalogo["cruce"].pk,
        "referencia": "Frente a la tienda",
        "descripcion": "Hay un bache grande frente a la tienda.",
    } | extra


def test_formulario_muestra_solo_opciones_activas(client, catalogo):
    html = client.get(REPORTAR).content.decode()
    assert "Bache" in html and "Calle de ejemplo 1" in html
    assert "Categoría vieja" not in html and "Calle cerrada" not in html


def test_reporte_valido_se_guarda_pendiente_y_muestra_el_codigo(client, catalogo):
    respuesta = client.post(REPORTAR, datos(catalogo, contacto_nombre="Luis", contacto_telefono="0991234567"))
    assert respuesta.status_code == 302 and respuesta.url == CREADO

    reporte = Reporte.objects.get()
    assert (reporte.estado, reporte.prioridad) == (Estado.PENDIENTE, Prioridad.NORMAL)
    assert (reporte.contacto_nombre, reporte.contacto_telefono) == ("Luis", "0991234567")
    assert reporte.codigo in client.get(CREADO).content.decode()


def test_pendiente_no_aparece_en_el_listado_publico(client, catalogo):
    client.post(REPORTAR, datos(catalogo))
    assert not services.listar_publicos().exists()


def test_la_pagina_del_codigo_no_muestra_el_contacto(client, catalogo):
    client.post(REPORTAR, datos(catalogo, contacto_nombre="Luis Andrade", contacto_telefono="0991234567"))
    html = client.get(CREADO).content.decode()
    assert "Luis Andrade" not in html and "0991234567" not in html


@pytest.mark.parametrize(
    ("cambio", "campo"),
    [
        ({"categoria": ""}, "categoria"),
        ({"descripcion": "Muy corto"}, "descripcion"),
        ({"descripcion": "x" * 501}, "descripcion"),
        ({"calle": ""}, "calle"),
        ({"referencia": ""}, "referencia"),
    ],
)
def test_datos_invalidos_no_se_guardan_e_indican_el_campo(client, catalogo, cambio, campo):
    respuesta = client.post(REPORTAR, datos(catalogo, **cambio))
    assert respuesta.status_code == 200
    assert campo in respuesta.context["form"].errors
    assert "Revisa los campos marcados en rojo" in respuesta.content.decode()
    assert not Reporte.objects.exists()


def test_no_acepta_opciones_inactivas(client, catalogo):
    respuesta = client.post(REPORTAR, datos(catalogo, categoria=catalogo["inactiva"].pk, calle=catalogo["cerrada"].pk))
    assert {"categoria", "calle"} <= set(respuesta.context["form"].errors)
    assert not Reporte.objects.exists()


def test_interseccion_igual_a_la_calle_principal(client, catalogo):
    respuesta = client.post(REPORTAR, datos(catalogo, interseccion=catalogo["calle"].pk))
    assert "interseccion" in respuesta.context["form"].errors
    assert not Reporte.objects.exists()


def test_interseccion_es_opcional(client, catalogo):
    client.post(REPORTAR, datos(catalogo, interseccion=""))
    assert Reporte.objects.get().interseccion is None


def test_pagina_del_codigo_sin_reporte_vuelve_al_formulario(client):
    respuesta = client.get(CREADO)
    assert respuesta.status_code == 302 and respuesta.url == REPORTAR
