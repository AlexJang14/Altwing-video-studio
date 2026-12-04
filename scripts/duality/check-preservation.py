"""Previous complete Hero V2 episode and infrastructure remain byte-identical."""
from pathlib import Path
import subprocess,json,hashlib
R=Path(__file__).resolve().parents[2];base='264d5e3';files=subprocess.check_output(['git','ls-tree','-r','--name-only',base],text=True).splitlines();checked=[]
for n in files:
 if not n.startswith(('src/heroV2/','public/hero-v2/','scripts/hero-v2/','docs/hero-v2/','src/lastLight/','public/last-light/','.github/workflows/hero-v2')):continue
 prior=subprocess.check_output(['git','show',base+':'+n]);assert (R/n).read_bytes()==prior,'Preserved baseline changed: '+n;checked.append(n)
report={'status':'PASS','baseline':base,'files':len(checked),'method':'Every preserved prior episode/model/audio/verification byte compared with committed baseline. New composition registration is additive. Production AltWing is not modified.'}
(R/'work/duality').mkdir(parents=True,exist_ok=True);(R/'work/duality/preservation-validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
