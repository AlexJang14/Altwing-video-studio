from pathlib import Path
import subprocess,json,hashlib
r=json.loads(Path('docs/hero-v2/PREVIEW-REVIEW.json').read_text())
names=sorted(n for n in subprocess.check_output(['git','ls-files'],text=True).splitlines() if n.startswith(('src/','public/')) or n in ['package.json','package-lock.json']);h=hashlib.sha256()
for n in names:h.update((n+'\0'+hashlib.sha256(Path(n).read_bytes()).hexdigest()+'\n').encode())
assert len(names)==r['visualInputs']['files'] and h.hexdigest()==r['visualInputs']['sha256'],'Reviewed visual input changed'
assert r['fullEpisodeInspected'] and r['status']=='COMPLETE'
print('Frozen visual inputs PASS',len(names),h.hexdigest())
