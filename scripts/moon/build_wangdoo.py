"""New Moon-era Wangdoo sculpt and conventional glTF skin rig. Blender 4.3+.
The previous models are not loaded, recolored or resized. Authored coordinates: Y up / +Z face.
"""
import bpy,math,json,os,struct
import numpy as np
from mathutils import Vector,Matrix,Euler
OUT=os.path.abspath('public/moon');os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def V(p):return Vector((p[0],-p[2],p[1]))
def lin(x):return x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4
def rgb(h):return tuple(lin(int(h[i:i+2],16)/255)for i in(1,3,5))
def mat(name,h,rough=.6,metal=0,emission=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*rgb(h),1);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal;n.inputs['Specular IOR Level'].default_value=.25
 n.inputs['Coat Weight'].default_value=.22 if metal else .025
 if not metal:n.inputs['Sheen Weight'].default_value=.16;n.inputs['Subsurface Weight'].default_value=.045
 if emission:n.inputs['Emission Color'].default_value=(*rgb(h),1);n.inputs['Emission Strength'].default_value=emission
 return m
lavender=mat('Soft grey lavender sculpt','#807789',.72);navy=mat('Integrated midnight-blue enamel','#263c5d',.32,.30);titanium=mat('Champagne titanium seams','#a9a49c',.35,.76);void=mat('Recessed ceramic black','#0d1520',.64,.1)
yellow=mat('Rounded golden bill and feet','#ffc459',.38);underbill=mat('Warm lower bill','#eaa140',.48);sole=mat('Soft charcoal foot sole','#303238',.85);black=mat('Warm expression ink','#15141b',.31);white=mat('Eye catchlight','#fff8ee',.26)
cyan=mat('Scout cyan inlay','#45d9ff',.3,.22,.7);amber=mat('Propulsion amber edge','#ffbd70',.32,.20,.7)
def empty(name,p=(0,0,0),parent=None):
 o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.parent=parent;o.location=V(p);return o
root=empty('WangdooMoonHero');rig_data=bpy.data.armatures.new('Wangdoo conventional deformation skeleton');rig=bpy.data.objects.new('WangdooArmature',rig_data);bpy.context.collection.objects.link(rig);rig.parent=root
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
bones={}
def bone(name,p,parent=None):
 b=rig_data.edit_bones.new(name);b.head=V(p);b.tail=V((p[0],p[1]+.08,p[2]));bones[name]=p
 if parent:b.parent=rig_data.edit_bones[parent]
bone('Body',(0,.30,0));bone('Head',(0,.86,0),'Body')
for side,label in[(-1,'L'),(1,'R')]:
 bone('Flipper'+label,(side*.355,.785,-.015),'Body');bone('Foot'+label,(side*.145,.055,.035),'Body')
 for i in range(3):bone('ScoutJoint'+label+str(i),(side*(.375+.015*i),.775,-.035-.018*i),'Flipper'+label)
bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
def mesh(name,verts,faces,material,parent=root,sub=0):
 me=bpy.data.meshes.new(name+' geometry');me.from_pydata([V(p)for p in verts],[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=parent;o.data.materials.append(material)
 for f in me.polygons:f.use_smooth=True
 if sub:q=o.modifiers.new('Sculpt surface subdivision','SUBSURF');q.levels=sub;q.render_levels=sub
 return o
def ell(name,p,r,material,parent=root):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=28);o=bpy.context.object;o.name=name;o.parent=parent;o.location=V(p);o.scale=(r[0],r[2],r[1]);o.data.materials.append(material)
 for f in o.data.polygons:f.use_smooth=True
 return o
def tube(name,points,r,material,parent=root):
 cu=bpy.data.curves.new(name+' path','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4;sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
 for a,p in zip(sp.points,points):a.co=(*V(p),1)
 o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.parent=parent;cu.materials.append(material);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
 for f in o.data.polygons:f.use_smooth=True
 return o
def clamp(x):return max(0,min(1,x))
def smooth(a,b,x):u=clamp((x-a)/(b-a));return u*u*(3-2*u)
def bind(o,weights):
 # Positions are in model space. One real armature deforms skin AND conforming armor.
 groups={n:o.vertex_groups.new(name=n)for n in bones}
 for v in o.data.vertices:
  p=(v.co.x,v.co.z,-v.co.y);ws=weights(p)if callable(weights)else{weights:1.0}
  for n,w in ws.items():
   if w>1e-6:groups[n].add([v.index],w,'REPLACE')
 mod=o.modifiers.new('Conventional weighted deformation','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
def bone_parent(o,name):
 bpy.context.view_layer.update();m=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone=name;o.matrix_world=m;bpy.context.view_layer.update()
profile=[(.065,.012,.012,.01),(.12,.21,.19,.035),(.23,.36,.30,.04),(.39,.435,.36,.045),(.54,.438,.365,.025),(.68,.410,.345,.00),(.80,.460,.371,-.008),(.94,.512,.412,-.006),(1.06,.490,.393,-.008),(1.16,.395,.310,-.012),(1.23,.231,.178,-.012),(1.274,.003,.003,-.012)]
def sample(h):
 k=next((i for i in range(len(profile)-1)if h<=profile[i+1][0]),len(profile)-2);a,b=profile[k:k+2];u=clamp((h-a[0])/(b[0]-a[0]));p=profile[max(0,k-1)];q=profile[min(len(profile)-1,k+2)];width=b[0]-a[0];out=[]
 for n in range(1,4):
  m0=(b[n]-p[n])/(b[0]-p[0]);m1=(q[n]-a[n])/(q[0]-a[0]);out.append((2*u**3-3*u*u+1)*a[n]+(u**3-2*u*u+u)*width*m0+(-2*u**3+3*u*u)*b[n]+(u**3-u*u)*width*m1)
 # A true rounded ellipsoidal crown: a finite-slope spline ending at a
 # near-zero ring made a small conical point visible in the full preview.
 if h>1.16:
  f=math.sqrt(max(.000001,1-((h-.95)/.324)**2));w=smooth(1.16,1.185,h)
  out[0]=out[0]*(1-w)+.5185*f*w;out[1]=out[1]*(1-w)+.407*f*w;out[2]=out[2]*(1-w)-.012*w
 return out
def cheeks(x,h):return .026*(math.exp(-((x-.245)/.105)**2-((h-.925)/.11)**2)+math.exp(-((x+.245)/.105)**2-((h-.925)/.11)**2))
def front(x,h):rx,rz,c=sample(h);return c+rz*math.sqrt(max(.005,1-(x/max(rx,.002))**2))+cheeks(x,h)
vs=[];fs=[];N=128;H=150
for j in range(H+1):
 h=.065+1.209*j/H;rx,rz,c=sample(h)
 for i in range(N):
  a=2*math.pi*i/N;x=rx*math.sin(a);z=c+rz*math.cos(a)+cheeks(x,h)*max(0,math.cos(a))**3;vs.append((x,h,z))
for j in range(H):
 for i in range(N):a=j*N+i;b=j*N+(i+1)%N;fs.append((a,b,b+N,a+N))
fs.extend([tuple(reversed(range(N))),tuple(H*N+i for i in range(N))]);skin=mesh('MoonHeroOrganicSkin',vs,fs,lavender);parts=[skin]
def flip(u,side):return(side*(.355+.18*math.sin(math.pi*.68*u)),.785-.59*u,-.015+.06*u)
for side,label in[(-1,'L'),(1,'R')]:
 vs=[];fs=[];rows=48;around=32
 for j in range(rows+1):
  u=j/rows;c=Vector(flip(u,side));width=.085*math.sin(math.pi*(.11+.89*u))**.7+.001;depth=.055*math.sin(math.pi*(.13+.87*u))**.7+.001
  for i in range(around):
   a=2*math.pi*i/around;vs.append((c.x+width*math.cos(a),c.y,c.z+depth*math.sin(a)))
 for j in range(rows):
  for i in range(around):a=j*around+i;b=j*around+(i+1)%around;fs.append((a,b,b+around,a+around))
 fs.extend([tuple(reversed(range(around))),tuple(rows*around+i for i in range(around))]);parts.append(mesh('Anatomical flipper '+label,vs,fs,lavender))
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=skin;bpy.ops.object.join();rem=skin.modifiers.new('Unified organic sculpt','REMESH');rem.mode='VOXEL';rem.voxel_size=.0065;rem.use_smooth_shade=True;bpy.ops.object.modifier_apply(modifier=rem.name)
sm=skin.modifiers.new('Hand-refined soft contours','SMOOTH');sm.factor=.5;sm.iterations=4;bpy.ops.object.modifier_apply(modifier=sm.name)
colors=skin.data.color_attributes.new(name='Moon original facial and belly markings',type='FLOAT_COLOR',domain='POINT');grey=np.array(rgb('#807789'));ivory=np.array(rgb('#fff7eb'));pink=np.array(rgb('#efb6a5'))
for i,v in enumerate(skin.data.vertices):
 x,h,z=v.co.x,v.co.z,-v.co.y;rx,rz,c=sample(max(.066,min(1.273,h)));facing=(z-c)/max(.01,rz)
 belly=(1-smooth(.88,1.05,(x/.395)**2+((h-.42)/.43)**2))*smooth(.20,.42,facing)
 face=min(((x-.171)/.184)**2+((h-.985)/.176)**2,((x+.171)/.184)**2+((h-.985)/.176)**2)
 mask=(1-smooth(.94,1.04,face))*smooth(.48,.66,facing);chin=(1-smooth(.88,1.05,(x/.30)**2+((h-.80)/.17)**2))*smooth(.45,.65,facing)
 w=max(belly,mask,chin);col=grey*(1-w)+ivory*w;blush=(math.exp(-((x-.268)/.046)**2-((h-.942)/.028)**2)+math.exp(-((x+.268)/.046)**2-((h-.942)/.028)**2))*smooth(.50,.75,facing)*.36;colors.data[i].color=(*(col*(1-blush)+pink*blush),1)
skinmat=lavender.copy();skinmat.name='New sculpted lavender and ivory satin';vc=skinmat.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name=colors.name;skinmat.node_tree.links.new(vc.outputs['Color'],skinmat.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);skin.data.materials.clear();skin.data.materials.append(skinmat)
def skin_weights(p):
 x,h,z=p;head=smooth(.68,.90,h);arm=smooth(.365,.493,abs(x))*(1-smooth(.70,.865,h));body=max(0,1-head-arm);total=head+arm+body;return{'Body':body/total,'Head':head/total,'Flipper'+('L'if x<0 else'R'):arm/total}
bind(skin,skin_weights);sub=skin.modifiers.new('Smooth film finish','SUBSURF');sub.levels=1;sub.render_levels=1
# Curved expressions sit on the actual sculpt; no flat sticker face.
for side,label in[(-1,'L'),(1,'R')]:
 ex=side*.165;ey=1.026;ez=front(ex,ey)+.009;eye=empty('MoonEye'+label,(ex,ey,ez));bone_parent(eye,'Head');op=empty('MoonEyeOpen'+label,parent=eye);happy=empty('MoonEyeSmile'+label,parent=eye)
 ell('Glossy pupil '+label,(0,0,0),(.037,.047,.014),black,op);ell('Eye catchlight '+label,(-.009,.014,.012),(.008,.009,.003),white,op)
 pts=[]
 for a in np.linspace(0,math.pi,41):
  dx=.060*math.cos(a);dh=.043*math.sin(a);pts.append((dx,dh,front(ex+dx,ey+dh)+.010-ez))
 tube('Rounded smiling eye '+label,pts,.012,black,happy)
 for p in[pts[0],pts[-1]]:ell('Rounded eyelid end '+label,p,(.012,.012,.012),black,happy)
 brow=empty('MoonBrow'+label,(0,.082,-.012),eye);tube('Expressive brow '+label,[(x,.008*(1-(x/.04)**2),0)for x in np.linspace(-.04,.04,19)],.005,lavender,brow)
beak=empty('MoonBeak',(0,.914,front(0,.914)+.014));bone_parent(beak,'Head')
ell('Sculpted domed upper bill',(0,.010,.045),(.094,.039,.086),yellow,beak);ell('Rounded lower bill',(0,-.021,.045),(.086,.025,.080),underbill,beak)
tube('Gentle curved bill seam',[(x,-.012,.113-.012*(x/.075)**2)for x in np.linspace(-.075,.075,37)],.0018,underbill,beak)
for side,label in[(-1,'L'),(1,'R')]:
 for name,p,r,m in [('Rounded sole',(side*.145,.017,.049),(.106,.017,.139),sole),('Soft golden foot',(side*.145,.068,.049),(.105,.059,.137),yellow),('Round golden ankle',(side*.145,.095,-.015),(.078,.058,.078),yellow)]:bind(ell(name+label,p,r,m),'Foot'+label)
 for x in[-.031,.031]:bind(tube('Subtle toe seam'+label+str(x),[(side*.145+x,.077,.168),(side*.145+x,.087,.145),(side*.145+x,.089,.130)],.0018,underbill),'Foot'+label)
# A conforming wraparound exoshell, with a real opening for the recessed core.
vs=[];fs=[];rows=56;around=88
for j in range(rows+1):
 for i in range(around+1):
  a=1.26+(2*math.pi-2.52)*i/around;u=abs((a-math.pi)/(math.pi-1.26));low=.285+.465*u**1.35;high=1.095-.235*u**1.6;h=low+(high-low)*j/rows;rx,rz,c=sample(h);offset=.017+.010*math.sin(math.pi*j/rows);vs.append(((rx+offset)*math.sin(a),h,c+(rz+offset)*math.cos(a)))
for j in range(rows):
 for i in range(around):
  a=j*(around+1)+i;ids=(a,a+1,a+around+2,a+around+1);cx=sum(vs[k][0]for k in ids)/4;ch=sum(vs[k][1]for k in ids)/4;cz=sum(vs[k][2]for k in ids)/4
  if not(cz<-.22 and(cx/.143)**2+((ch-.72)/.143)**2<1.03):fs.append(ids)
cowl=mesh('Integrated wraparound shoulder and dorsal shell',vs,fs,navy,sub=1);bind(cowl,lambda p:{'Body':1-smooth(.80,1.02,p[1]),'Head':smooth(.80,1.02,p[1])});solid=cowl.modifiers.new('Rolled shell edge','SOLIDIFY');solid.thickness=.008
def rear(x,h):rx,rz,c=sample(h);return c-rz*math.sqrt(max(.03,1-(x/rx)**2))
# Core well slopes inward beneath the broad cowl. It adds no oversized backpack disc.
vs=[];fs=[]
for j in range(6):
 r=.144-(.144-.075)*j/5
 for i in range(97):
  a=2*math.pi*i/96;x=r*math.cos(a);h=.72+r*math.sin(a);vs.append((x,h,rear(x,h)-.023+.024*j/5))
for j in range(5):
 for i in range(96):a=j*97+i;fs.append((a,a+1,a+98,a+97))
bind(mesh('Recessed annular propulsion well',vs,fs,titanium,sub=1),'Body')
for r,m,depth,thickness in[(.132,navy,-.026,.006),(.112,amber,-.024,.004),(.085,void,-.007,.008),(.047,amber,-.013,.004)]:
 pts=[(r*math.cos(a),.72+r*math.sin(a),rear(r*math.cos(a),.72+r*math.sin(a))+depth)for a in np.linspace(0,2*math.pi,97)];bind(tube('Recessed propulsion ring '+str(r),pts,thickness,m),'Body')
bind(ell('Recessed engine heart',(0,.72,rear(0,.72)-.010),(.033,.033,.006),amber),'Body')
for side,label in[(-1,'L'),(1,'R')]:
 # A real swept, broad flipper cover overlaps and follows the organic shoulder.
 controls=[(side*.18,.994,-.335),(side*.365,.89,-.13),(side*.450,.74,.060),(side*.565,.50,.090),(side*.560,.34,.090),(side*.500,.207,.065)]
 def path(u):
  f=u*(len(controls)-1);k=min(len(controls)-2,int(f));v=f-k;a=Vector(controls[k]);b=Vector(controls[k+1]);p=Vector(controls[max(0,k-1)]);q=Vector(controls[min(len(controls)-1,k+2)]);return a*(2*v**3-3*v*v+1)+(b-p)*.5*(v**3-2*v*v+v)+b*(-2*v**3+3*v*v)+(q-a)*.5*(v**3-v*v)
 vs=[];fs=[];rows=70;around=28
 for j in range(rows+1):
  u=j/rows;c=path(u);t=path(min(1,u+.006))-path(max(0,u-.006));t.normalize();axis=Vector((-t.y,t.x,0)).normalized();width=.128*math.sin(math.pi*(.075+.925*u))**.63+.002;depth=.028*math.sin(math.pi*(.075+.925*u))+.002
  for i in range(around):
   a=2*math.pi*i/around;v=c+axis*width*math.cos(a)+Vector((0,0,-depth*math.sin(a)));vs.append(tuple(v))
 for j in range(rows):
  for i in range(around):a=j*around+i;b=j*around+(i+1)%around;fs.append((a,b,b+around,a+around))
 fs.extend([tuple(reversed(range(around))),tuple(rows*around+i for i in range(around))]);cover=mesh('Swept shoulder-to-flipper armor '+label,vs,fs,navy,sub=1)
 def shoulder_weights(p):
  w=(1-smooth(.74,.99,p[1]));return{'Body':1-w,'Flipper'+label:w}
 bind(cover,shoulder_weights)
 for name,m,offset in[('Cyan articulated channel',cyan,0),('Amber rolled edge',amber,.065)]:
  pts=[]
  for u in np.linspace(.08,.96,67):
   c=path(float(u));c.x+=side*offset*math.sin(math.pi*u);c.z+=.031 if offset==0 else .023;pts.append(tuple(c))
  bind(tube(name+label,pts,.0034 if offset==0 else .006,m),shoulder_weights)
 emitter=path(.78);emitter.z+=.034
 bind(tube('Flush cyan Scout lens '+label,[(emitter.x+.018*math.cos(a),emitter.y+.018*math.sin(a),emitter.z)for a in np.linspace(0,2*math.pi,49)],.0035,cyan),shoulder_weights)
 # Nested broad aerodynamic panels, each attached to an actual articulated joint.
 for index in range(3):
  pivot=Vector(bones['ScoutJoint'+label+str(index)]);vs=[];fs=[];rows=44;around=24
  for j in range(rows+1):
   u=j/rows;width=(.108-index*.012)*math.sin(math.pi*u)**.68+.001;thick=.012*math.sin(math.pi*u)+.001;c=pivot+Vector((side*(.02+.105*math.sin(math.pi*.7*u)),-(.59-index*.065)*u,-.020-.032*math.sin(math.pi*u)))
   for i in range(around):a=2*math.pi*i/around;vs.append((c.x+width*math.cos(a),c.y,c.z+thick*math.sin(a)))
  for j in range(rows):
   for i in range(around):a=j*around+i;b=j*around+(i+1)%around;fs.append((a,b,b+around,a+around))
  fs.extend([tuple(reversed(range(around))),tuple(rows*around+i for i in range(around))]);bind(mesh('Aerodynamic Wing panel '+label+str(index),vs,fs,navy,sub=1),'ScoutJoint'+label+str(index))
  pts=[tuple(pivot+Vector((side*(.02+.105*math.sin(math.pi*.7*u)),-(.59-index*.065)*u,-.039-.032*math.sin(math.pi*u))))for u in np.linspace(.08,.95,55)];bind(tube('Wing panel energy inlay '+label+str(index),pts,.0023,cyan),'ScoutJoint'+label+str(index))
  bind(ell('Covered mechanical hinge '+label+str(index),tuple(pivot),(.046,.046,.030),navy),'Flipper'+label)
 pts=[]
 for u in np.linspace(0,1,45):
  x=side*(.075+.11*u);h=.79+.13*u;pts.append((x,h,rear(x,h)-.028))
 bind(tube('Core-to-shoulder power route '+label,pts,.0028,cyan),'Body')
# Fixed utility tool, not another Wing power. Animated local extension is handled by its socket.
grip=empty('RepairGripperSocket',(.47,.47,.065));bone_parent(grip,'Body')
ell('Gripper wrist housing',(0,0,-.03),(.035,.037,.053),navy,grip)
slider=empty('RepairGripperSlide',(0,0,-.05),grip);tube('Gripper telescopic body',[(0,0,0),(0,0,.10)],.014,titanium,slider)
for side,label in[(-1,'L'),(1,'R')]:
 jaw=empty('RepairJaw'+label,(side*.020,0,.105),slider);jaw.rotation_euler.z=-side*math.pi;tube('Soft gripper contact '+label,[(0,0,0),(side*.010,0,.040),(0,0,.055)],.008,titanium,jaw)
empty('RepairGripperTip',(0,0,.160),slider)
for name,p in[('TetherSocket',(0,.47,-.365)),('HeadPatContact',(0,1.274,-.012)),('ScoutEmitterL',(-.51,.29,-.08)),('ScoutEmitterR',(.51,.29,-.08))]:
 o=empty(name,p);bone_parent(o,'Body'if name!='HeadPatContact'else'Head')
bind(tube('Tether anchor D ring',[(.034*math.cos(a),.47+.027*math.sin(a),-.381)for a in np.linspace(0,2*math.pi,49)],.004,titanium),'Body')
# Save the fully editable conventional rig, not an unrigged model with separate sticks.
rig.animation_data_create();actions=[]
for mode in ['ScoutWingDeploy','BoostWingDeploy']:
 action=bpy.data.actions.new(mode);action.use_fake_user=True;rig.animation_data.action=action
 for frame,deploy in[(0,0),(12,0),(66,1),(90,1)]:
  for side,label in[(-1,'L'),(1,'R')]:
   for index in range(3):
    b=rig.pose.bones['ScoutJoint'+label+str(index)];b.rotation_mode='QUATERNION'
    b.rotation_quaternion=Euler((deploy*(-.26 if mode.startswith('Boost')else-.10)*(index+1),side*deploy*.10*index,side*deploy*(.88+.19*index)),'XYZ').to_quaternion();b.keyframe_insert(data_path='rotation_quaternion',frame=frame,group='Articulated '+label+' Wing')
 actions.append(action)
rig.animation_data.action=actions[0];bpy.context.scene.render.fps=30;bpy.context.scene.frame_start=0;bpy.context.scene.frame_end=90;bpy.context.scene.frame_set(0)
bpy.context.scene['design']='New connected Moon-era sculpt, large lavender head, sculpted cheeks, coordinated flipper exoshell, recessed core and conventional weighted armature.'
bpy.context.scene['reference_limitation']='Earlier four-view illustration visible in conversation; original image binary not present in attached files. Exact correspondence cannot be certified.'
bpy.context.preferences.filepaths.save_version=0
for o in bpy.context.scene.objects:
 if o.name.startswith(('MoonEyeOpen','MoonBrow')):o.hide_render=True;o.hide_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/wangdoo-moon-hero.blend')
for o in bpy.context.scene.objects:o.hide_render=False;o.hide_viewport=False
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT+'/wangdoo-moon-hero.glb',export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_animations=True,export_animation_mode='ACTIONS',export_frame_range=True,export_materials='EXPORT',export_extras=True)
# glTF has no generic object-visibility field; default the OPEN expression groups to zero.
file=OUT+'/wangdoo-moon-hero.glb';raw=open(file,'rb').read();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n])
assert {'ScoutWingDeploy','BoostWingDeploy'}.issubset({a.get('name')for a in g.get('animations',[])}),'Reusable action export failed'
for node in g['nodes']:
 if node.get('name','').startswith(('MoonEyeOpen','MoonBrow')):node['scale']=[0,0,0]
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4);rest=raw[20+n:];open(file,'wb').write(struct.pack('<4sII',b'glTF',2,20+len(j)+len(rest))+struct.pack('<I4s',len(j),b'JSON')+j+rest)
contract={'heightMetres':1.274,'front':'+Z','conventionalArmature':True,'skinBoneCount':len(bones),'embeddedAnimationClips':['ScoutWingDeploy','BoostWingDeploy'],'flipperArmorUsesSameSkeleton':True,'wingPanels':6,'wingDeployment':'Joint rotation; never opacity','activeWings':'Scout OR Boost, never both','beak':'Two rounded sculpted bill lobes','core':'Conforming recessed annular well within body envelope','headPatContact':[0,1.274,-.012],'tetherSocket':[0,.47,-.365],'gripperTipAtFullExtension':[.47,.47,.385],'referenceBinaryAvailable':False,'notClaimed':'No certification of exact illustration fidelity, reference-image rights clearance, or studio-equivalent quality.'}
open(OUT+'/model-contract.json','w').write(json.dumps(contract,indent=2)+'\n');print('NEW SCULPT AND CONVENTIONAL WING RIG EXPORTED',flush=True)
