"""Registro de los catálogos en /admin/ para que la directiva los mantenga."""
from django.contrib import admin

from catalogos.models import Calle, Categoria


@admin.register(Calle, Categoria)
class ElementoCatalogoAdmin(admin.ModelAdmin):
    list_display = ["nombre", "activo"]
    list_filter = ["activo"]
    search_fields = ["nombre"]
    ordering = ["nombre"]
