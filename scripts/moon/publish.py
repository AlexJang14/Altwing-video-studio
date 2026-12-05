"""Package and publish the exact inspected new film; never render or touch Sites."""
from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import quote
import subprocess,json,hashlib,zipfile,datetime,os,shutil
R=Path(__file__).resolve().parents[2];REPO='AlexJang14/Altwing-video-studio';TAG='ep01-the-moon-opened-v1'
def command(*args):return subprocess.check_output(list(args),cwd=R,text=True)
def api(path):return json.loads(command('gh','api',path))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 request=json.loads((R/'docs/moon/PUBLISH-REQUEST.json').read_text());review=json.loads((R/'docs/moon/FINAL-REVIEW.json').read_text())
 assert review['technicalAndSampledVisualReviewComplete'] and review['fullFilmExists']
 assert not command('git','diff','HEAD','--'),'Tracked source checkout is not clean'
 commit=command('git','rev-parse','HEAD').strip();src=R/'work/moon/deliverables';out=R/'work/moon/publication';out.mkdir(parents=True,exist_ok=True)
 for expected in review['files']:
  file=src/expected['file'];assert file.exists() and sha(file)==expected['sha256'] and file.stat().st_size==expected['bytes'],expected['file']
 for file in src.iterdir():
  if file.is_file() and file.suffix in ['.mp4','.jpg','.png','.json','.srt']:shutil.copy2(file,out/file.name)
 for source,target in [('public/moon/narration.srt','episode1-narration.srt'),('docs/moon/FINAL-REVIEW.json','quality-control-report.json'),('docs/moon/README.md','reproduction-and-limitations.md'),('docs/moon/LICENSES.md','credits-and-licenses.md'),('docs/moon/instagram-caption.txt','instagram-caption.txt'),('docs/moon/pinned-comment.txt','pinned-comment.txt'),('docs/moon/episode2-continuity.md','episode2-branch-notes.md'),('public/moon/wangdoo-moon-hero.glb','wangdoo-moon-hero.glb'),('public/moon/wangdoo-moon-hero.blend','wangdoo-moon-hero.blend'),('public/brand-integration/capture-provenance.json','product-capture-provenance.json')]:shutil.copy2(R/source,out/target)
 for source,target in [('docs/moon/CHARACTER-REFERENCE-REVIEW.md','character-reference-review.md'),('docs/moon/QUALITY-CONTROL.md','quality-control-report.md')]:shutil.copy2(R/source,out/target)
 # Complete tracked editable studio, including all transitive model/asset inputs.
 # Exclude old encoded deliveries, not source, notices, references or new assets.
 files=[n for n in command('git','ls-files').splitlines() if not n.startswith('deliverables/')]
 assert not any(Path(n).name.startswith('.env') for n in files)
 source=out/'the-moon-opened-complete-editable-source.zip'
 stamp=tuple(datetime.datetime.fromtimestamp(int(command('git','show','-s','--format=%ct','HEAD')),datetime.timezone.utc).timetuple())[:6]
 with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
  for name in files:
   entry=zipfile.ZipInfo('AltWing-video-studio/'+name,date_time=stamp);entry.create_system=3;entry.external_attr=0o100644<<16
   archive.writestr(entry,(R/name).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
  archive.writestr('AltWing-video-studio/SOURCE-REVISION.json',json.dumps({'sourceCommit':commit,'renderCommit':request['renderCommit'],'renderRun':request['renderRun'],'scope':'Complete tracked source, all required assets and earlier source versions; old encoded deliveries excluded'},indent=2))
 with zipfile.ZipFile(source) as archive:
  assert archive.testzip() is None
  for name in files:assert archive.read('AltWing-video-studio/'+name)==(R/name).read_bytes(),name
 integrity={'status':'PASS','sourceCommit':commit,'trackedFilesCompared':len(files),'ZIP_CRC':'PASS','sourceZIP_SHA256':sha(source),'renderingDuringPublication':False}
 (out/'source-integrity-verification.json').write_text(json.dumps(integrity,indent=2)+'\n')
 manifest={'sourceCommit':commit,'renderCommit':request['renderCommit'],'renderRun':request['renderRun'],'finishingRun':request.get('sourceArtifactRun'),'files':[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(out.iterdir()) if p.is_file() and p.name!='MANIFEST.json']}
 (out/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
 release=api(f'repos/{REPO}/releases/{request["releaseID"]}');assert release['draft'] and release['name']=='Episode 1 — The Moon Opened','Unexpected release state'
 base=f'https://github.com/{REPO}/releases/download/{TAG}/'
 notes=f'''[Download the complete 74-second Episode 1]({base}the-last-wing-ep01-the-moon-opened-final.mp4)

1080 × 1920, 30 FPS, H.264, stereo AAC, stock American English narration, original synthesized score/foley, synchronized subtitles and an unresolved A/B comment-vote ending.

[20-second AltWing promotional edit]({base}meet-wangdoo-moon-opened-altwing-promo.mp4) · [Complete editable source]({base}the-moon-opened-complete-editable-source.zip) · [Contact sheet]({base}episode1-moon-contact-sheet-final.jpg) · [New Wangdoo GLB]({base}wangdoo-moon-hero.glb) · [Blender project]({base}wangdoo-moon-hero.blend)

New conventional skinned character, recessed core and physically articulated Scout/Boost panels. Actual rendered Moon/cockpit/ship/mechanism source and three exported Moon environment states are included. NASA LRO/LOLA and Blue Marble imagery is credited; the lunar prison is fictional and no NASA endorsement is implied. Genuine AltWing product clips retain their capture provenance; no live Site/database changes or new student submissions were made.

The named original reference WebP was unavailable as a binary. No literal side-by-side, exact fidelity or studio-equivalent CGI claim is made. Neutral model views and actual whole-film/action samples were inspected; finite-frame/marker checks are not exhaustive mesh-collision proof. Full-file decoding and continuous Chromium playback are recorded separately from visual judgment and unperformed human audio audition. Previous episodes/releases are preserved; Episode 2 was not produced.

Render commit `{request['renderCommit']}` · Source/publication commit `{commit}` · [Actual render run](https://github.com/{REPO}/actions/runs/{request['renderRun']}).

All thirty native sections and the main film's decode/playback/audio checks completed. That run then failed at its separate promo step because the reduced FFmpeg build lacked editing filters. [The corrective finishing run](https://github.com/{REPO}/actions/runs/{request.get('sourceArtifactRun',request['renderRun'])}) uses full FFmpeg for the promo and preserves the main film byte for byte; no 3D rerender is hidden by the recovery.

[Quality report]({base}quality-control-report.json) · [Reproduction and limits]({base}reproduction-and-limitations.md) · [Credits]({base}credits-and-licenses.md) · [SHA-256 manifest]({base}MANIFEST.json)
'''
 payload={'tag_name':TAG,'target_commitish':commit,'name':release['name'],'body':notes,'draft':True,'prerelease':False};file=out.parent/'release-payload.json';file.write_text(json.dumps(payload))
 release=json.loads(command('gh','api','--method','PATCH',f'repos/{REPO}/releases/{release["id"]}','--input',str(file)));assert release['tag_name']==TAG and release['draft']
 expected=manifest['files']+[{'name':'MANIFEST.json','bytes':(out/'MANIFEST.json').stat().st_size,'sha256':sha(out/'MANIFEST.json')}]
 existing={a['name']:a for a in release['assets']}
 class NoRedirect(HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):return None
 for item in expected:
  path=out/item['name']
  if item['name'] in existing:
   asset=existing[item['name']];assert asset['size']==item['bytes'] and asset.get('digest')=='sha256:'+item['sha256'];continue
  endpoint=f'https://uploads.github.com/repos/{REPO}/releases/{release["id"]}/assets?name='+quote(path.name)
  req=Request(endpoint,data=path.read_bytes(),headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/octet-stream','Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'AltWing-Verified-Delivery'},method='POST')
  with build_opener(NoRedirect).open(req,timeout=300) as response:asset=json.load(response)
  assert asset['size']==item['bytes']
  if asset.get('digest'):assert asset['digest']=='sha256:'+item['sha256']
  print('Uploaded and verified',path.name,flush=True)
 actual=api(f'repos/{REPO}/releases/{release["id"]}');assets={a['name']:a for a in actual['assets']};assert len(assets)==len(expected)
 for item in expected:
  asset=assets[item['name']];assert asset['size']==item['bytes']
  if asset.get('digest'):assert asset['digest']=='sha256:'+item['sha256']
 payload.update({'draft':False,'make_latest':'true'});file.write_text(json.dumps(payload));release=json.loads(command('gh','api','--method','PATCH',f'repos/{REPO}/releases/{release["id"]}','--input',str(file)));assert not release['draft'] and release['tag_name']==TAG
 (out.parent/'publication-verification.json').write_text(json.dumps({'status':'PASS','releaseURL':release['html_url'],'releaseID':release['id'],'sourceCommit':commit,'assets':expected,'productionSiteChanged':False,'rerendered':False},indent=2)+'\n')
 print('Published',release['html_url'],flush=True)
if __name__=='__main__':main()
