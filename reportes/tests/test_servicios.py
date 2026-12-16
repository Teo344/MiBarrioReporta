"""Pruebas de los servicios de reportes (paso 5 del plan del prototipo)."""
from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError

from catalogos.models import Calle, Categoria
from gestores.models import Gestor
from reportes import services
from reportes.domain import Estado, Prioridad
from reportes.models import HistorialEstado, Reporte

pytestmark = pytest.mark.django_db

DESCRIPCION = "Hay un bache grande frente a la tienda."


@pytest.fixture
def bache():
    return Categoria.objects.create(nombre="Bache")


@pytest.fixture
def luminaria():
    return Categoria.objects.create(nombre="Luminaria")


@pytest.fixture
def calle():
    return Calle.objects.create(nombre="Calle de ejemplo 1")


@pytest.fixture
def otra_calle():
    return Calle.objects.create(nombre="Calle de ejemplo 2")


@pytest.fixture
def gestor():
    return Gestor.objects.create_user(correo="ana@example.com", nombre="Ana Pérez", password="Barrio.Cuendina1")


def crear(categoria, calle, **extra):
    datos = {"categoria": categoria, "calle": calle, "referencia": "Frente a la tienda", "descripcion": DESCRIPCION}
    return services.crear_reporte(**(datos | extra))


def con_estado(reporte, estado):
    Reporte.objects.filter(pk=reporte.pk).update(estado=estado)
    reporte.refresh_from_db()
    return reporte


class TestCrearReporte:
    def test_guarda_pendiente_normal_con_codigo(self, bache, calle, otra_calle):
        reporte = crear(bache, calle, interseccion=otra_calle, contacto_nombre="Luis", contacto_telefono="0991234567")
        reporte.refresh_from_db()
        assert reporte.estado == Estado.PENDIENTE
        assert reporte.prioridad == Prioridad.NORMAL
        assert len(reporte.codigo) == 8
        assert (reporte.interseccion, reporte.contacto_nombre, reporte.contacto_telefono) == (
            otra_calle, "Luis", "0991234567"
        )

    @pytest.mark.parametrize("largo", [19, 501])
    def test_rechaza_descripcion_fuera_de_rango(self, bache, calle, largo):
        with pytest.raises(ValidationError) as error:
            crear(bache, calle, descripcion="x" * largo)
        assert "descripcion" in error.value.message_dict
        assert Reporte.objects.count() == 0

    @pytest.mark.parametrize("largo", [20, 500])
    def test_acepta_descripcion_en_los_bordes(self, bache, calle, largo):
        assert crear(bache, calle, descripcion="x" * largo).pk

    def test_pendiente_no_es_publico(self, bache, calle):
        crear(bache, calle)
        assert not services.listar_publicos().exists()


class TestConsultarPorCodigo:
    def test_encuentra_sin_importar_mayusculas_ni_espacios(self, bache, calle):
        reporte = crear(bache, calle)
        assert services.consultar_por_codigo(f"  {reporte.codigo.lower()} ") == reporte

    def test_codigo_inexistente(self):
        with pytest.raises(services.ReporteNoEncontrado, match="No encontramos un reporte con ese código"):
            services.consultar_por_codigo("ZZZZZZZZ")


class TestListarPublicos:
    def test_solo_estados_publicos(self, bache, calle):
        visibles = {
            con_estado(crear(bache, calle), e).pk
            for e in (Estado.APROBADO, Estado.DERIVADO, Estado.EN_PROCESO, Estado.RESUELTO)
        }
        con_estado(crear(bache, calle), Estado.RECHAZADO)
        crear(bache, calle)
        assert set(services.listar_publicos().values_list("pk", flat=True)) == visibles

    def test_filtra_por_calle_y_categoria(self, bache, luminaria, calle, otra_calle):
        buscado = con_estado(crear(bache, calle), Estado.APROBADO)
        con_estado(crear(luminaria, calle), Estado.APROBADO)
        con_estado(crear(bache, otra_calle), Estado.APROBADO)
        assert list(services.listar_publicos(calle=calle, categoria=bache)) == [buscado]
        assert services.listar_publicos(calle=otra_calle).count() == 1
        assert services.listar_publicos(categoria=luminaria).count() == 1


class TestListarBandeja:
    def test_ordena_por_prioridad_y_antiguedad(self, bache, calle):
        normal_viejo, normal_nuevo, alta, urgente = (crear(bache, calle) for _ in range(4))
        base = normal_viejo.creado
        for i, r in enumerate((normal_viejo, normal_nuevo, alta, urgente)):
            Reporte.objects.filter(pk=r.pk).update(creado=base + timedelta(minutes=i))
        Reporte.objects.filter(pk=alta.pk).update(prioridad=Prioridad.ALTA)
        Reporte.objects.filter(pk=urgente.pk).update(prioridad=Prioridad.URGENTE)
        assert list(services.listar_bandeja()) == [urgente, alta, normal_viejo, normal_nuevo]

    def test_filtra_por_estado(self, bache, calle):
        pendiente = crear(bache, calle)
        con_estado(crear(bache, calle), Estado.APROBADO)
        assert list(services.listar_bandeja(estado=Estado.PENDIENTE)) == [pendiente]


class TestCambiarEstado:
    def test_aprobar_publica_y_guarda_historial(self, bache, calle, gestor):
        reporte = crear(bache, calle)
        services.cambiar_estado(reporte, Estado.APROBADO, gestor=gestor, comentario="  Verificado en sitio  ")
        reporte.refresh_from_db()
        assert reporte.estado == Estado.APROBADO
        assert list(services.listar_publicos()) == [reporte]
        cambio = reporte.historial.get()
        assert (cambio.estado_anterior, cambio.estado_nuevo, cambio.gestor, cambio.comentario) == (
            Estado.PENDIENTE, Estado.APROBADO, gestor, "Verificado en sitio"
        )
        assert cambio.fecha is not None

    def test_rechazar_nunca_publica(self, bache, calle, gestor):
        reporte = crear(bache, calle)
        services.cambiar_estado(reporte, Estado.RECHAZADO, gestor=gestor, comentario="No es del barrio")
        assert not services.listar_publicos().exists()

    @pytest.mark.parametrize("comentario", ["", "   ", None])
    def test_comentario_obligatorio(self, bache, calle, gestor, comentario):
        reporte = crear(bache, calle)
        with pytest.raises(services.ComentarioObligatorio):
            services.cambiar_estado(reporte, Estado.APROBADO, gestor=gestor, comentario=comentario)
        reporte.refresh_from_db()
        assert reporte.estado == Estado.PENDIENTE
        assert not HistorialEstado.objects.exists()

    def test_transicion_no_permitida_indica_las_permitidas(self, bache, calle, gestor):
        reporte = con_estado(crear(bache, calle), Estado.APROBADO)
        with pytest.raises(services.TransicionNoPermitida, match="Derivado, En proceso") as error:
            services.cambiar_estado(reporte, Estado.RESUELTO, gestor=gestor, comentario="Listo")
        assert error.value.permitidas == (Estado.DERIVADO, Estado.EN_PROCESO)
        reporte.refresh_from_db()
        assert reporte.estado == Estado.APROBADO
        assert not HistorialEstado.objects.exists()

    def test_estado_final_no_cambia(self, bache, calle, gestor):
        reporte = con_estado(crear(bache, calle), Estado.RESUELTO)
        with pytest.raises(services.TransicionNoPermitida, match="estado final"):
            services.cambiar_estado(reporte, Estado.EN_PROCESO, gestor=gestor, comentario="Reabrir")

    def test_recorrido_completo_hasta_resuelto(self, bache, calle, gestor):
        reporte = crear(bache, calle)
        for nuevo in (Estado.APROBADO, Estado.DERIVADO, Estado.EN_PROCESO, Estado.RESUELTO):
            reporte = services.cambiar_estado(reporte, nuevo, gestor=gestor, comentario=f"Paso a {nuevo}")
        assert reporte.estado == Estado.RESUELTO
        assert list(reporte.historial.values_list("estado_nuevo", flat=True)) == [
            Estado.APROBADO, Estado.DERIVADO, Estado.EN_PROCESO, Estado.RESUELTO
        ]
