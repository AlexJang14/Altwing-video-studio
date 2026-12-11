"""Original mechanical-horror score/foley, licensed stock voices, no external service."""
from pathlib import Path
import numpy as np,wave,json,subprocess,hashlib
R=Path(__file__).resolve().parents[2];P=R/'public/wrong-wing';W=R/'work/wrong-wing/audio';W.mkdir(parents=True,exist_ok=True);SR=48000;rng=np.random.default_rng(20261207)
def env(n,a=.02,r=.12):
 t=np.arange(n)/SR;return np.minimum(1,t/max(a,.001))*np.minimum(1,(n/SR-t)/max(r,.001))
def tone(f,d):return np.sin(2*np.pi*f*np.arange(round(d*SR))/SR)
def noise(d,k=30):return np.convolve(rng.normal(size=round(d*SR)),np.ones(k)/k,mode='same')
def read(p):
 raw=subprocess.check_output(['/usr/bin/ffmpeg','-v','error','-i',str(p),'-ar',str(SR),'-ac','1','-f','f32le','-']);return np.frombuffer(raw,'<f4').astype(float)
def wav(p,a):
 if a.ndim==1:a=np.stack([a,a],-1)
 with wave.open(str(p),'wb')as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(a,-.98,.98)*32767).astype('<i2').tobytes())
D=71;fx=np.zeros((D*SR,2));voice=np.zeros_like(fx)
def add(a,at,g=.02,pan=0):
 x=round(at*SR);y=min(len(fx),x+len(a));fx[x:y,0]+=a[:y-x]*g*np.sqrt((1-pan)/2);fx[x:y,1]+=a[:y-x]*g*np.sqrt((1+pan)/2)
def tick(at,g=.025,f=430):
 d=.10;t=np.arange(round(d*SR))/SR;add((tone(f,d)+.14*noise(d,3))*np.exp(-t*42)*env(len(t),.002,.035),at,g)
def servo(at,d,g=.02,pan=0):
 t=np.arange(round(d*SR))/SR;a=(.50*np.sin(2*np.pi*(170*t+75*t*t))+.19*np.sin(2*np.pi*410*t)+.19*noise(d,18))*env(len(t),.07,.14);add(a,at,g,pan)
def scrape(at,d,g=.02,pan=0):
 t=np.arange(round(d*SR))/SR;add((noise(d,6)*(.40+.60*np.sin(2*np.pi*37*t)**2)+.15*np.sin(2*np.pi*(640*t+170*t*t)))*env(len(t),.08,.20),at,g,pan)
# The EXACT same original relay triplet recurs at every identification / retrieval cue.
motif=np.zeros(round(.63*SR))
for at,f in[(0,510),(.125,510),(.335,510)]:
 n=round(.09*SR);t=np.arange(n)/SR;a=(np.sin(2*np.pi*f*t)+.21*np.sin(2*np.pi*1370*t))*np.exp(-t*49)*env(n,.0015,.025);i=round(at*SR);motif[i:i+n]+=a
wav(P/'three-click-motif.wav',motif)
for at,g,p in[(.04,.030,-.15),(24.10,.016,.35),(27.10,.013,-.35),(41.10,.027,-.2),(44.08,.033,-.2),(49.65,.022,.25),(68.35,.035,.15)]:add(motif,at,g,p)
# Very low air pressure and deliberately sparse changing harmonic beds.
for at,d,g in[(0,2.60,.004),(3,6.8,.003),(10,7.8,.002),(18,7.8,.003),(26,2.5,.001),(29,4.8,.004),(34,7.8,.002),(42,17.8,.004),(60,6.8,.003),(67,3.8,.002)]:add(noise(d,180)*env(round(d*SR),.2,.2),at,g)
for at,d,g,f in[(0,2.6,.018,41.2),(3,6.8,.008,49),(10,5.7,.005,98),(16,7.5,.008,55),(28.5,5.0,.017,41.2),(34,7.7,.008,43.65),(42,10.7,.016,36.7),(53,6.8,.022,32.7),(60,6.8,.012,36.7),(67,3.8,.014,32.7)]:
 t=np.arange(round(d*SR))/SR;add((tone(f,d)+.13*tone(f*1.498,d)+.085*tone(f*2.014,d))*(.72+.28*np.sin(t*.72)**2)*env(len(t),.18,.3),at,g)
# Establish scale and distance, then recover warmth for the shared greeting.
servo(.05,1.5,.033);scrape(.48,.60,.028);servo(3.1,1.5,.010)
add(read(R/'public/call/two-tap-greeting.wav'),10.827,1.0)
for i,f in enumerate([261.63,329.63,392]):
 d=.55;t=np.arange(round(d*SR))/SR;add(tone(f,d)*np.exp(-t*4)*env(len(t),.015,.15),11.25+i*.18,.007)
for start,end,step,g in[(7.25,9.8,.40,.011),(18.7,19.8,.3,.009),(22.5,23.7,.35,.011),(25.2,27.7,.33,.011),(29.6,31,.23,.018),(32,34,.23,.017),(42.5,44.4,.24,.017)]:
 for at in np.arange(start,end,step):tick(float(at),g,115)
for at,d,g,p in[(15.8,.25,.012,0),(17.9,.40,.021,-.15),(18.35,.65,.024,.1),(19.05,.6,.025,-.1),(19.9,2.2,.010,0),(23.2,.5,.022,.25),(24.1,1.4,.032,.25),(26.3,1.1,.011,-.5),(27.8,.45,.016,-.5),(28.6,.6,.020,0),(30.7,.4,.035,.1),(31.1,1.6,.023,.1),(41.05,.65,.022,-.25),(42.1,2.5,.026,-.25),(44.2,1,.035,-.2),(46,2,.027,-.1),(48.2,1.4,.018,.2),(51.8,.55,.022,-.2),(54,2.0,.021,-.2),(58,1.7,.024,0),(60.2,1.5,.021,-.2),(62.6,1,.025,-.3),(63.45,.6,.039,0),(64.0,.4,.022,.2),(67.3,.8,.029,.15),(69.7,.7,.025,.15)]:servo(at,d,g,p)
for at in[18.12,18.55,18.95,19.45,23.30,24.72,42.45,44.55,44.90,45.20,47.3,51.7,55.5,57.0,62.75,63.25,63.7,64.1,68.2]:tick(at,.022,240)
# One pulse, one adjacent wall strike and the subsequent debris / retreat.
d=.13;t=np.arange(round(d*SR))/SR;add(np.sin(2*np.pi*(1150*t-1800*t*t))*env(len(t),.004,.06),29.34,.055,-.2)
d=.30;add(noise(d,9)*env(round(d*SR),.003,.2),29.39,.14,-.5);tick(29.39,.10,83)
for at in[29.48,29.59,29.70]:tick(at,.013,1300)
# Glass strikes are non-graphic, muffled and attached to the captive's motion.
for at in[45.30,45.80,46.30,46.80,47.30,47.80,48.30,48.80,49.30,49.80,50.30,50.80,51.30,51.80,52.30]:tick(at,.012,720)
for at,d,g,p in[(8.8,.7,.009,.5),(24.55,.6,.008,.35),(35.9,1.1,.010,.3),(44.9,1.4,.018,-.2),(46.6,1.3,.021,-.2),(50.2,1.2,.018,-.3),(54.1,1.2,.021,-.2),(57.5,1.3,.022,-.2),(61.7,.8,.015,-.4),(63.2,.65,.023,.25),(67.9,.6,.018,-.2),(69.5,.55,.025,0)]:scrape(at,d,g,p)
# Silence after recognition; a near-silent listening hold before the replacement is seen.
fx[round(24.73*SR):round(25.05*SR)]*=.08;fx[round(46.0*SR):round(46.60*SR)]*=.10
mask=np.zeros(D*SR)
for e in json.loads((P/'voice-timing.json').read_text()):
 a=read(P/e['file']);gain=.72 if e['role']=='narrator'else.57
 if e['role']=='station':
  # A gentle equipment-room reflection, not a cloned character / angry robot effect.
  a=np.convolve(a,np.array([.16,.68,.16]),mode='same');reverb=np.zeros(len(a)+round(.12*SR));reverb[:len(a)]+=a;delay=round(.052*SR);reverb[delay:delay+len(a)]+=a*.065;a=reverb
 x=round(e['at']*SR);y=min(len(voice),x+len(a));voice[x:y,0]+=a[:y-x]*gain;voice[x:y,1]+=a[:y-x]*gain;mask[max(0,x-2400):min(len(mask),y+4800)]=1
cs=np.r_[0,np.cumsum(mask)];idx=np.arange(len(mask));pad=1000;duck=(cs[np.minimum(len(mask),idx+pad+1)]-cs[np.maximum(0,idx-pad)])/(2*pad+1);fx*=1-duck[:,None]*.60
fx[round(70.76*SR):]=0;voice[round(70.76*SR):]=0
# Black first, a short metallic snap, then silence. No voice or advertisement follows it.
tick(70.845,.095,390);fx[round(70.945*SR):]=0
wav(W/'fx.wav',fx);wav(W/'narration.wav',voice);wav(W/'mix.wav',fx+voice)
subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/'mix.wav'),'-af','loudnorm=I=-17:TP=-1.8:LRA=10','-ar',str(SR),'-c:a','aac','-b:a','192k',str(P/'master.m4a')],check=True)
for out,name in[('fx-stem.flac','fx.wav'),('narration-stem.flac','narration.wav')]:subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(W/name),'-c:a','flac',str(P/out)],check=True)
(P/'sound-provenance.json').write_text(json.dumps({'duration':71,'originalScoreAndFoley':'Original deterministic NumPy synthesis, seed 20261207; existing original two-tap greeting reused','voiceRoles':{'narrator':'Kokoro am_michael','station':'Kokoro af_sarah'},'license':'Apache-2.0 model / MIT runtime; stock voices, no cloned identity, no paid service','threeClickMotifSHA256':hashlib.sha256((P/'three-click-motif.wav').read_bytes()).hexdigest(),'sameMotifRepeatedAt':[.04,24.10,27.10,41.10,44.08,49.65,68.35],'singleDronePulse':29.34,'singleWallStrike':29.39,'blackCut':70.82,'finalMetallicSnap':70.845,'silenceAfter':70.945,'humanAudioAudition':False},indent=2)+'\n')
print('Complete original 71-second sound master, lossless stems and six spoken cues exported.',flush=True)
