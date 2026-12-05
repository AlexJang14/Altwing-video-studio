"""Original three-note signal, copied identical echo, score, foley and stock narration."""
from pathlib import Path
import numpy as np,wave,json,subprocess,hashlib
R=Path(__file__).resolve().parents[2];P=R/'public/call';O=R/'work/call/audio';O.mkdir(parents=True,exist_ok=True)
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
# Sparse original score: ship air, warm greeting, tension, reveal and silence.
add(noise(D,95),0,.018)
for at,d,g in [(0,4,.020),(4,7,.016),(11,8,.006),(19,10,.015),(29,12,.031),(41,7,.012),(48,5,.009),(53,8,.012),(61,4.8,.026)]:
 add((sine(43,d)+.22*sine(64.5,d)+.10*sine(86,d))*env(round(d*SR),.3,.4),at,g)
# The exact SAME three-note waveform is reused; this is not an approximation.
signal=np.zeros(round(.68*SR))
for i,f in enumerate([620,830,740]):
 d=.18;t=np.arange(round(d*SR))/SR;a=(sine(f,d)+.10*sine(2*f,d))*env(len(t),.01,.12);x=round(i*.22*SR);signal[x:x+len(a)]+=a
wav(P/'three-note-signal.wav',signal)
events=[(1.25,.065,.25),(8.25,.058,-.25),(42.6,.060,.3),(47.4,.050,.15)]
for at,g,pan in events:add(signal,at,g,pan)
# A separate, identical two-tap motif: 420ms spacing, softer rounded timbre.
tapDuration=.15;t=np.arange(round(tapDuration*SR))/SR
single=(sine(340,tapDuration)+.24*sine(680,tapDuration))*np.exp(-t*40)*env(len(t),.005,.07)
greeting=np.zeros(round(.65*SR))
for at in [0,.42]:
 x=round(at*SR);greeting[x:x+len(single)]+=single
wav(P/'two-tap-greeting.wav',greeting)
for at,g in [(12.8,.045),(14.2,.033),(67.1,.049)]:add(greeting,at,g)
for i,f in enumerate([196,261.626,293.665]):
 t=np.arange(round(1.3*SR))/SR;add((sine(f,1.3)+.1*sine(f*2,1.3))*np.exp(-t*2)*env(len(t),.03,.3),11.8+i*.5,.016)
for at,d in [(20.9,.6),(21.7,.8),(22.35,.9),(26.5,.35),(27.6,.8),(29.2,.5),(61.2,1.5)]:mechanism(at,d,.027)
for at in [21.7,22.5,26.7,28.6,29.5]:click(at,.035,260)
for at in np.arange(31.0,40.0,.9):
 d=.36;t=np.arange(round(d*SR))/SR;add((sine(430,d)+.25*sine(650,d))*env(len(t),.05,.14),float(at),.019,.3)
# Warning pulse travels to the wall, then breaks into short falling sparks.
d=.14;t=np.arange(round(d*SR))/SR;add(np.sin(2*np.pi*(1400*t-2800*t*t))*env(len(t),.006,.07),39.22,.12,-.3)
click(39.30,.13,81);add(noise(.55,5)*env(round(.55*SR),.005,.3),39.28,.13,.5)
for i in range(8):click(39.45+i*.083,.012,900+i*111)
for e in json.loads((R/'work/call/footsteps.json').read_text()):
 d=.12;t=np.arange(round(d*SR))/SR;small=e['small'];f=180 if small else 83;g=.021 if small else .035
 add((sine(f,d)+.08*rng.normal(size=len(t)))*np.exp(-t*(42 if small else 28)),e['at'],g,-.15 if small else .2)
# Reveal rests, then almost silent private gesture. No commercial stinger.
fx[round(48.0*SR):round(49.3*SR)]*=.25
fx[round(65.8*SR):round(66.9*SR)]*=.15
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
(P/'sound-provenance.json').write_text(json.dumps({'duration':70,'stockVoice':'Kokoro am_michael, Apache-2.0 model/MIT runtime; no cloned identity','originalSignalSHA256':hashlib.sha256((P/'three-note-signal.wav').read_bytes()).hexdigest(),'signalEvents':events,'greetingSHA256':hashlib.sha256((P/'two-tap-greeting.wav').read_bytes()).hexdigest(),'greetingEvents':[12.8,14.2,67.1],'tapSpacingSeconds':.42,'echoUsesIdenticalSamples':True,'musicAndFoley':'Original NumPy synthesis','narrationDucking':True,'audioHumanAudition':False},indent=2))
print('Complete 70-second stereo sound and narration master exported.')
