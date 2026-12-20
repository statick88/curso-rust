import re
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
UNITS = ('02-tipos.qmd', '03-funciones.qmd')
LAB_OUTPUT = ('Subtotal: 750 centavos\n',
              'Compra 1: 4000 centavos\nCompra 2: 700 centavos\n')


class NextUnits(unittest.TestCase):
    def document(self, folder, name):
        path = ROOT / folder / name
        self.assertTrue(path.is_file(), str(path))
        return path.read_text(encoding='utf-8')

    def sections(self, doc, headings):
        actual = re.findall(r'^## (.+)$', doc, re.M)
        for heading in headings:
            self.assertIn(heading, actual)
        self.assertEqual([h for h in actual if h in headings], headings)

    def solution(self, doc):
        blocks = re.findall(r'<details>\s*<summary>[^<]+</summary>(.*?)</details>',
                            doc, re.S)
        self.assertEqual(len(blocks), 1)
        return blocks[0]

    def test_lesson_structure(self):
        for name in UNITS:
            with self.subTest(name=name):
                doc = self.document('lecciones', name)
                self.sections(doc, ['Objetivo', 'Conceptos', 'Ejemplo guiado',
                                    'Predice la salida', 'Antes de avanzar'])
                self.solution(doc.split('## Predice la salida')[1].split('## Antes')[0])
                self.assertIn(f'(../laboratorios/{name}#sec-laboratorios-{Path(name).stem})', doc)
                other = UNITS[1 - UNITS.index(name)]
                self.assertIn(f'({other}#sec-lecciones-{Path(other).stem})', doc)
                if name == UNITS[0]:
                    self.assertIn('(01-fundamentos.qmd#sec-lecciones-01-fundamentos)', doc)

    def test_lab_structure_and_points(self):
        for name in UNITS:
            with self.subTest(name=name):
                doc = self.document('laboratorios', name)
                self.sections(doc, ['Objetivo', 'Requisitos', 'Datos', 'Instrucciones',
                                    'Entregables', 'Rúbrica manual (20 puntos)',
                                    'Solución', 'Reflexión'])
                self.assertIn(f'(../lecciones/{name}#sec-lecciones-{Path(name).stem})', doc)
                self.assertNotIn('```rust', doc.split('<details>')[0])
                answer = self.solution(doc)
                self.assertIn('```rust', answer)
                self.assertIn('```text', answer)
                rubric = doc.split('## Rúbrica manual')[1].split('## Solución')[0]
                points = re.findall(r'^\|[^|]+\| (\d+) \|', rubric, re.M)
                self.assertEqual(sum(map(int, points)), 20)

    def test_rust_examples(self):
        for folder in ('lecciones', 'laboratorios'):
            for i, name in enumerate(UNITS):
                with self.subTest(folder=folder, name=name), TemporaryDirectory() as tmp:
                    doc = self.document(folder, name)
                    programs = re.findall(r'^```rust\n(.*?)^```$', doc, re.S | re.M)
                    outputs = re.findall(r'^```text\n(.*?)^```$', doc, re.S | re.M)
                    self.assertTrue(programs)
                    self.assertEqual(len(programs), len(outputs))
                    if folder == 'laboratorios':
                        self.assertEqual(outputs, [LAB_OUTPUT[i]])
                    for program, expected in zip(programs, outputs):
                        Path(tmp, 'main.rs').write_text(program, encoding='utf-8')
                        build = subprocess.run(['rustc', 'main.rs', '-o', 'shop'],
                                               cwd=tmp, capture_output=True)
                        self.assertEqual(build.returncode, 0, build.stderr)
                        self.assertEqual((build.stdout, build.stderr), (b'', b''))
                        run = subprocess.run(['./shop'], cwd=tmp, capture_output=True)
                        self.assertEqual((run.returncode, run.stdout, run.stderr),
                                         (0, expected.encode(), b''))
