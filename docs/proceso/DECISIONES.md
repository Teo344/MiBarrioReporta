# Hoja de decisiones · Tarea 3, Avance 1

**Proyecto:** Mi Barrio Reporta · NRC 36848 · Grupo 6
**Integrantes:** Mateo Criollo, David Cepeda
**Fuentes:** Tarea 2 (requisitos y reglas de negocio), Tarea 3 (casos de uso CU01–CU13) y borrador de arquitectura.

Esta hoja se llenó entre los dos integrantes antes de escribir código. Cualquier cambio entra por un PR revisado.

## 1. Decisiones del avance

| Decisión | Mi Barrio Reporta |
|---|---|
| Problema y usuario principal | Los vecinos del barrio Cuendina (Amaguaña) reportan problemas urbanos sin crear una cuenta, y la directiva del barrio (los gestores) los revisa y gestiona hasta su solución. En este avance el usuario es el **gestor**. |
| Tecnología | Python 3.13 · Django 5.2 LTS · Django REST Framework · drf-spectacular (Swagger UI). Se usa el **Anexo F** del taller en lugar de Java y Spring Boot. |
| Proyecto y app (equivale al paquete base) | Proyecto Django `config`, app `gestores` |
| Entidad principal de este avance | `Gestor` |
| Tipo de modelo | Usuario personalizado de Django (`AUTH_USER_MODEL = "gestores.Gestor"`), basado en `AbstractBaseUser` y `PermissionsMixin`, con `correo` como nombre de usuario (`USERNAME_FIELD`). Se define antes de la primera migración, porque Django no permite cambiar el modelo de usuario después. |
| Atributos y tipo | `nombre` (texto, máx. 100) · `correo` (email, único) · `password` (texto, guardada con hash) · `activo` (booleano, por defecto `True`) · `fecha_registro` (fecha y hora, automática) |
| Atributo único o estado | `correo` único · estado con el campo `activo`: `True` (activo) o `False` (inactivo) |
| Validaciones de entrada | `nombre` obligatorio, máx. 100 caracteres · `correo` obligatorio y con formato válido · `password` obligatoria al crear y validada con los validadores de contraseña de Django (mínimo 8 caracteres, no común, no solo números) |
| Reglas de negocio | (1) El correo no se repite entre gestores (CU09, flujo 4a). (2) No se puede desactivar al último gestor activo (**RN5**, CU09, flujo 3b). Las dos responden **409**. |
| Casos de uso que cubre | CU09 Administrar gestores (HU-14, RF-15) |
| Endpoints | `/api/gestores`: `GET`, `GET /{id}`, `POST`, `PUT /{id}`, `PATCH /{id}/baja` |
| Contraseña en la API | Solo de entrada: se recibe al crear, se guarda con hash (RNF3) y **nunca** se devuelve en ninguna respuesta. |
| Baja | Lógica: `activo` pasa a `False`, el gestor ya no puede iniciar sesión y conserva su historial (CU09, flujo 3a). No se borra el registro. |
| Datos de ejemplo (3 registros) | Gestores ficticios de la directiva, todos activos: Presidencia, Secretaría y Vocalía (correos con dominio `example.com`). Se crean **sin contraseña utilizable** (`set_unusable_password`), para no escribir contraseñas en el repositorio. |
| Operación central (entrega final) | Reportar un problema y moderarlo (CU01 Reportar problema y CU05 Moderar reportes pendientes) |

## 2. Por qué `Gestor` y no otra entidad

- `Reporte` es la entidad de la operación central, que cruza entidades (calle, categoría, apoyos, historial) y se construye en la entrega final con pruebas primero.
- `Calle` y `Categoría` (CU08) tienen pocos atributos, y su regla natural («no se desactiva si tiene reportes activos») depende de `Reporte`, que todavía no existe.
- `Gestor` tiene una regla de negocio propia que no depende de otras entidades (RN5) y un atributo único, así que permite mostrar los cuatro códigos que pide el taller: 201, 400, 404 y 409.

**Por qué usuario personalizado.** CU09 registra la contraseña inicial del gestor y CU10 (HU-08) usa esa misma cuenta para iniciar sesión. Si `Gestor` fuera un modelo aparte, habría que duplicar los datos en el usuario de Django o migrarlo más tarde, y Django no permite cambiar `AUTH_USER_MODEL` después de la primera migración. Por eso el esqueleto (PR #30) pide no ejecutar `migrate` hasta que llegue el modelo (#36). Propuesta de David Cepeda en el PR #30, aceptada por el equipo.

## 3. Fuera de este avance

- **Inicio y cierre de sesión.** La cuenta ya guarda la contraseña con hash, pero la autenticación es CU10 (HU-08, RF-09, RF-18) y se construye en el sprint 4.
- **Permisos.** En este avance los endpoints no exigen sesión, para poder probarlos en Swagger UI. En el producto, solo un gestor autenticado administra gestores (CU09, precondición).

## 4. Reparto de roles del taller (grupo de 2 integrantes)

| Integrante | Roles del taller | Lidera | Revisa los PR de |
|---|---|---|---|
| Mateo Criollo | Integrante 1 · Entornos e integración + Integrante 3 · API | Parte 1 y Parte 3 | David |
| David Cepeda | Integrante 2 · Construcción | Parte 2 | Mateo |

El detalle de tareas, ramas y dependencias está en [CONTEXTO_TALLER2.md](CONTEXTO_TALLER2.md).
