"""Rutas de la API de gestores (/api/gestores)."""
from django.urls import path

from .views import GestorBajaView, GestorDetalleView, GestorListaView

urlpatterns = [
    path("gestores", GestorListaView.as_view(), name="gestor-lista"),
    path("gestores/<int:pk>", GestorDetalleView.as_view(), name="gestor-detalle"),
    path("gestores/<int:pk>/baja", GestorBajaView.as_view(), name="gestor-baja"),
]
