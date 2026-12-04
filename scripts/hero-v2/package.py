"""Package the complete verified film and editable continuation without secrets."""
from pathlib import Path
import json,subprocess,zipfile,shutil,hashlib
R=Path(__file__).resolve().parents[2];out=R/'work/hero-v2/deliverables';out.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads((R/p).read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
video=read('work/hero-v2/deliverables/verification-final.json');motion=read('work/hero-v2/motion-validation.json');playback=read('work/hero-v2/deliverables/playback-verification.json');continuous=read('work/hero-v2/deliverables/continuous-playback-verification.json');meter=read('work/hero-v2/deliverables/audio-meter.json');preservation=read('work/hero-v2/preservation-validation.json');face=read('work/hero-v2/face-validation.json');model=read('docs/hero-v2/MODEL-VERIFICATION.json');review=read('docs/hero-v2/PREVIEW-REVIEW.json')
names=sorted(n for n in subprocess.check_output(['git','ls-files'],cwd=R,text=True).splitlines() if n.startswith(('src/','public/')) or n in ['package.json','package-lock.json']);d=hashlib.sha256()
for n in names:d.update((n+'\0'+digest(R/n)+'\n').encode())
assert review['visualInputs']['sha256']==d.hexdigest() and review['visualInputs']['files']==len(names),'Visual inputs differ from inspected full preview'
assert not motion['errors'] and not motion['focusedCheck'];assert playback['status']==continuous['status']==meter['status']==preservation['status']==face['status']=='PASS'
assert model['gltfSHA256']==digest(R/'public/hero-v2/wangdoo-hero-v2.glb') and model['status']=='PASS'
assert review['fullEpisodeInspected'] and review['status']=='COMPLETE'
assert video['frames']==2100 and video['width']==1080 and video['height']==1920 and video['decodedAllFrames']
source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
report={'title':'THE LAST WING — EPISODE 1: THE LAST LIGHT / WANGDOO HERO V2','sourceCommit':source,'preservedPreviousFilmCommit':'d36fbb4','technicalVideo':video,'browserPlayback':playback,'continuousBrowserPlayback':continuous,'audioTechnical':meter,'geometry':{k:v for k,v in motion.items() if k not in ['errors','contacts','first']},'modelTopology':model,'facialBindingValidation':face,'previewReview':review,'preservation':preservation,'visualInputsUnchangedSinceReview':True,'newCharacter':['Connected sculpted body/head with a weighted seamless neck','Original warm-white face and belly paint, soft lavender-grey satin','Thick 3D smiling eyes and smaller opened emotional eyes','Sculpted two-part yellow bill, substantial feet and graphite soles','Curved navy flippers, cyan inlays and circular nodes','Circular rear propulsion hub and iris; no old rectangular pack','New physically connected curved Scout, Boost and Shield modules'],'nativeRenderRecovery':read('work/hero-v2/native-recovery.json') if (R/'work/hero-v2/native-recovery.json').exists() else None,'storySeconds':70,'websiteModified':False,'episode2Produced':False,'audioHumanAudition':False,'referenceLimit':'Current user-supplied collage visually inspected in conversation; original inline image binary unavailable locally. Procedural interpretation, not exact reference-grade likeness or surface-polish claim.','audienceEnding':'A/B audience comment voting; MP4 controls are not clickable story choices.','verificationLimits':'Sampled inspection of actual decoded movie frames and every-frame geometric tests; not independent human uninterrupted visual or by-ear audio review. Ellipsoid/capsule/OBB proxies with actual mesh-vertex samples, not proof of arbitrary surface collision absence.'}
(out/'quality-control-report.json').write_text(json.dumps(report,indent=2)+'\n')
(out/'quality-control-report.txt').write_text('THE LAST WING / EPISODE 1 / THE LAST LIGHT / WANGDOO HERO V2\nSource: '+source+'\nComplete 70.000-second film: 2100 native 1080x1920 frames, 30 fps, H.264/yuv420p + AAC 48kHz stereo. Every audio/video frame decoded. Browser metadata, playback, 19 seeks and uninterrupted whole-film playback checked.\nNew sculpted connected Wangdoo mesh replaces the old character in the entire film and both outcome projections. New circular kit and curved Wings, actual deployed emitters and physical carriers.\nOriginal story, timings, narrator, music, sound effects, subtitles, station, astronaut and creature preserved. Two pose adjustments preserve actual back-pad hand and release-button beak contact. Earlier versions unchanged.\nFull low-resolution film sampled throughout; dense action, activation, outcome and ending frames inspected before native rendering. Checksum-locked visual inputs.\nLIMITS: stylized procedural interpretation; no exact reference-grade likeness or polished studio-equivalence claim. Inline reference binary unavailable for literal image-file side-by-side. No independent human by-ear audio audition. Geometric checks use documented proxies/sampling. A/B voting is through audience comments, not clickable MP4 controls. No Episode 2, website change or purchased service.\n')
for src,name in [('docs/hero-v2/EDITING.txt','START-HERE.txt'),('docs/hero-v2/REFERENCE-COMPARISON.md','reference-comparison.md'),('public/last-light/narration.srt','narration.srt'),('public/last-light/narration-script.txt','narration-script.txt'),('docs/last-light/LICENSES.md','LICENSES.md')]:shutil.copyfile(R/src,out/name)
shutil.copyfile(R/'public/hero-v2/wangdoo-hero-v2.glb',out/'wangdoo-hero-v2.glb')
shutil.copyfile(R/'public/hero-v2/wangdoo-hero-v2.blend',out/'wangdoo-hero-v2.blend')
movie=out/'the-last-wing-ep01-the-last-light-wangdoo-hero-v2-final.mp4'
for name,start,duration in [('scout-transformation',13,3.6),('shield-possibility',55.8,2.4),('boost-possibility',59,2.4)]:
 subprocess.run(['ffmpeg','-v','error','-y','-ss',str(start),'-i',str(movie),'-t',str(duration),'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out/(name+'.mp4'))],check=True)
with zipfile.ZipFile(out/'wangdoo-hero-v2-model-and-wings.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted((R/'public/hero-v2').iterdir()):
  if p.suffix in ['.glb','.blend','.png','.json']:z.write(p,'assets/'+p.name)
 for p in sorted((R/'work/hero-v2/characters').glob('*.png')):z.write(p,'actual-model-views/'+p.name)
 for p in sorted((R/'src/heroV2').glob('*')):z.write(p,'source/'+p.name)
 for p in sorted((R/'scripts/hero-v2').glob('*')):z.write(p,'scripts/'+p.name)
 for n in ['START-HERE.txt','reference-comparison.md','LICENSES.md']:z.write(out/n,n)
with zipfile.ZipFile(out/'the-last-wing-ep01-hero-v2-editable-source.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 tracked=subprocess.check_output(['git','ls-files'],cwd=R,text=True).splitlines()
 for n in tracked:
  p=R/n
  assert not any(s in p.parts for s in ['.git','node_modules','.aws']) and p.name not in ['.env','.env.local'],n
  if p.is_file():z.write(p,n)
 z.write(out/'START-HERE.txt','START-HERE.txt')
 for n in ['motion-validation.json','preservation-validation.json','face-validation.json','native-recovery.json']:
  if (R/'work/hero-v2'/n).exists():z.write(R/'work/hero-v2'/n,'verification/'+n)
 for n in ['verification-final.json','playback-verification.json','continuous-playback-verification.json','audio-meter.json','quality-control-report.json']:z.write(out/n,'verification/'+n)
 for p in sorted((R/'work/hero-v2/characters').glob('*.png')):z.write(p,'verification/actual-model-views/'+p.name)
manifest={p.name:{'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(out.iterdir()) if p.is_file() and p.name!='MANIFEST.json' and not p.name.startswith('concat-')}
(out/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({'sourceCommit':source,'files':list(manifest)}))
