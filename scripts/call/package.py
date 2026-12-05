"""Package the actual native render and reproducible editable project, with bounded claims."""
from pathlib import Path
import json,hashlib,subprocess,shutil,zipfile,sys
from fingerprint import inputs
R=Path(__file__).resolve().parents[2];P=R/'work/call/deliverables';commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
verification=json.loads((P/'verification-final.json').read_text());assert verification['decodedAllFrames']and verification['frames']==2100
checks={}
for n in ['face-validation','motion-validation','preservation-validation','contact-measurements','environment-validation','framing-validation']:
 x=json.loads((R/f'work/call/{n}.json').read_text());assert x['status']=='PASS',(n,x);checks[n]=x
for n in ['playback-verification','continuous-playback-verification','audio-meter','promo-verification']:
 x=json.loads((P/f'{n}.json').read_text());assert x['status']=='PASS',(n,x);checks[n]=x
review=json.loads((R/'docs/call/PREVIEW-REVIEW.json').read_text());assert review['fullEpisodeInspected'];fingerprint=inputs();assert fingerprint['sha256']==review['approvedFinalInputs']['sha256'],'Render inputs changed after complete preview and focused correction review'
for name in ['wangdoo-coherent.glb','wangdoo-coherent.blend','model-contract.json','narration.srt','narration-script.txt','sound-provenance.json','three-note-signal.wav','two-tap-greeting.wav']:
 shutil.copy2(R/'public/call'/name,P/name)
shutil.copy2(R/'docs/call/REFERENCE-COMPARISON.md',P/'reference-comparison.md');shutil.copy2(R/'docs/call/CONTINUITY.md',P/'episode2-continuity-notes.md');shutil.copy2(R/'docs/call/LICENSES.md',P/'licenses.md')
social=(R/'docs/call/SOCIAL-CAPTION.txt').read_text().split('PINNED COMMENT\n');(P/'instagram-caption.txt').write_text(social[0].strip()+'\n');(P/'pinned-comment.txt').write_text(social[1].strip()+'\n')
subprocess.run(['ffmpeg','-v','error','-y','-ss','19','-i',str(P/verification['file']),'-t','10','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(P/'scout-transformation.mp4')],check=True)
# All tracked source, dependency lockfile, actual assets and frozen previous versions.
tracked=subprocess.check_output(['git','ls-files','-z'],cwd=R).split(b'\0');source=P/'the-last-wing-ep01-who-called-wangdoo-editable-source.zip';tracked=[x.decode()for x in tracked if x]
for name in tracked:assert not(name.startswith(('.git/','.aws/','node_modules/'))or Path(name).name.startswith('.env')),name
with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for name in tracked:z.write(R/name,'AltWing-video-studio/'+name)
 for name in ['face-validation','motion-validation','preservation-validation','contact-measurements','environment-validation','framing-validation']:
  z.write(R/f'work/call/{name}.json','AltWing-video-studio/verification/'+name+'.json')
 for p in (R/'work/call/characters').glob('*.png'):z.write(p,'AltWing-video-studio/verification/model-views/'+p.name)
 for name in ['playback-verification','continuous-playback-verification','audio-meter','verification-final','promo-verification']:
  z.write(P/f'{name}.json','AltWing-video-studio/verification/'+name+'.json')
with zipfile.ZipFile(source)as z:assert z.testzip()is None
model=P/'wangdoo-coherent-model-and-wings.zip'
with zipfile.ZipFile(model,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for name in ['wangdoo-coherent.glb','wangdoo-coherent.blend','model-contract.json','reference-comparison.md','wangdoo-coherent-eight-views.jpg']:z.write(P/name,name)
 for name in ['build_character.py','check-face.ts','check-contacts.ts']:z.write(R/'scripts/call'/name,'scripts/call/'+name)
 for name in ['face.ts','Characters.tsx']:z.write(R/'src/call'/name,'src/call/'+name)
report={'title':'THE LAST WING — WHO CALLED WANGDOO?','sourceCommit':commit,'nativeRender':verification,'checks':checks,'fullPreviewReview':review,'sourceFilesPackaged':len(tracked),'sourceZIPCRC':'PASS','finalNativeVisualInspection':'PENDING external inspection of completed native render','referenceBinaryAvailable':False,'referenceMatchCertified':False,'audioHumanAudition':False,'previousFilmPreserved':True,'productionAltWingChanges':False,'limitations':['Exact reference image binary unavailable; no manufactured literal side-by-side or studio-quality fidelity claim.','Animation rig uses editable deterministic TypeScript weighted surface deformation plus exported GLB controls, not a conventional fully skinned Blender armature.','Audio decode, alignment and meters are checked; no human listening test is claimed.','Visual inspection samples actual rendered frames and action contact sheets; not an exhaustive proof against every possible mesh intersection.','Product footage is the authentic November 25, 2026 capture, not a newly captured current website.','A/B is a viewer-comment choice in the video, not a clickable branch inside MP4.'],'promo':'Separate 12s edit using actual AltWing V1 Lost Sensor Lab footage; no fictional abilities claimed playable'}
(P/'quality-control-report.json').write_text(json.dumps(report,indent=2)+'\n')
(P/'quality-control-report.txt').write_text(f'''THE LAST WING — EPISODE 1: WHO CALLED WANGDOO?
Source commit: {commit}
Native full episode: 1080 x 1920, 30 FPS, 2100 individually rendered frames, 70 seconds, H.264 yuv420p, AAC 48kHz stereo.
All media frames decoded successfully. Actual Chromium metadata, 19 seeks and continuous full-film playback: PASS. Decoded audio true peak: {checks['audio-meter']['truePeakDBTP']} dBTP.
New coherent fused organic anatomy, shallow recessed core and integrated broad Scout panels. Same model used for both penguins, with wear and identifiers.
Real full-length preview inspected; actual native render inspection pending until the completed output is reviewed.
Actual character views and action contact sheets accompany the project.
Previous movie and source preserved. No production website or database changes.
Limitations: original reference binary unavailable, so exact fidelity and literal side-by-side are not certified. No human audio audition claimed. Procedural model/material quality differs from the supplied illustration. TypeScript-driven deformation, not a conventional Blender armature. Viewer-comment A/B ending. Product promo uses authentic November 25 capture; story powers are fictional.
See JSON report for actual measurements and bounded test methods.
''')
manifest={'sourceCommit':commit,'renderInputFingerprint':{k:v for k,v in fingerprint.items()if k!='files'},'files':[]}
for p in sorted(P.iterdir()):
 if p.is_file()and p.name!='MANIFEST.json'and not p.name.startswith('concat-'):
  manifest['files'].append({'name':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(P/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n');print('PACKAGED',len(tracked),'tracked files; CRC PASS; native frames and source fingerprint verified.')
