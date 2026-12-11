from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,json,hashlib
root=Path('work/wrong-wing/deliverables');film=root/'altwing-find-your-own-wing-horror-promo-15s.mp4';frames=[18,72,135,195,231,276,315,369,426];folder=Path('work/wrong-wing/promo-review');folder.mkdir(parents=True,exist_ok=True)
expression='+'.join(f'eq(n\\,{n})'for n in frames)
subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(film),'-vf',f'select={expression},scale=540:960','-vsync','0','-q:v','2',str(folder/'frame-%02d.jpg')],check=True)
sheet=Image.new('RGB',(822,1530),'#101216');d=ImageDraw.Draw(sheet);font=ImageFont.truetype('public/fonts/DejaVuSans.ttf',14)
for i,n in enumerate(frames):
 im=Image.open(folder/f'frame-{i+1:02d}.jpg').convert('RGB').resize((270,480),Image.Resampling.LANCZOS);x=i%3*274;y=i//3*510;sheet.paste(im,(x,y));d.text((x+8,y+488),f'{n/30:.2f}s',font=font,fill='#f7f2e6')
sheet.save(root/'altwing-promo-contact-sheet.jpg',quality=96)
(folder/'sampling.json').write_text(json.dumps({'file':film.name,'sha256':hashlib.sha256(film.read_bytes()).hexdigest(),'frames':frames,'source':'One sequential decode of the actual complete encoded 15-second Reel','visualInspection':'Requires actual inspection; no automatic visual PASS'},indent=2)+'\n')
