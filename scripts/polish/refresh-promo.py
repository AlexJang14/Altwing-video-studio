from pathlib import Path
import subprocess,sys,json
R=Path(__file__).resolve().parents[2];mode=sys.argv[1];film=R/'work/polish/deliverables'/('the-last-wing-ep01-the-wing-trap-directors-cut.mp4'if mode=='final'else'the-last-wing-ep01-the-wing-trap-directors-cut-preview.mp4');out=R/'public/polish/promo-wangdoo-6s.mp4'
subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(film),'-filter_complex','[0:v]trim=start=12.3:end=13.6,setpts=PTS-STARTPTS[a];[0:v]trim=start=15.4:end=16.7,setpts=PTS-STARTPTS[b];[0:v]trim=start=28.6:end=32.0,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0[v]','-map','[v]','-an','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-r','30','-frames:v','180','-movflags','+faststart',str(out)],check=True)
s=json.loads(subprocess.check_output(['/usr/bin/ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(out)]))['streams'][0];assert int(s['nb_read_frames'])==180
if mode=='final':assert(s['width'],s['height'])==(1080,1920)
print('Refreshed actual character footage from the exact complete film:',mode,s['width'],s['height'])
