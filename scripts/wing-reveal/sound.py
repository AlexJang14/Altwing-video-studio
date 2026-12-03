"""Original 68-second score/FX; licensed stock narrator; no third-party music."""
from pathlib import Path
import numpy as np,wave,json,subprocess,re,hashlib,shutil
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'work/wing-reveal/audio';OUT.mkdir(parents=True,exist_ok=True);PUB=ROOT/'public/wing-reveal';SR=48000;D=68;rng=np.random.default_rng(719);fx=np.zeros((D*SR,2));voice=np.zeros_like(fx)
def env(n,a=.012,r=.12):
 t=np.arange(n)/SR;return np.minimum(1,t/max(a,.001))*np.minimum(1,(n/SR-t)/max(r,.001))
def add(a,at,g=.1,pan=0):
 x=round(at*SR);y=min(len(fx),x+len(a));fx[x:y,0]+=a[:y-x]*g*np.sqrt((1-pan)/2);fx[x:y,1]+=a[:y-x]*g*np.sqrt((1+pan)/2)
def sine(f,d):return np.sin(2*np.pi*f*np.arange(round(d*SR))/SR)
def noise(d,k=25):return np.convolve(rng.normal(size=round(d*SR)),np.ones(k)/k,mode='same')
def click(at,g=.04,f=190):
 t=np.arange(round(.14*SR))/SR;add((np.sin(2*np.pi*f*t)+.10*rng.normal(size=len(t)))*np.exp(-32*t),at,g)
def pulse(at,f=620,d=.18,g=.025):add(sine(f,d)*env(round(d*SR),.008,.10),at,g,.20)
def mechanism(at,d=.40,g=.040,reverse=False):
 t=np.arange(round(d*SR))/SR;freq=620*t+(-260 if reverse else 260)*t*t;add((.65*np.sin(2*np.pi*freq)+.20*noise(d,9))*env(len(t),.035,.12),at,g)
add(noise(D,95),0,.018)
# Quiet tension beds have room for warmth, machinery and the final silence.
for at,d,g in[(0,3,.023),(3,7,.006),(17,13,.010),(30,13,.015),(56,9,.010)]:add((sine(47,d)+.17*sine(70,d))*env(round(d*SR),.25,.3),at,g)
for start in[10.1,28.4]:
 for i,f in enumerate([196,261.626,293.665]):
  t=np.arange(round(1.7*SR))/SR;add((np.sin(2*np.pi*f*t)+.12*np.sin(2*np.pi*2*f*t))*np.exp(-1.8*t)*env(len(t),.02,.3),start+i*.37,.013)
# Every knock is the same waveform, gain and stereo location, including the twist.
shutil.copyfile(ROOT/'public/directors-cut/metal-knock.wav',PUB/'metal-knock.wav')
with wave.open(str(PUB/'metal-knock.wav'),'rb')as f:
 assert f.getframerate()==SR;knock=np.frombuffer(f.readframes(f.getnframes()),np.int16).astype(float)/32768
knocks=[.10,.42,.74,17.8,18.12,18.44,22.6,22.92,23.24,67.05,67.37,67.69]
for at in knocks:add(knock,at,.16,-.30)
# Hook quotes the same Scout mechanism; its full unbroken deployment is later.
for offset in[-17.7,0]:
 for at,d,reverse in[(17.70,.40,False),(18.12,.48,False),(18.65,1.1,False)]:
  if at+offset>=0:mechanism(at+offset,d,.028,reverse)
 for at in[18.65,19.70]:
  if at+offset>=0:click(at+offset,.048,310)
 if 20.0+offset>=0:pulse(20.0+offset,660,.23,.030)
for at in[20.0,20.62,21.25,22.92,23.55,24.18,24.82]:pulse(at,660,.22,.024)
for at in[21.1,21.35,21.70,22.05,23.20,23.45,23.80,24.15]:pulse(at,880,.08,.012)
mechanism(26.15,1.1,.025,True);mechanism(27.25,.62,.027,True);click(28.05,.042,310)
pulse(26.8,370,.19,.024)
# Catch, head pat, wrist alert, actual cockpit command, real grasp and tow lock.
for at,g in[(11.66,.04),(12.02,.035),(13.45,.018),(30,.055),(37.2,.060),(44.8,.050),(48.55,.065)]:click(at,g)
for at in[38.2,39.2,40.2,41.2,42.2]:pulse(at,730,.10,.018)
for at in[26,26.27]:pulse(at,510,.08,.020)
d=21.8;t=np.arange(round(d*SR))/SR;spool=np.minimum(1,t/1.7);add((sine(43,d)+.18*sine(66,d)+.22*noise(d,37))*env(len(t),.6,.4)*spool,43.2,.061)
for at in np.arange(43.4,64.8,.65):add(noise(.26,9)*env(round(.26*SR),.01,.16),at,.022,-.4)
for at in[43.6,44.15,45.3,46.5]:add(noise(.3,65)*env(round(.3*SR),.04,.15),at,.017)
for at in np.arange(33,43.1,.55):add(sine(65,.25)*env(round(.25*SR),.01,.19),at,.016)
# Distinct possible-outcome signatures. No actual final Wing is selected.
for at in[49.3,52.6]:mechanism(at+.15,.40,.028);click(at+.48,.050,310);mechanism(at+.50,.38,.027)
d=2.12;t=np.arange(round(d*SR))/SR;add((noise(d,13)+.23*np.sin(2*np.pi*(105*t+180*t*t)))*env(len(t),.15,.12),50.16,.095)
add((sine(88,.80)+.22*sine(132,.80))*env(round(.8*SR),.06,.38),53.46,.065)
for at in[54.06,54.52,54.98]:add((noise(.22,25)+.35*sine(155,.22))*env(round(.22*SR),.008,.16),at,.055)
for at in[56.2,59,61.3]:add((sine(73,.8)+.16*sine(110,.8))*env(round(.8*SR),.12,.4),at,.012)
steps=ROOT/'work/wing-reveal/footsteps.json';assert steps.exists(),'Run actual foot-landing validation before mixing.'
for e in json.loads(steps.read_text()):
 t=np.arange(round(.13*SR))/SR;small=e['small'];add((np.sin(2*np.pi*(170 if small else 83)*t)+.05*rng.normal(size=len(t)))*np.exp(-t*(40 if small else 28)),e['at'],.023 if small else .052,-.2 if small else .2)
# The message lands in near silence. The last three canonical knocks remain intact.
fx[int(65*SR):int(67.04*SR)]*=.008
for at,f in[(65.45,510),(65.65,870)]:pulse(at,f,.09,.018)
entries=json.loads((PUB/'voice-timing.json').read_text());mask=np.zeros(D*SR)
for e in entries:
 raw=OUT/f'voice-{e["file"].split("/")[-1]}';subprocess.run(['ffmpeg','-v','error','-y','-i',str(ROOT/'public'/e['file']),'-ar',str(SR),'-ac','1',str(raw)],check=True)
 with wave.open(str(raw),'rb')as f:a=np.frombuffer(f.readframes(f.getnframes()),np.int16).astype(float)/32768
 x=round(e['at']*SR);y=min(len(voice),x+len(a));voice[x:y,0]+=a[:y-x]*.79;voice[x:y,1]+=a[:y-x]*.79;mask[max(0,x-round(.04*SR)):min(len(mask),y+round(.08*SR))]=1
mask=np.convolve(mask,np.ones(2401)/2401,mode='same');fx*=1-mask[:,None]*.55;fx[-round(.04*SR):]*=np.linspace(1,0,round(.04*SR))[:,None]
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
r={'duration':D,'sampleRate':SR,'stockVoice':'am_michael','lastNarrationEnd':entries[-1]['end'],'knocks':{'file':'metal-knock.wav','sha256':hashlib.sha256((PUB/'metal-knock.wav').read_bytes()).hexdigest(),'identicalSourceAt':knocks,'gain':.16,'pan':-.3},'decodedCodecTruePeaksDBTP':peaks,'deliveryGainDB':gain,'silenceBeforeTransmission':[65,65.45],'blackAt':67.82,'wingSignatures':{'scout':'cartridge lock, servo unfold and paired scan tones','boost':'rising whine and directed thruster wash','shield':'low resonant pulse and three shield impacts'},'audioHumanAudition':False};(PUB/'sound-provenance.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True)
