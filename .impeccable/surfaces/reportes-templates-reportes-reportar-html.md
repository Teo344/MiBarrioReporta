---
version: 1
slug: "reportes-templates-reportes-reportar-html"
primary_target: "reportes/templates/reportes/reportar.html"
related_targets: ["templates/base.html","reportes/templates/reportes/creado.html","static/css/barrio.css"]
---

# Superficie: pantallas del vecino (reportar y código) y base compartida

- Alcance: templates/base.html, static/css/barrio.css, templates/_campo.html, reportes/templates/reportes/reportar.html y creado.html; gestores/templates/gestores/login.html hereda la base.
- Modo: operate. Audiencia: vecinos de Cuendina en celular desde casa o computador; tono cercano, tuteo.
- Tarea: reportar un riesgo sin cuenta en dos minutos y salir con un código de seguimiento.
- Restricciones: Django MTV + Bootstrap 5.3, controles estándar, sin fotos inventadas, RNF3 (contacto nunca público), pruebas existentes deben pasar.
- Elección del usuario: tarjeta «Señal de prevención» en la ronda de dirección (decision page, 2026-12-15).

## Direction contract

THESIS: Reportar un riesgo del barrio se siente como levantar una señal de prevención: alto contraste, inmediato y legible a distancia. Rechaza el formulario cívico blanco con botón azul de la categoría.

OWN-WORLD: Amarillo reflectivo #ffc20e en campos que ocupan regiones enteras, tinta negra #111 y paneles blancos de trabajo. Overpass (linaje de letra de carretera) en 800 para títulos y señales, 400/600 para texto. Bordes negros de 3 px y radio de 6 px. Firma: cada categoría es un rombo de prevención con su pictograma SVG de trazo único.

STORY: El vecino lee «¿Viste un riesgo en tu cuadra?», entiende que no necesita cuenta y que la directiva revisa, elige la señal del problema, dice dónde, describe con un medidor de capacidad, deja contacto opcional y envía. Recibe su código en un panel de señal y sabe que con él consulta el avance.

FIRST VIEWPORT: Barra negra con el nombre en amarillo y la navegación. Escritorio: panel amarillo a la izquierda (un tercio) con el titular grande, una línea de promesa, tres pasos y el rombo; a la derecha el formulario blanco que empieza con los cuatro rombos de categoría. Celular: el panel amarillo se vuelve una franja con el titular y el formulario sigue debajo. Acción principal: botón negro con letra amarilla al final del formulario.

FORM: Tarjeta elegida por el usuario: mi candidato 1 de la lista propia (señalética vial preventiva), presentado como IMPECCABLE’S PICK frente a la asignación 3. seed:3ab7c5ac8e04e7fb

FINISH: "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"
