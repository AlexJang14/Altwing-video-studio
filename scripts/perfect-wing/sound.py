"""Original mechanical-horror score/foley, licensed stock voices, no external service."""
from pathlib import Path
import numpy as np,wave,json,subprocess,hashlib
R=Path(__file__).resolve().parents[2];P=R/'public/perfect-wing';W=R/'work/perfect-wing/audio';W.mkdir(parents=True,exist_ok=True);SR=48000;rng=np.random.default_rng(20261207)
def env(n,a=.02,r=.12):
 t=np.arange(n)/SR;return np.minimum(1,t/max(a,.001))*np.minimum(1,(n/SR-t)/max(r,.001))
def tone(f,d):return np.sin(2*np.pi*f*np.arange(round(d*SR))/SR)
def noise(d,k=30):return np.convolve(rng.normal(size=round(d*SR)),np.ones(k)/k,mode='same')
def read(p):
 raw=subprocess.check_output(['/usr/bin/ffmpeg','-v','error','-i',str(p),'-ar',str(SR),'-ac','1','-f','f32le','-']);return np.frombuffer(raw,'<f4').astype(float)
def wav(p,a):
 if a.ndim==1:a=np.stack([a,a],-1)
 with wave.open(str(p),'wb')as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(a,-.98,.98)*32767).astype('<i2').tobytes())
D=65;fx=np.zeros((D*SR,2));voice=np.zeros_like(fx)
def add(a,at,g=.02,pan=0):
 x=round(at*SR);y=min(len(fx),x+len(a));fx[x:y,0]+=a[:y-x]*g*np.sqrt((1-pan)/2);fx[x:y,1]+=a[:y-x]*g*np.sqrt((1+pan)/2)
def tick(at,g=.025,f=430):
 d=.10;t=np.arange(round(d*SR))/SR;add((tone(f,d)+.14*noise(d,3))*np.exp(-t*42)*env(len(t),.002,.035),at,g)
def servo(at,d,g=.02,pan=0):
 t=np.arange(round(d*SR))/SR;add((.5*np.sin(2*np.pi*(170*t+75*t*t))+.19*np.sin(2*np.pi*410*t)+.19*noise(d,18))*env(len(t),.07,.14),at,g,pan)
def scrape(at,d,g=.02,pan=0):
 t=np.arange(round(d*SR))/SR;add(noise(d,6)*(.4+.6*np.sin(2*np.pi*37*t)**2)*env(len(t),.08,.20),at,g,pan)
# Original welcoming chimes turn into a restrained mechanical mystery score.
motif=read(R/'public/wrong-wing/three-click-motif.wav')
for at,g,pan in[(19.98,.021,.3),(30.6,.015,.25),(38.7,.024,-.15),(40.72,.025,.15),(46.2,.013,.1),(61.9,.018,.1)]:add(motif,at,g,pan)
for at,d,f,g in[(0,5,130.81,.012),(0,5,164.81,.009),(0,5,196,.008),(5,7,65.4,.008),(12,9,55,.007),(21,9,41.2,.014),(30,9,43.65,.007),(39,10,36.7,.012),(49,7,32.7,.013),(56,6.8,36.7,.014),(62.85,1.9,32.7,.014)]:
 t=np.arange(round(d*SR))/SR;add((tone(f,d)+.12*tone(f*1.5,d))*(.8+.2*np.sin(t*.7)**2)*env(len(t),.18,.22),at,g)
for at,f in[(.2,523.25),(1.0,659.25),(1.8,783.99),(2.7,659.25)]:
 d=.55;t=np.arange(round(d*SR))/SR;add(tone(f,d)*np.exp(-t*6)*env(len(t),.01,.1),at,.012)
for at,d,g in[(0,5,.003),(5,7,.002),(12,9,.003),(21,9,.003),(30,9,.002),(39,10,.003),(49,7,.003),(56,6.8,.004),(62.85,1.9,.002)]:add(noise(d,130)*env(round(d*SR),.15,.2),at,g)
for start,end,step,g in[(2.7,5,.4,.009),(12.1,13.6,.32,.012),(20.3,22.2,.32,.012),(22.65,23.2,.18,.019),(24.35,29.9,.23,.015),(37.4,38.8,.4,.009),(39.3,40.85,.28,.014)]:
 for at in np.arange(start,end,step):tick(float(at),g,130)
for at,d,g,pan in[(5,.35,.012,.1),(10.1,1.2,.010,0),(13.55,.9,.025,-.1),(14.7,1.9,.022,.1),(17.8,.55,.017,.25),(18.55,.95,.030,0),(19.88,.5,.018,.3),(21.25,.55,.024,.4),(21.75,.8,.018,.3),(24.35,.65,.016,0),(38.5,.6,.020,-.1),(39,1,.030,-.3),(39.2,1.3,.029,.15),(40.3,.5,.023,.15),(46.4,2,.018,.25),(56,.8,.024,.25),(58.35,.45,.025,-.2),(58.82,.45,.032,0),(59.1,.35,.032,0),(60.9,.6,.013,-.2)]:servo(at,d,g,pan)
# One warning pulse strikes physical cover after both explorers reach it.
d=.11;t=np.arange(round(d*SR))/SR;add(np.sin(2*np.pi*(1150*t-1700*t*t))*env(len(t),.003,.05),23.25,.050,-.2)
d=.30;add(noise(d,9)*env(round(d*SR),.004,.2),23.32,.10,-.4)
for at in[17.92,18.40,19.25,20.05,21.6,23.40,23.51,33.7,34.0,40.76,42.1,43.0,46.1,58.8,59.2,63.32,64.15]:tick(at,.018,450 if at>63 else 700)
for at in[48.48,48.76,49.03]:
 d=.09;add((tone(98,d)+.3*noise(d,9))*env(round(d*SR),.008,.025),at,.022,-.1)
mask=np.zeros(D*SR)
for e in json.loads((P/'voice-timing.json').read_text()):
 a=read(P/e['file']);gain=.66 if e['role']=='narrator'else .51
 if e['role']=='station':
  a=np.convolve(a,np.array([.15,.7,.15]),mode='same');tail=np.zeros(len(a)+round(.10*SR));tail[:len(a)]+=a;delay=round(.045*SR);tail[delay:delay+len(a)]+=a*.06;a=tail
  if e['at']>62:gain=.40
 x=round(e['at']*SR);y=min(len(voice),x+len(a));voice[x:y,0]+=a[:y-x]*gain;voice[x:y,1]+=a[:y-x]*gain;mask[max(0,x-2400):min(len(mask),y+4800)]=1
cs=np.r_[0,np.cumsum(mask)];idx=np.arange(len(mask));pad=1000;duck=(cs[np.minimum(len(mask),idx+pad+1)]-cs[np.maximum(0,idx-pad)])/(2*pad+1);fx*=1-duck[:,None]*.66
fx[round(64.74*SR):]=0;voice[round(64.74*SR):]=0
wav(W/'fx.wav',fx);wav(W/'narration.wav',voice);wav(W/'mix.wav',fx+voice)
subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/'mix.wav'),'-af','loudnorm=I=-17:TP=-1.8:LRA=9','-ar',str(SR),'-c:a','aac','-b:a','192k',str(P/'master.m4a')],check=True)
for out,name in[('fx-stem.flac','fx.wav'),('narration-stem.flac','narration.wav')]:subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/name),'-c:a','flac',str(P/out)],check=True)
(P/'sound-provenance.json').write_text(json.dumps({'duration':65,'score':'Original deterministic NumPy welcoming score, mechanical ambience and foley','voiceRoles':{'narrator':'Kokoro am_michael','station':'Kokoro af_sarah'},'licensedStockVoices':True,'voiceCloning':False,'paidServices':False,'motifSHA256':hashlib.sha256((R/'public/wrong-wing/three-click-motif.wav').read_bytes()).hexdigest(),'dronePulse':23.25,'coverImpact':23.32,'backOnlyMagneticClamp':[39.2,40.8],'countdownTones':[63.32,64.15],'silenceAfter':64.74,'blackCut':64.82,'humanAudioListening':False},indent=2)+'\n')
print('Complete original65-second score, stock English narration, mechanical station role and synchronized sound design.')
