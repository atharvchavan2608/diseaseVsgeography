"""Download missing pinned district-boundary snapshots; never refresh hashes."""
from pathlib import Path
import hashlib
import requests

D = Path(__file__).resolve().parent
SNAP = 'https://www.geoboundaries.org/data/snapshots/1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc/gbOpen/IND/ADM2/'
FILES = {'districts.geojson': SNAP + 'geoBoundaries-IND-ADM2.geojson',
         'metadata_adm2.json': 'https://www.geoboundaries.org/api/current/gbOpen/IND/ADM2/'}

if __name__ == '__main__':
    (D / 'raw').mkdir(exist_ok=True)
    for name, url in FILES.items():
        p = D / 'raw' / name
        if not p.exists():
            r = requests.get(url, timeout=300)
            r.raise_for_status()
            p.write_bytes(r.content)
    for line in (D / 'manifest.txt').read_text().splitlines():
        expected, name = line.split()
        if hashlib.sha256((D / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f'{name} changed (the metadata endpoint is "current", not pinned); review before use.')
