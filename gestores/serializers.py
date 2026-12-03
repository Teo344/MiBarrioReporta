"""Capa de DTO: serializers de entrada (con validaciones) y de salida (sin datos sensibles).

Equivalen a los records de entrada y salida del taller.

Los de entrada son Serializer simples, no ModelSerializer: así solo aceptan los campos
declarados (un "is_superuser" o "activo" enviado por el cliente se ignora) y la regla
«el correo no se repite» queda en el servicio, que responde 409, y no aquí, que daría 400.
"""
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import NOMBRE_MAX_LONGITUD, Gestor, normalizar_correo


class GestorActualizarSerializer(serializers.Serializer):
    """Entrada de PUT /api/gestores/{id}: nombre y correo."""

    nombre = serializers.CharField(max_length=NOMBRE_MAX_LONGITUD)
    correo = serializers.EmailField()

    def validate_correo(self, valor):
        return normalizar_correo(valor)


class GestorCrearSerializer(GestorActualizarSerializer):
    """Entrada de POST /api/gestores: nombre, correo y contraseña inicial (CU09, paso 3)."""

    password = serializers.CharField(write_only=True, style={"input_type": "password"})

    def validate_password(self, valor):
        # Validadores de AUTH_PASSWORD_VALIDATORS: mínimo 8 caracteres, no común, no solo números.
        try:
            validate_password(valor)
        except DjangoValidationError as error:
            raise serializers.ValidationError(list(error.messages)) from error
        return valor


class GestorSalidaSerializer(serializers.ModelSerializer):
    """Salida de la API. Nunca incluye la contraseña ni los campos internos del usuario
    (is_superuser, is_staff, last_login, permisos)."""

    class Meta:
        model = Gestor
        fields = ["id", "nombre", "correo", "activo"]
        read_only_fields = fields

    @classmethod
    def de(cls, gestor):
        """Convierte la entidad en la respuesta (equivale a GestorResponse.de del taller)."""
        return cls(gestor).data
