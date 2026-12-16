"""Pruebas de HU-10 (revisar pendientes) y HU-11 (actualizar el avance) en el panel."""
import pytest
from django.urls import reverse

from catalogos.models import Calle, Categoria
from gestores.models import Gestor
from reportes import services
from reportes.domain import Estado, Prioridad
from reportes.models import HistorialEstado, Reporte

pytestmark = pytest.mark.django_db

BANDEJA = reverse("panel:bandeja")


@pytest.fixture
def ana():
    return Gestor.objects.create_user(correo="ana@example.com", nombre="Ana Pérez", password="Barrio.Cuendina1")


@pytest.fixture
def gestor(client, ana):
    client.force_login(ana)
    return client


def nuevo_reporte(**extra):
    calle = Calle.objects.get_or_create(nombre="Calle de ejemplo 1")[0]
    categoria = Categoria.objects.get_or_create(nombre="Bache")[0]
    reporte = services.crear_reporte(
        categoria=categoria,
        calle=calle,
        referencia="Frente a la tienda",
        descripcion="Hay un bache grande frente a la tienda.",
        contacto_nombre="Rosa Vecina",
        contacto_telefono="0999000111",
    )
    if extra:
        Reporte.objects.filter(pk=reporte.pk).update(**extra)
        reporte.refresh_from_db()
    return reporte


def detalle(reporte):
    return reverse("panel:detalle", args=[reporte.codigo])


def test_sin_sesion_el_panel_redirige_al_login(client):
    reporte = nuevo_reporte()
    for url in (BANDEJA, detalle(reporte)):
        respuesta = client.get(url)
        assert respuesta.status_code == 302
        assert reverse("panel:login") in respuesta.url
    assert client.post(detalle(reporte), {"estado": "aprobado", "comentario": "x"}).status_code == 302
    reporte.refresh_from_db()
    assert reporte.estado == Estado.PENDIENTE


def test_la_bandeja_muestra_pendientes_por_prioridad_y_antiguedad(gestor):
    normal = nuevo_reporte()
    urgente = nuevo_reporte(prioridad=Prioridad.URGENTE)
    aprobado = nuevo_reporte(estado=Estado.APROBADO)
    html = gestor.get(BANDEJA).content.decode()
    assert html.index(urgente.codigo) < html.index(normal.codigo)
    assert aprobado.codigo not in html


def test_la_bandeja_filtra_por_estado_y_todos(gestor):
    pendiente = nuevo_reporte()
    aprobado = nuevo_reporte(estado=Estado.APROBADO)
    html = gestor.get(BANDEJA, {"estado": "aprobado"}).content.decode()
    assert aprobado.codigo in html and pendiente.codigo not in html
    html = gestor.get(BANDEJA, {"estado": "todos"}).content.decode()
    assert aprobado.codigo in html and pendiente.codigo in html
    # Un estado inventado vuelve a los pendientes.
    html = gestor.get(BANDEJA, {"estado": "nada"}).content.decode()
    assert pendiente.codigo in html and aprobado.codigo not in html


def test_bandeja_vacia(gestor):
    assert "No hay reportes en este estado." in gestor.get(BANDEJA).content.decode()


def test_el_detalle_muestra_el_contacto_y_los_botones_permitidos(gestor):
    reporte = nuevo_reporte()
    html = gestor.get(detalle(reporte)).content.decode()
    assert "Rosa Vecina" in html and "0999000111" in html
    assert 'value="aprobado"' in html and 'value="rechazado"' in html
    assert 'value="resuelto"' not in html


def test_codigo_inexistente_da_404(gestor):
    assert gestor.get(reverse("panel:detalle", args=["NOEXISTE"])).status_code == 404


def test_aprobar_con_comentario_publica_y_guarda_historial(gestor, ana):
    reporte = nuevo_reporte()
    respuesta = gestor.post(detalle(reporte), {"estado": "aprobado", "comentario": "Verificado en sitio"})
    assert respuesta.status_code == 302 and respuesta.url == detalle(reporte)
    reporte.refresh_from_db()
    assert reporte.estado == Estado.APROBADO
    assert reporte in services.listar_publicos()
    cambio = HistorialEstado.objects.get(reporte=reporte)
    assert (cambio.gestor, cambio.comentario, cambio.estado_nuevo) == (ana, "Verificado en sitio", Estado.APROBADO)
    assert cambio.fecha is not None
    html = gestor.get(respuesta.url).content.decode()
    assert "pasó a Aprobado" in html and "Verificado en sitio" in html


def test_rechazar_con_comentario_nunca_se_publica(gestor):
    reporte = nuevo_reporte()
    gestor.post(detalle(reporte), {"estado": "rechazado", "comentario": "Reporte de prueba"})
    reporte.refresh_from_db()
    assert reporte.estado == Estado.RECHAZADO
    assert reporte not in services.listar_publicos()
    assert "estado final" in gestor.get(detalle(reporte)).content.decode()


@pytest.mark.parametrize("comentario", ["", "   "])
def test_sin_comentario_no_cambia_y_lo_pide(gestor, comentario):
    reporte = nuevo_reporte()
    respuesta = gestor.post(detalle(reporte), {"estado": "rechazado", "comentario": comentario})
    assert respuesta.status_code == 400
    assert "Escribe un comentario" in respuesta.content.decode()
    reporte.refresh_from_db()
    assert reporte.estado == Estado.PENDIENTE
    assert not HistorialEstado.objects.exists()


def test_en_proceso_a_resuelto_lo_ve_el_vecino_con_el_comentario(gestor):
    reporte = nuevo_reporte(estado=Estado.EN_PROCESO)
    gestor.post(detalle(reporte), {"estado": "resuelto", "comentario": "Bache tapado"})
    consultado = services.consultar_por_codigo(reporte.codigo)
    assert consultado.estado == Estado.RESUELTO
    assert consultado.historial.last().comentario == "Bache tapado"


def test_aprobado_a_resuelto_se_impide_e_indica_las_permitidas(gestor):
    reporte = nuevo_reporte(estado=Estado.APROBADO)
    respuesta = gestor.post(detalle(reporte), {"estado": "resuelto", "comentario": "Ya está"})
    assert respuesta.status_code == 400
    html = respuesta.content.decode()
    assert "Transiciones permitidas: Derivado, En proceso" in html
    reporte.refresh_from_db()
    assert reporte.estado == Estado.APROBADO


def test_estado_inventado_no_cambia_nada(gestor):
    reporte = nuevo_reporte()
    respuesta = gestor.post(detalle(reporte), {"estado": "borrado", "comentario": "x"})
    assert respuesta.status_code == 400
    reporte.refresh_from_db()
    assert reporte.estado == Estado.PENDIENTE
