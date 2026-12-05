"""Restore the supplied preferred model's existing organic anatomy, without remodeling it."""
from pathlib import Path
import hashlib,json,struct,subprocess
R=Path(__file__).resolve().parents[2];P=R/'public/signal';P.mkdir(exist_ok=True)
source=R/'public/call/wangdoo-coherent.glb';raw=source.read_bytes();revision='5ba43e446bac94e503bf54b9830c8c03a8f32e23'
assert raw==subprocess.check_output(['git','show',revision+':public/call/wangdoo-coherent.glb'],cwd=R)
n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);original=json.loads(raw[20:20+n])
removed=[]
def mechanical(name):
 return name in ['Conforming dorsal exoshell','RecessedPropulsionCore','CoreLabel'] or name.startswith(('Continuous cyan shoulder channel','Continuous shoulder to flipper shell','Core to shoulder cyan channel','Warm sculpted outer seam','ScoutJoint'))
for parent in g['nodes']:
 children=[]
 for index in parent.get('children',[]):
  name=g['nodes'][index].get('name','')
  if mechanical(name):removed.append(name)
  else:children.append(index)
 if 'children' in parent:parent['children']=children
# No accessor, material, mesh, vertex buffer, transform or natural-flipper
# controller is changed. Only the scene links to old machinery are removed.
assert g['accessors']==original['accessors'] and g['meshes']==original['meshes'] and g['materials']==original['materials']
for before,after in zip(original['nodes'],g['nodes']):
 assert {k:v for k,v in before.items() if k!='children'}=={k:v for k,v in after.items() if k!='children'}
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4);tail=raw[20+n:];out=struct.pack('<4sII',b'glTF',2,20+len(j)+len(tail))+struct.pack('<I4s',len(j),b'JSON')+j+tail
target=P/'wangdoo-preferred-organic-locked.glb';target.write_bytes(out)
proof={'preferredNativeCommit':revision,'preferredBrandEditCommit':'6b3f63b1aacbdd148a300237492b0530f95be4a0','originalFile':'public/call/wangdoo-coherent.glb','originalSHA256':hashlib.sha256(raw).hexdigest(),'lockedOrganicFile':str(target.relative_to(R)),'lockedOrganicSHA256':hashlib.sha256(out).hexdigest(),'restoration':'Removed only scene links to old arm sleeves, shoulder channels, arm-attached Scout vanes and previous rear machinery. Existing fused organic flippers are exposed unchanged.','removedSceneLinks':removed,'meshDefinitionsUnchanged':g['meshes']==original['meshes'],'materialDefinitionsUnchanged':g['materials']==original['materials'],'binaryVertexBufferUnchanged':out[-len(tail):]==tail,'naturalFlipperControlNodesPreserved':['WangWingL','WangWingR'],'preservedAnimationImplementation':'src/call/face.ts applyPlush and src/reset/rig.ts applyPenguin, imported unchanged','policy':'This restored organic appearance is now locked. All new machinery must be under WangdooBackWingRoot, parented to WangBody only. No Moon character geometry is used.'}
(P/'preferred-model-lock.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
