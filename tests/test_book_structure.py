"""Contrato de navegación e identidad del libro, sin generar HTML."""

import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

RAIZ = Path(__file__).resolve().parents[1]
CLASES = ['lecciones/01-fundamentos.qmd', 'lecciones/02-tipos.qmd',
          'lecciones/03-funciones.qmd']
LABS = ['laboratorios/01-tienda.qmd', 'laboratorios/02-tipos.qmd',
        'laboratorios/03-funciones.qmd']


def leer(ruta):
    return (RAIZ / ruta).read_text(encoding='utf-8')


class EstructuraLibro(unittest.TestCase):
    def test_partes_y_capitulos(self):
        config = leer('_quarto.yml')
        partes = re.split(r'^    - part: (.+)$', config, flags=re.M)
        self.assertEqual(len(partes[1::2]), 4)
        self.assertEqual(partes[-2].strip('"\''), 'Laboratorios')
        for bloque, rutas in zip(partes[2::2], [[c] for c in CLASES] + [LABS]):
            self.assertEqual(re.findall(r'^        - (.+\.qmd)$', bloque, re.M), rutas)
        self.assertEqual(re.findall(r'^    - (.+\.qmd)$', config, re.M),
                         ['index.qmd', 'about.qmd', 'license.qmd'])
        for ruta in CLASES + LABS + ['about.qmd', 'license.qmd']:
            self.assertTrue((RAIZ / ruta).is_file(), ruta)
            label = 'sec-' + ruta.removesuffix('.qmd').replace('/', '-')
            self.assertIn(f']({ruta}#{label})', leer('index.qmd'))

    def test_repositorio_publico(self):
        config = leer('_quarto.yml')
        self.assertRegex(config, r'(?m)^  repo-url: https://github\.com/statick88/curso-rust$')
        self.assertRegex(config, r'(?m)^  repo-branch: main$')
        self.assertNotIn('repo-subdir:', config)

    def test_marca_local(self):
        config = leer('_quarto.yml')
        marca = 'images/course-mark.svg'
        for clave in ['favicon', 'logo']:
            self.assertRegex(config, rf'(?m)^ +{clave}: {re.escape(marca)}$')
        self.assertEqual(ElementTree.parse(RAIZ / marca).getroot().tag,
                         '{http://www.w3.org/2000/svg}svg')

    def test_autoria_y_condiciones(self):
        for ruta in ['_quarto.yml', 'about.qmd', 'license.qmd']:
            self.assertIn('Diego Saavedra', leer(ruta))
        licencia = ' '.join(leer('license.qmd').lower().split())
        for termino in ['educativos', 'personales', 'modificar los ejemplos',
                        'permiso explícito', 'redistribuir', 'vender', 'comerciales',
                        'fuera del hogar o del aula', 'como propio']:
            self.assertIn(termino, licencia)
