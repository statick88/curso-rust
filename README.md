# Curso Rust con Quarto

Curso introductorio en español de Ecuador: problema, ejemplo guiado,
predicción y retroalimentación. Las tres unidades cubren fundamentos,
tipos de datos y funciones. Cada unidad tiene una clase y un laboratorio
con entregables, solución y rúbrica manual de 20 puntos.

## Requisito

Usa [Quarto CLI](https://quarto.org/docs/get-started/) 1.11 o posterior (versión de referencia: 1.11.9).
Quarto incluye Typst para generar el PDF; no necesitas instalar TeX.
Verifica la instalación con `quarto --version`. Si usas una copia local del proyecto,
sustituye `quarto` en los comandos por `.tools/quarto-<version>/bin/quarto`.
Reemplaza `<version>` por el número de la versión instalada.

No necesitas R, Python ni un kernel de Jupyter para este sitio:
los bloques Rust son ejemplos de lectura, no celdas ejecutables.

## Vista local

Desde la raíz del repositorio:

```sh
quarto preview
```

Abre la dirección que indique Quarto. Detén la vista previa con Ctrl+C.
No abras ni edites un HTML en la raíz: la fuente del curso es `index.qmd`.

## Generar el sitio

```sh
quarto render
```

Sin `--to`, Quarto genera los tres formatos: el sitio `docs/index.html`,
`docs/curso-rust.pdf` y `docs/curso-rust.epub`.
Para revisarlo sin el servidor de vista previa:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Python 3 es opcional: se usa para este servidor y para las pruebas, no para generar el libro.
Abre http://127.0.0.1:8000 y detén el servidor con Ctrl+C.

## Archivos

| Archivo | Propósito |
|---|---|
| `_quarto.yml` | Formatos HTML, Typst (PDF) y EPUB, navegación lateral, búsqueda, idioma `es-EC` y salida en `docs/`. |
| `index.qmd` | Portada, requisitos y recorrido por las clases y los laboratorios. |
| `lecciones/` | Clases: `01-fundamentos.qmd`, `02-tipos.qmd` y `03-funciones.qmd`. |
| `laboratorios/` | Prácticas correspondientes: `01-tienda.qmd`, `02-tipos.qmd` y `03-funciones.qmd`. |
| `about.qmd` y `license.qmd` | Autor, enfoque de enseñanza y condiciones de uso educativo y personal. |
| `images/course-mark.svg` | Ícono local para la barra lateral y la pestaña del navegador. |
| `themes/light.scss` | Tema claro Cosmo con acento óxido. |
| `themes/dark.scss` | Tema oscuro Solar con acento cobre. |
| `styles.css` | Estilos compartidos que respetan ambas paletas. |
| `.nojekyll` | Evita el procesamiento Jekyll en GitHub Pages. |
| `filters/portable-details.lua` | Conserva los controles nativos `details`/`summary` en HTML. En las descargas quita solo esas etiquetas para que las soluciones sean visibles sin interacción. |
| `docs/` | Sitio y libros descargables generados con `quarto render`. |

Las respuestas no se guardan y los ejemplos Rust no se ejecutan en el navegador.

## Publicar en GitHub Pages

El repositorio de destino es `statick88/curso-rust` y la dirección esperada es
https://statick88.github.io/curso-rust/. Estos datos no confirman un despliegue.

1. Ejecuta `quarto render` y revisa el sitio.
2. Incluye las fuentes y la carpeta generada `docs/` en el commit.
3. Sube el commit al repositorio de GitHub, en la rama `main`.
4. En **Settings → Pages → Build and deployment**, selecciona
   **Deploy from a branch**, rama **main**, carpeta **/docs**.
5. Guarda y espera a que GitHub confirme la publicación y su URL.

No selecciones la raíz del repositorio: ahora el HTML se genera en `docs/`.
No ignores esa carpeta en Git; este método publica el resultado ya renderizado.
Cada actualización requiere volver a ejecutar `quarto render` y subir `docs/`.

Para verificar el despliegue, comprueba que Pages haya publicado el commit que subiste.
Abre la dirección pública y sigue el enlace «Ir a la práctica»: debe llevarte a la
sección correspondiente de la primera clase.

Referencia: [Publicación Quarto en GitHub Pages](https://quarto.org/docs/publishing/github-pages.html).

## Verificación

Desde la raíz, verifica las fuentes, los ejemplos con `rustc` y el filtro con Pandoc sin generar el libro.
Las pruebas usan `.tools/quarto-1.11.9/bin/quarto`; si usas otra instalación, indica su ruta con
`export QUARTO_BIN="$(command -v quarto)"`.

```sh
python3 -m unittest discover -s tests -v
```

Después de `quarto render`, verifica el enlace a la práctica, las descargas desde páginas internas
y el contenido del PDF y del EPUB. Para extraer el texto del PDF se requiere `pdftotext` (Poppler):

```sh
python3 tests/test_course.py SitioGenerado -v
python3 tests/test_exports.py LibroGenerado -v
```

Estas pruebas revisan el material publicado, no califican entregas. Para evaluar el trabajo del estudiante,
usa la rúbrica manual de cada laboratorio.

Si ya usas Playwright CLI, abre la portada del curso (local o pública) en la sesión existente.
Desde la raíz del repositorio, ejecuta `playwright-cli run-code --filename tests/browser_mobile.js`
para verificar las tablas del laboratorio de funciones a 375 y 1440 px. La herramienta es opcional.

Completa la revisión en el navegador:

- Desde la portada, sigue cada enlace a su clase y laboratorio; revisa también el enlace a la práctica de la primera clase.
- Desde un laboratorio, descarga ambos libros; ábrelos sin conexión y lee la solución completa.
- Localiza las páginas del autor y de la licencia en la navegación.
- Comprueba la navegación lateral, la búsqueda y el cambio de tema claro/oscuro.
- Abre y cierra las tres soluciones con el ratón y el teclado.
- Prueba un ancho de 375 px; el código debe desplazarse dentro de su bloque.
- Comprueba los resultados: ejemplo 4500, predicción 4000 y descuento 3500.

## Referencia de configuración y tema

Adaptado del [curso de Python de Diego Saavedra](https://github.com/statick88/Course_of_python/blob/main/_quarto.yml):
libro con navegación lateral, búsqueda, salida en `docs/`, Cosmo claro y Solar oscuro.
Las paletas SCSS locales están adaptadas a Rust; no son copias de las hojas de estilo originales.
No se incluyeron capítulos de Python, extensiones externas.

## Enlaces entre capítulos

Conserva un identificador explícito en el encabezado principal de cada capítulo,
por ejemplo `# Título {#sec-lecciones-02-tipos}`. Los enlaces a otro capítulo
incluyen su destino: `lecciones/02-tipos.qmd#sec-lecciones-02-tipos`.
Así Quarto puede convertirlos en navegación interna para HTML, PDF y EPUB,
sin depender de que el lector tenga los archivos fuente.
