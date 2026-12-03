"""Capa de servicio: reglas de negocio y transacciones (transaction.atomic).

Equivale a @Service + @Transactional del taller. Aquí viven las dos reglas del módulo:

1. El correo no se repite entre gestores (CU09, flujo 4a).
2. RN5: siempre existe al menos un gestor activo; no se desactiva al último (CU09, flujo 3b).

Ambas lanzan ReglaNegocioError, que la API traduce a 409. Todo camino que cree, edite o
dé de baja gestores (la API, el comando de datos de ejemplo y, en el futuro, las pantallas
de la directiva) pasa por este módulo.
"""
import logging

from django.db import transaction

from . import repositories
from .exceptions import NoEncontradoError, ReglaNegocioError

logger = logging.getLogger(__name__)

MINIMO_GESTORES_ACTIVOS = 1  # RN5


def listar(activo=None):
    return list(repositories.listar(activo=activo))


def obtener(gestor_id):
    gestor = repositories.obtener_por_id(gestor_id)
    if gestor is None:
        raise NoEncontradoError(f"No existe un gestor con id {gestor_id}.")
    return gestor


def _verificar_correo_libre(correo, excluir_id=None):
    if repositories.existe_por_correo(correo, excluir_id=excluir_id):
        raise ReglaNegocioError(f"Ya existe un gestor con el correo {correo}.")


@transaction.atomic
def crear(nombre, correo, password=None):
    """Registra un gestor activo. Sin password, la cuenta queda sin contraseña utilizable."""
    _verificar_correo_libre(correo)
    gestor = repositories.crear(nombre=nombre, correo=correo, password=password)
    logger.info("Gestor %s creado", gestor.pk)
    return gestor


@transaction.atomic
def actualizar(gestor_id, nombre, correo):
    gestor = obtener(gestor_id)
    _verificar_correo_libre(correo, excluir_id=gestor.pk)
    gestor.actualizar(nombre=nombre, correo=correo)
    return repositories.guardar(gestor)


@transaction.atomic
def dar_de_baja(gestor_id):
    """Baja lógica. Si el gestor ya estaba inactivo, no cambia nada."""
    gestor = obtener(gestor_id)
    if not gestor.activo:
        return gestor

    # Se cuentan los activos bloqueando sus filas para que dos bajas simultáneas
    # no dejen al barrio sin ningún gestor activo.
    if repositories.contar_activos(bloquear=True) <= MINIMO_GESTORES_ACTIVOS:
        raise ReglaNegocioError(
            "No se puede dar de baja al último gestor activo: siempre debe existir al menos uno (RN5)."
        )

    gestor.dar_de_baja()
    logger.info("Gestor %s dado de baja", gestor.pk)
    return repositories.guardar(gestor)
