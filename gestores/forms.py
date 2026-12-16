"""Formulario de inicio de sesión del gestor (HU-08, CU10)."""
from django import forms
from django.contrib.auth.forms import AuthenticationForm


class InicioSesionForm(AuthenticationForm):
    """Login con correo y contraseña.

    Si la contraseña es incorrecta, el correo no existe o la cuenta está desactivada, el mensaje es
    el mismo, «Credenciales inválidas», para no revelar qué cuentas existen.
    """

    username = forms.EmailField(label="Correo", widget=forms.EmailInput(attrs={"autofocus": True, "autocomplete": "email"}))
    password = forms.CharField(label="Contraseña", strip=False, widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}))

    error_messages = {
        "invalid_login": "Credenciales inválidas.",
        "inactive": "Credenciales inválidas.",
    }

    def clean_username(self):
        # Los correos se guardan en minúsculas (DECISIONES.md), así que se comparan igual.
        return self.cleaned_data["username"].strip().lower()
