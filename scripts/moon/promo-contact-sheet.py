from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess
R=Path(__file__).resolve().parents[2];O=R/'work/moon/deliverables';W=R/'work/moon/promo-review';W.mkdir(parents=True,exist_ok=True)
film=O/'meet-wangdoo-moon-opened-altwing-promo.mp4';times=[.7,2.1,3.5,4.6,5.5,6.5,7.6,9.6,11.8,14.8,16.8,18.8]
sheet=Image.new('RGB',(1080,1530),'#101216');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(R/'public/fonts/DejaVuSans.ttf'),16)
for i,t in enumerate(times):
 p=W/f'{t:.2f}.jpg';subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-ss',str(t),'-i',str(film),'-frames:v','1','-vf','scale=270:480',str(p)],check=True)
 x=i%4*270;y=i//4*510;sheet.paste(Image.open(p),(x,y+30));draw.text((x+9,y+7),f'{t:.2f}s',fill='#f7f2e6',font=font)
sheet.save(O/'moon-opened-altwing-promo-contact-sheet.jpg',quality=96)
