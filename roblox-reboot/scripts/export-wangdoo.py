"""Blender4.3: derive an importable, skinned copy without altering locked originals.
Run from the video-studio root with blender -b --python this_file.
The resulting asset review is NOT a Roblox Studio render.
"""
from pathlib import Path
import bpy,math,json,hashlib,sys,runpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
BASE=Path(__file__).resolve().parents[1];R=BASE.parent;OUT=BASE/'assets';OUT.mkdir(parents=True,exist_ok=True)
SOURCE=OUT/'source/wangdoo-original.glb';WING=OUT/'source/scout-wing-original.glb'
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=='12f04a2862b487397a0d84cf77ebdc7a174e5bdf54b1ce8e2e0f42d1b159142b'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def converted(p):return Vector((p[0],-p[2],p[1]))
def ancestor_names(o):
 a=[]
 while o:a.append(o.name);o=o.parent
 return a
bpy.ops.import_scene.gltf(filepath=str(SOURCE))
bodyroot=bpy.data.objects.get('WangdooCoherent');assert bodyroot
for side in ['L','R']:
 for prefix in ['WangEyeOpen','WangBrow']:
  bpy.data.objects[prefix+side].scale=(1,1,1)
bpy.context.view_layer.update()
bodyobjects=[o for o in bpy.context.scene.objects if bodyroot.name in ancestor_names(o)]
bodymeshes=[o for o in bodyobjects if o.type=='MESH'];assert any(o.name=='WangHeroSurface'for o in bodymeshes)
groups={};face=[]
for o in bodymeshes:
 a=ancestor_names(o);n=o.name
 if any('WangEyeSmile'+s in a for s in ['L','R']):g='FaceSmile'
 elif any('WangEyeOpen'+s in a for s in ['L','R']):g='FaceOpen'
 elif 'WangBrow' in n:g='FaceBrow'
 elif 'WangFootL'in a:g='FootL'
 elif 'WangFootR'in a:g='FootR'
 elif n=='WangHeroSurface':g='Body'
 else:g='HeadDetail'
 groups[o]=g
 # Bake local object transforms into vertices before adding one common armature.
 m=o.matrix_world.copy();o.parent=None;o.data.transform(m);o.matrix_world=Matrix.Identity(4)
 # Studio's per-mesh triangle budget; the protected file itself is untouched.
 o.data.calc_loop_triangles();before=len(o.data.loop_triangles)
 target=17900 if g=='Body'else 6000
 if before>target:
  bpy.context.view_layer.objects.active=o
  mod=o.modifiers.new('StudioTriangleBudget','DECIMATE');mod.ratio=(target-80)/before
  bpy.ops.object.modifier_apply(modifier=mod.name)
 tri=o.modifiers.new('ExplicitTriangles','TRIANGULATE');bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=tri.name)
 for p in o.data.polygons:p.use_smooth=True
 o['source_name']=n;o['source_triangles']=before
 # Stable names survive both FBX and glTF importers; no _Att suffix is used.
 o.name=g+'_'+str(sum(1 for q in groups if groups[q]==g)).zfill(2)
for o in list(bpy.context.scene.objects):
 if o not in bodymeshes:bpy.data.objects.remove(o,do_unlink=True)

# The original body is one continuous, vertex-painted surface with natural arms.
# Bake its existing paint, rather than replacing its white/gray markings.
surface=next(o for o in bodymeshes if groups[o]=='Body');attr=surface.data.color_attributes.active_color
assert attr,'Original body paint is required'
paint_name=attr.name
bpy.ops.object.select_all(action='DESELECT');surface.select_set(True);bpy.context.view_layer.objects.active=surface
surface.data.uv_layers.new(name='StudioAlbedoUV');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.012);bpy.ops.object.mode_set(mode='OBJECT')
mat=bpy.data.materials.new('WangdooOriginalPaint');mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear()
color=nodes.new('ShaderNodeVertexColor');color.layer_name=paint_name
em=nodes.new('ShaderNodeEmission');out=nodes.new('ShaderNodeOutputMaterial');mat.node_tree.links.new(color.outputs['Color'],em.inputs['Color']);mat.node_tree.links.new(em.outputs[0],out.inputs['Surface'])
image=bpy.data.images.new('Wangdoo-Albedo',width=2048,height=2048,alpha=False);image.colorspace_settings.name='sRGB'
tex=nodes.new('ShaderNodeTexImage');tex.image=image;nodes.active=tex;surface.data.materials.clear();surface.data.materials.append(mat)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=1;scene.cycles.use_denoising=False;scene.render.bake.margin=12
bpy.ops.object.bake(type='EMIT');image.filepath_raw=str(OUT/'Wangdoo-Albedo.png');image.file_format='PNG';image.save();image.pack()
nodes.clear();tex=nodes.new('ShaderNodeTexImage');tex.image=image;shader=nodes.new('ShaderNodeBsdfPrincipled');shader.inputs['Roughness'].default_value=.78;out=nodes.new('ShaderNodeOutputMaterial');mat.node_tree.links.new(tex.outputs['Color'],shader.inputs['Base Color']);mat.node_tree.links.new(shader.outputs[0],out.inputs['Surface'])

# The old realtime rig projected the facial strokes; a static importer cannot.
# Conform the existing 3D eyes/brows to the actual plush surface, preserving XY.
bvh=BVHTree.FromPolygons([v.co.copy()for v in surface.data.vertices],[tuple(p.vertices)for p in surface.data.polygons],all_triangles=True)
for o in bodymeshes:
 if not groups[o].startswith('Face'):continue
 ys=[v.co.y for v in o.data.vertices];center=(max(ys)+min(ys))/2;radius=max(.0001,(max(ys)-min(ys))/2)
 glint='Glint'in o.get('source_name','')
 for v in o.data.vertices:
  hit=bvh.ray_cast(Vector((v.co.x,-2,v.co.z)),Vector((0,1,0)))
  if hit[0]is not None:v.co.y=hit[0].y-(.0045 if glint else .003)-.0007*(center-v.co.y)/radius
 o.data.update()

arm_data=bpy.data.armatures.new('WangdooSkeleton');arm=bpy.data.objects.new('WangdooRig',arm_data);scene.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm;arm.select_set(True);surface.select_set(False);bpy.ops.object.mode_set(mode='EDIT')
bone_specs={'Root':([0,0,0],[0,.10,0],None),'Body':([0,.30,0],[0,.55,0],'Root'),'Head':([0,.5828,0],[0,.80,0],'Body'),'FlipperL':([-.26884,.52358,-.0047],[-.36,.29,0],'Body'),'FlipperR':([.26884,.52358,-.0047],[.36,.29,0],'Body'),'FootL':([-.1081,.04,.01],[-.1081,.12,.01],'Root'),'FootR':([.1081,.04,.01],[.1081,.12,.01],'Root')}
for name,(h,t,parent)in bone_specs.items():
 b=arm_data.edit_bones.new(name);b.head=converted(h);b.tail=converted(t)
 if parent:b.parent=arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
def smooth(a,b,v):
 u=max(0,min(1,(v-a)/(b-a)));return u*u*(3-2*u)
weight_report=[]
for o in bodymeshes:
 g=groups[o];vg={n:o.vertex_groups.new(name=n)for n in bone_specs if n!='Root'}
 for v in o.data.vertices:
  if g=='Body':
   x,y,z=v.co.x,v.co.z,-v.co.y
   fl=smooth(.285*.94,.366*.94,abs(x))*(1-smooth(.48*.94,.615*.94,y));hd=smooth(.43*.94,.63*.94,y)
   # Sequential blend equivalent at rest; normalize at most three influences.
   vals={'Head':hd,'FlipperL'if x<0 else'FlipperR':fl*(1-hd),'Body':(1-fl)*(1-hd)}
  else:vals={g if g in ['FootL','FootR']else'Head':1.0}
  for n,w in vals.items():
   if w>1e-7:vg[n].add([v.index],w,'REPLACE')
 mod=o.modifiers.new('NaturalPlushSkin','ARMATURE');mod.object=arm;o.parent=arm
 weight_report.append({'name':o.name,'role':g,'sourceName':o['source_name'],'originalTriangles':o['source_triangles'],'triangles':len(o.data.polygons),'vertices':len(o.data.vertices),'maxBoneInfluences':max(len(v.groups)for v in o.data.vertices),'rootWeights':0})
 assert len(o.data.polygons)<20000 and max(len(v.groups)for v in o.data.vertices)<=4

# Independent back assembly, copied from the reviewed rounded Scout asset.
before=set(bpy.context.scene.objects);bpy.ops.import_scene.gltf(filepath=str(WING));new=set(bpy.context.scene.objects)-before
wingroot=next(o for o in new if o.name.startswith('IndependentBackWingSystem'));wingroot.location+=converted([0,.55,-.245]);bpy.context.view_layer.update()
wingmeshes=[o for o in new if o.type=='MESH'];markers={'MarkerOrigin':converted([0,0,0]),'MarkerUp':converted([0,1,0]),'MarkerFront':converted([0,0,1]),'MarkerBackMount':converted([0,.55,-.245])}
for side in ['L','R']:
 h=next(o for o in new if o.name.startswith('CompactHinge'+side));m=h.matrix_world
 markers['MarkerHinge'+side]=m.translation.copy();markers['MarkerHinge'+side+'Up']=m@Vector((0,.10,0));markers['MarkerHinge'+side+'Front']=m@Vector((0,0,.10))
 e=next(o for o in new if o.name.startswith('ScoutEmitter'+side));markers['MarkerEmitter'+side]=e.matrix_world.translation.copy()
metadata=[]
for o in wingmeshes:
 a=ancestor_names(o);g='BackWingL'if any(x.startswith('CompactHingeL')for x in a)else'BackWingR'if any(x.startswith('CompactHingeR')for x in a)else'BackCore'
 source_name=o.name;m=o.matrix_world.copy();o.parent=None;o.data.transform(m);o.matrix_world=Matrix.Identity(4);o.name=g+'_'+str(sum(1 for d in metadata if d['group']==g)).zfill(2)
 mat=o.data.materials[0]if o.data.materials else None;color=[1,1,1]
 if mat and mat.use_nodes:
  p=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if p:color=list(p.inputs['Base Color'].default_value)[:3]
 metadata.append({'name':o.name,'group':g,'sourceName':source_name,'linearColor':color,'cyan':'Cyan'in source_name,'core':'Propulsion'in source_name})
for o in list(new):
 if o not in wingmeshes:bpy.data.objects.remove(o,do_unlink=True)
markerobjs=[]
for name,p in markers.items():
 bpy.ops.mesh.primitive_cube_add(size=.009,location=p);o=bpy.context.object;o.name=name;markerobjs.append(o)
selected=bodymeshes+wingmeshes+markerobjs+[arm]
seal=runpy.run_path(str(BASE/'scripts/mesh-safety.py'))['seal_for_import']
for o in bodymeshes+wingmeshes+markerobjs:seal(o)
for row in weight_report:
 o=bpy.data.objects[row['name']];row['triangles']=len(o.data.polygons);row['vertices']=len(o.data.vertices);row['maxBoneInfluences']=max(len(v.groups)for v in o.data.vertices)
bpy.ops.object.select_all(action='DESELECT')
for o in selected:o.select_set(True)
bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.fbx(filepath=str(OUT/'Wangdoo-Scout-Rig.fbx'),use_selection=True,object_types={'MESH','ARMATURE'},global_scale=1.0,apply_unit_scale=False,axis_forward='-Z',axis_up='Y',add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=True,colors_type='NONE')
# A glTF option preserves color textures and bones; FBX is the documented primary.
bpy.ops.export_scene.gltf(filepath=str(OUT/'Wangdoo-Scout-Rig.glb'),export_format='GLB',use_selection=True,export_animations=False,export_skins=True,export_yup=True)
for o in markerobjs:o.hide_render=True
for o in bodymeshes:
 if groups[o]=='FaceSmile':o.hide_render=True
arm.hide_render=True
scene.world.color=(.16,.18,.20)
def camera_at(p,target):
 bpy.ops.object.camera_add(location=p);cam=bpy.context.object;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=1.55;scene.camera=cam
camera_at((0,-3.5,1.15),(0,0,.48))
for p,energy,size in [((2,-3,4),420,4),((-2,-1,2),220,3),((0,3,3),360,3)]:
 bpy.ops.object.light_add(type='AREA',location=p);l=bpy.context.object;l.data.energy=energy;l.data.shape='DISK';l.data.size=size;l.rotation_euler=(Vector((0,0,.5))-l.location).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=512;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.cycles.samples=12
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Wangdoo-Scout-editable.blend'),compress=True)
for name,pos in [('front',(0,-3.5,1.15)),('back',(0,3.5,1.15))]:
 scene.camera.location=pos;scene.camera.rotation_euler=(Vector((0,0,.48))-scene.camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(OUT/('asset-review-'+name+'.png'));bpy.ops.render.render(write_still=True)
data={'status':'OFFLINE_EXPORT_CHECKED_STUDIO_IMPORT_UNVERIFIED','originalOrganicSHA256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'originalWingSHA256':hashlib.sha256(WING.read_bytes()).hexdigest(),'bodyDerivedForStudio':True,'originalFilesModified':False,'triangleBudget':20000,'bodyMeshReport':weight_report,'wingParts':metadata,'skeleton':list(bone_specs),'unweightedRoot':True,'unitStudsPerMetre':3.2,'requiredMarkers':list(markers),'requiredImports':['Wangdoo-Scout-Rig.fbx','Wangdoo-Albedo.png'],'visualReviewEngine':'Blender CyclesCPU, not RobloxStudio','robloxCapturePerformed':False,'files':[{'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}for p in OUT.iterdir()if p.is_file()and p.name!='asset-manifest.json'and p.suffix!='.blend1']}
(OUT/'asset-manifest.json').write_text(json.dumps(data,indent=2)+'\n');print(json.dumps({'exported':len(selected),'skinnedMeshes':len(bodymeshes),'rigidWingMeshes':len(wingmeshes),'bones':len(bone_specs),'largestTriangleCount':max(x['triangles']for x in weight_report)},indent=2))
