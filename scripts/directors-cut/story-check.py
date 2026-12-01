"""Checks timing from the actual baked voice cues, not invented narration durations."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]
e=json.loads((ROOT/'public/directors-cut/voice-timing.json').read_text());c=json.loads((ROOT/'public/directors-cut/captions.json').read_text());assert len(e)==len(c)==12
for v,s in zip(e,c):assert 0<=v['at']<v['end']<=72 and v['text']==s['text']and abs(v['at']-s['at'])<.00001
for a,b in zip(e,e[1:]):assert a['end']<=b['at']
f=(ROOT/'src/directorsCut/Film.tsx').read_text();assert f.count('ONE MINUTE EARLIER')==1
assert e[0]['text']=='Someone is inside your ship.'
assert all('stealing'not in v['text'].lower()for v in e)
assert e[-1]['end']<67.5
assert 't>=61.5&&t<67.5'in f
r={'voicePhrases':len(e),'captions':len(c),'overlappingPhrases':0,'flashbackLabels':1,'lastNarrationEnd':e[-1]['end'],'decisionHoldSeconds':6.0,'episode2Produced':False}
p=ROOT/'work/directors-cut/story-timing-check.json';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(r,indent=2));print(r)
