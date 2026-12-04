"""Recover one CI browser-launch failure without rerendering seven good sections."""
from pathlib import Path
import subprocess,json,time,os
cfg=json.loads(Path('docs/hero-v2/RECOVERY-REQUEST.json').read_text())
repo='AlexJang14/Altwing-video-studio';run=cfg['originalRun'];expected={f'render ({i})' for i in range(1,8)}
def api(p):return json.loads(subprocess.check_output(['gh','api',f'repos/{repo}/'+p],text=True))
deadline=time.monotonic()+80*60
while True:
 meta=api(f'actions/runs/{run}');assert meta['head_sha']==cfg['originalSourceCommit'] and meta['run_attempt']==1,'Unexpected original render revision or retry'
 jobs=api(f'actions/runs/{run}/jobs?per_page=100')['jobs'];wanted=[j for j in jobs if j['name'] in expected]
 bad=[j for j in wanted if j['status']=='completed' and j['conclusion']!='success'];assert not bad,('Another native section failed; stop recovery',[(j['name'],j['conclusion']) for j in bad])
 zero=[j for j in jobs if j['name']=='render (0)'];assert len(zero)==1 and zero[0]['conclusion']=='failure','Unexpected original section-zero state'
 if len(wanted)==7 and all(j['conclusion']=='success' for j in wanted):break
 assert time.monotonic()<deadline,'Timed out waiting for original native sections'
 print('Waiting for original native sections:',[(j['name'],j['status']) for j in wanted],flush=True);time.sleep(20)
arts=api(f'actions/runs/{run}/artifacts?per_page=100')['artifacts'];parts=[a for a in arts if a['name'].startswith('hero-v2-chunk-')]
assert {a['name'] for a in parts}=={f'hero-v2-chunk-{i}' for i in range(1,8)},'Unexpected original native artifacts'
assert not any(a['expired'] for a in parts)
report={'originalRun':run,'originalSourceCommit':meta['head_sha'],'recoveryRun':int(os.environ['GITHUB_RUN_ID']),'recoverySourceCommit':os.environ['GITHUB_SHA'],'recoveredChunks':[0],'reusedChunks':[1,2,3,4,5,6,7],'reason':'Original section 0 failed before producing frames: Chrome startup connection timed out after 25 seconds. Separate fresh-worker recovery with one reused browser and bounded startup retries; no changed scene or model inputs.','originalJobs':[{'id':j['id'],'name':j['name'],'conclusion':j['conclusion']} for j in wanted],'originalArtifacts':[{'id':a['id'],'name':a['name'],'digest':a.get('digest')} for a in parts],'frozenVisualInputs':json.loads(Path('docs/hero-v2/PREVIEW-REVIEW.json').read_text())['visualInputs']}
Path('work/hero-v2').mkdir(parents=True,exist_ok=True);Path('work/hero-v2/native-recovery.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
