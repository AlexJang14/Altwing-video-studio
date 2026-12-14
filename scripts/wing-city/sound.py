"""Original stylized-city/industrial sound design and licensed stock dialogue."""
from pathlib import Path
import numpy as np,wave,json,subprocess,hashlib
R=Path(__file__).resolve().parents[2];P=R/'public/wing-city';W=R/'work/wing-city/audio';W.mkdir(parents=True,exist_ok=True)
SR=48000;D=65;N=D*SR;rng=np.random.default_rng(20261214);fx=np.zeros((N,2));voice=np.zeros_like(fx)
def env(n,a=.02,r=.12):
 t=np.arange(n)/SR;return np.minimum(1,t/max(a,.001))*np.minimum(1,(n/SR-t)/max(r,.001))
def tone(f,d):return np.sin(2*np.pi*f*np.arange(round(d*SR))/SR)
def noise(d,k=30):return np.convolve(rng.normal(size=round(d*SR)),np.ones(k)/k,mode='same')
def read(p):return np.frombuffer(subprocess.check_output(['/usr/bin/ffmpeg','-v','error','-i',str(p),'-ar',str(SR),'-ac','1','-f','f32le','pipe:1']),'<f4').astype(float)
def add(a,at,g=.02,pan=0):
 i=round(at*SR);j=min(N,i+len(a));fx[i:j,0]+=a[:j-i]*g*np.sqrt((1-pan)/2);fx[i:j,1]+=a[:j-i]*g*np.sqrt((1+pan)/2)
def tick(at,f=430,g=.02):
 d=.11;t=np.arange(round(d*SR))/SR;add((tone(f,d)+.1*noise(d,3))*np.exp(-t*35)*env(len(t),.002,.04),at,g)
def servo(at,d,g=.022,pan=0):
 t=np.arange(round(d*SR))/SR;add((.5*np.sin(2*np.pi*(150*t+65*t*t))+.15*tone(410,d)+.17*noise(d,18))*env(len(t),.07,.14),at,g,pan)
# Friendly repeating marimba-like notes and open-city air, then cold machinery.
for at in np.arange(.18,13,.8):
 f=[523.25,659.25,783.99,587.33][int(at/.8)%4];d=.45;t=np.arange(round(d*SR))/SR;add((tone(f,d)+.15*tone(f*2,d))*np.exp(-t*7)*env(len(t)),float(at),.015)
for at,d,f,g in [(0,13,130.81,.011),(0,13,196,.007),(13,7,110,.008),(20,8,65.4,.008),(28,9,49,.013),(37,6,43.65,.009),(43,7,41.2,.012),(50,7,49,.012),(57,7.74,36.7,.012)]:
 t=np.arange(round(d*SR))/SR;add((tone(f,d)+.10*tone(f*1.5,d))*(.85+.15*np.sin(t*.8)**2)*env(len(t),.22,.24),at,g)
for at,d,g in [(0,13,.004),(13,15,.003),(28,9,.006),(37,6,.004),(43,7,.005),(50,7,.007),(57,7.74,.004)]:add(noise(d,90)*env(round(d*SR),.20,.22),at,g)
for at,d,g in [(13.3,.4,.011),(20.1,.9,.025),(21.2,2.2,.022),(25.8,.35,.015),(26.2,1,.027),(27.8,.5,.018),(28.4,.6,.021),(31,.5,.023),(33.2,1.5,.018),(42.8,.7,.022),(43,1.4,.030),(44.3,.5,.022),(50,1,.017),(52.8,.6,.024),(53.8,.45,.028),(54.2,.6,.027),(59.8,.6,.012)]:servo(at,d,g)
for start,end,step,g in [(18.25,20,.34,.010),(27.3,29.3,.30,.011),(29.7,30.2,.18,.017),(31.2,36.9,.25,.014),(43.1,44.6,.3,.012)]:
 for at in np.arange(start,end,step):tick(float(at),140,g)
# Exact pulse is triggered from the retimed physical drone/cover event.
fire=28+(23.25-21)*9/9.2;impact=28+(23.32-21)*9/9.2
d=.11;t=np.arange(round(d*SR))/SR;add(np.sin(2*np.pi*(1150*t-1700*t*t))*env(len(t),.003,.05),fire,.045,-.20)
d=.28;add(noise(d,9)*env(round(d*SR),.004,.2),impact,.085,-.35)
for at in [21.0,23.2,25.6,26.5,27.8,30.5,33.4,39.5,44.6,46.0,47.1,53.6,54.6,63.25,64.12]:tick(at,450 if at>63 else 710,.018)
mask=np.zeros(N)
for cue in json.loads((P/'voice-timing.json').read_text()):
 a=read(P/cue['file']);gain=.68 if cue['role']=='narrator'else .50
 if cue['role']=='station':a=np.convolve(a,np.array([.12,.76,.12]),mode='same')
 i=round(cue['at']*SR);j=min(N,i+len(a));voice[i:j,0]+=a[:j-i]*gain;voice[i:j,1]+=a[:j-i]*gain;mask[max(0,i-2400):min(N,j+4800)]=1
cs=np.r_[0,np.cumsum(mask)];idx=np.arange(N);pad=1000;duck=(cs[np.minimum(N,idx+pad+1)]-cs[np.maximum(0,idx-pad)])/(2*pad+1);fx*=1-duck[:,None]*.66
fade=np.clip((64.74-np.arange(N)/SR)/.10,0,1);fx*=fade[:,None];voice*=fade[:,None]
def wav(name,a):
 with wave.open(str(W/name),'wb')as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(a,-.98,.98)*32767).astype('<i2').tobytes())
wav('fx.wav',fx);wav('narration.wav',voice);wav('mix.wav',voice+fx)
subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/'mix.wav'),'-af','loudnorm=I=-17:TP=-1.8:LRA=9','-ar',str(SR),'-c:a','aac','-b:a','192k',str(P/'master.m4a')],check=True)
for out,name in [('fx-stem.flac','fx.wav'),('narration-stem.flac','narration.wav')]:subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/name),'-c:a','flac',str(P/out)],check=True)
(P/'sound-provenance.json').write_text(json.dumps({'duration':65,'score':'Original deterministic NumPy warm city chimes, industrial ambience, scan/servo/cover foley','voiceRoles':{'narrator':'Kokoro am_michael','station':'Kokoro af_sarah'},'voiceCloning':False,'paidServices':False,'dronePulse':fire,'coverImpact':impact,'countdownTones':[63.25,64.12],'silenceAfter':64.74,'humanAudioListening':False},indent=2)+'\n');print('Complete original65-second Wing City audio master.')
