# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
- **Vecinos del Barrio Cuendina (Amaguaña):** reportan problemas urbanos (baches, luminarias, basura, fugas) sin crear una cuenta. Lo hacen con calma, desde el celular en su casa o desde un computador. Después consultan el avance con un código de seguimiento.
- **Gestores (directiva del barrio):** inician sesión para aprobar o rechazar reportes con un comentario y llevarlos hasta Resuelto.
- **Evaluadora:** la docente del curso (product owner) revisa el prototipo en una demostración junto con la directiva.

## Product Purpose
Que la directiva se entere de los problemas del barrio sin que el vecino tenga que registrarse, y que el vecino pueda ver que su reporte se atiende. El éxito es el flujo completo: reportar → recibir el código → el gestor aprueba → aparece en el listado público → el vecino consulta el estado y el historial.

## Positioning
Es un canal del propio barrio, moderado por su directiva, no una plataforma municipal: un reporte solo se publica después de que un gestor lo revisa (RN1), y nadie necesita una cuenta para reportar.

## Operating Context
Pantallas generadas en el servidor (Django 5.2, plantillas MTV y Bootstrap 5.3). No hay API pública de reportes. La directiva mantiene las calles y categorías desde `/admin/`.

## Capabilities and Constraints
- Estados: Pendiente, Aprobado, Rechazado, Derivado, En proceso y Resuelto (RN4). Prioridad: Normal, Alta y Urgente (RN2).
- Fuera del alcance del prototipo v0.2.0: fotos, mapa, apoyos, avisos por correo o SMS, app móvil.
- Privacidad (RNF3): el nombre y el teléfono de contacto solo los ve la directiva; nunca aparecen en una vista pública.
- Los nombres reales de las calles se acuerdan con la directiva (#11); por ahora son de ejemplo.

## Brand Commitments
- Nombre: «Mi Barrio Reporta».
- Voz: cercana y comunitaria, tutea («Cuéntanos qué pasa en tu cuadra»). Español de Ecuador.
- No hay logo, colores ni fotos de la directiva todavía.

## Evidence on Hand
No hay fotos reales del barrio, ni logo, ni testimonios. No inventar fotos del barrio, testimonios ni cifras de uso.

## Product Principles
1. Reportar no pide nada que no haga falta: sin cuenta y con pocos campos.
2. El vecino siempre sabe qué pasa con su reporte: recibe un código y ve el estado y el historial.
3. Lo que se publica pasa primero por la directiva.
4. Los datos de contacto del vecino nunca se exponen.

## Accessibility & Inclusion
Público barrial diverso, incluidos adultos mayores: letra legible, controles grandes, contraste alto, y que se pueda usar en celular y en computador.
