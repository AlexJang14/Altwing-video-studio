"""Sample the complete encoded film in one sequential decode, including action detail."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys,json,hashlib
R=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview';out=R/'work/wrong-wing/deliverables';film=out/('the-last-wing-ep01-the-wrong-wing-final.mp4'if mode=='final'else'the-last-wing-ep01-the-wrong-wing-final-preview.mp4')
folder=R/f'work/wrong-wing/action-review-{mode}';folder.mkdir(parents=True,exist_ok=True);font=ImageFont.truetype(str(R/'public/fonts/DejaVuSans.ttf'),14)
times=sorted(set([round(i+.25,3)for i in range(71)]+[round(a+i*.20,3)for a,b in[(0,2.6),(10,18),(23.8,25),(26,31.4),(35.7,39.6),(42,53),(60,70.8)]for i in range(int((b-a)*5)+1)]+[70.9]))
summary=[.6,1.9,2.8,3.6,5.8,8.2,10.9,13.5,16.5,19.1,21.1,23.4,24.5,26.6,27.7,29.0,29.5,31.2,33.4,34.8,37.5,39.5,41.3,42.8,44.8,46.4,47.7,49.1,51.4,54.5,58.2,60.5,61.5,62.5,63.3,64.0,65.7,67.5,68.8,69.9,70.7,70.9]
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
sheet.save(out/f'episode1-wrong-wing-contact-sheet-{mode}.jpg',quality=95)
assert hashlib.sha256(film.read_bytes()).hexdigest()==film_sha,'Film changed during extraction'
(folder/'sampling.json').write_text(json.dumps({'film':film.name,'fileSHA256':film_sha,'times':times,'actualSourceFrames':frames,'actualFrameTimes':[n/30 for n in frames],'source':'Actual complete encoded film, one sequential decode; no repeated fast seeking','visualInspection':'Exported images require actual inspection; no automatic visual PASS'},indent=2)+'\n');print('Extracted',len(times),'action samples and',len(summary),'summary frames from one complete sequential decode.')
