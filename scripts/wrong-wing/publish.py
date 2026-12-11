"""Publish byte-verified, inspected existing renders and complete editable source.
Never re-renders, modifies the public AltWing app, or touches an older release.
"""
from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import quote
import subprocess,json,hashlib,zipfile,datetime,os,shutil
R=Path(__file__).resolve().parents[2];REPO='AlexJang14/Altwing-video-studio';TAG='ep01-the-wrong-wing-v1'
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
 request=json.loads((R/'docs/wrong-wing/PUBLISH-REQUEST.json').read_text());review=json.loads((R/'docs/wrong-wing/FINAL-REVIEW.json').read_text())
 assert review['technicalAndSampledVisualReviewComplete']and review['fullFilmExists']and review['completePromoInspected']
 assert not command('git','diff','HEAD','--'),'Tracked source must be clean'
 commit=command('git','rev-parse','HEAD').strip();src=R/'work/wrong-wing/deliverables';out=R/'work/wrong-wing/publication';out.mkdir(parents=True,exist_ok=True)
 for expected in review['files']:
  p=src/expected['file'];assert p.is_file()and sha(p)==expected['sha256']and p.stat().st_size==expected['bytes'],expected['file']
 for p in src.iterdir():
  if p.is_file()and p.suffix in['.mp4','.jpg','.png','.json','.srt']and not p.name.startswith('promo-'):shutil.copy2(p,out/p.name)
 copies=[('public/wrong-wing/narration.srt','episode1-narration.srt'),('docs/wrong-wing/FINAL-REVIEW.json','quality-control-report.json'),('docs/wrong-wing/QUALITY-CONTROL.md','quality-control-report.md'),('docs/wrong-wing/README.md','reproduction-and-limitations.md'),('docs/wrong-wing/LICENSES.md','credits-and-licenses.md'),('docs/wrong-wing/INSTAGRAM-CAPTION.txt','instagram-caption.txt'),('docs/wrong-wing/YOUTUBE-SHORTS-CAPTION.txt','youtube-shorts-caption.txt'),('docs/wrong-wing/PINNED-COMMENT.txt','pinned-comment.txt'),('docs/wrong-wing/EPISODE2-CONTINUITY.md','episode2-continuity-bible-only.md'),('public/wrong-wing/standard-wing.glb','standardized-replacement-wing.glb'),('public/wrong-wing/standard-wing.blend','standardized-replacement-wing.blend'),('public/wrong-wing/standard-wing-contract.json','standardized-wing-contract.json')]
 for source,target in copies:shutil.copy2(R/source,out/target)
 zip_tree(out/'wrong-wing-narration-and-sound.zip',R/'public/wrong-wing',lambda p:'product'not in p.parts and p.suffix in['.wav','.flac','.m4a','.srt','.txt','.json'])
 zip_tree(out/'authentic-altwing-product-footage.zip',R/'public/wrong-wing/product',lambda p:True)
 with zipfile.ZipFile(out/'actual-model-and-action-previews.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for folder in['qa','characters']:
   for p in sorted((src/folder).glob('*.png')):z.write(p,folder+'/'+p.name)
 files=[n for n in command('git','ls-files').splitlines()if not n.startswith('deliverables/')]
 assert not any(Path(n).name.startswith('.env')for n in files)
 source=out/'the-wrong-wing-editable-source.zip';stamp=tuple(datetime.datetime.fromtimestamp(int(command('git','show','-s','--format=%ct','HEAD')),datetime.timezone.utc).timetuple())[:6]
 with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for n in files:
   e=zipfile.ZipInfo('AltWing-video-studio/'+n,date_time=stamp);e.create_system=3;e.external_attr=0o100644<<16;z.writestr(e,(R/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
  z.writestr('AltWing-video-studio/SOURCE-REVISION.json',json.dumps({'sourceCommit':commit,'renderCommit':request['renderCommit'],'renderRun':request['renderRun'],'protectedDirectorCutCommit':'90c8db6e97666307ac3c66b892e4dda556bf1494','scope':'Complete tracked editable studio, original assets, authentic public product capture, native promo inputs and reproduction instructions; earlier releases preserved'},indent=2))
 with zipfile.ZipFile(source)as z:
  assert z.testzip()is None
  for n in files:assert z.read('AltWing-video-studio/'+n)==(R/n).read_bytes(),n
 integrity={'status':'PASS','sourceCommit':commit,'trackedFilesCompared':len(files),'ZIP_CRC':'PASS','sourceZIP_SHA256':sha(source),'renderingDuringPublication':False}
 (out/'source-integrity-verification.json').write_text(json.dumps(integrity,indent=2)+'\n')
 manifest={'sourceCommit':commit,'renderCommit':request['renderCommit'],'renderRun':request['renderRun'],'files':[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)}for p in sorted(out.iterdir())if p.is_file()and p.name!='MANIFEST.json']};(out/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
 release=api(f'repos/{REPO}/releases/{request["releaseID"]}');assert release['draft']and release['name']=='Episode 1 — The Wrong Wing','Unexpected release state'
 base=f'https://github.com/{REPO}/releases/download/{TAG}/'
 notes=f'''[Download THE WRONG WING — Episode 1]({base}the-last-wing-ep01-the-wrong-wing-final.mp4) · [Download the 15-second authentic AltWing promo]({base}altwing-find-your-own-wing-horror-promo-15s.mp4)

71-second complete animated episode and separate 15-second product Reel · native 1080 × 1920 · 30 FPS · H.264 / stereo AAC · English captions · licensed stock narrator and calm station voice · original score and mechanical sound design · unresolved A/B audience comment ending.

[Complete editable source]({base}the-wrong-wing-editable-source.zip) · [Episode contact sheet]({base}episode1-wrong-wing-contact-sheet-final.jpg) · [Promo contact sheet]({base}altwing-promo-contact-sheet.jpg) · [Actual model/action previews]({base}actual-model-and-action-previews.zip) · [Authentic product footage]({base}authentic-altwing-product-footage.zip) · [Narration and sound]({base}wrong-wing-narration-and-sound.zip)

The original organic Wangdoo body, face, natural flippers, facial implementation, rig and matte-black astronaut asset remain byte-locked to the previous Director’s Cut. Separate back-only safety hardware, actual module-gripping retrieval machinery, a standardized gray replacement Wing, and the varied-Wing-to-identical-Wing factory reveal carry this edit. No Episode 2 animation or live AltWing website change.

The recurring three-click motif belongs to a station that calmly chooses one Wing for everyone. AltWing instead supports exploration of individual engineering interests. Actual Find My Wing and Lost Sensor Lab footage was captured anonymously from unmodified public production assets with DNT/GPC/opt-out, APIs and telemetry blocked, and zero production writes. Fictional powers are not website features; the site is not presented as a definitive aptitude or career-destiny assessment. MP4 A/B choices invite comments, not clickable controls.

[Short quality report]({base}quality-control-report.md) · [Detailed verification]({base}quality-control-report.json) · [Credits/rights limits]({base}credits-and-licenses.md) · [Reproduction]({base}reproduction-and-limitations.md) · [SHA-256 manifest]({base}MANIFEST.json)

Render `{request['renderCommit']}` · Source/publication `{commit}` · [Actual rendering and browser/media checks](https://github.com/{REPO}/actions/runs/{request['renderRun']}). Sampled visual and rig-contact checks are not exhaustive collision certification or proof of subjective perfection. Technical audio measurements are distinct from human listening. The inherited reference-image rights uncertainty and recorded release-policy exception remain explicit. Earlier films and sources are preserved.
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
