"""Verify the actual public delivery without credentials or storing the large source ZIP."""
import urllib.request,json,hashlib,sys
from pathlib import Path
TAG='ep01-wing-trap-directors-cut-v1';REPO='AlexJang14/Altwing-video-studio';OUT=Path('work/polish');OUT.mkdir(exist_ok=True)
def request(url,headers=None):return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'AltWing-Public-Delivery-Verification','Cache-Control':'no-cache',**(headers or{})}),timeout=180)
with request(f'https://api.github.com/repos/{REPO}/releases/tags/{TAG}')as r:release=json.load(r)
assert not release['draft']and release['tag_name']==TAG
assets={x['name']:x for x in release['assets']}
with request(assets['MANIFEST.json']['browser_download_url'])as r:manifest=json.load(r)
expected={x['name']:x for x in manifest['files']};reports=[]
for name in['the-last-wing-ep01-the-wing-trap-directors-cut.mp4','altwing-find-your-wing-directors-cut-15s.mp4','the-wing-trap-directors-cut-editable-source.zip']:
 spec=expected[name];h=hashlib.sha256();size=0;prefix=b''
 with request(assets[name]['browser_download_url'])as r:
  status=r.status
  while b:=r.read(1024*1024):
   if not prefix:prefix=b[:32]
   h.update(b);size+=len(b)
 assert size==spec['bytes']and h.hexdigest()==spec['sha256'],name
 entry={'file':name,'status':'PASS','anonymousHTTPStatus':status,'downloadedBytes':size,'sha256':h.hexdigest(),'matchesPublishedManifest':True}
 if name.endswith('.mp4'):
  with request(assets[name]['browser_download_url']+'?range-check='+spec['sha256'][:16],{'Range':'bytes=0-31'})as r:
   sample=r.read(32);entry['rangeRequestStatus']=r.status;entry['contentRange']=r.headers.get('Content-Range');entry['rangePrefixMatches']=sample==prefix
  assert entry['rangePrefixMatches']
 reports.append(entry);print(json.dumps(entry),flush=True)
with request(assets['source-integrity-verification.json']['browser_download_url'])as r:integrity=json.load(r)
assert integrity['status']=='PASS'and integrity['ZIP_CRC']=='PASS'and integrity['sourceZIP_SHA256']==expected['the-wing-trap-directors-cut-editable-source.zip']['sha256']
result={'status':'PASS','releaseURL':release['html_url'],'releaseID':release['id'],'sourceCommit':manifest['sourceCommit'],'renderCommit':manifest['renderCommit'],'renderRun':manifest['renderRun'],'reports':reports,'sourceIntegrity':integrity,'method':'Anonymous full downloads SHA-256 compared with published manifest. Source ZIP streamed without local storage; CI separately verified ZIP CRC and byte equality of every tracked source file. No credential or production Site request used.'}
(OUT/'public-download-verification.json').write_text(json.dumps(result,indent=2)+'\n')
