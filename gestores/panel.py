"""Vistas web del panel del gestor: inicio y cierre de sesión (HU-08).

Son vistas de Django (MTV), no de la API. La bandeja de reportes (HU-10) la agrega el paso 7;
mientras tanto, `bandeja` es una página provisional que solo confirma que la sesión funciona.
"""
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from gestores.forms import InicioSesionForm


class IniciarSesionView(auth_views.LoginView):
    template_name = "gestores/login.html"
    authentication_form = InicioSesionForm
    redirect_authenticated_user = True


class CerrarSesionView(auth_views.LogoutView):
    """Cierra la sesión. Solo acepta POST, para que un enlace externo no pueda cerrarla."""


class BandejaProvisionalView(LoginRequiredMixin, TemplateView):
    template_name = "gestores/bandeja_provisional.html"
