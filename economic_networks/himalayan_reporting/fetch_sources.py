"""Cache missing public research sources; verify reviewed snapshots if present."""
from pathlib import Path
import concurrent.futures
import hashlib
import requests

D=Path(__file__).resolve().parent
SOURCES={
 'uttarakhand_nhm.html':'https://nhm.uk.gov.in/division/national-vector-borne-disease-control-programme/',
 'uttarakhand_plan.pdf':'https://ncdc.mohfw.gov.in/uploads/pdf/state31.pdf',
 'himachal_plan.pdf':'https://ncdc.mohfw.gov.in/uploads/pdf/state10.pdf',
 'himachal_letter_2023.pdf':'https://nhm.hp.gov.in/storage/app/media/uploaded-files/letter-regarding-dengue-cases-reported-on-ihip-and-measures-to-be-taken-2.pdf',
 'nhsrc_best_practices.pdf':'https://nhsrcindia.org/sites/default/files/2025-02/Best%20Practices%20CTB%20Final.pdf',
 'thyrocare.html':'https://blog.thyrocare.com/dengue-prevalence-in-india-a-perspective/',
}

def fetch(item):
 name,url=item
 path=D/'raw'/name
 if not path.exists():
  r=requests.get(url,timeout=60)
  r.raise_for_status()
  if name.endswith('.pdf'): assert r.content.startswith(b'%PDF'),name
  else: assert b'<html' in r.content.lower(),name
  path.write_bytes(r.content)
 return name,path.stat().st_size

if __name__=='__main__':
 (D/'raw').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  errors=[]
  for future in [pool.submit(fetch,item) for item in SOURCES.items()]:
   try: print(future.result(),flush=True)
   except Exception as exc:
    errors.append(str(exc));print(type(exc).__name__,str(exc),flush=True)
  if errors: raise RuntimeError('Some source downloads failed; do not run the audit until reviewed.')
 manifest=D/'manifest.txt'
 if manifest.exists():
  for line in manifest.read_text().splitlines():
   checksum,name=line.split()
   assert hashlib.sha256((D/name).read_bytes()).hexdigest()==checksum,name
