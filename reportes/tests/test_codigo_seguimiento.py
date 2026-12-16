"""Pruebas de HU-03: recibir el código de seguimiento con un botón para copiarlo (RF-03).

El segundo criterio (1000 reportes sin códigos repetidos) está en test_modelos.py.
"""
import re

import pytest
from django.urls import reverse

from catalogos.models import Calle, Categoria
from reportes.codigos import ALFABETO, LONGITUD

pytestmark = pytest.mark.django_db

REPORTAR = reverse("reportes:reportar")
CREADO = reverse("reportes:creado")


@pytest.fixture
def pagina_del_codigo(client):
    datos = {
        "categoria": Categoria.objects.create(nombre="Bache").pk,
        "calle": Calle.objects.create(nombre="Calle de ejemplo 1").pk,
        "referencia": "Frente a la tienda",
        "descripcion": "Hay un bache grande frente a la tienda.",
    }
    respuesta = client.post(REPORTAR, datos, follow=True)
    assert respuesta.redirect_chain == [(CREADO, 302)]
    return respuesta


def test_muestra_un_codigo_de_8_caracteres(pagina_del_codigo):
    codigo = pagina_del_codigo.context["codigo"]
    assert len(codigo) == LONGITUD == 8
    assert set(codigo) <= set(ALFABETO)
    assert f'<p class="codigo" id="codigo">{codigo}</p>' in pagina_del_codigo.content.decode()


def test_tiene_un_boton_para_copiar_ese_codigo(pagina_del_codigo):
    html = pagina_del_codigo.content.decode()
    codigo = pagina_del_codigo.context["codigo"]
    boton = re.search(r'<button[^>]*id="copiar-codigo"[^>]*>(.*?)</button>', html)
    assert boton is not None
    assert f'data-codigo="{codigo}"' in boton.group(0)
    assert boton.group(1) == "Copiar código"
    assert "navigator.clipboard.writeText" in html


def test_avisa_al_copiar_para_lectores_de_pantalla(pagina_del_codigo):
    assert 'id="copiado" role="status" aria-live="polite"' in pagina_del_codigo.content.decode()
