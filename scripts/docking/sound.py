"""Original causal 70-second soundscape; one stock narrator and a shared recorded knock."""
from pathlib import Path
import numpy as np,wave,json,subprocess,re,hashlib,shutil
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'work/docking/audio';OUT.mkdir(parents=True,exist_ok=True);PUB=ROOT/'public/docking';SR=48000;D=70;rng=np.random.default_rng(533);fx=np.zeros((D*SR,2));voice=np.zeros_like(fx)
def env(n,a=.012,r=.12):
 t=np.arange(n)/SR;return np.minimum(1,t/max(a,.001))*np.minimum(1,(n/SR-t)/max(r,.001))
def add(a,at,g=.1,pan=0):
 x=round(at*SR);y=min(len(fx),x+len(a));fx[x:y,0]+=a[:y-x]*g*np.sqrt((1-pan)/2);fx[x:y,1]+=a[:y-x]*g*np.sqrt((1+pan)/2)
def sine(f,d):return np.sin(2*np.pi*f*np.arange(round(d*SR))/SR)
def noise(d,k=25):return np.convolve(rng.normal(size=round(d*SR)),np.ones(k)/k,mode='same')
add(noise(D,95),0,.025)
# Engine hook; calm arrival; pressure builds only when the same ship actually spools up.
for at,d,g in[(0,3,.045),(3,7,.007),(16,9,.010),(25,12,.014)]:add((sine(47,d)+.2*sine(70,d))*env(round(d*SR),.25,.3),at,g)
for start in[10.1,44.4]:
 for i,f in enumerate([196,261.626,293.665]):
  t=np.arange(round(1.8*SR))/SR;add((np.sin(2*np.pi*f*t)+.12*np.sin(2*np.pi*2*f*t))*np.exp(-1.8*t)*env(len(t),.02,.3),start+i*.45,.012)
# Reuse the canonical source exactly, including its original PCM noise component.
shutil.copyfile(ROOT/'public/directors-cut/metal-knock.wav',PUB/'metal-knock.wav')
with wave.open(str(PUB/'metal-knock.wav'),'rb')as f:knock=np.frombuffer(f.readframes(f.getnframes()),np.int16).astype(float)/32768
knocks=[17.1,17.4,17.7,20.1,20.4,20.7,22,22.3,22.6,69,69.3,69.6]
for at in knocks:add(knock,at,.16,-.30)
add(noise(.65,5)*env(round(.65*SR),.025,.18),16.9,.025,-.3)
for at,g in[(11.99,.065),(13.7,.025),(14,.025),(31.2,.08),(39.9,.055),(49.2,.07)]:
 t=np.arange(round(.16*SR))/SR;add((np.sin(2*np.pi*190*t)+.10*rng.normal(size=len(t)))*np.exp(-30*t),at,g)
for at,d in[(19,.7),(20.65,.6),(36.8,1.0),(48.1,.8)]:add((noise(d)+.06*sine(105,d))*env(round(d*SR),.05,.10),at,.06)
for at in[19.7,20.7,21.6]:
 t=np.arange(round(.16*SR))/SR;add(np.sin(2*np.pi*(580*t+500*t*t))*env(len(t),.01,.1),at,.024,.25)
for at in[25,25.23,31.2,32.2,33.2,34.2,35.2,36.2,48.0]:add(sine(730,.10)*env(round(.1*SR),.006,.06),at,.025,.25)
d=28.8;t=np.arange(round(d*SR))/SR;spool=np.minimum(1,t/2.2);engine=(sine(43,d)+.18*sine(66,d)+.22*noise(d,37))*env(len(t),1.0,.5)*spool;add(engine,37.2,.065)
# A directed wash and small dock fragments accompany the visible jets, not a random accident.
for at in np.arange(38.8,65,.7):add(noise(.26,9)*env(round(.26*SR),.01,.16),at,.024,-.4)
for at in[39.15,40.1,41.3,42.4]:add(noise(.3,65)*env(round(.3*SR),.04,.15),at,.018)
for at in np.arange(26.2,44.0,.55):add(sine(65,.30)*env(round(.30*SR),.015,.24),at,.018)
for at in[50.2,53,56,59,62.3]:add((sine(73,1.0)+.16*sine(110,1.0))*env(round(SR),.15,.5),at,.012)
steps=ROOT/'work/docking/footsteps.json';assert steps.exists(),'Run actual foot-landing validation before mixing.'
for e in json.loads(steps.read_text()):
 t=np.arange(round(.13*SR))/SR;small=e['small'];add((np.sin(2*np.pi*(170 if small else 83)*t)+.05*rng.normal(size=len(t)))*np.exp(-t*(40 if small else 28)),e['at'],.025 if small else .060,-.2 if small else .2)
# Let the final message breathe; final sound is the same three-knock recording.
fx[int(66*SR):int(68.95*SR)]*=.008
for at,f in[(66.62,510),(66.85,870)]:add(sine(f,.09)*env(round(.09*SR),.008,.06),at,.018)
entries=json.loads((PUB/'voice-timing.json').read_text());mask=np.zeros(D*SR)
for e in entries:
 raw=OUT/f'voice-{e["file"].split("/")[-1]}';subprocess.run(['ffmpeg','-v','error','-y','-i',str(ROOT/'public'/e['file']),'-ar',str(SR),'-ac','1',str(raw)],check=True)
 with wave.open(str(raw),'rb')as f:a=np.frombuffer(f.readframes(f.getnframes()),np.int16).astype(float)/32768
 x=round(e['at']*SR);y=min(len(voice),x+len(a));voice[x:y,0]+=a[:y-x]*.79;voice[x:y,1]+=a[:y-x]*.79;mask[max(0,x-round(.04*SR)):min(len(mask),y+round(.08*SR))]=1
mask=np.convolve(mask,np.ones(2401)/2401,mode='same');fx*=1-mask[:,None]*.55;fx[-round(.08*SR):]*=np.linspace(1,0,round(.08*SR))[:,None]
def wav(p,a):
 with wave.open(str(p),'wb')as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(a,-.98,.98)*32767).astype('<i2').tobytes())
wav(OUT/'fx.wav',fx);wav(OUT/'narration.wav',voice);wav(OUT/'mix-raw.wav',fx+voice)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(OUT/'mix-raw.wav'),'-af','loudnorm=I=-16:TP=-3:LRA=9','-ar',str(SR),str(OUT/'master.wav')],check=True)
def peak(p):
 r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(p),'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-c:a','pcm_s16le','-f','null','-'],text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True);return float(json.loads(re.search(r'\{\s*"input_i".*?\}',r.stderr,re.S)[0])['input_tp'])
gain=0
for attempt in range(4):
 for name,codec,rate in[('master.mp3','libmp3lame','256k'),('final-mix.m4a','aac','192k')]:subprocess.run(['ffmpeg','-v','error','-y','-i',str(OUT/'master.wav'),'-af',f'volume={gain}dB','-c:a',codec,'-b:a',rate,'-ar',str(SR),str(PUB/name)],check=True)
 peaks={n:peak(PUB/n)for n in['master.mp3','final-mix.m4a']};worst=max(peaks.values())
 if worst<=-1.0:break
 gain-=worst+1.4
assert max(peaks.values())<=-1.0
r={'duration':70,'sampleRate':SR,'stockVoice':'am_michael','lastNarrationEnd':entries[-1]['end'],'knocks':{'file':'metal-knock.wav','sha256':hashlib.sha256((PUB/'metal-knock.wav').read_bytes()).hexdigest(),'identicalSourceAt':knocks,'gain':.16,'pan':-.3},'decodedCodecTruePeaksDBTP':peaks,'deliveryGainDB':gain,'silenceBeforeTransmission':[66,66.62],'blackAt':69.64,'audioHumanAudition':False};(PUB/'sound-provenance.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True)
