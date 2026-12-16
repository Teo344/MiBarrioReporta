# Mi Barrio Reporta

Aplicación web para que los vecinos del **Barrio Cuendina (Amaguaña)** reporten problemas urbanos (baches, luminarias, basura, fugas) **sin crear una cuenta**, y para que la directiva del barrio los revise, priorice y gestione hasta su solución.

- **Asignatura:** Construcción y Evolución de Software · NRC 36848 · Grupo 6 · ESPE
- **Docente (product owner y cliente):** Ing. Nancy Betancourt
- **Cliente piloto:** directiva del Barrio Cuendina
- **Tablero:** GitHub Projects del repositorio

## Estado

| Hito | Semana | Estado |
|---|---|---|
| v0.1.0: requisitos, casos de uso, arquitectura y prototipo | 6 | Hecho el 02/12/2026, pendiente de revisión de la docente |
| v0.2.0: prototipo funcional (reportar, consultar, moderar y listado público) | — | Hecho el 15/12/2026 ([plan](docs/proceso/PLAN_PROTOTIPO.md) y [guion de demostración](docs/proceso/GUION_DEMO_PROTOTIPO.md)) |
| v1.0: fotos, apoyos y reportes parecidos (HU-02, HU-06, HU-05) | 11 | Pendiente |
| v1.1: versión validada en el piloto | 16 | Pendiente |

## Tecnología

Python 3.13 · Django 5.2 LTS · Django REST Framework · drf-spectacular (Swagger UI) · PostgreSQL 17 · Bootstrap · Docker Compose v2 · GitHub Actions. Las razones de la arquitectura y de la tecnología están en el [borrador de arquitectura](docs/04-arquitectura/Borrador_Arquitectura_Criollo_Cepeda.pdf).

El proyecto usa Python y Django en lugar de Java y Spring Boot, según el Anexo F del taller del avance 1. Herramientas equivalentes:

| En el taller (Java) | En Mi Barrio Reporta |
|---|---|
| Maven y `pom.xml` | pip con `requirements.txt` (ejecutar) y `requirements-dev.txt` (pruebas) |
| `./mvnw clean verify` | `pip install -r requirements-dev.txt`, luego `python manage.py check` y `pytest` |
| `./mvnw dependency:tree` | `pipdeptree` |
| Perfiles dev, test y prod | `config/settings/dev.py`, `test.py` y `prod.py`, elegidos con `DJANGO_SETTINGS_MODULE` |
| H2 | SQLite en local y en pruebas; PostgreSQL en preproducción y producción |
| Swagger UI (springdoc) | drf-spectacular |
| `@RestControllerAdvice` | Manejador de excepciones de Django REST Framework |

## Cómo instalar, probar y ejecutar

Requisitos: Python 3.13 y Git. Los comandos se ejecutan en la raíz del repositorio.

```bash
# 1. Crear y activar el entorno virtual
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux o macOS

# 2. Instalar las dependencias (incluye las de pruebas)
pip install -r requirements-dev.txt

# 3. Verificar la configuración y correr las pruebas (equivale a ./mvnw clean verify)
python manage.py check
pytest

# 4. Crear la base de datos local y ejecutar la aplicación
python manage.py migrate
python manage.py cargar_datos_ejemplo   # 3 gestores de ejemplo (solo en dev)
python manage.py runserver
```

Por defecto se usa la configuración de desarrollo (`config.settings.dev`), con SQLite en el archivo `db.sqlite3`, que no se sube al repositorio. `pytest` usa siempre `config.settings.test`.

Para entrar a la administración de Django, crea un usuario con `python manage.py createsuperuser`: pide el correo, el nombre y la contraseña, y la contraseña queda solo en tu base local.

Con la aplicación en marcha:

- Swagger UI: http://localhost:8000/api/docs/
- Esquema OpenAPI: http://localhost:8000/api/schema/
- Administración de Django: http://localhost:8000/admin/
- Reportar un problema (vecino, sin cuenta): http://localhost:8000/reportar/
- Consultar un reporte por su código (vecino): http://localhost:8000/consulta/
- Ver los reportes del barrio (públicos, con filtros): http://localhost:8000/reportes/
- Panel de la directiva (requiere sesión; crea un gestor con `python manage.py createsuperuser`): http://localhost:8000/panel/

Para recorrer el prototipo de principio a fin (reportar → aprobar → listado → consulta), sigue el [guion de demostración](docs/proceso/GUION_DEMO_PROTOTIPO.md).

Para ver el árbol de dependencias: `pipdeptree`.

Para ver la cobertura: `pytest --cov`. La integración continua ([ci.yml](.github/workflows/ci.yml)) ejecuta `check`, revisa que no falten migraciones y corre `pytest` con cobertura mínima de 70 % (RNF7) en cada pull request a `main`.

## Módulos

| Módulo | Ruta | Operaciones | Estado |
|---|---|---|---|
| Gestores (CU09) | `/api/gestores` | `GET` (filtro `?activo=true/false`), `GET /{id}`, `POST`, `PUT /{id}`, `PATCH /{id}/baja` | Disponible |
| Reportes (CU01, HU-01, HU-03) | `/reportar/` | Formulario del vecino; al enviar muestra el código de seguimiento en `/reportar/listo/`, con botón para copiarlo (HU-03) | Disponible |
| Consulta (CU02, HU-04) | `/consulta/` | El vecino escribe su código y ve estado, prioridad, apoyos e historial, sin datos de contacto | Disponible |
| Listado público (CU04, HU-07) | `/reportes/` | Reportes aprobados en adelante con filtros por calle y categoría, total por calle y «Sin resultados» | Disponible |
| Panel del gestor (CU05, CU06, HU-08, HU-10, HU-11) | `/panel/` | Inicio de sesión, bandeja por prioridad con filtro por estado, detalle con contacto y cambio de estado con comentario obligatorio | Disponible |

Las decisiones del módulo (atributos, validaciones y reglas de negocio) están en [DECISIONES.md](docs/proceso/DECISIONES.md). Los errores se devuelven en formato ProblemDetail (RFC 7807): 400 si los datos no son válidos, 404 si el gestor no existe y 409 si se viola una regla de negocio (correo repetido o dar de baja al último gestor activo).

## Entornos

Local, pruebas, preproducción y producción, con su configuración y sus variables, en [ENTORNOS.md](docs/proceso/ENTORNOS.md).

## Estructura del repositorio

```
.
├── README.md            qué es el proyecto, equipo y cómo trabajar
├── CONTRIBUTING.md      ramas, commits, pull requests y definición de terminado
├── manage.py            comandos de Django (check, migrate, runserver)
├── requirements.txt     dependencias para ejecutar
├── requirements-dev.txt dependencias para pruebas y herramientas
├── pytest.ini           pytest usa config.settings.test
├── PRODUCT.md           para quién es la app y el tono de sus textos
├── DESIGN.md            sistema visual «señal de prevención» (colores, tipografía, componentes)
├── config/              proyecto Django: settings por entorno (base, dev, test, prod) y rutas
├── catalogos/           calles y categorías (modelos, admin y datos de ejemplo)
├── reportes/            reportes del vecino: domain (RN1, RN2, RN4), models, services,
│                        forms, views y plantillas de reportar, consulta y listado
├── gestores/            gestores: API (un archivo por capa) y panel web (panel.py,
│                        login, bandeja y detalle)
├── templates/           plantilla base y fragmentos comunes
├── static/css/          barrio.css, estilos de todas las pantallas
├── .gitignore
├── .github/             plantillas de pull request e issues, y CI (workflows/ci.yml)
└── docs/
    ├── 01-inicio/       concepto, acta, matriz de decisión, riesgos y plan de construcción (Taller 1 y 2)
    ├── 02-requisitos/   requisitos, historias, backlog y plan de sprints (Tarea 2)
    ├── 03-modelado/     casos de uso y diagrama editable (Tarea 3)
    ├── 04-arquitectura/ decisión de arquitectura
    └── proceso/         PROCESO.md, DECISIONES.md, ENTORNOS.md, plan y guion del prototipo,
                         y actas de retrospectiva
```

## Cómo trabajar

1. Toma un issue de la columna **Por hacer** del tablero y asígnatelo.
2. Crea una rama desde `main` con el formato `tipo/N-descripcion` (por ejemplo, `feature/20-reportar-sin-cuenta`).
3. Haz commits con el formato `tipo(ámbito): descripción (#N)`.
4. Abre un pull request con la plantilla, incluye `Closes #N` y pide revisión al otro integrante.
5. Cuando esté aprobado, fusiona con **Squash and merge**.

El detalle está en [CONTRIBUTING.md](CONTRIBUTING.md).

## Equipo

| Integrante | Usuario de GitHub | Rol en el sprint 3 | Aportes en el laboratorio |
|---|---|---|---|
| Mateo Criollo | Teo344 | Líder, Calidad y DevOps | Estructura, CONTRIBUTING, PROCESO.md y retrospectiva |
| David Cepeda | davidcepeda1 | Analista | Plantillas, diagrama editable y revisión de PR |

Roles en el avance 1 de la Tarea 3 (el taller define 3 roles; el grupo tiene 2 integrantes):

- Mateo Criollo: entornos e integración, y API (servicio, controlador y manejo de errores).
- David Cepeda: construcción (esqueleto, dependencias, modelo, repositorio y serializers).

Tablero del proyecto: https://github.com/users/Teo344/projects/2
