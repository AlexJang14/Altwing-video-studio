"""Verify bit-identical native H.264 pictures after the audio-only remux."""
from pathlib import Path
import json,subprocess,hashlib
ROOT=Path(__file__).resolve().parents[2];req=json.loads((ROOT/'docs/directors-cut/AUDIO-FINISH-REQUEST.json').read_text());out=ROOT/'work/directors-cut/deliverables';file=out/'the-last-wing-ep01-fake-sos-directors-cut.mp4';p=subprocess.Popen(['ffmpeg','-v','error','-i',str(file),'-map','0:v:0','-c:v','copy','-f','h264','-'],stdout=subprocess.PIPE);h=hashlib.sha256()
while b:=p.stdout.read(1024*1024):h.update(b)
assert p.wait()==0;sha=h.hexdigest();assert sha==req['frozenH264ElementaryStreamSHA256'];r={'status':'PASS','method':'SHA-256 of the complete Annex B H.264 elementary stream','videoStreamSHA256':sha,'visualSourceCommit':req['visualSourceCommit'],'nativeRenderRun':req['nativeRenderRun'],'allPicturesBitIdentical':True};(out/'frozen-video-verification.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
