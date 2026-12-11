"""Extract real character/factory shots from this exact completed episode; no upscaling."""
from pathlib import Path
import subprocess,sys,json,hashlib
R=Path(__file__).resolve().parents[2];mode=sys.argv[1]
film=R/'work/wrong-wing/deliverables'/('the-last-wing-ep01-the-wrong-wing-final.mp4'if mode=='final'else'the-last-wing-ep01-the-wrong-wing-final-preview.mp4')
records=[]
for name,start,duration in [('standard-3s',64,3),('unique-3s',18.1,3),('brand-4s',13.6,4)]:
 out=R/f'public/wrong-wing/promo-{name}.mp4'
 subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(film),'-vf',f'trim=start={start}:end={start+duration},setpts=PTS-STARTPTS','-an','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-r','30','-frames:v',str(duration*30),'-movflags','+faststart',str(out)],check=True)
 s=json.loads(subprocess.check_output(['/usr/bin/ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(out)]))['streams'][0]
 assert int(s['nb_read_frames'])==duration*30
 if mode=='final':assert(s['width'],s['height'])==(1080,1920),'Never upscale preview footage for final delivery'
 records.append({'file':str(out.relative_to(R)),'sourceFilm':film.name,'sourceStart':start,'duration':duration,'width':s['width'],'height':s['height'],'sha256':hashlib.sha256(out.read_bytes()).hexdigest()})
(R/'work/wrong-wing/deliverables/promo-source-clips.json').write_text(json.dumps(records,indent=2)+'\n')
print('Extracted all three exact-film promo inputs:',mode)
