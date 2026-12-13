"""Resume asset inspection from the completed .blend; does not re-export meshes."""
from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
P=Path(__file__).resolve().parents[1];A=P/'assets'
bpy.ops.wm.open_mainfile(filepath=str(A/'Wangdoo-Scout-editable.blend'))
s=bpy.context.scene;s.cycles.use_denoising=False;s.cycles.use_preview_denoising=False;s.cycles.samples=12
for name,p in [('front',(0,-3.5,1.15)),('back',(0,3.5,1.15))]:
 s.camera.location=p;s.camera.rotation_euler=(Vector((0,0,.48))-s.camera.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(A/('asset-review-'+name+'.png'));bpy.ops.render.render(write_still=True)
body=[];wing=[];markers=[]
for o in s.objects:
 if o.type!='MESH':continue
 if o.name.startswith('Marker'):markers.append(o.name)
 elif o.name.startswith('Back'):
  mat=o.data.materials[0];node=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None);c=list(node.inputs['Base Color'].default_value)[:3]if node else[1,1,1]
  wing.append({'name':o.name,'group':o.name.split('_')[0],'linearColor':c,'cyan':'ScoutChannel'in mat.name,'core':'BoostCore'in mat.name})
 elif o.vertex_groups:
  row={'name':o.name,'role':o.name.split('_')[0],'sourceName':o.get('source_name'),'originalTriangles':o.get('source_triangles'),'triangles':len(o.data.polygons),'vertices':len(o.data.vertices),'maxBoneInfluences':max(len(v.groups)for v in o.data.vertices)}
  root=o.vertex_groups.get('Root');row['rootWeights']=sum(1 for v in o.data.vertices if root and any(g.group==root.index and g.weight>1e-6 for g in v.groups))
  assert row['triangles']<20000 and row['maxBoneInfluences']<=4 and row['rootWeights']==0
  body.append(row)
arm=next(o for o in s.objects if o.type=='ARMATURE');data={'status':'OFFLINE_EXPORT_CHECKED_STUDIO_IMPORT_UNVERIFIED','originalOrganicSHA256':hashlib.sha256((A/'source/wangdoo-original.glb').read_bytes()).hexdigest(),'originalWingSHA256':hashlib.sha256((A/'source/scout-wing-original.glb').read_bytes()).hexdigest(),'bodyDerivedForStudio':True,'originalFilesModified':False,'triangleBudget':20000,'bodyMeshReport':body,'wingParts':wing,'skeleton':[b.name for b in arm.data.bones],'unweightedRoot':True,'unitStudsPerMetre':3.2,'requiredMarkers':markers,'requiredImports':['Wangdoo-Scout-Rig.fbx','Wangdoo-Albedo.png'],'visualReviewEngine':'BlenderCyclesCPU,notRobloxStudio','robloxCapturePerformed':False,'files':[{'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}for p in sorted(A.iterdir())if p.is_file()and p.name!='asset-manifest.json'and p.suffix!='.blend1']}
(A/'asset-manifest.json').write_text(json.dumps(data,indent=2)+'\n');print('ACTUAL_ASSET_EXPORT_REPORT',json.dumps({'skinnedMeshes':len(body),'wingMeshes':len(wing),'bones':len(arm.data.bones),'maxTriangles':max(x['triangles']for x in body),'markers':len(markers)}))
