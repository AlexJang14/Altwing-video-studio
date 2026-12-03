"""Package the measured final film and full editable repository without secrets or invented review."""
from pathlib import Path
import json,subprocess,zipfile,shutil,hashlib
R=Path(__file__).resolve().parents[2];out=R/'work/last-light/deliverables';out.mkdir(exist_ok=True,parents=True)
def read(p):return json.loads((R/p).read_text())
for a,b in [('public/last-light/narration.srt','narration.srt'),('public/last-light/narration-script.txt','narration-script.txt'),('public/last-light/voice-timing.json','voice-timing.json'),('public/last-light/sound-provenance.json','sound-provenance.json'),('docs/last-light/instagram-caption.txt','instagram-caption.txt'),('docs/last-light/pinned-comment.txt','pinned-comment.txt'),('docs/last-light/altwing-promotional-caption.txt','altwing-promotional-caption.txt'),('docs/last-light/altwing-promotional-pinned-comment.txt','altwing-promotional-pinned-comment.txt'),('docs/last-light/CHARACTER-BIBLE.md','CHARACTER-BIBLE.md'),('docs/last-light/LICENSES.md','LICENSES.md'),('docs/last-light/EPISODE2-CONTINUITY-NOTES.md','EPISODE2-CONTINUITY-NOTES.md'),('docs/last-light/EDITING.txt','README.txt')]:shutil.copyfile(R/a,out/b)
video=read('work/last-light/deliverables/verification-final.json');motion=read('work/last-light/motion-validation.json');playback=read('work/last-light/deliverables/playback-verification.json');continuous=read('work/last-light/deliverables/continuous-playback-verification.json');story=read('work/last-light/story-timing-check.json');meter=read('work/last-light/deliverables/audio-meter.json');review=read('docs/last-light/PREVIEW-REVIEW.json');sound=read('public/last-light/sound-provenance.json')
names=sorted(n for n in subprocess.check_output(['git','ls-files'],cwd=R,text=True).splitlines()if n.startswith(('src/','public/'))or n in ['package.json','package-lock.json']);d=hashlib.sha256()
for n in names:d.update((n+'\0'+hashlib.sha256((R/n).read_bytes()).hexdigest()+'\n').encode())
assert review['visualInputs']['sha256']==d.hexdigest()and review['visualInputs']['files']==len(names),'Visual inputs differ from reviewed full preview'
assert not motion['errors'];assert playback['status']==continuous['status']==story['status']==meter['status']=='PASS';assert review['fullEpisodeInspected']and review['status']=='COMPLETE'
assert video['frames']==2100 and video['width']==1080 and video['height']==1920 and video['decodedAllFrames'];assert not story['actualEmergencyWingChosen']
source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
report={'title':'THE LAST WING — EPISODE 1: THE LAST LIGHT','sourceCommit':source,'technicalVideo':video,'browserPlayback':playback,'continuousBrowserPlayback':continuous,'audioTechnical':meter,'motionSampling':{k:v for k,v in motion.items()if k not in ['errors','contacts','first']},'storyTiming':story,'sound':sound,'previewVisualReview':review,'visualInputsUnchangedSinceReview':True,'story':'Rescue mission; original dark creature recoils from blue safety light; physical Scout deployment and scan; 11.2-second articulated chase; shared power redirected to the medical shelter; injured second person and stabilizing life support; one charge, A Shield or B Boost; audience vote and frightened Wangdoo with threat behind him; black before contact.','audienceEnding':'Audience A/B comment voting. MP4 has no clickable controls.','referenceLimit':'Original physical plush photograph unavailable; exact photographic resemblance UNVERIFIED.','facialStates':['happy','curious','frightened','surprised','determined','relieved'],'preservedPreviousFilmCommit':'9cf789c316220cafdd4f208771a208b32ea13f46','preservedPreviousFilmSHA256':'c125f5e85af7a0ca166fd9ec9a8fb09633e4632ffaceaec9fbc7e930e14b06d8','websiteModified':False,'episode2Produced':False,'audioHumanAudition':False,'reviewLimits':'Actual rendered-frame inspection and deterministic geometry checks, not independent human continuous viewing or by-ear audition. Stylized procedural 3D; no photorealism claim. Ellipsoid/capsule/OBB character tests are geometric proxies, with actual mesh-vertex samples for Wings and light boundaries.'}
(out/'quality-control-report.json').write_text(json.dumps(report,indent=2)+'\n')
(out/'quality-control-report.txt').write_text('THE LAST WING — EPISODE 1: THE LAST LIGHT\nSource: '+source+'\nPASS: 70 seconds, 2100 native 1080x1920 frames, 30fps, H.264/yuv420p, AAC 48kHz stereo; every frame decoded. Actual Chrome playback, seeks and continuous whole-film playback checked.\nPASS: actual character/prop contact, floor and station checks, chase planted feet, Wing-plush vertices, creature/blue-light clearance, single-slot energy and both projected options; exact counts and geometric-proxy limits in JSON.\nFull low-resolution episode frames and dense chase/activation/ending samples inspected before native rendering; visual inputs checksum-locked.\nOriginal creature, station, patient, animation, music and sound effects. One licensed stock narrator with waveform-exact subtitles. Existing earlier films preserved. A=Shield; B=Boost. No final choice made. AltWing integrated before final threat.\nLIMITATIONS: physical plush photograph unavailable, exact likeness UNVERIFIED; no independent human continuous visual viewing or by-ear audio audition. Procedural stylized animation. Audience votes in comments, not through clickable MP4 controls. No website change, Episode 2, cloned voice or purchased service.\n')
movie=out/'the-last-wing-ep01-the-last-light-final.mp4'
# Keep the user-requested exact filename as the principal download; assembly uses this too.
assert movie.exists(), 'Missing complete final film'
clips=[]
for name,start,duration in [('scout-transformation',13.0,3.6),('shield-possibility',55.8,2.4),('boost-possibility',59,2.4)]:
 p=out/(name+'.mp4');subprocess.run(['ffmpeg','-v','error','-y','-ss',str(start),'-i',str(movie),'-t',str(duration),'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(p)],check=True);clips.append(p)
with zipfile.ZipFile(out/'last-light-assets-and-animation-previews.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for p in sorted((R/'public/last-light').iterdir()):
  if p.is_file()and p.suffix in ['.glb','.blend','.json','.png','.wav','.flac']:z.write(p,'assets/'+p.name)
 for p in sorted((R/'work/last-light/characters').glob('*.png')):z.write(p,'expressions/'+p.name)
 for p in clips:z.write(p,'animation-previews/'+p.name)
 for n in ['CHARACTER-BIBLE.md','LICENSES.md','EPISODE2-CONTINUITY-NOTES.md','README.txt']:z.write(out/n,n)
with zipfile.ZipFile(out/'the-last-wing-ep01-the-last-light-final-editable-source.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 tracked=subprocess.check_output(['git','ls-files'],cwd=R,text=True).splitlines()
 for n in tracked:
  p=R/n
  assert not any(s in p.parts for s in ['.git','node_modules','.aws'])and p.name not in ['.env','.env.local'],n
  if p.is_file():z.write(p,n)
 for n in ['medical-live.mp4','possibility-shield.mp4','possibility-boost.mp4']:
  p=R/'public/last-light'/n
  if p.as_posix().removeprefix(R.as_posix()+'/')not in tracked:z.write(p,p.relative_to(R))
 z.write(R/'docs/last-light/EDITING.txt','START-HERE.txt')
 for n in ['motion-validation.json','story-timing-check.json']:z.write(R/'work/last-light'/n,'verification/'+n)
 for n in ['verification-final.json','playback-verification.json','continuous-playback-verification.json','audio-meter.json','quality-control-report.json']:z.write(out/n,'verification/'+n)
 for p in sorted((R/'work/last-light/characters').glob('*.png')):z.write(p,'verification/expressions/'+p.name)
files=[p for p in out.iterdir()if p.is_file()and not p.name.startswith('concat-')and p.name!='MANIFEST.json'];manifest={p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}for p in sorted(files)};(out/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({'sourceCommit':source,'files':list(manifest)}))
