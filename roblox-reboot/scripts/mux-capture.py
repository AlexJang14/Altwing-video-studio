"""Assemble a REAL Studio capture and edit master. Never fabricates scene footage."""
from pathlib import Path
from fractions import Fraction
import argparse,subprocess,json,hashlib
p=argparse.ArgumentParser();p.add_argument('--input',required=True,type=Path);p.add_argument('--start',required=True,type=float,help='Actual first episode-frame time in the raw capture; do not guess the leader length.');p.add_argument('--output',type=Path,default=Path('the-last-wing-ep01-the-perfect-wing-roblox-final.mp4'));p.add_argument('--allow-upscale',action='store_true');p.add_argument('--allow-crop',action='store_true');a=p.parse_args()
assert a.input.is_file(),'A real Studio video capture is required. The previous Remotion film is not a Roblox capture.'
assert a.start>=0 and a.input.resolve()!=a.output.resolve()
P=Path(__file__).resolve().parents[1];audio=P/'assets/audio/edit-master.m4a';assert audio.is_file()
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(a.input)]));video=next(s for s in meta['streams']if s['codec_type']=='video');w,h=video['width'],video['height'];assert float(meta['format']['duration'])>=a.start+60-.02,'Capture does not contain the complete60-second episode after the selected start.'
aspect=w/h;crop=abs(aspect-9/16)>.02
assert aspect>=9/16-.02,'Capture is narrower than9:16. Use the correct portrait viewport or pad it deliberately in your editor before muxing.'
assert not crop or a.allow_crop,'Capture includes a wider viewport or editor UI. Crop it correctly first, or explicitly use --allow-crop after reviewing the centered crop.'
source_portrait_width=min(w,h*9/16);upscale=source_portrait_width<1080 or h<1920
assert not upscale or a.allow_upscale,'Source capture is below1080×1920. Use --allow-upscale only if you accept an upscale, not a native1080pStudio render.'
filters=[]
if crop:filters.append('crop=ih*9/16:ih:(iw-ih*9/16)/2:0')
filters.extend(['scale=1080:1920:flags=lanczos','fps=30','setsar=1'])
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a.start),'-i',str(a.input),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-vf',','.join(filters),'-t','60','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(a.output)],check=True)
result=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_format','-show_streams','-of','json',str(a.output)]));v=next(s for s in result['streams']if s['codec_type']=='video');sound=next(s for s in result['streams']if s['codec_type']=='audio');assert v['width']==1080 and v['height']==1920 and int(v['nb_read_frames'])==1800 and v['codec_name']=='h264'and Fraction(v['avg_frame_rate'])==30
assert abs(float(result['format']['duration'])-60)<.05 and sound['codec_name']=='aac'and sound['channels']==2 and int(sound['sample_rate'])==48000
subprocess.run(['ffmpeg','-v','error','-i',str(a.output),'-f','null','-'],check=True)
report={'status':'TECHNICAL_EXPORT_PASS_CONTENT_REVIEW_REQUIRED','sourceCapture':str(a.input),'sourceWidth':w,'sourceHeight':h,'sourceStart':a.start,'upscaled':upscale,'centerCropped':crop,'output':str(a.output),'frames':1800,'duration':60,'sha256':hashlib.sha256(a.output.read_bytes()).hexdigest(),'humanVisualAndListeningReview':False,'proofThisWasActuallyCapturedInStudio':'Operator must verify; container metadata alone cannot establish scene origin.'}
a.output.with_suffix('.verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
