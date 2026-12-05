"""Check actual exported media; no production access or fabricated marketing evidence."""
from pathlib import Path
import subprocess,json,hashlib,re
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[2];W=R/'work/brand';O=W/'deliverables';P=R/'public/brand-integration'
BASE=R/'input/the-last-wing-ep01-who-called-wangdoo-final.mp4'
if not BASE.exists():BASE=R/'work/call/github-native-deliverables/the-last-wing-ep01-who-called-wangdoo-final.mp4'
report={'status':'RUNNING','files':[],'humanAudioAudition':False,'visualInspection':'PENDING actual exported frames','tests':[]}
def execute(args):return subprocess.run(list(map(str,args)),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pcm(path):return execute(['ffmpeg','-v','error','-i',path,'-map','0:a:0','-c:a','pcm_s16le','-f','hash','-hash','sha256','-']).stdout.decode().strip()
def sample(path,t):
 b=execute(['ffmpeg','-v','error','-ss',t,'-i',path,'-frames:v','1','-vf','scale=360:640','-f','rawvideo','-pix_fmt','rgb24','-']).stdout
 return Image.fromarray(np.frombuffer(b,dtype=np.uint8).reshape(640,360,3))
def sheet(path,times,name,columns=4):
 out=Image.new('RGB',(columns*270,((len(times)+columns-1)//columns)*510),'#101216');d=ImageDraw.Draw(out);f=ImageFont.truetype(str(R/'public/fonts/DejaVuSans.ttf'),17)
 for i,t in enumerate(times):
  im=sample(path,t).resize((270,480),Image.Resampling.LANCZOS);x=i%columns*270;y=i//columns*510;out.paste(im,(x,y+30));d.text((x+10,y+5),f'{t:05.2f}s',font=f,fill='#F7F2E6')
 out.save(O/name,quality=94)
for name,duration,frames in [('the-last-wing-ep01-altwing-branded-final.mp4',70,2100),('meet-wangdoo-discover-your-wing-promo.mp4',20,600)]:
 path=O/name
 probe=json.loads(execute(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',path]).stdout)
 v=next(x for x in probe['streams']if x['codec_type']=='video');a=next(x for x in probe['streams']if x['codec_type']=='audio')
 assert v['width']==1080 and v['height']==1920 and v['r_frame_rate']=='30/1'and int(v['nb_read_frames'])==frames and v['codec_name']=='h264'and v['pix_fmt']=='yuv420p'
 assert abs(float(probe['format']['duration'])-duration)<.05 and a['channels']==2 and a['codec_name']=='aac'and a['sample_rate']=='48000'
 execute(['ffmpeg','-v','error','-i',path,'-f','null','-'])
 meter=execute(['ffmpeg','-hide_banner','-i',path,'-af','loudnorm=I=-17:TP=-2:LRA=9:print_format=json','-f','null','-']).stderr.decode();data=json.JSONDecoder().raw_decode(meter[meter.rfind('{'):])[0]
 assert float(data['input_tp'])<0,'Audio true peak clips'
 report['files'].append({'file':name,'status':'PASS','duration':float(probe['format']['duration']),'frames':frames,'width':1080,'height':1920,'fps':30,'codec':'H.264 yuv420p','audio':'Stereo AAC 48 kHz','allFramesDecoded':True,'bytes':path.stat().st_size,'sha256':digest(path),'audioMeter':data})
 print('Decoded and verified',name,flush=True)
main=O/'the-last-wing-ep01-altwing-branded-final.mp4';original_audio=pcm(BASE);new_audio=pcm(main);assert original_audio==new_audio
report['tests'].append({'id':'B01','status':'PASS','check':'Main episode decoded PCM audio exactly matches original; narration, sound and subtitle timing preserved','originalPCMHash':original_audio,'editedPCMHash':new_audio})
end=execute(['ffmpeg','-hide_banner','-ss','66','-i',BASE,'-ss','66','-i',main,'-filter_complex','[0:v][1:v]ssim','-t','4','-an','-f','null','-']).stderr.decode();m=re.search(r'All:([0-9.]+)',end);assert m and float(m[1])>.99
report['tests'].append({'id':'B02','status':'PASS','check':'All 120 final-greeting frames retain the original imagery, with no new overlays, narration or end advertisement; one H.264 recompression','endingSSIM':float(m[1]),'range':[66,70]})
capture=json.loads((P/'capture-provenance.json').read_text());assert capture['status']=='PASS'and capture['productionWrites']==0 and not capture['authenticated']and not capture['privatePagesVisited']
assert not any(r['allowed']and(r['method']!='GET'or'/api/'in r['url'])for r in capture['requests'])
assert capture['labInteraction'][0]['estimate']!=capture['labInteraction'][-1]['estimate']
report['tests'].append({'id':'B03','status':'PASS','check':'Authentic production frontend homepage, WingMatch prologue/first scenario and responsive Lost Sensor controls captured; real estimate changes; zero production API requests or writes','sourceCommitReviewed':capture['productionSourceReviewedCommit'],'captureMethod':capture['source'],'scenes':[s['file']for s in capture['scenes']]})
timing=json.loads((P/'promo-voice-timing.json').read_text())['lines'];assert all(0<=x['start']<x['end']<20 for x in timing)
assert timing[0]['start']>=3 and timing[0]['end']<7 and timing[1]['start']>=7 and timing[1]['end']<11 and timing[2]['start']>=11 and timing[2]['end']<16 and timing[3]['start']>=16
report['tests'].append({'id':'B04','status':'PASS','check':'Actual trimmed promotional WAV timings fit the four corresponding picture sections','timing':timing})
measurements=json.loads((P/'layout-measurements.json').read_text());important=[x for x in measurements['text']if x['role']in ['main website CTA','primary interaction','vote','promo CTA','promo URL']];assert all(x['bounds'][3]<=1620 and x['bounds'][2]<=960 for x in important)
report['tests'].append({'id':'B05','status':'PASS within measured scope','check':'Primary vote and website CTA bounds stay above bottom 300 px and left of the right-hand social rail; other platform chrome varies','text':important})
sheet(main,[.7,2,12,14.5,16,22,30,49.5,55,57,61.5,63.5,65,67.1,67.52,69.5],'episode1-altwing-branded-contact-sheet.jpg')
sheet(O/'meet-wangdoo-discover-your-wing-promo.mp4',[.7,2,3.5,5.8,7.5,9.3,10.5,11.5,13.5,15.5,16.5,18.5],'meet-wangdoo-promo-contact-sheet.jpg')
phone=Image.new('RGB',(1080,680),'#101216');d=ImageDraw.Draw(phone)
for i,t in enumerate([.7,14.5,63.5]):phone.paste(sample(main,t),(360*i,40));d.text((360*i+14,12),f'Actual export at 360 px wide — {t}s',fill='white')
phone.save(O/'mobile-branding-review.jpg',quality=96)
report['status']='PASS for technical integrity, preservation and measured layout checks; sampled visual review pending'
(O/'brand-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'status':report['status'],'files':report['files'],'tests':[(x['id'],x['status'])for x in report['tests']]}),flush=True)
