"""Formulario del vecino para reportar un problema sin cuenta (HU-01, CU01)."""
from django import forms

from catalogos.models import Calle, Categoria
from reportes.models import DESCRIPCION_MAX, DESCRIPCION_MIN, Reporte


class ReporteForm(forms.ModelForm):
    class Meta:
        model = Reporte
        fields = [
            "categoria", "calle", "interseccion", "referencia", "descripcion", "contacto_nombre", "contacto_telefono"
        ]
        labels = {
            "categoria": "¿Qué problema es?",
            "calle": "Calle principal",
            "interseccion": "Intersección",
            "referencia": "Referencia",
            "descripcion": "Describe el problema",
            "contacto_nombre": "Tu nombre",
            "contacto_telefono": "Tu teléfono",
        }
        help_texts = {
            "interseccion": "La calle más cercana que cruza con la principal.",
            "referencia": "Algo que ayude a encontrarlo: una tienda, un poste, el color de una casa.",
            "descripcion": f"Entre {DESCRIPCION_MIN} y {DESCRIPCION_MAX} caracteres.",
        }
        widgets = {
            "categoria": forms.RadioSelect,
            "referencia": forms.TextInput(attrs={"placeholder": "Frente a la tienda Don Pepe"}),
            "descripcion": forms.Textarea(attrs={"rows": 4, "minlength": DESCRIPCION_MIN, "maxlength": DESCRIPCION_MAX}),
            "contacto_nombre": forms.TextInput(attrs={"autocomplete": "name"}),
            "contacto_telefono": forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # El vecino solo ve las opciones activas del catálogo (paso 2 del plan).
        self.fields["categoria"].queryset = Categoria.activos.all()
        self.fields["categoria"].empty_label = None
        self.fields["calle"].queryset = Calle.activos.all()
        self.fields["calle"].empty_label = "Elige la calle"
        self.fields["interseccion"].queryset = Calle.activos.all()
        self.fields["interseccion"].empty_label = "Sin intersección"
        for nombre, campo in self.fields.items():
            if nombre != "categoria":
                campo.widget.attrs.setdefault("class", "form-select" if isinstance(campo.widget, forms.Select) else "form-control")

    def clean(self):
        datos = super().clean()
        if datos.get("interseccion") and datos.get("interseccion") == datos.get("calle"):
            self.add_error("interseccion", "La intersección debe ser una calle distinta de la principal.")
        return datos
