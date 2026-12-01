"""Reuse verified visuals while correcting only the continuous sound mix."""
from pathlib import Path
import json,urllib.request,hashlib,subprocess
ROOT=Path(__file__).resolve().parents[2];req=json.loads((ROOT/'docs/directors-cut/AUDIO-FINISH-REQUEST.json').read_text());out=ROOT/'work/directors-cut/deliverables';out.mkdir(parents=True,exist_ok=True)
for a in req['reuseAssets']:
 p=out/a['name'];urllib.request.urlretrieve(a['url'],p);assert hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256'];print('Unchanged visual asset verified:',p.name)
