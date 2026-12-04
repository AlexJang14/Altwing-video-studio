"""Read the delivered editable model, without rebuilding or modifying it."""
import bpy,bmesh,hashlib,json,os
from pathlib import Path
R=Path(os.getcwd());P=R/'public/duality';bpy.ops.wm.open_mainfile(filepath=str(P/'wangdoo-duality.blend'))
o=bpy.data.objects['WangHeroSurface'];bm=bmesh.new();bm.from_mesh(o.data)
unseen=set(bm.verts);components=0
while unseen:
 components+=1;stack=[unseen.pop()]
 while stack:
  v=stack.pop()
  for e in v.link_edges:
   w=e.other_vert(v)
   if w in unseen:unseen.remove(w);stack.append(w)
bad=sum(not e.is_manifold for e in bm.edges);bm.free()
assert components==1 and bad==0
assert all(x.name in bpy.data.objects for x in [bpy.data.objects['WangHead'],bpy.data.objects['HeroCircularBackMount']])
d={'status':'PASS','bodyVertices':len(o.data.vertices),'bodyPolygons':len(o.data.polygons),'bodyConnectedComponents':components,'bodyNonmanifoldEdges':bad,'sceneMeshes':sum(o.type=='MESH' for o in bpy.data.objects),'gltfSHA256':hashlib.sha256((P/'wangdoo-duality.glb').read_bytes()).hexdigest(),'blendSHA256':hashlib.sha256((P/'wangdoo-duality.blend').read_bytes()).hexdigest(),'method':'Opened actual delivered .blend; inspected undeformed body topology, actual mesh inventory and file hashes. Facial runtime is separately checked from the exported GLB.'}
(R/'work/duality/model-validation.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
