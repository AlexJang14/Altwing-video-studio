"""One licensed stock American narrator. Wangdoo never speaks."""
from pathlib import Path
import json,wave
import numpy as np,onnxruntime as ort
from kokoro_onnx import Kokoro
R=Path(__file__).resolve().parents[2];P=R/'public/moon';(P/'voice').mkdir(exist_ok=True)
options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1
session=ort.InferenceSession(str(R/'work/reset/voice/kokoro-v1.0.onnx'),sess_options=options,providers=['CPUExecutionProvider']);model=Kokoro.from_session(session,str(R/'work/reset/voice/voices-v1.0.bin'))
cues=[(.40,3.8,'The Moon just opened.'),(4.35,8.0,'You were only supposed to map the Moon.'),(8.1,11.7,'And Wangdoo was here to help.'),(16.65,19.1,'The scan found something.'),(19.35,21.7,'And something answered.'),(47.0,49.5,"That wasn't a crater."),(50.0,52.5,'It was a lock.'),(56.5,60.0,"Wait. It wasn't keeping us out."),(60.25,62.9,'It was keeping something IN.'),(63.4,66.35,"Do you cut Wangdoo's connection..."),(66.55,69.85,'or go inside and try to close it?')]
timing=[]
for i,(at,limit,text)in enumerate(cues):
 speed=.99;spoken=text.replace('Wangdoo','Wang-doo')
 for attempt in range(3):
  audio,sr=model.create(spoken,voice='am_michael',speed=speed,lang='en-us',sentence_pause=.18,clause_pause=.12)
  active=np.flatnonzero(np.abs(audio)>.003)
  if len(active):audio=audio[max(0,int(active[0]-.045*sr)):min(len(audio),int(active[-1]+.075*sr))]
  if at+len(audio)/sr<limit:break
  speed+=.035
 assert at+len(audio)/sr<limit,(text,len(audio)/sr,limit-at)
 name=f'voice/{i:02d}.wav'
 with wave.open(str(P/name),'wb')as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((np.clip(audio,-.98,.98)*32767).astype('<i2').tobytes())
 timing.append({'at':at,'end':at+len(audio)/sr,'text':text,'file':name,'voice':'am_michael','speed':speed});print(i,text,len(audio)/sr,flush=True)
(P/'voice-timing.json').write_text(json.dumps(timing,indent=2)+'\n');(P/'captions.json').write_text(json.dumps([{'at':x['at'],'end':x['end']+.13,'text':x['text']}for x in timing],indent=2)+'\n')
def stamp(t):
 n=round(t*1000);return f'{n//3600000:02d}:{n//60000%60:02d}:{n//1000%60:02d},{n%1000:03d}'
(P/'narration.srt').write_text('\n\n'.join(f"{i+1}\n{stamp(x['at'])} --> {stamp(x['end']+.13)}\n{x['text']}"for i,x in enumerate(timing))+'\n')
(P/'narration-script.txt').write_text('\n'.join(x['text']for x in timing)+'\n')
