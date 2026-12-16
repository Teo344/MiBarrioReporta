# Guion de demostración del prototipo v0.2.0

**Proyecto:** Mi Barrio Reporta · Barrio Cuendina (Amaguaña)
**Para:** la docente y la directiva del barrio
**Duración:** unos 15 minutos

El guion sigue el recorrido de un reporte: un vecino avisa de un problema, la directiva lo revisa y lo atiende, y el barrio ve el avance. Cada paso indica qué historia de usuario muestra y qué debe verse en pantalla.

## Antes de empezar (5 minutos, sin público)

Con el repositorio clonado y Python 3.13:

```bash
python -m venv .venv
.venv\Scripts\activate                 # Windows (Linux o macOS: source .venv/bin/activate)
pip install -r requirements-dev.txt
python manage.py migrate
python manage.py cargar_datos_ejemplo   # calles, categorías y gestores de ejemplo
python manage.py createsuperuser        # correo, nombre y contraseña del gestor de la demo
python manage.py runserver
```

- Ten abiertas dos ventanas del navegador: una normal (vecino) y una privada (directiva), para no mezclar sesiones.
- Ten a mano el correo y la contraseña del gestor que creaste. No los muestres en pantalla.
- Opcional: corre `pytest` antes y deja visible el resultado (todas las pruebas en verde, cobertura de al menos 70 %).

## 1. El vecino reporta un problema (HU-01, HU-03)

Ventana del vecino: http://localhost:8000/reportar/

1. Pulsa **Enviar reporte** con el formulario vacío.
   - **Debe verse:** un resumen arriba («No pudimos guardar tu reporte…») y el error debajo de cada campo obligatorio. No se guarda nada.
2. Llena el formulario: categoría **Bache**, calle **Calle de ejemplo 1**, referencia «Frente a la tienda», una descripción de al menos 20 caracteres y, como contacto, un nombre y un teléfono inventados.
   - **Debe verse:** el medidor de caracteres avisa cuántos faltan hasta llegar a 20.
3. Pulsa **Enviar reporte**.
   - **Debe verse:** «Listo, la directiva ya tiene tu reporte» y un código de 8 caracteres.
4. Pulsa **Copiar código** y pégalo en un bloc de notas: lo vas a usar en el paso 4.

Qué contar: no hace falta crear una cuenta, y el teléfono es opcional y solo lo ve la directiva.

## 2. El reporte todavía no es público (RN1)

Ventana del vecino: http://localhost:8000/reportes/

- **Debe verse:** el reporte recién enviado no aparece. Hasta que la directiva lo apruebe, solo existe en la bandeja.

## 3. La directiva revisa y aprueba (HU-08, HU-10)

Ventana privada: http://localhost:8000/panel/

1. Como no hay sesión, el sistema lleva al inicio de sesión. Entra con el gestor de la demo.
2. **Debe verse:** la bandeja con los reportes **Pendientes**, primero los urgentes y, dentro de cada prioridad, los más antiguos.
3. Abre el reporte por su código.
   - **Debe verse:** los datos, el nombre y el teléfono de contacto (solo aquí) y los botones **Pasar a Aprobado** y **Pasar a Rechazado**.
4. Pulsa **Pasar a Aprobado** sin escribir nada.
   - **Debe verse:** «Escribe un comentario para cambiar el estado.» El estado no cambia.
5. Escribe «Verificado en sitio» y pulsa **Pasar a Aprobado**.
   - **Debe verse:** el mensaje «El reporte … pasó a Aprobado», el historial con la fecha, el gestor y el comentario, y los botones nuevos: **Derivado** y **En proceso**.

## 4. El barrio ve el reporte y el vecino consulta su avance (HU-07, HU-04)

Ventana del vecino:

1. http://localhost:8000/reportes/
   - **Debe verse:** el reporte aprobado, sin nombre ni teléfono, y el total de reportes por calle.
   - Filtra por otra calle. **Debe verse:** «Sin resultados». Pulsa **Quitar filtros**.
2. http://localhost:8000/consulta/: pega el código, aunque sea en minúsculas, y pulsa **Consultar**.
   - **Debe verse:** el estado **Aprobado**, la prioridad y el historial con el comentario «Verificado en sitio». No aparece el nombre del gestor ni el contacto.
   - Prueba con un código inventado. **Debe verse:** «No encontramos un reporte con ese código».

## 5. La directiva actualiza el avance (HU-11, RN4)

Ventana privada, en el mismo reporte:

1. Pulsa **Pasar a En proceso** con un comentario. Luego **Pasar a Resuelto** con el comentario «Bache tapado».
2. En la ventana del vecino, consulta otra vez el código.
   - **Debe verse:** **Resuelto** y el comentario «Bache tapado».
3. Qué contar: desde **Aprobado** no se puede saltar directo a **Resuelto**. El panel solo ofrece los cambios permitidos, y si alguien los fuerza, el sistema responde «Transiciones permitidas: Derivado, En proceso». Una prueba automática lo comprueba (`gestores/tests/test_panel_reportes.py`).

## 6. Cierre (2 minutos)

- Cierra la sesión del gestor. Volver a `/panel/` debe llevar otra vez al inicio de sesión.
- Resume lo visto: HU-01, 03, 04, 07, 08, 10 y 11, más las reglas RN1 (solo se publica lo aprobado), RN4 (transiciones permitidas) y RNF3 (el contacto nunca es público).
- Lo que queda para v1.0: fotos (HU-02), reportes parecidos (HU-05), apoyos (HU-06), duplicados (HU-12), pantallas de catálogos (HU-13), avisos (HU-15) y mapa (HU-16).

## Métricas de las pruebas

Datos de `main` al 15/12/2026, después de fusionar el paso 8 (#68). Se obtienen con `pytest --cov`.

### Qué tipos de prueba tenemos

| Tipo | Qué comprueba | Archivos | Pruebas |
|---|---|---|---|
| Unitarias de dominio | RN1, RN2 y RN4 como funciones puras, sin base de datos | `reportes/tests/test_dominio.py` | 59 |
| Modelos y validaciones | Campos obligatorios, límites (descripción de 20 a 500), nombres únicos, códigos sin repetir y salida de la API sin datos internos | `test_catalogos.py`, `test_modelo.py`, `test_modelos.py`, `test_serializers.py` | 60 |
| Servicios | Reglas de negocio con base de datos: crear reportes, cambiar estado con historial, correo único y no dar de baja al último gestor (RN5) | `test_servicio.py`, `test_servicios.py` | 34 |
| Integración HTTP | Cada criterio de aceptación por pantalla o por API: códigos 200, 302, 400, 404 y 409, mensajes de error y sesión | `test_api.py`, `test_humo.py`, `test_login.py`, `test_panel_reportes.py`, `test_vista_reportar.py`, `test_codigo_seguimiento.py`, `test_consulta.py`, `test_listado.py` | 78 |
| Extremo a extremo y privacidad | El flujo completo de la demo y que ninguna vista pública muestre el contacto (RNF3) | `reportes/tests/test_prototipo.py` | 2 |
| **Total** | | | **233** |

### Qué medimos

| Métrica | Valor | Meta | Cómo se mide |
|---|---|---|---|
| Pruebas aprobadas | 233 de 233 | 100 % | `pytest` |
| Cobertura de líneas | 98 % (575 líneas, 12 sin cubrir) | Al menos 70 % (RNF7) | `pytest --cov` |
| Tiempo de la suite | Unos 2 segundos | Menos de 1 minuto, para correrla en cada cambio | Salida de `pytest` |
| Integración continua | Verde en cada PR | Ningún PR se fusiona en rojo | Pestaña **Actions** de GitHub (cada ejecución tarda unos 25 segundos) |
| Criterios de aceptación con prueba | Todos los de HU-01, 03, 04, 07, 08, 10 y 11 | Todos | Tabla de trazabilidad |

### Trazabilidad: de la historia a la prueba

| Historia o regla | Dónde se prueba |
|---|---|
| HU-01 Reportar sin cuenta | `reportes/tests/test_vista_reportar.py` |
| HU-03 Código de seguimiento | `test_codigo_seguimiento.py` y, para los 1000 códigos sin repetir, `test_modelos.py` |
| HU-04 Consultar por código | `reportes/tests/test_consulta.py` |
| HU-07 Reportes del barrio | `reportes/tests/test_listado.py` |
| HU-08 Iniciar sesión | `gestores/tests/test_login.py` |
| HU-10 y HU-11 Bandeja y avance | `gestores/tests/test_panel_reportes.py` |
| CU09 Administrar gestores (API) | `gestores/tests/test_api.py`, `test_servicio.py` y `test_serializers.py` |
| RN1, RN2 y RN4 | `reportes/tests/test_dominio.py` |
| RNF3 Privacidad del contacto | `reportes/tests/test_prototipo.py` |
| RNF7 Cobertura mínima | Paso de la CI que falla con menos de 70 % |

### Cómo mostrarlo en vivo (2 minutos)

1. `pytest` en la terminal: deben salir las 233 en verde.
2. `pytest -v reportes/tests/test_consulta.py`: cada línea es un criterio con nombre legible, por ejemplo `test_rechazo_codigo_inexistente_muestra_el_mensaje_y_ningun_otro_dato`.
3. `pytest --cov`: la cobertura total y las pocas líneas sin cubrir.
4. En GitHub, pestaña **Actions**: el historial de ejecuciones en verde, una por cada PR.

Qué contar: las pruebas de dominio dan seguridad sobre las reglas sin depender de la base de datos; las de integración prueban lo que ve el usuario, y la CI impide fusionar algo que rompa una regla o baje la cobertura.

## Si algo falla

| Síntoma | Qué hacer |
|---|---|
| El formulario no muestra calles ni categorías | Falta `python manage.py cargar_datos_ejemplo`. |
| No se puede iniciar sesión | Los gestores de ejemplo no tienen contraseña: usa el que creaste con `createsuperuser`. |
| «Copiar código» dice que el navegador no dejó copiar | Es normal sin HTTPS en algunos navegadores: el código queda seleccionado; cópialo con Ctrl + C. |
| La sesión del panel se cerró sola | Dura 30 minutos sin actividad (RF-18): vuelve a iniciar sesión. |
