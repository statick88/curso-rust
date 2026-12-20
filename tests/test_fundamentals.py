"""Contrato editorial y ejemplo ejecutable de la unidad de fundamentos."""

import re
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

RAIZ = Path(__file__).resolve().parents[1]
CLASE = RAIZ / 'lecciones/01-fundamentos.qmd'
LAB = RAIZ / 'laboratorios/01-tienda.qmd'
SALIDA = 'Subtotal: 4800 centavos\nTotal a pagar: 4000 centavos\n'


class Fundamentos(unittest.TestCase):
    def laboratorio(self):
        self.assertTrue(LAB.is_file(), 'Falta el laboratorio independiente de la tienda')
        return LAB.read_text(encoding='utf-8')

    def test_recorrido_desde_la_clase(self):
        clase = CLASE.read_text(encoding='utf-8')
        for destino in ('../laboratorios/01-tienda.qmd#sec-laboratorios-01-tienda',
                        '02-tipos.qmd#sec-lecciones-02-tipos'):
            self.assertIn(f']({destino})', clase)
        for paso in ('cargo new', 'src/main.rs', 'cargo run', 'https://play.rust-lang.org/'):
            self.assertIn(paso, clase)

    def test_intento_y_rubrica_antes_de_la_solucion(self):
        lab = self.laboratorio()
        antes, marca, resto = lab.partition('<details>')
        self.assertTrue(marca, 'La solución debe estar cerrada al inicio')
        self.assertRegex(resto, r'^\s*<summary>[^<]+</summary>')
        for seccion in ('Objetivos', 'Instrucciones', 'Entregables', 'Rúbrica'):
            self.assertIn(f'## {seccion}', antes)
        rubrica = antes.split('## Rúbrica', 1)[1]
        puntos = re.findall(r'(?m)^\| [^|\n]+ \| (\d+) \|', rubrica)
        self.assertEqual(sum(map(int, puntos)), 20, 'Puntaje de los criterios')
        self.assertIn('## Reflexión', resto.partition('</details>')[2])

    def test_solucion_publicada_compila_y_reproduce_la_salida(self):
        lab = self.laboratorio()
        solucion = lab.partition('<details>')[2].partition('</details>')[0]
        codigo = re.findall(r'^```rust\n(.*?)^```$', solucion, re.M | re.S)
        salida = re.findall(r'^```text\n(.*?)^```$', solucion, re.M | re.S)
        self.assertEqual(len(codigo), 1, 'Se necesita un programa completo')
        self.assertEqual(salida, [SALIDA])

        with TemporaryDirectory() as temporal:
            carpeta = Path(temporal)
            (carpeta / 'main.rs').write_text(codigo[0], encoding='utf-8')
            compilacion = subprocess.run(
                ['rustc', 'main.rs', '-o', 'tienda'], cwd=carpeta,
                capture_output=True, timeout=30,
            )
            self.assertEqual(compilacion.returncode, 0, compilacion.stderr)
            self.assertEqual(compilacion.stdout, b'')
            self.assertEqual(compilacion.stderr, b'')
            ejecucion = subprocess.run(
                [carpeta / 'tienda'], cwd=carpeta, capture_output=True, timeout=5,
            )
            self.assertEqual(ejecucion.returncode, 0, ejecucion.stderr)
            self.assertEqual(ejecucion.stdout, SALIDA.encode('utf-8'))
            self.assertEqual(ejecucion.stderr, b'')
