"""One licensed stock American narrator. Wangdoo never speaks."""
from pathlib import Path
import json,wave
import numpy as np,onnxruntime as ort
from kokoro_onnx import Kokoro
R=Path(__file__).resolve().parents[2];P=R/'public/signal';(P/'voice').mkdir(exist_ok=True)
options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1
session=ort.InferenceSession(str(R/'work/reset/voice/kokoro-v1.0.onnx'),sess_options=options,providers=['CPUExecutionProvider']);model=Kokoro.from_session(session,str(R/'work/reset/voice/voices-v1.0.bin'))
cues=[(.32,3.90,'Someone out there knows Wangdoo.'),(4.45,7.55,'The signal is coming from inside.'),(8.05,10.45,'You go in to help.'),(23.85,26.20,"There's a hidden release."),(46.55,49.20,"Wait. There's another Wangdoo."),(63.25,65.85,'Do you open the chamber...'),(65.95,68.05,'or escape with your Wangdoo?')]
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
