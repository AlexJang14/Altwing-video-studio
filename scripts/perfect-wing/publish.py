"""Publish byte-verified, inspected existing renders and complete editable source.
Never re-renders, modifies the public AltWing app, or touches an older release.
"""
from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import quote
import subprocess,json,hashlib,zipfile,datetime,os,shutil
R=Path(__file__).resolve().parents[2];REPO='AlexJang14/Altwing-video-studio';TAG='ep01-the-perfect-wing-v1'
def command(*args):return subprocess.check_output(list(args),cwd=R,text=True)
def api(path):return json.loads(command('gh','api',path))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def zip_tree(out,folder,selected):
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in sorted(folder.rglob('*')):
   if p.is_file()and selected(p):z.write(p,str(p.relative_to(folder)))
 with zipfile.ZipFile(out)as z:assert z.testzip()is None
def main():
 request=json.loads((R/'docs/perfect-wing/PUBLISH-REQUEST.json').read_text());review=json.loads((R/'docs/perfect-wing/FINAL-REVIEW.json').read_text())
 assert review['technicalAndSampledVisualReviewComplete']and review['fullFilmExists']and review['criticalMotionInspected']
 assert not command('git','diff','HEAD','--'),'Tracked source must be clean'
 commit=command('git','rev-parse','HEAD').strip();src=R/'work/perfect-wing/deliverables';out=R/'work/perfect-wing/publication';out.mkdir(parents=True,exist_ok=True)
 for expected in review['files']:
  p=src/expected['file'];assert p.is_file()and sha(p)==expected['sha256']and p.stat().st_size==expected['bytes'],expected['file']
 for p in src.iterdir():
  if p.is_file()and p.suffix in['.mp4','.jpg','.png','.json','.srt']and not p.name.startswith('promo-'):shutil.copy2(p,out/p.name)
 copies=[('public/perfect-wing/captions.srt','perfect-wing-captions.srt'),('docs/perfect-wing/FINAL-REVIEW.json','quality-control-report.json'),('docs/perfect-wing/QUALITY-CONTROL.md','quality-control-report.md'),('docs/perfect-wing/README.md','reproduction-and-continuity.md'),('docs/perfect-wing/CREDITS.md','credits-and-licenses.md'),('docs/perfect-wing/INSTAGRAM-CAPTION.txt','instagram-caption.txt'),('docs/perfect-wing/PINNED-COMMENT.txt','pinned-altwing-comment.txt'),('docs/perfect-wing/CONTINUITY-NOTES.md','episode2-continuity-notes-only.md')]
 for source,target in copies:shutil.copy2(R/source,out/target)
 zip_tree(out/'perfect-wing-narration-and-sound.zip',R/'public/perfect-wing',lambda p:True)
 zip_tree(out/'critical-motion-qa.zip',R/'work/perfect-wing/action-review-final',lambda p:True)
 with zipfile.ZipFile(out/'actual-model-and-action-previews.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for folder in['qa','characters']:
   for p in sorted((src/folder).glob('*.png')):z.write(p,folder+'/'+p.name)
 files=[n for n in command('git','ls-files').splitlines()if not n.startswith('deliverables/')]
 assert not any(Path(n).name.startswith('.env')for n in files)
 source=out/'the-perfect-wing-editable-source.zip';stamp=tuple(datetime.datetime.fromtimestamp(int(command('git','show','-s','--format=%ct','HEAD')),datetime.timezone.utc).timetuple())[:6]
 with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for n in files:
   e=zipfile.ZipInfo('AltWing-video-studio/'+n,date_time=stamp);e.create_system=3;e.external_attr=0o100644<<16;z.writestr(e,(R/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
  z.writestr('AltWing-video-studio/SOURCE-REVISION.json',json.dumps({'sourceCommit':commit,'renderCommit':request['renderCommit'],'renderRun':request['renderRun'],'preservedPreviousReleaseCommit':'a16c8f8c36746085d132ce60e0464ef7e33110a1','scope':'Complete tracked editable studio, locked original assets, corrected motion and state machine, narration and reproducible tests; earlier releases preserved'},indent=2))
 with zipfile.ZipFile(source)as z:
  assert z.testzip()is None
  for n in files:assert z.read('AltWing-video-studio/'+n)==(R/n).read_bytes(),n
 integrity={'status':'PASS','sourceCommit':commit,'trackedFilesCompared':len(files),'ZIP_CRC':'PASS','sourceZIP_SHA256':sha(source),'renderingDuringPublication':False}
 (out/'source-integrity-verification.json').write_text(json.dumps(integrity,indent=2)+'\n')
 manifest={'sourceCommit':commit,'renderCommit':request['renderCommit'],'renderRun':request['renderRun'],'files':[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)}for p in sorted(out.iterdir())if p.is_file()and p.name!='MANIFEST.json']};(out/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
 release=api(f'repos/{REPO}/releases/{request["releaseID"]}');assert release['draft']and release['name']=='Episode 1 — The Perfect Wing','Unexpected release state'
 base=f'https://github.com/{REPO}/releases/download/{TAG}/'
 notes=f'''[Download the complete Episode 1 — THE PERFECT WING]({base}the-last-wing-ep01-the-perfect-wing-final.mp4)

65 seconds · native 1080 × 1920 · 30 FPS · H.264 / stereo AAC · conversational stock English narrator · original calm station role · short synchronized captions · original score and mechanical sound design.

A bright Wing Matching Station promises the perfect Wing for anyone. Its visitors all leave with the same gray model. Wangdoo arrives to help a wingless captive; his Scout discovery alerts security. The explorers evade a drone together, then a magnetic device holds his back-mounted Wing. The astronaut reaches emergency controls. The audience chooses between losing the Wing and risking an unstable Boost. Upstairs, the factory standardizes unique Wings — and one empty slot already bears Wangdoo's name. The countdown reaches TWO, then cuts to black. Neither choice, removal nor replacement occurs.

The original organic Wangdoo, natural flippers, facial implementation and black astronaut are unchanged. A newly built separate rounded back Wing replaces the fan-shaped assembly for this revision. Clear button/console actions replace physical grappling. All earlier episodes, branches and downloads remain preserved.

[Complete editable source]({base}the-perfect-wing-editable-source.zip) · [Whole-episode contact sheet]({base}episode1-perfect-wing-contact-sheet-final.jpg) · [Actual continuous motion clips and dense frames]({base}critical-motion-qa.zip) · [Character/action previews]({base}actual-model-and-action-previews.zip) · [Narration, score, foley and captions]({base}perfect-wing-narration-and-sound.zip)

[Actual quality report]({base}quality-control-report.md) · [Detailed results]({base}quality-control-report.json) · [Reproduction instructions]({base}reproduction-and-continuity.md) · [Credits and limitations]({base}credits-and-licenses.md) · [Instagram caption]({base}instagram-caption.txt) · [Pinned Find My Wing comment]({base}pinned-altwing-comment.txt) · [Episode 2 continuity NOTES ONLY]({base}episode2-continuity-notes-only.md) · [SHA-256 manifest]({base}MANIFEST.json)

Render `{request['renderCommit']}` · Editable source `{commit}` · [Actual render, geometry, browser and media checks](https://github.com/{REPO}/actions/runs/{request['renderRun']}). Sampled visual/bounds checks are distinct from complete media decoding and browser playback. Human audio listening and audience appeal are not claimed as tested. Caption word times use grammar-assisted local recognition, not independent transcription. The Instagram recording was unavailable; this production follows the supplied written brief and does not claim inspection of the absent recording. Existing underlying reference-image rights limitations and the accepted exception remain explicit.

The real AltWing platform helps students explore engineering interests and activities; fictional powers are not website features. A/B means audience comments, not clickable MP4 branching. No live AltWing change, student-data write, paid service or Episode 2 animation.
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
