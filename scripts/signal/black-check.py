"""Detect unintended almost-black intervals in the actual complete encoded film."""
from pathlib import Path
import subprocess,re,json,sys
R=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'final';out=R/'work/signal/deliverables';p=out/('the-last-wing-ep01-the-signal-final.mp4'if mode=='final'else'the-last-wing-ep01-the-signal-final-preview.mp4')
r=subprocess.run(['/usr/bin/ffmpeg','-hide_banner','-nostats','-i',str(p),'-vf','blackdetect=d=0.1:pix_th=0.08:pic_th=0.99','-an','-f','null','-'],text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
intervals=[{'start':float(a),'end':float(b),'duration':float(d)}for a,b,d in re.findall(r'black_start:([\d.]+) black_end:([\d.]+) black_duration:([\d.]+)',r.stderr)];unexpected=[x for x in intervals if x['start']<69.8]
report={'status':'FAIL'if unexpected else'PASS','file':p.name,'method':'Full decoded video, FFmpeg blackdetect: >99% of pixels near black for >=100ms; intended cut at 69.82s excluded','intervals':intervals,'unexpected':unexpected,'scope':'Technical near-black check, separate from actual sampled visual inspection'};(out/f'black-intervals-{mode}.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));assert not unexpected,'Unintended dark interval requires visual inspection/correction'
