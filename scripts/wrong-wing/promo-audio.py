"""Stock narrator and original soft pulse bed for the separate 15-second product Reel."""
from pathlib import Path
import numpy as np,onnxruntime as ort,json,wave,subprocess,hashlib
from kokoro_onnx import Kokoro
R=Path(__file__).resolve().parents[2];P=R/'public/wrong-wing';SR=48000
ort.disable_telemetry_events();o=ort.SessionOptions();o.intra_op_num_threads=2;o.inter_op_num_threads=1
m=Kokoro.from_session(ort.InferenceSession(str(R/'work/reset/voice/kokoro-v1.0.onnx'),sess_options=o,providers=['CPUExecutionProvider']),str(R/'work/reset/voice/voices-v1.0.bin'))
cues=[(.15,2.90,'The same path. For everyone.'),(3.20,5.85,'But everyone is different.'),(6.12,10.85,'Explore your interests. Try real engineering challenges.'),(11.15,14.85,'Find your own Wing at AltWing dot org.')]
mix=np.zeros((15*SR,2));timing=[]
for i,(at,end,text)in enumerate(cues):
 speed=1.03
 for _ in range(12):
  a,sr=m.create(text,voice='am_michael',speed=speed,lang='en-us',sentence_pause=.13,clause_pause=.09)
  active=np.flatnonzero(np.abs(a)>.003)
  if len(active):a=a[max(0,active[0]-round(.04*sr)):min(len(a),active[-1]+round(.06*sr))]
  if at+len(a)/sr<end:break
  speed+=.035
 assert at+len(a)/sr<end
 f=P/f'voice/promo-{i:02d}.wav'
 with wave.open(str(f),'wb')as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(a,-.98,.98)*32767).astype('<i2').tobytes())
 raw=subprocess.check_output(['/usr/bin/ffmpeg','-v','error','-i',str(f),'-ar',str(SR),'-ac','1','-f','f32le','-']);a=np.frombuffer(raw,'<f4');start=round(at*SR);mix[start:start+len(a),:]+=a[:,None]*.65
 timing.append({'at':at,'end':at+len(a)/SR,'text':text,'voice':'am_michael','file':str(f.relative_to(P)),'speed':speed,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
t=np.arange(len(mix))/SR;fade=np.minimum(1,t/.12)*np.minimum(1,(15-t)/.18)
bed=(.007*np.sin(2*np.pi*65.406*t)+.002*np.sin(2*np.pi*98*t))*(.7+.3*np.sin(t*1.6)**2)*fade
mix+=bed[:,None]
for at in[3.0,6.0,8.5,11.0]:
 n=round(.20*SR);u=np.arange(n)/SR;a=.012*np.sin(2*np.pi*(220*u+180*u*u))*np.minimum(1,u/.015)*np.exp(-u*20);start=round(at*SR);mix[start:start+n,:]+=a[:,None]
temp=R/'work/wrong-wing/audio/promo.wav';temp.parent.mkdir(exist_ok=True,parents=True)
with wave.open(str(temp),'wb')as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(mix,-.98,.98)*32767).astype('<i2').tobytes())
subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(temp),'-af','loudnorm=I=-17:TP=-1.8:LRA=9','-ar',str(SR),'-c:a','aac','-b:a','192k',str(P/'promo-master.m4a')],check=True)
(P/'promo-voice-timing.json').write_text(json.dumps(timing,indent=2)+'\n');print('Original 15-second promotional audio exported.')
