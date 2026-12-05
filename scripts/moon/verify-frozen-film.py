"""Reuse completed native checks only when the exact inspected movie is intact."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[2];O=R/'work/moon/deliverables';request=json.loads((R/'docs/moon/FINISH-REQUEST.json').read_text())
file=O/'the-last-wing-ep01-the-moon-opened-final.mp4';sha=hashlib.sha256(file.read_bytes()).hexdigest();v=json.loads((O/'verification-final.json').read_text());b=json.loads((O/'continuous-playback-verification.json').read_text());a=json.loads((O/'audio-meter-final.json').read_text())
assert sha==request['mainSHA256']==v['sha256'],'Frozen native movie changed'
assert v['decodedAllFrames'] and v['frames']==2220 and v['width']==1080 and v['height']==1920 and v['fps']==30
assert b['status']=='PASS' and b['ended'] and b['sourceCommit']==request['renderCommit'] and abs(b['currentTime']-74)<.05
assert a['status']=='PASS' and a['truePeakDBTP']<=-1
result={'status':'PASS','file':file.name,'sha256':sha,'bytes':file.stat().st_size,'nativeRenderRun':request['renderRun'],'nativeRenderCommit':request['renderCommit'],'preservedNativeChecks':['Decode every video/audio frame','2220 frames / 74 s / 1080x1920 / H.264 yuv420p / stereo AAC 48 kHz','Continuous actual Chromium158 playback','No clipping in measured decoded audio'],'nativeWorkflowConclusion':'FAIL only at optional promotional editing after all main-film checks passed','finishingCorrection':'Full system FFmpeg for 2D promotional filters; no 3D rerender or main-film re-encode','productionSiteChanged':False,'humanAudioAudition':False}
(O/'frozen-main-preservation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
