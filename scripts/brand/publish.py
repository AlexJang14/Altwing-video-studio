"""Publish the exact inspected edits. Packages source; never rerenders film or touches Sites."""
from pathlib import Path
from urllib.request import Request,urlopen
import subprocess,json,hashlib,zipfile,shutil,argparse
R=Path(__file__).resolve().parents[2];REPO='AlexJang14/Altwing-video-studio';TAG='ep01-altwing-brand-integration-v1'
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
 with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for n in selected:
   assert not Path(n).name.startswith('.env');z.write(R/n,'AltWing-brand-integration/'+n)
  z.write(native,'AltWing-brand-integration/input/'+NATIVE_NAME)
  z.writestr('AltWing-brand-integration/SOURCE-REVISION.json',json.dumps({'sourceCommit':commit,'nativeRenderCommit':'5ba43e446bac94e503bf54b9830c8c03a8f32e23','baseFilmSHA256':NATIVE_SHA,'completeEarlier3DSource':'https://github.com/'+REPO+'/releases/tag/who-called-wangdoo-5ba43e44','scope':'Complete editable 2D changes, product captures, voice assets and exact encoded base film; previous 3D project preserved separately'},indent=2)+'\n')
 with zipfile.ZipFile(source)as z:
  assert z.testzip()is None
  for n in selected:assert z.read('AltWing-brand-integration/'+n)==(R/n).read_bytes(),n
  assert hashlib.sha256(z.read('AltWing-brand-integration/input/'+NATIVE_NAME)).hexdigest()==NATIVE_SHA
 integrity={'status':'PASS','sourceCommit':commit,'trackedFilesCompared':len(selected),'mismatches':[],'ZIP_CRC':'PASS','encodedBaseSHA256':NATIVE_SHA,'sourceZIP_SHA256':sha(source),'renderingPerformedDuringPublication':False}
 (out/'source-integrity-verification.json').write_text(json.dumps(integrity,indent=2)+'\n')
 manifest={'sourceCommit':commit,'nativeBaseSHA256':NATIVE_SHA,'files':[{'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)}for p in sorted(out.iterdir())if p.is_file()and p.name!='MANIFEST.json']}
 (out/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n');return out,manifest
def publish(out,m):
 releases=api(f'repos/{REPO}/releases?per_page=100&release_check={m["sourceCommit"]}');release=next((r for r in releases if r['tag_name']==TAG),None)
 if release is None:
  release=json.loads(command('gh','api','--method','POST',f'repos/{REPO}/releases','-f','tag_name='+TAG,'-f','target_commitish='+m['sourceCommit'],'-F','draft=true','-f','name=Episode 1 — AltWing Branded Edition + Meet Wangdoo Promo','-f','body=Verified asset upload in progress.'))
 assert release['draft'],'Stop: release is already public'
 if release['target_commitish']!=m['sourceCommit']:
  assert not release['assets'],'Stop: a different source revision already has uploaded assets'
  # An empty unpublished draft may follow the corrected publication-only revision.
  release=json.loads(command('gh','api','--method','PATCH',f'repos/{REPO}/releases/{release["id"]}','-f','target_commitish='+m['sourceCommit']))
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
 notes_path=out.parent/'release-notes.md';notes_path.write_text(notes);command('gh','release','edit',TAG,'--notes-file',str(notes_path))
 expected=m['files']+[{'name':'MANIFEST.json','bytes':(out/'MANIFEST.json').stat().st_size,'sha256':sha(out/'MANIFEST.json')}];existing={a['name']:a for a in release['assets']};missing=[]
 for f in expected:
  if f['name']in existing:
   a=existing[f['name']];assert a['size']==f['bytes']and a.get('digest')=='sha256:'+f['sha256'],'Existing asset mismatch'
  else:missing.append(str(out/f['name']))
 if missing:command('gh','release','upload',TAG,*missing)
 actual=api(f'repos/{REPO}/releases/{release["id"]}');assets={x['name']:x for x in actual['assets']};assert len(assets)==len(expected)
 for f in expected:
  a=assets[f['name']];assert a['size']==f['bytes']
  if a.get('digest'):assert a['digest']=='sha256:'+f['sha256']
 command('gh','release','edit',TAG,'--draft=false','--latest');actual=api(f'repos/{REPO}/releases/{release["id"]}');assert not actual['draft']
 receipt={'status':'PASS','sourceCommit':m['sourceCommit'],'releaseURL':actual['html_url'],'releaseID':actual['id'],'assets':len(expected),'assetSizesVerified':True,'providedServerDigestsVerified':True,'noRenderingDuringPublication':True,'liveAltWingChanges':False}
 (out.parent/'publication-verification.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--publish',action='store_true');args=p.parse_args();out,m=prepare();print('Verified package prepared',len(m['files']),'files',flush=True)
 if args.publish:publish(out,m)
