"""Vistas web del panel del gestor (MTV, no API).

- Inicio y cierre de sesión (HU-08).
- Bandeja priorizada con filtro por estado (HU-10).
- Detalle del reporte con contacto y botones de las transiciones permitidas (HU-10, HU-11).

Ningún cambio de estado se hace aquí: todos pasan por `services.cambiar_estado` (RN4, RF-11).
"""
from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from gestores.forms import InicioSesionForm
from reportes import services
from reportes.domain import Estado, transiciones_permitidas
from reportes.models import Reporte

TODOS = "todos"


class IniciarSesionView(auth_views.LoginView):
    template_name = "gestores/login.html"
    authentication_form = InicioSesionForm
    redirect_authenticated_user = True


class CerrarSesionView(auth_views.LogoutView):
    """Cierra la sesión. Solo acepta POST, para que un enlace externo no pueda cerrarla."""


@login_required
def bandeja(request):
    """Reportes por prioridad y antigüedad. Por defecto muestra los pendientes de revisar (HU-10)."""
    estado = request.GET.get("estado", Estado.PENDIENTE)
    if estado != TODOS and estado not in Estado.values:
        estado = Estado.PENDIENTE
    reportes = services.listar_bandeja(estado=None if estado == TODOS else estado)
    return render(
        request,
        "gestores/bandeja.html",
        {"reportes": reportes, "estado": estado, "estados": Estado.choices, "todos": TODOS},
    )


@login_required
def detalle(request, codigo):
    """Muestra el reporte con su contacto y cambia su estado con un comentario (HU-10, HU-11)."""
    reporte = get_object_or_404(
        Reporte.objects.select_related("categoria", "calle", "interseccion"), codigo=codigo
    )
    error = ""
    comentario = ""
    if request.method == "POST":
        comentario = request.POST.get("comentario", "")
        nuevo = request.POST.get("estado", "")
        try:
            if nuevo not in Estado.values:
                raise ValueError("Elige uno de los botones de estado.")
            services.cambiar_estado(reporte, nuevo, gestor=request.user, comentario=comentario)
        except (ValueError, services.ComentarioObligatorio, services.TransicionNoPermitida) as e:
            error = str(e)
        else:
            messages.success(request, f"El reporte {reporte.codigo} pasó a {Estado(nuevo).label}.")
            return redirect("panel:detalle", codigo=reporte.codigo)
    return render(
        request,
        "gestores/detalle.html",
        {
            "reporte": reporte,
            "transiciones": transiciones_permitidas(reporte.estado),
            "historial": reporte.historial.select_related("gestor"),
            "error": error,
            "comentario": comentario,
        },
        status=400 if error else 200,
    )
