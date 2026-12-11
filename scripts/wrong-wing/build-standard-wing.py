"""Original sterile replacement module; never loads or changes Wangdoo."""
import bpy,math,os,json
P=os.path.abspath('public/wrong-wing');os.makedirs(P,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def V(p):return(p[0],-p[2],p[1])
def mat(n,c,r=.65,m=.25):
 o=bpy.data.materials.new(n);o.use_nodes=True;b=o.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return o
shell=mat('Identical standard gray ceramic',(.31,.34,.36));edge=mat('Standard dark recessed rim',(.085,.10,.115),.72);metal=mat('Standard steel docking pins',(.40,.45,.47),.40,.75)
def empty(n,p=(0,0,0),parent=None):
 o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);o.parent=parent;o.location=V(p);return o
root=empty('StandardWingRoot')
def ell(n,p,r,parent,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16);o=bpy.context.object;o.name=n;o.parent=parent;o.location=V(p);o.scale=(r[0],r[2],r[1]);o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
ell('Plain standardized central housing',(0,0,0),(.112,.135,.045),root,shell)
ell('Unmarked rear hub',(0,0,-.043),(.061,.069,.009),root,edge)
for side in[-1,1]:
 vs=[];fs=[];rows=24;around=16
 for j in range(rows+1):
  u=j/rows;x=side*(.07+.46*u);y=.025*math.sin(math.pi*u)-.035*u;w=.205*(.12+.88*max(0,math.sin(math.pi*u))**.48)
  for i in range(around):
   a=i*2*math.pi/around;vs.append(V((x,y+w*.5*math.cos(a),.018*math.sin(a)*(.2+.8*math.sin(math.pi*u)))))
 for j in range(rows):
  for i in range(around):a=j*around+i;b=j*around+(i+1)%around;fs.append((a,b,b+around,a+around))
 fs.extend([tuple(reversed(range(around))),tuple(rows*around+i for i in range(around))]);me=bpy.data.meshes.new('Standard paddle');me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new('Identical smooth gray wing '+str(side),me);bpy.context.collection.objects.link(o);o.parent=root;me.materials.append(shell)
 for f in me.polygons:f.use_smooth=True
 ell('Rear carrier socket '+str(side),(side*.055,.025,-.046),(.013,.016,.007),root,metal)
carriage=empty('StandardDockingCarriage',parent=root)
for side in[-1,1]:ell('Rounded spring docking pin '+str(side),(side*.052,0,.062),(.009,.009,.018),carriage,metal)
empty('StandardDockingFace',(0,0,.080),carriage);empty('StandardCarrierMount',(0,.20,-.12),root);empty('CarrierDeflectionGrip',(-.20,.30,-.06),root)
root['purpose']='Plain identical forced replacement. Fictional prop, not an AltWing product capability.'
bpy.context.scene.render.fps=30;bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=P+'/standard-wing.glb',export_format='GLB',export_yup=True,export_apply=True,export_extras=True)
bpy.ops.wm.save_as_mainfile(filepath=P+'/standard-wing.blend',compress=True)
open(P+'/standard-wing-contract.json','w').write(json.dumps({'root':'StandardWingRoot','dockingCarriage':'StandardDockingCarriage','dockingFace':[0,0,.080],'snapTravel':.018,'carrierMount':[0,.20,-.12],'deflectionGrip':[-.20,.30,-.06],'bodyLoadedOrModified':False,'span':1.06,'design':'One plain gray, two-blade standardized module, repeated identically on the output conveyors.'},indent=2)+'\n')
print('STANDARD WING BUILT; ORGANIC CHARACTER NEVER LOADED')
