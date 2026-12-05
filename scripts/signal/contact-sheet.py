"""Inspect samples from the complete encoded film, not an independent storyboard."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import subprocess, sys, json
R=Path(__file__).resolve().parents[2];mode=sys.argv[1] if len(sys.argv)>1 else 'preview'
out=R/'work/signal/deliverables';film=out/('the-last-wing-ep01-the-signal-final.mp4' if mode=='final' else 'the-last-wing-ep01-the-signal-final-preview.mp4')
folder=R/f'work/signal/action-review-{mode}';folder.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype(str(R/'public/fonts/DejaVuSans.ttf'),14)
times=sorted(set([round(i+.25,3) for i in range(70)]+[round(a+i*.25,3) for a,b in [(12.4,20.9),(23.1,28.8),(35.5,40.8),(54.8,60),(67.1,69.75)] for i in range(int((b-a)*4)+1)]+[69.9]))
def frame(t,w=216,h=384):
 p=folder/f'{t:05.2f}.jpg'
 subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-ss',str(t),'-i',str(film),'-frames:v','1','-vf',f'scale={w}:{h}',str(p)],check=True)
 return Image.open(p).convert('RGB')
for start in range(0,len(times),16):
 group=times[start:start+16];sheet=Image.new('RGB',(864,408*((len(group)+3)//4)),'#101216');d=ImageDraw.Draw(sheet)
 for i,t in enumerate(group):
  im=frame(t);x=i%4*216;y=i//4*408;sheet.paste(im,(x,y));d.text((x+9,y+389),f'{t:05.2f}s',fill='#f7f2e6',font=font)
 sheet.save(folder/f'action-{group[0]:05.2f}-{group[-1]:05.2f}.jpg',quality=94)
summary=[.5,1.9,3.2,5.5,8.6,10.9,12.7,13.52,15.8,17.8,19.7,21.8,23.8,25.2,26.9,28.4,30.7,33.6,35.73,36.9,38.7,40.5,43.2,46.2,48,50.5,53.5,57.1,59.2,62,65,68.8]
sheet=Image.new('RGB',(1080,510*8),'#101216');d=ImageDraw.Draw(sheet)
for i,t in enumerate(summary):
 im=frame(t,270,480);x=i%4*270;y=i//4*510;sheet.paste(im,(x,y));d.text((x+9,y+487),f'{t:05.2f}s',fill='#f7f2e6',font=font)
sheet.save(out/f'episode1-signal-contact-sheet-{mode}.jpg',quality=95)
# Actual original-restored vs modified model views, not reconstructed reference images.
gallery=Image.new('RGB',(1404,948),'#101216');d=ImageDraw.Draw(gallery)
labels=['original-front','new-front','side-folded','rear-folded','rear-deployed','three-quarter','flight']
for i,name in enumerate(labels):
 source=R/'work/signal/characters'/f'{name}.png'
 if source.exists():
  im=Image.open(source).convert('RGB');im.thumbnail((351,439));gallery.paste(im,(i%4*351,i//4*474));d.text((i%4*351+10,i//4*474+445),name,fill='white',font=font)
gallery.save(out/'wangdoo-before-after-comparison.jpg',quality=96)
(folder/'sampling.json').write_text(json.dumps({'film':film.name,'times':times,'source':'Actual complete encoded film','visualInspection':'Not automatically marked passed; exported images must be inspected'},indent=2)+'\n')
print('Extracted',len(times),'whole-film/action samples and actual before/after model gallery')
