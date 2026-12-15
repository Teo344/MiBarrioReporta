"""Catálogos que usa el formulario de reporte: calles del barrio y categorías de problema.

La directiva los mantiene desde /admin/ (paso 2 del plan del prototipo). Un elemento no se borra:
se desactiva con `activo = False`, para no romper los reportes que ya lo usan (FK con PROTECT).
"""
from django.db import models
from django.db.models.functions import Lower

NOMBRE_MAX_LEN = 100


class ActivosManager(models.Manager):
    """Solo los elementos activos: son las opciones que ve el vecino al reportar."""

    def get_queryset(self):
        return super().get_queryset().filter(activo=True)


class ElementoCatalogo(models.Model):
    nombre = models.CharField(max_length=NOMBRE_MAX_LEN)
    activo = models.BooleanField(default=True)

    objects = models.Manager()
    activos = ActivosManager()

    class Meta:
        abstract = True
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Calle(ElementoCatalogo):
    class Meta(ElementoCatalogo.Meta):
        db_table = "calles"
        verbose_name = "calle"
        verbose_name_plural = "calles"
        # El nombre no se repite aunque cambien las mayúsculas («Calle A» y «calle a»).
        constraints = [models.UniqueConstraint(Lower("nombre"), name="calle_nombre_unico")]


class Categoria(ElementoCatalogo):
    class Meta(ElementoCatalogo.Meta):
        db_table = "categorias"
        verbose_name = "categoría"
        verbose_name_plural = "categorías"
        constraints = [models.UniqueConstraint(Lower("nombre"), name="categoria_nombre_unico")]
