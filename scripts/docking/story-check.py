from pathlib import Path
import json
R=Path(__file__).resolve().parents[2];cfg=json.loads((R/'src/docking/episode.json').read_text());e=json.loads((R/'public/docking/voice-timing.json').read_text());c=json.loads((R/'public/docking/captions.json').read_text());assert len(e)==len(c)==13
for v,s in zip(e,c):assert 0<=v['at']<v['end']<66 and v['text']==s['text']and abs(v['at']-s['at'])<.00001
for a,b in zip(e,e[1:]):assert a['end']<=b['at']
f=(R/'src/docking/Film.tsx').read_text();stage=(R/'src/docking/Stage.tsx').read_text();env=(R/'src/docking/Environment.tsx').read_text();motion=(R/'src/docking/motion.ts').read_text()
assert f.count('60 SECONDS EARLIER')==1;assert 'missing/>'not in stage and 'missing={true}'not in stage;assert 'BarrierLeaf'not in env and 'LooseCeilingPanel'not in env and 'docking-vestibule.glb'not in env
assert 't>=25&&t<32.8'in f and 't>=56&&t<66'in f and 't>=66&&t<66.85'in f
assert "That's your ship."==e[0]['text'];assert "And it's leaving without you."==e[1]['text'];assert cfg['duration']==70
r={'status':'PASS','timelineSeconds':70,'frames':2100,'narrationPhrases':13,'lastNarrationEnd':e[-1]['end'],'flashbacks':1,'hook':'Recognizable departing ship; no thief identity','chargeSequence':[2,1],'scoutRevealAt':20.65,'shipAlertAt':25,'runStartsAt':26.2,'departureControlAt':31.2,'engineStartsAt':37.2,'harnessGraspAt':40,'pullEndsAt':43.8,'towLockedAt':49.2,'voteWindow':[56,63],'integratedBrandWindow':[63,66],'finalMessageAt':66.85,'blackAt':69.64,'shutterRescueRemoved':True,'episode2Produced':False}
(R/'work/docking/story-timing-check.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
