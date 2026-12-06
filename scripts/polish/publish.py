"""Publish exact inspected media and complete editable source; no rendering or Site writes."""
from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import quote
import subprocess,json,hashlib,zipfile,datetime,os,shutil
R=Path(__file__).resolve().parents[2];REPO='AlexJang14/Altwing-video-studio';TAG='ep01-wing-trap-directors-cut-v1'
def command(*args):return subprocess.check_output(list(args),cwd=R,text=True)
def api(path):return json.loads(command('gh','api',path))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 request=json.loads((R/'docs/polish/PUBLISH-REQUEST.json').read_text());review=json.loads((R/'docs/polish/FINAL-REVIEW.json').read_text())
 assert review['technicalAndSampledVisualReviewComplete'] and review['fullFilmExists'] and review['completePromoInspected']
 assert not command('git','diff','HEAD','--'),'Tracked source is not clean'
 commit=command('git','rev-parse','HEAD').strip();src=R/'work/polish/deliverables';out=R/'work/polish/publication';out.mkdir(parents=True,exist_ok=True)
 for expected in review['files']:
  p=src/expected['file'];assert p.exists() and sha(p)==expected['sha256'] and p.stat().st_size==expected['bytes'],expected['file']
 for p in src.iterdir():
  if p.is_file() and p.suffix in['.mp4','.jpg','.png','.json','.srt']:shutil.copy2(p,out/p.name)
 copies=[('public/polish/narration.srt','episode1-narration.srt'),('docs/polish/FINAL-REVIEW.json','quality-control-report.json'),('docs/polish/QUALITY-CONTROL.md','quality-control-report.md'),('docs/polish/README.md','reproduction-and-limitations.md'),('docs/polish/LICENSES.md','credits-and-licenses.md'),('docs/polish/INSTAGRAM-CAPTION.txt','instagram-caption.txt'),('docs/polish/PINNED-COMMENT.txt','pinned-comment.txt'),('public/polish/wangdoo-curved-back-wings.glb','wangdoo-curved-back-wings.glb'),('public/polish/wangdoo-curved-back-wings.blend','wangdoo-curved-back-wings.blend'),('public/signal/wangdoo-preferred-organic-locked.glb','wangdoo-preferred-organic-locked.glb'),('public/call/wangdoo-coherent.glb','wangdoo-preferred-original.glb'),('public/signal/preferred-model-lock.json','preferred-model-lock.json'),('public/polish/back-wing-contract.json','back-wing-contract.json'),('public/polish/astronaut-explorer.glb','astronaut-explorer.glb'),('public/polish/astronaut-explorer.blend','astronaut-explorer.blend'),('docs/polish/WING-PROGRESSION-BIBLE.md','wing-progression-bible.md')]
 for source,target in copies:shutil.copy2(R/source,out/target)
 # Separate authentic capture and lossless audio assets; character geometry is unchanged.
 with zipfile.ZipFile(out/'directors-cut-narration-and-sound.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in(R/'public/polish').rglob('*'):
   if p.is_file()and'product'not in p.parts and p.suffix in['.wav','.flac','.m4a','.srt','.txt','.json']:z.write(p,str(p.relative_to(R/'public/polish')))
 with zipfile.ZipFile(out/'altwing-authentic-product-capture.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in sorted((R/'public/wing-trap/product').iterdir()):
   if p.is_file():z.write(p,p.name)
 shutil.copy2(R/'docs/polish/character-comparison.jpg',out/'character-comparison.jpg')
 files=[n for n in command('git','ls-files').splitlines()if not n.startswith('deliverables/')]
 assert not any(Path(n).name.startswith('.env')for n in files)
 source=out/'the-wing-trap-directors-cut-editable-source.zip';stamp=tuple(datetime.datetime.fromtimestamp(int(command('git','show','-s','--format=%ct','HEAD')),datetime.timezone.utc).timetuple())[:6]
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
 release=api(f'repos/{REPO}/releases/{request["releaseID"]}');assert release['draft']and release['name']=='Episode 1 — The Wing Trap — Director’s Cut','Unexpected release state'
 base=f'https://github.com/{REPO}/releases/download/{TAG}/'
 notes=f'''[Download Episode 1: THE WING TRAP]({base}the-last-wing-ep01-the-wing-trap-directors-cut.mp4) · [Download the 15-second AltWing conversion Reel]({base}altwing-find-your-wing-directors-cut-15s.mp4)

62-second animated episode and separate 15-second Reel · 1080 × 1920 · 30 FPS · H.264 / stereo AAC · one licensed stock English narrator · original music/effects · English episode captions · unresolved A/B audience comment ending.

[Complete editable source]({base}the-wing-trap-directors-cut-editable-source.zip) · [Episode contact sheet]({base}episode1-directors-cut-contact-sheet-final.jpg) · [Reel contact sheet]({base}altwing-promo-contact-sheet.jpg) · [Authentic AltWing footage and capture record]({base}altwing-authentic-product-capture.zip) · [Narration and sound]({base}directors-cut-narration-and-sound.zip)

The preferred Wangdoo body, face, natural flippers and facial implementation are locked; only the independent back mechanism is rebuilt into compact curved layers. The matte-black exploration suit retains its articulated joints. The vault contains 420 lightweight varied module props and an activated empty matching cradle. The progression is discovery, practice and learning, not automatic mastery. The refined retrieval assembly grips only the separate Wing module. The captive has vacant mounting sockets and no mechanical Wing panels. The overhead collection expands the unresolved mystery. No other episode or live AltWing changes.

Actual public Find My Wing and Lost Sensor UI footage is labeled separately from fictional powers. Capture used anonymous DNT/GPC/opt-out contexts and TLS-verified public assets, with production APIs and telemetry blocked. No real student records or submissions were used. MP4 choices invite comments and are not clickable controls.

[Short quality report]({base}quality-control-report.md) · [Detailed measurements]({base}quality-control-report.json) · [Credits and rights limitations]({base}credits-and-licenses.md) · [Reproduction]({base}reproduction-and-limitations.md) · [SHA-256 manifest]({base}MANIFEST.json)

Render commit `{request['renderCommit']}` · Source/publication commit `{commit}` · [Actual render and playback checks](https://github.com/{REPO}/actions/runs/{request['renderRun']}). Sampled visual/contact checks are not exhaustive collision certification. Technical audio metering and media playback are distinct from unperformed human listening. Existing reference-image rights uncertainty and the recorded release exception remain explicit. All earlier films and source are preserved.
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
