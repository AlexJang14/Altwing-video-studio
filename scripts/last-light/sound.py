"""Original ventilation, creature signature, score and foley; one licensed stock narrator."""
from pathlib import Path
import numpy as np,wave,json,subprocess,re,hashlib
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'work/last-light/audio';OUT.mkdir(parents=True,exist_ok=True);PUB=ROOT/'public/last-light';SR=48000;D=70;rng=np.random.default_rng(91234);fx=np.zeros((D*SR,2));voice=np.zeros_like(fx)
def env(n,a=.012,r=.12):
 t=np.arange(n)/SR;return np.minimum(1,t/max(a,.001))*np.minimum(1,(n/SR-t)/max(r,.001))
def add(a,at,g=.1,pan=0):
 x=round(at*SR);y=min(len(fx),x+len(a));assert x>=0;fx[x:y,0]+=a[:y-x]*g*np.sqrt((1-pan)/2);fx[x:y,1]+=a[:y-x]*g*np.sqrt((1+pan)/2)
def sine(f,d):return np.sin(2*np.pi*f*np.arange(round(d*SR))/SR)
def noise(d,k=25):return np.convolve(rng.normal(size=round(d*SR)),np.ones(k)/k,mode='same')
def click(at,g=.04,f=190):
 t=np.arange(round(.14*SR))/SR;add((np.sin(2*np.pi*f*t)+.1*rng.normal(size=len(t)))*np.exp(-32*t),at,g)
def pulse(at,f=620,d=.18,g=.025):add(sine(f,d)*env(round(d*SR),.008,.10),at,g,.20)
def mechanism(at,d=.40,g=.040,reverse=False):
 t=np.arange(round(d*SR))/SR;add((.65*np.sin(2*np.pi*(620*t+(-260 if reverse else 260)*t*t))+.20*noise(d,9))*env(len(t),.035,.12),at,g)
def wav(p,a):
 if a.ndim==1:a=np.stack([a,a],axis=1)
 with wave.open(str(p),'wb')as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(a,-.98,.98)*32767).astype('<i2').tobytes())
add(noise(D,95),0,.026)
# Station reverb comes from three quiet, delayed reflections, not a copyrighted sample.
for at,d,g in[(0,5,.033),(5,7,.009),(16.6,10.4,.015),(27,12,.045),(39,6.8,.012),(45.8,3.2,.043),(49,5.6,.010),(54.6,13.4,.020)]:
 add((sine(43,d)+.24*sine(64.5,d)+.12*sine(86,d))*env(round(d*SR),.2,.35),at,g)
for i,f in enumerate([196,261.626,293.665]):
 t=np.arange(round(1.5*SR))/SR;add((sine(f,1.5)+.12*sine(2*f,1.5))*np.exp(-1.7*t)*env(len(t),.03,.25),12.05+i*.40,.015)
# New four-limbed creature: two dry claw ticks followed by a hollow, filtered exhalation.
signature=np.zeros(round(.8*SR))
for at in[0,.11]:
 t=np.arange(round(.075*SR))/SR;a=(.45*rng.normal(size=len(t))+.18*np.sin(2*np.pi*1460*t))*np.exp(-t*90);i=round(at*SR);signature[i:i+len(a)]+=a
t=np.arange(round(.64*SR))/SR;a=(noise(.64,73)+.13*np.sin(2*np.pi*(56*t+18*t*t)))*env(len(t),.07,.30);signature[round(.16*SR):]+=a
wav(PUB/'creature-signature.wav',signature)
signatures=[(1.15,.13,-.55),(20.65,.11,.65),(23.12,.08,.65),(27.1,.13,-.45),(31.25,.14,-.45),(35.3,.14,-.45),(46.45,.11,-.6),(65.4,.10,-.65),(68.83,.22,-.50)]
for at,g,pan in signatures:
 for delay,scale in[(0,1),(.095,.24),(.21,.10)]:add(signature,at+delay,g*scale,pan)
# Actual power loss / re-ignition events correspond to rendered bulbs.
for at in[.80,3.25,26.85,30.05,34.05,45.85]:
 click(at,.06,96);add(noise(.35,5)*env(round(.35*SR),.003,.25),at,.045)
add((sine(118,.65)+noise(.65,9))*env(round(.65*SR),.005,.45),23.0,.06)
add((sine(118,.30)+noise(.30,9))*env(round(.30*SR),.005,.22),2.12,.035)
for at,d in[(13.0,.40),(13.35,.60),(14.0,1.50)]:mechanism(at,d,.030)
click(13.95,.055,310);click(15.5,.048,310)
for at in[15.8,16.45,17.1,17.75,18.4,19.1]:pulse(at,650,.18,.023)
for at in[18.0,18.3,18.6,18.9]:pulse(at,870,.09,.016)
pulse(19.65,360,.19,.026)
mechanism(38.05,.60,.027,True);mechanism(38.6,.4,.028,True);click(39.35,.04,310)
# A quieter breathing space precedes the moral reversal.
mechanism(44.35,1.45,.026);click(45.8,.080,150);mechanism(46.1,.25,.065);click(46.35,.085,105)
for at in[47.38,47.85]:
 t=np.arange(round(.26*SR))/SR;hit=(sine(120,.26)+.4*noise(.26,13))*np.exp(-t*17);add(hit,at,.095,.30);add(hit,at+.11,.021,-.1)
for at in[46.55,47.55,48.55,49.55,50.55,51.55,52.55,53.55]:pulse(at,780,.08,.013)
for at in[55.8,59.0]:mechanism(at,.40,.029);click(at+.40,.045,310);mechanism(at+.40,.30,.027)
add((sine(88,1.6)+.20*sine(132,1.6))*env(round(1.6*SR),.08,.45),56.52,.048)
add(signature,56.64,.11,-.5)
d=1.40;t=np.arange(round(d*SR))/SR;add((noise(d,13)+.22*np.sin(2*np.pi*(105*t+150*t*t)))*env(len(t),.10,.14),59.75,.080)
click(61.06,.055,310);mechanism(61.03,.38,.036)
for at in np.arange(27.0,38.5,.45):
 d=.22;t=np.arange(round(d*SR))/SR;add(sine(69,d)*np.exp(-t*13),float(at),.024)
steps=ROOT/'work/last-light/footsteps.json';assert steps.exists(),'Run real foot-landing validation first.'
for e in json.loads(steps.read_text()):
 t=np.arange(round(.12*SR))/SR;small=e['small'];creature=e.get('creature',False);f=1350 if creature else 170 if small else 83;g=.020 if creature else .022 if small else .047
 add((np.sin(2*np.pi*f*t)+(.23 if creature else .06)*rng.normal(size=len(t)))*np.exp(-t*(65 if creature else 40 if small else 28)),e['at'],g,-.35 if creature else -.15 if small else .15)
# Final inhalation and flicker land after a brief actual sound drop.
fx[round(68.10*SR):round(68.65*SR)]*=.08
click(69.38,.035,80)
entries=json.loads((PUB/'voice-timing.json').read_text());mask=np.zeros(D*SR)
for e in entries:
 raw=OUT/f'voice-{e["file"].split("/")[-1]}';subprocess.run(['ffmpeg','-v','error','-y','-i',str(ROOT/'public'/e['file']),'-ar',str(SR),'-ac','1',str(raw)],check=True)
 with wave.open(str(raw),'rb')as f:a=np.frombuffer(f.readframes(f.getnframes()),np.int16).astype(float)/32768
 x=round(e['at']*SR);y=min(len(voice),x+len(a));voice[x:y,0]+=a[:y-x]*.79;voice[x:y,1]+=a[:y-x]*.79;mask[max(0,x-round(.04*SR)):min(len(mask),y+round(.08*SR))]=1
cs=np.concatenate([[0],np.cumsum(mask)]);pad=1200;idx=np.arange(len(mask));mask=(cs[np.minimum(len(mask),idx+pad+1)]-cs[np.maximum(0,idx-pad)])/(2*pad+1)
fx*=1-mask[:,None]*.58
fx[round(69.84*SR):]*=np.linspace(1,0,len(fx)-round(69.84*SR))[:,None]
wav(OUT/'fx.wav',fx);wav(OUT/'narration.wav',voice);wav(OUT/'mix-raw.wav',fx+voice)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(OUT/'mix-raw.wav'),'-af','loudnorm=I=-16:TP=-3:LRA=9','-ar',str(SR),str(OUT/'master.wav')],check=True)
def peak(p):
 r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(p),'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-c:a','pcm_s16le','-f','null','-'],text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True);return float(json.loads(re.search(r'\{\s*"input_i".*?\}',r.stderr,re.S)[0])['input_tp'])
gain=0
for attempt in range(4):
 for name,codec,rate in [('master.mp3','libmp3lame','256k'),('final-mix.m4a','aac','192k')]:subprocess.run(['ffmpeg','-v','error','-y','-i',str(OUT/'master.wav'),'-af',f'volume={gain}dB','-c:a',codec,'-b:a',rate,'-ar',str(SR),str(PUB/name)],check=True)
 peaks={n:peak(PUB/n)for n in ['master.mp3','final-mix.m4a']};worst=max(peaks.values())
 if worst<=-1.0:break
 gain-=worst+1.4
assert max(peaks.values())<=-1.0
r={'duration':D,'sampleRate':SR,'stockVoice':'am_michael','lastNarrationEnd':entries[-1]['end'],'originalCreatureSignature':{'file':'creature-signature.wav','sha256':hashlib.sha256((PUB/'creature-signature.wav').read_bytes()).hexdigest(),'events':signatures},'decodedCodecTruePeaksDBTP':peaks,'deliveryGainDB':gain,'silenceDrop':[68.10,68.65],'blackAt':69.84,'music':'Original procedural score and foley, no sampled commercial music.','audioHumanAudition':False};(PUB/'sound-provenance.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True)
