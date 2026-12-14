"""Reuse unchanged actual preview frames; replace only the widened scan shot.
Requires an already assembled, fully rendered original preview and a real
Remotion-rendered 150-frame replacement. No static/synthetic footage is used.
"""
from pathlib import Path
import subprocess,json,hashlib
R=Path(__file__).resolve().parents[2];W=R/'work/wing-city';D=W/'deliverables';D.mkdir(exist_ok=True)
original=W/'preview-initial/the-last-wing-ep01-wing-city-preview.mp4';patch=W/'renders/wing-city-motion-600-749.mp4';arrival=W/'renders/wing-city-motion-390-464.mp4';out=D/original.name
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(p)]))
def video(m):return next(s for s in m['streams']if s['codec_type']=='video')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=probe(original);b=probe(patch);c=probe(arrival);assert int(video(a)['nb_read_frames'])==1950 and int(video(b)['nb_read_frames'])==150 and int(video(c)['nb_read_frames'])==75
for m in [a,b,c]:assert video(m)['width']==540 and video(m)['height']==960 and video(m)['r_frame_rate']=='30/1'
before=sha(original);correction=sha(patch);arrivalHash=sha(arrival)
filter='[0:v]trim=start_frame=0:end_frame=390,setpts=N/(30*TB)[head];[2:v]setpts=N/(30*TB)[arrival];[0:v]trim=start_frame=465:end_frame=600,setpts=N/(30*TB)[mid];[1:v]setpts=N/(30*TB)[scan];[0:v]trim=start_frame=750:end_frame=1950,setpts=N/(30*TB)[tail];[head][arrival][mid][scan][tail]concat=n=5:v=1:a=0[v]'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(original),'-i',str(patch),'-i',str(arrival),'-i',str(R/'public/wing-city/master.m4a'),'-filter_complex_threads','1','-filter_complex',filter,'-map','[v]','-map','3:a:0','-c:v','libx264','-preset','medium','-crf','18','-threads','2','-pix_fmt','yuv420p','-r','30','-c:a','copy','-t','65','-movflags','+faststart',str(out)],check=True)
m=probe(out);v=video(m);sound=next(x for x in m['streams']if x['codec_type']=='audio');assert int(v['nb_read_frames'])==1950 and abs(float(m['format']['duration'])-65)<.05 and sound['codec_name']=='aac'
subprocess.run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'],check=True)
assert sha(original)==before and sha(patch)==correction and sha(arrival)==arrivalHash
result={'status':'PASS_ACTUAL_RENDERED_FRAME_REUSE','file':out.name,'originalPreviewSHA256':before,'actualRemotionScanPatchSHA256':correction,'actualRemotionArrivalPatchSHA256':arrivalHash,'replacedFrames':[[390,464],[600,749]],'reusedUnchangedFrames':1725,'duration':65,'frames':1950,'width':540,'height':960,'fps':30,'decodedAllFrames':True,'sha256':sha(out),'nativeFinalRender':False,'scope':'Full corrected low-resolution preview assembled from real rendered footage. Only arrival13–15.5s and scan22.1–24.7s camera framing changed; their containing frame ranges were rendered again.'}
(D/'preview-correction-verification.json').write_text(json.dumps(result,indent=2)+'\n');(D/'verification-preview.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
