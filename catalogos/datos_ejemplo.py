"""Calles y categorías de ejemplo para el entorno local.

Las calles son nombres genéricos: los nombres reales del barrio se acuerdan con la directiva (#11).
"""
from catalogos.models import Calle, Categoria

CALLES = ["Calle de ejemplo 1", "Calle de ejemplo 2", "Calle de ejemplo 3", "Calle de ejemplo 4", "Calle de ejemplo 5"]
CATEGORIAS = ["Bache", "Luminaria", "Basura", "Fuga"]


def cargar():
    """Crea los elementos que falten y devuelve cuántos creó (calles, categorías)."""
    calles = sum(Calle.objects.get_or_create(nombre=nombre)[1] for nombre in CALLES)
    categorias = sum(Categoria.objects.get_or_create(nombre=nombre)[1] for nombre in CATEGORIAS)
    return calles, categorias
