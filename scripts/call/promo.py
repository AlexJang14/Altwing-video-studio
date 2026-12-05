"""A separate 12s edit of the new film and authentic, previously captured AltWing V1."""
from pathlib import Path
import subprocess,json,os
FFMPEG=os.environ.get('ALTWING_FULL_FFMPEG','/usr/bin/ffmpeg')
R=Path(__file__).resolve().parents[2];P=R/'work/call/deliverables';film=P/'the-last-wing-ep01-who-called-wangdoo-final.mp4';out=P/'altwing-who-called-wangdoo-product-promo.mp4';font=str(R/'public/fonts/DejaVuSans.ttf')
def text(s,y,size=42,c='f7f2e6'):
 return f"drawtext=fontfile={font}:text='{s}':fontcolor=0x{c}:fontsize={size}:x=(w-tw)/2:y={y}"
f0=f"[0:v]scale=1080:1920,setsar=1,fps=30,trim=duration=3,setpts=PTS-STARTPTS,{text('EVERYONE HAS THEIR OWN WINGS.',150,40,'e6bb65')}[a]"
f1=f"[1:v]fps=30,scale=1000:728,pad=1080:1920:40:560:color=0x101216,tpad=stop_mode=clone:stop_duration=3,trim=duration=7,setpts=PTS-STARTPTS,setsar=1,{text('REAL ALTWING',180,32,'e6bb65')},{text('THE LOST SENSOR LAB',260,53)},{text('Compare uncertain navigation signals.',365,36)},{text('Actual website capture / November 25, 2026',1390,27)},{text('EXPLORE ENGINEERING. FIND YOUR OWN WING.',1550,34,'45d9ff')},{text('ALTWING.ORG',1690,49)}[b]"
f2=f"[2:v]setsar=1,{text('FIND YOUR OWN WING',660,54,'e6bb65')},{text('ALTWING.ORG',780,85,'45d9ff')},{text('Free engineering exploration and activities.',960,34)},{text('Story Wings are fictional; they are not game abilities.',1710,25)}[c]"
filters=';'.join([f0,f1,f2,'[a][b][c]concat=n=3:v=1:a=0[v]','[3:a]adelay=3000|3000,apad=whole_dur=12[voice]','[4:a]volume=.30,atrim=duration=12,asetpts=PTS-STARTPTS[bed]','[voice][bed]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-18:TP=-3:LRA=9,atrim=duration=12[audio]'])
subprocess.run([FFMPEG,'-v','error','-y','-ss','14','-t','3','-i',str(film),'-i',str(R/'public/empty-room/altwing-lost-sensor.mp4'),'-f','lavfi','-i','color=c=0x101216:s=1080x1920:r=30:d=2','-i',str(R/'public/call/promo-voice.wav'),'-ss','11','-t','12','-i',str(R/'public/call/fx-stem.flac'),'-filter_complex',filters,'-map','[v]','-map','[audio]','-t','12','-r','30','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',str(out)],check=True)
s=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]));v=next(x for x in s['streams']if x['codec_type']=='video');assert(v['width'],v['height'],int(v['nb_read_frames']))==(1080,1920,360);assert abs(float(s['format']['duration'])-12)<.05
subprocess.run([FFMPEG,'-v','error','-i',str(out),'-f','null','-'],check=True)
(P/'promo-verification.json').write_text(json.dumps({'status':'PASS','duration':12,'frames':360,'width':1080,'height':1920,'sourceCapture':'2026-11-25 actual AltWing V1; not a fresh December capture','newProductionRequests':0,'newProductionWrites':0,'allFramesDecoded':True},indent=2));print(out)
