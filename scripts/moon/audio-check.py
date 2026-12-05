"""Measure the decoded final soundtrack, including codec intersample peak."""
from pathlib import Path
import subprocess,json,re,sys
R=Path(__file__).resolve().parents[2];mode=sys.argv[1] if len(sys.argv)>1 else 'final';O=R/'work/moon/deliverables'
file=O/('the-last-wing-ep01-the-moon-opened-final.mp4' if mode=='final' else 'the-last-wing-ep01-the-moon-opened-final-preview.mp4')
p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(file),'-vn','-af','loudnorm=I=-17:TP=-2:LRA=9:print_format=json','-f','null','-'],text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
m=re.search(r'\{\s*"input_i".*?\}',p.stderr,re.S);assert m,'Missing actual audio analysis';a=json.loads(m[0])
result={'file':file.name,'integratedLUFS':float(a['input_i']),'truePeakDBTP':float(a['input_tp']),'loudnessRangeLU':float(a['input_lra']),'humanAudioAudition':False,'method':'Analysis of the decoded delivered AAC track'}
result['status']='PASS' if result['truePeakDBTP']<=-1 else 'FAIL'
(O/f'audio-meter-{mode}.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));assert result['status']=='PASS'
