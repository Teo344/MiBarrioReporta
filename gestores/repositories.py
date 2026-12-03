"""Capa de repositorio: funciones que encapsulan el acceso al ORM.

Equivale a JpaRepository. El servicio usa estas funciones y nunca llama al ORM directamente.
"""
from .models import Gestor, normalizar_correo


def listar(activo=None):
    """Todos los gestores, o solo los activos o inactivos si se indica `activo`."""
    gestores = Gestor.objects.all()
    if activo is not None:
        gestores = gestores.filter(activo=activo)
    return gestores


def obtener_por_id(gestor_id):
    """El gestor con ese id, o None si no existe."""
    return Gestor.objects.filter(pk=gestor_id).first()


def existe_por_correo(correo, excluir_id=None):
    """True si otro gestor ya usa ese correo (sin distinguir mayúsculas).

    `excluir_id` permite actualizar un gestor sin que choque con su propio correo.
    """
    gestores = Gestor.objects.filter(correo__iexact=normalizar_correo(correo))
    if excluir_id is not None:
        gestores = gestores.exclude(pk=excluir_id)
    return gestores.exists()


def contar_activos(bloquear=False):
    """Cantidad de gestores activos (para RN5).

    Con `bloquear=True`, y dentro de una transacción, bloquea esas filas en PostgreSQL
    (SELECT ... FOR UPDATE) para que dos bajas simultáneas no dejen al barrio sin gestores.
    Se cuentan los ids en Python porque PostgreSQL no permite FOR UPDATE con COUNT.
    """
    gestores = Gestor.objects.filter(activo=True)
    if bloquear:
        gestores = gestores.select_for_update()
    return len(gestores.values_list("pk", flat=True))


def crear(nombre, correo, password=None):
    return Gestor.objects.create_user(correo=correo, nombre=nombre, password=password)


def guardar(gestor):
    gestor.save()
    return gestor
