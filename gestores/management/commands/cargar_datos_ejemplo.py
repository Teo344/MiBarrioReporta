"""Carga 3 gestores, 5 calles y 4 categorías de ejemplo para probar en el entorno local.

Equivale a la clase @Profile("dev") del taller: solo funciona con la configuración dev
(CARGAR_DATOS_EJEMPLO = True). Usa el servicio, así que respeta las reglas de negocio.
Se puede ejecutar varias veces: lo que ya existe se omite.

Los gestores se crean sin contraseña utilizable, para no escribir contraseñas en el repositorio.
"""
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from catalogos import datos_ejemplo
from gestores import services
from gestores.exceptions import ReglaNegocioError

GESTORES_DE_EJEMPLO = [
    {"nombre": "Presidencia del barrio", "correo": "presidencia@example.com"},
    {"nombre": "Secretaría del barrio", "correo": "secretaria@example.com"},
    {"nombre": "Vocalía del barrio", "correo": "vocalia@example.com"},
]


class Command(BaseCommand):
    help = "Crea gestores, calles y categorías de ejemplo (solo en el entorno local, configuración dev)."

    def handle(self, *args, **options):
        if not settings.CARGAR_DATOS_EJEMPLO:
            raise CommandError("Los datos de ejemplo solo se cargan con la configuración dev.")

        creados = 0
        for datos in GESTORES_DE_EJEMPLO:
            try:
                services.crear(**datos)
                creados += 1
            except ReglaNegocioError:
                self.stdout.write(f"Ya existe {datos['correo']}, se omite.")

        self.stdout.write(self.style.SUCCESS(f"Gestores de ejemplo creados: {creados}."))

        calles, categorias = datos_ejemplo.cargar()
        self.stdout.write(self.style.SUCCESS(f"Calles creadas: {calles}. Categorías creadas: {categorias}."))
