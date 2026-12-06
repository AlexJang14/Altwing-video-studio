"""Refine the existing articulated spacesuit, preserving every original joint."""
import bpy,math,os,json
from mathutils import Vector
P=os.path.abspath('public/polish');os.makedirs(P,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=os.path.abspath('public/last-light/astronaut-tailored.glb'))
root=bpy.data.objects['Astronaut'];body=bpy.data.objects['AstroBody'];head=bpy.data.objects['AstroHead']
def V(p):return(p[0],-p[2],p[1])
def lin(x):return x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4
def mat(name,h,rough=.5,metal=.3,glow=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');c=tuple(lin(int(h[i:i+2],16)/255)for i in(1,3,5));n.inputs['Base Color'].default_value=(*c,1);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
 if glow:n.inputs['Emission Color'].default_value=(*c,1);n.inputs['Emission Strength'].default_value=glow
 return m
armor=mat('Explorer curved graphite armor','#343d46',.49,.48);black=mat('Explorer reinforced black textile','#171c24',.91,0);edge=mat('Explorer brushed edge trim','#68737b',.45,.62);rubber=mat('Explorer ribbed pressure seals','#111519',.96,0);cyan=mat('Explorer subtle cyan instrument','#65c6dc',.36,.15,.55);gold=mat('Explorer restrained gold fasteners','#b29464',.43,.55)
# Keep existing baked woven normal texture and rounded cloth geometry.
for m in bpy.data.materials:
 if m.name=='Matte black suit fabric':
  n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Roughness'].default_value=.95
 if m.name=='Opaque smoked visor':
  n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(.008,.014,.024,1);n.inputs['Roughness'].default_value=.135;n.inputs['Metallic'].default_value=.78;n.inputs['Alpha'].default_value=1

def finish(o,name,parent,m):
 o.name=name;o.parent=parent;o.data.materials.clear();o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o

def box(name,p,s,parent,m,bevel=.012):
 bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.location=V(p);o.scale=(s[0],s[2],s[1]);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);finish(o,name,parent,m)
 mod=o.modifiers.new('Engineered rounded edges','BEVEL');mod.width=bevel;mod.segments=3;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name);return o

def ell(name,p,s,parent,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16);o=bpy.context.object;o.location=V(p);o.scale=(s[0],s[2],s[1]);return finish(o,name,parent,m)

def tube(name,pts,r,parent,m):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=3;c.bevel_depth=r;c.bevel_resolution=2;s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
 for b,p in zip(s.bezier_points,pts):b.co=V(p);b.handle_left_type='AUTO';b.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.parent=parent;c.materials.append(m);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False);return o

def ring(name,y,rx,rz,parent,m,r=.004,z=0):return tube(name,[(rx*math.cos(a),y,z+rz*math.sin(a))for a in[2*math.pi*i/64 for i in range(65)]],r,parent,m)
# Curved breast armor frames a soft torso, with breathing and chest instruments.
for side in[-1,1]:
 ell('Segmented clavicle plate '+str(side),(side*.108,1.472,.086),(.105,.042,.043),body,armor)
 tube('Clavicle seam '+str(side),[(side*.02,1.49,.104),(side*.10,1.50,.112),(side*.184,1.46,.086)],.002,body,edge)
 box('Chest regulator '+str(side),(side*.092,1.30,.144),(.045,.051,.022),body,armor,.009)
 ell('Oxygen coupling '+str(side),(side*.092,1.301,.160),(.012,.012,.007),body,edge)
 tube('Pressure hose front '+str(side),[(side*.11,1.30,.156),(side*.145,1.24,.145),(side*.17,1.21,.11),(side*.18,1.27,.03)],.006,body,rubber)
 box('Chest latch '+str(side),(side*.134,1.402,.138),(.016,.022,.010),body,gold,.004)
for y in[1.565,1.58,1.596]:ring('Sealed neck bellows '+str(y),y,.103,.088,body,rubber,.007)
ring('Titanium neck pressure ring',1.60,.108,.091,body,edge,.004)
# Visor edge follows the original curved opaque shield; no face inside it.
for lat,name in[(-.40,'Lower'),(.58,'Upper')]:
 tube(name+' visor cyan gasket',[(.190*math.sin(a)*math.cos(lat),.143+.222*math.sin(lat),.180*math.cos(a)*math.cos(lat)+.003)for a in[-1.12+i*2.24/48 for i in range(49)]],.0017,head,cyan)
for side in[-1,1]:
 ell('Helmet comms pod '+str(side),(side*.174,.13,-.012),(.031,.061,.065),head,armor)
 for i in range(3):box('Comms grille '+str(side)+str(i),(side*.201,.12+i*.017,.003),(.003,.007,.035),head,rubber,.001)
 box('Temple light '+str(side),(side*.157,.205,.087),(.018,.009,.008),head,cyan,.002)
# Slim rounded life-support shells, rails, gas connectors and pressure hoses.
for side in[-1,1]:
 ell('Life support tank '+str(side),(side*.079,1.30,-.235),(.059,.172,.048),body,armor)
 for y in[1.19,1.39]:box('Tank retaining strap '+str(side)+str(y),(side*.079,y,-.273),(.105,.018,.012),body,edge,.005)
 ell('Tank valve '+str(side),(side*.079,1.48,-.232),(.021,.025,.02),body,gold)
 tube('Back return pressure hose '+str(side),[(side*.08,1.48,-.23),(side*.14,1.51,-.17),(side*.18,1.45,-.10)],.007,body,rubber)
for i in range(5):box('Pack cooling louvre '+str(i),(0,1.20+i*.026,-.274),(.042,.009,.008),body,rubber,.002)
for side,label in[(-1,'L'),(1,'R')]:
 upper=bpy.data.objects['AstroUpperArm'+label];fore=bpy.data.objects['AstroForearm'+label];hand=bpy.data.objects['AstroHand'+label];thigh=bpy.data.objects['AstroThigh'+label];shin=bpy.data.objects['AstroShin'+label];foot=bpy.data.objects['AstroFoot'+label]
 ell('Sculpted shoulder cap '+label,(side*.018,-.017,-.008),(.074,.077,.077),upper,armor)
 for y in[-.215,-.235,-.255,-.275]:ring('Elbow flex seal '+label+str(y),y,.063,.063,upper,rubber,.004)
 for y in[-.237,-.251]:ring('Sealed glove cuff '+label+str(y),y,.050,.049,fore,edge,.003)
 box('Readable wrist panel '+label,(0,-.18,.072),(.050,.039,.004),fore,cyan,.004)
 for i in range(4):ell('Glove knuckle '+label+str(i),((i-1.5)*.021,-.075,.024),(.008,.012,.007),hand,armor)
 tube('Glove stitched seam '+label,[(-.029,-.02,.025),(-.035,-.055,.030),(-.029,-.09,.021)],.0014,hand,edge)
 box('Thigh utility pad '+label,(side*.07,-.16,.035),(.031,.12,.072),thigh,black,.013)
 for y in[-.366,-.386,-.405]:ring('Knee bellows '+label+str(y),y,.072,.073,thigh,rubber,.004)
 ell('Articulated knee guard '+label,(0,-.032,.074),(.057,.066,.014),shin,armor)
 for i in range(4):box('Boot sole tread '+label+str(i),(0,-.066,-.04+i*.066),(.166,.012,.025),foot,rubber,.002)
 tube('Boot molded toe edge '+label,[(-.066,.019,.12),(0,.025,.183),(.066,.019,.12)],.002,foot,edge)
# Authentic AltWing wordmark patch, supplied by the existing official asset.
tex=bpy.data.images.load(os.path.abspath('public/wing-trap/product/official-altwing-wordmark.png'));tex.pack()
patch=mat('Official AltWing textile patch','#f3e8d0',.94,0);n=patch.node_tree.nodes;t=n.new('ShaderNodeTexImage');t.image=tex;patch.node_tree.links.new(t.outputs['Color'],n.get('Principled BSDF').inputs['Base Color'])
box('Chest woven patch backing',(-.065,1.433,.143),(.107,.036,.009),body,rubber,.005)
# Plane local +Z faces front; glTF axis conversion handled by export.
bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.name='Authentic AltWing chest insignia';o.parent=body;o.location=V((-.065,1.434,.150));o.rotation_euler=(math.pi/2,0,0);o.scale=(.098,.027,1);o.data.materials.append(patch)
# Rounded shoulder patch with original wordmark, not invented organization branding.
bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.name='Authentic AltWing shoulder insignia';o.parent=bpy.data.objects['AstroUpperArmR'];o.location=V((.078,-.025,.016));o.rotation_euler=(0,math.pi/2,0);o.scale=(.048,.025,1);o.data.materials.append(patch)
bpy.context.scene['scope']='Additive premium exploration spacesuit refinement. Original articulated joint hierarchy retained; no exposed face or skin.'
bpy.context.scene.render.fps=30;bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=P+'/astronaut-explorer.glb',export_format='GLB',export_yup=True,export_apply=True,export_extras=True)
bpy.ops.wm.save_as_mainfile(filepath=P+'/astronaut-explorer.blend',compress=True)
print('EXPLORER SUIT EXPORTED; ORIGINAL JOINT POSITIONS PRESERVED',flush=True)
