"""Package only the actual complete verified episode and editable source."""
from pathlib import Path
import subprocess,json,zipfile,shutil,hashlib
R=Path(__file__).resolve().parents[2];O=R/'work/duality/deliverables';P=R/'public/duality';D=R/'docs/duality'
def read(p):return json.loads((R/p).read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
v=read('work/duality/deliverables/verification-final.json');m=read('work/duality/motion-validation.json');face=read('work/duality/face-validation.json');pres=read('work/duality/preservation-validation.json');review=read('docs/duality/PREVIEW-REVIEW.json');play=read('work/duality/deliverables/playback-verification.json');continuous=read('work/duality/deliverables/continuous-playback-verification.json');meter=read('work/duality/deliverables/audio-meter.json');model=read('docs/duality/MODEL-VERIFICATION.json');offering=read('work/duality/offering-validation.json')
assert all(x['status']=='PASS' for x in [m,face,pres,play,continuous,meter,model,offering])
assert not m['errors'] and v['frames']==2100 and v['width']==1080 and v['height']==1920 and v['decodedAllFrames']
assert review['fullEpisodeInspected'] and review['status']=='COMPLETE'
assert model['gltfSHA256']==digest(P/'wangdoo-duality.glb') and model['blendSHA256']==digest(P/'wangdoo-duality.blend')
names=sorted(n for n in subprocess.check_output(['git','ls-files'],text=True).splitlines() if n.startswith(('src/','public/')) or n in ['package.json','package-lock.json']);h=hashlib.sha256()
for n in names:h.update((n+'\0'+digest(R/n)+'\n').encode())
assert review['visualInputs']['sha256']==h.hexdigest() and review['visualInputs']['files']==len(names),'Visual source changed after inspected preview'
source=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
report={'title':'THE LAST WING — EPISODE 1: IT KNOWS WANGDOO','sourceCommit':source,'technicalVideo':v,'browserPlayback':play,'continuousBrowserPlayback':continuous,'audioMeter':meter,'modelVerification':model,'facialBinding':face,'motion':m,'preservation':pres,'previewReview':review,'visualInputsMatchFinalReviewedCandidate':True,'offeringGeometry':offering,'frontBackContrast':'Rebuilt smooth head and body profile, smaller bill/feet/flippers; layered rear shell with physical concentric core, stators, vents, joints, captive carriages and curved panels. Actual source geometry, not a recolor.','story':'Rescue, distinctive three-note copied signal, deliberate Scout diversion, matching damaged-Wing offering, unresolved comment A/B decision; no trailing advertisement.','referenceComparisonLimit':'The latest collage was visually available in conversation but its image binary was unavailable locally. The eight-view sheet is actual model renders, not a fabricated literal reference composite. Stylized procedural interpretation, not exact reference likeness or studio-equivalence claim.','collisionLimit':'Every-frame body proxy and foot-input checks plus sampled actual decoded-frame inspection; not a proof of arbitrary surface collision absence.','audioHumanAudition':False,'audienceChoice':'Audience comment vote, not clickable in-video controls.','websiteModified':False,'episode2Produced':False}
(O/'quality-control-report.json').write_text(json.dumps(report,indent=2)+'\n')
(O/'quality-control-report.txt').write_text('THE LAST WING / EPISODE 1 / IT KNOWS WANGDOO\nSource: '+source+'\nComplete70.000s,2100 native1080x1920 frames at30fps,H.264/yuv420p,AAC48kHz stereo. Full decode, actual browser playback,19 seeks and continuous playback checked.\nNew cute-front/cybernetic-back model throughout. Physical front-to-back Scout reveal, rescue, deliberate diversion, offered damaged Wing and A/B ending. Earlier films and AltWing production preserved.\nActual eight-view model renders and sampled full-preview/action frames inspected; final prop/wrist/symbol corrections checked in explicit focused renders after the full preview. Facial activation, body proxies, foot transitions, model topology, audio true peak and source preservation verified.\nLIMITS: stylized procedural interpretation; no exact reference or studio-quality equivalence claim. Inline reference binary unavailable for literal image-file comparison. Proxy checks are not universal surface collision proof. No independent human by-ear audition. MP4 choice is through audience comments.\n')
for a,b in [('EDITING.txt','START-HERE.txt'),('REFERENCE-COMPARISON.md','reference-comparison.md'),('CHARACTER-AND-CONTINUITY.md','character-and-continuity.md'),('LICENSES.md','LICENSES.md'),('instagram-caption.txt','instagram-caption.txt'),('pinned-comment.txt','pinned-comment.txt')]:shutil.copyfile(D/a,O/b)
for n in ['wangdoo-duality.glb','wangdoo-duality.blend','narration.srt','narration-script.txt']:shutil.copyfile(P/n,O/n)
movie=O/'the-last-wing-ep01-it-knows-wangdoo-final.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-ss','19','-i',str(movie),'-t','9','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(O/'scout-transformation.mp4')],check=True)
with zipfile.ZipFile(O/'wangdoo-duality-model-and-wings.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(P.iterdir()):
  if p.suffix in ['.glb','.blend','.png','.json']:z.write(p,'assets/'+p.name)
 for p in sorted((R/'src/duality').glob('*')):z.write(p,'runtime/'+p.name)
 for p in sorted((R/'scripts/duality').glob('build*')):z.write(p,'rebuild/'+p.name)
 for p in sorted((R/'work/duality/characters').glob('*.png')):z.write(p,'actual-model-renders/'+p.name)
 for n in ['START-HERE.txt','reference-comparison.md','character-and-continuity.md','LICENSES.md']:z.write(O/n,n)
with zipfile.ZipFile(O/'the-last-wing-ep01-it-knows-wangdoo-editable-source.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for n in subprocess.check_output(['git','ls-files'],text=True).splitlines():
  p=R/n;assert not any(s in p.parts for s in ['.git','node_modules','.aws']) and not p.name.startswith('.env'),n
  if p.is_file():z.write(p,n)
 z.write(O/'START-HERE.txt','START-HERE.txt')
 for n in ['motion-validation.json','face-validation.json','preservation-validation.json','offering-validation.json']:z.write(R/'work/duality'/n,'verification/'+n)
 for n in ['verification-final.json','playback-verification.json','continuous-playback-verification.json','audio-meter.json','quality-control-report.json']:z.write(O/n,'verification/'+n)
 for p in sorted((R/'work/duality/characters').glob('*.png')):z.write(p,'verification/actual-model-renders/'+p.name)
manifest={p.name:{'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFEST.json' and not p.name.startswith('concat-')}
(O/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({'sourceCommit':source,'files':list(manifest)}))
