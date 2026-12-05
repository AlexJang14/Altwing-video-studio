"""Separate 20s edit of the completed new film plus verified real product capture."""
from pathlib import Path
import subprocess,json,hashlib,shutil,os
R=Path(__file__).resolve().parents[2];W=R/'work/moon';O=W/'deliverables';P=R/'public/brand-integration'
F=O/'the-last-wing-ep01-the-moon-opened-final.mp4';assert F.exists(),'Complete the new episode first'
# Remotion's minimal compositor FFmpeg omits setpts/pad/overlay/fps. Use the
# full system build for this separate 2D edit, even when PATH prefers Remotion.
FFMPEG=os.environ.get('ALTWING_PROMO_FFMPEG','/usr/bin/ffmpeg' if Path('/usr/bin/ffmpeg').exists() else 'ffmpeg')
filters=subprocess.check_output([FFMPEG,'-hide_banner','-filters'],stderr=subprocess.STDOUT,text=True)
for required in ['setpts','crop','pad','overlay','fps','fade']:assert any(line.split()[1:2]==[required] for line in filters.splitlines()),'Full FFmpeg missing filter '+required
proof=json.loads((P/'capture-provenance.json').read_text());assert proof['status']=='PASS' and proof['productionWrites']==0
parts=[]
def ff(args,name):
 with (W/name).open('w') as log:subprocess.run([FFMPEG,'-v','warning','-y',*map(str,args)],stdout=log,stderr=subprocess.STDOUT,check=True)
# 0-3 affection, 3-5 Scout articulation, 5-7 actual tethered Boost flight.
# Cropping/reframing removes the story's burned-in subtitles and lower thirds;
# it does not replace the character with generated marketing stills.
clips=[(F,8.1,1.4,3,'promo-front.png','setpts=PTS*2.142857143,crop=1080:1060:0:270,pad=1080:1920:0:420:color=0x101216'),
 (F,14.5,2,2,'promo-wings.png','crop=1080:1060:0:270,pad=1080:1920:0:420:color=0x101216'),
 (F,38.3,2,2,'promo-wings.png','crop=1080:1060:0:270,pad=1080:1920:0:420:color=0x101216'),
 (P/'altwing-homepage-capture.mp4',0,2,2,'promo-website.png','scale=900:1432,pad=1080:1920:90:260:color=0x101216'),
 (P/'altwing-find-my-wing-capture.mp4',0,2,2,'promo-website.png','scale=900:1432,pad=1080:1920:90:260:color=0x101216'),
 (P/'altwing-lost-sensor-capture.mp4',0,5,5,'promo-lab.png','scale=900:834,pad=1080:1920:90:610:color=0x101216')]
for i,(source,start,input_duration,duration,overlay,filters) in enumerate(clips):
 part=W/f'moon-promo-{i}.mp4';parts.append(part)
 ff(['-ss',start,'-t',input_duration,'-i',source,'-loop','1','-framerate','30','-i',P/overlay,'-filter_complex_threads','1','-filter_complex',f'[0:v]{filters},setsar=1,fps=30[b];[b][1:v]overlay=0:0,format=yuv420p[v]','-map','[v]','-an','-t',duration,'-r','30','-c:v','libx264','-preset','fast','-crf','17','-threads','2',part],f'promo-{i}.log')
part=W/'moon-promo-6.mp4';parts.append(part)
ff(['-loop','1','-framerate','30','-i',P/'promo-end.png','-vf','fade=t=in:st=0:d=0.18,format=yuv420p','-an','-t','4','-c:v','libx264','-preset','fast','-crf','17','-threads','2',part],'promo-6.log')
listing=W/'promo-concat.txt';listing.write_text(''.join(f"file '{p.resolve()}'\n" for p in parts))
file=O/'meet-wangdoo-moon-opened-altwing-promo.mp4'
ff(['-f','concat','-safe','0','-i',listing,'-i',P/'promo-final-mix.m4a','-map','0:v','-map','1:a','-c','copy','-t','20','-movflags','+faststart',file],'promo-final.log')
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(file)]));v=next(s for s in probe['streams'] if s['codec_type']=='video')
assert int(v['nb_read_frames'])==600 and v['width']==1080 and v['height']==1920 and v['r_frame_rate']=='30/1'
subprocess.run([FFMPEG,'-v','error','-i',str(file),'-f','null','-'],check=True)
result={'file':file.name,'seconds':20,'frames':600,'size':[1080,1920],'fps':30,'decodedAllFrames':True,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'cinematicSource':F.name,'cinematicSHA256':hashlib.sha256(F.read_bytes()).hexdigest(),'ffmpeg':subprocess.check_output([FFMPEG,'-version'],text=True).splitlines()[0],'productSource':'Existing verified public AltWing capture; see capture-provenance.json','productionRequestsDuringEdit':0,'syntheticStudentRecords':False,'humanAudioAudition':False}
(O/'promo-verification.json').write_text(json.dumps(result,indent=2)+'\n');shutil.copy2(P/'promo-narration.srt',O/'promo-narration.srt');print(json.dumps(result))
