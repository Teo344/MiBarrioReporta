"""Vistas del vecino (MTV). Solo llaman a los servicios: no guardan ni cambian estados por su cuenta."""
from django.shortcuts import redirect, render

from reportes import services
from reportes.forms import ReporteForm

SESION_CODIGO = "codigo_reportado"


def reportar(request):
    """Formulario para reportar sin cuenta (HU-01). Al guardar, lleva a la página del código."""
    form = ReporteForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        reporte = services.crear_reporte(**form.cleaned_data)
        # El código va en la sesión y no en la URL, para que no quede en enlaces ni registros del servidor.
        request.session[SESION_CODIGO] = reporte.codigo
        return redirect("reportes:creado")
    return render(request, "reportes/reportar.html", {"form": form})


def reporte_creado(request):
    """Muestra el código del último reporte enviado desde este navegador (HU-03 agrega el botón de copiar)."""
    codigo = request.session.get(SESION_CODIGO)
    if not codigo:
        return redirect("reportes:reportar")
    return render(request, "reportes/creado.html", {"codigo": codigo})
