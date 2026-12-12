"""Assemble precisely 2040 native frames and one continuous audio master."""
from pathlib import Path
import json,subprocess,sys,hashlib
ROOT=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview';assert mode in('preview','final')
segments=ROOT/f'work/wrong-wing-corrected/segments-{mode}';out=ROOT/'work/wrong-wing-corrected/deliverables';out.mkdir(parents=True,exist_ok=True);entries=[];checks=[];partPaths=[]
ranges=[(start,min(start+(74 if mode=='final' else 149),2039)) for start in range(0,2040,75 if mode=='final' else 150)]

for start,end in ranges:
 name=f'wrong-wing-corrected-{mode}-{start}-{end}.mp4';files=list(segments.rglob(name));assert len(files)==1,(name,files)
 p=files[0];partPaths.append(p);s=json.loads(subprocess.check_output(['/usr/bin/ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_streams','-of','json',str(p)]))['streams'][0]
 assert int(s['nb_read_frames'])==end-start+1,(name,s.get('nb_read_frames'));assert(s['width'],s['height'])==((1080,1920)if mode=='final'else(540,960));assert s['r_frame_rate']=='30/1'
 entries+=['file '+"'"+str(p).replace("'","'\\''")+"'",'duration '+f'{(end-start+1)/30:.9f}'];checks.append({'file':name,'frames':int(s['nb_read_frames']),'width':s['width'],'height':s['height']})
listing=out/f'concat-{mode}.txt';listing.write_text('\n'.join(entries)+'\n');audio=ROOT/'public/wrong-wing/corrected/master.m4a';audio=audio if audio.exists()else ROOT/'public/wrong-wing/corrected/master.m4a'
file=out/('the-last-wing-ep01-the-wrong-wing-corrected.mp4'if mode=='final'else'the-last-wing-ep01-the-wrong-wing-corrected-preview.mp4')
# Decode each section independently, normalize by frame number, then encode
# one continuous final H.264 stream. This prevents cross-section decoder state
# and presentation/decode timestamp differences from contaminating an edit.
count=len(partPaths)
filters=';'.join(f'[{i}:v]setpts=N/(30*TB)[v{i}]'for i in range(count))+';'+''.join(f'[v{i}]'for i in range(count))+f'concat=n={count}:v=1:a=0[v]'
command=['/usr/bin/ffmpeg','-v','error','-y',*[a for p in partPaths for a in ['-threads','1','-i',str(p)]],'-i',str(audio),'-filter_complex_threads','1','-filter_complex',filters,'-map','[v]','-map',f'{count}:a:0','-c:v','libx264','-preset','medium','-crf','18','-threads','2','-pix_fmt','yuv420p','-r','30','-c:a','copy','-t','68','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(file)]
subprocess.run(command,check=True)
s=json.loads(subprocess.check_output(['/usr/bin/ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(file)]));v=next(x for x in s['streams']if x['codec_type']=='video');a=next(x for x in s['streams']if x['codec_type']=='audio')
assert int(v['nb_read_frames'])==2040;assert v['r_frame_rate']=='30/1';assert v['codec_name']=='h264';assert v['pix_fmt']=='yuv420p';assert abs(float(s['format']['duration'])-68)<.05;assert a['codec_name']=='aac'and a['sample_rate']=='48000'and a['channels']==2
# Decode every video/audio frame, rather than relying on a header-only probe.
subprocess.run(['/usr/bin/ffmpeg','-v','error','-i',str(file),'-c:v','rawvideo','-c:a','pcm_s16le','-f','null','-'],check=True)
r={'file':file.name,'mode':mode,'duration':s['format']['duration'],'frames':2040,'fps':30,'width':v['width'],'height':v['height'],'codec':v['codec_name'],'pixelFormat':v['pix_fmt'],'audioCodec':a['codec_name'],'audioRate':a['sample_rate'],'audioChannels':a['channels'],'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'decodedAllFrames':True,'segments':checks}
(out/f'verification-{mode}.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
