"""Original restrained score and equipment foley; one stock narrator, Wangdoo nonverbal."""
from pathlib import Path
import numpy as np,wave,json,subprocess,hashlib,shutil
R=Path(__file__).resolve().parents[2];P=R/'public/polish';W=R/'work/polish/audio';W.mkdir(parents=True,exist_ok=True)
SR=48000;D=62;rng=np.random.default_rng(20261206);fx=np.zeros((D*SR,2));voice=np.zeros_like(fx)
def env(n,a=.02,r=.12):
 t=np.arange(n)/SR;return np.minimum(1,t/max(a,.001))*np.minimum(1,(n/SR-t)/max(r,.001))
def sine(f,d):return np.sin(2*np.pi*f*np.arange(round(d*SR))/SR)
def noise(d,k=35):return np.convolve(rng.normal(size=round(d*SR)),np.ones(k)/k,mode='same')
def add(a,at,g=.02,pan=0):
 if a.ndim>1:a=a.mean(axis=1)
 x=round(at*SR);y=min(len(fx),x+len(a));fx[x:y,0]+=a[:y-x]*g*np.sqrt((1-pan)/2);fx[x:y,1]+=a[:y-x]*g*np.sqrt((1+pan)/2)
def wav(path,a):
 if a.ndim==1:a=np.stack([a,a],axis=1)
 with wave.open(str(path),'wb')as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(a,-.99,.99)*32767).astype('<i2').tobytes())
def click(at,g=.03,f=220):
 d=.13;t=np.arange(round(d*SR))/SR;add((sine(f,d)+.1*rng.normal(size=len(t)))*np.exp(-t*36)*env(len(t),.004,.04),at,g)
def motor(at,d,g=.026):
 t=np.arange(round(d*SR))/SR;add((.7*np.sin(2*np.pi*(280*t+70*t*t))+.25*noise(d,24))*env(len(t),.08,.20),at,g)
def load(path):
 raw=W/'resample.wav';subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(path),'-ar',str(SR),'-ac','1',str(raw)],check=True)
 with wave.open(str(raw),'rb')as f:return np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)/32768
# The hook is one tactile mechanical hit, then the one flashback transition.
d=.6;t=np.arange(round(d*SR))/SR;add((sine(55,d)+.35*noise(d,8))*env(len(t),.004,.35),0,.16);motor(.05,1.6,.043)
for at,d,g,f in[(3,5.7,.014,49),(9,2.6,.007,98),(11.6,3.4,.018,65.4),(15,8.8,.014,55),(24,3.5,.024,41.2),(28.6,5.0,.018,65.4),(34,6.8,.009,49),(42,4,.019,43.65),(47,9.5,.026,36.7),(57,3.1,.021,32.7)]:
 add((sine(f,d)+.24*sine(f*1.5,d)+.15*sine(f*2,d))*env(round(d*SR),.15,.35),at,g)
for at,d in[(3,1.6),(5.8,18.1),(24,10),(34,27.8)]:add(noise(d,120)*env(round(d*SR),.15,.15),at,.006)
shutil.copyfile(R/'public/call/two-tap-greeting.wav',P/'two-tap-greeting.wav');add(load(P/'two-tap-greeting.wav'),9.827,1.)
for i,f in enumerate([261.63,329.63,392]):
 d=.55;t=np.arange(round(d*SR))/SR;add(sine(f,d)*np.exp(-t*4)*env(len(t),.015,.15),10.3+i*.18,.009)
for at,d,g in[(12.0,.5,.023),(12.7,.7,.029),(13.4,.65,.026),(17.05,2.3,.012),(20.3,.4,.025),(21.35,.5,.033),(21.95,1.5,.045),(28.7,.45,.045),(29.1,1.6,.024),(42.25,1.4,.026),(43.5,2.6,.028),(46.25,.8,.035),(48.15,3.0,.025),(51.3,5.5,.022),(57.1,2.9,.021)]:motor(at,d,g)
for at in[12.25,13.30,14.15,20.1,21.4,22.1,23.2,28.9,30.8,42.2,46.9,47.3,49.8,52.2,54.1,56.4,61.35]:click(at,.025,250)
for start,end,step,g in[(6.1,8.6,.4,.011),(15.8,17.2,.28,.009),(18.9,20.5,.38,.015),(23.0,24,.32,.015),(27.3,28.5,.24,.022),(30.3,34,.24,.018),(43,44,.24,.017)]:
 for at in np.arange(start,end,step):click(float(at),g,120)
for at in[24.3,24.62,25.3,41.7,42.05]:
 d=.14;add((sine(415,d)+.15*sine(625,d))*env(round(d*SR),.01,.07),at,.022,.20)
d=.13;t=np.arange(round(d*SR))/SR;add(np.sin(2*np.pi*(1150*t-1800*t*t))*env(len(t),.004,.06),27.01,.07,-.2)
d=.30;add(noise(d,9)*env(round(d*SR),.003,.2),27.08,.17,-.5);click(27.08,.13,83)
for at in[27.15,27.23,27.33]:click(at,.016,1300)
add(noise(2.5,45)*env(round(2.5*SR),.12,.25),28.85,.025,.1)
# Tightening teeth, isolated pressure and a quiet beat for the collection reveal.
for at in np.arange(48.1,57,.62):click(float(at),.017,830)
for at in[51.0,52.1,53.15,54.15,55.12,56.06]:
 d=.18;t=np.arange(round(d*SR))/SR;add(sine(48,d)*np.exp(-t*20)*env(len(t),.004,.08),at,.065)
for at in[58.0,58.5,59.1]:click(at,.012,1300)
# Staggered Wing locks, stressed mounting, emergency tab and matching cradle.
for at in[14.80,15.28,15.70,16.10,16.48,16.80]:click(at,.021,620)
for at in[.32,.91,46.55,47.00,47.72,48.35,50.55,52.8,55.4,59.48,60.42]:click(at,.040,190)
motor(47.65,.80,.042);motor(59.28,.57,.020)
for at in[29.12,29.38,30.04]:click(at,.022,410)
fx[round(60.70*SR):round(61.60*SR)]*=.20
motor(60.17,.40,.052);click(60.43,.068,140)
mask=np.zeros(D*SR)
for e in json.loads((P/'voice-timing.json').read_text()):
 a=load(P/e['file']);x=round(e['at']*SR);y=x+len(a);voice[x:y,0]+=a*.78;voice[x:y,1]+=a*.78;mask[max(0,x-2000):min(len(mask),y+6000)]=1
cs=np.r_[0,np.cumsum(mask)];idx=np.arange(len(mask));pad=1200;mask=(cs[np.minimum(len(mask),idx+pad+1)]-cs[np.maximum(0,idx-pad)])/(2*pad+1);fx*=1-mask[:,None]*.60
start=round(61.77*SR);end=round(61.84*SR);fx[start:end]*=np.linspace(1,0,end-start)[:,None];fx[end:]=0;voice[end:]=0
wav(W/'fx.wav',fx);wav(W/'narration.wav',voice);wav(W/'mix.wav',fx+voice)
subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/'mix.wav'),'-af','loudnorm=I=-17:TP=-2:LRA=9','-ar',str(SR),'-c:a','aac','-b:a','192k',str(P/'master.m4a')],check=True)
for name,file in[('fx-stem.flac','fx.wav'),('narration-stem.flac','narration.wav')]:subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/file),'-c:a','flac',str(P/name)],check=True)
(P/'sound-provenance.json').write_text(json.dumps({'duration':62,'stockVoice':'Kokoro am_michael; Apache-2.0 model / MIT runtime; no cloned identity','originalMusicAndFoley':'Original deterministic NumPy synthesis, seed 20261206; existing original greeting reused','WangdooSpeech':False,'greetingAtSeconds':9.827,'greetingSHA256':hashlib.sha256((P/'two-tap-greeting.wav').read_bytes()).hexdigest(),'singleDronePulse':27.01,'singleWallStrike':27.08,'humanAudioAudition':False},indent=2)+'\n')
print('Complete 62-second Wing Trap audio master and lossless stems exported.',flush=True)
