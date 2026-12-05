"""Publish the exact inspected edits. Packages source; never rerenders film or touches Sites."""
from pathlib import Path
from urllib.request import Request,urlopen,build_opener,HTTPRedirectHandler
import subprocess,json,hashlib,zipfile,shutil,argparse,datetime,os
from urllib.parse import quote
R=Path(__file__).resolve().parents[2];REPO='AlexJang14/Altwing-video-studio';TAG='ep01-altwing-brand-integration-v1'
RELEASE_ID=470471922  # This task's verified empty draft; no previous published release is edited.
NATIVE_SHA='a912370fcaf7f9ed0d53a772e737b051e5c2e3867f7319e0b1a746aee8bc5c49';NATIVE_NAME='the-last-wing-ep01-who-called-wangdoo-final.mp4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def command(*args):return subprocess.check_output(list(args),cwd=R,text=True)
def api(path):return json.loads(command('gh','api',path))
def prepare():
 tracked=command('git','ls-files').splitlines();commit=command('git','rev-parse','HEAD').strip();assert not command('git','diff','HEAD','--'),'Stop: tracked checkout is not clean'
 src=R/'deliverables/brand';out=R/'work/brand/publication';out.mkdir(parents=True,exist_ok=True)
 proof=json.loads((src/'brand-verification.json').read_text());browser=json.loads((src/'browser-playback-verification.json').read_text())
 assert proof['status'].startswith('PASS')and proof['visualInspection']['status']=='PASS for listed sampled checks'and browser['status']=='PASS'
 for f in proof['files']:
  p=src/f['file'];assert p.stat().st_size==f['bytes']and sha(p)==f['sha256'],f['file']
  b=next(x for x in browser['results']if x['file']==f['file']);assert b['status']=='PASS'and b['mediaSHA256']==f['sha256']
 for p in src.iterdir():
  if p.is_file():shutil.copy2(p,out/p.name)
 for n in ['altwing-homepage-capture.mp4','altwing-find-my-wing-capture.mp4','altwing-lost-sensor-capture.mp4','capture-provenance.json']:shutil.copy2(R/'public/brand-integration'/n,out/n)
 shutil.copy2(R/'docs/brand/README.md',out/'changes-and-reproduction.md')
 shutil.copy2(R/'docs/brand/instagram-caption.txt',out/'instagram-caption.txt');shutil.copy2(R/'docs/brand/pinned-comment.txt',out/'pinned-comment.txt')
 # Bundle the exact encoded input so this handoff can recreate the 2D edits independently.
 native=R/'input'/NATIVE_NAME
 if not native.exists():native=R/'work/call/github-native-deliverables'/NATIVE_NAME
 if not native.exists():
  native=R/'work/brand'/NATIVE_NAME
  url=f'https://github.com/{REPO}/releases/download/who-called-wangdoo-5ba43e44/{NATIVE_NAME}'
  with urlopen(Request(url,headers={'User-Agent':'AltWing-Verified-Source-Handoff'}),timeout=120)as response:native.write_bytes(response.read())
 assert sha(native)==NATIVE_SHA,'Stop: native input differs'
 source=out/'altwing-brand-integration-editable-source.zip'
 selected=[n for n in tracked if n.startswith(('scripts/brand/','docs/brand/','public/brand-integration/'))or n in ['public/fonts/DejaVuSans.ttf','public/fonts/DejaVuSans-Bold.ttf','public/fonts/LICENSE.txt','docs/call/LICENSES.md']]
 stamp=tuple(datetime.datetime.fromtimestamp(int(command('git','show','-s','--format=%ct','HEAD').strip()),datetime.timezone.utc).timetuple())[:6]
 with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  def add(name,data):
   entry=zipfile.ZipInfo('AltWing-brand-integration/'+name,date_time=stamp);entry.create_system=3;entry.external_attr=0o100644<<16
   z.writestr(entry,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
  for n in selected:
   assert not Path(n).name.startswith('.env');add(n,(R/n).read_bytes())
  add('input/'+NATIVE_NAME,native.read_bytes())
  add('SOURCE-REVISION.json',(json.dumps({'sourceCommit':commit,'nativeRenderCommit':'5ba43e446bac94e503bf54b9830c8c03a8f32e23','baseFilmSHA256':NATIVE_SHA,'completeEarlier3DSource':'https://github.com/'+REPO+'/releases/tag/who-called-wangdoo-5ba43e44','scope':'Complete editable 2D changes, product captures, voice assets and exact encoded base film; previous 3D project preserved separately'},indent=2)+'\n').encode())
 with zipfile.ZipFile(source)as z:
  assert z.testzip()is None
  for n in selected:assert z.read('AltWing-brand-integration/'+n)==(R/n).read_bytes(),n
  assert hashlib.sha256(z.read('AltWing-brand-integration/input/'+NATIVE_NAME)).hexdigest()==NATIVE_SHA
 integrity={'status':'PASS','sourceCommit':commit,'trackedFilesCompared':len(selected),'mismatches':[],'ZIP_CRC':'PASS','encodedBaseSHA256':NATIVE_SHA,'sourceZIP_SHA256':sha(source),'renderingPerformedDuringPublication':False}
 (out/'source-integrity-verification.json').write_text(json.dumps(integrity,indent=2)+'\n')
 manifest={'sourceCommit':commit,'nativeBaseSHA256':NATIVE_SHA,'files':[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)}for p in sorted(out.iterdir())if p.is_file()and p.name!='MANIFEST.json']}
 (out/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n');return out,manifest
def publish(out,m):
 release=api(f'repos/{REPO}/releases/{RELEASE_ID}')
 assert release['name']=='Episode 1 — AltWing Branded Edition + Meet Wangdoo Promo','Stop on an unexpected release identity'
 assert release['draft'],'Stop: release is already public'
 if release['target_commitish']!=m['sourceCommit']or release['tag_name']!=TAG:
  assert not release['assets'],'Stop: a different source revision already has uploaded assets'
  release=json.loads(command('gh','api','--method','PATCH',f'repos/{REPO}/releases/{RELEASE_ID}','-f','tag_name='+TAG,'-f','target_commitish='+m['sourceCommit']))
 assert release['draft']and release['target_commitish']==m['sourceCommit'],'Stop on an unexpected existing release state'
 base=f'https://github.com/{REPO}/releases/download/{TAG}/'
 notes=f'''[Download the full 70-second branded episode]({base}the-last-wing-ep01-altwing-branded-final.mp4)

[Download the separate 20-second Meet Wangdoo promotional Reel]({base}meet-wangdoo-discover-your-wing-promo.mp4)

Both are 1080 × 1920, 30 FPS, H.264 with stereo audio. The main story, Wangdoo design, Scout deployment, second-Wangdoo reveal and matching final greeting are preserved. The main film's decoded audio exactly matches the previous final. No 3D scenes were rerendered.

[Editable source, graphics, narration and exact base film]({base}altwing-brand-integration-editable-source.zip) · [Episode contact sheet]({base}episode1-altwing-branded-contact-sheet.jpg) · [Promo contact sheet]({base}meet-wangdoo-promo-contact-sheet.jpg) · [Marketing review]({base}marketing-quality-review.md)

Authentic homepage, Find My Wing and Lost Sensor footage uses the unchanged published production frontend served through a TLS-verifying loopback capture mirror, after direct Chromium navigation hit a certificate trust error. Capture provenance and all three product clips are included. DNT/GPC/opt-out and request blocking prevented production APIs, private-page access and submissions. Fictional Wing powers are not website abilities.

Both actual files fully decoded and completed real-time Chromium playback. Sampled actual exported frames and phone-size frames were inspected. No human audio audition or measured audience-conversion result is claimed. Social interface layouts vary.

Source commit: `{m['sourceCommit']}`. Previous films and their complete 3D source remain available. Live AltWing website/database untouched; Episode 2 not produced.

[Changes and reproduction]({base}changes-and-reproduction.md) · [Verification]({base}brand-verification.json) · [Browser results]({base}browser-playback-verification.json) · [Checksums]({base}MANIFEST.json)
'''
 notes_path=out.parent/'release-notes.md';notes_path.write_text(notes)
 payload_path=out.parent/'release-payload.json';payload={'tag_name':TAG,'target_commitish':m['sourceCommit'],'name':release['name'],'body':notes,'draft':True,'prerelease':False};payload_path.write_text(json.dumps(payload))
 release=json.loads(command('gh','api','--method','PATCH',f'repos/{REPO}/releases/{RELEASE_ID}','--input',str(payload_path)))
 assert release['tag_name']==TAG and release['draft']
 expected=m['files']+[{'name':'MANIFEST.json','bytes':(out/'MANIFEST.json').stat().st_size,'sha256':sha(out/'MANIFEST.json')}];existing={a['name']:a for a in release['assets']};missing=[]
 for f in expected:
  if f['name']in existing:
   a=existing[f['name']];assert a['size']==f['bytes']and a.get('digest')=='sha256:'+f['sha256'],'Existing asset mismatch'
  else:missing.append(str(out/f['name']))
 for file in missing:
  # gh api --hostname prepends api. to this special upload host; use its exact REST URL.
  class NoRedirect(HTTPRedirectHandler):
   def redirect_request(self,*args,**kwargs):return None
  endpoint=f'https://uploads.github.com/repos/{REPO}/releases/{RELEASE_ID}/assets?name='+quote(Path(file).name)
  request=Request(endpoint,data=Path(file).read_bytes(),headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/octet-stream','Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'AltWing-Verified-Delivery'},method='POST')
  with build_opener(NoRedirect).open(request,timeout=180)as response:asset=json.load(response)
  assert asset['size']==Path(file).stat().st_size
  if asset.get('digest'):assert asset['digest']=='sha256:'+sha(Path(file))
  print('Uploaded and verified',Path(file).name,flush=True)
 actual=api(f'repos/{REPO}/releases/{release["id"]}');assets={x['name']:x for x in actual['assets']};assert len(assets)==len(expected)
 for f in expected:
  a=assets[f['name']];assert a['size']==f['bytes']
  if a.get('digest'):assert a['digest']=='sha256:'+f['sha256']
 payload.update({'draft':False,'make_latest':'true'});payload_path.write_text(json.dumps(payload));actual=json.loads(command('gh','api','--method','PATCH',f'repos/{REPO}/releases/{RELEASE_ID}','--input',str(payload_path)));assert not actual['draft']and actual['tag_name']==TAG
 receipt={'status':'PASS','sourceCommit':m['sourceCommit'],'releaseURL':actual['html_url'],'releaseID':actual['id'],'assets':len(expected),'assetSizesVerified':True,'providedServerDigestsVerified':True,'noRenderingDuringPublication':True,'liveAltWingChanges':False}
 (out.parent/'publication-verification.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--publish',action='store_true');args=p.parse_args();out,m=prepare();print('Verified package prepared',len(m['files']),'files',flush=True)
 if args.publish:publish(out,m)
