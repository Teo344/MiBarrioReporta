"""Pruebas de la API de gestores por HTTP (tabla de respuestas esperadas, Anexo E).

Cada prueba es una fila de la tabla: se envía la petición con APIClient y se compara
el código obtenido con el esperado. Los errores deben llegar como ProblemDetail (RFC 7807).
"""
import pytest
from rest_framework.test import APIClient

from gestores import services
from gestores.models import Gestor

pytestmark = pytest.mark.django_db

URL = "/api/gestores"
CONTRASENA = "Barrio.Cuendina1"


@pytest.fixture
def api():
    return APIClient()


def crear(correo="ana@example.com", nombre="Ana Pérez"):
    return services.crear(nombre=nombre, correo=correo, password=CONTRASENA)


def es_problem_detail(respuesta, codigo):
    cuerpo = respuesta.json()
    return (
        respuesta["Content-Type"].startswith("application/problem+json")
        and cuerpo["status"] == codigo
        and {"type", "title", "detail", "instance"} <= cuerpo.keys()
    )


# C1
def test_registrar_gestor_valido_devuelve_201(api):
    datos = {"nombre": "Ana Pérez", "correo": "Ana@Example.com", "password": CONTRASENA}
    respuesta = api.post(URL, datos, format="json")

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert respuesta["Location"] == f"{URL}/{cuerpo['id']}"
    assert cuerpo == {"id": cuerpo["id"], "nombre": "Ana Pérez", "correo": "ana@example.com", "activo": True}
    assert "password" not in cuerpo


# C2
def test_registrar_con_correo_repetido_devuelve_409(api):
    crear()
    datos = {"nombre": "Otra Ana", "correo": "ANA@example.com", "password": CONTRASENA}
    respuesta = api.post(URL, datos, format="json")

    assert respuesta.status_code == 409
    assert es_problem_detail(respuesta, 409)
    assert Gestor.objects.count() == 1


# C3
def test_registrar_con_datos_invalidos_devuelve_400(api):
    datos = {"nombre": "", "correo": "no-es-correo", "password": "123"}
    respuesta = api.post(URL, datos, format="json")

    assert respuesta.status_code == 400
    assert es_problem_detail(respuesta, 400)
    assert {"nombre", "correo", "password"} <= respuesta.json()["errores"].keys()
    assert Gestor.objects.count() == 0


# C4
def test_listar_gestores_devuelve_200(api):
    crear()
    crear(correo="luis@example.com", nombre="Luis Mora")
    respuesta = api.get(URL)

    assert respuesta.status_code == 200
    assert [g["correo"] for g in respuesta.json()] == ["ana@example.com", "luis@example.com"]


# C5
def test_listar_solo_inactivos_devuelve_200(api):
    crear()
    luis = crear(correo="luis@example.com", nombre="Luis Mora")
    services.dar_de_baja(luis.pk)
    respuesta = api.get(URL, {"activo": "false"})

    assert respuesta.status_code == 200
    assert [g["correo"] for g in respuesta.json()] == ["luis@example.com"]


# C6
def test_filtro_activo_invalido_devuelve_400(api):
    respuesta = api.get(URL, {"activo": "talvez"})

    assert respuesta.status_code == 400
    assert es_problem_detail(respuesta, 400)


# C7
def test_obtener_gestor_existente_devuelve_200(api):
    ana = crear()
    respuesta = api.get(f"{URL}/{ana.pk}")

    assert respuesta.status_code == 200
    assert respuesta.json()["correo"] == "ana@example.com"


# C8
def test_obtener_gestor_inexistente_devuelve_404(api):
    respuesta = api.get(f"{URL}/9999")

    assert respuesta.status_code == 404
    assert es_problem_detail(respuesta, 404)


# C9
def test_actualizar_gestor_devuelve_200(api):
    ana = crear()
    datos = {"nombre": "Ana P. Salazar", "correo": "ana.salazar@example.com"}
    respuesta = api.put(f"{URL}/{ana.pk}", datos, format="json")

    assert respuesta.status_code == 200
    assert respuesta.json()["nombre"] == "Ana P. Salazar"
    ana.refresh_from_db()
    assert ana.correo == "ana.salazar@example.com"
    assert ana.check_password(CONTRASENA)  # el PUT no cambia la contraseña


# C10
def test_actualizar_con_correo_de_otro_gestor_devuelve_409(api):
    crear()
    luis = crear(correo="luis@example.com", nombre="Luis Mora")
    datos = {"nombre": "Luis Mora", "correo": "ana@example.com"}
    respuesta = api.put(f"{URL}/{luis.pk}", datos, format="json")

    assert respuesta.status_code == 409
    assert es_problem_detail(respuesta, 409)


# C11
def test_actualizar_gestor_inexistente_devuelve_404(api):
    datos = {"nombre": "Nadie", "correo": "nadie@example.com"}
    respuesta = api.put(f"{URL}/9999", datos, format="json")

    assert respuesta.status_code == 404
    assert es_problem_detail(respuesta, 404)


# C12
def test_dar_de_baja_con_otro_activo_devuelve_200(api):
    crear()
    luis = crear(correo="luis@example.com", nombre="Luis Mora")
    respuesta = api.patch(f"{URL}/{luis.pk}/baja")

    assert respuesta.status_code == 200
    assert respuesta.json()["activo"] is False


# C13
def test_dar_de_baja_al_ultimo_activo_devuelve_409(api):
    ana = crear()
    respuesta = api.patch(f"{URL}/{ana.pk}/baja")

    assert respuesta.status_code == 409
    assert es_problem_detail(respuesta, 409)
    ana.refresh_from_db()
    assert ana.activo  # RN5: sigue activo


# C14
def test_dar_de_baja_a_gestor_inexistente_devuelve_404(api):
    respuesta = api.patch(f"{URL}/9999/baja")

    assert respuesta.status_code == 404
    assert es_problem_detail(respuesta, 404)
