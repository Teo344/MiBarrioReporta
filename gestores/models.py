"""Capa de modelo: entidades de la base de datos.

Gestor es el usuario personalizado del proyecto (AUTH_USER_MODEL). Se define antes de la
primera migración porque Django no permite cambiar el modelo de usuario después.
Atributos del modelo E-R: nombre, correo (único), password (con hash) y activo.
"""
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models

NOMBRE_MAX_LONGITUD = 100


def normalizar_correo(correo: str) -> str:
    """Guarda el correo en minúsculas para que la regla de correo único se comporte
    igual en SQLite y en PostgreSQL (ver «Diferencias conocidas» en ENTORNOS.md)."""
    return correo.strip().lower()


class GestorManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, correo, nombre, password=None, **campos_extra):
        """Crea un gestor. Sin password, la cuenta queda sin contraseña utilizable."""
        if not correo:
            raise ValueError("El correo es obligatorio.")
        gestor = self.model(correo=normalizar_correo(correo), nombre=nombre, **campos_extra)
        gestor.set_password(password)  # con None, Django marca la contraseña como no utilizable
        gestor.save(using=self._db)
        return gestor

    def create_superuser(self, correo, nombre, password=None, **campos_extra):
        """Lo usa `python manage.py createsuperuser` para entrar al admin de Django."""
        campos_extra.setdefault("is_staff", True)
        campos_extra.setdefault("is_superuser", True)
        return self.create_user(correo, nombre, password, **campos_extra)


class Gestor(AbstractBaseUser, PermissionsMixin):
    """Miembro de la directiva del barrio que administra el sistema (CU09)."""

    nombre = models.CharField(max_length=NOMBRE_MAX_LONGITUD)
    correo = models.EmailField(unique=True)
    activo = models.BooleanField(default=True)
    # Solo para entrar al admin de Django; no forma parte del modelo E-R ni de la API.
    is_staff = models.BooleanField(default=False)

    objects = GestorManager()

    USERNAME_FIELD = "correo"
    EMAIL_FIELD = "correo"
    REQUIRED_FIELDS = ["nombre"]

    class Meta:
        verbose_name = "gestor"
        verbose_name_plural = "gestores"
        ordering = ["id"]

    def __str__(self):
        return f"{self.nombre} <{self.correo}>"

    @property
    def is_active(self):
        """Django usa is_active para permitir o no el inicio de sesión (CU10).
        Un gestor dado de baja (activo = False) no puede iniciar sesión."""
        return self.activo

    def save(self, *args, **kwargs):
        if self.correo:
            self.correo = normalizar_correo(self.correo)
        super().save(*args, **kwargs)

    def actualizar(self, nombre, correo):
        self.nombre = nombre
        self.correo = normalizar_correo(correo)

    def dar_de_baja(self):
        """Baja lógica (CU09, flujo 3a): conserva el registro y su historial."""
        self.activo = False
