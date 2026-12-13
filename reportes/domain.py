"""Capa de dominio de reportes: reglas del barrio como funciones puras.

No usa la base de datos, la petición HTTP ni las plantillas, así que se prueba en milisegundos
(borrador de arquitectura, razón 2). Los servicios y los modelos llaman a estas funciones; ninguna
vista cambia un estado sin pasar por `puede_cambiar_a`.

Reglas de la Tarea 2:
- RN1: un reporte solo es público después de que un gestor lo aprueba.
- RN2: prioridad Normal al crearse, Alta con 5 apoyos o más y Urgente con 10 o más.
- RN4: transiciones de estado permitidas; Resuelto y Rechazado son estados finales.
"""
from django.db import models


class Estado(models.TextChoices):
    """Estados de un reporte. El valor es lo que se guarda en la base."""

    PENDIENTE = "pendiente", "Pendiente"
    APROBADO = "aprobado", "Aprobado"
    RECHAZADO = "rechazado", "Rechazado"
    DERIVADO = "derivado", "Derivado"
    EN_PROCESO = "en_proceso", "En proceso"
    RESUELTO = "resuelto", "Resuelto"


class Prioridad(models.TextChoices):
    NORMAL = "normal", "Normal"
    ALTA = "alta", "Alta"
    URGENTE = "urgente", "Urgente"


# RN4: desde cada estado, a cuáles se puede pasar (en el orden en que se muestran los botones).
TRANSICIONES: dict[Estado, tuple[Estado, ...]] = {
    Estado.PENDIENTE: (Estado.APROBADO, Estado.RECHAZADO),
    Estado.APROBADO: (Estado.DERIVADO, Estado.EN_PROCESO),
    Estado.DERIVADO: (Estado.EN_PROCESO,),
    Estado.EN_PROCESO: (Estado.RESUELTO,),
    Estado.RESUELTO: (),
    Estado.RECHAZADO: (),
}

ESTADOS_FINALES = frozenset(estado for estado, salidas in TRANSICIONES.items() if not salidas)

# RN1: estados que pueden aparecer en las vistas públicas.
ESTADOS_PUBLICOS = frozenset(
    {Estado.APROBADO, Estado.DERIVADO, Estado.EN_PROCESO, Estado.RESUELTO}
)

# RN2 (duda D3): umbrales por defecto; se validarán con datos del piloto.
UMBRAL_ALTA = 5
UMBRAL_URGENTE = 10

# HU-09: orden de la bandeja del gestor (menor número, más arriba).
ORDEN_PRIORIDAD = {Prioridad.URGENTE: 0, Prioridad.ALTA: 1, Prioridad.NORMAL: 2}


def transiciones_permitidas(actual: str) -> tuple[Estado, ...]:
    """Estados a los que puede pasar un reporte desde `actual` (RN4)."""
    return TRANSICIONES[Estado(actual)]


def puede_cambiar_a(actual: str, nuevo: str) -> bool:
    """Indica si la transición de `actual` a `nuevo` está permitida (RN4)."""
    return Estado(nuevo) in transiciones_permitidas(actual)


def es_publico(estado: str) -> bool:
    """Indica si un reporte en `estado` puede mostrarse en las vistas públicas (RN1)."""
    return Estado(estado) in ESTADOS_PUBLICOS


def calcular_prioridad(
    apoyos: int, *, umbral_alta: int = UMBRAL_ALTA, umbral_urgente: int = UMBRAL_URGENTE
) -> Prioridad:
    """Prioridad que corresponde a un número de apoyos (RN2)."""
    if apoyos < 0:
        raise ValueError("El número de apoyos no puede ser negativo.")
    if not 0 < umbral_alta < umbral_urgente:
        raise ValueError("Los umbrales deben cumplir 0 < umbral_alta < umbral_urgente.")
    if apoyos >= umbral_urgente:
        return Prioridad.URGENTE
    if apoyos >= umbral_alta:
        return Prioridad.ALTA
    return Prioridad.NORMAL
