"""72-second original score / FX; one identical knock source used at all twelve positions."""
from pathlib import Path
import numpy as np,wave,json,subprocess,hashlib
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'work/directors-cut/audio';OUT.mkdir(parents=True,exist_ok=True);PUB=ROOT/'public/directors-cut';SR=48000;D=72;rng=np.random.default_rng(333);fx=np.zeros((D*SR,2));voice=np.zeros_like(fx)
def env(n,attack=.012,release=.12):
 t=np.arange(n)/SR;return np.minimum(1,t/max(attack,.001))*np.minimum(1,(n/SR-t)/max(release,.001))
def add(a,at,gain=.1,pan=0):
 x=round(at*SR);y=min(len(fx),x+len(a));fx[x:y,0]+=a[:y-x]*gain*np.sqrt((1-pan)/2);fx[x:y,1]+=a[:y-x]*gain*np.sqrt((1+pan)/2)
def sine(f,d):return np.sin(2*np.pi*f*np.arange(round(d*SR))/SR)
def noise(d,filter=25):return np.convolve(rng.normal(size=round(d*SR)),np.ones(filter)/filter,mode='same')
add(noise(D,95),0,.035)
for at,d in[(0,2.7),(6.8,2.2),(19,12),(32,11),(43,11),(56,11.5)]:add(sine(48,d)*env(round(d*SR),.35,.6),at,.010)
for start in[12.15,52.6]:
 for i,f in enumerate([196,261.626,293.665]):
  t=np.arange(round(2.2*SR))/SR;add((np.sin(2*np.pi*f*t)+.12*np.sin(2*np.pi*f*2*t))*np.exp(-t*1.7)*env(len(t),.025,.5),start+i*.55,.015,-.25+i*.25)
# Shared PCM source is bit-identical; final knocks do not introduce a different creature sound.
knock_times=[21.7,22,22.3,24.8,25.1,25.4,29.2,29.5,29.8,71,71.3,71.6]
t=np.arange(round(.39*SR))/SR;knock=(np.sin(2*np.pi*92*t)+.29*np.sin(2*np.pi*217*t)+.05*rng.normal(size=len(t)))*np.exp(-t*17)*env(len(t),.003,.07)
with wave.open(str(PUB/'metal-knock.wav'),'wb')as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((knock*32767).astype('<i2').tobytes())
# Decode the saved source for exact source reuse (not independent re-synthesis).
with wave.open(str(PUB/'metal-knock.wav'),'rb')as f:knock=np.frombuffer(f.readframes(f.getnframes()),np.int16).astype(float)/32768
for at in knock_times:add(knock,at,.24,-.3)
for at,g in[(1.4,.06),(10.35,.13),(14.32,.08),(16.28,.025),(16.6,.022),(28.7,.06),(29.15,.08),(54.3,.05),(59.287,.16)]:
 t=np.arange(round(.18*SR))/SR;add((np.sin(2*np.pi*190*t)+.12*rng.normal(size=len(t)))*np.exp(-t*32),at,g)
for at,d in[(22.6,.75),(26.25,.55),(28.75,.5),(45.64,1.10),(53.8,13.7)]:
 t=np.arange(round(d*SR))/SR;add((noise(d)+.06*np.sin(2*np.pi*105*t))*env(len(t),.08,.12),at,.075)
for at in[23.35,25.35,26.25,27.15]:
 t=np.arange(round(.16*SR))/SR;add(np.sin(2*np.pi*(580*t+500*t*t))*env(len(t),.01,.10),at,.025,.3)
add(noise(.55,5)*env(round(.55*SR),.03,.2),21.15,.035,-.3)
for at in[14.13,46.46]:
 t=np.arange(round(.22*SR))/SR;add(np.sin(2*np.pi*(440*t-180*t*t))*env(len(t),.02,.12),at,.025,-.2)
for at in[32,32.25,40.7,43,45.64,46.4,54,54.25,61.4]:add(sine(730,.10)*env(round(.1*SR),.006,.06),at,.03,.25)
t=np.arange(round(24.7*SR))/SR;engine=(np.sin(2*np.pi*43*t)+.18*np.sin(2*np.pi*66*t)+.16*noise(24.7,37))*env(len(t),1.2,.6);add(engine,42.8,.055)
for at in np.arange(43,52.2,.6):add(sine(65,.33)*env(round(.33*SR),.02,.25),at,.024)
for at in[56,58.1,60.2,62.3,64.4,66.5]:add((sine(73,.9)+.22*sine(110,.9))*env(round(.9*SR),.20,.5),at,.014)
file=ROOT/'work/directors-cut/footsteps.json';assert file.exists(),'Run motion pass before mixing actual landing FX.'
for e in json.loads(file.read_text()):
 t=np.arange(round(.15*SR))/SR;small=e['small'];add((np.sin(2*np.pi*(170 if small else 83)*t)+.05*rng.normal(size=len(t)))*np.exp(-t*(40 if small else 28)),e['at'],.030 if small else .070,-.2 if small else .2)
# Causal reveal breaths; the final transmission is followed only by the matching knocks.
fx[int(27.75*SR):int(28.1*SR)]*=.08
fx[int(67.5*SR):int(70.95*SR)]*=.01
for at,f in[(68.62,510),(68.85,870)]:add(sine(f,.09)*env(round(.09*SR),.008,.06),at,.018)
entries=json.loads((PUB/'voice-timing.json').read_text());mask=np.zeros(D*SR)
for e in entries:
 raw=OUT/f'voice-{e["file"].split("/")[-1]}';subprocess.run(['ffmpeg','-v','error','-y','-i',str(ROOT/'public'/e['file']),'-ar',str(SR),'-ac','1',str(raw)],check=True)
 with wave.open(str(raw),'rb')as f:a=np.frombuffer(f.readframes(f.getnframes()),np.int16).astype(float)/32768
 x=round(e['at']*SR);y=min(len(voice),x+len(a));voice[x:y,0]+=a[:y-x]*.79;voice[x:y,1]+=a[:y-x]*.79;mask[max(0,x-int(.04*SR)):min(len(mask),y+int(.08*SR))]=1
mask=np.convolve(mask,np.ones(2401)/2401,mode='same');fx*=1-mask[:,None]*.55;fx[-int(.08*SR):]*=np.linspace(1,0,int(.08*SR))[:,None]
def wav(p,a):
 with wave.open(str(p),'wb')as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(a,-.98,.98)*32767).astype('<i2').tobytes())
wav(OUT/'fx.wav',fx);wav(OUT/'narration.wav',voice);wav(OUT/'mix-raw.wav',fx+voice)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(OUT/'mix-raw.wav'),'-af','loudnorm=I=-16:TP=-1.8:LRA=9','-ar',str(SR),str(OUT/'master.wav')],check=True)
for name,codec,rate in[('master.mp3','libmp3lame','256k'),('final-mix.m4a','aac','192k')]:subprocess.run(['ffmpeg','-v','error','-y','-i',str(OUT/'master.wav'),'-c:a',codec,'-b:a',rate,'-ar',str(SR),str(PUB/name)],check=True)
r={'duration':72,'sampleRate':SR,'stockVoice':'am_michael','lastNarrationEnd':entries[-1]['end'],'knocks':{'file':'metal-knock.wav','sha256':hashlib.sha256((PUB/'metal-knock.wav').read_bytes()).hexdigest(),'identicalSourceAt':knock_times,'gain':.24,'pan':-.3},'silenceBeforeTransmission':[67.5,68.62],'blackAt':71.64,'audioHumanAudition':False}
(PUB/'sound-provenance.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True)
