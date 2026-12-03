"""Excepciones propias y manejador de errores en formato ProblemDetail (RFC 7807).

Equivale a @RestControllerAdvice del taller. Se registra en
REST_FRAMEWORK["EXCEPTION_HANDLER"] (config/settings/base.py).

- NoEncontradoError  -> 404
- ReglaNegocioError  -> 409
- Datos inválidos (ValidationError de los serializers) -> 400
"""
from http import HTTPStatus

from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler

TIPO_PROBLEMA = "application/problem+json"


class NoEncontradoError(Exception):
    """El recurso pedido no existe."""


class ReglaNegocioError(Exception):
    """La operación viola una regla de negocio del proyecto."""


def problem_detail(codigo, detalle, instancia, **extra):
    """Cuerpo de error con los campos de RFC 7807: type, title, status, detail e instance."""
    return Response(
        {
            "type": "about:blank",
            "title": HTTPStatus(codigo).phrase,
            "status": codigo,
            "detail": detalle,
            "instance": instancia,
            **extra,
        },
        status=codigo,
        content_type=TIPO_PROBLEMA,
    )


def manejar_errores(exc, context):
    ruta = context["request"].path

    if isinstance(exc, NoEncontradoError):
        return problem_detail(status.HTTP_404_NOT_FOUND, str(exc), ruta)

    if isinstance(exc, ReglaNegocioError):
        return problem_detail(status.HTTP_409_CONFLICT, str(exc), ruta)

    if isinstance(exc, ValidationError):
        return problem_detail(
            status.HTTP_400_BAD_REQUEST,
            "Los datos enviados no son válidos.",
            ruta,
            errores=exc.detail,
        )

    # Cualquier otro error de DRF (método no permitido, JSON mal formado...) usa su respuesta normal.
    return exception_handler(exc, context)
