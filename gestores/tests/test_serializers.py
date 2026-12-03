"""Pruebas de los serializers (DTO) de entrada y de salida."""
import pytest

from gestores.models import Gestor
from gestores.serializers import (
    GestorActualizarSerializer,
    GestorCrearSerializer,
    GestorSalidaSerializer,
)

DATOS_VALIDOS = {"nombre": "Ana Pérez", "correo": "Ana@Example.com", "password": "Barrio.Cuendina1"}


def errores_de(datos, serializer=GestorCrearSerializer):
    s = serializer(data=datos)
    assert not s.is_valid()
    return s.errors


@pytest.mark.django_db
class TestEntrada:
    def test_datos_validos(self):
        s = GestorCrearSerializer(data=DATOS_VALIDOS)
        assert s.is_valid(), s.errors
        assert s.validated_data["correo"] == "ana@example.com"

    @pytest.mark.parametrize("nombre", ["", "   "])
    def test_nombre_vacio(self, nombre):
        assert "nombre" in errores_de({**DATOS_VALIDOS, "nombre": nombre})

    def test_nombre_de_101_caracteres(self):
        assert "nombre" in errores_de({**DATOS_VALIDOS, "nombre": "a" * 101})

    def test_nombre_de_100_caracteres_es_valido(self):
        assert GestorCrearSerializer(data={**DATOS_VALIDOS, "nombre": "a" * 100}).is_valid()

    def test_correo_con_formato_invalido(self):
        assert "correo" in errores_de({**DATOS_VALIDOS, "correo": "ana-sin-arroba"})

    def test_faltan_campos_obligatorios(self):
        assert set(errores_de({})) == {"nombre", "correo", "password"}

    @pytest.mark.parametrize("password", ["Corta1.", "password123", "12345678901"])
    def test_contrasena_debil(self, password):
        # menos de 8 caracteres, contraseña común y solo números
        assert "password" in errores_de({**DATOS_VALIDOS, "password": password})

    def test_ignora_campos_que_no_declara(self):
        s = GestorCrearSerializer(data={**DATOS_VALIDOS, "is_superuser": True, "activo": False})
        assert s.is_valid(), s.errors
        assert set(s.validated_data) == {"nombre", "correo", "password"}

    def test_actualizar_no_pide_contrasena(self):
        s = GestorActualizarSerializer(data={"nombre": "Ana", "correo": "ana@example.com"})
        assert s.is_valid(), s.errors

    def test_correo_repetido_no_es_error_del_serializer(self):
        """El correo repetido es una regla de negocio: la valida el servicio (409), no el DTO (400)."""
        Gestor.objects.create_user("ana@example.com", "Ana", "Barrio.Cuendina1")
        assert GestorCrearSerializer(data=DATOS_VALIDOS).is_valid()


@pytest.mark.django_db
class TestSalida:
    def test_solo_expone_campos_publicos(self):
        gestor = Gestor.objects.create_superuser("ana@example.com", "Ana", "Barrio.Cuendina1")
        datos = GestorSalidaSerializer.de(gestor)
        assert datos == {"id": gestor.pk, "nombre": "Ana", "correo": "ana@example.com", "activo": True}
        assert "password" not in datos
