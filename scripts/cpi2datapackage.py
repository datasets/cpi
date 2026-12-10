#!/usr/bin/env python3
"""Download the World Bank CPI index, archive its source, and reshape to long CSV."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
cpi_source = 'https://api.worldbank.org/v2/en/indicator/FP.CPI.TOTL?downloadformat=csv'
INDICATOR = 'FP.CPI.TOTL'


def get_csv(source):
    """Return header, source rows and publication date from a World Bank ZIP."""
    with zipfile.ZipFile(io.BytesIO(source)) as archive:
        name = next(n for n in archive.namelist() if n.startswith('API_') and n.endswith('.csv'))
        rows = list(csv.reader(io.StringIO(archive.read(name).decode('utf-8-sig'))))
    updated = next(row[1] for row in rows if row and row[0] == 'Last Updated Date')
    start = next(i for i, row in enumerate(rows) if row and row[0] == 'Country Name')
    header, data = rows[start], [row for row in rows[start + 1:] if row]
    if not data or any(row[3] != INDICATOR for row in data):
        raise ValueError('Expected nonempty FP.CPI.TOTL source; refusing another indicator')
    return header, data, updated


def process(headers, rows):
    yield ['Country', 'Country Code', 'Year', 'CPI']
    years = [(i, year) for i, year in enumerate(headers) if year.isdigit() and len(year) == 4]
    for row in rows:
        for index, year in years:
            if row[index]:
                yield row[:2] + [year, row[index]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, help='Rebuild offline from an archived World Bank ZIP')
    args = parser.parse_args()
    if args.source:
        source = args.source.read_bytes()
    else:
        with urllib.request.urlopen(cpi_source, timeout=120) as response:
            source = response.read()
    header, rows, updated = get_csv(source)
    output = list(process(header, rows))
    if len(output) < 2:
        raise ValueError('No CPI observations')
    archive_dir = ROOT / 'archive'
    archive_dir.mkdir(exist_ok=True)
    (archive_dir / 'cpi-source.zip').write_bytes(source)
    provenance = {
        'url': cpi_source,
        'indicator': INDICATOR,
        'source_updated': updated,
        'sha256': hashlib.sha256(source).hexdigest(),
        'license': 'CC-BY-4.0',
        'license_url': 'https://data.worldbank.org/indicator/FP.CPI.TOTL',
    }
    (archive_dir / 'source.json').write_text(json.dumps(provenance, indent=2) + '\n')
    with (ROOT / 'data/cpi.csv').open('w', newline='') as f:
        csv.writer(f, lineterminator='\n').writerows(output)
    package_path = ROOT / 'datapackage.json'
    package = json.loads(package_path.read_text())
    package['last_updated'] = updated
    package_path.write_text(json.dumps(package, indent=2) + '\n')


if __name__ == '__main__':
    main()
