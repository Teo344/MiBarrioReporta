"""Rutas del panel del gestor (/panel/)."""
from django.urls import path

from gestores.panel import CerrarSesionView, IniciarSesionView, bandeja, detalle

app_name = "panel"

urlpatterns = [
    path("login/", IniciarSesionView.as_view(), name="login"),
    path("logout/", CerrarSesionView.as_view(), name="logout"),
    path("", bandeja, name="bandeja"),
    path("reportes/<str:codigo>/", detalle, name="detalle"),
]
