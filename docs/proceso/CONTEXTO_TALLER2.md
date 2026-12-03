# Contexto del Taller grupal 2 (Tarea 3 · Avance 1) · Mi Barrio Reporta

> **Para quién es este archivo:** para David y para el asistente de IA que use. Resume qué pide el taller, en qué estado está el repositorio, qué decisiones ya se tomaron (o se proponen) y cómo se divide el trabajo entre los dos integrantes.
>
> **Instrucciones para el asistente de IA:** lee este archivo completo antes de proponer código o tareas. Respeta las decisiones marcadas como **acordadas**; las marcadas como **propuesta** se pueden discutir, pero no las cambies sin avisar. El enunciado original está en `Taller grupal- segundo parcial-entornos-maven-crud.docx` (raíz del repo, no versionado). Las convenciones del equipo están en `CONTRIBUTING.md` y `docs/proceso/PROCESO.md`.

---

## 1. Qué pide el taller

Nombre: **«Avance 1: del entorno al primer módulo funcionando»**. Grupal, se entrega en el aula virtual: **enlace al repositorio** + **informe PDF** (máx. 6 páginas, nombre `T3_Avance1_Grupo6_MiBarrioReporta.pdf`). Se evalúa **lo que esté en `main`** a la hora de entrega.

| Parte | Qué se hace | Qué se presenta |
|---|---|---|
| 1. Entornos y Git en el IDE | Configurar el IDE de cada integrante, documentar 4 entornos, practicar PR y resolver un conflicto desde el IDE | `docs/proceso/ENTORNOS.md` en `main` + captura del conflicto resuelto + captura de la protección de `main` |
| 2. Esqueleto y perfiles | Proyecto que compila, con capas, configuración dev/test/prod y dependencias explicadas | Proyecto en `main` que pasa la verificación desde un clon limpio, README, respuestas sobre dependencias |
| 3. Primer módulo CRUD | CRUD en capas de la entidad principal, con validaciones, una regla de negocio, manejo de errores y datos de ejemplo | Módulo funcionando en Swagger UI + tabla de respuestas esperadas con evidencias |
| Proceso | Ramas y PR, nada directo a `main` | Mínimo **3 PR revisados** por alguien distinto del autor, **commits de todos los integrantes** |

Además, **antes de escribir código** se llena la hoja de decisiones en `docs/proceso/DECISIONES.md`.

---

## 2. Adaptaciones a nuestro proyecto (importante)

### 2.1 Somos Django, no Spring Boot

El enunciado está escrito para Java/Spring Boot/Maven, pero el **Anexo F** permite otra tecnología con **los mismos entregables y la misma rúbrica**. Nuestro stack (ya fijado en el README y en el borrador de arquitectura) es **Python 3.13 · Django 5.2 LTS · PostgreSQL 17 · Docker Compose · GitHub Actions**.

Equivalencias que usaremos (**acordado**, salvo que la docente diga otra cosa):

| En el enunciado | En Mi Barrio Reporta |
|---|---|
| `pom.xml`, Maven Wrapper | `requirements.txt` y `requirements-dev.txt` (versiones fijadas) |
| `./mvnw clean verify` | `pip install -r requirements-dev.txt && python manage.py check && pytest` |
| `./mvnw spring-boot:run` | `python manage.py migrate && python manage.py runserver` |
| `./mvnw dependency:tree` | `pipdeptree` |
| Alcances compile / runtime / test | `requirements.txt` (ejecutar) / `requirements-dev.txt` (pruebas y herramientas) |
| Perfiles dev / test / prod | `config/settings/base.py`, `dev.py`, `test.py`, `prod.py` elegidos con `DJANGO_SETTINGS_MODULE` |
| H2 en memoria | SQLite en dev y test; PostgreSQL en preprod y prod |
| Consola H2 | Django admin (`/admin/`) |
| Swagger UI (springdoc) | Django REST Framework + `drf-spectacular` en `/api/docs/` |
| `@Entity` | `models.py` |
| `JpaRepository` | `repositories.py` (funciones que encapsulan el ORM) |
| DTO (records) | `serializers.py` (entrada con validaciones, salida sin datos sensibles) |
| `@Service` + `@Transactional` | `services.py` con `transaction.atomic` |
| `@RestController` | `views.py` (APIView/ViewSet sin reglas de negocio) |
| `@RestControllerAdvice` + `ProblemDetail` | `exceptions.py` + `EXCEPTION_HANDLER` propio de DRF que responde en formato RFC 7807 |
| `@Profile("dev")` con datos de ejemplo | comando `python manage.py cargar_datos_ejemplo` que solo corre con settings `dev` |

El README debe indicar que se usó el Anexo F y estas herramientas.

### 2.2 Somos 2 integrantes, el taller asume 3

El taller define 3 roles. Los repartimos así (**propuesta**, confirmar con la docente y explicarlo en el informe):

| Integrante | Roles del taller | Lidera |
|---|---|---|
| **Mateo Criollo** (Teo344) | Integrante 1 · Entornos e integración + Integrante 3 · API | Parte 1 y Parte 3 |
| **David Cepeda** (davidcepeda1) | Integrante 2 · Construcción | Parte 2 |

Regla: **nadie aprueba su propio PR**. Mateo revisa los PR de David y David revisa los de Mateo. Los dos programan y los dos tienen commits con su nombre.

### 2.3 Estado actual del repositorio

- Solo hay documentación (requisitos, casos de uso, arquitectura, proceso). **No hay código todavía**: las 3 partes se hacen desde cero.
- `.gitignore` ya está preparado para Python/Django (`.venv/`, `db.sqlite3`, `.env`, `.vscode/`, `.idea/`...).
- Convenciones (ver `CONTRIBUTING.md`): issue primero, rama `tipo/N-descripcion`, commits `tipo(ámbito): descripción (#N)`, PR con plantilla y `Closes #N`, **Squash and merge**.

---

## 3. Hoja de decisiones (propuesta para `DECISIONES.md`)

La entidad del avance **no** puede ser la operación central (esa es la entrega final). La operación central de nuestro proyecto es **reportar y moderar problemas** (`Reporte`), así que queda fuera.

**Entidad propuesta: `Gestor`** (CU09 Administrar gestores, HU-14). Motivo: tiene una regla de negocio real de nuestra Tarea 2, **RN5 «siempre existe al menos un gestor activo»**, y un atributo único (correo), lo que da dos casos 409 claros. `Calle` y `Categoría` (CU08) son alternativas, pero son demasiado simples y su regla depende de que existan reportes.

| Decisión | Mi Barrio Reporta (propuesta) |
|---|---|
| Problema y usuario principal | Vecinos del barrio Cuendina reportan problemas urbanos sin cuenta; la directiva (gestores) los gestiona |
| Proyecto / app | proyecto `config`, app `gestores` |
| Entidad principal del avance | `Gestor` |
| Tipo de modelo (**acordado**) | Usuario personalizado de Django: `AUTH_USER_MODEL = "gestores.Gestor"`, con `correo` como `USERNAME_FIELD` |
| Atributos (mín. 4) | `nombre` (texto), `correo` (email, único), `password` (con hash), `activo` (booleano), `fecha_registro` (fecha, automática) |
| Atributo único o estado | `correo` único; estado con `activo` (True / False) |
| Validaciones de entrada (mín. 2) | `nombre` obligatorio, máx. 100; `correo` obligatorio y con formato válido; `password` obligatoria al crear, con los validadores de Django |
| Regla de negocio | El correo no se repite; no se da de baja al último gestor activo (RN5) |
| Casos de uso que cubre | CU09 Administrar gestores |
| Endpoints | `/api/gestores`: GET, GET `/{id}`, POST, PUT `/{id}`, PATCH `/{id}/baja` |
| Datos de ejemplo (3) | 3 gestores ficticios de la directiva (presidente, secretario, vocal), todos activos y sin contraseña utilizable |
| Operación central (entrega final) | Reportar un problema y moderarlo (CU01, CU05) |

> Nota: la contraseña se recibe al crear, se guarda con hash y **nunca** sale en la respuesta. El inicio de sesión (CU10) no se implementa en este avance. Los datos de ejemplo se crean sin contraseña utilizable. No ejecutar `migrate` hasta que el modelo `Gestor` (#36) esté en `main`. La versión vigente de estas decisiones está en [DECISIONES.md](DECISIONES.md).

---

## 4. División del trabajo

### 4.1 Tabla de tareas

| # | Tarea | Responsable | Revisa | Rama sugerida | Depende de |
|---|---|---|---|---|---|
| T0 | Crear issues del taller en el tablero | Mateo | — | — | — |
| T1 | Proteger `main` (1 aprobación) + captura. **Ya estaba protegida**: solo falta la captura | Mateo | — | — | — |
| T2 | `docs/proceso/DECISIONES.md` (se llena **juntos**) | Mateo escribe, David completa | David | `docs/N-decisiones` | — |
| T3 | `docs/proceso/ENTORNOS.md`: resumen de 4 entornos y diferencias | Mateo | David | `docs/N-entornos` | T2 |
| T4 | `ENTORNOS.md`: requisitos locales y variables de entorno (sección propia, PR propio) | David | Mateo | `docs/N-entornos-variables` | T3 |
| T5 | Conflicto a propósito en el README + captura de 3 paneles | Los dos | — | 2 ramas cortas | T3 |
| T6 | Esqueleto Django: proyecto, app, requirements, settings dev/test/prod, DRF + drf-spectacular, test de humo | **David** | Mateo | `feature/N-esqueleto` | T3 |
| T7 | `pipdeptree` + respuestas de la Parte 2 (3 preguntas) | David | Mateo | (en el informe) | T6 |
| T8 | README con plantilla C.3 (cómo instalar, probar, ejecutar) | Mateo | David | `docs/N-readme` | T6 |
| T9 | Modelo `Gestor` + enum + migración, `repositories.py`, serializers de entrada y salida | **David** | Mateo | `feature/N-gestor-modelo` | T6 |
| T10 | `services.py` (reglas), `views.py`, `urls.py`, `exceptions.py` + handler ProblemDetail | **Mateo** | David | `feature/N-gestor-api` | T9 |
| T11 | Comando `cargar_datos_ejemplo` (solo dev) | Mateo | David | dentro de T10 o rama propia | T9 |
| T12 | Tabla de respuestas esperadas (escrita **antes** de probar) + tests con pytest de esos casos | **David** | Mateo | `test/N-gestor-casos` | T10 |
| T13 | Pruebas en Swagger UI + capturas 201, 400, 404, 409 | Mateo | David | — | T10, T11 |
| T14 | Verificación final desde un clon limpio (sección 9) | Los dos | — | — | todo |
| T15 | Informe PDF | Ver 4.3 | El otro | — | todo |

**Issues en GitHub:** T2 → #31 · T3 y T4 → #32 · T5 → #33 · T6 y T7 → #34 (PR #30) · T8 → #35 · T9 → #36 · T10 y T11 → #37 · T12 → #38 · T15 → #39. Las ramas usan ese número, por ejemplo `docs/31-decisiones` o `feature/36-gestor-modelo`.

### 4.2 Orden y paralelismo

```
Día 1: T0, T1, T2 (juntos) ──► T3 ──► T4, T5
Día 2: T6 (David)            ║  T8 en paralelo cuando T6 esté fusionado
Día 3: T9 (David)            ║  Mateo prepara T10 sobre la rama de T9
Día 4: T10, T11 (Mateo)      ║  David escribe la tabla de T12 mientras tanto
Día 5: T12, T13 ──► T14 ──► T15
```

Puntos de bloqueo: **T6 debe estar en `main` antes de empezar T9/T10**, y **T9 antes de T10**. Para evitar conflictos en `settings` y `urls.py`, solo una rama a la vez toca esos archivos.

### 4.3 Informe (reparto)

| Sección | Responsable |
|---|---|
| Portada y hoja de decisiones | Mateo |
| 1. Entornos (tabla, captura protección `main`, captura conflicto) | Mateo |
| 2. Esqueleto y dependencias (captura de pruebas en verde, Swagger, 3 respuestas) | David |
| 3. Módulo (entidad, regla, tabla de respuestas con evidencias, 2 respuestas) | David (tabla) + Mateo (capturas) |
| 4. Proceso (lista de PR: enlace, autor, revisor; qué hizo cada uno) | Mateo |
| 5. Reflexión (3 preguntas) | Los dos |
| 6. Dificultades | Los dos |

---

## 5. Detalle técnico por parte

### Parte 1 · `ENTORNOS.md` (plantilla del Anexo A, adaptada)

| Entorno | Configuración | Base de datos | Cómo se ejecuta | Responsable |
|---|---|---|---|---|
| Local | `config.settings.dev` | SQLite | `python manage.py runserver` | Cada integrante |
| Pruebas | `config.settings.test` | SQLite | `pytest` | David |
| Preproducción | `config.settings.prod` | PostgreSQL 17 (Docker Compose) | `docker compose up` (se crea en el sprint 6) | Mateo |
| Producción | `config.settings.prod` | PostgreSQL 17 | Pipeline (Unidad 2) | Mateo |

Variables (solo nombres): `DJANGO_SETTINGS_MODULE`, `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DB_URL` (o `DB_HOST`/`DB_NAME`), `DB_USER`, `DB_PASSWORD`.
Diferencia conocida: SQLite (local) y PostgreSQL (producción) tratan distinto mayúsculas, tipos y restricciones; se revisa en preproducción.

### Parte 2 · Estructura esperada

```
MiBarrioReporta/
├── manage.py
├── requirements.txt          # Django, djangorestframework, drf-spectacular, psycopg
├── requirements-dev.txt      # -r requirements.txt + pytest, pytest-django, pipdeptree
├── pytest.ini                # DJANGO_SETTINGS_MODULE = config.settings.test
├── config/
│   ├── settings/ base.py dev.py test.py prod.py
│   └── urls.py               # /api/, /api/schema/, /api/docs/, /admin/
└── gestores/
    ├── models.py  repositories.py  serializers.py
    ├── services.py  views.py  urls.py  exceptions.py
    ├── management/commands/cargar_datos_ejemplo.py
    └── tests/
```

Reglas: `prod.py` lee todo de variables de entorno (ninguna contraseña ni `SECRET_KEY` real escrita); `manage.py` usa `dev` por defecto.

Preguntas del informe (Parte 2): (1) fragmento de `pipdeptree` con una dependencia directa y una transitiva; (2) por qué separar lo de ejecución de lo de pruebas (equivalente a runtime/test) y qué pasaría si todo fuera compile; (3) fases de `mvn verify` (validate, compile, test, package, verify) y su equivalente en nuestro comando.

### Parte 3 · Módulo `Gestor`

- **Vista sin reglas de negocio**: valida con el serializer y delega al servicio. POST responde **201** con encabezado `Location: /api/gestores/{id}`.
- **Servicio**: crear, listar (filtro opcional por `activo`), obtener, actualizar, dar de baja (baja lógica: `activo = False`). Todo en `transaction.atomic`.
- **Excepciones propias**: `NoEncontradoError` → 404, `ReglaNegocioError` → 409, ambas en formato ProblemDetail (`type`, `title`, `status`, `detail`). Validación fallida → 400.
- **Sin números mágicos**: longitudes como constantes con nombre.

Tabla de respuestas esperadas (mínimo 8; se escribe **antes** de probar; si algo no coincide se corrige el código, no la tabla):

| Petición | Caso | Esperado | Obtenido |
|---|---|---|---|
| GET `/api/gestores` | Listar | 200, 3 gestores de ejemplo | |
| GET `/api/gestores/99` | Id inexistente | 404 ProblemDetail | |
| POST `/api/gestores` | Datos válidos | 201 + Location `/api/gestores/4` | |
| POST `/api/gestores` | Nombre vacío | 400 | |
| POST `/api/gestores` | Correo con formato inválido | 400 | |
| POST `/api/gestores` | Correo repetido | 409 | |
| PUT `/api/gestores/1` | Datos válidos | 200 | |
| PATCH `/api/gestores/1/baja` | Hay otros gestores activos | 200, `activo: false` | |
| PATCH `/api/gestores/{último}/baja` | Último gestor activo (RN5) | 409 | |

Preguntas del informe (Parte 3): ¿en qué capa está la regla de negocio y por qué no en la vista? ¿qué ventaja tiene devolver un serializer de salida en lugar del modelo?

---

## 6. Preguntas de reflexión (para el informe)

1. Un servidor de CI debe comprobar el proyecto en cada push: ¿qué comando ejecutaría y qué necesita encontrar en el repo?
2. ¿Qué cambiarían para ejecutar la API en producción con PostgreSQL sin tocar el código Python?
3. Dentro de un año otro equipo agrega un atributo a `Gestor`: ¿qué archivos toca, en qué orden y qué le ayuda a no romper nada?

---

## 7. Lista de verificación antes de entregar

- [ ] Clon limpio + `pip install -r requirements-dev.txt && python manage.py check && pytest` en verde
- [ ] `runserver` arranca y `/api/docs/` muestra los endpoints de gestores
- [ ] `DECISIONES.md` lleno con datos del proyecto
- [ ] `ENTORNOS.md` con 4 entornos y variables sin valores
- [ ] Settings dev, test y prod; ningún archivo con contraseñas reales
- [ ] `.venv/`, `db.sqlite3` y archivos del IDE fuera del repo
- [ ] Modelo, repositorio, serializers, servicio, vista y manejador de errores en sus archivos
- [ ] Al menos una regla de negocio en el servicio que responde 409
- [ ] Se obtienen 201, 400, 404 y 409 según la tabla
- [ ] Al menos 3 PR fusionados, cada uno aprobado por el otro integrante
- [ ] Los 2 integrantes tienen commits con su nombre
- [ ] README explica cómo instalar, probar y ejecutar (y menciona Anexo F)
- [ ] Informe con todas las secciones, máx. 6 páginas

---

## 8. Puntos pendientes de acordar

1. Confirmar con la docente: grupo de 2 integrantes y uso de Django (Anexo F).
2. Confirmar la entidad `Gestor` o cambiar a `Calle`/`Categoría`.
3. Fechas concretas de cada día del plan (sección 4.2) según la fecha de entrega.
