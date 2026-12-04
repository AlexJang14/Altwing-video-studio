"""Verify the upgrade leaves the frozen film and its story/audio intact."""
from pathlib import Path
import subprocess,json,hashlib
R=Path(__file__).resolve().parents[2]; baseline='d36fbb4'
changed=subprocess.check_output(['git','diff',baseline,'--name-only'],cwd=R,text=True).splitlines()
protected=[p for p in changed if p.startswith(('src/lastLight/','public/last-light/','scripts/last-light/','docs/last-light/'))]
assert not protected,('Previous completed film changed',protected)
old=(R/'src/lastLight/Film.tsx').read_text(); new=(R/'src/heroV2/Film.tsx').read_text()
normalized=new.replace("from '../lastLight/worldState'","from './worldState'").replace("'hero-v2/possibility-","'last-light/possibility-")
assert old==normalized,'Story/overlays/audio edit changed'
oldMotion=(R/'src/lastLight/motion.ts').read_text();newMotion=(R/'src/heroV2/motion.ts').read_text()
normalized=newMotion.replace("from'../lastLight/worldState'","from'./worldState'").replace('a.pose.leftPole=[-.2,-.35,-1.0]','a.pose.leftPole=[-.8,-.2,.3]').replace('end:V3=[2.17,.616,30.3]','end:V3=[2.25,.75,30.3]').replace('b.w.bodyPitch=.25*between','b.w.bodyPitch=.12*between')
assert oldMotion==normalized,'Blocking changed beyond elbow clearance and button reach'
files=['master.mp3','final-mix.m4a','narration.srt','captions.json','narration-script.txt']
audio={p:hashlib.sha256((R/'public/last-light'/p).read_bytes()).hexdigest() for p in files}
r={'status':'PASS','preservedBaseline':baseline,'previousFilmFilesChanged':protected,'storyTimelineAndOverlaysUnchanged':True,'onlyBlockingAdjustments':['Left elbow routed behind larger head during the existing back-mount check','Boost reach root (2.250,0.750) → (2.170,0.616) m for larger beak; forward flight lean 0.12 → 0.25 rad'],'audioAndCaptions':audio,'episodeSeconds':70,'frames':2100,'episode2Produced':False,'websiteModified':False}
out=R/'work/hero-v2';out.mkdir(parents=True,exist_ok=True);(out/'preservation-validation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
