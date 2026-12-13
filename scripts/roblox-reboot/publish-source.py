"""Publish frozen Roblox source through the existing repository's Actions token.
No renderer, Roblox service, live AltWing backend, or paid service is invoked.
"""
from pathlib import Path
import argparse,subprocess,json,hashlib,zipfile

SOURCE='a119ceef09efe974e04f7ab637cf479f27040afa'
REPO='AlexJang14/Altwing-video-studio'
TAG='ep01-roblox-reboot-source-v1'
ROOT=Path(__file__).resolve().parents[2]
ap=argparse.ArgumentParser();ap.add_argument('--prepare-only',action='store_true');args=ap.parse_args()
D=ROOT/'work/roblox-reboot/source-publication';D.mkdir(parents=True,exist_ok=True)
def command(argv):return subprocess.check_output(argv,cwd=ROOT)
def git(*argv):return command(['git',*argv])
def sha(b):return hashlib.sha256(b).hexdigest()
def api(path):return json.loads(command(['gh','api','repos/'+REPO+'/'+path]))
if subprocess.run(['git','cat-file','-e',SOURCE+'^{commit}'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:
 subprocess.run(['git','fetch','--depth=1','origin',SOURCE],cwd=ROOT,check=True)
paths=[p for p in git('ls-tree','-rz','--name-only',SOURCE,'--','roblox-reboot').decode().split('\0')if p]
data={p:git('show',SOURCE+':'+p)for p in paths};assert len(data)==82
manifest=json.loads(data['roblox-reboot/FILE-MANIFEST.json'])
for f in manifest['files']:
 b=data['roblox-reboot/'+f['file']];assert len(b)==f['bytes']and sha(b)==f['sha256'],f['file']
assert not any(p.endswith('.mp4')or'/build/'in p for p in data)
archive=D/'AltWing-Roblox-Reboot-Studio-Source-v1.zip'
revision=(SOURCE+'\nhttps://github.com/'+REPO+'/tree/'+SOURCE+'/roblox-reboot\nSource delivery only; no Roblox MP4 has been rendered.\n').encode()
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7)as z:
 for name,b in sorted({**data,'SOURCE-COMMIT.txt':revision}.items()):
  i=zipfile.ZipInfo(name,date_time=(2026,12,13,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i._compresslevel=7;i.external_attr=0o100644<<16;z.writestr(i,b)
with zipfile.ZipFile(archive)as z:
 assert z.testzip()is None and len(z.namelist())==83
 for f in manifest['files']:assert sha(z.read('roblox-reboot/'+f['file']))==f['sha256']
exports=['AltWing-The-Perfect-Wing-Roblox.rbxlx','assets/asset-review-front.png','assets/asset-review-back.png','QUALITY-CONTROL.md','README.md','assets/audio/edit-master.m4a']
for name in exports:(D/Path(name).name).write_bytes(data['roblox-reboot/'+name])
files=[archive,*[D/Path(p).name for p in exports]]
out={'commit':SOURCE,'branch':'codex/ep01-roblox-reboot','edition':'SOURCE_ONLY_ROBLOX_CAPTURE_PENDING','zipCRC':'PASS','sourceFiles':82,'zipMembers':83,'embeddedSourceHashes':'PASS','newMP4':None,'assets':[{'file':f.name,'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}for f in files]}
(D/'DOWNLOAD-MANIFEST.json').write_text(json.dumps(out,indent=2)+'\n');files.append(D/'DOWNLOAD-MANIFEST.json')
(D/'SHA256SUMS.txt').write_text(''.join(sha(f.read_bytes())+'  '+f.name+'\n'for f in files));files.append(D/'SHA256SUMS.txt')
print(json.dumps({'sourceCommit':SOURCE,'sourceFiles':82,'zipCRC':'PASS','zipSHA256':sha(archive.read_bytes()),'zipBytes':archive.stat().st_size,'MP4':None},indent=2),flush=True)
if args.prepare_only:raise SystemExit(0)
release=api('releases/tags/'+TAG);ref=api('git/ref/tags/'+TAG)
assert release['prerelease']and not release['draft']and ref['object']['sha']==SOURCE
existing={a['name']:a for a in api('releases/'+str(release['id'])+'/assets')}
for f in files:
 if f.name in existing:
  remote=existing[f.name];assert remote['size']==f.stat().st_size and remote.get('digest')=='sha256:'+sha(f.read_bytes()),'Unexpected existing asset; do not overwrite '+f.name
  print('Existing exact asset retained:',f.name,flush=True);continue
 subprocess.run(['gh','release','upload',TAG,'--repo',REPO,str(f)],cwd=ROOT,check=True)
actual={a['name']:a for a in api('releases/'+str(release['id'])+'/assets')};results=[]
for f in files:
 a=actual[f.name];assert a['size']==f.stat().st_size
 if a.get('digest'):assert a['digest']=='sha256:'+sha(f.read_bytes())
 results.append({'file':f.name,'bytes':a['size'],'localSHA256':sha(f.read_bytes()),'githubDigest':a.get('digest'),'url':a['browser_download_url']})
receipt={'status':'GITHUB_RELEASE_ASSETS_UPLOADED','sourceCommit':SOURCE,'release':release['html_url'],'newMP4':None,'assets':results,'anonymousDownloadVerification':'Pending separate real downloads; upload metadata alone is not a download test.'}
(D/'publication-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
