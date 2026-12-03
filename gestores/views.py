"""Capa de controlador: traduce HTTP y delega en el servicio; no contiene reglas de negocio.

Equivale a @RestController del taller. Cada vista valida la entrada con un serializer,
llama al servicio y devuelve el serializer de salida. Los errores los traduce
gestores.exceptions.manejar_errores.

En este avance la API no exige sesión, para probarla en Swagger UI. El inicio de sesión
de los gestores llega con CU10 (HU-08).
"""
from django.urls import reverse
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .serializers import GestorActualizarSerializer, GestorCrearSerializer, GestorSalidaSerializer

ERROR_400 = OpenApiResponse(description="Datos inválidos (ProblemDetail con el detalle de cada campo)")
ERROR_404 = OpenApiResponse(description="No existe un gestor con ese id (ProblemDetail)")
ERROR_409 = OpenApiResponse(description="Viola una regla de negocio (ProblemDetail)")


class _FiltroListado(serializers.Serializer):
    activo = serializers.BooleanField(required=False, allow_null=True, default=None)


class _ApiSinSesion(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]


class GestorListaView(_ApiSinSesion):
    @extend_schema(
        summary="Listar gestores",
        parameters=[OpenApiParameter("activo", bool, description="Filtra por gestores activos o inactivos")],
        responses={200: GestorSalidaSerializer(many=True), 400: ERROR_400},
    )
    def get(self, request):
        filtro = _FiltroListado(data=request.query_params)
        filtro.is_valid(raise_exception=True)
        gestores = services.listar(activo=filtro.validated_data["activo"])
        return Response(GestorSalidaSerializer(gestores, many=True).data)

    @extend_schema(
        summary="Registrar un gestor",
        request=GestorCrearSerializer,
        responses={201: GestorSalidaSerializer, 400: ERROR_400, 409: ERROR_409},
    )
    def post(self, request):
        entrada = GestorCrearSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        gestor = services.crear(**entrada.validated_data)
        ubicacion = reverse("gestor-detalle", args=[gestor.pk])
        return Response(
            GestorSalidaSerializer.de(gestor),
            status=status.HTTP_201_CREATED,
            headers={"Location": ubicacion},
        )


class GestorDetalleView(_ApiSinSesion):
    @extend_schema(
        summary="Obtener un gestor",
        responses={200: GestorSalidaSerializer, 404: ERROR_404},
    )
    def get(self, request, pk):
        return Response(GestorSalidaSerializer.de(services.obtener(pk)))

    @extend_schema(
        summary="Actualizar nombre y correo de un gestor",
        request=GestorActualizarSerializer,
        responses={200: GestorSalidaSerializer, 400: ERROR_400, 404: ERROR_404, 409: ERROR_409},
    )
    def put(self, request, pk):
        entrada = GestorActualizarSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        gestor = services.actualizar(pk, **entrada.validated_data)
        return Response(GestorSalidaSerializer.de(gestor))


class GestorBajaView(_ApiSinSesion):
    @extend_schema(
        summary="Dar de baja a un gestor (baja lógica)",
        request=None,
        responses={200: GestorSalidaSerializer, 404: ERROR_404, 409: ERROR_409},
    )
    def patch(self, request, pk):
        return Response(GestorSalidaSerializer.de(services.dar_de_baja(pk)))
