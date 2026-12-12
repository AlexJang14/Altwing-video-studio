"""Export continuous, accurately timed motion from the actual encoded whole film."""
from pathlib import Path
import subprocess,json,hashlib,sys
R=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview'
film=R/'work/perfect-wing/deliverables'/('the-last-wing-ep01-the-perfect-wing'+('-preview'if mode=='preview'else'-final')+'.mp4')
out=R/f'work/perfect-wing/action-review-{mode}';out.mkdir(parents=True,exist_ok=True)
clips=[('scout-hidden-button',12,9),('coordinated-drone-escape',21,9),('wingless-captive-warning',30,9),('magnetic-trap-and-controls',39,10),('audience-choice',49,7),('factory-reserved-name-and-countdown',56,9)]
source_hash=hashlib.sha256(film.read_bytes()).hexdigest();reports=[]
for name,start,duration in clips:
 p=out/(name+'.mp4')
 subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(film),'-ss',str(start),'-t',str(duration),'-vf','scale=540:960','-r','30','-c:v','libx264','-preset','fast','-crf','20','-threads','2','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(p)],check=True)
 v=json.loads(subprocess.check_output(['/usr/bin/ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_streams','-of','json',str(p)]))['streams'][0]
 assert int(v['nb_read_frames'])==duration*30 and v['width']==540 and v['height']==960
 reports.append({'file':p.name,'sourceStart':start,'duration':duration,'frames':duration*30,'width':540,'height':960,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'derivedFromActualEncodedWholeEpisode':True})
(out/'critical-motion-clips.json').write_text(json.dumps({'sourceFilm':film.name,'sourceSHA256':source_hash,'clips':reports,'visualReviewRequired':True},indent=2)+'\n')
print('Exported five actual continuous critical-motion clips; frame counts verified.')
