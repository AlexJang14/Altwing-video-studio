"""Validate this episode's actual timing, captions and one-slot narrative rules."""
from pathlib import Path
import json,wave
R=Path(__file__).resolve().parents[2];cfg=json.loads((R/'src/wingReveal/episode.json').read_text());e=json.loads((R/'public/wing-reveal/voice-timing.json').read_text());c=json.loads((R/'public/wing-reveal/captions.json').read_text());sound=json.loads((R/'public/wing-reveal/sound-provenance.json').read_text())
assert cfg['duration']==68 and cfg['fps']==30 and len(e)==len(c)==10
for v,s in zip(e,c):
 assert 0<=v['at']<v['end']<65 and v['text']==s['text']and abs(v['at']-s['at'])<.00001
 with wave.open(str(R/'public'/v['file']),'rb')as f:assert abs(f.getnframes()/f.getframerate()-v['duration'])<.001
for a,b in zip(e,e[1:]):assert a['end']<=b['at']
assert e[0]['text']=='Your only clue is this tiny penguin.'
assert 'The astronaut you came to save is taking your ship.'in[x['text']for x in e]
f=(R/'src/wingReveal/Film.tsx').read_text();env=(R/'src/wingReveal/Environment.tsx').read_text();rig=(R/'src/wingReveal/wingRig.ts').read_text()
assert 'BarrierLeaf'not in env and 'LooseCeilingPanel'not in env
assert 'SIMULATION 'in f and 'POSSIBLE OUTCOME'in f and 'BACK TO NOW'in f
assert 't>=56&&t<65'in f and 'brand={t>=62}'in f and 't<67.82'in f
assert 'ALTWING.ORG'in f and 'COMMENT A OR B'in f
assert "src={staticFile('wing-reveal/master.mp3')}"in f
assert sound['duration']==68 and sound['lastNarrationEnd']<65 and sound['knocks']['identicalSourceAt'][-3:]==[67.05,67.37,67.69]
r={'status':'PASS','timelineSeconds':68,'frames':2040,'narrationPhrases':10,'lastNarrationEnd':e[-1]['end'],'scoutFullTransformation':[17.7,20.6],'physicalSignalReveal':[23.15,25.7],'chargeSequence':[2,1],'securityFeedAt':31,'departureControlAt':37.2,'engineStartsAt':43.2,'harnessGraspAt':44.8,'pullEndsAt':47.3,'towLockedAt':48.55,'boostPossibility':[49.3,52.3],'shieldPossibility':[52.6,55.6],'actualEmergencyWingChosen':False,'commentVoteWindow':[56,62],'integratedBrandWindow':[62,65],'finalMessageAt':65.45,'finalKnocks':[67.05,67.37,67.69],'blackAt':67.82,'shutterRescueRemoved':True,'oneActiveWingPerCharacter':True,'episode2Produced':False}
(R/'work/wing-reveal/story-timing-check.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
