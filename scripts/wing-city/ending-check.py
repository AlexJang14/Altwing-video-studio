"""Measure the actual encoded black/quiet tail; never infer it from source only."""
from pathlib import Path
import subprocess,json,struct,hashlib,sys
mode=sys.argv[1]if len(sys.argv)>1 else'final';assert mode in ['preview','final']
R=Path(__file__).resolve().parents[2];D=R/'work/wing-city/deliverables';p=D/('the-last-wing-ep01-wing-city-'+mode+'.mp4')
rgb=subprocess.check_output(['ffmpeg','-v','error','-ss','64.90','-i',str(p),'-frames:v','1','-vf','scale=16:16','-pix_fmt','rgb24','-f','rawvideo','pipe:1']);assert len(rgb)==768 and max(rgb)<8
samples=subprocess.check_output(['ffmpeg','-v','error','-ss','64.90','-i',str(p),'-t','0.09','-vn','-ac','1','-ar','24000','-f','f32le','pipe:1']);assert samples and len(samples)%4==0
peak=max(abs(x[0])for x in struct.iter_unpack('<f',samples));assert peak<.01
result={'status':'PASS_ACTUAL_ENCODED_BLACK_AND_QUIET_TAIL','fileSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'sampleAtSeconds':64.9,'blackRGBMaximum':max(rgb),'audioPeakAfterCut':peak,'scope':'Direct decoded-file measurement; source-state and sampled final countdown views are separate checks.'}
(D/('ending-verification-'+mode+'.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
