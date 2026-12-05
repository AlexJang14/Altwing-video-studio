"""Targeted 2D brand edit. Reuses the frozen, native Episode 1; no 3D rerender."""
from pathlib import Path
import subprocess,json,hashlib,os,wave,argparse
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[2];P=R/'public/brand-integration';W=R/'work/brand';O=W/'deliverables'
for p in [P,W,O]:p.mkdir(parents=True,exist_ok=True)
BASE=R/'input/the-last-wing-ep01-who-called-wangdoo-final.mp4'
if not BASE.exists():BASE=R/'work/call/github-native-deliverables/the-last-wing-ep01-who-called-wangdoo-final.mp4'
if os.environ.get('ALTWING_BASE_FILM'):BASE=Path(os.environ['ALTWING_BASE_FILM'])
BASE_SHA='a912370fcaf7f9ed0d53a772e737b051e5c2e3867f7319e0b1a746aee8bc5c49'
PEARL='#F7F2E6';GOLD='#E6BB65';BLUE='#45D9FF';BLACK='#101216';MUTED='#C6C1B8'
layout=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(size,bold=False):return ImageFont.truetype(str(R/'public/fonts'/('DejaVuSans-Bold.ttf'if bold else'DejaVuSans.ttf')),size)
def canvas(bg=(0,0,0,0)):return Image.new('RGBA',(1080,1920),bg)
def txt(im,s,x,y,size=36,c=PEARL,bold=False,center=False,role=None):
 d=ImageDraw.Draw(im);f=font(size,bold);box=d.textbbox((0,0),s,font=f);w=box[2]-box[0]
 if center:x-=w/2
 d.text((round(x),y),s,font=f,fill=c,stroke_width=0)
 b=d.textbbox((round(x),y),s,font=f)
 assert b[0]>=0 and b[2]<=1080 and b[1]>=0 and b[3]<=1920,(s,b)
 layout.append({'text':s,'bounds':list(b),'fontPixels':size,'role':role or 'support','phoneEquivalentAt360px':size/3})
def wordmark(im,x,y,width):
 logo=Image.open(P/'official-altwing-wordmark.png').convert('RGBA');height=round(logo.height*width/logo.width);logo=logo.resize((width,height),Image.Resampling.LANCZOS);im.alpha_composite(logo,(x,y));return height
def save(im,name):im.save(P/name)
def plate(im,box,alpha=250):ImageDraw.Draw(im).rounded_rectangle(box,radius=8,fill=(16,18,22,alpha))
def graphics():
 im=canvas();plate(im,(48,90,570,228));wordmark(im,80,99,258);txt(im,'AN ALTWING ORIGINAL',82,179,25,GOLD,True,role='opening identity');save(im,'opening.png')
 im=canvas();plate(im,(64,1328,728,1508));d=ImageDraw.Draw(im);d.rectangle((64,1348,68,1488),fill=GOLD)
 txt(im,'WANGDOO',96,1342,62,PEARL,True,role='character identity');txt(im,'YOUR ALTWING GUIDE',99,1428,32,GOLD,True,role='character relationship');save(im,'wangdoo-guide.png')
 im=canvas();d=ImageDraw.Draw(im)
 # The former tiny URL and choice plate are replaced; the final greeting is untouched.
 d.rectangle((40,1320,1040,1920),fill=(7,10,15,255))
 d.line((82,1352,478,1352),fill=BLUE,width=3);d.line((536,1352,932,1352),fill=GOLD,width=3)
 txt(im,'A',88,1370,60,BLUE,True,role='vote');txt(im,'OPEN THE',152,1380,36,PEARL,True,role='vote');txt(im,'CHAMBER',152,1426,36,PEARL,True,role='vote')
 txt(im,'B',543,1370,60,GOLD,True,role='vote');txt(im,'RETURN TO',609,1380,36,PEARL,True,role='vote');txt(im,'THE SHIP',609,1426,36,PEARL,True,role='vote')
 txt(im,'COMMENT A OR B',507,1494,48,GOLD,True,True,role='primary interaction');txt(im,'YOU DECIDE EPISODE 2',507,1560,28,PEARL,True,True,role='vote')
 plate(im,(62,272,960,590),246);wordmark(im,88,288,224)
 txt(im,'WANGDOO HAS HIS WINGS.',89,378,31,PEARL,True,role='brand connection')
 txt(im,'WHAT COULD YOURS BE?',88,424,42,GOLD,True,role='brand connection')
 txt(im,'FIND MY WING — ALTWING.ORG',89,507,35,BLUE,True,role='main website CTA');save(im,'decision.png')
 # Promotional picture overlays mask only baked story captions/identifier, never the face.
 im=canvas();d=ImageDraw.Draw(im);d.rectangle((0,0,1080,466),fill=(16,18,22,255));d.rectangle((0,1500,1080,1920),fill=(16,18,22,255))
 txt(im,'MEET WANGDOO',540,135,31,GOLD,True,True);txt(im,'WHAT IF YOU HAVEN’T',540,214,52,PEARL,True,True);txt(im,'FOUND YOUR WING YET?',540,280,52,PEARL,True,True)
 txt(im,'YOUR ALTWING GUIDE',540,1540,38,GOLD,True,True);txt(im,'THE LAST WING · A CINEMATIC STORY',540,1660,25,MUTED,False,True);save(im,'promo-front.png')
 im=canvas();d=ImageDraw.Draw(im);d.rectangle((0,1510,1080,1920),fill=(16,18,22,255));txt(im,'WANGDOO HAS HIS WINGS.',540,1532,43,PEARL,True,True);txt(im,'THE LAST WING · A CINEMATIC STORY',540,1660,25,MUTED,False,True);save(im,'promo-wings.png')
 im=canvas();txt(im,'WHAT COULD YOURS BE?',540,124,48,GOLD,True,True);txt(im,'ACTUAL ALTWING WEBSITE',540,1730,25,MUTED,False,True);save(im,'promo-website.png')
 im=canvas();txt(im,'EXPLORE ENGINEERING.',540,180,47,PEARL,True,True);txt(im,'TRY REAL CHALLENGES.',540,250,43,GOLD,True,True)
 txt(im,'THE LOST SENSOR LAB',540,484,34,GOLD,True,True);txt(im,'Discover what interests you.',540,1510,39,PEARL,False,True);txt(im,'ACTUAL INTERACTIVE LAB CAPTURE',540,1640,25,MUTED,False,True)
 txt(im,'Website activities are educational simulations.',540,1712,26,MUTED,False,True);save(im,'promo-lab.png')
 im=canvas((16,18,22,255));wordmark(im,240,459,600);txt(im,'Everyone has their own wings.',540,738,35,PEARL,False,True)
 d=ImageDraw.Draw(im);d.rounded_rectangle((246,910,834,1014),radius=8,fill=BLUE);txt(im,'Find My Wing',540,931,40,BLACK,True,True,role='promo CTA')
 txt(im,'ALTWING.ORG',540,1088,82,GOLD,True,True,role='promo URL');txt(im,'LINK IN BIO',540,1222,30,PEARL,True,True)
 txt(im,'Story Wings are fictional; they are not website abilities.',540,1680,25,MUTED,False,True);save(im,'promo-end.png')
 (P/'layout-measurements.json').write_text(json.dumps({'canvas':[1080,1920],'importantTextBottomLimit':1620,'mainWordmarkSource':'Actual production SiteHeader Brand component screenshot','introTiming':[14,16.7],'decisionTiming':[61,66],'mainEndingUnchanged':[66,70],'text':layout},indent=2)+'\n')
def ff(args,log):
 with (W/log).open('w')as f:subprocess.run(['ffmpeg','-hide_banner','-v','warning','-y',*map(str,args)],stdout=f,stderr=subprocess.STDOUT,check=True)
def main_film():
 assert BASE.exists()and sha(BASE)==BASE_SHA,'Stop: base film is missing or differs from the verified native film'
 out=O/'the-last-wing-ep01-altwing-branded-final.mp4'
 graph=';'.join([
  "[0:v]drawbox=x=58:y=113:w=525:h=48:color=0x101216:t=fill:enable='lt(t,3.5)',drawbox=x=40:y=1320:w=1000:h=600:color=0x070a0f:t=fill:enable='gte(t,61)*lt(t,66)'[base]",
  '[1:v]format=rgba,fade=t=in:st=0:d=0.16:alpha=1,fade=t=out:st=3.25:d=0.25:alpha=1[opening]',
  '[2:v]format=rgba,fade=t=in:st=14:d=0.20:alpha=1,fade=t=out:st=16.45:d=0.25:alpha=1[intro]',
  '[3:v]format=rgba,fade=t=in:st=61:d=0.16:alpha=1,fade=t=out:st=65.8:d=0.2:alpha=1[vote]',
  "[base][opening]overlay=0:0:enable='lt(t,3.5)'[b]",
  "[b][intro]overlay=0:0:enable='gte(t,14)*lt(t,16.7)'[c]",
  "[c][vote]overlay=0:0:enable='gte(t,61)*lt(t,66)',format=yuv420p[v]"
 ])
 ff(['-i',BASE,'-loop','1','-framerate','30','-i',P/'opening.png','-loop','1','-framerate','30','-i',P/'wangdoo-guide.png','-loop','1','-framerate','30','-i',P/'decision.png','-filter_complex_threads','1','-filter_complex',graph,'-map','[v]','-map','0:a:0','-t','70','-r','30','-c:v','libx264','-preset','fast','-crf','16','-threads','2','-c:a','copy','-movflags','+faststart',out],'main-render.log');print(out,flush=True)
def promo_audio():
 sr=48000;n=20*sr;t=np.arange(n)/sr;rng=np.random.default_rng(417);audio=np.zeros(n)
 # Original restrained, warm electronic bed, with no borrowed music or story dialogue.
 fade=np.minimum(t/.5,1)*np.minimum((20-t)/.6,1)
 for f,g in [(98,.008),(146.832,.005),(196,.003)]:audio+=g*np.sin(2*np.pi*f*t)*fade
 for i in range(36):
  start=.3+i*.52;f=[392,440,587.33,493.88,392,659.25][i%6];d=.8;x=round(start*sr);j=np.arange(round(d*sr))/sr;bell=(np.sin(2*np.pi*f*j)+.16*np.sin(2*np.pi*2*f*j))*np.exp(-j*6)*np.minimum(j/.015,1)*.011;y=min(n,x+len(bell));audio[x:y]+=bell[:y-x]
 voice=np.zeros(n);timing=json.loads((P/'promo-voice-timing.json').read_text())['lines']
 for line in timing:
  with wave.open(str(P/line['file']),'rb')as f:a=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)/32768;rate=f.getframerate()
  a=np.interp(np.arange(round(len(a)*sr/rate))*rate/sr,np.arange(len(a)),a);x=round(line['start']*sr);voice[x:x+len(a)]+=a*.78
  audio[max(0,x-2000):min(n,x+len(a)+4000)]*=.48
 mix=np.stack([audio+voice,audio+voice],axis=1)
 with wave.open(str(W/'promo-mix.wav'),'wb')as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(sr);f.writeframes((np.clip(mix,-.99,.99)*32767).astype('<i2').tobytes())
 ff(['-i',W/'promo-mix.wav','-af','loudnorm=I=-17:TP=-2:LRA=9','-ar','48000','-c:a','aac','-b:a','192k',P/'promo-final-mix.m4a'],'promo-mix.log')
 def stamp(t):
  v=round(t*1000);return f'{v//3600000:02d}:{v//60000%60:02d}:{v//1000%60:02d},{v%1000:03d}'
 (P/'promo-narration.srt').write_text('\n\n'.join(f"{i+1}\n{stamp(e['start'])} --> {stamp(e['end'])}\n{e['text']}"for i,e in enumerate(timing))+'\n')
def promo(front_only=False):
 promo_audio();clips=[]
 inputs=[(BASE,0,3,'promo-front.png','setpts=PTS*2.142857143,'),(BASE,21,4,'promo-wings.png',''),(P/'altwing-homepage-capture.mp4',0,2,'promo-website.png','scale=900:1432,pad=1080:1920:90:260:color=0x101216,'),(P/'altwing-find-my-wing-capture.mp4',0,2,'promo-website.png','scale=900:1432,pad=1080:1920:90:260:color=0x101216,'),(P/'altwing-lost-sensor-capture.mp4',0,5,'promo-lab.png','scale=900:834,pad=1080:1920:90:610:color=0x101216,')]
 for i,(source,start,duration,overlay,scale)in enumerate(inputs):
  out=W/f'promo-clip-{i}.mp4';clips.append(out)
  if front_only and i>0:
   assert out.exists();continue
  ff(['-ss',start,'-t',1.4 if i==0 else duration,'-i',source,'-loop','1','-framerate','30','-i',P/overlay,'-filter_complex_threads','1','-filter_complex',f'[0:v]{scale}setsar=1,fps=30[b];[b][1:v]overlay=0:0,format=yuv420p[v]','-map','[v]','-an','-t',duration,'-r','30','-c:v','libx264','-preset','fast','-crf','17','-threads','2',out],f'promo-clip-{i}.log')
 out=W/'promo-clip-5.mp4';clips.append(out)
 if not front_only:ff(['-loop','1','-framerate','30','-i',P/'promo-end.png','-vf','fade=t=in:st=0:d=0.18,format=yuv420p','-an','-t','4','-c:v','libx264','-preset','fast','-crf','17','-threads','2',out],'promo-clip-5.log')
 listing=W/'promo-concat.txt';listing.write_text(''.join(f"file '{p.resolve()}'\n"for p in clips));out=O/'meet-wangdoo-discover-your-wing-promo.mp4'
 ff(['-f','concat','-safe','0','-i',listing,'-i',P/'promo-final-mix.m4a','-map','0:v','-map','1:a','-c','copy','-t','20','-movflags','+faststart',out],'promo-assemble.log');print(out,flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['graphics','main','promo','promo-front','all']);a=parser.parse_args()
 if a.mode in ['graphics','all']:graphics()
 if a.mode in ['main','all']:main_film()
 if a.mode in ['promo','all']:promo()
 if a.mode=='promo-front':promo(front_only=True)
