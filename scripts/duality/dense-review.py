"""Extract every quarter-second of the actual Wing activation, rescue, simulations and ending, not a separate mockup."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys,json
R=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview';base=R/'work/duality/deliverables';file=base/('the-last-wing-ep01-it-knows-wangdoo-final.mp4'if mode=='final'else'the-last-wing-ep01-it-knows-wangdoo-final-preview.mp4');folder=R/f'work/duality/action-review-{mode}';folder.mkdir(exist_ok=True,parents=True);font=ImageFont.truetype(str(R/'public/fonts/DejaVuSans.ttf'),13);groups=[('hook',.7,3.5,.2),('scout',19,27.75,.25),('chase',28,39,.25),('rescue-and-separation',39,56,.5),('offering',56,64,.25),('ending',63,69.8,.4)];times=sorted(set(round(start+i*step,3)for _,start,end,step in groups for i in range(round((end-start)/step)+1)))
for start in range(0,len(times),16):
 group=times[start:start+16];sheet=Image.new('RGB',(864,408*((len(group)+3)//4)),'#101216');d=ImageDraw.Draw(sheet)
 for j,t in enumerate(group):
  p=folder/f'{t:.2f}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(file),'-frames:v','1','-vf','scale=216:384',str(p)],check=True);x=j%4*216;y=j//4*408;sheet.paste(Image.open(p),(x,y));d.text((x+8,y+390),f'{t:.2f}s',font=font,fill='#f7f2e6')
 sheet.save(folder/f'action-{group[0]:.2f}-{group[-1]:.2f}.jpg',quality=94)
(folder/'sampling.json').write_text(json.dumps({'input':file.name,'mode':mode,'samplingGroups':groups,'frames':times,'humanVisualReview':'PENDING until images are inspected'},indent=2)+'\n');print(folder)
