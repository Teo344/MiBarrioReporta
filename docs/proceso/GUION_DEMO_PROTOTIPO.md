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

## Si algo falla

| Síntoma | Qué hacer |
|---|---|
| El formulario no muestra calles ni categorías | Falta `python manage.py cargar_datos_ejemplo`. |
| No se puede iniciar sesión | Los gestores de ejemplo no tienen contraseña: usa el que creaste con `createsuperuser`. |
| «Copiar código» dice que el navegador no dejó copiar | Es normal sin HTTPS en algunos navegadores: el código queda seleccionado; cópialo con Ctrl + C. |
| La sesión del panel se cerró sola | Dura 30 minutos sin actividad (RF-18): vuelve a iniciar sesión. |
