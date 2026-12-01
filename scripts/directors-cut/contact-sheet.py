from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys,json
ROOT=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview';out=ROOT/'work/directors-cut/deliverables';film=out/('the-last-wing-ep01-fake-sos-directors-cut.mp4'if mode=='final'else'the-last-wing-ep01-fake-sos-directors-cut-preview.mp4');frames=ROOT/f'work/directors-cut/review-{mode}';frames.mkdir(exist_ok=True,parents=True)
times=[.5,1.8,3.5,5.5,7.6,10.5,12.25,13.6,14.2,14.45,16.6,17.95,18.3,20,22.9,24.2,26.8,27.5,29.6,31.1,33,35.8,40.8,43.3,44.8,46.3,47.4,49.7,52.4,54.5,56.2,58.9,60,62.5,66.5,68.3,69.5,70.6,71.3]
w,h=270,480;sheet=Image.new('RGB',(w*4,(h+34)*10),(16,18,22));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(ROOT/'public/fonts/DejaVuSans.ttf'),14)
for i,t in enumerate(times):
 p=frames/f'{t:05.2f}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(film),'-frames:v','1','-vf',f'scale={w}:{h}',str(p)],check=True);im=Image.open(p).convert('RGB');x=i%4*w;y=i//4*(h+34);sheet.paste(im,(x,y));draw.text((x+10,y+h+9),f'{t:05.2f} s',(231,224,207),font=font)
sheet.save(out/f'episode1-contact-sheet-{mode}.jpg',quality=90);print(out/f'episode1-contact-sheet-{mode}.jpg')
# Six actual expression renders, not a generated illustration.
folder=ROOT/'work/directors-cut/characters'
gallery=Image.new('RGB',(1080,900),(16,18,22))
for i,n in enumerate(['happy','curious','surprised','frightened','relieved','scout-attachment']):
 p=folder/f'{n}.png'
 if p.exists():gallery.paste(Image.open(p).convert('RGB').resize((360,450)),(i%3*360,i//3*450))
gallery.save(out/'wangdoo-expression-contact-sheet.jpg',quality=94)
