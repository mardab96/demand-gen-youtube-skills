"""A cell these helpers cannot read must stop the run, never become another number."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'


def run(script, texts, *extra):
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for index, text in enumerate(texts):
            paths.append(Path(tmp) / f'{index}.csv')
            paths[-1].write_text(text, encoding='utf-8')
        return subprocess.run([sys.executable, '-B', SCRIPTS / script, *paths, *extra],
                              capture_output=True, text=True, cwd=tmp)


class CsvNumberTests(unittest.TestCase):
    def test_baseline(self):
        for cells, code in ((['950', '1,100'], 0), (['3.125', '2.950'], 0), (['950.50', '1,23,456.78'], 1),
                            (['12,50', '950'], 2), (['950,50', '1.100,50'], 2), (['950', '1.100'], 2)):
            rows = ''.join(f'2026-W{week},"{cells[week % 2]}"\n' for week in range(10, 20))
            with self.subTest(cells=cells):
                result = run('baseline_spread.py', ['week,value\n' + rows])
                self.assertEqual(result.returncode, code, result.stdout + result.stderr)

    def test_lag_curve_reads_a_decimal_comma(self):
        def pull(cells):
            return 'Day,Conversions\n' + ''.join(
                f'2026-11-{day:02d},"{cells[day % 2]}"\n' for day in range(1, 11))
        european = run('lag_curve.py', [pull(['900,50', '800,50']), pull(['1.234,56', '1.100,50'])],
                       '--as-of', '2026-11-11')
        plain = run('lag_curve.py', [pull(['900.50', '800.50']), pull(['1,234.56', '1,100.50'])],
                    '--as-of', '2026-11-11')
        self.assertEqual(plain.returncode, 0, plain.stderr)
        self.assertEqual(european.stdout, plain.stdout)
        self.assertIn('1234.6', plain.stdout)


if __name__ == '__main__':
    unittest.main()
