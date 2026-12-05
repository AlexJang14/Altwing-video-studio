"""Original sparse score and equipment/radio foley, not literal sound through vacuum."""
from pathlib import Path
import numpy as np,wave,json,subprocess,hashlib
R=Path(__file__).resolve().parents[2];P=R/'public/moon';W=R/'work/moon/audio';W.mkdir(parents=True,exist_ok=True)
SR=48000;D=74;rng=np.random.default_rng(1274);fx=np.zeros((D*SR,2));voice=np.zeros_like(fx)
def env(n,a=.02,r=.12):
 t=np.arange(n)/SR;return np.minimum(1,t/max(a,.001))*np.minimum(1,(n/SR-t)/max(r,.001))
def sine(f,d):return np.sin(2*np.pi*f*np.arange(round(d*SR))/SR)
def noise(d,k=35):return np.convolve(rng.normal(size=round(d*SR)),np.ones(k)/k,mode='same')
def add(a,at,g=.02,pan=0):
 x=round(at*SR);y=min(len(fx),x+len(a));fx[x:y,0]+=a[:y-x]*g*np.sqrt((1-pan)/2);fx[x:y,1]+=a[:y-x]*g*np.sqrt((1+pan)/2)
def wav(path,a):
 if a.ndim==1:a=np.stack([a,a],axis=1)
 with wave.open(str(path),'wb')as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(a,-.99,.99)*32767).astype('<i2').tobytes())
def click(at,g=.03,f=220):
 d=.13;t=np.arange(round(d*SR))/SR;add((sine(f,d)+.1*rng.normal(size=len(t)))*np.exp(-t*36)*env(len(t),.004,.04),at,g)
def motor(at,d,g=.026):
 t=np.arange(round(d*SR))/SR;add((.7*np.sin(2*np.pi*(310*t+90*t*t))+.2*noise(d,24))*env(len(t),.06,.20),at,g)
# Non-diegetic low score establishes enormous scale; exterior air/fog/wind is absent.
for at,d,g,f in[(0,4,.020,36),(4,8,.006,98),(12,10,.014,49),(22,12,.025,41.2),(34,12,.013,65.4),(46,9.5,.018,32.7),(56.4,6.6,.019,30.9),(63,7,.023,43.65),(70,3.86,.030,30.9)]:
 add((sine(f,d)+.26*sine(f*1.5,d)+.14*sine(f*2.0,d))*env(round(d*SR),.4,.5),at,g)
for at,d in[(4,14),(29,8),(56,3),(72.75,1.1)]:add(noise(d,100)*env(round(d*SR),.3,.25),at,.007)
# Gentle affectionate pat and a restrained warm original three-note phrase.
click(7.65,.014,310)
for i,f in enumerate([261.63,329.63,392]):
 d=.9;t=np.arange(round(d*SR))/SR;add(sine(f,d)*np.exp(-t*3)*env(len(t),.02,.2),8.45+i*.26,.012)
signal=np.zeros(round(.66*SR))
for i,f in enumerate([622,831,739]):
 d=.18;t=np.arange(round(d*SR))/SR;x=round(.21*i*SR);a=(sine(f,d)+.08*sine(f*2,d))*env(len(t),.008,.12);signal[x:x+len(a)]+=a
wav(P/'scout-signal.wav',signal)
for at,g in[(12.8,.035),(19.35,.026),(73.05,.041)]:add(signal,at,g,.12)
for at,d in[(13.4,.7),(14.4,.8),(15.7,1.0),(21.05,.25),(35.0,.5),(36.65,.7),(37.0,.6),(42.15,.5),(43.1,.35)]:motor(at,d)
for at in[13.4,14.8,16.6,21.05,36.45,37.25,41.55,42.55,43.12]:click(at,.022,250)
# Hull-transmitted vibration and a radio dropout on the visible antenna strike.
d=.30;add(noise(d,8)*env(round(d*SR),.004,.18),31.12,.14,-.25);click(31.12,.15,73)
for at in[31.35,32.10,32.85]:
 d=.22;add((sine(410,d)+.2*sine(620,d))*env(round(d*SR),.025,.10),at,.021,.3)
for at in[43.18,43.40]:
 d=.20;add(sine(690 if at<43.3 else 880,d)*env(round(d*SR),.015,.12),at,.025,.1)
# Boost is recorded through companion-equipment telemetry, not an airborne exterior whoosh.
for at,d,g in[(37.3,3.7,.010),(43.75,2.0,.007)]:add(noise(d,42)*env(round(d*SR),.20,.28),at,g,.15)
# The reveal has a deliberate near-silent pause before the narrator changes its meaning.
fx[round(55.60*SR):round(56.40*SR)]*=.035
for at in[57.7,60.9,70.5,72.2]:
 d=.8;t=np.arange(round(d*SR))/SR;add((sine(44,d)+.28*noise(d,140))*np.exp(-t*2)*env(len(t),.015,.25),at,.024)
for at in[63.1,64.3,65.5,66.7,67.9,69.1]:click(at,.010,350)
mask=np.zeros(D*SR);timing=json.loads((P/'voice-timing.json').read_text())
for i,e in enumerate(timing):
 raw=W/f'voice-{i}.wav';subprocess.run(['ffmpeg','-v','error','-y','-i',str(P/e['file']),'-ar',str(SR),'-ac','1',str(raw)],check=True)
 with wave.open(str(raw),'rb')as f:a=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)/32768
 x=round(e['at']*SR);y=x+len(a);voice[x:y,0]+=a*.78;voice[x:y,1]+=a*.78;mask[max(0,x-2000):min(len(mask),y+6000)]=1
cs=np.r_[0,np.cumsum(mask)];idx=np.arange(len(mask));pad=1200;mask=(cs[np.minimum(len(mask),idx+pad+1)]-cs[np.maximum(0,idx-pad)])/(2*pad+1);fx*=1-mask[:,None]*.59
start=round(73.82*SR);end=round(73.91*SR);fx[start:end]*=np.linspace(1,0,end-start)[:,None];fx[end:]=0;voice[end:]=0
wav(W/'fx.wav',fx);wav(W/'narration.wav',voice);wav(W/'mix.wav',fx+voice)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(W/'mix.wav'),'-af','loudnorm=I=-17:TP=-3:LRA=9','-ar',str(SR),'-c:a','aac','-b:a','192k',str(P/'master.m4a')],check=True)
for name,file in[('fx-stem.flac','fx.wav'),('narration-stem.flac','narration.wav')]:subprocess.run(['ffmpeg','-v','error','-y','-i',str(W/file),'-c:a','flac',str(P/name)],check=True)
(P/'sound-provenance.json').write_text(json.dumps({'duration':74,'stockVoice':'Kokoro am_michael; Apache-2.0 model / MIT runtime; no cloned identity','originalMusicAndFoley':'Original NumPy synthesis, deterministic seed 1274','WangdooSpeech':False,'signalReusedAtSeconds':[12.8,19.35,73.05],'signalSHA256':hashlib.sha256((P/'scout-signal.wav').read_bytes()).hexdigest(),'vacuumSoundTreatment':'Non-diegetic score and structural/equipment/radio conduction; no assertion of airborne sound in exterior vacuum','nearSilentRevealWindow':[55.6,56.4],'humanAudioAudition':False},indent=2)+'\n');print('Complete 74-second audio master and stems exported.',flush=True)
