"""Pruebas del prototipo v0.2.0 (paso 8 del plan): flujo completo y privacidad (RNF3)."""
import pytest
from django.urls import reverse

from catalogos import datos_ejemplo
from catalogos.models import Calle, Categoria
from gestores.models import Gestor
from reportes.models import Reporte

pytestmark = pytest.mark.django_db

CONTRASENA = "Barrio.Cuendina1"
NOMBRE = "Rosa Privada"
TELEFONO = "0999888777"


@pytest.fixture
def barrio():
    datos_ejemplo.cargar()
    return {"calle": Calle.objects.first(), "categoria": Categoria.objects.get(nombre="Bache")}


@pytest.fixture
def ana():
    return Gestor.objects.create_user(correo="ana@example.com", nombre="Ana Gestora", password=CONTRASENA)


def reportar(client, barrio, referencia="Frente a la tienda"):
    respuesta = client.post(
        reverse("reportes:reportar"),
        {
            "categoria": barrio["categoria"].pk,
            "calle": barrio["calle"].pk,
            "referencia": referencia,
            "descripcion": "Hay un bache grande frente a la tienda del barrio.",
            "contacto_nombre": NOMBRE,
            "contacto_telefono": TELEFONO,
        },
    )
    assert respuesta.status_code == 302
    pagina = client.get(respuesta.url)
    return pagina.context["codigo"], pagina


def test_flujo_completo_reportar_aprobar_listar_y_consultar(client, barrio, ana):
    # 1. El vecino reporta sin cuenta y recibe su código.
    codigo, _ = reportar(client, barrio)
    listado = reverse("reportes:listado")
    assert "Frente a la tienda" not in client.get(listado).content.decode()  # RN1: aún no es público

    # 2. La directiva inicia sesión y lo ve en la bandeja de pendientes.
    respuesta = client.post(reverse("panel:login"), {"username": "ana@example.com", "password": CONTRASENA})
    assert respuesta.url == reverse("panel:bandeja")
    assert codigo in client.get(respuesta.url).content.decode()

    # 3. Lo aprueba con un comentario.
    detalle = reverse("panel:detalle", args=[codigo])
    assert client.post(detalle, {"estado": "aprobado", "comentario": "Verificado en sitio"}).status_code == 302

    # 4. Aparece en el listado público del barrio.
    client.post(reverse("panel:logout"))
    assert "Frente a la tienda" in client.get(listado).content.decode()

    # 5. El vecino consulta su código y ve el estado y el comentario.
    html = client.post(reverse("reportes:consulta"), {"codigo": codigo.lower()}).content.decode()
    assert "Aprobado" in html and "Verificado en sitio" in html


def test_ninguna_vista_publica_muestra_el_contacto(client, barrio, ana):
    codigo, pagina_codigo = reportar(client, barrio)
    Reporte.objects.filter(codigo=codigo).update(estado="aprobado")
    paginas = {
        "código": pagina_codigo,
        "reportar": client.get(reverse("reportes:reportar")),
        "consulta": client.post(reverse("reportes:consulta"), {"codigo": codigo}),
        "listado": client.get(reverse("reportes:listado")),
    }
    for nombre, pagina in paginas.items():
        html = pagina.content.decode()
        assert pagina.status_code == 200, nombre
        assert NOMBRE not in html and TELEFONO not in html, f"La página {nombre} muestra el contacto"

    # El contacto solo aparece en el panel, con sesión.
    client.force_login(ana)
    html = client.get(reverse("panel:detalle", args=[codigo])).content.decode()
    assert NOMBRE in html and TELEFONO in html
