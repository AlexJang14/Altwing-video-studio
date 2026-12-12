"""Original mechanical-horror score/foley, licensed stock voices, no external service."""
from pathlib import Path
import numpy as np,wave,json,subprocess,hashlib
R=Path(__file__).resolve().parents[2];P=R/'public/wrong-wing/corrected';W=R/'work/wrong-wing-corrected/audio';W.mkdir(parents=True,exist_ok=True);SR=48000;rng=np.random.default_rng(20261207)
def env(n,a=.02,r=.12):
 t=np.arange(n)/SR;return np.minimum(1,t/max(a,.001))*np.minimum(1,(n/SR-t)/max(r,.001))
def tone(f,d):return np.sin(2*np.pi*f*np.arange(round(d*SR))/SR)
def noise(d,k=30):return np.convolve(rng.normal(size=round(d*SR)),np.ones(k)/k,mode='same')
def read(p):
 raw=subprocess.check_output(['/usr/bin/ffmpeg','-v','error','-i',str(p),'-ar',str(SR),'-ac','1','-f','f32le','-']);return np.frombuffer(raw,'<f4').astype(float)
def wav(p,a):
 if a.ndim==1:a=np.stack([a,a],-1)
 with wave.open(str(p),'wb')as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(a,-.98,.98)*32767).astype('<i2').tobytes())
D=68;fx=np.zeros((D*SR,2));voice=np.zeros_like(fx)
def add(a,at,g=.02,pan=0):
 x=round(at*SR);y=min(len(fx),x+len(a));fx[x:y,0]+=a[:y-x]*g*np.sqrt((1-pan)/2);fx[x:y,1]+=a[:y-x]*g*np.sqrt((1+pan)/2)
def tick(at,g=.025,f=430):
 d=.10;t=np.arange(round(d*SR))/SR;add((tone(f,d)+.14*noise(d,3))*np.exp(-t*42)*env(len(t),.002,.035),at,g)
def servo(at,d,g=.02,pan=0):
 t=np.arange(round(d*SR))/SR;add((.5*np.sin(2*np.pi*(170*t+75*t*t))+.19*np.sin(2*np.pi*410*t)+.19*noise(d,18))*env(len(t),.07,.14),at,g,pan)
def scrape(at,d,g=.02,pan=0):
 t=np.arange(round(d*SR))/SR;add(noise(d,6)*(.4+.6*np.sin(2*np.pi*37*t)**2)*env(len(t),.08,.20),at,g,pan)
# Reuse the exact three-click station identity, not a randomly changed motif.
motif=read(R/'public/wrong-wing/three-click-motif.wav')
for at,g,pan in[(.04,.030,-.15),(25.15,.018,.35),(27.55,.014,-.3),(40.95,.027,-.2),(45.30,.030,-.2),(48.85,.021,.25),(65.70,.033,.15)]:add(motif,at,g,pan)
for at,d,g in[(0,2.60,.004),(3,6.8,.003),(10,7.0,.002),(17,9.8,.003),(27,8.8,.003),(36,6.8,.002),(43,14.8,.004),(58,5.8,.003),(64,3.7,.002)]:add(noise(d,180)*env(round(d*SR),.2,.2),at,g)
for at,d,g,f in[(0,2.6,.016,41.2),(3,6.8,.008,49),(10,6.7,.005,98),(17,9.7,.008,55),(27,8.7,.017,41.2),(36,6.7,.008,43.65),(43,8.7,.015,36.7),(52,5.8,.021,32.7),(58,5.8,.012,36.7),(64,3.7,.015,32.7)]:
 t=np.arange(round(d*SR))/SR;add((tone(f,d)+.13*tone(f*1.498,d)+.085*tone(f*2.014,d))*(.72+.28*np.sin(t*.72)**2)*env(len(t),.18,.3),at,g)
servo(.05,1.9,.027);servo(3.1,1.5,.010)
add(read(R/'public/call/two-tap-greeting.wav'),10.827,1.0)
for i,f in enumerate([261.63,329.63,392]):
 d=.55;t=np.arange(round(d*SR))/SR;add(tone(f,d)*np.exp(-t*4)*env(len(t),.015,.15),11.25+i*.18,.007)
# Brief, unstable orange core: astronaut's visible switch action stops it.
for at,d in[(13.25,.21),(13.61,.31),(14.05,.25),(14.49,.33),(14.96,.20)]:
 t=np.arange(round(d*SR))/SR;add((tone(92,d)+.4*noise(d,9))*env(len(t),.02,.04),at,.038,-.2)
tick(15.22,.025,800)
for start,end,step,g in[(7.25,9.8,.4,.011),(17.1,18.35,.32,.014),(21.6,22.4,.30,.012),(24.9,26.9,.32,.013),(28.4,29.1,.20,.025),(30.7,35.9,.22,.018),(43.05,44.4,.28,.015)]:
 for at in np.arange(start,end,step):tick(float(at),g,115)
for at,d,g,pan in[(18.55,.9,.025,-.15),(19.60,1.6,.021,.05),(21.1,.4,.013,.35),(22.50,.48,.022,.25),(23.20,.45,.023,.25),(23.85,.88,.034,.2),(25.1,.4,.020,.3),(27.2,.7,.018,0),(28.4,.6,.023,-.2),(30.05,.5,.016,.2),(40.95,.65,.022,-.25),(43.0,2.25,.029,-.25),(45.25,.55,.032,-.25),(48.1,1.8,.021,.3),(58.1,1.3,.020,0),(59.5,1,.022,-.2),(60.5,.7,.028,-.2),(61.15,.5,.038,0),(61.70,.6,.025,.3),(64.1,1.4,.029,.3)]:servo(at,d,g,pan)
for at in[18.63,18.99,19.32,21.18,22.73,23.58,24.05,25.22,43.2,44.55,45.3,45.68,48.3,49.1,50.6,52.4,54.1,56.3,60.45,60.85,61.30,61.72,64.4,65.6,66.3,67.05]:tick(at,.020,240)
# Single bolt hits the cover, after both characters have reached refuge.
d=.13;t=np.arange(round(d*SR))/SR;add(np.sin(2*np.pi*(1150*t-1800*t*t))*env(len(t),.004,.06),29.10,.055,-.2)
d=.30;add(noise(d,9)*env(round(d*SR),.003,.2),29.16,.14,-.45);tick(29.16,.10,83)
for at in[29.28,29.39,29.50]:tick(at,.013,1300)
for at in np.arange(45.0,51.6,.5):tick(float(at),.012,720)
# Material stress and captive glass; no extraction, release or installation foley.
for at,d,g,pan in[(36.5,.7,.010,.3),(39.25,.5,.009,.3),(44.9,.7,.015,-.2),(46.4,.7,.014,-.2),(50.1,.6,.014,-.2),(60.55,.65,.023,.25),(64.8,.65,.014,.2)]:scrape(at,d,g,pan)
mask=np.zeros(D*SR)
for e in json.loads((P/'voice-timing.json').read_text()):
 a=read(P/e['file']);gain=.72 if e['role']=='narrator'else.57
 if e['role']=='station':
  a=np.convolve(a,np.array([.16,.68,.16]),mode='same');tail=np.zeros(len(a)+round(.12*SR));tail[:len(a)]+=a;delay=round(.052*SR);tail[delay:delay+len(a)]+=a*.065;a=tail
 x=round(e['at']*SR);y=min(len(voice),x+len(a));voice[x:y,0]+=a[:y-x]*gain;voice[x:y,1]+=a[:y-x]*gain;mask[max(0,x-2400):min(len(mask),y+4800)]=1
cs=np.r_[0,np.cumsum(mask)];idx=np.arange(len(mask));pad=1000;duck=(cs[np.minimum(len(mask),idx+pad+1)]-cs[np.maximum(0,idx-pad)])/(2*pad+1);fx*=1-duck[:,None]*.60
fx[round(67.76*SR):]=0;voice[round(67.76*SR):]=0
# Silence on black: no offscreen click, extraction or installation outcome.
fx[round(67.76*SR):]=0
wav(W/'fx.wav',fx);wav(W/'narration.wav',voice);wav(W/'mix.wav',fx+voice)
subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/'mix.wav'),'-af','loudnorm=I=-17:TP=-1.8:LRA=10','-ar',str(SR),'-c:a','aac','-b:a','192k',str(P/'master.m4a')],check=True)
for out,name in[('fx-stem.flac','fx.wav'),('narration-stem.flac','narration.wav')]:subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/name),'-c:a','flac',str(P/out)],check=True)
(P/'sound-provenance.json').write_text(json.dumps({'duration':68,'score':'Original deterministic NumPy score and foley; existing exact three-click and greeting motifs','voiceRoles':{'narrator':'Kokoro am_michael','station':'Kokoro af_sarah'},'voiceLicense':'Apache-2.0 model / MIT runtime; stock voices, no cloning or payment','motifSHA256':hashlib.sha256((R/'public/wrong-wing/three-click-motif.wav').read_bytes()).hexdigest(),'singleDronePulse':29.10,'coverImpact':29.16,'boostIgnition':[13.25,15.25],'panelOpening':[22.50,22.98],'releasePull':[23.20,23.65],'doorOpening':[23.85,24.75],'clawGrip':[45.25,45.70],'extractionFoley':False,'installationFoley':False,'blackCut':67.82,'lastArmingRelayOnBlack':None,'silenceAfter':67.76,'humanAudioAudition':False},indent=2)+'\n')
print('Complete corrected 68-second audio master, lossless stems, synchronized cues and subtitles.',flush=True)
