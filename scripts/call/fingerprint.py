"""Hash all preserved render inputs; unrelated promo speech does not affect the episode."""
from pathlib import Path
import subprocess,hashlib,json
R=Path(__file__).resolve().parents[2]
def inputs():
 files=subprocess.check_output(['git','ls-files'],cwd=R,text=True).splitlines();rows=[]
 for p in sorted(files):
  if p in ['package.json','package-lock.json']or p.startswith(('src/','public/')):
   if p.startswith('public/call/promo-'):continue
   rows.append({'path':p,'sha256':hashlib.sha256((R/p).read_bytes()).hexdigest()})
 blob=''.join(x['path']+'\0'+x['sha256']+'\n'for x in rows).encode();return {'sha256':hashlib.sha256(blob).hexdigest(),'count':len(rows),'files':rows,'excludedUnreferencedAssets':['public/call/promo-*']}
if __name__=='__main__':print(json.dumps(inputs(),indent=2))
