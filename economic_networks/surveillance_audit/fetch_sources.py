"""Retrieve missing public snapshots, then require the reviewed checksums."""
from pathlib import Path
import hashlib
import requests

D = Path(__file__).resolve().parent
SOURCES = {
    'envistats_2025_comp5.pdf':'https://www.mospi.gov.in/sites/default/files/reports_and_publication/statistical_publication/EnviStats/ES1_2025_Comp5.pdf',
    'rajya_sabha_1865_2025.pdf':'https://sansad.in/getFile/annex/269/AU1865_LZie7x.pdf?source=pqars',
    'lok_sabha_3255_2022.pdf':'https://sansad.in/getFile/loksabhaquestions/annex/179/AU3255.pdf?source=pqals',
    'lok_sabha_309_2023.pdf':'https://sansad.in/getFile/loksabhaquestions/annex/1712/AU309.pdf?source=pqals',
}

if __name__ == '__main__':
    (D/'raw').mkdir(exist_ok=True)
    for name,url in SOURCES.items():
        path = D/'raw'/name
        if not path.exists():
            response = requests.get(url,timeout=60)
            response.raise_for_status()
            assert response.content.startswith(b'%PDF')
            path.write_bytes(response.content)
    for line in (D/'manifest.txt').read_text().splitlines():
        checksum,name = line.split()
        if hashlib.sha256((D/name).read_bytes()).hexdigest() != checksum:
            raise ValueError(f'Changed snapshot: {name}; review before use.')
