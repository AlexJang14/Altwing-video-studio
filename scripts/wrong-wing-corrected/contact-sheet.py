"""Sample the complete encoded film in one sequential decode, including action detail."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys,json,hashlib
R=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview';out=R/'work/wrong-wing-corrected/deliverables';film=out/('the-last-wing-ep01-the-wrong-wing-corrected.mp4'if mode=='final'else'the-last-wing-ep01-the-wrong-wing-corrected-preview.mp4')
folder=R/f'work/wrong-wing-corrected/action-review-{mode}';folder.mkdir(parents=True,exist_ok=True);font=ImageFont.truetype(str(R/'public/fonts/DejaVuSans.ttf'),14)
times=sorted(set([round(i+.25,3)for i in range(68)]+[round(a+i*.10,3)for a,b in[(0,2.6),(13.2,15.8),(17,27),(27,36),(40.5,52),(52,58),(58,67.8)]for i in range(int((b-a)*10)+1)]+[67.9]))
summary=[.6,1.9,2.8,3.6,5.8,8.2,10.9,13.8,14.8,17.5,19.3,20.4,21.2,22.0,22.75,23.5,24.4,25.5,26.4,27.8,28.8,29.2,30.4,31.4,32.5,34.4,36.4,37.5,39.7,41.5,43.4,44.8,45.9,46.8,48.5,50.7,51.4,53.5,57.5,59.3,60.6,61.8,63.2,64.6,65.7,66.9,67.7,67.9]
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
