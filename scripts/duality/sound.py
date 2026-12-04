"""Original three-note signal, copied identical echo, score, foley and stock narration."""
from pathlib import Path
import numpy as np,wave,json,subprocess,hashlib
R=Path(__file__).resolve().parents[2];P=R/'public/duality';O=R/'work/duality/audio';O.mkdir(parents=True,exist_ok=True)
SR=48000;D=70;rng=np.random.default_rng(66021);fx=np.zeros((SR*D,2));voice=np.zeros_like(fx)
def env(n,a=.02,r=.12):
 t=np.arange(n)/SR;return np.minimum(1,t/max(a,.001))*np.minimum(1,(n/SR-t)/max(r,.001))
def sine(f,d):return np.sin(2*np.pi*f*np.arange(round(d*SR))/SR)
def noise(d,k=35):return np.convolve(rng.normal(size=round(d*SR)),np.ones(k)/k,mode='same')
def add(a,at,g=.1,pan=0):
 x=round(at*SR);y=min(len(fx),x+len(a));assert x>=0;fx[x:y,0]+=a[:y-x]*g*np.sqrt((1-pan)/2);fx[x:y,1]+=a[:y-x]*g*np.sqrt((1+pan)/2)
def wav(p,a):
 if a.ndim==1:a=np.stack([a,a],axis=1)
 with wave.open(str(p),'wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(a,-.98,.98)*32767).astype('<i2').tobytes())
def click(at,g=.05,f=230):
 t=np.arange(round(.18*SR))/SR;add((sine(f,.18)+.17*rng.normal(size=len(t)))*np.exp(-35*t),at,g)
def mechanism(at,d=.5,g=.03):
 t=np.arange(round(d*SR))/SR;add((.6*np.sin(2*np.pi*(430*t+150*t*t))+.3*noise(d,13))*env(len(t),.04,.18),at,g)
add(noise(D,95),0,.026)
for at,d,g in [(0,4,.035),(4,7,.016),(11,8,.009),(19,9,.018),(28,11,.045),(39,9,.016),(48,8,.035),(56,8,.035),(64,5.8,.018)]:
 add((sine(43,d)+.24*sine(64.5,d)+.13*sine(86,d))*env(round(d*SR),.25,.35),at,g)
# An original, repeatable three-note signature: the hidden reply is the same samples.
signal=np.zeros(round(.60*SR))
for i,f in enumerate([620,830,740]):
 d=.16;t=np.arange(round(d*SR))/SR;a=(sine(f,d)+.12*sine(2*f,d))*env(len(t),.008,.10);x=round(i*.18*SR);signal[x:x+len(a)]+=a
wav(P/'three-note-signal.wav',signal)
events=[(.35,.080,.30),(1.55,.068,-.55),(22.70,.060,.18),(25.00,.045,.18),(32.10,.042,-.20),(43.00,.062,-.25),(48.80,.070,-.40),(51.70,.060,-.25),(65.10,.052,.15)]
for at,g,pan in events:
 add(signal,at,g,pan);add(signal,at+.16,g*.14,-pan)
# Warm short motif for affection, unresolved suspended motif for the old module.
for start,g,notes in [(12.0,.019,[196,261.626,293.665]),(61.1,.015,[196,207.652,293.665])]:
 for i,f in enumerate(notes):
  t=np.arange(round(1.7*SR))/SR;add((sine(f,1.7)+.11*sine(2*f,1.7))*np.exp(-1.55*t)*env(len(t),.03,.3),start+i*.45,g)
for at,d in [(20.75,.5),(21.3,.6),(21.95,1.5)]:mechanism(at,d,.035)
for at in [21.15,22.20,23.85]:click(at,.05,310)
for at in [28.1,30.6,33.0,35.7]:
 click(at,.065,85);add(noise(.32,8)*env(round(.32*SR),.005,.2),at,.045)
for at in [2.1,29.2,33.6,37.2,46.4,50.7,57.8]:
 d=.65;t=np.arange(round(d*SR))/SR;add((noise(d,75)+.20*sine(55,d))*env(len(t),.10,.28),at,.095,-.45)
for at in np.arange(28.3,38.8,.45):
 t=np.arange(round(.2*SR))/SR;add(sine(69,.2)*np.exp(-t*13),float(at),.025)
for e in json.loads((R/'work/duality/footsteps.json').read_text()):
 d=.12;t=np.arange(round(d*SR))/SR;small=e['small'];f=180 if small else 83;g=.024 if small else .041
 add((sine(f,d)+.08*rng.normal(size=len(t)))*np.exp(-t*(42 if small else 28)),e['at'],g,-.15 if small else .2)
mechanism(58.7,.65,.025);click(63.45,.045,160)
# Quiet before the hand opens; there is no commercial stinger after the ending.
fx[round(59.8*SR):round(60.35*SR)]*=.18
entries=json.loads((P/'voice-timing.json').read_text());mask=np.zeros(D*SR)
for e in entries:
 raw=O/('voice-'+e['file'].split('/')[-1]);subprocess.run(['ffmpeg','-v','error','-y','-i',str(R/'public'/e['file']),'-ar',str(SR),'-ac','1',str(raw)],check=True)
 with wave.open(str(raw),'rb') as f:a=np.frombuffer(f.readframes(f.getnframes()),np.int16).astype(float)/32768
 x=round(e['at']*SR);y=min(len(voice),x+len(a));voice[x:y,0]+=a[:y-x]*.78;voice[x:y,1]+=a[:y-x]*.78;mask[max(0,x-2000):min(len(mask),y+4000)]=1
cs=np.r_[0,np.cumsum(mask)];idx=np.arange(len(mask));pad=1200;mask=(cs[np.minimum(len(mask),idx+pad+1)]-cs[np.maximum(0,idx-pad)])/(2*pad+1)
fx*=1-mask[:,None]*.56
fx[round(69.80*SR):]*=np.linspace(1,0,len(fx)-round(69.80*SR))[:,None]
wav(O/'fx.wav',fx);wav(O/'narration.wav',voice);wav(O/'mix.wav',fx+voice)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(O/'mix.wav'),'-af','loudnorm=I=-17:TP=-3:LRA=9','-ar',str(SR),str(O/'master.wav')],check=True)
for name,codec,rate in [('master.mp3','libmp3lame','256k'),('final-mix.m4a','aac','192k')]:subprocess.run(['ffmpeg','-v','error','-y','-i',str(O/'master.wav'),'-c:a',codec,'-b:a',rate,'-ar',str(SR),str(P/name)],check=True)
for name,file in [('fx-stem.flac','fx.wav'),('narration-stem.flac','narration.wav')]:subprocess.run(['ffmpeg','-v','error','-y','-i',str(O/file),'-c:a','flac',str(P/name)],check=True)
(P/'sound-provenance.json').write_text(json.dumps({'duration':70,'stockVoice':'Kokoro am_michael, Apache-2.0 model/MIT runtime; no cloned identity','originalSignalSHA256':hashlib.sha256((P/'three-note-signal.wav').read_bytes()).hexdigest(),'signalEvents':events,'echoUsesIdenticalSamples':True,'musicAndFoley':'Original NumPy synthesis','narrationDucking':True,'audioHumanAudition':False},indent=2))
print('Complete 70-second stereo sound and narration master exported.')
