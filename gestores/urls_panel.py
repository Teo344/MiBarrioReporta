"""Rutas del panel del gestor (/panel/)."""
from django.urls import path

from gestores.panel import BandejaProvisionalView, CerrarSesionView, IniciarSesionView

app_name = "panel"

urlpatterns = [
    path("login/", IniciarSesionView.as_view(), name="login"),
    path("logout/", CerrarSesionView.as_view(), name="logout"),
    # Provisional: HU-10 reemplaza esta vista por la bandeja real con el mismo nombre de ruta.
    path("", BandejaProvisionalView.as_view(), name="bandeja"),
]
