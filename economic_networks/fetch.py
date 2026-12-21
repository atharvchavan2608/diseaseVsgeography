from pathlib import Path
import requests
D=Path(__file__).resolve().parent/'raw'
sources={'migration.xlsx':'https://censusindia.gov.in/nada/index.php/catalog/10743/download/13855/DS-0000-D02-MDDS.XLSX','dengue.html':'https://ncvbdc.mohfw.gov.in/index4.php?font=Normal&lang=1&level=0&lid=3715&linkid=431'}
for name,url in sources.items():
    if (D/name).exists():continue
    r=requests.get(url,timeout=50)
    r.raise_for_status()
    print(name,len(r.content),r.content[:15])
    if name.endswith('xlsx'):assert r.content.startswith(b'PK')
    (D/name).write_bytes(r.content)
