"""Actual offline checks, explicitly excluding Roblox Studio execution."""
from pathlib import Path
import os,shutil,subprocess,json,re,hashlib,xml.etree.ElementTree as ET
P=Path(__file__).resolve().parents[1];D=P/'tests';B=P/'build';B.mkdir(exist_ok=True)
def tool(name,env):
 x=os.environ.get(env)or shutil.which(name)
 fallback=Path('/tmp/altwing-roblox-tools')/('rojo/rojo'if name=='rojo'else'luau/'+name)
 if not x and fallback.is_file():x=str(fallback)
 if not x:raise SystemExit('Install '+name+' or set '+env+'. See README.md.')
 return x
def run(args):
 r=subprocess.run(args,cwd=P,text=True,capture_output=True)
 assert r.returncode==0,(args,r.stdout[-2000:],r.stderr[-2000:])
 return r.stdout+r.stderr
luau=tool('luau','LUAU');compiler=tool('luau-compile','LUAU_COMPILE');rojo=tool('rojo','ROJO')
sources=sorted((P/'src').rglob('*.luau'))+sorted(D.glob('*.luau'))
run([compiler,'--null',*[str(x)for x in sources]])
motion=run([luau,str(D/'motion.spec.luau')]);(D/'motion-result.txt').write_text(motion)
match=re.search(r'OFFLINE_LUAU_ASSERTIONS\s+(\d+)\s+FAILURES\s+(\d+)',motion);assert match and match[2]=='0'
place=P/'AltWing-The-Perfect-Wing-Roblox.rbxlx';tree=ET.parse(place)
items=list(tree.iter('Item'));ids=[x.attrib['referent']for x in items];assert len(set(ids))==len(ids)
references=[x.text for x in tree.iter('Ref')if x.text not in (None,'null','nil')]
assert set(references)<=set(ids),'Unresolved Roblox instance references'
def name(item):return next((x.text for x in item.find('Properties')if x.get('name')=='Name'),None)
rig=next(i for i in items if name(i)=='AstronautR15');motors=list(rig.iter('Item'));motors=[i for i in motors if i.get('class')=='Motor6D'];assert len(motors)==15
for motor in motors:
 props=motor.find('Properties');refs={x.get('name'):x.text for x in props if x.tag=='Ref'}
 assert refs.get('Part0')in ids and refs.get('Part1')in ids
 assert any(x.get('name')=='C0'for x in props)and any(x.get('name')=='C1'for x in props)
# Use the actual Rojo XML parser/serializer for both reusable model files.
project={'name':'OfflineModelRoundtrip','tree':{'$className':'DataModel','ReplicatedStorage':{'$className':'ReplicatedStorage','Rig':{'$path':str(P/'assets/Astronaut-R15.rbxmx')},'Clips':{'$path':str(P/'assets/Astronaut-Animation-Clips.rbxmx')}}}}
projectfile=B/'model-roundtrip.project.json';projectfile.write_text(json.dumps(project))
run([rojo,'build',str(projectfile),'-o',str(B/'model-roundtrip.rbxlx')])
roundtrip=ET.parse(B/'model-roundtrip.rbxlx');clips=[i for i in roundtrip.iter('Item')if i.get('class')=='KeyframeSequence'];assert len(clips)==5
for clip in clips:assert any(i.get('class')=='Keyframe'for i in clip.iter('Item'))
audio=P/'assets/audio/edit-master.m4a';meta=json.loads(run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(audio)]))
stream=next(s for s in meta['streams']if s['codec_type']=='audio');assert stream['codec_name']=='aac'and int(stream['sample_rate'])==48000 and stream['channels']==2 and abs(float(meta['format']['duration'])-60)<.05
run(['ffmpeg','-v','error','-i',str(audio),'-f','null','-'])
captions=json.loads((P/'assets/audio/captions.json').read_text());assert len(captions)==40
for i,c in enumerate(captions):assert 0<=c['at']<c['finish']<59.84 and(i==0 or c['at']>=captions[i-1]['finish'])
voices=json.loads((P/'assets/audio/voice-timing.json').read_text());assert len(voices)==16
for cue in voices:
 assert cue['at']<cue['end']<cue['limit']<=60
 assert hashlib.sha256((P/'assets/audio'/cue['file']).read_bytes()).hexdigest()==cue['sha256']
manifest=json.loads((P/'assets/asset-manifest.json').read_text())
for f in manifest['files']:
 file=P/'assets'/f['file'];assert file.is_file()and file.stat().st_size==f['bytes']and hashlib.sha256(file.read_bytes()).hexdigest()==f['sha256'],f['file']
baseline=json.loads((P/'docs/PRESERVED-BASELINE.json').read_text())
for f in baseline['sourceFiles']:
 file=P/f['packagedFile'];assert hashlib.sha256(file.read_bytes()).hexdigest()==f['sha256']
result={'status':'PASS_OFFLINE_CHECKS_ONLY','environment':{'python':os.sys.version.split()[0],'Luau':'0.750','Rojo':'7.7.1'},'compiledLuauFiles':len(sources),'portableMotionAssertions':int(match[1]),'portableMotionFailures':int(match[2]),'placeInstanceReferencesResolved':len(references),'R15Motor6DReferences':15,'RojoModelSchemaRoundtrip':'PASS','KeyframeSequences':len(clips),'audioFullDecode':'PASS','audioDuration':float(meta['format']['duration']),'captionSegments':len(captions),'voiceCues':len(voices),'assetManifestHashes':'PASS','originalSourceHashes':'PASS','placeSHA256':hashlib.sha256(place.read_bytes()).hexdigest(),'StudioImport':'UNVERIFIED','StudioProofPlayback':'UNVERIFIED','StudioFullEpisodePlayback':'UNVERIFIED','RobloxVideoCapture':'NOT_AVAILABLE','newFinalMP4':'NOT_RENDERED'}
(D/'source-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
