"""Publish the exact inspected Wing City movie and editable Remotion source."""
from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import quote
import subprocess,json,hashlib,zipfile,datetime,os,shutil
R=Path(__file__).resolve().parents[2];REPO='AlexJang14/Altwing-video-studio';TAG='ep01-wing-city-v1'
def command(*a):return subprocess.check_output(list(a),cwd=R,text=True)
def api(p):return json.loads(command('gh','api',p))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 q=json.loads((R/'docs/wing-city/PUBLISH-REQUEST.json').read_text());review=json.loads((R/'docs/wing-city/FINAL-REVIEW.json').read_text())
 assert review['fullFilmExists']and review['fullEpisodeInspected']and review['finalContactSheetInspected']and review['actualMotionClipsInspected']
 assert not command('git','diff','HEAD','--'),'Publish only clean committed source'
 commit=command('git','rev-parse','HEAD').strip();src=R/'work/wing-city/deliverables';out=R/'work/wing-city/publication';out.mkdir(parents=True,exist_ok=True)
 for f in review['files']:
  p=src/f['file'];assert p.is_file()and p.stat().st_size==f['bytes']and sha(p)==f['sha256'],f['file']
 media=json.loads((src/'verification-final.json').read_text());assert media['width']==1080 and media['height']==1920 and media['frames']==1950 and media['decodedAllFrames']
 for p in src.iterdir():
  if p.is_file()and p.suffix in ['.mp4','.jpg','.png','.json']:shutil.copy2(p,out/p.name)
 for f,name in [('public/wing-city/captions.srt','wing-city-captions.srt'),('public/wing-city/narration-script.txt','narration-script.txt'),('docs/wing-city/FINAL-REVIEW.json','quality-control-report.json'),('docs/wing-city/QUALITY-CONTROL.md','quality-control-report.md'),('docs/wing-city/README.md','reproduction-instructions.md'),('docs/wing-city/CREDITS.md','credits-and-limitations.md'),('docs/wing-city/INSTAGRAM-CAPTION.txt','instagram-caption.txt'),('docs/wing-city/YOUTUBE-SHORTS.txt','youtube-shorts-caption.txt')]:shutil.copy2(R/f,out/name)
 tracked=command('git','ls-files').splitlines();assert not any(n.startswith('roblox-reboot/')for n in tracked)
 assert not any(Path(n).name.startswith('.env')for n in tracked)
 stamp=tuple(datetime.datetime.fromtimestamp(int(command('git','show','-s','--format=%ct','HEAD')),datetime.timezone.utc).timetuple())[:6]
 source=out/'wing-city-editable-source.zip'
 with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for n in tracked:
   e=zipfile.ZipInfo('AltWing-video-studio/'+n,date_time=stamp);e.create_system=3;e.external_attr=0o100644<<16;z.writestr(e,(R/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
  z.writestr('AltWing-video-studio/SOURCE-REVISION.json',json.dumps({'sourceCommit':commit,'renderCommit':q['renderCommit'],'renderRun':q['renderRun'],'baseline':'3cd235a99fab409f3ef02696954bd0e8d838dc21','engine':'Remotion/Three.js','RobloxUsed':False},indent=2))
 with zipfile.ZipFile(source)as z:
  assert z.testzip()is None
  for n in tracked:assert z.read('AltWing-video-studio/'+n)==(R/n).read_bytes(),n
 with zipfile.ZipFile(out/'wing-city-motion-review.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  folder=R/'work/wing-city/action-review-final'
  for p in sorted(folder.iterdir()):
   if p.is_file()and(p.suffix=='.mp4'or p.name=='critical-motion-clips.json'):z.write(p,p.name)
 integrity={'status':'PASS','sourceCommit':commit,'trackedFilesCompared':len(tracked),'ZIP_CRC':'PASS','sourceZIP_SHA256':sha(source),'noRobloxProjectFiles':True,'renderingDuringPublication':False};(out/'source-integrity-verification.json').write_text(json.dumps(integrity,indent=2)+'\n')
 manifest={'sourceCommit':commit,'renderCommit':q['renderCommit'],'renderRun':q['renderRun'],'files':[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)}for p in sorted(out.iterdir())if p.is_file()and p.name!='MANIFEST.json']};(out/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
 release=api(f'repos/{REPO}/releases/{q["releaseID"]}');assert release['draft']and release['tag_name']==TAG
 base=f'https://github.com/{REPO}/releases/download/{TAG}/'
 body=f'''[Download the complete WING CITY episode]({base}the-last-wing-ep01-wing-city-final.mp4)

65 seconds · native 1080 × 1920 · 30 FPS · H.264 / stereo AAC · Remotion and Three.js · stock conversational English narration · original score/effects · short synchronized captions.

A colorful city promises everyone the perfect Wing, yet every visitor leaves with the same gray replacement. Wangdoo and his explorer answer a distress message. Scout reveals a real hidden switch; the explorer opens the industrial entrance. A drone forces both companions behind shared cover. They find a wingless captive, then a magnetic restraint catches Wangdoo's independent back Wing. The factory exposes the city's secret. A reserved empty slot bears his name. Neither emergency choice is selected; no Wing is removed or installed before the countdown cuts to black.

[Complete editable Remotion source]({base}wing-city-editable-source.zip) · [Whole-film contact sheet]({base}episode1-wing-city-contact-sheet-final.jpg) · [Actual continuous action clips]({base}wing-city-motion-review.zip) · [Captions]({base}wing-city-captions.srt) · [QA report]({base}quality-control-report.md) · [Detailed evidence]({base}quality-control-report.json) · [Credits and limitations]({base}credits-and-limitations.md) · [Reproduction instructions]({base}reproduction-instructions.md) · [File hashes]({base}MANIFEST.json)

[Actual render and checks](https://github.com/{REPO}/actions/runs/{q['renderRun']}). Render source `{q['renderCommit']}`; editable delivery `{commit}`. Wangdoo's approved organic mesh, face, natural flippers and proportions are preserved. His compact mechanical Wing remains a separate back-only attachment. Earlier movie releases and the canceled Roblox branch remain preserved; no Roblox runtime or project files are used in this revision.

The new attachment supplied a written reference brief, not an accessible Instagram recording. No claim of reviewing the absent reference or copying its assets is made. Actual media decoding/browser playback and per-frame/sampled geometry checks are distinguished from subjective appeal, human listening and exhaustive collision certification. Existing reference-image rights uncertainty and its accepted exception remain documented, without new third-party clearance claims.

Everyone has their own wings. Find your own engineering direction at https://altwing.org. The city and Wing powers are fiction, not website gameplay features. No live website/database/DNS change, paid generation service or Episode 2.
'''
 payload={'tag_name':TAG,'target_commitish':commit,'name':'Episode 1 — Wing City','body':body,'draft':True,'prerelease':False};f=out.parent/'release-payload.json';f.write_text(json.dumps(payload));command('gh','api','--method','PATCH',f'repos/{REPO}/releases/{release["id"]}','--input',str(f))
 expected=manifest['files']+[{'name':'MANIFEST.json','bytes':(out/'MANIFEST.json').stat().st_size,'sha256':sha(out/'MANIFEST.json')}];existing={a['name']:a for a in release['assets']}
 class NoRedirect(HTTPRedirectHandler):
  def redirect_request(self,*a,**k):return None
 for item in expected:
  p=out/item['name']
  if p.name in existing:
   a=existing[p.name];assert a['size']==item['bytes']and a.get('digest')=='sha256:'+item['sha256'];continue
  req=Request(f'https://uploads.github.com/repos/{REPO}/releases/{release["id"]}/assets?name='+quote(p.name),data=p.read_bytes(),headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/octet-stream','Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'AltWing-Verified-Delivery'},method='POST')
  with build_opener(NoRedirect).open(req,timeout=300)as response:a=json.load(response)
  assert a['size']==item['bytes']
  if a.get('digest'):assert a['digest']=='sha256:'+item['sha256']
  print('Uploaded and verified',p.name,flush=True)
 actual=api(f'repos/{REPO}/releases/{release["id"]}');assets={a['name']:a for a in actual['assets']};assert len(assets)==len(expected)
 for item in expected:
  a=assets[item['name']];assert a['size']==item['bytes']
  if a.get('digest'):assert a['digest']=='sha256:'+item['sha256']
 payload.update({'draft':False,'make_latest':'true'});f.write_text(json.dumps(payload));release=json.loads(command('gh','api','--method','PATCH',f'repos/{REPO}/releases/{release["id"]}','--input',str(f)));assert not release['draft']
 (out.parent/'publication-verification.json').write_text(json.dumps({'status':'PASS_UPLOAD_METADATA','releaseURL':release['html_url'],'releaseID':release['id'],'sourceCommit':commit,'assets':expected,'productionSiteChanged':False},indent=2)+'\n');print('Published',release['html_url'],flush=True)
if __name__=='__main__':main()
