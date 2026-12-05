"""Original restrained score and equipment foley; one stock narrator, Wangdoo nonverbal."""
from pathlib import Path
import numpy as np,wave,json,subprocess,hashlib,shutil
R=Path(__file__).resolve().parents[2];P=R/'public/signal';W=R/'work/signal/audio';W.mkdir(parents=True,exist_ok=True)
SR=48000;D=70;rng=np.random.default_rng(1709);fx=np.zeros((D*SR,2));voice=np.zeros_like(fx)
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
# Score breathes around the affectionate greeting, the danger and the silent recognition.
for at,d,g,f in[(0,4,.019,43.65),(4,6.5,.018,49),(10.5,2,.008,98),(14.8,6.1,.014,65.4),(21,10.5,.012,55),(32,4.7,.021,41.2),(37.6,6.3,.014,65.4),(44,10.5,.014,49),(63,4.5,.018,43.65),(67.8,2.02,.024,32.7)]:
 add((sine(f,d)+.24*sine(f*1.5,d)+.15*sine(f*2,d))*env(round(d*SR),.38,.4),at,g)
for at,d in[(1.3,2.7),(10.5,21.3),(32.2,11.5),(43.7,26.12)]:add(noise(d,120)*env(round(d*SR),.25,.25),at,.007)
shutil.copyfile(R/'public/call/two-tap-greeting.wav',P/'two-tap-greeting.wav');two=load(P/'two-tap-greeting.wav')
# Identical source waveform and .42-second rhythm at the head and at the glass.
for at in[13.1,57.1]:add(two,at,1.0)
shutil.copyfile(R/'public/call/three-note-signal.wav',P/'three-note-signal.wav');signal=load(P/'three-note-signal.wav')
for at,g in[(.60,.65),(2.85,.8),(15.65,.7),(67.82,.72),(68.25,.86)]:add(signal,at,g,.1)
for i,f in enumerate([261.63,329.63,392]):
 d=.8;t=np.arange(round(d*SR))/SR;add(sine(f,d)*np.exp(-t*3)*env(len(t),.02,.2),13.9+i*.25,.010)
for at,d,g in[(15.9,.8,.025),(16.8,1,.030),(18.0,1.1,.027),(23.1,1.9,.014),(25.93,.35,.018),(26.85,.55,.03),(27.4,1.15,.04),(28.2,.65,.023),(37.60,.65,.03),(38.35,1.5,.024),(40.10,.55,.02),(63.05,4.7,.016)]:motor(at,d,g)
for at in[16.2,17.3,18.9,25.93,26.9,27.4,28.55,37.8,40.5,63.1]:click(at,.022,250)
# Quiet paired footsteps are synchronized to the walking windows, not a constant loop.
for start,end,step,g in[(10.65,12,.34,.009),(21.85,23,.28,.008),(24.55,26,.43,.015),(28.9,33.4,.40,.014),(35.95,36.85,.24,.018),(39.65,44.5,.27,.017),(41.25,45.8,.28,.008),(55.05,56.5,.27,.007)]:
 for at in np.arange(start,end,step):click(float(at),g,120)
for at in[33.05,33.45,34.30]:
 d=.15;add((sine(415,d)+.15*sine(625,d))*env(round(d*SR),.015,.08),at,.021,.25)
# One pulse, one wall strike. No explosion or repeated shooting.
d=.14;t=np.arange(round(d*SR))/SR;add(np.sin(2*np.pi*(1100*t-1700*t*t))*env(len(t),.005,.07),35.65,.06,-.1)
d=.32;add(noise(d,9)*env(round(d*SR),.004,.20),35.72,.16,.5);click(35.72,.12,83)
for at in[35.80,35.86,35.94,36.03]:click(at,.016,1400)
add(noise(2.7,52)*env(round(2.7*SR),.25,.35),37.8,.014,.2)
# Recognition quiet: no narration, no trailer bed, and the same two knocks in clear space.
fx[round(55.3*SR):round(56.8*SR)]*=.25
for at in[63.2,64.6,66.0]:click(at,.009,350)
mask=np.zeros(D*SR);timing=json.loads((P/'voice-timing.json').read_text())
for e in timing:
 a=load(P/e['file']);x=round(e['at']*SR);y=x+len(a);voice[x:y,0]+=a*.78;voice[x:y,1]+=a*.78;mask[max(0,x-2000):min(len(mask),y+6000)]=1
cs=np.r_[0,np.cumsum(mask)];idx=np.arange(len(mask));pad=1200;mask=(cs[np.minimum(len(mask),idx+pad+1)]-cs[np.maximum(0,idx-pad)])/(2*pad+1);fx*=1-mask[:,None]*.59
start=round(69.75*SR);end=round(69.84*SR);fx[start:end]*=np.linspace(1,0,end-start)[:,None];fx[end:]=0;voice[end:]=0
wav(W/'fx.wav',fx);wav(W/'narration.wav',voice);wav(W/'mix.wav',fx+voice)
subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/'mix.wav'),'-af','loudnorm=I=-17:TP=-2:LRA=9','-ar',str(SR),'-c:a','aac','-b:a','192k',str(P/'master.m4a')],check=True)
for name,file in[('fx-stem.flac','fx.wav'),('narration-stem.flac','narration.wav')]:subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/file),'-c:a','flac',str(P/name)],check=True)
(P/'sound-provenance.json').write_text(json.dumps({'duration':70,'stockVoice':'Kokoro am_michael; Apache-2.0 model / MIT runtime; no cloned identity','originalMusicAndFoley':'Original deterministic NumPy synthesis, seed 1709; existing original Call motifs reused','WangdooSpeech':False,'identicalGreetingAtSeconds':[13.1,57.1],'tapIntervalSeconds':.42,'greetingSHA256':hashlib.sha256((P/'two-tap-greeting.wav').read_bytes()).hexdigest(),'signalSHA256':hashlib.sha256((P/'three-note-signal.wav').read_bytes()).hexdigest(),'vacuumSoundTreatment':'Exterior score and equipment/radio conduction; no airborne exterior sound claim','humanAudioAudition':False},indent=2)+'\n')
print('Complete 70-second audio master, captions and stems exported.',flush=True)
