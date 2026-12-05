from pathlib import Path
import sys,wave,os,json
import numpy as np,onnxruntime as ort
from kokoro_onnx import Kokoro
R=Path(__file__).resolve().parents[2];o=ort.SessionOptions();o.intra_op_num_threads=2;o.inter_op_num_threads=1
s=ort.InferenceSession(str(R/'work/reset/voice/kokoro-v1.0.onnx'),sess_options=o,providers=['CPUExecutionProvider']);m=Kokoro.from_session(s,str(R/'work/reset/voice/voices-v1.0.bin'))
text='Try the Lost Sensor Lab. Explore engineering, and find your own wing at Alt Wing dot org.'
a,sr=m.create(text,voice='am_michael',speed=1.01,lang='en-us',sentence_pause=.18,clause_pause=.12)
active=np.flatnonzero(np.abs(a)>.003)
if len(active):a=a[max(0,int(active[0]-.05*sr)):min(len(a),int(active[-1]+.08*sr))]
assert len(a)/sr<8.8
with wave.open(str(R/'public/call/promo-voice.wav'),'wb')as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((np.clip(a,-.98,.98)*32767).astype('<i2').tobytes())
(R/'public/call/promo-provenance.json').write_text(json.dumps({'duration':12,'voice':'Licensed stock Kokoro am_michael; no cloning','spokenText':text,'voiceDuration':len(a)/sr,'websiteCapture':'public/empty-room/altwing-lost-sensor.mp4','captureProvenance':'public/empty-room/product-provenance.json','capturedAtUTC':'2026-11-25T21:37:19.767Z','newProductionRequests':0,'newProductionWrites':0,'fictionalWingsClaimedPlayable':False},indent=2))
print('Promo speech',len(a)/sr)
