"""Pruebas de los catálogos (paso 2 del plan del prototipo)."""
import pytest
from django.contrib import admin
from django.core.management import call_command
from django.db import IntegrityError, transaction

from catalogos import datos_ejemplo
from catalogos.models import Calle, Categoria

pytestmark = pytest.mark.django_db

MODELOS = [Calle, Categoria]


@pytest.mark.parametrize("modelo", MODELOS)
class TestModelo:
    def test_nuevo_elemento_queda_activo(self, modelo):
        assert modelo.objects.create(nombre="Uno").activo is True

    def test_nombre_repetido_se_rechaza(self, modelo):
        modelo.objects.create(nombre="Bache")
        with pytest.raises(IntegrityError), transaction.atomic():
            modelo.objects.create(nombre="Bache")

    def test_nombre_repetido_con_otras_mayusculas_se_rechaza(self, modelo):
        modelo.objects.create(nombre="Bache")
        with pytest.raises(IntegrityError), transaction.atomic():
            modelo.objects.create(nombre="BACHE")

    def test_solo_los_activos_aparecen_como_opciones(self, modelo):
        modelo.objects.create(nombre="Visible")
        modelo.objects.create(nombre="Oculto", activo=False)
        assert [e.nombre for e in modelo.activos.all()] == ["Visible"]
        assert modelo.objects.count() == 2

    def test_se_ordena_por_nombre(self, modelo):
        for nombre in ["Zeta", "Alfa", "Beta"]:
            modelo.objects.create(nombre=nombre)
        assert [str(e) for e in modelo.objects.all()] == ["Alfa", "Beta", "Zeta"]

    def test_nombre_admite_hasta_100_caracteres(self, modelo):
        assert modelo._meta.get_field("nombre").max_length == 100

    def test_esta_registrado_en_admin(self, modelo):
        assert admin.site.is_registered(modelo)


class TestDatosEjemplo:
    def test_carga_5_calles_y_4_categorias(self):
        assert datos_ejemplo.cargar() == (5, 4)
        assert Calle.activos.count() == 5
        assert sorted(Categoria.objects.values_list("nombre", flat=True)) == ["Bache", "Basura", "Fuga", "Luminaria"]

    def test_cargar_dos_veces_no_duplica(self):
        datos_ejemplo.cargar()
        assert datos_ejemplo.cargar() == (0, 0)
        assert Calle.objects.count() == 5

    def test_el_comando_carga_tambien_los_catalogos(self, settings):
        settings.CARGAR_DATOS_EJEMPLO = True
        call_command("cargar_datos_ejemplo")
        assert Calle.objects.count() == 5
        assert Categoria.objects.count() == 4
