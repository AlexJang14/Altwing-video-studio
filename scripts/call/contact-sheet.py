from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys,json
ROOT=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview';out=ROOT/'work/call/deliverables';film=out/('the-last-wing-ep01-who-called-wangdoo-final.mp4'if mode=='final'else'the-last-wing-ep01-who-called-wangdoo-final-preview.mp4');frames=ROOT/f'work/call/review-{mode}';frames.mkdir(exist_ok=True,parents=True)
times=[.4,2.4,5.8,8.7,11.2,12.8,13.22,14.2,17.9,19.6,20.8,21.7,22.7,23.8,24.9,26.9,28.7,29.4,30.6,32.3,33.4,34.8,36.2,37.9,39.3,40.2,42.8,45.6,47.4,49.5,50.8,52.3,54.8,57.0,59.4,61.5,63.8,66.9,67.52,69.2]
w,h=270,480;sheet=Image.new('RGB',(w*4,(h+34)*10),(16,18,22));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(ROOT/'public/fonts/DejaVuSans.ttf'),14)
for i,t in enumerate(times):
 p=frames/f'{t:05.2f}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(film),'-frames:v','1','-vf',f'scale={w}:{h}',str(p)],check=True);im=Image.open(p).convert('RGB');x=i%4*w;y=i//4*(h+34);sheet.paste(im,(x,y));draw.text((x+10,y+h+9),f'{t:05.2f} s',(231,224,207),font=font)
sheet.save(out/f'episode1-contact-sheet-{mode}.jpg',quality=90);print(out/f'episode1-contact-sheet-{mode}.jpg')
# Eight actual model views. The source reference remains visible in the conversation;
# no reference pixels or fake side-by-side are manufactured.
folder=ROOT/'work/call/characters';gallery=Image.new('RGB',(2160,1350),(16,18,22))
for i,n in enumerate(['front','front-three-quarter','side','rear-three-quarter','back','scout-deployed','flight','glow-off']):
 p=folder/f'{n}.png'
 if p.exists():gallery.paste(Image.open(p).convert('RGB').resize((540,675)),(i%4*540,i//4*675))
gallery.save(out/'wangdoo-coherent-eight-views.jpg',quality=95)
