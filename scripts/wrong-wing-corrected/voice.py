"""Licensed stock voices: one narrator and a distinct calm station role, no voice cloning."""
from pathlib import Path
import json,wave,hashlib
import numpy as np,onnxruntime as ort
from kokoro_onnx import Kokoro
R=Path(__file__).resolve().parents[2];P=R/'public/wrong-wing/corrected';(P/'voice').mkdir(parents=True,exist_ok=True)
ort.disable_telemetry_events();options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1
session=ort.InferenceSession(str(R/'work/reset/voice/kokoro-v1.0.onnx'),sess_options=options,providers=['CPUExecutionProvider']);model=Kokoro.from_session(session,str(R/'work/reset/voice/voices-v1.0.bin'))
cues=[(.18,2.40,'Perfect match.','station','af_sarah',.94),(3.15,9.25,"Someone on this abandoned station knows Wangdoo's name.",'narrator','am_michael',1.00),(10.52,15.75,"Wangdoo's little Wing can help them find a way.",'narrator','am_michael',1.02),(48.40,51.95,'Please remain still. This Wing is suitable for everyone.','station','af_sarah',.96),(62.00,63.95,'One Wing for everyone.','station','af_sarah',.94),(65.00,67.75,'Your Wing has been chosen.','station','af_sarah',1.00)]
timing=[]
for i,(at,limit,text,role,voice,speed)in enumerate(cues):
 for attempt in range(8):
  audio,sr=model.create(text.replace('Wangdoo','Wang-doo'),voice=voice,speed=speed,lang='en-us',sentence_pause=.15,clause_pause=.10)
  active=np.flatnonzero(np.abs(audio)>.003)
  if len(active):audio=audio[max(0,int(active[0]-.04*sr)):min(len(audio),int(active[-1]+.065*sr))]
  if at+len(audio)/sr<limit:break
  speed+=.035
 assert at+len(audio)/sr<limit,(text,len(audio)/sr,limit-at)
 name=f'voice/{i:02d}-{role}.wav'
 with wave.open(str(P/name),'wb')as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((np.clip(audio,-.98,.98)*32767).astype('<i2').tobytes())
 timing.append({'at':at,'end':at+len(audio)/sr,'text':text,'role':role,'file':name,'voice':voice,'speed':speed,'sha256':hashlib.sha256((P/name).read_bytes()).hexdigest()});print(i,role,text,len(audio)/sr,flush=True)
(P/'voice-timing.json').write_text(json.dumps(timing,indent=2)+'\n');(P/'captions.json').write_text(json.dumps([{'at':x['at'],'end':x['end']+.09,'text':x['text'],'role':x['role']}for x in timing],indent=2)+'\n')
def stamp(t):
 n=round(t*1000);return f'{n//3600000:02d}:{n//60000%60:02d}:{n//1000%60:02d},{n%1000:03d}'
(P/'narration.srt').write_text('\n\n'.join(f"{i+1}\n{stamp(x['at'])} --> {stamp(x['end']+.09)}\n{x['text']}"for i,x in enumerate(timing))+'\n')
(P/'narration-script.txt').write_text('\n'.join(x['role'].upper()+': '+x['text']for x in timing)+'\n')
