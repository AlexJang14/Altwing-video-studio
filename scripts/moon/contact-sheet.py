"""Inspect samples from the complete encoded film, not an independent storyboard."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import subprocess, sys, json
R=Path(__file__).resolve().parents[2];mode=sys.argv[1] if len(sys.argv)>1 else 'preview'
out=R/'work/moon/deliverables';film=out/('the-last-wing-ep01-the-moon-opened-final.mp4' if mode=='final' else 'the-last-wing-ep01-the-moon-opened-final-preview.mp4')
folder=R/f'work/moon/action-review-{mode}';folder.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype(str(R/'public/fonts/DejaVuSans.ttf'),14)
times=sorted(set([round(i+.25,3) for i in range(74)]+[round(a+i*.25,3) for a,b in [(7,10),(12,18),(24,28),(34,46.5),(56,63),(70,73.75)] for i in range(int((b-a)*4)+1)]+[73.9]))
def frame(t,w=216,h=384):
 p=folder/f'{t:05.2f}.jpg'
 subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(film),'-frames:v','1','-vf',f'scale={w}:{h}',str(p)],check=True)
 return Image.open(p).convert('RGB')
for start in range(0,len(times),16):
 group=times[start:start+16];sheet=Image.new('RGB',(864,408*((len(group)+3)//4)),'#101216');d=ImageDraw.Draw(sheet)
 for i,t in enumerate(group):
  im=frame(t);x=i%4*216;y=i//4*408;sheet.paste(im,(x,y));d.text((x+9,y+389),f'{t:05.2f}s',fill='#f7f2e6',font=font)
 sheet.save(folder/f'action-{group[0]:05.2f}-{group[-1]:05.2f}.jpg',quality=94)
summary=[.5,2.5,5.5,8.5,10.5,12.5,14,16.5,18.5,20,21.5,23.5,26,29.5,31.6,35.7,37.6,39,41.8,43.5,45,47,51,55,57,60,62,64.5,68,70.8,72.3,73.3]
sheet=Image.new('RGB',(1080,510*8),'#101216');d=ImageDraw.Draw(sheet)
for i,t in enumerate(summary):
 im=frame(t,270,480);x=i%4*270;y=i//4*510;sheet.paste(im,(x,y));d.text((x+9,y+487),f'{t:05.2f}s',fill='#f7f2e6',font=font)
sheet.save(out/f'episode1-moon-contact-sheet-{mode}.jpg',quality=95)
# The supplied reference is only visible inline in the conversation. Never
# manufacture a supposed original or call a model-vs-model layout a comparison.
gallery=Image.new('RGB',(1080,764),'#101216');d=ImageDraw.Draw(gallery)
labels=['front','side','back','three-quarter','scout','flight','lights-off']
for i,name in enumerate(labels):
 p=R/'work/moon/characters'/f'{name}.png'
 if p.exists():
  im=Image.open(p).convert('RGB');im.thumbnail((270,337));x=i%4*270;y=i//4*367;gallery.paste(im,(x,y+25));d.text((x+12,y+5),name,fill='white',font=font)
d.text((818,396),'Reference binary unavailable.',fill='#e6bb65',font=font)
d.text((818,423),'Original not reconstructed.',fill='white',font=font)
d.text((818,450),'Qualitative review only.',fill='white',font=font)
gallery.save(out/'wangdoo-model-and-reference-availability.jpg',quality=96)
(folder/'sampling.json').write_text(json.dumps({'film':film.name,'times':times,'source':'Actual complete encoded film','visualInspection':'Not automatically marked passed; requires inspection of exported images'},indent=2)+'\n')
print('Extracted',len(times),'whole-film/action frames and neutral model gallery')
