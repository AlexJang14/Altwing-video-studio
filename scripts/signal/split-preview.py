"""Seed a preview correction from a completed film, preserving every decoded frame.

Each five-second section starts at its original x264 keyframe. This avoids
depending on intermediate runs re-uploading sections inherited from earlier runs.
No video re-encoding, time remapping, frame interpolation or audio editing.
"""
from pathlib import Path
import subprocess,json,sys,shutil
R=Path(__file__).resolve().parents[2];source=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
assert source.is_file();temp=out/'split-input'
if temp.exists():shutil.rmtree(temp)
temp.mkdir()
# Allow for x264's two-frame decode/presentation reordering at a boundary.
subprocess.run(['/usr/bin/ffmpeg','-v','error','-y','-i',str(source),'-map','0:v:0','-an','-c:v','copy','-f','segment','-segment_time','5','-segment_time_delta','0.1','-reset_timestamps','1',str(temp/'section-%02d.mp4')],check=True)
parts=sorted(temp.glob('section-*.mp4'));assert len(parts)==14,len(parts)
for i,p in enumerate(parts):
 s=json.loads(subprocess.check_output(['/usr/bin/ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_streams','-of','json',str(p)]))['streams'][0];assert int(s['nb_read_frames'])==150,(p,s['nb_read_frames']);assert(s['width'],s['height'])==(540,960)
listing=temp/'concat.txt';listing.write_text('\n'.join("file '"+str(p).replace("'","'\\''")+"'"for p in parts)+'\n')
def pixels(args):
 text=subprocess.check_output(['/usr/bin/ffmpeg','-v','error',*args,'-map','0:v:0','-an','-vsync','0','-f','framemd5','-'],text=True);return[line.rsplit(',',1)[-1].strip()for line in text.splitlines()if line and not line.startswith('#')]
original=pixels(['-i',str(source)]);split=pixels(['-f','concat','-safe','0','-i',str(listing)]);assert len(original)==2100 and original==split,'Split changed decoded video frames'
for i,p in enumerate(parts):shutil.copy2(p,out/f'signal-preview-{i*150}-{i*150+149}.mp4')
(out/'split-preservation.json').write_text(json.dumps({'status':'PASS','source':source.name,'frames':2100,'sections':14,'decodedFrameMD5Comparison':'All 2100 original frames identical after keyframe-only split/reassembly','videoReencoded':False},indent=2)+'\n');shutil.rmtree(temp);print('Copied fourteen sections; all 2100 decoded frame hashes match the completed source preview.')
