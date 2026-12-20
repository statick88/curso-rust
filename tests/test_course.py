"""Pruebas de las fuentes y revisión opcional del HTML generado."""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CLASE = 'lecciones/01-fundamentos.qmd'


def leer(ruta):
    return (RAIZ / ruta).read_text(encoding='utf-8')


class Fuentes(unittest.TestCase):
    def test_configuracion(self):
        config = leer('_quarto.yml')
        self.assertRegex(config, r'(?m)^lang: es-EC$')
        referencias = re.findall(r'(?m)^\s*- ([\w./-]+\.(?:qmd|scss))$', config)
        for ruta in ('index.qmd', CLASE, 'themes/light.scss', 'themes/dark.scss'):
            self.assertIn(ruta, referencias)
        for ruta in referencias:
            self.assertTrue((RAIZ / ruta).is_file(), ruta)

    def test_enlaces_de_portada(self):
        portada = leer('index.qmd')
        for destino in (CLASE + '#sec-lecciones-01-fundamentos', CLASE + '#practica'):
            self.assertIn(f']({destino})', portada)
        self.assertRegex(leer(CLASE), r'(?m)^#+ .+\{#practica\}$')

    def test_soluciones_y_resultados(self):
        clase = leer(CLASE)
        soluciones = re.findall(
            r'^<details>\s*<summary>([^<]*)</summary>(.*?)^</details>$',
            clase, re.M | re.S,
        )
        self.assertEqual(len(soluciones), 3)
        ejemplo = clase.split('## Tu práctica', 1)[0]
        self.assertIn(f'Total a pagar: {1500 * 3}\n', ejemplo)
        for numero, (titulo, _) in enumerate(soluciones, 1):
            self.assertEqual(titulo, f'Ver solución del ejercicio {numero}')
        primera, segunda, tercera = (contenido for _, contenido in soluciones)
        self.assertIn(f'```text\nTotal a pagar: {800 * 5}\n```', primera)
        self.assertIn('```rust\nlet descuento = 500;\nlet total_final = total - descuento;\n```', segunda)
        self.assertIn(f'`{800 * 5 - 500}`', segunda)
        self.assertIn('No. Leemos `total` y creamos `total_final`;\nno reasignamos `total`.', tercera)


if __name__ == '__main__':
    @unittest.skipUnless((RAIZ / 'docs').is_dir(), 'Primero genera docs/ con Quarto')
    class SitioGenerado(unittest.TestCase):
        def test_enlace_a_la_practica(self):
            html = CLASE.replace('.qmd', '.html')
            self.assertRegex(leer('docs/index.html'), rf'href="(?:\./)?{re.escape(html)}#practica"')
            self.assertIn('id="practica"', leer('docs/' + html))

    unittest.main(defaultTest='Fuentes')
