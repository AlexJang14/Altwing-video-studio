"""Read back exact public deliverables; no credentials or production-site requests."""
from pathlib import Path
import urllib.request,json,hashlib,zipfile,subprocess,concurrent.futures,time
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'work/wing-reveal/deliverables';OUT.mkdir(exist_ok=True)
import sys
SHA=sys.argv[1];assert len(SHA)==40;TAG='wing-reveal-'+SHA[:8]
api='https://api.github.com/repos/AlexJang14/Altwing-video-studio/releases/tags/'+TAG
release=json.load(urllib.request.urlopen(api,timeout=40));assert release['tag_name']==TAG and release['target_commitish']==SHA
assets=release['assets'];assert len({x['name']for x in assets})==len(assets)
for a in assets:assert Path(a['name']).name==a['name']
manifest_asset=next(a for a in assets if a['name']=='MANIFEST.json')
def fetch(a):
 p=OUT/a['name'];last=None
 for i in range(3):
  try:
   req=urllib.request.Request(a['browser_download_url'],headers={'User-Agent':'AltWing-Delivery-Verification'})
   with urllib.request.urlopen(req,timeout=90)as f:
    status=f.status;assert status==200
    with p.with_suffix(p.suffix+'.partial').open('wb')as w:
     while b:=f.read(1024*1024):w.write(b)
   p.with_suffix(p.suffix+'.partial').replace(p);assert p.stat().st_size==a['size'];return{'name':a['name'],'http':status,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'url':a['browser_download_url']}
  except Exception as e:last=e;time.sleep(1+i*2)
 raise last
fetch(manifest_asset);manifest=json.loads((OUT/'MANIFEST.json').read_text())
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:results=list(pool.map(fetch,[a for a in assets if a['name']!='MANIFEST.json']))
for r in results:
 e=manifest[r['name']];assert r['bytes']==e['bytes']and r['sha256']==e['sha256'],r['name']
report=json.loads((OUT/'quality-control-report.json').read_text());assert report['sourceCommit']==SHA and sum(report['motionSampling']['types'].values())==0 and report['previewVisualReview']['status']=='COMPLETE'and report['browserPlayback']['status']=='PASS'
movie=OUT/'the-last-wing-ep01-wing-reveal-final.mp4';assert hashlib.sha256(movie.read_bytes()).hexdigest()==report['technicalVideo']['sha256']
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(movie)]));v=next(s for s in info['streams']if s['codec_type']=='video');a=next(s for s in info['streams']if s['codec_type']=='audio');assert(v['width'],v['height'],v['r_frame_rate'],v['codec_name'],v['pix_fmt'])==(1080,1920,'30/1','h264','yuv420p');assert abs(float(info['format']['duration'])-68)<.05;assert a['codec_name']=='aac'and a['sample_rate']=='48000'and a['channels']==2
z=zipfile.ZipFile(OUT/'the-last-wing-ep01-wing-reveal-final-editable-source.zip');assert z.testzip()is None;names=set(z.namelist());matched=0;missing=[]
for line in subprocess.check_output(['git','ls-tree','-r',SHA],cwd=ROOT,text=True).splitlines():
 meta,name=line.split('\t',1);blob=meta.split()[2]
 if name in names:
  b=z.read(name);assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==blob,name;matched+=1
 else:missing.append(name)
assert not missing,missing
assert {'START-HERE.txt','package.json','package-lock.json','src/wingReveal/Film.tsx','public/wing-reveal/master.mp3','public/wing-reveal/security-finale.mp4','public/wing-reveal/wing-reveal-characters.blend'}.issubset(names)
result={'status':'PASS','sourceCommit':SHA,'tag':TAG,'releaseURL':release['html_url'],'publicAssets':results,'zipEntries':len(names),'frozenGitSourceFilesVerified':matched,'zipCRC':'PASS','videoMetadata':{'duration':info['format']['duration'],'width':v['width'],'height':v['height'],'fps':v['r_frame_rate'],'videoCodec':v['codec_name'],'audioCodec':a['codec_name'],'audioChannels':a['channels']},'qualityReportConsistent':True,'allDownloadedAssetsMatchManifest':True}
(OUT/'public-delivery-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'status':'PASS','source':SHA,'release':release['html_url'],'assets':len(results)+1,'sourceFiles':matched,'zipEntries':len(names),'movieSHA256':report['technicalVideo']['sha256']},indent=2))
