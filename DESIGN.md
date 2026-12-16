---
name: Mi Barrio Reporta
description: Reportes vecinales del Barrio Cuendina con el lenguaje de una señal vial de prevención.
colors:
  senal: "#ffc20e"
  senal-osc: "#e5ab00"
  tinta: "#111111"
  tinta-hover: "#2b2b2b"
  papel: "#ffffff"
  fondo: "#f6f4ee"
  linea: "#111111"
  suave: "#4a4a44"
  peligro: "#c8102e"
  papel-oscuro: "#1b1b19"
  fondo-oscuro: "#0f0f0e"
  linea-oscura: "#f2efe6"
  suave-oscuro: "#c9c5b8"
  peligro-oscuro: "#ff6b6b"
typography:
  display:
    fontFamily: "Overpass, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "clamp(2.25rem, 4vw, 3.5rem)"
    fontWeight: 800
    lineHeight: 1.02
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "clamp(2rem, 5vw, 3rem)"
    fontWeight: 800
    lineHeight: 1.05
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "1.375rem"
    fontWeight: 800
    letterSpacing: "-0.01em"
  lead:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 600
  body:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 800
  small:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 800
  codigo:
    fontFamily: "Overpass, sans-serif"
    fontSize: "clamp(2.25rem, 9vw, 3.5rem)"
    fontWeight: 800
    lineHeight: 1.1
    letterSpacing: "0.14em"
    fontFeature: "tnum"
rounded:
  radio: "6px"
  medidor: "3px"
  senal: "5px"
  panel-interno: "8px"
  rombo-grande: "10px"
  panel: "12px"
spacing:
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "24px"
  xl: "32px"
  bloque: "40px"
  2xl: "48px"
  3xl: "64px"
components:
  button-primary:
    backgroundColor: "{colors.tinta}"
    textColor: "{colors.senal}"
    rounded: "{rounded.radio}"
    typography: "{typography.label}"
    height: "48px"
  button-primary-hover:
    backgroundColor: "{colors.tinta-hover}"
    textColor: "{colors.senal}"
  button-accion:
    backgroundColor: "{colors.tinta}"
    textColor: "{colors.senal}"
    rounded: "{rounded.radio}"
    typography: "{typography.lead}"
    height: "60px"
    width: "100%"
  button-secundario:
    backgroundColor: "transparent"
    textColor: "{colors.linea}"
    rounded: "{rounded.radio}"
    height: "48px"
  button-secundario-hover:
    backgroundColor: "{colors.linea}"
    textColor: "{colors.papel}"
  input:
    backgroundColor: "{colors.papel}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.radio}"
    typography: "{typography.body}"
    height: "48px"
  categoria-tile:
    backgroundColor: "transparent"
    textColor: "{colors.linea}"
    rounded: "{rounded.radio}"
    padding: "16px 8px"
    height: "112px"
  categoria-tile-checked:
    backgroundColor: "{colors.tinta}"
    textColor: "{colors.senal}"
  senal-rombo:
    backgroundColor: "{colors.senal}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.senal}"
    size: "56px"
  panel-codigo:
    backgroundColor: "{colors.senal}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.panel}"
    padding: "8px"
  resumen-errores:
    textColor: "{colors.tinta}"
    rounded: "{rounded.radio}"
    padding: "16px 24px"
  barra:
    backgroundColor: "{colors.tinta}"
    textColor: "{colors.papel}"
    height: "64px"
---

# Design System: Mi Barrio Reporta

## Overview

**Creative North Star: "Señal de prevención"**

Reportar un riesgo del barrio se siente como levantar una señal vial preventiva: alto contraste, inmediato y legible a distancia. El amarillo reflectivo ocupa regiones enteras (el panel de aviso, el panel del código), la tinta negra dibuja bordes gruesos y letras pesadas, y el trabajo de verdad ocurre sobre paneles de papel blanco. La tipografía es Overpass, de linaje de letrero de carretera, y casi todo lo que se puede leer como señal va en peso 800.

La firma es el rombo de prevención: cada categoría es un rombo amarillo con borde negro y un pictograma SVG de trazo único dentro. El rombo también aparece pequeño en la marca de la barra, grande en el panel de aviso y como viñeta de los errores. Una pantalla nueva que no tenga un rombo o un campo amarillo probablemente no pertenece a este mundo.

Se rechaza el formulario cívico blanco con botón azul: nada de azul Bootstrap, nada de tarjetas con sombra blanda, nada de grises tímidos para la acción principal.

**Key Characteristics:**
- Amarillo #ffc20e en superficies grandes, nunca como texto sobre blanco.
- Tinta negra de 3 px en bordes de botones, mosaicos y paneles; radio de 6 px.
- Overpass 800 para títulos, etiquetas, botones y señales; 400/600 para lectura.
- Plano: profundidad por contraste y bordes, sin sombras.
- Tema claro y oscuro por `data-bs-theme`, resuelto desde `prefers-color-scheme` en `templates/base.html`.

## Colors

Dos tintas de señal vial (amarillo y negro) sobre papel cálido, y un rojo reservado para errores.

### Primary
- **Amarillo de señal** (#ffc20e, `--senal`): campos enteros de aviso (`.aviso`, `.panel-codigo`), relleno del rombo, letra del botón principal en tema claro, selección de texto, halo del foco.
- **Amarillo oscuro** (#e5ab00, `--senal-osc`): hover del botón principal en tema oscuro y relleno del medidor cuando la descripción ya alcanza el mínimo.

### Neutral
- **Tinta** (#111111, `--tinta`): barra superior, botón principal, mosaico de categoría elegido, bordes de rombos, anillo de foco. `theme-color` del navegador.
- **Tinta hover** (#2b2b2b): hover del botón principal en tema claro.
- **Línea** (`--linea`, #111111 en claro, #f2efe6 en oscuro): bordes de campos, mosaicos y botón secundario; cambia con el tema mientras `--tinta` no.
- **Papel** (`--papel`, #ffffff en claro, #1b1b19 en oscuro): paneles de trabajo (`.hoja`, campos, `.card`).
- **Fondo** (`--fondo`, #f6f4ee en claro, #0f0f0e en oscuro): fondo del body.
- **Suave** (`--suave`, #4a4a44 en claro, #c9c5b8 en oscuro): ayudas, notas, placeholder, texto del medidor.

### Error
- **Peligro** (`--peligro`, #c8102e en claro, #ff6b6b en oscuro): borde de campos inválidos, recuadro `.resumen-errores`, texto `.error-campo`.

### Named Rules
**The Tinta Fija Rule.** Usa `--tinta` donde el elemento es parte de la señal (rombo, panel amarillo, botón principal en claro) y `--linea` donde es un borde de trabajo que debe invertirse en oscuro. Amarillo y tinta siempre viajan juntos: el amarillo lleva texto `--tinta` y la tinta lleva texto amarillo o blanco.

**The Inversión Oscura Rule.** En tema oscuro el botón principal y el mosaico elegido pasan a fondo amarillo con letra tinta; no se queda negro sobre negro.

## Typography

**Display / Body / Label:** Overpass (400, 600, 800 desde Google Fonts), con respaldo `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`. Una sola familia; la jerarquía sale del peso y del tamaño.

### Hierarchy
- **Display** (800, clamp(2.25rem, 4vw, 3.5rem), 1.02, -0.01em, máx. 12ch): titular del panel amarillo.
- **Headline** (800, clamp(2rem, 5vw, 3rem), 1.05): titular de páginas centradas como `.listo`.
- **Title** (800, 1.375rem, -0.01em): `legend` de cada bloque del formulario; `small` dentro a 1rem/600 en `--suave`.
- **Lead** (600, 1.25rem, máx. 28ch): línea de promesa; también el tamaño del `.btn-accion` en 800.
- **Body** (400, 1.0625rem, 1.55): texto corrido y valor de los campos.
- **Label** (800, 1.0625rem): `.form-label`, botones, nombres de categoría.
- **Small** (800, 0.9375rem): `.error-campo`, rótulo del panel del código; el texto del medidor usa el mismo tamaño en 400 con cifras tabulares.
- **Código** (800, clamp(2.25rem, 9vw, 3.5rem), 1.1, 0.14em, cifras tabulares, `overflow-wrap: anywhere`): solo el código de seguimiento.

## Layout

Retícula de 8 px (8, 16, 24, 32, 40, 48, 64), con 12 px como paso intermedio para separaciones internas (mosaicos, marca, medidor).

- **Barra:** contenido hasta 1280 px centrado, alto mínimo 64 px, padding lateral `max(16px, 4vw)`. En la página de reportar (`body:has(.reportar)`) la barra se suelta del ancho máximo para que la marca se alinee con el borde del panel amarillo.
- **Pantalla dividida (`.reportar`):** rejilla `5fr / 8fr` a toda altura (`100dvh - 64px`): panel amarillo con contenido sticky a la izquierda, `.hoja` blanca a la derecha con contenido hasta 760 px. Por debajo de 992 px pasa a una columna, el panel amarillo se vuelve franja, el rombo grande se oculta y los pasos se reparten en columnas de 200 px mínimo.
- **Página centrada (`.listo`):** hasta 640 px, centrada, dentro del `container` de Bootstrap.
- **Bloques de formulario:** `fieldset.bloque` sin borde, separados 40 px; campos en `row g-3` con `col-md-6` cuando van de a dos.
- **Mosaicos:** `repeat(auto-fit, minmax(min(152px, 100%), 1fr))`, separación 12 px.

## Elevation & Depth

Sin sombras. La profundidad sale del contraste entre fondo, papel y amarillo y de los bordes negros gruesos. `.card` de Bootstrap se fuerza a `box-shadow: none`.

**Shadow Vocabulary**
- `0 0 0 7px var(--senal)`: halo amarillo del foco visible, junto con `outline: 3px solid var(--tinta)` y `outline-offset: 2px`. Es el único `box-shadow` del sistema y no da elevación.

**The Señal Plana Rule.** Si algo necesita destacarse, gana borde de 3 px o fondo amarillo; nunca una sombra.

## Shapes

- **Radio base** de 6 px (`--radio`) para botones, campos, mosaicos, recuadro de errores y tarjetas.
- **Borde base** de 3 px (`--borde`) para botones, mosaicos, rombos y recuadros; los campos de texto usan 2 px y suben a 3 px cuando son inválidos.
- **Rombo:** un cuadrado rotado 45 grados con el contenido contrarrotado. Pequeño en la marca (16 px, sin borde), mediano en las categorías (56 px, borde 3 px, radio 5 px), grande en el aviso (112 px, borde 6 px, radio 10 px, contorno amarillo de 4 px que lo separa del panel). También es la viñeta de 10 px de `.error-campo`.
- **Panel de señal informativa:** marco amarillo de 12 px de radio con 8 px de padding y un recuadro interno con borde tinta de 4 px y radio 8 px, como una placa vial.
- **Pictogramas:** SVG 24×24 de trazo único de 2 px, puntas y uniones redondeadas, `currentColor`, definidos en `templates/_pictograma.html` (bache, luminaria, basura, fuga, aviso relleno y un signo de exclamación de respaldo).

## Components

### Botones
Un solo sistema, todos con `.btn`: alto mínimo 48 px, peso 800, radio 6 px.
- **Principal (`.btn-primary`)**: fondo tinta, letra amarilla, borde 3 px tinta; hover #2b2b2b. En oscuro: fondo amarillo, letra tinta, hover `--senal-osc`.
- **Acción (`.btn-accion`)**: igual que el principal, a todo el ancho, 60 px de alto, 1.25rem. Una por pantalla, al final del formulario.
- **Secundario (`.btn-secundario`)**: transparente, borde 3 px `--linea`, letra `--linea`; hover rellena con `--linea` y letra `--papel`.
- **Barra (`.btn-barra`)**: contorno blanco de 2 px sobre la barra negra; hover blanco con letra tinta.
- **Presión:** `scale(0.97)` en `:active`, 160 ms con `--ease-out`; colores en 150 ms `ease`.
- **Foco:** anillo tinta de 3 px con halo amarillo de 7 px (regla global de `:focus-visible`).

### Campos (`templates/_campo.html`)
Se incluyen con `{% include "_campo.html" with campo=form.x %}`: etiqueta en 800, "(opcional)" en peso normal y `text-body-secondary` cuando no es obligatorio, el control, los errores y la ayuda (`id="<auto_id>_helptext"`, para que el `aria-describedby` de Django la encuentre).
- **Control:** alto mínimo 48 px, 1.0625rem, fondo `--papel`, borde 2 px `--linea`, radio 6 px. El foco conserva el borde y usa el anillo global.
- **Inválido:** `aria-invalid="true"` sube el borde a 3 px `--peligro`.
- **Error (`.error-campo`):** texto `--peligro` 0.9375rem/800 con viñeta de rombo de 10 px, 8 px bajo el control.
- **Ayuda (`.form-text`) y placeholder:** `--suave`.

### Resumen de errores (`.resumen-errores`)
Recuadro con borde 3 px `--peligro`, radio 6 px, padding 16 px 24 px, 32 px antes del formulario. Primera línea en `<strong>` 800 ("No pudimos guardar tu reporte."), luego la instrucción. Lleva `role="alert"`, `tabindex="-1"` y recibe el foco al cargar.

### Mosaicos de categoría (firma)
Radio oculto más `label` de 112 px de alto mínimo, borde 3 px `--linea`, radio 6 px, columna centrada con el rombo `.senal` de 56 px y el nombre en 800.
- **Hover** (solo `hover: hover` y `pointer: fine`): fondo `color-mix(in srgb, var(--senal) 22%, var(--papel))`.
- **Elegido:** fondo tinta, letra amarilla; en oscuro fondo amarillo, letra tinta.
- **Foco:** el anillo global se aplica al `label` vía `input:focus-visible + label`.
- **Presión:** `scale(0.97)` 160 ms `--ease-out`.
- **Error:** el contenedor `role="radiogroup"` con `aria-invalid="true"` pinta todos los bordes en `--peligro`.

### Medidor de capacidad (`.medidor`)
Para textos con mínimo y máximo. Pista sin borde de 6 px de alto, color `--linea` al 18 %, radio 3 px; relleno `--linea` que crece con `scaleX` (150 ms `--ease-out`) y pasa a `--senal-osc` con `data-estado="ok"`. A la derecha, el conteo en `--suave` 0.9375rem con cifras tabulares, `aria-live="polite"` y singular/plural correcto ("Falta 1 carácter", "Faltan 7 caracteres", "120 de 500 caracteres"). El texto es también la ayuda del campo.

### Panel del código (`.panel-codigo`)
Placa amarilla con recuadro interno de tinta. Rótulo en 0.9375rem/800, código en el estilo **Código**. Se usa para cualquier identificador que el vecino deba guardar o copiar.

### Panel de aviso (`.aviso`)
Región amarilla de la pantalla dividida: titular Display, línea Lead, pasos numerados (contador dentro de un cuadro de 40 px con borde 3 px tinta y radio 6 px) y el rombo grande con el pictograma "aviso". El contenido es sticky a 32 px en escritorio.

### Barra superior (`.barra`)
Fondo tinta, marca en amarillo 800 1.25rem con rombo de 16 px, enlaces blancos 600 de 44 px de alto mínimo con subrayado inferior de 3 px que se vuelve amarillo al pasar el puntero fino. Enlace "Saltar al contenido" (`.saltar`) amarillo, visible al recibir foco.

### Tarjetas (`.card`)
Para pantallas de trabajo como el login: borde 3 px `--linea`, radio 6 px, fondo `--papel`, sin sombra.

## Do's and Don'ts

### Do:
- **Do** usar `--senal` (#ffc20e) en regiones enteras con texto `--tinta` encima.
- **Do** dar a cada botón, mosaico y recuadro el borde de 3 px y el radio de 6 px del sistema.
- **Do** incluir los campos con `templates/_campo.html` para que etiqueta, ayuda, error y `aria-describedby` queden conectados.
- **Do** dibujar pictogramas nuevos en `templates/_pictograma.html` con SVG 24×24, trazo de 2 px, puntas redondeadas y `currentColor`, y presentarlos dentro de un rombo.
- **Do** poner el efecto de presión `scale(0.97)` en 160 ms con `cubic-bezier(0.23, 1, 0.32, 1)` en todo lo que se pulsa.
- **Do** limitar los hovers a `@media (hover: hover) and (pointer: fine)`.
- **Do** respetar `prefers-reduced-motion`: transiciones a 0 ms y sin escala al presionar.
- **Do** definir cada color nuevo para los dos temas en los bloques `[data-bs-theme]` de `static/css/barrio.css`.
- **Do** mantener objetivos táctiles de al menos 44 px (48 px en botones y campos).

### Don't:
- **Don't** usar el azul de Bootstrap ni dejar un `.btn-primary` con sus colores por defecto.
- **Don't** agregar sombras blandas a tarjetas, paneles o botones; el único `box-shadow` es el halo del foco.
- **Don't** escribir texto amarillo sobre papel blanco; el amarillo va sobre tinta o como fondo.
- **Don't** usar `--peligro` para algo que no sea un error.
- **Don't** traer otra familia tipográfica ni pesos fuera de 400, 600 y 800.
- **Don't** usar íconos de fuente o emoji en lugar de pictogramas SVG.
