"""One licensed stock American narrator. Wangdoo never speaks."""
from pathlib import Path
import json,wave
import numpy as np,onnxruntime as ort
from kokoro_onnx import Kokoro
R=Path(__file__).resolve().parents[2];P=R/'public/wing-trap';(P/'voice').mkdir(exist_ok=True)
ort.disable_telemetry_events();options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1
session=ort.InferenceSession(str(R/'work/reset/voice/kokoro-v1.0.onnx'),sess_options=options,providers=['CPUExecutionProvider']);model=Kokoro.from_session(session,str(R/'work/reset/voice/voices-v1.0.bin'))
cues=[(3.08,9.0,'Someone called Wangdoo for help. But they had no idea what was waiting inside.'),(9.72,14.0,'Wangdoo has a Wing for exploring the unknown.'),(34.55,40.15,"There's another Wangdoo. But someone took his Wing."),(51.2,56.8,'Give up the Wing... or risk being taken with it?')]
timing=[]
for i,(at,limit,text)in enumerate(cues):
 speed=1.04;spoken=text.replace('Wangdoo','Wang-doo')
 for attempt in range(7):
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
