"""Pruebas del modelo Gestor y de la capa de repositorio."""
import pytest
from django.contrib.auth import get_user_model

from gestores import repositories
from gestores.models import Gestor

pytestmark = pytest.mark.django_db


def crear_gestor(correo="ana@example.com", nombre="Ana Pérez", password="Barrio.Cuendina1", **extra):
    return Gestor.objects.create_user(correo=correo, nombre=nombre, password=password, **extra)


class TestModelo:
    def test_gestor_es_el_usuario_del_proyecto(self):
        assert get_user_model() is Gestor

    def test_crear_guarda_la_contrasena_con_hash(self):
        gestor = crear_gestor()
        assert gestor.password != "Barrio.Cuendina1"
        assert gestor.check_password("Barrio.Cuendina1")

    def test_crear_sin_contrasena_deja_una_no_utilizable(self):
        gestor = crear_gestor(password=None)
        assert not gestor.has_usable_password()

    def test_nuevo_gestor_esta_activo_y_no_es_administrador(self):
        gestor = crear_gestor()
        assert gestor.activo is True
        assert gestor.is_active is True
        assert gestor.is_staff is False
        assert gestor.is_superuser is False

    def test_correo_se_guarda_en_minusculas(self):
        gestor = crear_gestor(correo="  Ana@Example.COM ")
        assert gestor.correo == "ana@example.com"

    def test_crear_sin_correo_falla(self):
        with pytest.raises(ValueError):
            crear_gestor(correo="")

    def test_dar_de_baja_desactiva_e_impide_iniciar_sesion(self):
        gestor = crear_gestor()
        gestor.dar_de_baja()
        gestor.save()
        gestor.refresh_from_db()
        assert gestor.activo is False
        assert gestor.is_active is False

    def test_superusuario_puede_entrar_al_admin(self):
        admin = Gestor.objects.create_superuser("admin@example.com", "Admin", "Barrio.Cuendina1")
        assert admin.is_staff and admin.is_superuser


class TestRepositorio:
    def test_listar_filtra_por_activo(self):
        activo = crear_gestor()
        inactivo = crear_gestor(correo="luis@example.com", nombre="Luis")
        inactivo.dar_de_baja()
        inactivo.save()

        assert list(repositories.listar()) == [activo, inactivo]
        assert list(repositories.listar(activo=True)) == [activo]
        assert list(repositories.listar(activo=False)) == [inactivo]

    def test_obtener_por_id_inexistente_devuelve_none(self):
        assert repositories.obtener_por_id(999) is None

    def test_existe_por_correo_no_distingue_mayusculas(self):
        crear_gestor()
        assert repositories.existe_por_correo("ANA@example.com")
        assert not repositories.existe_por_correo("otro@example.com")

    def test_existe_por_correo_excluye_al_mismo_gestor(self):
        gestor = crear_gestor()
        assert not repositories.existe_por_correo("ana@example.com", excluir_id=gestor.pk)

    def test_contar_activos(self):
        crear_gestor()
        inactivo = crear_gestor(correo="luis@example.com", nombre="Luis")
        inactivo.dar_de_baja()
        inactivo.save()
        assert repositories.contar_activos() == 1
        assert repositories.contar_activos(bloquear=True) == 1
