# Entornos de Mi Barrio Reporta

El código es el mismo en todos los entornos; solo cambia la configuración. Django elige la configuración con la variable `DJANGO_SETTINGS_MODULE`, que hace el papel de los perfiles `dev`, `test` y `prod` del taller (Anexo F).

## Resumen

| Entorno | Configuración (perfil) | Base de datos | Cómo se ejecuta | Para qué | Responsable |
|---|---|---|---|---|---|
| Local | `config.settings.dev` | SQLite (`db.sqlite3`, fuera del repositorio) | `python manage.py runserver` | Desarrollar y probar a mano en Swagger UI, con datos de ejemplo | Cada integrante |
| Pruebas | `config.settings.test` | SQLite en memoria | `pytest` | Pruebas automatizadas en cada PR y, desde la Unidad 2, en GitHub Actions | David Cepeda |
| Preproducción | `config.settings.prod` | PostgreSQL 17 en Docker Compose | `docker compose up` | Ensayo idéntico a producción antes de cada versión | Mateo Criollo |
| Producción | `config.settings.prod` | PostgreSQL 17 | Pipeline de despliegue (Unidad 2) | Uso real de la directiva y los vecinos del barrio Cuendina | Mateo Criollo |

**Estado:** local y pruebas se configuran en este avance. Preproducción todavía no existe: se crea con Docker Compose en el **sprint 6 (semanas 11–12)**, antes de la versión v1.0.0. Producción se prepara con el pipeline de la Unidad 2 y se usa en el piloto (sprints 7 y 8).

## Configuración de cada entorno

`config/settings/base.py` tiene lo común. Cada archivo de entorno importa `base.py` y sobrescribe solo lo que cambia:

| Ajuste | dev | test | prod |
|---|---|---|---|
| `DEBUG` | `True` | `False` | `False` |
| Base de datos | SQLite en archivo | SQLite en memoria | PostgreSQL desde variables de entorno |
| `SECRET_KEY` | Valor fijo solo para desarrollo | Valor fijo solo para pruebas | Variable de entorno `SECRET_KEY` |
| Datos de ejemplo | Sí (`python manage.py cargar_datos_ejemplo`) | No (cada prueba crea sus datos) | No |
| Swagger UI (`/api/docs/`) | Sí | No aplica | Sí, en el pipeline se decidirá si se protege |
| Registro (logging) | `DEBUG` para la app `gestores` | `WARNING` | `INFO` |

En el repositorio no se escribe ninguna contraseña ni clave real. Producción y preproducción leen todo de variables de entorno.

## Requisitos de la máquina local

| Herramienta | Versión | Para qué |
|---|---|---|
| Python | 3.13 (también funciona con 3.14) | Ejecutar Django y las pruebas; incluye `pip` y `venv` |
| Git | Cualquier versión reciente | Clonar el repositorio y trabajar con ramas |
| Editor o IDE | Libre elección (por ejemplo, VS Code) | Escribir y revisar el código |

No hace falta instalar PostgreSQL ni Docker para trabajar en local: dev y test usan SQLite. Docker se necesitará desde el sprint 6, cuando se cree preproducción.

Probado en Linux (CachyOS) con Python 3.13 y 3.14, y en Windows 11 con Python 3.15. En Windows, si el Control de aplicaciones bloquea `pip.exe` o `pytest.exe`, usar `python -m pip` y `python -m pytest`.

## Variables de entorno (solo nombres, nunca valores)

| Variable | Dónde se usa | Para qué | ¿Obligatoria? |
|---|---|---|---|
| `DJANGO_SETTINGS_MODULE` | Todos | Elige el perfil: `config.settings.dev`, `test` o `prod` | No en local: `manage.py` usa dev y `pytest.ini` usa test |
| `SECRET_KEY` | prod (opcional en dev) | Clave para firmar sesiones y tokens | Sí en prod |
| `DEBUG` | prod | Activa las trazas de error detalladas | No; si falta, queda desactivado |
| `ALLOWED_HOSTS` | prod | Dominios permitidos, separados por comas | Sí en prod |
| `DB_HOST` | prod | Servidor de PostgreSQL | Sí en prod |
| `DB_PORT` | prod | Puerto de PostgreSQL | No; si falta, usa el puerto estándar |
| `DB_NAME` | prod | Nombre de la base de datos | Sí en prod |
| `DB_USER` | prod | Usuario de la base de datos | Sí en prod |
| `DB_PASSWORD` | prod | Contraseña de la base de datos | Sí en prod |

Los valores reales nunca se suben al repositorio. Si falta una variable obligatoria, `prod` no arranca y muestra cuál falta.

## Diferencias conocidas entre entornos

- **SQLite en local y pruebas, PostgreSQL en producción.** SQLite no valida la longitud de los campos de texto, y PostgreSQL rechaza un texto más largo que su `max_length`. Además, el filtro `__contains` de Django no distingue mayúsculas en SQLite y sí en PostgreSQL, así que una búsqueda puede devolver resultados distintos en local y en producción. Y la restricción `unique` acepta `Ana@Example.com` y `ana@example.com` como correos distintos. Cómo se controla: el correo se guarda normalizado en minúsculas, las búsquedas usan `__iexact` o `__icontains`, las longitudes se validan en el serializer y se ensaya en preproducción antes de cada versión.
- **Migraciones.** En dev y test las tablas se crean desde cero con `migrate`. En producción se conservan los datos, así que toda migración se prueba primero en preproducción con una copia de la base.
- **`DEBUG` activo solo en local.** Con `DEBUG=True`, Django muestra trazas de error detalladas. En producción debe estar en `False` y `ALLOWED_HOSTS` tiene que incluir el dominio real; si no, el sitio responde 400 a todas las peticiones.
