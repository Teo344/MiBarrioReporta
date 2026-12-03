"""Pruebas unitarias de la capa de servicio: reglas de negocio del módulo de gestores."""
import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import override_settings

from gestores import services
from gestores.exceptions import NoEncontradoError, ReglaNegocioError
from gestores.models import Gestor

pytestmark = pytest.mark.django_db

CONTRASENA = "Barrio.Cuendina1"


def crear(correo="ana@example.com", nombre="Ana Pérez"):
    return services.crear(nombre=nombre, correo=correo, password=CONTRASENA)


class TestCrear:
    def test_crea_un_gestor_activo_con_hash(self):
        gestor = crear()
        assert gestor.activo
        assert gestor.check_password(CONTRASENA)

    def test_correo_repetido_viola_la_regla(self):
        crear()
        with pytest.raises(ReglaNegocioError):
            crear(correo="ANA@example.com", nombre="Otra Ana")
        assert Gestor.objects.count() == 1


class TestObtenerYActualizar:
    def test_obtener_inexistente(self):
        with pytest.raises(NoEncontradoError):
            services.obtener(999)

    def test_actualizar_nombre_y_correo(self):
        gestor = crear()
        actualizado = services.actualizar(gestor.pk, nombre="Ana María", correo="anamaria@example.com")
        assert (actualizado.nombre, actualizado.correo) == ("Ana María", "anamaria@example.com")

    def test_actualizar_conservando_su_propio_correo(self):
        gestor = crear()
        assert services.actualizar(gestor.pk, nombre="Ana", correo="ana@example.com").nombre == "Ana"

    def test_actualizar_con_correo_de_otro_viola_la_regla(self):
        crear()
        luis = crear(correo="luis@example.com", nombre="Luis")
        with pytest.raises(ReglaNegocioError):
            services.actualizar(luis.pk, nombre="Luis", correo="ana@example.com")

    def test_actualizar_inexistente(self):
        with pytest.raises(NoEncontradoError):
            services.actualizar(999, nombre="Nadie", correo="nadie@example.com")


class TestDarDeBaja:
    def test_baja_con_otros_gestores_activos(self):
        ana = crear()
        crear(correo="luis@example.com", nombre="Luis")
        assert services.dar_de_baja(ana.pk).activo is False

    def test_rn5_no_permite_dar_de_baja_al_ultimo_activo(self):
        ana = crear()
        with pytest.raises(ReglaNegocioError, match="RN5"):
            services.dar_de_baja(ana.pk)
        ana.refresh_from_db()
        assert ana.activo is True

    def test_rn5_cuenta_solo_gestores_activos(self):
        ana = crear()
        luis = crear(correo="luis@example.com", nombre="Luis")
        services.dar_de_baja(luis.pk)
        with pytest.raises(ReglaNegocioError):
            services.dar_de_baja(ana.pk)

    def test_dar_de_baja_a_un_inactivo_no_cambia_nada(self):
        crear()
        luis = crear(correo="luis@example.com", nombre="Luis")
        services.dar_de_baja(luis.pk)
        assert services.dar_de_baja(luis.pk).activo is False

    def test_baja_inexistente(self):
        with pytest.raises(NoEncontradoError):
            services.dar_de_baja(999)


class TestDatosDeEjemplo:
    @override_settings(CARGAR_DATOS_EJEMPLO=True)
    def test_crea_tres_gestores_sin_contrasena_y_se_puede_repetir(self):
        call_command("cargar_datos_ejemplo")
        call_command("cargar_datos_ejemplo")
        assert Gestor.objects.filter(activo=True).count() == 3
        assert not any(g.has_usable_password() for g in Gestor.objects.all())

    def test_no_se_ejecuta_fuera_de_dev(self):
        with pytest.raises(CommandError):
            call_command("cargar_datos_ejemplo")
