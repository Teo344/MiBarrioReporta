"""Pruebas de los modelos Reporte e HistorialEstado (paso 4 del plan del prototipo)."""
import pytest
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError

from catalogos.models import Calle, Categoria
from gestores.models import Gestor
from reportes.codigos import ALFABETO, LONGITUD, generar_codigo
from reportes.domain import Estado, Prioridad
from reportes.models import HistorialEstado, Reporte

pytestmark = pytest.mark.django_db

DESCRIPCION = "Hay un bache grande frente a la tienda."  # 39 caracteres


@pytest.fixture
def bache():
    return Categoria.objects.create(nombre="Bache")


@pytest.fixture
def calle():
    return Calle.objects.create(nombre="Calle de ejemplo 1")


@pytest.fixture
def gestor():
    return Gestor.objects.create_user(correo="ana@example.com", nombre="Ana Pérez", password="Barrio.Cuendina1")


def nuevo_reporte(categoria, calle, **extra):
    datos = {"categoria": categoria, "calle": calle, "referencia": "Frente a la tienda", "descripcion": DESCRIPCION}
    return Reporte(**(datos | extra))


class TestCodigo:
    def test_tiene_8_caracteres_del_alfabeto(self):
        codigo = generar_codigo()
        assert len(codigo) == LONGITUD == 8
        assert set(codigo) <= set(ALFABETO)

    def test_el_alfabeto_no_tiene_caracteres_confusos(self):
        assert not set("0O1I") & set(ALFABETO)

    def test_hu03_1000_reportes_no_repiten_codigo(self, bache, calle):
        Reporte.objects.bulk_create(nuevo_reporte(bache, calle) for _ in range(1000))
        codigos = list(Reporte.objects.values_list("codigo", flat=True))
        assert len(codigos) == 1000
        assert len(set(codigos)) == 1000


class TestReporte:
    def test_nuevo_reporte_queda_pendiente_normal_y_sin_apoyos(self, bache, calle):
        reporte = nuevo_reporte(bache, calle)
        reporte.full_clean()
        reporte.save()
        assert (reporte.estado, reporte.prioridad, reporte.apoyos) == (Estado.PENDIENTE, Prioridad.NORMAL, 0)
        assert reporte.creado is not None

    def test_contacto_e_interseccion_son_opcionales(self, bache, calle):
        nuevo_reporte(bache, calle).full_clean()

    def test_guarda_interseccion_y_contacto(self, bache, calle):
        otra = Calle.objects.create(nombre="Calle de ejemplo 2")
        reporte = nuevo_reporte(bache, calle, interseccion=otra, contacto_nombre="Luis", contacto_telefono="0999999999")
        reporte.full_clean()
        reporte.save()
        assert reporte.interseccion == otra

    @pytest.mark.parametrize("largo, valido", [(19, False), (20, True), (500, True), (501, False)])
    def test_descripcion_entre_20_y_500_caracteres(self, bache, calle, largo, valido):
        reporte = nuevo_reporte(bache, calle, descripcion="a" * largo)
        if valido:
            reporte.full_clean()
        else:
            with pytest.raises(ValidationError) as error:
                reporte.full_clean()
            assert "descripcion" in error.value.message_dict

    def test_estado_fuera_de_rn4_se_rechaza(self, bache, calle):
        with pytest.raises(ValidationError):
            nuevo_reporte(bache, calle, estado="perdido").full_clean()

    def test_no_se_borra_una_categoria_o_calle_con_reportes(self, bache, calle):
        nuevo_reporte(bache, calle).save()
        with pytest.raises(ProtectedError):
            bache.delete()
        with pytest.raises(ProtectedError):
            calle.delete()

    def test_rn1_solo_estados_publicos_en_el_manager_publicos(self, bache, calle):
        for estado in Estado:
            nuevo_reporte(bache, calle, estado=estado).save()
        publicos = set(Reporte.publicos.values_list("estado", flat=True))
        assert publicos == {Estado.APROBADO, Estado.DERIVADO, Estado.EN_PROCESO, Estado.RESUELTO}
        assert Reporte.objects.count() == len(Estado)


class TestHistorial:
    def test_registra_cambio_con_gestor_y_comentario(self, bache, calle, gestor):
        reporte = nuevo_reporte(bache, calle)
        reporte.save()
        HistorialEstado.objects.create(
            reporte=reporte, estado_anterior=Estado.PENDIENTE, estado_nuevo=Estado.APROBADO,
            gestor=gestor, comentario="Verificado en sitio",
        )
        cambio = reporte.historial.get()
        assert (cambio.estado_anterior, cambio.estado_nuevo, cambio.gestor) == (Estado.PENDIENTE, Estado.APROBADO, gestor)
        assert cambio.fecha is not None

    def test_historial_en_orden_cronologico(self, bache, calle, gestor):
        reporte = nuevo_reporte(bache, calle)
        reporte.save()
        pasos = [(Estado.PENDIENTE, Estado.APROBADO), (Estado.APROBADO, Estado.EN_PROCESO), (Estado.EN_PROCESO, Estado.RESUELTO)]
        for anterior, nuevo in pasos:
            HistorialEstado.objects.create(reporte=reporte, estado_anterior=anterior, estado_nuevo=nuevo, gestor=gestor)
        assert [c.estado_nuevo for c in reporte.historial.all()] == [Estado.APROBADO, Estado.EN_PROCESO, Estado.RESUELTO]

    def test_no_se_borra_un_gestor_con_historial(self, bache, calle, gestor):
        reporte = nuevo_reporte(bache, calle)
        reporte.save()
        HistorialEstado.objects.create(reporte=reporte, estado_anterior=Estado.PENDIENTE, estado_nuevo=Estado.APROBADO, gestor=gestor)
        with pytest.raises(ProtectedError):
            gestor.delete()
