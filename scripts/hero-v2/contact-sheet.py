from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys,json
ROOT=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview';out=ROOT/'work/hero-v2/deliverables';film=out/('the-last-wing-ep01-the-last-light-wangdoo-hero-v2-final.mp4'if mode=='final'else'the-last-wing-ep01-the-last-light-wangdoo-hero-v2-final-preview.mp4');frames=ROOT/f'work/hero-v2/review-{mode}';frames.mkdir(exist_ok=True,parents=True)
times=[.4,1.7,2.4,4.2,5.8,7.8,10.1,12.5,13.7,15.5,18.5,21.5,22.7,23.5,25.8,27.8,29.4,30.6,31.8,33.4,34.5,36.2,37.9,39.4,41,43.3,45.7,46.4,47.4,50.4,53,54.8,56.9,58.1,60.5,61.3,62.3,64.5,68.5,69.5]
w,h=270,480;sheet=Image.new('RGB',(w*4,(h+34)*10),(16,18,22));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(ROOT/'public/fonts/DejaVuSans.ttf'),14)
for i,t in enumerate(times):
 p=frames/f'{t:05.2f}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(film),'-frames:v','1','-vf',f'scale={w}:{h}',str(p)],check=True);im=Image.open(p).convert('RGB');x=i%4*w;y=i//4*(h+34);sheet.paste(im,(x,y));draw.text((x+10,y+h+9),f'{t:05.2f} s',(231,224,207),font=font)
sheet.save(out/f'episode1-contact-sheet-{mode}.jpg',quality=90);print(out/f'episode1-contact-sheet-{mode}.jpg')
# Six actual model views; no generated illustrations substituted for rendered mesh.
folder=ROOT/'work/hero-v2/characters'
gallery=Image.new('RGB',(1620,1350),(16,18,22))
for i,n in enumerate(['front-happy','three-quarter-neutral','side-profile','rear-equipment','walking','flying-boost']):
 p=folder/f'{n}.png'
 if p.exists():gallery.paste(Image.open(p).convert('RGB').resize((540,675)),(i%3*540,i//3*675))
gallery.save(out/'wangdoo-hero-v2-six-views.jpg',quality=95)
