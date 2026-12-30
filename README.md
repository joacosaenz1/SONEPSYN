# SONEPSYN · Propuesta de identidad

Este repo contiene la presentación de la propuesta de identidad de la Sociedad de Neurología, Psiquiatría y Neurocirugía de Chile, hecha con [Astro](https://astro.build). Cada elemento de marca (colores, logos, formas y fotos) se guarda una sola vez en `src/marca`. Si cambias uno, se actualiza en todas las láminas donde aparece. Los mismos elementos se van a reutilizar en la futura web.

## Cómo levantarlo

Necesitas Node 22.23 o superior.

```sh
npm install
npm run dev
```

Con eso quedan dos páginas:

- **Presentación:** http://localhost:4321. Se avanza con ← y →, la tecla **F** la pone en pantalla completa y **Esc** sale.
- **Elementos:** http://localhost:4321/elementos. Muestra todos los colores, logos, diagramas, formas y fotos con su ruta.
- **Prototipo web:** http://localhost:4321/SONEPSYN/web/. Es sonepsyn.cl con la nueva identidad, armado con los mismos elementos de marca (`src/pages/web`, `src/componentes/web`, `IsotipoVivo`). Se abre desde la lámina de la web, en la presentación.
- **Animación:** http://localhost:4321/animacion. Es «De tres a uno» sola y a pantalla completa, para grabarla en video. Con `?t=3.6` se congela en el segundo 3,6, y `bash tools/cuadros.sh 1 3.6 6` exporta esos cuadros a PNG.

Para exportarla a PDF, ejecuta `npm run capturas` con el servidor corriendo. Deja el PDF y un PNG por lámina en `.context/capturas`. También se puede usar Imprimir → Guardar como PDF en Chrome.

## Publicar

La presentación está publicada en **https://joacosaenz1.github.io/SONEPSYN/**. Para actualizarla, ejecuta `npm run publicar`. El comando compila el sitio y lo sube a la rama `gh-pages`. En local, el servidor de desarrollo queda en http://localhost:4321/SONEPSYN/.

## Estructura

```
src/
  marca/                 ← fuente única de verdad
    tokens.json          colores y tipografías: actual, camino A y camino B
    marca.ts             funciones para leer colores, logos, formas e imágenes
    logos/a/             logos del camino A (+ opciones/ con las exploraciones)
    logos/b/             logo e isotipo del camino B
    logos/actual/        el logo actual (PNG)
    diagramas/           construcciones geométricas
    formas/              recortes para fotos
    fotos/  contexto/    fotos y capturas del sitio actual
  componentes/           Logo, Lamina, Paleta, Foto, FotoCorte, PatronY…
    aplicaciones/        MockupWeb, PostEspecialidad
  presentacion/          láminas por sección: Contexto, CaminoA, CaminoB, Aplicaciones, Cierre
  pages/                 index (presentación) y elementos (catálogo)
fuentes/                 PDF original de la propuesta
tools/                   scripts para extraer los vectores del PDF y generar las opciones
```

## Cómo cambiar cosas

- **Un color:** edita `src/marca/tokens.json`. Todo usa variables CSS como `var(--b-amarillo)`, también los SVG.
- **Un logo:** reemplaza el SVG en `src/marca/logos/…`. Cada pieza usa `style="fill:var(--logo-<rol>, …)"`, y por eso `<Logo version="negativo">` puede recolorearla. Los roles son `texto`, `acento`, `cerebro`, `cruce` y `triangulo`.
- **Una lámina:** está en `src/presentacion/<Sección>.astro`. Las láminas se diseñan sobre una grilla de 1440 × 810, y `u(72)` equivale a 72 unidades de esa grilla.
- **Sumar una alternativa del camino A desde Illustrator:** guarda el SVG original en `fuentes/illustrator/` y ejecuta:
  ```sh
  python3 tools/importar_svg.py fuentes/illustrator/mi-logo.svg logos/a/alternativas/mi-logo
  ```
  El script pasa los textos a trazos (Baloo 2 o Figtree), recorta el dibujo y conecta los colores con los tokens. Todo lo que esté en `logos/a/alternativas/` aparece solo en la lámina «Muchas alternativas». Si quieres que el logo responda a las versiones, agrega `--roles "#HEX=cerebro,…"`.
- **Las opciones del camino A:** se generan desde `tools/opciones_a.py`. Edita ahí y ejecuta `npm run extraer`.
- **El isotipo del camino B (la Y):** se dibuja desde su construcción con `python3 -I tools/isotipo_b.py`. Arriba del script están `GROSOR`, el ancho del brazo medido en palos de la N (hoy 0,8), y `CIRCULO`, el radio de los círculos de los extremos medido en grosores (hoy 1,1). El script reescribe el isotipo, la Y del logo, las dos láminas de construcción y el favicon, e imprime dónde quedan los círculos para ajustar `IsotipoVivo` y `DeTresAUno`.
- **Volver a extraer desde el PDF:** ejecuta `npm run extraer`. Requiere Python con `pip install pymupdf`. Ojo: sobrescribe los SVG de `src/marca/logos` y `src/marca/diagramas`, y con eso vuelve la Y gruesa del PDF; después hay que correr `tools/isotipo_b.py`.

## Uso del componente Logo

```astro
<Logo ruta="b/logo" version="negativo" ancho={320} />
<Logo ruta="b/isotipo" alto={120} style="--logo-acento: var(--b-indigo)" />
<LogoA isotipo="a/opciones/a5-mirada" alto={180} />
```
