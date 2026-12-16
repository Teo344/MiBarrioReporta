"""Capa de servicio de reportes (paso 5 del plan del prototipo).

Todo camino que cree un reporte o cambie su estado (las pantallas del vecino y del gestor)
pasa por este módulo. Ninguna vista cambia un estado sin llamar a `cambiar_estado`, que
consulta `puede_cambiar_a` (RN4) y guarda el historial en la misma transacción (RF-11).
"""
import logging

from django.db import transaction
from django.db.models import Case, Count, IntegerField, Value, When

from reportes.domain import ORDEN_PRIORIDAD, Estado, puede_cambiar_a, transiciones_permitidas
from reportes.models import HistorialEstado, Reporte

logger = logging.getLogger(__name__)


class ReporteNoEncontrado(Exception):
    """No existe un reporte con el código consultado (HU-04)."""


class ComentarioObligatorio(Exception):
    """El gestor intentó cambiar el estado sin escribir un comentario (HU-10)."""


class TransicionNoPermitida(Exception):
    """El cambio de estado no está permitido por RN4 (HU-11)."""

    def __init__(self, actual, nuevo):
        self.permitidas = transiciones_permitidas(actual)
        nombres = ", ".join(e.label for e in self.permitidas) or "ninguna (estado final)"
        super().__init__(
            f"No se puede pasar de {Estado(actual).label} a {Estado(nuevo).label}. Transiciones permitidas: {nombres}."
        )


@transaction.atomic
def crear_reporte(
    *, categoria, calle, referencia, descripcion, interseccion=None, contacto_nombre="", contacto_telefono=""
) -> Reporte:
    """Guarda un reporte nuevo como Pendiente y con prioridad Normal (HU-01).

    Lanza ValidationError si algún campo no cumple el modelo (por ejemplo, descripción fuera de 20 a 500).
    """
    reporte = Reporte(
        categoria=categoria,
        calle=calle,
        interseccion=interseccion,
        referencia=referencia,
        descripcion=descripcion,
        contacto_nombre=contacto_nombre,
        contacto_telefono=contacto_telefono,
    )
    # shortcut: no reintenta si el código aleatorio choca (32^8 combinaciones), agregar reintento si hay millones de reportes.
    reporte.full_clean()
    reporte.save()
    logger.info("Reporte %s creado", reporte.codigo)
    return reporte


def consultar_por_codigo(codigo: str) -> Reporte:
    """Reporte con ese código, sin importar mayúsculas ni espacios alrededor (HU-04)."""
    try:
        return Reporte.objects.select_related("categoria", "calle", "interseccion").get(
            codigo=codigo.strip().upper()
        )
    except Reporte.DoesNotExist:
        raise ReporteNoEncontrado("No encontramos un reporte con ese código.") from None


def listar_publicos(*, calle=None, categoria=None):
    """Reportes aprobados en adelante, con filtros opcionales por calle y categoría (RN1, HU-07)."""
    reportes = Reporte.publicos.select_related("categoria", "calle")
    if calle is not None:
        reportes = reportes.filter(calle=calle)
    if categoria is not None:
        reportes = reportes.filter(categoria=categoria)
    return reportes


def totales_por_calle():
    """Cuántos reportes públicos tiene cada calle, de más a menos (HU-07)."""
    return (
        Reporte.publicos.values("calle__nombre")
        .annotate(total=Count("id"))
        .order_by("-total", "calle__nombre")
    )


def listar_bandeja(*, estado=None):
    """Bandeja del gestor: Urgente primero y, dentro de cada prioridad, los más antiguos (HU-10)."""
    orden = Case(
        *(When(prioridad=p, then=Value(n)) for p, n in ORDEN_PRIORIDAD.items()), output_field=IntegerField()
    )
    reportes = Reporte.objects.select_related("categoria", "calle").order_by(orden, "creado", "id")
    if estado is not None:
        reportes = reportes.filter(estado=estado)
    return reportes


@transaction.atomic
def cambiar_estado(reporte, nuevo, *, gestor, comentario) -> Reporte:
    """Cambia el estado si RN4 lo permite y guarda quién, cuándo y por qué (HU-10, HU-11, RF-11)."""
    comentario = (comentario or "").strip()
    if not comentario:
        raise ComentarioObligatorio("Escribe un comentario para cambiar el estado.")
    # Se relee con bloqueo para que dos gestores no cambien el mismo reporte a la vez.
    reporte = Reporte.objects.select_for_update().get(pk=reporte.pk)
    if not puede_cambiar_a(reporte.estado, nuevo):
        raise TransicionNoPermitida(reporte.estado, nuevo)
    anterior = reporte.estado
    reporte.estado = Estado(nuevo)
    reporte.save(update_fields=["estado", "actualizado"])
    HistorialEstado.objects.create(
        reporte=reporte, estado_anterior=anterior, estado_nuevo=reporte.estado, gestor=gestor, comentario=comentario
    )
    logger.info("Reporte %s: %s → %s por el gestor %s", reporte.codigo, anterior, reporte.estado, gestor.pk)
    return reporte
