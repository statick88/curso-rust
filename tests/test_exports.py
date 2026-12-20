"""Pruebas del filtro y, por solicitud explícita, del libro generado."""
import os
import re
import subprocess
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urljoin
from zipfile import ZipFile

RAIZ = Path(__file__).resolve().parents[1]
DOCS = RAIZ / 'docs'
FILTRO = RAIZ / 'filters/portable-details.lua'
QUARTO = Path(os.environ.get('QUARTO_BIN', RAIZ / '.tools/quarto-1.11.9/bin/quarto')).resolve()
MUESTRA = '''<details>
<summary>Comparar el recibo</summary>

El resultado se conserva.

```rust
let total = 750;
```

</details>
'''
RESULTADOS = ('Subtotal: 4800 centavos', 'Subtotal: 750 centavos', 'Compra 2: 700 centavos')
ROTULOS = ('Comparar con una solución explicada', 'Comparar el programa, la salida y el razonamiento',
           'Comparar las llamadas, la salida y las cuentas')


def capitulos(libro):
    for nombre in libro.namelist():
        if nombre.endswith('.xhtml'):
            yield ET.fromstring(libro.read(nombre))


def texto_visible(test, capitulo):
    cuerpo = capitulo.find('{*}body')
    for etiqueta in ('details', 'summary'):
        test.assertIsNone(cuerpo.find('.//{*}' + etiqueta))
    return ' '.join(''.join(cuerpo.itertext()).split())


class FuentesExportacion(unittest.TestCase):
    def test_configuracion(self):
        config = (RAIZ / '_quarto.yml').read_text()
        for linea in ('  output-file: curso-rust', '  downloads: [pdf, epub]', '  html:',
                      '  typst: default', '  epub: default', '  - filters/portable-details.lua'):
            self.assertIn(linea, config.splitlines())
        self.assertNotIn('  pdf:', config.splitlines())

    def test_capitulos_con_destinos_explicitos(self):
        from urllib.parse import unquote, urlsplit
        capitulos = ('index.qmd', 'lecciones/01-fundamentos.qmd', 'lecciones/02-tipos.qmd',
                     'lecciones/03-funciones.qmd', 'laboratorios/01-tienda.qmd',
                     'laboratorios/02-tipos.qmd', 'laboratorios/03-funciones.qmd',
                     'about.qmd', 'license.qmd')
        for capitulo in capitulos:
            fuente = RAIZ / capitulo
            texto = fuente.read_text()
            etiqueta = 'sec-' + capitulo.removesuffix('.qmd').replace('/', '-')
            self.assertRegex(texto, rf'(?m)^# .+ \{{#{re.escape(etiqueta)}\}}$')
            for destino in re.findall(r'\]\(([^)\s]+\.qmd(?:#[^)\s]+)?)\)', texto):
                partes = urlsplit(destino)
                if partes.scheme:
                    continue
                ruta = (fuente.parent / unquote(partes.path)).resolve()
                self.assertTrue(ruta.is_relative_to(RAIZ))
                self.assertTrue(ruta.is_file(), destino)
                self.assertTrue(partes.fragment, destino)
                self.assertIn('{#' + unquote(partes.fragment) + '}', ruta.read_text(), destino)

    def test_filtro(self):
        with TemporaryDirectory() as temporal:
            base = Path(temporal)
            env = dict(os.environ, XDG_CACHE_HOME=str(base/'cache'), XDG_CONFIG_HOME=str(base/'config'))
            for formato in ('html', 'epub', 'typst'):
                with self.subTest(formato=formato):
                    salida = base / ('muestra.' + formato)
                    p = subprocess.run([QUARTO, 'pandoc', '--from', 'markdown', '--to', formato,
                                        '--lua-filter', FILTRO, '-M', 'title=Recibo', '-M', 'lang=es-EC',
                                        '-o', salida], input=MUESTRA, capture_output=True, text=True,
                                       cwd=base, env=env)
                    self.assertEqual((p.returncode, p.stdout, p.stderr), (0, '', ''))
                    if formato == 'epub':
                        with ZipFile(salida) as libro:
                            texto = '\n'.join(texto_visible(self, c) for c in capitulos(libro))
                    else:
                        texto = salida.read_text()
                        if formato == 'html':
                            self.assertRegex(texto, r'<details>\s*<summary>\s*Comparar el recibo\s*</summary>')
                            self.assertIn('</details>', texto)
                            texto = re.sub('<[^>]+>', '', texto)
                        else:
                            self.assertNotRegex(texto, r'</?(?:details|summary)>')
                    for parte in ('Comparar el recibo', 'El resultado se conserva.', 'let total = 750;'):
                        self.assertIn(parte, texto)


if __name__ == '__main__':
    class Enlaces(HTMLParser):
        def __init__(self):
            super().__init__()
            self.destinos = []

        def handle_starttag(self, tag, attrs):
            if tag == 'a' and 'href' in dict(attrs):
                self.destinos.append(dict(attrs)['href'])

    class LibroGenerado(unittest.TestCase):
        def test_pdf(self):
            pdf = DOCS / 'curso-rust.pdf'
            with pdf.open('rb') as archivo:
                self.assertEqual(archivo.read(5), b'%PDF-')
            p = subprocess.run(['pdftotext', '-enc', 'UTF-8', pdf, '-'], capture_output=True, text=True)
            self.assertEqual((p.returncode, p.stderr), (0, ''))
            texto = ' '.join(p.stdout.split())
            for parte in ('Curso Rust', 'Un recibo con descuento', 'El subtotal en centavos',
                          'Dos compras, una función', 'Rúbrica manual', '4500', '4000', '3500', *RESULTADOS):
                self.assertIn(parte, texto)

        def test_epub(self):
            with ZipFile(DOCS / 'curso-rust.epub') as libro:
                self.assertEqual(libro.read('mimetype'), b'application/epub+zip')
                contenedor = ET.fromstring(libro.read('META-INF/container.xml'))
                ruta = contenedor.find('.//{*}rootfile').attrib['full-path']
                paquete = ET.fromstring(libro.read(ruta))
                self.assertIsNotNone(paquete.find('{*}spine/{*}itemref'))
                textos = [texto_visible(self, c) for c in capitulos(libro)]
                for rotulo, resultado in zip(ROTULOS, RESULTADOS):
                    self.assertTrue(any(rotulo in t and resultado in t for t in textos), rotulo)

        def test_epub_destinos_internos(self):
            import posixpath
            from urllib.parse import unquote, urlsplit
            with ZipFile(DOCS / 'curso-rust.epub') as libro:
                nombres = set(libro.namelist())
                for nombre in sorted(n for n in nombres if n.endswith('.xhtml')):
                    capitulo = ET.fromstring(libro.read(nombre))
                    for enlace in capitulo.findall('.//{*}a[@href]'):
                        href = enlace.attrib['href']
                        partes = urlsplit(href)
                        if partes.scheme or partes.netloc:
                            continue
                        with self.subTest(capitulo=nombre, enlace=href):
                            destino = posixpath.normpath(posixpath.join(
                                posixpath.dirname(nombre), unquote(partes.path))) if partes.path else nombre
                            self.assertIn(destino, nombres, 'El enlace debe resolver dentro del EPUB')
                            if partes.fragment and destino.endswith('.xhtml'):
                                raiz = ET.fromstring(libro.read(destino))
                                ids = {e.attrib.get('id') for e in raiz.iter()}
                                self.assertIn(unquote(partes.fragment), ids)

        def test_pdf_destinos_internos(self):
            pdf = DOCS / 'curso-rust.pdf'
            urls = subprocess.run(['pdfinfo', '-url', pdf], capture_output=True, text=True)
            self.assertEqual((urls.returncode, urls.stderr), (0, ''))
            self.assertNotRegex(urls.stdout, r'\.qmd(?:[?#]|\s|$)')
            destinos = subprocess.run(['pdfinfo', '-dests', pdf], capture_output=True, text=True)
            self.assertEqual((destinos.returncode, destinos.stderr), (0, ''))
            capitulos = ('index', 'lecciones-01-fundamentos', 'lecciones-02-tipos',
                         'lecciones-03-funciones', 'laboratorios-01-tienda',
                         'laboratorios-02-tipos', 'laboratorios-03-funciones', 'about', 'license')
            for capitulo in capitulos:
                self.assertIn('"sec-' + capitulo + '"', destinos.stdout)
            self.assertIn('"practica"', destinos.stdout)

        def test_descargas(self):
            base = 'https://ejemplo.invalid/prefijo/'
            for pagina in ('index.html', 'lecciones/01-fundamentos.html', 'laboratorios/01-tienda.html'):
                enlaces = Enlaces()
                enlaces.feed((DOCS / pagina).read_text())
                destinos = {urljoin(base + pagina, href) for href in enlaces.destinos}
                for nombre in ('curso-rust.pdf', 'curso-rust.epub'):
                    self.assertIn(base + nombre, destinos, pagina)
                    self.assertTrue((DOCS / nombre).is_file(), nombre)

    unittest.main(defaultTest='FuentesExportacion')
