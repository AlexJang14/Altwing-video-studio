from pathlib import Path
import json,wave,hashlib,re
import numpy as np,onnxruntime as ort
from kokoro_onnx import Kokoro
R=Path(__file__).resolve().parents[2];P=R/'public/perfect-wing';(P/'voice').mkdir(parents=True,exist_ok=True)
ort.disable_telemetry_events();options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1
session=ort.InferenceSession(str(R/'work/reset/voice/kokoro-v1.0.onnx'),sess_options=options,providers=['CPUExecutionProvider']);model=Kokoro.from_session(session,str(R/'work/reset/voice/voices-v1.0.bin'))
cues=[(.06,4.97,'Perfect Wings for anyone. So why did everyone leave with the same one?','narrator',1.04),(5.25,9.94,"Then Wangdoo received a message from someone who had lost theirs.",'narrator',1.04),(10.17,11.86,'They came to help.','narrator',1.02),(12.1,15.87,"Luckily, he'd learned to use his Scout Wing.",'narrator',1.02),(16.02,19.63,'The scan found what the door was hiding.','narrator',1.02),(20.96,24.0,"But the station wasn't looking for people.",'narrator',1.02),(24.35,26.72,'It was looking for Wings.','narrator',.98),(30.20,33.35,'Someone had already taken his Wing.','narrator',1.0),(34.06,37.65,"The warning was clear. Don't let it choose.",'narrator',1.0),(39.08,42.94,'The clamp caught his Wing. His explorer reached the controls.','narrator',1.03),(43.22,45.65,"We've found your perfect match.",'station',.96),(46.14,47.58,'Replacement ready.','station',.94),(49.08,53.95,"Lose his Wing... or risk a Boost he'd never mastered?",'narrator',1.0),(56.08,59.55,'Every unique Wing became the same gray answer.','narrator',1.0),(60.72,62.20,'A place... for Wangdoo.','narrator',1.06),(62.30,64.48,"We've been waiting for you.",'station',.94)]
timing=[]
for i,(at,limit,text,role,speed)in enumerate(cues):
 voice='am_michael'if role=='narrator'else'af_sarah'
 for attempt in range(10):
  audio,sr=model.create(text.replace('Wangdoo','Wang-doo'),voice=voice,speed=speed,lang='en-us',sentence_pause=.12,clause_pause=.08)
  active=np.flatnonzero(np.abs(audio)>.003)
  if len(active):audio=audio[max(0,int(active[0]-.035*sr)):min(len(audio),int(active[-1]+.05*sr))]
  if at+len(audio)/sr<limit:break
  speed+=.035
 assert at+len(audio)/sr<limit,(text,len(audio)/sr,limit-at)
 name=f'voice/{i:02d}-{role}.wav'
 with wave.open(str(P/name),'wb')as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((np.clip(audio,-.98,.98)*32767).astype('<i2').tobytes())
 timing.append({'at':at,'end':at+len(audio)/sr,'limit':limit,'text':text,'role':role,'file':name,'voice':voice,'speed':speed,'sha256':hashlib.sha256((P/name).read_bytes()).hexdigest()});print(i,role,text,round(len(audio)/sr,3),'speed',round(speed,3),flush=True)
(P/'voice-timing.json').write_text(json.dumps(timing,indent=2)+'\n');(P/'narration-script.txt').write_text('\n'.join(x['role'].upper()+': '+x['text']for x in timing)+'\n');print('Total spoken words',sum(len(re.findall(r"[\w]+(?:'[\w]+)?",x['text']))for x in timing),flush=True)
