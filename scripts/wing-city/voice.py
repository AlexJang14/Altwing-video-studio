from pathlib import Path
import json,wave,hashlib,re
import numpy as np,onnxruntime as ort
from kokoro_onnx import Kokoro
R=Path(__file__).resolve().parents[2];P=R/'public/wing-city';(P/'voice').mkdir(parents=True,exist_ok=True)
ort.disable_telemetry_events();options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1
session=ort.InferenceSession(str(R/'work/reset/voice/kokoro-v1.0.onnx'),sess_options=options,providers=['CPUExecutionProvider']);model=Kokoro.from_session(session,str(R/'work/reset/voice/voices-v1.0.bin'))
cues=[(0.08, 6.85, 'Far above Earth, Wing City promised everyone their perfect Wing. But everyone left with the same gray one.', 'narrator', 1.03), (7.1, 12.75, 'One rule: once matched, never change. Nobody saw where the old Wings went.', 'narrator', 1.02), (13.25, 18.65, 'Then Wangdoo got a message. They took my Wing. Help.', 'narrator', 1.0), (21.0, 24.1, 'Scout Wing found a hidden switch.', 'narrator', 1.0), (24.8, 27.75, 'His explorer opened the way.', 'narrator', 1.0), (28.2, 31.1, 'Behind the city, everything changed.', 'narrator', 1.0), (32.05, 36.6, "The machines weren't protecting them. They were protecting the secret.", 'narrator', 1.0), (37.15, 41.05, 'They found the caller. His Wing was gone.', 'narrator', 1.0), (43.2, 46.7, "Now the station wanted Wangdoo's Wing too.", 'narrator', 1.0), (47.15, 49.85, "Congratulations. We've found your perfect match.", 'station', 1.0), (50.8, 56.3, "It wasn't finding anyone's Wing. It was making everyone the same.", 'narrator', 1.0), (57.2, 59.65, 'Detach it... or risk the Boost?', 'narrator', 1.0), (61.7, 64.42, "We've been waiting for you.", 'station', 0.96)]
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
