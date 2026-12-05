"""Extract every quarter-second of the actual Wing activation, rescue, simulations and ending, not a separate mockup."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys,json
R=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview';base=R/'work/call/deliverables';file=base/('the-last-wing-ep01-who-called-wangdoo-final.mp4'if mode=='final'else'the-last-wing-ep01-who-called-wangdoo-final-preview.mp4');folder=R/f'work/call/action-review-{mode}';folder.mkdir(exist_ok=True,parents=True);font=ImageFont.truetype(str(R/'public/fonts/DejaVuSans.ttf'),13);groups=[('hook',0,4,.25),('greeting',11,19,.25),('scout',19,29,.25),('security',29,41,.4),('second-Wangdoo',41,61,.5),('choice-and-greeting',61,69.8,.25)];times=sorted(set(round(start+i*step,3)for _,start,end,step in groups for i in range(round((end-start)/step)+1)))
for start in range(0,len(times),16):
 group=times[start:start+16];sheet=Image.new('RGB',(864,408*((len(group)+3)//4)),'#101216');d=ImageDraw.Draw(sheet)
 for j,t in enumerate(group):
  p=folder/f'{t:.2f}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(file),'-frames:v','1','-vf','scale=216:384',str(p)],check=True);x=j%4*216;y=j//4*408;sheet.paste(Image.open(p),(x,y));d.text((x+8,y+390),f'{t:.2f}s',font=font,fill='#f7f2e6')
 sheet.save(folder/f'action-{group[0]:.2f}-{group[-1]:.2f}.jpg',quality=94)
(folder/'sampling.json').write_text(json.dumps({'input':file.name,'mode':mode,'samplingGroups':groups,'frames':times,'humanVisualReview':'PENDING until images are inspected'},indent=2)+'\n');print(folder)
