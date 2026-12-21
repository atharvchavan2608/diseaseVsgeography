"""Download only missing reviewed boundary snapshots; never update hashes."""
from pathlib import Path
import hashlib
import requests

D = Path(__file__).resolve().parent
PREFIX = 'https://www.geoboundaries.org/data/snapshots/1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc/gbOpen/IND/ADM1/'
if __name__=='__main__':
    (D/'raw').mkdir(exist_ok=True)
    files = {'states.geojson':PREFIX+'geoBoundaries-IND-ADM1.geojson',
             'metadata.json':'https://www.geoboundaries.org/api/current/gbOpen/IND/ADM1/'}
    for name,url in files.items():
        p = D/'raw'/name
        if not p.exists():
            response=requests.get(url,timeout=90)
            response.raise_for_status()
            p.write_bytes(response.content)
    for line in (D/'manifest.txt').read_text().splitlines():
        expected,name=line.split()
        if hashlib.sha256((D/name).read_bytes()).hexdigest()!=expected:
            raise ValueError(f'Changed snapshot {name}; obtain the original metadata or review a separate source version. Do not refresh hashes blindly.')
