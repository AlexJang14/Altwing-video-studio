from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys,json
ROOT=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview';out=ROOT/'work/wing-reveal/deliverables';film=out/('the-last-wing-ep01-wing-reveal-final.mp4'if mode=='final'else'the-last-wing-ep01-wing-reveal-final-preview.mp4');frames=ROOT/f'work/wing-reveal/review-{mode}';frames.mkdir(exist_ok=True,parents=True)
times=[.5,2.1,3.5,6,8.8,10.4,11.85,12.1,13.9,15.9,17.2,18.4,19.8,21.4,23.3,24.5,25.3,27.5,28.9,31.3,33.5,35.4,37.3,39.8,42.8,44.8,46.5,48.7,49.9,51.5,53.3,54.8,55.7,57.2,60.5,62.2,64.1,65.9,67.5,67.88]
w,h=270,480;sheet=Image.new('RGB',(w*4,(h+34)*10),(16,18,22));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(ROOT/'public/fonts/DejaVuSans.ttf'),14)
for i,t in enumerate(times):
 p=frames/f'{t:05.2f}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(film),'-frames:v','1','-vf',f'scale={w}:{h}',str(p)],check=True);im=Image.open(p).convert('RGB');x=i%4*w;y=i//4*(h+34);sheet.paste(im,(x,y));draw.text((x+10,y+h+9),f'{t:05.2f} s',(231,224,207),font=font)
sheet.save(out/f'episode1-contact-sheet-{mode}.jpg',quality=90);print(out/f'episode1-contact-sheet-{mode}.jpg')
# Nine actual expression / Wing renders, not generated illustrations.
folder=ROOT/'work/wing-reveal/characters'
gallery=Image.new('RGB',(1080,1350),(16,18,22))
for i,n in enumerate(['happy','curious','surprised','frightened','protective','relieved','scout-attachment','boost-attachment','shield-attachment']):
 p=folder/f'{n}.png'
 if p.exists():gallery.paste(Image.open(p).convert('RGB').resize((360,450)),(i%3*360,i//3*450))
gallery.save(out/'wangdoo-expression-contact-sheet.jpg',quality=94)
