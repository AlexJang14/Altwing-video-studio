"""Create ONLY the independent back-mounted machine. Never loads or edits Wangdoo."""
import bpy,math,json,os,struct
import numpy as np
from mathutils import Vector
P=os.path.abspath('public/polish');os.makedirs(P,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def V(p):return (p[0],-p[2],p[1])
def lin(x):return x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4
def color(h):return tuple(lin(int(h[i:i+2],16)/255) for i in (1,3,5))
def mat(name,h,rough=.4,metal=.4,glow=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color(h),1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Coat Weight'].default_value=.14
 if glow:p.inputs['Emission Color'].default_value=(*color(h),1);p.inputs['Emission Strength'].default_value=glow
 return m
navy=mat('BackWing navy satin','#20334e',.37,.48);rim=mat('BackWing blue titanium','#50677d',.38,.68);dark=mat('BackWing recessed ceramic','#101820',.60,.1);cyan=mat('BackWing cyan energy','#45d9ff',.32,.25,.7);amber=mat('BackWing amber core','#ffc474',.32,.32,.8)
def empty(name,p=(0,0,0),parent=None):
 o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.parent=parent;o.location=V(p);return o
root=empty('WangdooBackWingRoot');joints=[]
def mesh(name,vs,fs,parent,material,sub=0):
 me=bpy.data.meshes.new(name+' geometry');me.from_pydata([V(p) for p in vs],[],fs);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=parent;o.data.materials.append(material)
 for p in me.polygons:p.use_smooth=True
 if sub:m=o.modifiers.new('Rounded aerodynamic surface','SUBSURF');m.levels=sub;m.render_levels=sub
 return o
def ell(name,p,r,parent,material):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24);o=bpy.context.object;o.name=name;o.parent=parent;o.location=V(p);o.scale=(r[0],r[2],r[1]);o.data.materials.append(material)
 for f in o.data.polygons:f.use_smooth=True
 return o
def tube(name,points,r,parent,material):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';s=c.splines.new('POLY');s.points.add(len(points)-1)
 for p,v in zip(s.points,points):p.co=(*V(v),1)
 c.bevel_depth=r;c.bevel_resolution=3;o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.parent=parent;c.materials.append(material);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
 for f in o.data.polygons:f.use_smooth=True
 return o
# Compact sculpted teardrop housing; central opening slopes into a recessed core.
vs=[];fs=[];rows=24;around=96
for j in range(rows+1):
 u=j/rows
 for i in range(around):
  a=i*math.pi*2/around;rx=.071+(.168*(1+.10*math.sin(a))-.071)*u;ry=.071+(.192-.071)*u;x=rx*math.cos(a);y=ry*math.sin(a)-.018*u;z=-.077+.032*u+.014*u*u
  vs.append((x,y,z))
for j in range(rows):
 for i in range(around):a=j*around+i;b=j*around+(i+1)%around;fs.append((a,b,b+around,a+around))
housing=mesh('Compact sculpted back mounting housing',vs,fs,root,navy,1);solid=housing.modifiers.new('Rolled housing thickness','SOLIDIFY');solid.thickness=.008
for x in[-.105,.105]:
 for y in[-.09,.095]:ell('Soft isolated mount pad',(x,y,-.008),(.042,.043,.018),root,dark)
ell('Recessed engine well',(0,0,-.060),(.071,.071,.007),root,dark)
for radius,r,m,z in[(.076,.004,rim,-.079),(.060,.003,amber,-.078),(.043,.004,navy,-.073),(.025,.0025,amber,-.074)]:tube('Inset core ring '+str(radius),[(radius*math.cos(a),radius*math.sin(a),z) for a in np.linspace(0,2*math.pi,97)],r,root,m)
ell('BackWing core light',(0,0,-.072),(.021,.021,.005),root,amber)
empty('BackCoreEmitter',(0,0,-.083),root)
for side,label in[(-1,'L'),(1,'R')]:
 shoulder=empty('BackShoulder'+label,(side*.105,.065,-.055),root);joints.append((shoulder,side,'shoulder',0))
 ell('Covered shoulder bearing '+label,(0,0,0),(.042,.043,.027),shoulder,navy)
 # Broad swept wing root, with a rounded airfoil section, never a thin arm.
 def foil(name,length,chord,parent,offset=0):
  vertices=[];faces=[];rows=28;n=16
  def sample(u):
   x=side*length*u;y=.090*math.sin(math.pi*u)-.095*u*u+offset;w=chord*(.09+.91*max(0,math.sin(math.pi*u))**.48);th=.010*(.08+.92*max(0,math.sin(math.pi*u))**.6)
   return x,y,w,th
  for j in range(rows+1):
   u=j/rows;x,y,w,th=sample(u)
   for i in range(n):
    a=i*2*math.pi/n;vertices.append((x,y+w*.5*math.cos(a),-.025*u+th*math.sin(a)))
  for j in range(rows):
   for i in range(n):a=j*n+i;b=j*n+(i+1)%n;faces.append((a,b,b+n,a+n))
  faces.extend([tuple(reversed(range(n))),tuple(rows*n+i for i in range(n))]);mesh(name,vertices,faces,parent,navy,1)
  pts=[]
  for u in np.linspace(.045,.94,56):x,y,w,th=sample(u);pts.append((x,y+w*.27,-.025*u-th-.0005))
  tube(name+' embedded cyan channel',pts,.0012,parent,cyan)
  return sample
 foil('Curved aircraft root '+label,.19,.205,shoulder)
 elbow=empty('BackElbow'+label,(side*.19,0,-.025),shoulder);joints.append((elbow,side,'elbow',0));ell('Compact fold lock '+label,(0,0,0),(.036,.040,.021),elbow,rim)
 for i,length in enumerate([.465,.43,.38,.32]):
  feather=empty('BackFeather'+label+str(i),(-side*.012*i,.075-i*.046,-.011*i),elbow);joints.append((feather,side,'feather',i));sample=foil('Layered aerodynamic feather '+label+str(i),length,.185-i*.008,feather)
  if i==0:
   x,y,w,th=sample(.94);empty('ScoutEmitter'+label,(x,y,-.025*.94-th-.002),feather)
  if i==3:
   pts=[]
   for u in np.linspace(.2,.92,44):x,y,w,th=sample(u);pts.append((x,y-w*.32,-.025*u-th-.0007))
   tube('Restrained warm trailing seam '+label,pts,.0012,feather,amber)
 tube('Housing power channel '+label,[(side*(.045+.070*u),.035+.03*u,-.080+.020*u) for u in np.linspace(0,1,35)],.0018,root,cyan)
# Tactile emergency release and telescopic coupling; never attached to an arm.
for side in[-1,1]:
 ell('Covered mount cushion '+str(side),(side*.09,-.095,.006),(.035,.040,.014),root,dark)
 tube('Mount coupler '+str(side),[(side*.08,-.05,.008),(side*.08,-.13,.014)],.008,root,rim)
release=empty('EmergencyDetachLever',(-.13,.13,-.060),root)
ell('Recessed gold detach tab',(0,0,0),(.019,.031,.009),release,amber)
tube('Inset upper housing seam',[(.13*math.cos(a),.15*math.sin(a),-.059)for a in np.linspace(.10,math.pi-.10,35)],.002,root,rim)
root['mountOn']='WangBody';root['backAnchor']=[0,.55,-.245];root['independentOfFlippers']=True
bpy.context.scene['scope']='New independent back machinery ONLY. No Wangdoo body or flipper geometry was loaded or edited.'
bpy.context.scene.render.fps=30;bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=P+'/wangdoo-curved-back-wings.glb',export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_extras=True)
# Add rigid-joint rotation clips directly in exported +Y-up coordinates. Keeping
# these separate from the old body rig is the central architectural requirement.
path=P+'/wangdoo-curved-back-wings.glb';raw=open(path,'rb').read();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);bintype=raw[24+n:28+n];blob=bytearray(raw[28+n:]);assert bintype==b'BIN\x00'
lookup={node.get('name'):i for i,node in enumerate(g['nodes'])}
def add(data,kind,count,lo=None,hi=None):
 while len(blob)%4:blob.append(0)
 start=len(blob);blob.extend(struct.pack('<'+'f'*len(data),*data));g.setdefault('bufferViews',[]).append({'buffer':0,'byteOffset':start,'byteLength':len(data)*4});a={'bufferView':len(g['bufferViews'])-1,'componentType':5126,'count':count,'type':kind}
 if lo is not None:a['min']=lo;a['max']=hi
 g.setdefault('accessors',[]).append(a);return len(g['accessors'])-1
def smooth(a,b,x):
 u=max(0,min(1,(x-a)/(b-a)));return u*u*(3-2*u)
def angle(side,kind,index,d,flight=False):
 if kind=='shoulder':d=smooth(0,.60,d)
 elif kind=='elbow':d=smooth(.15,.83,d)
 else:d=smooth(.28+index*.07,.70+index*.07,d)
 if kind=='shoulder':return side*((-1.38)*(1-d)+(-.20 if flight else -.12)*d)
 if kind=='elbow':return side*(2.66*(1-d)+(.12 if flight else .04)*d)
 return side*(-.025*index*(1-d)-.024*index*d)
times=[0,.3,.4,.6,.8,1.0,1.2,1.4,1.6,1.8,2.0,2.2,2.4,2.6,3.0];input_accessor=add(times,'SCALAR',len(times),[0],[3])
g['animations']=[]
for mode in['ScoutBackWingDeploy','PropulsionBackWingDeploy']:
 anim={'name':mode,'channels':[],'samplers':[]}
 for obj,side,kind,index in joints:
  node=g['nodes'][lookup[obj.name]];a=angle(side,kind,index,0);node['rotation']=[0,0,math.sin(a/2),math.cos(a/2)]
  if kind=='shoulder':node['translation']=[side*.075,-.045,-.055]
  values=[]
  for t in times:
   u=max(0,min(1,(t-.4)/2.2));d=u*u*(3-2*u);a=angle(side,kind,index,d,mode.startswith('Propulsion'));values.extend([0,0,math.sin(a/2),math.cos(a/2)])
  output=add(values,'VEC4',len(times));anim['samplers'].append({'input':input_accessor,'output':output,'interpolation':'LINEAR'});anim['channels'].append({'sampler':len(anim['samplers'])-1,'target':{'node':lookup[obj.name],'path':'rotation'}})
 # Root positions telescope into the shoulder housing in the folded state.
 for obj,side,kind,index in joints:
  if kind!='shoulder':continue
  vals=[]
  for t in times:
   d=smooth(.4,2.6,t);vals.extend([side*(.075+.030*d),-.045+.110*d,-.055])
  output=add(vals,'VEC3',len(times));anim['samplers'].append({'input':input_accessor,'output':output,'interpolation':'LINEAR'});anim['channels'].append({'sampler':len(anim['samplers'])-1,'target':{'node':lookup[obj.name],'path':'translation'}})
 g['animations'].append(anim)
g['buffers'][0]['byteLength']=len(blob);data=json.dumps(g,separators=(',',':')).encode();data+=b' '*((-len(data))%4)
while len(blob)%4:blob.append(0)
open(path,'wb').write(struct.pack('<4sII',b'glTF',2,12+8+len(data)+8+len(blob))+struct.pack('<I4s',len(data),b'JSON')+data+struct.pack('<I4s',len(blob),b'BIN\x00')+blob)
# The editable Blender file opens folded in the corresponding source axes.
for obj,side,kind,index in joints:
 obj.rotation_euler[1]=-angle(side,kind,index,0)
 if kind=='shoulder':obj.location=V((side*.075,-.045,-.055))
bpy.ops.wm.save_as_mainfile(filepath=P+'/wangdoo-curved-back-wings.blend',compress=True)
open(P+'/back-wing-contract.json','w').write(json.dumps({'root':'WangdooBackWingRoot','parent':'WangBody','anchor':[0,.55,-.245],'naturalFlipperDependencies':[],'jointNames':[o.name for o,_,_,_ in joints],'clips':['ScoutBackWingDeploy','PropulsionBackWingDeploy'],'bodyGeometryLoadedDuringBuild':False,'design':'Compact sculpted housing with rounded overlapping swept feathers. Parallel layered contours, recessed warm core, cyan embedded channels, gold emergency release. No body or natural-flipper edits.'},indent=2)+'\n')
print('INDEPENDENT BACK WINGS EXPORTED; BODY AND ARMS NEVER LOADED',flush=True)
