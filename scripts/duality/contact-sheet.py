from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys,json
ROOT=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview';out=ROOT/'work/duality/deliverables';film=out/('the-last-wing-ep01-it-knows-wangdoo-final.mp4'if mode=='final'else'the-last-wing-ep01-it-knows-wangdoo-final-preview.mp4');frames=ROOT/f'work/duality/review-{mode}';frames.mkdir(exist_ok=True,parents=True)
times=[.4,1.7,2.8,4.2,5.8,7.8,10.1,12.5,14.0,15.5,18.5,19.4,20.8,21.5,22.7,23.8,25.8,27.8,29.4,30.6,32.0,33.4,34.5,36.2,37.9,39.4,41,43.3,45.7,48.9,51.8,54.8,56.9,58.8,60.5,61.3,62.7,63.4,65.5,69.5]
w,h=270,480;sheet=Image.new('RGB',(w*4,(h+34)*10),(16,18,22));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(ROOT/'public/fonts/DejaVuSans.ttf'),14)
for i,t in enumerate(times):
 p=frames/f'{t:05.2f}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(film),'-frames:v','1','-vf',f'scale={w}:{h}',str(p)],check=True);im=Image.open(p).convert('RGB');x=i%4*w;y=i//4*(h+34);sheet.paste(im,(x,y));draw.text((x+10,y+h+9),f'{t:05.2f} s',(231,224,207),font=font)
sheet.save(out/f'episode1-contact-sheet-{mode}.jpg',quality=90);print(out/f'episode1-contact-sheet-{mode}.jpg')
# Eight actual model views. The source reference remains visible in the conversation;
# no reference pixels or fake side-by-side are manufactured.
folder=ROOT/'work/duality/characters';gallery=Image.new('RGB',(2160,1350),(16,18,22))
for i,n in enumerate(['front-happy','front-surprised','three-quarter','rear-core','rear-scout','walking','flying-boost','beside-astronaut']):
 p=folder/f'{n}.png'
 if p.exists():gallery.paste(Image.open(p).convert('RGB').resize((540,675)),(i%4*540,i//4*675))
gallery.save(out/'wangdoo-duality-eight-views.jpg',quality=95)
