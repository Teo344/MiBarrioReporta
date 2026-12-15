"""Modelos de reportes (paso 4 del plan del prototipo): Reporte e HistorialEstado.

Los estados y prioridades salen de `domain.py` (RN2 y RN4). Los modelos solo guardan datos:
las transiciones de estado las hace el servicio `cambiar_estado`, que consulta `puede_cambiar_a`.
"""
from django.conf import settings
from django.core.validators import MinLengthValidator
from django.db import models

from catalogos.models import Calle, Categoria
from reportes.codigos import LONGITUD, generar_codigo
from reportes.domain import ESTADOS_PUBLICOS, Estado, Prioridad

DESCRIPCION_MIN = 20
DESCRIPCION_MAX = 500


class PublicosManager(models.Manager):
    """Solo los reportes que se pueden mostrar en las vistas públicas (RN1)."""

    def get_queryset(self):
        return super().get_queryset().filter(estado__in=ESTADOS_PUBLICOS)


class Reporte(models.Model):
    codigo = models.CharField(max_length=LONGITUD, unique=True, default=generar_codigo, editable=False)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="reportes")
    calle = models.ForeignKey(Calle, on_delete=models.PROTECT, related_name="reportes")
    # Modelo E-R: la intersección es otra calle del catálogo y es opcional.
    interseccion = models.ForeignKey(
        Calle, on_delete=models.PROTECT, null=True, blank=True, related_name="reportes_como_interseccion"
    )
    referencia = models.CharField(max_length=200)
    descripcion = models.CharField(max_length=DESCRIPCION_MAX, validators=[MinLengthValidator(DESCRIPCION_MIN)])
    # Datos de contacto opcionales: solo los ve el gestor (RNF3).
    contacto_nombre = models.CharField(max_length=100, blank=True)
    contacto_telefono = models.CharField(max_length=20, blank=True)
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.PENDIENTE)
    prioridad = models.CharField(max_length=10, choices=Prioridad.choices, default=Prioridad.NORMAL)
    apoyos = models.PositiveIntegerField(default=0)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    objects = models.Manager()
    publicos = PublicosManager()

    class Meta:
        db_table = "reportes"
        ordering = ["-creado", "-id"]

    def __str__(self):
        return f"{self.codigo} · {self.categoria} en {self.calle}"


class HistorialEstado(models.Model):
    """Cada cambio de estado de un reporte: quién, cuándo, de qué a qué y por qué (RF-11)."""

    reporte = models.ForeignKey(Reporte, on_delete=models.CASCADE, related_name="historial")
    estado_anterior = models.CharField(max_length=20, choices=Estado.choices)
    estado_nuevo = models.CharField(max_length=20, choices=Estado.choices)
    gestor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="cambios_de_estado")
    comentario = models.TextField(blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "historial_estados"
        ordering = ["fecha", "id"]
        verbose_name = "cambio de estado"
        verbose_name_plural = "historial de estados"

    def __str__(self):
        return f"{self.reporte.codigo}: {self.estado_anterior} → {self.estado_nuevo}"
