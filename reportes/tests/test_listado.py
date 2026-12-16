"""Pruebas de HU-07: ver los reportes del barrio (RF-08, CU04, RN1, RNF3)."""
import pytest
from django.urls import reverse

from catalogos.models import Calle, Categoria
from reportes import services
from reportes.domain import Estado
from reportes.models import Reporte

pytestmark = pytest.mark.django_db

LISTADO = reverse("reportes:listado")


@pytest.fixture
def barrio():
    return {
        "calle1": Calle.objects.create(nombre="Calle Uno"),
        "calle2": Calle.objects.create(nombre="Calle Dos"),
        "bache": Categoria.objects.create(nombre="Bache"),
        "luz": Categoria.objects.create(nombre="Luminaria"),
    }


def reporte(calle, categoria, estado, referencia):
    r = services.crear_reporte(
        categoria=categoria,
        calle=calle,
        referencia=referencia,
        descripcion="Descripción con más de veinte caracteres.",
        contacto_nombre="Rosa Privada",
        contacto_telefono="0999888777",
    )
    Reporte.objects.filter(pk=r.pk).update(estado=estado)
    return r


def test_solo_muestra_aprobados_en_adelante_y_el_total_por_calle(client, barrio):
    reporte(barrio["calle1"], barrio["bache"], Estado.APROBADO, "Ref aprobado")
    reporte(barrio["calle1"], barrio["luz"], Estado.EN_PROCESO, "Ref en proceso")
    reporte(barrio["calle2"], barrio["bache"], Estado.RESUELTO, "Ref resuelto")
    reporte(barrio["calle2"], barrio["bache"], Estado.PENDIENTE, "Ref pendiente")
    reporte(barrio["calle2"], barrio["bache"], Estado.RECHAZADO, "Ref rechazado")
    respuesta = client.get(LISTADO)
    assert respuesta.status_code == 200
    html = respuesta.content.decode()
    for visible in ("Ref aprobado", "Ref en proceso", "Ref resuelto"):
        assert visible in html
    assert "Ref pendiente" not in html and "Ref rechazado" not in html
    totales = {t["calle__nombre"]: t["total"] for t in respuesta.context["totales"]}
    assert totales == {"Calle Uno": 2, "Calle Dos": 1}


def test_nunca_muestra_el_contacto(client, barrio):
    reporte(barrio["calle1"], barrio["bache"], Estado.APROBADO, "Ref")
    html = client.get(LISTADO).content.decode()
    assert "Rosa Privada" not in html and "0999888777" not in html


def test_filtra_por_calle_y_categoria(client, barrio):
    reporte(barrio["calle1"], barrio["bache"], Estado.APROBADO, "Uno bache")
    reporte(barrio["calle1"], barrio["luz"], Estado.APROBADO, "Uno luz")
    reporte(barrio["calle2"], barrio["bache"], Estado.APROBADO, "Dos bache")
    html = client.get(LISTADO, {"calle": barrio["calle1"].pk, "categoria": barrio["bache"].pk}).content.decode()
    assert "Uno bache" in html
    assert "Uno luz" not in html and "Dos bache" not in html
    html = client.get(LISTADO, {"calle": barrio["calle2"].pk}).content.decode()
    assert "Dos bache" in html and "Uno bache" not in html


def test_sin_coincidencias_muestra_sin_resultados(client, barrio):
    reporte(barrio["calle1"], barrio["bache"], Estado.APROBADO, "Uno bache")
    html = client.get(LISTADO, {"calle": barrio["calle2"].pk}).content.decode()
    assert "Sin resultados" in html and "Uno bache" not in html


def test_sin_reportes_publicos_muestra_sin_resultados(client, barrio):
    reporte(barrio["calle1"], barrio["bache"], Estado.PENDIENTE, "Pendiente")
    assert "Sin resultados" in client.get(LISTADO).content.decode()


@pytest.mark.parametrize("valor", ["abc", "-1", "1 OR 1=1", ""])
def test_un_filtro_invalido_se_ignora(client, barrio, valor):
    reporte(barrio["calle1"], barrio["bache"], Estado.APROBADO, "Uno bache")
    respuesta = client.get(LISTADO, {"calle": valor})
    assert respuesta.status_code == 200
    assert "Uno bache" in respuesta.content.decode()


def test_la_barra_enlaza_al_listado(client):
    assert f'href="{LISTADO}"' in client.get(reverse("reportes:consulta")).content.decode()
