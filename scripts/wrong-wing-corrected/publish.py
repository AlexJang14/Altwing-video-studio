"""Publish byte-verified, inspected existing renders and complete editable source.
Never re-renders, modifies the public AltWing app, or touches an older release.
"""
from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import quote
import subprocess,json,hashlib,zipfile,datetime,os,shutil
R=Path(__file__).resolve().parents[2];REPO='AlexJang14/Altwing-video-studio';TAG='ep01-the-wrong-wing-corrected-v1'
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
 request=json.loads((R/'docs/wrong-wing-corrected/PUBLISH-REQUEST.json').read_text());review=json.loads((R/'docs/wrong-wing-corrected/FINAL-REVIEW.json').read_text())
 assert review['technicalAndSampledVisualReviewComplete']and review['fullFilmExists']and review['criticalMotionInspected']
 assert not command('git','diff','HEAD','--'),'Tracked source must be clean'
 commit=command('git','rev-parse','HEAD').strip();src=R/'work/wrong-wing-corrected/deliverables';out=R/'work/wrong-wing-corrected/publication';out.mkdir(parents=True,exist_ok=True)
 for expected in review['files']:
  p=src/expected['file'];assert p.is_file()and sha(p)==expected['sha256']and p.stat().st_size==expected['bytes'],expected['file']
 for p in src.iterdir():
  if p.is_file()and p.suffix in['.mp4','.jpg','.png','.json','.srt']and not p.name.startswith('promo-'):shutil.copy2(p,out/p.name)
 copies=[('public/wrong-wing/corrected/narration.srt','corrected-episode-narration.srt'),('docs/wrong-wing-corrected/FINAL-REVIEW.json','quality-control-report.json'),('docs/wrong-wing-corrected/QUALITY-CONTROL.md','quality-control-report.md'),('docs/wrong-wing-corrected/README.md','reproduction-and-continuity.md'),('docs/wrong-wing/LICENSES.md','credits-and-licenses.md'),('docs/wrong-wing-corrected/INSTAGRAM-CAPTION.txt','instagram-caption.txt'),('docs/wrong-wing-corrected/PINNED-COMMENT.txt','pinned-altwing-comment.txt')]
 for source,target in copies:shutil.copy2(R/source,out/target)
 zip_tree(out/'corrected-narration-and-sound.zip',R/'public/wrong-wing/corrected',lambda p:True)
 zip_tree(out/'critical-motion-qa.zip',R/'work/wrong-wing-corrected/action-review-final',lambda p:True)
 with zipfile.ZipFile(out/'actual-model-and-action-previews.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for folder in['qa','characters']:
   for p in sorted((src/folder).glob('*.png')):z.write(p,folder+'/'+p.name)
 files=[n for n in command('git','ls-files').splitlines()if not n.startswith('deliverables/')]
 assert not any(Path(n).name.startswith('.env')for n in files)
 source=out/'the-wrong-wing-corrected-editable-source.zip';stamp=tuple(datetime.datetime.fromtimestamp(int(command('git','show','-s','--format=%ct','HEAD')),datetime.timezone.utc).timetuple())[:6]
 with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for n in files:
   e=zipfile.ZipInfo('AltWing-video-studio/'+n,date_time=stamp);e.create_system=3;e.external_attr=0o100644<<16;z.writestr(e,(R/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
  z.writestr('AltWing-video-studio/SOURCE-REVISION.json',json.dumps({'sourceCommit':commit,'renderCommit':request['renderCommit'],'renderRun':request['renderRun'],'preservedPreviousReleaseCommit':'e6d36cde15bd9b14462f523638117d7426425553','scope':'Complete tracked editable studio, locked original assets, corrected motion and state machine, narration and reproducible tests; earlier releases preserved'},indent=2))
 with zipfile.ZipFile(source)as z:
  assert z.testzip()is None
  for n in files:assert z.read('AltWing-video-studio/'+n)==(R/n).read_bytes(),n
 integrity={'status':'PASS','sourceCommit':commit,'trackedFilesCompared':len(files),'ZIP_CRC':'PASS','sourceZIP_SHA256':sha(source),'renderingDuringPublication':False}
 (out/'source-integrity-verification.json').write_text(json.dumps(integrity,indent=2)+'\n')
 manifest={'sourceCommit':commit,'renderCommit':request['renderCommit'],'renderRun':request['renderRun'],'files':[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)}for p in sorted(out.iterdir())if p.is_file()and p.name!='MANIFEST.json']};(out/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
 release=api(f'repos/{REPO}/releases/{request["releaseID"]}');assert release['draft']and release['name']=='Episode 1 — The Wrong Wing — Corrected','Unexpected release state'
 base=f'https://github.com/{REPO}/releases/download/{TAG}/'
 notes=f'''[Download the complete corrected Episode 1]({base}the-last-wing-ep01-the-wrong-wing-corrected.mp4)

68 seconds · native 1080 × 1920 · 30 FPS · H.264 / stereo AAC · synchronized English captions · stock English narrator and gentle station voice · original score and mechanical sound design.

The audience chooses before the outcome. Wangdoo's original Wing remains securely docked with its locks engaged for all 2,040 frames, including the opening. The claw grips an outer panel; the standard module approaches but never installs. The six-second A/B comment vote remains unresolved, and neither future outcome is animated.

The coordinated drone route, actual cover strike, physical Scout scan/cutaway/release/door/security chain, unstable Boost setup and supported harness/rail rescue replace the previous blocking. The organic Wangdoo and original mechanical Wing/astronaut assets remain byte-locked. The factory processes another collected module into an identical gray Wing.

[Complete editable source]({base}the-wrong-wing-corrected-editable-source.zip) · [Whole-episode contact sheet]({base}episode1-wrong-wing-contact-sheet-final.jpg) · [Continuous critical-motion samples and dense frames]({base}critical-motion-qa.zip) · [Actual model/action stills]({base}actual-model-and-action-previews.zip) · [Narration, subtitles and sound]({base}corrected-narration-and-sound.zip)

[Actual quality report]({base}quality-control-report.md) · [Detailed results]({base}quality-control-report.json) · [Reproduction and continuity]({base}reproduction-and-continuity.md) · [Credits and rights limits]({base}credits-and-licenses.md) · [Instagram caption]({base}instagram-caption.txt) · [Pinned AltWing comment]({base}pinned-altwing-comment.txt) · [SHA-256 manifest]({base}MANIFEST.json)

Render `{request['renderCommit']}` · Editable source/publication `{commit}` · [Actual render, geometry, browser and media checks](https://github.com/{REPO}/actions/runs/{request['renderRun']}). Sampled visual/triangle review is not exhaustive continuous collision certification; technical audio measurement is distinct from human listening. A/B means audience comments, not clickable MP4 branching. Existing mascot/reference-image rights limitations and the accepted exception remain explicit. No Episode 2 animation, live AltWing change, paid service or production-data write. Earlier branches, films and downloads remain preserved.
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
