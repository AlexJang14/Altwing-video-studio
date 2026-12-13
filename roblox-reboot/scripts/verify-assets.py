"""Re-import the actual FBX with Blender. This is not a Studio import test."""
from pathlib import Path
import bpy,json,shutil,hashlib,bmesh
from mathutils import Vector
P=Path(__file__).resolve().parents[1];D=P/'tests';temp=P/'build/asset-roundtrip';temp.mkdir(parents=True,exist_ok=True)
src=P/'assets/Wangdoo-Scout-Rig.fbx';target=temp/src.name;shutil.copy2(src,target)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);bpy.ops.import_scene.fbx(filepath=str(target),use_image_search=True)
rows=[];eyes=[];max_influences=0
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 o.data.calc_loop_triangles();tri=len(o.data.loop_triangles);assert tri<=20000,(o.name,tri)
 influences=max((len([g for g in v.groups if g.weight>1e-6])for v in o.data.vertices),default=0);max_influences=max(max_influences,influences);assert influences<=4
 root=o.vertex_groups.get('Root');assert not root or all(all(g.group!=root.index or g.weight<1e-6 for g in v.groups)for v in o.data.vertices)
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6);boundary=sum(1 for e in bm.edges if e.is_boundary);bm.free()
 assert boundary==0,(o.name,'Uncapped mesh boundary',boundary)
 rows.append({'mesh':o.name,'triangles':tri,'maxInfluences':influences,'boundaryEdgesAfterGeometricWeld':boundary})
 if o.name.startswith('FaceOpen'):
  points=[o.matrix_world@v.co for v in o.data.vertices];span=[max(v[k]for v in points)-min(v[k]for v in points)for k in range(3)];assert max(span)>.003,'Collapsed expression group';eyes.append({'mesh':o.name,'worldDimensions':span})
arms=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'];names=set(b.name for a in arms for b in a.data.bones)
assert {'Root','Body','Head','FlipperL','FlipperR','FootL','FootR'}.issubset(names)
assert len(eyes)==4 and any(o.name.startswith('Body_')for o in bpy.context.scene.objects)
report={'status':'PASS_OFFLINE_FBX_ROUNDTRIP_ONLY','engine':'Blender4.3.2FBXimporter','studioImportExecuted':False,'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'meshes':rows,'meshCount':len(rows),'largestMeshTriangles':max(x['triangles']for x in rows),'maxBoneInfluences':max_influences,'skeletonBones':sorted(names),'openEyeMeshesHaveNonzeroGeometry':eyes,'rootInfluences':0,'boundaryFindingScope':'Geometric welding is measured on a temporary copy; this is not an assertion that the Roblox importer accepted every mesh.'}
(D/'asset-roundtrip-result.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':report['status'],'meshes':len(rows),'maxTriangles':report['largestMeshTriangles'],'maxInfluences':max_influences,'openBoundaryMeshes':[(x['mesh'],x['boundaryEdgesAfterGeometricWeld'])for x in rows if x['boundaryEdgesAfterGeometricWeld']>0]},indent=2))
