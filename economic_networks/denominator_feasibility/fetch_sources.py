"""Fetch missing reviewed public aggregate snapshots, then check hashes."""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import requests

D=Path(__file__).resolve().parent
COMMIT='9d940e60a9ba680d5ad69eddd81d28b83ce43f47'
BASE=f'https://raw.githubusercontent.com/dsih-artpark/publicdata/{COMMIT}/'
ORIGINAL={
 'ka_dengue.csv':BASE+'data/0015/ka-dengue-daily-summary.csv',
 'ka_metadata.yaml':BASE+'data/0015/metadata.yaml',
 'ka_readme.md':BASE+'data/0015/README.md',
 'LICENSE':BASE+'LICENSE',
 'ictsource_20231026.pdf':'https://dataportal.icts.res.in/Dengue/Data-repository/PDF/2023/October/26-10-2023.pdf',
 'ictsource_20240423.pdf':'https://dataportal.icts.res.in/Dengue/Data-repository/PDF/2024/April/23-04-2024.pdf',
}
SOURCES={**ORIGINAL,
 'artpark_0015.html':'https://publicdata.artpark.ai/en/latest/datasets/0015.html',
 'ictsource_20230214.pdf':'https://dataportal.icts.res.in/Dengue/Data-repository/PDF/2023/February/14-02-2023.pdf',
 'ictsource_20240429.pdf':'https://dataportal.icts.res.in/Dengue/Data-repository/PDF/2024/April/29-04-2024.pdf',
}

def fetch(item):
    name,url=item;path=D/'raw'/name
    if not path.exists():
        r=requests.get(url,timeout=45);r.raise_for_status()
        if name.endswith('.pdf'):assert r.content.startswith(b'%PDF')
        if name.endswith('.csv'):assert r.content.startswith(b'metadata.recordID')
        path.write_bytes(r.content)
    return name,path.stat().st_size

if __name__=='__main__':
    (D/'raw').mkdir(exist_ok=True)
    for name,value in {'github_commit.json':{'sha':COMMIT,'url':'https://github.com/dsih-artpark/publicdata/commit/'+COMMIT},'download_urls.json':ORIGINAL}.items():
        path=D/'raw'/name
        if not path.exists():path.write_text(json.dumps(value,indent=2))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for future in [pool.submit(fetch,item) for item in SOURCES.items()]:print(future.result())
    for line in (D/'manifest.txt').read_text().splitlines():
        expected,name=line.split()
        assert hashlib.sha256((D/name).read_bytes()).hexdigest()==expected,name
