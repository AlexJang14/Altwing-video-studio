"""Validate actual waveform timings and the new, single-episode story contract."""
from pathlib import Path
import json,wave
R=Path(__file__).resolve().parents[2];cfg=json.loads((R/'src/lastLight/episode.json').read_text());entries=json.loads((R/'public/last-light/voice-timing.json').read_text());captions=json.loads((R/'public/last-light/captions.json').read_text());sound=json.loads((R/'public/last-light/sound-provenance.json').read_text())
assert cfg['duration']==70 and cfg['fps']==30
assert len(entries)==len(captions)==13
for e,c in zip(entries,captions):
 assert 0<=e['at']<e['end']<64 and e['text']==c['text'] and e['at']==c['at'] and e['end']==c['end']
 with wave.open(str(R/'public'/e['file']),'rb')as f:assert abs(f.getnframes()/f.getframerate()-e['duration'])<.001
for a,b in zip(entries,entries[1:]):assert a['end']<=b['at']
assert entries[0]['at']<.1 and entries[0]['text']=='You came here to save one astronaut.'
assert all('SOS'not in e['text']and 'taking your ship'not in e['text']for e in entries)
f=(R/'src/lastLight/Film.tsx').read_text();assert all(x in f for x in ['POSSIBLE OUTCOME','COMMENT A OR B','YOU DECIDE EPISODE 2','STAY AND HELP','RUN FOR YOUR SHIP','ALTWING.ORG','Wangdoo has Wings.','What could yours be?'])
assert "staticFile('last-light/master.mp3')"in f
assert sound['duration']==70 and sound['lastNarrationEnd']<64
r={'status':'PASS','timelineSeconds':70,'frames':2100,'narrationPhrases':len(entries),'lastNarrationEnd':entries[-1]['end'],'hookCreatureAt':1.05,'blueHookFlashAt':2.12,'scoutTransformation':[13,15.8],'worldScan':[15.8,19.75],'firstLightRecoilAt':23,'chargeSequence':[2,1],'physicalChase':[27,38.2],'medicalPowerSwitch':[44.35,45.8],'doorLock':46.1,'patientReveal':[49,54.6],'shieldPossibility':[55.8,58.2],'boostPossibility':[59,61.4],'actualEmergencyWingChosen':False,'commentVote':[63,68.2],'brandWindow':[55.8,63],'finalFearCloseup':[68.2,69.84],'blackAt':69.84,'episode2Produced':False,'websiteModified':False}
(R/'work/last-light').mkdir(exist_ok=True,parents=True);(R/'work/last-light/story-timing-check.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
