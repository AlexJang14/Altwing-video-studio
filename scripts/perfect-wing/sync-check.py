"""Measure narration placement in the actual exported AAC, not just a cue sheet."""
from pathlib import Path
import subprocess,json,sys
import numpy as np
R=Path(__file__).resolve().parents[2];mode=sys.argv[1]if len(sys.argv)>1 else'preview';D=R/'work/perfect-wing/deliverables';film=D/('the-last-wing-ep01-the-perfect-wing-'+('preview'if mode=='preview'else'final')+'.mp4');SR=24000

def decoded(p):return np.frombuffer(subprocess.check_output(['/usr/bin/ffmpeg','-v','error','-i',str(p),'-ac','1','-ar',str(SR),'-f','f32le','pipe:1']),dtype='<f4').astype(float)
audio=decoded(film);results=[]
for c in json.loads((R/'public/perfect-wing/voice-timing.json').read_text()):
 expected=decoded(R/'public/perfect-wing'/c['file']);start=max(0,round((c['at']-.14)*SR));stop=min(len(audio),round((c['end']+.14)*SR));segment=audio[start:stop];n=1<<(len(segment)+len(expected)-1).bit_length();correlation=np.fft.irfft(np.fft.rfft(segment,n)*np.conj(np.fft.rfft(expected,n)),n);valid=correlation[:len(segment)-len(expected)+1];lag=int(np.argmax(valid));observed=(start+lag)/SR;offset=observed-c['at'];assert abs(offset)<.05,(c['text'],offset)
 results.append({'text':c['text'],'role':c['role'],'expectedStart':c['at'],'matchedStart':observed,'offsetSeconds':offset})
report={'status':'PASS','method':'FFT matched correlation between each actual source voice WAV and the final exported AAC decoded at24kHz; tests placement, not subjective intelligibility','file':film.name,'maximumAbsoluteOffsetSeconds':max(abs(x['offsetSeconds'])for x in results),'humanListening':False,'cues':results};(D/f'audio-sync-verification-{mode}.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
