"""Sample the complete encoded film in one sequential decode, including action detail."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys,json,hashlib
R=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview';out=R/'work/perfect-wing/deliverables';film=out/('the-last-wing-ep01-the-perfect-wing-final.mp4'if mode=='final'else'the-last-wing-ep01-the-perfect-wing-preview.mp4')
folder=R/f'work/perfect-wing/action-review-{mode}';folder.mkdir(parents=True,exist_ok=True);font=ImageFont.truetype(str(R/'public/fonts/DejaVuSans.ttf'),14)
times=sorted(set([round(i+.25,3)for i in range(65)]+[round(i*.10,3)for i in range(649)]+[64.9]))
summary=[.65,1.9,3.6,4.6,5.9,8.4,10.8,12.4,13.9,15.5,16.4,17.7,18.1,19.2,20.1,21.9,22.8,23.32,24.2,25.2,26.7,28.5,30.7,32.5,34.5,36.3,38.6,39.6,40.9,42.1,43.8,46.5,48.7,49.6,53.5,55.5,56.6,57.5,59,60.3,61.2,61.7,62.5,63.5,64.2,64.5,64.75,64.9]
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
sheet=Image.new('RGB',(1096,510*((len(summary)+3)//4)),'#101216');d=ImageDraw.Draw(sheet)
for i,t in enumerate(summary):
 x=i%4*274;y=i//4*510;sheet.paste(frame(t,270,480),(x,y));d.text((x+9,y+487),f'{t:05.2f}s',fill='#f7f2e6',font=font)
sheet.save(out/f'episode1-perfect-wing-contact-sheet-{mode}.jpg',quality=95)
assert hashlib.sha256(film.read_bytes()).hexdigest()==film_sha,'Film changed during extraction'
(folder/'sampling.json').write_text(json.dumps({'film':film.name,'fileSHA256':film_sha,'times':times,'actualSourceFrames':frames,'actualFrameTimes':[n/30 for n in frames],'source':'Actual complete encoded film, one sequential decode; no repeated fast seeking','visualInspection':'Exported images require actual inspection; no automatic visual PASS'},indent=2)+'\n');print('Extracted',len(times),'action samples and',len(summary),'summary frames from one complete sequential decode.')
