"""Vistas del vecino (MTV). Solo llaman a los servicios: no guardan ni cambian estados por su cuenta."""
from django.shortcuts import redirect, render

from catalogos.models import Calle, Categoria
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


def consultar(request):
    """Consulta de un reporte por su código (HU-04).

    El código se envía por POST, igual que en `reportar`, para que no quede en la URL, en el historial
    del navegador ni en los registros del servidor. La página no muestra los datos de contacto.
    """
    contexto = {"codigo": ""}
    if request.method == "POST":
        contexto["codigo"] = request.POST.get("codigo", "").strip().upper()[:20]
        try:
            reporte = services.consultar_por_codigo(contexto["codigo"])
        except services.ReporteNoEncontrado as error:
            contexto["error"] = str(error)
        else:
            contexto["reporte"] = reporte
            contexto["historial"] = reporte.historial.all()
    return render(request, "reportes/consulta.html", contexto)


def _id_o_none(valor):
    """Convierte el filtro de la URL en un id; cualquier otra cosa se ignora."""
    return int(valor) if valor and valor.isdigit() else None


def listado(request):
    """Reportes del barrio aprobados en adelante, con filtros por calle y categoría (HU-07, RN1).

    No muestra datos de contacto (RNF3). Los filtros van por GET: no son datos personales.
    """
    calle = _id_o_none(request.GET.get("calle"))
    categoria = _id_o_none(request.GET.get("categoria"))
    # shortcut: sin paginación, agregarla cuando el barrio pase de unos cientos de reportes públicos.
    reportes = services.listar_publicos(calle=calle, categoria=categoria).select_related("interseccion")
    return render(
        request,
        "reportes/listado.html",
        {
            "reportes": reportes,
            "totales": services.totales_por_calle(),
            "calles": Calle.activos.all(),
            "categorias": Categoria.activos.all(),
            "calle": calle,
            "categoria": categoria,
        },
    )
