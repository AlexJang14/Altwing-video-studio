"""Generate the60s edit master with local stock voices; not a Studio capture."""
from pathlib import Path
import json,wave,hashlib,re,subprocess,math,difflib,os
import numpy as np,onnxruntime as ort
from kokoro_onnx import Kokoro
from vosk import Model,KaldiRecognizer,SetLogLevel
BASE=Path(__file__).resolve().parents[1];R=BASE.parent;P=BASE/'assets/audio';P.mkdir(parents=True,exist_ok=True);(P/'voice').mkdir(exist_ok=True)
ort.disable_telemetry_events();options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1
weights=Path(os.environ.get('KOKORO_MODEL',str(R/'work/reset/voice/kokoro-v1.0.onnx')));voices=Path(os.environ.get('KOKORO_VOICES',str(R/'work/reset/voice/voices-v1.0.bin')))
session=ort.InferenceSession(str(weights),sess_options=options,providers=['CPUExecutionProvider']);model=Kokoro.from_session(session,str(voices))
cues=[(.06,2.42,'This station promised everyone the perfect Wing.','narrator',1.12),(2.55,4.98,'So why did everyone get the same one?','narrator',1.13),(5.20,9.45,'Then Wangdoo got a message. Someone needed help.','narrator',1.03),(9.65,11.85,'Their Wing was gone.','narrator',1.02),(12.30,16.90,"Scout Wing could find what others couldn't.",'narrator',1.03),(17.40,20.55,'His explorer opened the hidden route.','narrator',1.04),(21.10,24.70,'But now the station knew he was here.','narrator',1.03),(25.00,28.20,'They had to move. Together.','narrator',1.02),(32.20,36.60,'They found the penguin. His Wing was already gone.','narrator',1.03),(37.10,39.55,"Don't let it choose.",'narrator',.98),(42.10,44.55,"The trap caught Wangdoo's Wing.",'narrator',1.04),(44.70,46.75,'We found your perfect match.','station',1.00),(47.00,50.80,'Release it... or risk the Boost?','narrator',1.00),(51.15,55.05,'Different Wings went in. The same gray Wing came out.','narrator',1.06),(55.45,57.23,"One empty place. Wangdoo's name.",'narrator',1.10),(57.35,59.50,"We've been waiting for you.",'station',1.00)]
timing=[]
for i,(at,limit,text,role,speed)in enumerate(cues):
 voice='am_michael'if role=='narrator'else'af_sarah'
 for attempt in range(14):
  audio,sr=model.create(text.replace('Wangdoo','Wang-doo'),voice=voice,speed=speed,lang='en-us',sentence_pause=.10,clause_pause=.07)
  active=np.flatnonzero(np.abs(audio)>.003)
  if len(active):audio=audio[max(0,int(active[0]-.025*sr)):min(len(audio),int(active[-1]+.035*sr))]
  if at+len(audio)/sr<limit:break
  speed+=.035
 assert at+len(audio)/sr<limit,(text,len(audio)/sr)
 f=f'voice/{i:02d}-{role}.wav'
 with wave.open(str(P/f),'wb')as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(audio,-.98,.98)*32767).astype('<i2').tobytes())
 timing.append({'at':at,'end':at+len(audio)/sr,'limit':limit,'text':text,'role':role,'voice':voice,'speed':speed,'file':f,'sha256':hashlib.sha256((P/f).read_bytes()).hexdigest()});print('ACTUAL_VOICE',i,round(len(audio)/sr,3),round(speed,3),text,flush=True)
(P/'voice-timing.json').write_text(json.dumps(timing,indent=2)+'\n');(P/'narration-script.txt').write_text('\n'.join(c['role'].upper()+': '+c['text']for c in timing)+'\n')
SR=48000;N=60*SR;time=np.arange(N)/SR;rng=np.random.default_rng(1731);fx=np.zeros(N);narr=np.zeros(N)
def tone(at,dur,freq,gain):
 i=int(at*SR);n=min(int(dur*SR),N-i);x=np.arange(n)/SR;env=np.sin(np.pi*np.minimum(1,x/max(.02,min(.08,dur/3))))**2*np.exp(-x/(max(.04,dur/2)));fx[i:i+n]+=gain*np.sin(2*np.pi*freq*x)*env
for i in range(30):
 at=i*2
 for f in([220,277.18,329.63]if at<20 else[110,138.59,164.81]):tone(at,2.8,f,.017 if at<20 else .023)
for at in[1,3,5,7,9,11,13,15,17,19]:tone(at,.8,659.25,.026)
for at in[22.9,24.15,39.8,42,53.7,58.45,59.18]:tone(at,.32,94 if at<57 else 220,.13)
for at in[13,14.3,16.3,18.45,19.6,20.9,42.2,43.3]:tone(at,.25,370,.045)
scan=(time>14.4)&(time<17);fx[scan]+=.018*np.sin(2*np.pi*(520*time[scan]+30*np.sin(time[scan]*6)))
fx+=(rng.standard_normal(N)*.0015)*(time>20)
for c in timing:
 raw=subprocess.check_output(['/usr/bin/ffmpeg','-v','error','-i',str(P/c['file']),'-ar',str(SR),'-ac','1','-f','f32le','pipe:1']);a=np.frombuffer(raw,dtype='<f4').astype(float);i=round(c['at']*SR);narr[i:i+len(a)]+=a*.82
 mask=(time>=c['at']-.06)&(time<=c['end']+.10);fx[mask]*=.42
fade=np.clip((59.80-time)/.20,0,1);mix=(narr+fx)*fade
def wav(name,a):
 with wave.open(str(P/name),'wb')as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-.99,.99)*32767).astype('<i2').tobytes())
wav('narration-stem.wav',narr);wav('original-music-and-effects.wav',fx*fade);wav('edit-master.wav',mix)
subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(P/'edit-master.wav'),'-af','loudnorm=I=-17:TP=-2:LRA=9','-ar','48000','-ac','2','-c:a','aac','-b:a','192k',str(P/'edit-master.m4a')],check=True)
SetLogLevel(-1);asr=Model(os.environ.get('VOSK_MODEL',str(R/'work/perfect-wing/asr/vosk-model-small-en-us-0.15')));captions=[];evidence=[]
def words(s):return re.findall(r"[a-z]+(?:'[a-z]+)?",s.lower())
def norm(s):return s.lower().replace("'",'').rstrip('s')
for c in timing:
 original=words(c['text']);expanded=[];spans=[]
 for w in original:
  start=len(expanded);expanded.extend(['one','do']if w.startswith('wangdoo')else[w]);spans.append((start,len(expanded)))
 raw=subprocess.check_output(['/usr/bin/ffmpeg','-v','error','-i',str(P/c['file']),'-ar','16000','-ac','1','-f','s16le','pipe:1']);rec=KaldiRecognizer(asr,16000,json.dumps([' '.join(expanded),'[unk]']));rec.SetWords(True);rec.AcceptWaveform(raw);actual=json.loads(rec.FinalResult()).get('result',[]);matches={}
 for a,b,n in difflib.SequenceMatcher(a=[norm(x)for x in expanded],b=[norm(x['word'])for x in actual],autojunk=False).get_matching_blocks():
  for j in range(n):matches[a+j]=(actual[b+j]['start'],actual[b+j]['end'])
 positions=[];duration=c['end']-c['at']
 for i in range(len(expanded)):
  if i in matches:positions.append(matches[i]);continue
  left=max([j for j in matches if j<i],default=-1);right=min([j for j in matches if j>i],default=len(expanded));a=matches[left][1]if left>=0 else 0;b=matches[right][0]if right<len(expanded)else duration;n=max(1,right-left-1);positions.append((a+(b-a)*(i-left-1)/n,a+(b-a)*(i-left)/n))
 times=[(min(positions[j][0]for j in range(a,b)),max(positions[j][1]for j in range(a,b)))for a,b in spans]
 tokens=re.findall(r"\S+",c['text']);assert len(tokens)==len(original)
 for i in range(0,len(tokens),3):
  last=min(i+3,len(tokens));captions.append({'at':round(c['at']+max(0,times[i][0]-.025),4),'finish':round(min(c['end']+.035,c['at']+times[last-1][1]+.07),4),'text':' '.join(tokens[i:last]).upper()})
 evidence.append({'file':c['file'],'expectedTokens':expanded,'actualWords':actual,'matchedTokenCount':len(matches),'interpolatedIndices':[i for i in range(len(expanded))if i not in matches]})
for i in range(len(captions)-1):captions[i]['finish']=min(captions[i]['finish'],captions[i+1]['at'])
assert all(c['at']<c['finish']and c['finish']<59.84 for c in captions)
(P/'captions.json').write_text(json.dumps(captions,indent=2)+'\n')
def stamp(t):
 n=round(t*1000);return f'{n//3600000:02d}:{n//60000%60:02d}:{n//1000%60:02d},{n%1000:03d}'
(P/'captions.srt').write_text('\n\n'.join(f"{i+1}\n{stamp(c['at'])} --> {stamp(c['finish'])}\n{c['text']}"for i,c in enumerate(captions))+'\n')
table='{'+','.join('{at='+str(c['at'])+',finish='+str(c['finish'])+',text='+json.dumps(c['text'])+'}'for c in captions)+'}'
(BASE/'src/ReplicatedStorage/AltWing/CaptionData.luau').write_text('return '+table+'\n')
(P/'provenance-and-timing.json').write_text(json.dumps({'source':'LocalKokoro82M,stock am_michael and af_sarah; no cloning or paid service','kokoroLicense':'Apache-2.0','kokoroOnnxLicense':'MIT','originalScoreAndEffects':True,'ASRMethod':'Local Vosk expected-grammar-assisted timing, not independent transcription; missing matches are explicitly interpolated','humanListening':False,'actualStudioAudioPlaybackVerified':False,'cues':timing,'captionEvidence':evidence},indent=2)+'\n');print('AUDIO_COMPLETE',len(timing),'cues',len(captions),'caption segments',flush=True)
