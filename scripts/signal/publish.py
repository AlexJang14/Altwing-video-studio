"""Publish exact inspected media and complete editable source; no rendering or Site writes."""
from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import quote
import subprocess,json,hashlib,zipfile,datetime,os,shutil
R=Path(__file__).resolve().parents[2];REPO='AlexJang14/Altwing-video-studio';TAG='ep01-the-signal-v1'
def command(*args):return subprocess.check_output(list(args),cwd=R,text=True)
def api(path):return json.loads(command('gh','api',path))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 request=json.loads((R/'docs/signal/PUBLISH-REQUEST.json').read_text());review=json.loads((R/'docs/signal/FINAL-REVIEW.json').read_text())
 assert review['technicalAndSampledVisualReviewComplete'] and review['fullFilmExists']
 assert not command('git','diff','HEAD','--'),'Tracked source is not clean'
 commit=command('git','rev-parse','HEAD').strip();src=R/'work/signal/deliverables';out=R/'work/signal/publication';out.mkdir(parents=True,exist_ok=True)
 for expected in review['files']:
  p=src/expected['file'];assert p.exists() and sha(p)==expected['sha256'] and p.stat().st_size==expected['bytes'],expected['file']
 for p in src.iterdir():
  if p.is_file() and p.suffix in['.mp4','.jpg','.png','.json','.srt']:shutil.copy2(p,out/p.name)
 copies=[('public/signal/narration.srt','episode1-narration.srt'),('docs/signal/FINAL-REVIEW.json','quality-control-report.json'),('docs/signal/QUALITY-CONTROL.md','quality-control-report.md'),('docs/signal/README.md','reproduction-and-limitations.md'),('docs/signal/LICENSES.md','credits-and-licenses.md'),('docs/signal/instagram-caption.txt','instagram-caption.txt'),('docs/signal/pinned-comment.txt','pinned-comment.txt'),('public/signal/wangdoo-back-wings.glb','wangdoo-back-wings.glb'),('public/signal/wangdoo-back-wings.blend','wangdoo-back-wings.blend'),('public/signal/wangdoo-preferred-organic-locked.glb','wangdoo-preferred-organic-locked.glb'),('public/call/wangdoo-coherent.glb','wangdoo-preferred-original.glb'),('public/signal/preferred-model-lock.json','preferred-model-lock.json'),('public/signal/back-wing-contract.json','back-wing-contract.json')]
 for source,target in copies:shutil.copy2(R/source,out/target)
 # Lossless sound/voice/timings and all actual character views are separately downloadable.
 with zipfile.ZipFile(out/'the-signal-narration-and-sound.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in (R/'public/signal').rglob('*'):
   if p.is_file() and p.suffix in['.wav','.flac','.m4a','.srt','.txt']or p.is_file() and p.name in['voice-timing.json','captions.json','sound-provenance.json']:z.write(p,str(p.relative_to(R/'public/signal')))
 with zipfile.ZipFile(out/'wangdoo-actual-comparison-renders.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  images=sorted((src/'characters').glob('*.png'));assert len(images)==7
  for p in images:z.write(p,p.name)
 files=[n for n in command('git','ls-files').splitlines()if not n.startswith('deliverables/')]
 assert not any(Path(n).name.startswith('.env')for n in files)
 source=out/'the-signal-complete-editable-source.zip';stamp=tuple(datetime.datetime.fromtimestamp(int(command('git','show','-s','--format=%ct','HEAD')),datetime.timezone.utc).timetuple())[:6]
 with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for n in files:
   e=zipfile.ZipInfo('AltWing-video-studio/'+n,date_time=stamp);e.create_system=3;e.external_attr=0o100644<<16;z.writestr(e,(R/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
  z.writestr('AltWing-video-studio/SOURCE-REVISION.json',json.dumps({'sourceCommit':commit,'renderCommit':request['renderCommit'],'renderRun':request['renderRun'],'preferredCharacterCommit':'5ba43e446bac94e503bf54b9830c8c03a8f32e23','scope':'Complete tracked editable studio and all transitive required assets; earlier films and sources preserved; old encoded deliveries excluded'},indent=2))
 with zipfile.ZipFile(source)as z:
  assert z.testzip()is None
  for n in files:assert z.read('AltWing-video-studio/'+n)==(R/n).read_bytes(),n
 integrity={'status':'PASS','sourceCommit':commit,'trackedFilesCompared':len(files),'ZIP_CRC':'PASS','sourceZIP_SHA256':sha(source),'renderingDuringPublication':False}
 (out/'source-integrity-verification.json').write_text(json.dumps(integrity,indent=2)+'\n')
 manifest={'sourceCommit':commit,'renderCommit':request['renderCommit'],'renderRun':request['renderRun'],'files':[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)}for p in sorted(out.iterdir())if p.is_file()and p.name!='MANIFEST.json']};(out/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
 release=api(f'repos/{REPO}/releases/{request["releaseID"]}');assert release['draft']and release['name']=='Episode 1 — The Signal','Unexpected release state'
 base=f'https://github.com/{REPO}/releases/download/{TAG}/'
 notes=f'''[Download the complete Episode 1: THE SIGNAL]({base}the-last-wing-ep01-the-signal-final.mp4)

70 seconds · 1080 × 1920 · 30 FPS · H.264 / stereo AAC · one stock English narrator · original sound · synchronized captions · audience A/B comment ending.

[Complete editable source]({base}the-signal-complete-editable-source.zip) · [Contact sheet]({base}episode1-signal-contact-sheet-final.jpg) · [Actual before/after renders]({base}wangdoo-actual-comparison-renders.zip) · [Back-Wing GLB]({base}wangdoo-back-wings.glb) · [Blender assembly]({base}wangdoo-back-wings.blend) · [Narration/sound]({base}the-signal-narration-and-sound.zip)

The preferred Who Called Wangdoo? / AltWing-branded character is restored, with existing organic flippers exposed and locked. A separate back-only machine deploys, scans and provides brief propulsion; body, facial implementation and natural flipper rig are preserved. Actual model comparisons and measured runtime invariance accompany the source. The earlier films/releases remain untouched. No additional episode or live AltWing changes.

The Signal has one distress investigation, one short security obstacle, the matching two-tap greeting and an unresolved synchronized-core reveal. MP4 A/B choices invite comments; they are not clickable controls. Fictional Wings are not represented as playable AltWing abilities.

[Quality report]({base}quality-control-report.json) · [Credits]({base}credits-and-licenses.md) · [Reproduction and limitations]({base}reproduction-and-limitations.md) · [SHA-256 manifest]({base}MANIFEST.json)

Render commit `{request['renderCommit']}` · Publication/source commit `{commit}` · [Actual native render and playback checks](https://github.com/{REPO}/actions/runs/{request['renderRun']}). Finite sampled visual/contact checks are not exhaustive triangle collision certification. Technical audio metering/playback is distinct from unperformed human listening. Existing reference-image rights uncertainty and the recorded release exception remain explicit.
'''
 payload={'tag_name':TAG,'target_commitish':commit,'name':release['name'],'body':notes,'draft':True,'prerelease':False};file=out.parent/'release-payload.json';file.write_text(json.dumps(payload));release=json.loads(command('gh','api','--method','PATCH',f'repos/{REPO}/releases/{release["id"]}','--input',str(file)));assert release['tag_name']==TAG and release['draft']
 expected=manifest['files']+[{'name':'MANIFEST.json','bytes':(out/'MANIFEST.json').stat().st_size,'sha256':sha(out/'MANIFEST.json')}];existing={a['name']:a for a in release['assets']}
 class NoRedirect(HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):return None
 for item in expected:
  p=out/item['name']
  if item['name']in existing:
   asset=existing[item['name']];assert asset['size']==item['bytes']and asset.get('digest')=='sha256:'+item['sha256'];continue
  req=Request(f'https://uploads.github.com/repos/{REPO}/releases/{release["id"]}/assets?name='+quote(p.name),data=p.read_bytes(),headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/octet-stream','Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'AltWing-Verified-Delivery'},method='POST')
  with build_opener(NoRedirect).open(req,timeout=300)as response:asset=json.load(response)
  assert asset['size']==item['bytes']
  if asset.get('digest'):assert asset['digest']=='sha256:'+item['sha256']
  print('Uploaded and verified',p.name,flush=True)
 actual=api(f'repos/{REPO}/releases/{release["id"]}');assets={a['name']:a for a in actual['assets']};assert len(assets)==len(expected)
 for item in expected:
  a=assets[item['name']];assert a['size']==item['bytes']
  if a.get('digest'):assert a['digest']=='sha256:'+item['sha256']
 payload.update({'draft':False,'make_latest':'true'});file.write_text(json.dumps(payload));release=json.loads(command('gh','api','--method','PATCH',f'repos/{REPO}/releases/{release["id"]}','--input',str(file)));assert not release['draft']and release['tag_name']==TAG
 (out.parent/'publication-verification.json').write_text(json.dumps({'status':'PASS','releaseURL':release['html_url'],'releaseID':release['id'],'sourceCommit':commit,'assets':expected,'productionSiteChanged':False,'rerendered':False},indent=2)+'\n');print('Published',release['html_url'],flush=True)
if __name__=='__main__':main()
