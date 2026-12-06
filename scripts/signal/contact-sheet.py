"""Sample the complete encoded film in one sequential decode, including action detail."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys,json,hashlib
R=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview';out=R/'work/signal/deliverables';film=out/('the-last-wing-ep01-the-signal-final.mp4'if mode=='final'else'the-last-wing-ep01-the-signal-final-preview.mp4')
folder=R/f'work/signal/action-review-{mode}';folder.mkdir(parents=True,exist_ok=True);font=ImageFont.truetype(str(R/'public/fonts/DejaVuSans.ttf'),14)
times=sorted(set([round(i+.25,3)for i in range(70)]+[round(a+i*.25,3)for a,b in[(12.4,20.9),(23.1,28.8),(35.5,40.8),(54.8,60),(67.1,69.75)]for i in range(int((b-a)*4)+1)]+[69.9]))
summary=[.5,1.9,3.2,5.5,8.6,10.9,12.7,13.52,15.8,17.8,19.7,21.8,23.8,25.2,26.9,28.4,30.7,33.6,35.73,36.9,38.7,40.5,43.2,46.2,48,50.5,53.5,57.1,59.2,62,65,68.8]
frames=sorted(set(round(t*30)for t in times+summary));lookup={n:i+1 for i,n in enumerate(frames)}
def select_expression(ns):
 if len(ns)==1:return f'eq(n,{ns[0]})'
 middle=len(ns)//2;return '('+select_expression(ns[:middle])+'+'+select_expression(ns[middle:])+')'
expression=select_expression(frames);film_sha=hashlib.sha256(film.read_bytes()).hexdigest()
subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(film),'-vf',f'select={expression.replace(",",chr(92)+",")},scale=540:960','-vsync','0','-q:v','2',str(folder/'sequential-%04d.jpg')],check=True)
assert all((folder/f'sequential-{lookup[n]:04d}.jpg').is_file()for n in frames)
def frame(t,w=216,h=384):return Image.open(folder/f'sequential-{lookup[round(t*30)]:04d}.jpg').convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
for start in range(0,len(times),16):
 group=times[start:start+16];sheet=Image.new('RGB',(880,408*((len(group)+3)//4)),'#101216');d=ImageDraw.Draw(sheet)
 for i,t in enumerate(group):
  x=i%4*220;y=i//4*408;sheet.paste(frame(t),(x,y));d.text((x+9,y+389),f'{t:05.2f}s',fill='#f7f2e6',font=font)
 sheet.save(folder/f'action-{group[0]:05.2f}-{group[-1]:05.2f}.jpg',quality=94)
sheet=Image.new('RGB',(1096,510*8),'#101216');d=ImageDraw.Draw(sheet)
for i,t in enumerate(summary):
 x=i%4*274;y=i//4*510;sheet.paste(frame(t,270,480),(x,y));d.text((x+9,y+487),f'{t:05.2f}s',fill='#f7f2e6',font=font)
sheet.save(out/f'episode1-signal-contact-sheet-{mode}.jpg',quality=95)
gallery=Image.new('RGB',(1404,948),'#101216');d=ImageDraw.Draw(gallery)
for i,name in enumerate(['original-front','new-front','side-folded','rear-folded','rear-deployed','three-quarter','flight']):
 p=R/'work/signal/characters'/f'{name}.png'
 if p.exists():
  im=Image.open(p).convert('RGB');im.thumbnail((351,439));gallery.paste(im,(i%4*351,i//4*474));d.text((i%4*351+10,i//4*474+445),name,fill='white',font=font)
gallery.save(out/'wangdoo-before-after-comparison.jpg',quality=96)
assert hashlib.sha256(film.read_bytes()).hexdigest()==film_sha,'Film changed during extraction'
(folder/'sampling.json').write_text(json.dumps({'film':film.name,'fileSHA256':film_sha,'times':times,'actualSourceFrames':frames,'actualFrameTimes':[n/30 for n in frames],'source':'Actual complete encoded film, one sequential decode; no repeated fast seeking','visualInspection':'Exported images require actual inspection; no automatic visual PASS'},indent=2)+'\n');print('Extracted',len(times),'action samples and',len(summary),'summary frames from one complete sequential decode.')
