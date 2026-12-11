"""Probe, completely decode and meter the actual exported episode and Reel."""
from pathlib import Path
import subprocess,json,re,hashlib,sys
mode=sys.argv[1]if len(sys.argv)>1 else'preview';root=Path('work/wrong-wing/deliverables');reports=[]
for name,duration,w,h in [('the-last-wing-ep01-the-wrong-wing-final'+('-preview'if mode=='preview'else'')+'.mp4',71,540 if mode=='preview' else 1080,960 if mode=='preview' else 1920),('altwing-find-your-own-wing-horror-promo-15s.mp4',15,1080,1920)]:
 p=root/name;s=json.loads(subprocess.check_output(['/usr/bin/ffprobe','-v','error','-count_frames','-show_format','-show_streams','-of','json',str(p)]));v=next(x for x in s['streams']if x['codec_type']=='video');a=next(x for x in s['streams']if x['codec_type']=='audio')
 assert(v['width'],v['height'])==(w,h);assert v['codec_name']=='h264'and v['pix_fmt']=='yuv420p'and v['r_frame_rate']=='30/1';assert int(v['nb_read_frames'])==duration*30;assert abs(float(s['format']['duration'])-duration)<.05;assert a['codec_name']=='aac'and a['sample_rate']=='48000'and a['channels']==2
 subprocess.run(['/usr/bin/ffmpeg','-v','error','-i',str(p),'-c:v','rawvideo','-c:a','pcm_s16le','-f','null','-'],check=True)
 meter=subprocess.run(['/usr/bin/ffmpeg','-hide_banner','-i',str(p),'-af','loudnorm=I=-17:TP=-2:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr;values=json.loads(re.findall(r'\{[^{}]+\}',meter,re.S)[-1]);lufs=float(values['input_i']);peak=float(values['input_tp']);assert-24<lufs<-12 and peak<-.8,(name,lufs,peak)
 reports.append({'file':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'duration':float(s['format']['duration']),'frames':int(v['nb_read_frames']),'width':w,'height':h,'fps':30,'videoCodec':v['codec_name'],'pixelFormat':v['pix_fmt'],'audioCodec':a['codec_name'],'audioRate':a['sample_rate'],'audioChannels':2,'decodedAllFrames':True,'integratedLUFS':lufs,'truePeakDBTP':peak,'humanAudioAudition':False,'status':'PASS'})
(root/f'media-verification-{mode}.json').write_text(json.dumps({'reports':reports},indent=2)+'\n');print(json.dumps(reports,indent=2))
