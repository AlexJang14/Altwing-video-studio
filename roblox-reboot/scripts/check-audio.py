"""Check real waveforms in the delivered edit master; no listening/video claim."""
from pathlib import Path
import subprocess,json,hashlib,wave
import numpy as np
P=Path(__file__).resolve().parents[1];A=P/'assets/audio'
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(A/'edit-master.m4a')]))
s=next(x for x in meta['streams']if x['codec_type']=='audio');assert s['codec_name']=='aac'and int(s['sample_rate'])==48000 and s['channels']==2 and abs(float(meta['format']['duration'])-60)<.02
raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(A/'edit-master.m4a'),'-ar','48000','-ac','1','-f','f32le','pipe:1'])
mix=np.frombuffer(raw,dtype='<f4').astype(np.float64);results=[]
for c in json.loads((A/'voice-timing.json').read_text()):
 voiceRaw=subprocess.check_output(['ffmpeg','-v','error','-i',str(A/c['file']),'-ar','48000','-ac','1','-f','f32le','pipe:1'])
 voice=np.frombuffer(voiceRaw,dtype='<f4').astype(np.float64);start=round(c['at']*48000)
 signal=mix[start:start+len(voice)];assert len(signal)==len(voice)
 corr=float(np.corrcoef(signal,voice)[0,1]);assert corr>.90,(c['file'],corr)
 results.append({'file':c['file'],'actualMasterOffsetSeconds':start/48000,'correlationAtAuthoredOffset':corr,'status':'PASS_WAVEFORM_PRESENCE_ONLY'})
meter=subprocess.run(['ffmpeg','-hide_banner','-i',str(A/'edit-master.m4a'),'-af','loudnorm=I=-17:TP=-2:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
level,_=json.JSONDecoder().raw_decode(meter[meter.rfind('{'):]);assert float(level['input_tp'])<-.8
report={'status':'PASS_AUDIO_FILE_AND_CUE_PRESENCE_ONLY','duration':float(meta['format']['duration']),'codec':s['codec_name'],'sampleRate':int(s['sample_rate']),'channels':s['channels'],'integratedLUFS':float(level['input_i']),'truePeakDBTP':float(level['input_tp']),'masterSHA256':hashlib.sha256((A/'edit-master.m4a').read_bytes()).hexdigest(),'actualWaveformCorrelations':results,'humanListening':False,'StudioPlaybackVerified':False,'videoCaptured':False,'audioVideoSyncVerified':False}
(P/'tests/audio-result.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':report['status'],'actualCueCorrelations':len(results),'minimumCorrelation':min(r['correlationAtAuthoredOffset']for r in results),'integratedLUFS':report['integratedLUFS'],'truePeakDBTP':report['truePeakDBTP']},indent=2))
