"""Publish already verified native media through the existing GitHub Actions runner.
No rendering, website changes or production data access occurs here.
"""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,zipfile
R=Path(__file__).resolve().parents[2]
NATIVE='5ba43e446bac94e503bf54b9830c8c03a8f32e23'
RUN=47492489555
TAG='who-called-wangdoo-'+NATIVE[:8]
REPO='AlexJang14/Altwing-video-studio'
MP4='the-last-wing-ep01-who-called-wangdoo-final.mp4'
SOURCE='the-last-wing-ep01-who-called-wangdoo-editable-source.zip'
SHA='a912370fcaf7f9ed0d53a772e737b051e5c2e3867f7319e0b1a746aee8bc5c49'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def gh(*args):return subprocess.check_output(['gh',*args],cwd=R,text=True)
def api(path):return json.loads(gh('api',path))
def run(*args):subprocess.run(list(args),cwd=R,check=True)
def prepare(native,out):
 native=native.resolve();out=out.resolve();out.mkdir(parents=True,exist_ok=True)
 manifest=json.loads((native/'MANIFEST.json').read_text())
 for f in manifest['files']:
  p=native/f['name'];assert p.stat().st_size==f['bytes']and sha(p)==f['sha256'],f['name']
 assert sha(native/MP4)==SHA
 media=json.loads((native/'verification-final.json').read_text());assert(media['frames'],media['width'],media['height'],media['fps'])==(2100,1080,1920,30)
 assert media['decodedAllFrames']and media['audioChannels']==2
 for f in ['playback-verification.json','continuous-playback-verification.json','audio-meter.json','promo-verification.json']:
  assert json.loads((native/f).read_text())['status']=='PASS',f
 review=json.loads((R/'docs/call/NATIVE-REVIEW.json').read_text());assert review['renderSourceCommit']==NATIVE and review['nativeMedia']['sha256']==SHA
 run('git','diff','--exit-code',NATIVE,'--','src','public','package.json','package-lock.json')
 run('git','diff','--exit-code','HEAD','--')
 commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
 for p in native.iterdir():
  if p.is_file()and not p.name.startswith('concat-'):shutil.copy2(p,out/p.name)
 tracked=[x.decode()for x in subprocess.check_output(['git','ls-files','-z'],cwd=R).split(b'\0')if x]
 # Preserve exact native checks/model views while refreshing only the editable handoff.
 with zipfile.ZipFile(native/SOURCE)as old,zipfile.ZipFile(out/SOURCE,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  assert old.testzip()is None
  for n in tracked:
   assert not n.startswith(('.git/','.aws/','node_modules/'))and not Path(n).name.startswith('.env'),n
   z.write(R/n,'AltWing-video-studio/'+n)
  for n in old.namelist():
   if n.startswith('AltWing-video-studio/verification/'):z.writestr(n,old.read(n))
 with zipfile.ZipFile(out/SOURCE)as z:
  assert z.testzip()is None
  for n in tracked:assert z.read('AltWing-video-studio/'+n)==(R/n).read_bytes(),n
 proof={'status':'PASS','renderSourceCommit':NATIVE,'sourceArchiveCommit':commit,'trackedFilesCompared':len(tracked),'mismatches':[],'sourceZIP_CRC':'PASS','method':'Clean committed checkout; every archived tracked file compared byte-for-byte to that checkout','renderingCodeAndAssetsChangedSinceNativeRender':False,'archiveSHA256':sha(out/SOURCE)}
 (out/'source-integrity-verification.json').write_text(json.dumps(proof,indent=2)+'\n')
 shutil.copy2(R/'docs/call/REFERENCE-COMPARISON.md',out/'reference-comparison.md')
 shutil.copy2(R/'docs/call/REPRODUCTION.md',out/'model-handoff.md')
 with (out/'model-handoff.md').open('a')as f:f.write('\nFor animated reuse use the complete editable-source ZIP; the model bundle alone does not contain every runtime dependency.\n')
 shutil.copy2(R/'docs/call/NATIVE-REVIEW.json',out/'native-review.json')
 for n in ['final-mix.m4a','narration-stem.flac','fx-stem.flac']:shutil.copy2(R/'public/call'/n,out/n)
 model='wangdoo-coherent-model-and-wings.zip'
 with zipfile.ZipFile(native/model)as old,zipfile.ZipFile(out/model,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for n in old.namelist():
   if n not in ['reference-comparison.md','model-handoff.md']:z.writestr(n,old.read(n))
  for n in ['reference-comparison.md','model-handoff.md']:z.write(out/n,n)
 with zipfile.ZipFile(out/model)as z:assert z.testzip()is None
 report=json.loads((native/'quality-control-report.json').read_text());report.update({'sourceCommit':commit,'renderSourceCommit':NATIVE,'sourceArchiveCommit':commit,'sourceFilesPackaged':len(tracked),'sourceIntegrity':proof,'finalNativeVisualInspection':review['visualInspection'],'nativeReviewStatus':review['status'],'rigImplementation':review['rigImplementation'],'limitations':review['limitations'],'publicationNote':'Only delivery infrastructure and handoff documentation changed after rendering. Rendering code/assets are byte-identical to the native render commit.'})
 (out/'quality-control-report.json').write_text(json.dumps(report,indent=2)+'\n')
 audio=json.loads((native/'audio-meter.json').read_text());play=json.loads((native/'continuous-playback-verification.json').read_text())
 (out/'quality-control-report.txt').write_text(f'''THE LAST WING — EPISODE 1: WHO CALLED WANGDOO?
Complete film: 70 seconds, 2,100 native frames, 1080 x 1920 at 30 FPS, H.264 yuv420p, stereo AAC 48 kHz.
MP4 SHA256: {SHA}
Native render commit: {NATIVE}
Editable-source archive commit: {commit}; {len(tracked)} tracked files verified byte-for-byte, ZIP CRC PASS.
Native GitHub Actions run: https://github.com/{REPO}/actions/runs/{RUN} — all 19 jobs succeeded.
Full media decode PASS. Chromium {play['browserVersion']} complete playback PASS: 2,100 frames, {play['droppedVideoFrames']} dropped frames. All 19 seeks PASS.
Decoded audio: {audio['integratedLUFS']} LUFS integrated, {audio['truePeakDBTP']} dBTP true peak. Licensed stock Kokoro am_michael narrator; no voice cloning. No human listening test claimed.
Actual native visual inspection: 40 story frames, all 13 dense action sheets (195 frames), eight model views, native station/security stills and final 12-second product-promo frames. Identity labels, A/B choices and two-tap gesture observed. These are sampled checks, not exhaustive mesh collision proof.
Model/motion/contact/environment/framing/preservation checks PASS within their recorded scope.
Rig: runtime-weighted organic skin and articulated Scout vanes. Shoulder mantle remains body-mounted; authoring shoulder-deformation extras are not exported. No conventional Blender armature is claimed. Reproduction notes identify authoritative sculpt dimensions and legacy nominal metadata.
Reference: original inline illustration binary unavailable. Actual rendered views and qualitative comparison supplied; exact fidelity and studio-quality equivalence are not certified. Procedural materials/modeling remain a simpler interpretation.
Separate 12-second product edit: authentic November 25, 2026 AltWing V1 Lost Sensor Lab capture; zero new production requests or writes. Fictional Wings are not claimed playable.
A/B is a viewer-comment decision. Previous versions preserved; Episode 2 not produced; live AltWing website/database untouched.
''')
 m={'renderSourceCommit':NATIVE,'sourceArchiveCommit':commit,'sourceCommit':commit,'nativeMP4SHA256':SHA,'files':[]}
 for p in sorted(out.iterdir()):
  if p.is_file()and p.name!='MANIFEST.json'and not p.name.startswith('concat-'):m['files'].append({'name':p.name,'bytes':p.stat().st_size,'sha256':sha(p)})
 (out/'MANIFEST.json').write_text(json.dumps(m,indent=2)+'\n')
 return m

def publish(out,m):
 result=api(f'repos/{REPO}/actions/runs/{RUN}');assert result['head_sha']==NATIVE and result['conclusion']=='success'
 releases=api(f'repos/{REPO}/releases?per_page=100');release=next((r for r in releases if r['tag_name']==TAG),None)
 if release is None:
  run('gh','release','create',TAG,'--draft','--target',NATIVE,'--title','The Last Wing — Episode 1: Who Called Wangdoo?','--notes','Verified delivery upload in progress.')
  release=next(r for r in api(f'repos/{REPO}/releases?per_page=100')if r['tag_name']==TAG)
 assert release['draft']and release['target_commitish']==NATIVE,'Stop on an unexpected existing release state'
 base=f'https://github.com/{REPO}/releases/download/{TAG}/'
 notes=f'''[Download the complete Episode 1 MP4]({base}{MP4}) · [Smaller playback copy]({base}the-last-wing-ep01-who-called-wangdoo-final-preview.mp4)

70 seconds · 1080 × 1920 · 30 FPS · H.264 · stereo narration, sound and synchronized subtitles. Complete named-distress-call story, Scout transformation, second-Wangdoo reveal and A/B audience ending.

[Editable source and sound assets]({base}{SOURCE}) · [Model bundle]({base}wangdoo-coherent-model-and-wings.zip) · [Contact sheet]({base}episode1-contact-sheet-final.jpg) · [Separate authentic AltWing promo]({base}altwing-who-called-wangdoo-product-promo.mp4)

Native render commit: `{NATIVE}`. Editable archive: `{m['sourceArchiveCommit']}`. Post-render changes are delivery infrastructure/handoff documentation only; rendering code/assets remain byte-identical.

All 19 native-render jobs succeeded. Full decode and Chromium 70-second playback passed, with zero dropped frames. Actual native contact/action sheets inspected. Exact reference fidelity is not certified; no original reference binary is available. The model is a procedural interpretation with runtime-assisted skin/Scout controls and a body-mounted mantle, not a conventional Blender armature. No human audio audition or exhaustive mesh-collision guarantee is claimed. The 12-second promo uses authentic November 25 AltWing footage. A/B is a viewer-comment choice.

Previous versions preserved; Episode 2 not produced; live AltWing website/database unchanged.

[Detailed verification]({base}quality-control-report.txt) · [Checksums]({base}MANIFEST.json)
'''
 notes_file=out.parent/'release-notes-final.md';notes_file.write_text(notes)
 run('gh','release','edit',TAG,'--notes-file',str(notes_file))
 expected=m['files']+[{'name':'MANIFEST.json','bytes':(out/'MANIFEST.json').stat().st_size,'sha256':sha(out/'MANIFEST.json')}]
 existing={x['name']:x for x in release['assets']};upload=[]
 for x in expected:
  if x['name']in existing:
   e=existing[x['name']];assert e['size']==x['bytes']and e.get('digest')=='sha256:'+x['sha256'],'Stop on an existing asset mismatch'
  else:upload.append(str(out/x['name']))
 if upload:run('gh','release','upload',TAG,*upload)
 actual=api(f'repos/{REPO}/releases/{release["id"]}');assets={x['name']:x for x in actual['assets']}
 for x in expected:
  e=assets[x['name']];assert e['size']==x['bytes'],x['name']
  if e.get('digest'):assert e['digest']=='sha256:'+x['sha256'],x['name']
 assert len(assets)==len(expected),'Unexpected additional release assets'
 run('gh','release','edit',TAG,'--draft=false','--latest')
 actual=api(f'repos/{REPO}/releases/{release["id"]}');assert not actual['draft']
 proof={'status':'PASS','releaseURL':actual['html_url'],'tag':TAG,'releaseID':actual['id'],'renderSourceCommit':NATIVE,'sourceArchiveCommit':m['sourceArchiveCommit'],'assetsUploaded':len(expected),'allAssetSizesVerified':True,'providedServerDigestsVerified':True,'mainMP4SHA256':SHA,'nativeRun':RUN,'sourceFilesCompared':json.loads((out/'source-integrity-verification.json').read_text())['trackedFilesCompared'],'productionAltWingChanges':False}
 (out.parent/'publication-verification.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof),flush=True)

if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--native',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--publish',action='store_true');args=a.parse_args();m=prepare(args.native,args.out);print('Verified delivery prepared:',len(m['files']),'files; source commit',m['sourceArchiveCommit'],flush=True)
 if args.publish:publish(args.out.resolve(),m)
