"""Short promotional lines using the same licensed stock narrator as Episode 1."""
from pathlib import Path
import json,wave,hashlib
import numpy as np,onnxruntime as ort
from kokoro_onnx import Kokoro
R=Path(__file__).resolve().parents[2];P=R/'public/brand-integration';P.mkdir(exist_ok=True)
o=ort.SessionOptions();o.intra_op_num_threads=2;o.inter_op_num_threads=1
session=ort.InferenceSession(str(R/'work/reset/voice/kokoro-v1.0.onnx'),sess_options=o,providers=['CPUExecutionProvider'])
model=Kokoro.from_session(session,str(R/'work/reset/voice/voices-v1.0.bin'))
lines=[('wings',3.2,6.85,'Wangdoo has his Wings.'),('question',7.2,10.8,'What could yours be?'),('explore',11.05,15.95,'Explore engineering. Try real challenges. Discover what interests you.'),('cta',16.35,19.85,'Find My Wing at Alt Wing dot org.')]
timing=[]
for name,start,limit,text in lines:
 a,sr=model.create(text,voice='am_michael',speed=1.04 if name=='explore' else 1.0,lang='en-us',sentence_pause=.12,clause_pause=.08)
 active=np.flatnonzero(np.abs(a)>.003)
 if len(active):a=a[max(0,int(active[0]-.04*sr)):min(len(a),int(active[-1]+.07*sr))]
 duration=len(a)/sr
 assert start+duration<limit,(name,duration,limit-start)
 p=P/f'promo-voice-{name}.wav'
 with wave.open(str(p),'wb')as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((np.clip(a,-.98,.98)*32767).astype('<i2').tobytes())
 timing.append({'file':p.name,'start':start,'end':start+duration,'text':text,'sampleRate':sr,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 print(name,duration,flush=True)
(P/'promo-voice-timing.json').write_text(json.dumps({'voice':'Licensed stock Kokoro am_michael, same narrator as the main episode; no identity cloning','modelLicense':'Apache-2.0','runtimeLicense':'MIT','humanAudioAudition':False,'lines':timing},indent=2)+'\n')
