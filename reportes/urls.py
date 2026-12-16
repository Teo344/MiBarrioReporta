"""Rutas públicas del vecino."""
from django.urls import path

from reportes import views

app_name = "reportes"

urlpatterns = [
    path("reportar/", views.reportar, name="reportar"),
    path("reportar/listo/", views.reporte_creado, name="creado"),
    path("consulta/", views.consultar, name="consulta"),
    path("reportes/", views.listado, name="listado"),
]
