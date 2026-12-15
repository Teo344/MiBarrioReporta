# Plan del prototipo funcional v0.2.0

**Proyecto:** Mi Barrio Reporta · NRC 36848 · Grupo 6
**Integrantes:** Mateo Criollo, David Cepeda
**Fuentes:** Tarea 2 (RF, RN1–RN5, HU), Tarea 3 (CU01–CU13), [borrador de arquitectura](../04-arquitectura/Borrador_Arquitectura_Criollo_Cepeda.pdf) y [DECISIONES.md](DECISIONES.md).

Cualquier cambio a este plan entra por un PR revisado.

## 1. Objetivo

Construir un prototipo que recorra de punta a punta la operación central (CU01 Reportar problema y CU05 Moderar reportes pendientes), para probarlo con pruebas automatizadas y en una demostración con la docente y la directiva:

> El vecino reporta → recibe su código → el gestor inicia sesión → aprueba o rechaza con comentario → el reporte aparece en el listado público → el vecino consulta su código y ve el estado y el historial.

**Versión:** `v0.2.0`. El hito `v0.1.0` ya se cerró el 02/12/2026, así que el prototipo no puede llamarse v0.0.

## 2. Alcance

| Entra en v0.2.0 | Queda para v1.0 o después |
|---|---|
| HU-01 Reportar sin cuenta (#14) | HU-02 Foto y EXIF (#15) |
| HU-03 Código de seguimiento (#16) | HU-05 Reportes parecidos (#18) |
| HU-04 Consultar por código (#17) | HU-06 Apoyar un reporte (#19), salvo la función RN2 |
| HU-07 Listado público (#20) | HU-09 Bandeja con filtros completos (#22) |
| HU-08 Iniciar sesión como gestor (#21) | HU-12 Duplicados (#25) |
| HU-10 Revisar pendientes (#23) | HU-13 Pantalla propia de catálogos (#26) |
| HU-11 Actualizar el avance (#24) | Límite de 5 reportes por IP (RNF4) |
| Calles y categorías desde `/admin/` | PostgreSQL, Docker Compose y despliegue |
| RN1, RN2 (función), RN4 | |

## 3. Reglas que aplica el prototipo

Copiadas de la Tarea 2 (sección de reglas de negocio). Viven en `reportes/domain.py` como funciones puras.

| Regla | Contenido |
|---|---|
| RN1 | Un reporte solo es público después de que un gestor lo aprueba. Estados públicos: Aprobado, Derivado, En proceso y Resuelto. |
| RN2 | Prioridad Normal al crearse, Alta con 5 apoyos o más y Urgente con 10 o más. Los umbrales son parámetros (duda D3). |
| RN4 | Pendiente → Aprobado o Rechazado · Aprobado → Derivado o En proceso · Derivado → En proceso · En proceso → Resuelto · Resuelto y Rechazado son finales. |

## 4. Arquitectura que se respeta

- Apps por módulo de negocio: `catalogos`, `reportes` y `gestores`.
- Cuatro capas en cada app: presentación (`urls.py`, `views.py`, `forms.py`, plantillas), aplicación (`services.py` con `transaction.atomic`), dominio (`models.py`, `domain.py`) y datos (ORM y migraciones).
- Las pantallas del vecino y del gestor se generan en el servidor (MTV con Bootstrap). **No** se crea una API pública de reportes.
- Una vista nunca cambia el estado de un reporte directamente: llama a `cambiar_estado`, que consulta `puede_cambiar_a` (RN4).

## 5. Pasos

| Paso | Qué se hace | Responsable | Revisa | Depende de | Rama sugerida |
|---|---|---|---|---|---|
| 0 | Este plan | Mateo | David | — | `docs/N-plan-prototipo` |
| 1 | Integración continua con cobertura | Mateo | David | — | `ci/N-github-actions` |
| 2 | App `catalogos` (Calle, Categoria, admin, datos de ejemplo) | David | Mateo | — | `feature/N-catalogos` |
| 3 | Dominio de reportes (`domain.py`) con pruebas primero | Mateo | David | — | `feature/N-dominio-reportes` |
| 4 | Modelos `Reporte` e `HistorialEstado`, código de seguimiento | David | Mateo | 2, 3 | `feature/N-modelo-reporte` |
| 5 | Servicios de reportes | Mateo | David | 4 | `feature/N-servicios-reportes` |
| 6 | Pantallas del vecino | David (HU-03, 04, 07) · Mateo (HU-01) | El otro | 5 | `feature/N-...` por HU |
| 7 | Pantallas del gestor | David (HU-08) · Mateo (HU-10, 11) | El otro | 5 | `feature/N-...` por HU |
| 8 | Pruebas del prototipo y guion de demostración | David | Mateo | 6, 7 | `test/N-prototipo` |
| 9 | Cierre: README, verificación en clon limpio, etiqueta `v0.2.0` | Mateo | David | 8 | `docs/N-cierre-prototipo` |

Orden: 0 → (1, 2 y 3 en paralelo) → 4 → 5 → (6 y 7 repartidos) → 8 → 9. Para trabajar 6 y 7 en paralelo basta con acordar las firmas de las funciones del paso 5.

### Paso 1 · Integración continua (Mateo)
- `.github/workflows/ci.yml`: en cada push y PR a `main`, con Python 3.13, ejecuta `pip install -r requirements-dev.txt`, `python manage.py check` y `pytest --cov --cov-fail-under=70` (RNF7).
- `pytest-cov` en `requirements-dev.txt` y `.coveragerc` que mide el código propio sin las pruebas ni las migraciones.

### Paso 2 · App `catalogos` (David)
- `Calle` y `Categoria`: `nombre` (único, máx. 100) y `activo` (por defecto `True`).
- Registro en `/admin/`.
- `cargar_datos_ejemplo` agrega 5 calles y las categorías Bache, Luminaria, Basura y Fuga.
- Pruebas: nombre repetido rechazado; solo las activas aparecen como opciones.

### Paso 3 · Dominio de reportes (Mateo)
- `reportes/domain.py`, sin base de datos ni HTTP: `Estado`, `Prioridad`, `TRANSICIONES`, `puede_cambiar_a`, `transiciones_permitidas`, `es_publico`, `ESTADOS_PUBLICOS` y `calcular_prioridad`.
- `reportes/tests/test_dominio.py` con todos los pares de estados y los bordes 4, 5, 9 y 10 de RN2.
- Se crea la app `reportes` (registrada en `INSTALLED_APPS`) para que David agregue los modelos en el paso 4.

### Paso 4 · Modelos de reportes (David)
- `Reporte`: `codigo` (8 caracteres, único, con `secrets`), `categoria` y `calle` (FK con `PROTECT`), `interseccion`, `referencia`, `descripcion` (20 a 500), `contacto_nombre` y `contacto_telefono` (opcionales), `estado` (choices de `domain.Estado`, por defecto Pendiente), `prioridad` (choices de `domain.Prioridad`, por defecto Normal), `apoyos` (0) y `creado`.
- `HistorialEstado`: `reporte`, `estado_anterior`, `estado_nuevo`, `gestor`, `comentario` y `fecha` (RF-11).
- Manager `Reporte.publicos` que filtra con `domain.ESTADOS_PUBLICOS` (RN1).
- Prueba de HU-03: 1000 reportes sin códigos repetidos.

### Paso 5 · Servicios de reportes (Mateo)
Firmas acordadas para que 6 y 7 avancen en paralelo:

```python
crear_reporte(*, categoria, calle, interseccion, referencia, descripcion,
              contacto_nombre="", contacto_telefono="") -> Reporte
consultar_por_codigo(codigo: str) -> Reporte            # ReporteNoEncontrado si no existe
listar_publicos(*, calle=None, categoria=None) -> QuerySet[Reporte]
listar_bandeja(*, estado=None) -> QuerySet[Reporte]     # prioridad y antigüedad
cambiar_estado(reporte, nuevo, *, gestor, comentario) -> Reporte
    # transaction.atomic; ComentarioObligatorio o TransicionNoPermitida
```

### Paso 6 · Pantallas del vecino
- `/reportar/` (HU-01, Mateo): formulario con errores por campo; al guardar, redirige a la página del código.
- Página del código con botón para copiarlo (HU-03, David).
- `/consulta/` (HU-04, David): estado, prioridad e historial, sin contacto; «No encontramos un reporte con ese código».
- `/reportes/` (HU-07, David): listado público con filtros por calle y categoría, total por calle y «Sin resultados».

### Paso 7 · Pantallas del gestor
- Inicio y cierre de sesión con `django.contrib.auth`; sesión de 30 min que se renueva en cada petición (HU-08, RF-18, David).
- `/panel/`: bandeja por prioridad y antigüedad con filtro por estado; detalle con contacto visible solo aquí; botones de las transiciones permitidas y comentario obligatorio (HU-10 y HU-11, Mateo).
- Las vistas del panel y la API de gestores exigen sesión.
- Los gestores de ejemplo no tienen contraseña: para la demostración se crea uno con `createsuperuser`.

### Paso 8 · Pruebas del prototipo (David)

| Conjunto | Qué comprueba |
|---|---|
| Dominio | RN1, RN2 y RN4 sin base de datos |
| Servicios | Criterios de HU-01, 03, 04, 10 y 11, incluidos los de rechazo |
| Vistas | 200, 302 al panel sin sesión, 404 y errores del formulario |
| Privacidad (RNF3) | Ninguna vista pública muestra el nombre ni el teléfono de contacto |
| Flujo completo | Reportar → iniciar sesión → aprobar → aparece en el listado → consultar el código |
| Manual | `docs/proceso/GUION_DEMO_PROTOTIPO.md` para la docente y la directiva |

### Paso 9 · Cierre (Mateo)
- README: módulos, rutas y estado del hito.
- Verificación desde un clon limpio.
- Etiqueta anotada `v0.2.0` sobre `main`.

## 6. Criterio de terminado del prototipo

- El flujo completo de la sección 1 funciona en `runserver` con los datos de ejemplo.
- La CI está en verde y la cobertura es de al menos 70 %.
- Todas las vistas públicas pasan la prueba de privacidad.
- Cada paso se fusionó por PR revisado por el otro integrante.
