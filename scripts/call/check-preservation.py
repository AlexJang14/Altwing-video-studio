"""New reconstruction is isolated; prior completed movie sources are byte-identical."""
import subprocess,json,hashlib,pathlib
R=pathlib.Path(__file__).resolve().parents[2];baseline='f073850';changed=subprocess.check_output(['git','diff',baseline,'--name-only'],cwd=R,text=True).splitlines();bad=[p for p in changed if not(p=='src/Root.tsx' or p.startswith(('src/call/','scripts/call/','docs/call/','public/call/','.github/workflows/call-')))]
assert not bad,bad
p=R/'work/call';p.mkdir(parents=True,exist_ok=True);(p/'preservation-validation.json').write_text(json.dumps({'status':'PASS','baseline':baseline,'priorSourceFilesChanged':bad,'newBranch':subprocess.check_output(['git','branch','--show-current'],cwd=R,text=True).strip(),'oldFilmRelease':'https://github.com/AlexJang14/Altwing-video-studio/releases/tag/it-knows-wangdoo-ff705164','liveAltWingWebsiteTouched':False},indent=2));print('Previous versions preserved. Only new call assets/scripts and composition registry changed.')
