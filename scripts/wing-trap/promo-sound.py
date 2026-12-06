"""Original restrained score and equipment foley; one stock narrator, Wangdoo nonverbal."""
from pathlib import Path
import numpy as np,wave,json,subprocess,hashlib,shutil
R=Path(__file__).resolve().parents[2];P=R/'public/wing-trap';W=R/'work/wing-trap/audio';W.mkdir(parents=True,exist_ok=True)
SR=48000;D=15;rng=np.random.default_rng(20261206);fx=np.zeros((D*SR,2));voice=np.zeros_like(fx)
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
for at,d,g,f in[(0,3,.023,130.8),(3,3,.030,164.8),(6,5,.019,196),(11,4,.023,130.8)]:
 add((sine(f,d)+.24*sine(f*1.5,d)+.15*sine(f*2,d))*env(round(d*SR),.15,.35),at,g)
for at,d,g in[(1.8,1.2,.022),(3.1,1.9,.027)]:motor(at,d,g)
for at in[6.0,8.5,11.0]:click(at,.020,392)
mask=np.zeros(D*SR)
for e in json.loads((P/'promo/voice-timing.json').read_text()):
 a=load(P/'promo'/e['file']);x=round(e['at']*SR);y=x+len(a);voice[x:y,0]+=a*.78;voice[x:y,1]+=a*.78;mask[max(0,x-2000):min(len(mask),y+6000)]=1
fx*=1-mask[:,None]*.58
fx[-12000:]*=np.linspace(1,0,12000)[:,None]
wav(W/'promo-fx.wav',fx);wav(W/'promo-narration.wav',voice);wav(W/'promo-mix.wav',fx+voice)
subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/'promo-mix.wav'),'-af','loudnorm=I=-17:TP=-2:LRA=9','-ar',str(SR),'-c:a','aac','-b:a','192k',str(P/'promo-master.m4a')],check=True)
for name,file in[('promo-fx-stem.flac','promo-fx.wav'),('promo-narration-stem.flac','promo-narration.wav')]:subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/file),'-c:a','flac',str(P/name)],check=True)
print('Complete 15-second product Reel audio and editable stems exported.')
