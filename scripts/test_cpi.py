import csv
import importlib.util
import pathlib
import io
import zipfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('cpi', ROOT / 'scripts/cpi2datapackage.py')
cpi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cpi)


class CPITest(unittest.TestCase):
    def test_selects_price_index_not_inflation(self):
        self.assertIn('/FP.CPI.TOTL?', cpi.cpi_source)

    def test_index_base_year(self):
        with (ROOT / 'data/cpi.csv').open() as f:
            rows = list(csv.DictReader(f))
        base = [r for r in rows if r['Year'] == '2010']
        self.assertGreater(len(base), 150)
        for row in base:
            self.assertAlmostEqual(float(row['CPI']), 100, places=8, msg=row['Country Code'])
        header, source_rows, _ = cpi.get_csv((ROOT / 'archive/cpi-source.zip').read_bytes())
        expected = list(cpi.process(header, source_rows))
        with (ROOT / 'data/cpi.csv').open() as f:
            self.assertEqual(list(csv.reader(f)), expected)
        self.assertEqual(len({(r['Country Code'], r['Year']) for r in rows}), len(rows))

    def test_refuses_inflation_source(self):
        source = io.BytesIO()
        with zipfile.ZipFile(source, 'w') as archive:
            archive.writestr('API_example.csv', 'Last Updated Date,2026-11-11\nCountry Name,Country Code,Indicator Name,Indicator Code,2010\nUnited States,USA,Inflation,FP.CPI.TOTL.ZG,1.64\n')
        with self.assertRaisesRegex(ValueError, 'FP.CPI.TOTL'):
            cpi.get_csv(source.getvalue())


if __name__ == '__main__':
    unittest.main()
