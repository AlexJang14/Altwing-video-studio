"""Wangdoo Hero V2: new connected, sculpted surface, not the legacy sphere rig.
Blender 4.3.2, metres; export glTF +Y up, +Z face. No external textures/assets.
"""
import bpy, bmesh, math, json, os, struct
import numpy as np
from mathutils import Vector

OUT = os.path.abspath('public/call')
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
S = .94
PROFILE = [
    [.085,.050,.050,.010],[.110,.200,.150,.010],
    [.180,.300,.238,.015],[.280,.352,.287,.025],
    [.380,.354,.294,.018],[.480,.341,.291,.005],
    [.550,.342,.293,-.001],[.610,.347,.298,-.007],[.670,.350,.300,-.010],
    [.700,.349,.300,-.008],[.780,.305,.263,-.010],
    [.840,.266,.232,-.010],[.880,.219,.191,-.010],
    [.915,.158,.139,-.010],[.940,.094,.083,-.010],
    [.950,.050,.044,-.010],[.955,.001,.001,-.010]]

def sample(y):
    if y>=.670:
        q=math.sqrt(max(.000001,1-((y-.670)/.290)**2))
        return [.350*q,.300*q,-.010]
    k = next((i for i in range(len(PROFILE)-1) if y <= PROFILE[i+1][0]), len(PROFILE)-2)
    a,b = PROFILE[k:k+2]; u = max(0,min(1,(y-a[0])/(b[0]-a[0])))
    p=PROFILE[max(0,k-1)]; q=PROFILE[min(len(PROFILE)-1,k+2)]
    h=b[0]-a[0]; out=[]
    for n in range(1,4):
        m0=(b[n]-p[n])/(b[0]-p[0]); m1=0 if abs(b[0]-.670)<1e-6 else (q[n]-a[n])/(q[0]-a[0])
        out.append((2*u**3-3*u*u+1)*a[n]+(u**3-2*u*u+u)*h*m0+(-2*u**3+3*u*u)*b[n]+(u**3-u*u)*h*m1)
    return out

def cheek(x,y):
    return .027*(math.exp(-((x-.140)/.083)**2-((y-.640)/.077)**2)+math.exp(-((x+.140)/.083)**2-((y-.640)/.077)**2))

def front(x,y):
    rx,rz,c=sample(y)
    return c+rz*math.sqrt(max(.01,1-(x/rx)**2))+cheek(x,y)

def linear(v): return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def color(h): return tuple(linear(int(h[i:i+2],16)/255) for i in (1,3,5))
def material(name,h,rough=.56,metal=0,emit=None):
    m=bpy.data.materials.new(name); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color(h),1)
    p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    p.inputs['Specular IOR Level'].default_value=.28
    p.inputs['Coat Weight'].default_value=.08 if metal else .035
    if emit:
        p.inputs['Emission Color'].default_value=(*color(emit),1); p.inputs['Emission Strength'].default_value=.7
    return m

grey=material('Duality satin grey lavender','#928c9d',.73)
ivory=material('Hero warm ivory','#f8f3e9',.57)
navy=material('Wing satin navy enamel','#1e3047',.38,.28)
rubber=material('Soft graphite soles','#34363c',.70)
gold=material('Sculpted warm yellow bill and feet','#ffc658',.40)
billbottom=material('Lower bill amber','#f4ae38',.44)
mouth=material('Quiet bill seam','#bd772a',.62)
black=material('Expression soft black','#15151a',.36)
glint=material('Small eye catchlight','#fff8e9',.3)
orange=material('Thin warm wing edge','#ffcb86',.35,.3,'#ff9e43')
cyan=material('Cyan trace inlay','#66d5ec',.35,.16,'#45d9ff')

def empty(name,parent=None,pos=(0,0,0),scaled=True):
    o=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(o)
    o.parent=parent
    o.location=tuple(v*S for v in pos) if scaled else pos
    return o
root=empty('WangdooCoherent'); body=empty('WangBody',root)
head=empty('WangHead',body,(0,0,.620))

def mesh(name,vertices,faces,parent,mat,uv=None,sub=0):
    me=bpy.data.meshes.new(name+' mesh'); me.from_pydata(vertices,[],faces); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.parent=parent
    o.data.materials.append(mat)
    for p in me.polygons:p.use_smooth=True
    if uv:
        layer=me.uv_layers.new(name='Original continuous UV')
        for p in me.polygons:
            for li in p.loop_indices: layer.data[li].uv=uv[me.loops[li].vertex_index]
    if sub:
        mod=o.modifiers.new('Sculpted surface subdivision','SUBSURF'); mod.levels=sub;mod.render_levels=sub
    return o

def ell(name,pos,rad,parent,mat,segments=48,rings=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=rings,location=(0,0,0))
    o=bpy.context.object;o.name=name;o.parent=parent;o.location=tuple(v*S for v in pos)
    o.scale=tuple(v*S for v in rad);o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    return o

def stroke(name,points,radius,parent,mat,scaled=True):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=2
    sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
    for p,v in zip(sp.points,points):p.co=(*(q*S if scaled else q for q in v),1)
    cu.bevel_depth=radius*S if scaled else radius;cu.bevel_resolution=4;cu.resolution_u=12
    o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.parent=parent;cu.materials.append(mat)
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
    for p in o.data.polygons:p.use_smooth=True
    return o

# The organic flippers are voxel-welded to the continuous torso and head.
N=96; H=100; verts=[];faces=[]
for j in range(H+1):
    y=.085+.875*j/H;rx,rz,c=sample(y)
    for i in range(N):
        phi=2*math.pi*i/N;x=rx*math.sin(phi);z=c+rz*math.cos(phi)+cheek(x,y)*max(0,math.cos(phi))**4
        verts.append((x*S,-z*S,y*S))
for j in range(H):
    for i in range(N):
        a=j*N+i;b=j*N+(i+1)%N;faces.append((a,b,b+N,a+N))
faces.extend([tuple(reversed(range(N))),tuple(H*N+i for i in range(N))])
skin=mesh('WangHeroSurface',verts,faces,body,grey)
organic=[skin]
def flip(u,side):return side*(.285+.123*math.sin(math.pi*.63*u)),.012+.028*u,.578-.430*u
for side,label in [(-1,'L'),(1,'R')]:
    vs=[];fs=[];rows=48;around=40
    for j in range(rows+1):
        u=j/rows;cx,cz,cy=flip(u,side);width=.064*math.sin(math.pi*(.12+.88*u))**.7+.001;depth=.037*math.sin(math.pi*(.16+.84*u))**.7+.001
        for i in range(around):
            a=2*math.pi*i/around;vs.append(((cx+width*math.cos(a))*S,(-cz+depth*math.sin(a))*S,cy*S))
    for j in range(rows):
        for i in range(around):
            a=j*around+i;b=j*around+(i+1)%around;fs.append((a,b,b+around,a+around))
    fs.extend([tuple(reversed(range(around))),tuple(rows*around+i for i in range(around))])
    organic.append(mesh('Organic welded flipper '+label,vs,fs,body,grey))
bpy.ops.object.select_all(action='DESELECT')
for o in organic:o.select_set(True)
bpy.context.view_layer.objects.active=skin;bpy.ops.object.join()
rem=skin.modifiers.new('Fused organic anatomy, no detached arms','REMESH');rem.mode='VOXEL';rem.voxel_size=.0090*S;rem.use_smooth_shade=True
bpy.ops.object.modifier_apply(modifier=rem.name)
sm=skin.modifiers.new('Soft sculpt finish','SMOOTH');sm.factor=.55;sm.iterations=4;bpy.ops.object.modifier_apply(modifier=sm.name)
sub=skin.modifiers.new('Film surface','SUBSURF');sub.levels=1;sub.render_levels=1
# Per-vertex original markings survive the fused anatomy; no external photographs.
def smooth(a,b,x):
    v=max(0,min(1,(x-a)/(b-a)));return v*v*(3-2*v)
cl=skin.data.color_attributes.new(name='Original AltWing surface paint',type='FLOAT_COLOR',domain='POINT')
g=np.array(color('#928c9d'));w=np.array(color('#fff6e9'));pink=np.array(color('#efb9a8'))
for i,v in enumerate(skin.data.vertices):
    x=v.co.x/S;y=v.co.z/S;z=-v.co.y/S;rx,rz,c=sample(max(.086,min(.959,y)));cos=(z-c)/max(.005,rz)
    belly=(1-smooth(.86,1.02,(x/.336)**2+((y-.318)/.345)**2))*smooth(.18,.38,cos)
    face=max(math.exp(-(((x-.128)/.130)**2+((y-.697)/.168)**2)**3),math.exp(-(((x+.128)/.130)**2+((y-.697)/.168)**2)**3))
    face=smooth(.24,.37,face)*smooth(.40,.53,cos)
    chin=(1-smooth(.86,1.03,(x/.25)**2+((y-.565)/.132)**2))*smooth(.38,.52,cos)
    white=max(belly,face,chin);rgb=g*(1-white)+w*white
    blush=(math.exp(-((x-.193)/.043)**2-((y-.646)/.024)**2)+math.exp(-((x+.193)/.043)**2-((y-.646)/.024)**2))*smooth(.38,.60,cos)*.42
    rgb=rgb*(1-blush)+pink*blush;cl.data[i].color=(*rgb,1)
skinmat=grey.copy();skinmat.name='Coherent organic satin, vertex painted original markings';skinmat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(1,1,1,1)
vc=skinmat.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name=cl.name;skinmat.node_tree.links.new(vc.outputs['Color'],skinmat.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);skin.data.materials.clear();skin.data.materials.append(skinmat)
# Face elements follow WangHead; sculpted onto the actual new continuous surface.
for side,label in [(-1,'L'),(1,'R')]:
    ex=side*.117;ey=.715;ez=front(ex,ey)+.004
    eye=empty('WangEye'+label,head,(ex,-ez,ey-.620))
    op=empty('WangEyeOpen'+label,eye);sm=empty('WangEyeSmile'+label,eye)
    # Restrained opened eye, with a properly curved surface behind it.
    ell('WangEyeButton'+label,(0,0,0),(.026,.010,.034),op,black)
    ell('WangEyeGlint'+label,(-.006,-.009,.010),(.0055,.0025,.006),op,glint,24,16)
    pts=[]
    for i in range(33):
        a=math.pi*i/32; dx=.040*math.cos(a);dy=.028*math.sin(a)
        z=front(ex+dx,ey+dy)+.006-ez
        pts.append((dx,-z,dy))
    stroke('WangEyeCrescent'+label,pts,.0085,sm,black)
    for j in [0,-1]:ell('SmileRoundedEnd'+label+str(j),pts[j],(.0085,.0085,.0085),sm,black,20,12)
    brow=empty('WangBrow'+label,eye,(0,0,.060))
    bp=[(x,-.001,.005*(1-(x/.028)**2)) for x in np.linspace(-.028,.028,17)]
    stroke('WangBrowStitch'+label,bp,.0045,brow,grey)
    # Modelling file defaults to the smiling state.
    op.hide_render=True;op.hide_viewport=True;brow.hide_render=True;brow.hide_viewport=True

# Domed, two-part bill with a gently curved horizontal seam, no cone/pyramid.
beak=empty('WangBeak',head,(0,-front(0,.655),.655-.620))
def bill(name,upper=True):
    v=[];f=[];nr=24;na=64
    for j in range(nr+1):
        theta=math.pi*j/nr
        for i in range(na):
            a=2*math.pi*i/na; px=math.sin(theta)*math.cos(a);py=math.cos(theta);pz=math.sin(theta)*math.sin(a)
            # Blender z is height. Positive pz is the domed upper surface.
            zz=(.029 if upper else .004)*pz if pz>=0 else (.003 if upper else .023)*pz
            yy=-.032-.050*py
            if not upper:yy+=.006
            v.append((px*(.061 if upper else .056)*S,yy*S,(zz+(.005 if upper else -.004))*S))
    for j in range(nr):
        for i in range(na):
            a=j*na+i;b=j*na+(i+1)%na;f.append((a,b,b+na,a+na))
    return mesh(name,v,f,beak,gold if upper else billbottom,sub=1)
bill('Sculpted upper beak');bill('Sculpted lower beak',False)

# Substantial rounded feet with low dark soles and toes; planted root siblings.
for side,label in [(-1,'L'),(1,'R')]:
    foot=empty('WangFoot'+label,root,(side*.115,0,-.014))
    ell('WangFootSatin'+label,(0,-.022,.046),(.080,.104,.042),foot,gold)
    ell('WangFootHeel'+label,(0,.028,.055),(.065,.063,.042),foot,gold)
    ell('Dark rounded sole'+label,(0,-.022,.014),(.081,.105,.014),foot,rubber)
    empty('WangSole'+label,foot,(0,0,0))
    for x in [-.024,.024]:
        stroke('Gentle toe crease'+label+str(x),[(x,-.112,.036),(x,-.105,.048),(x,-.094,.056)],.0015,foot,billbottom)

# Unified broad exoshell: conforming dorsal cowl and continuous shoulder mantles.
steel=material('Satin machined titanium','#77899a',.47,.65)
vent=material('Deep recessed ceramic','#101923',.70,.10)
# Closed conforming annulus. The core is inside its 35mm well, not on a wheel.
vs=[];fs=[];rings=20;around=96
for j in range(rings+1):
    u=j/rings
    for i in range(around):
        a=2*math.pi*i/around;x=(.096+(.260*(1+.13*math.sin(a))-.096)*u)*math.cos(a);h=.535-.035*u+(.096+(.300-.096)*u)*math.sin(a)
        rx,rz,c=sample(h);rear=rz*math.sqrt(max(.03,1-(x/rx)**2))-c
        depth=rear+.003+.033*(1-u)**.7
        vs.append((x*S,depth*S,h*S))
for j in range(rings):
    for i in range(around):
        a=j*around+i;b=j*around+(i+1)%around;fs.append((a,b,b+around,a+around))
cowl=mesh('Conforming dorsal exoshell',vs,fs,body,navy,sub=1)
sol=cowl.modifiers.new('Rolled inset edges','SOLIDIFY');sol.thickness=.009*S
hub=empty('RecessedPropulsionCore',body,(0,.316,.535))
ell('Deep core iris',(0,-.003,0),(.093,.008,.093),hub,vent)
for r,m,th,d in [(.095,steel,.003,0),(.081,orange,.004,.011),(.058,navy,.006,.009),(.031,orange,.004,.011)]:
    stroke('Recessed core ring '+str(r),[(r*math.cos(a),d,r*math.sin(a)) for a in np.linspace(0,2*math.pi,97)],th,hub,m)
ell('Warm orange heart',(0,.011,0),(.025,.004,.025),hub,orange)
for i in range(8):
    a=i*math.pi/4;stroke('Engine aperture vane '+str(i),[(r*math.cos(a),.007,r*math.sin(a)) for r in [.043,.066]],.002,hub,steel)
empty('CoreLabel',body,(0,.318,.404))
# A single swept shell on each side bridges back, shoulder and natural flipper.
path=[(0,.055,.278,.735),(.2,.205,.251,.682),(.4,.318,.055,.552),(.65,.391,.014,.390),(.88,.416,.002,.260),(1,.400,.019,.185)]
def curve(u,side):
    k=next((i for i in range(len(path)-1) if u<=path[i+1][0]),len(path)-2);a=path[k];b=path[k+1];v=(u-a[0])/(b[0]-a[0]);p=path[max(0,k-1)];q=path[min(len(path)-1,k+2)];h=b[0]-a[0];out=[]
    for n in range(1,4):
        m0=(b[n]-p[n])/(b[0]-p[0]);m1=(q[n]-a[n])/(q[0]-a[0]);out.append((2*v**3-3*v*v+1)*a[n]+(v**3-2*v*v+v)*h*m0+(-2*v**3+3*v*v)*b[n]+(v**3-v*v)*h*m1)
    return Vector((side*out[0],out[1],out[2]))
for side,label in [(-1,'L'),(1,'R')]:
    pivot=(side*.286,.005,.557);wing=empty('WangWing'+label,body,pivot)
    vs=[];fs=[];rows=64;ar=32
    for j in range(rows+1):
        u=j/rows;c=curve(u,side);t=curve(min(1,u+.01),side)-curve(max(0,u-.01),side);t.normalize();axis=Vector((-t.z,0,t.x));axis.normalize()
        width=(.067*math.sin(math.pi*(.08+.92*u))**.6+.002);th=.015*math.sin(math.pi*(.08+.92*u))**.7+.002
        for i in range(ar):
            a=2*math.pi*i/ar;v=c+axis*width*math.cos(a)+Vector((0,th*math.sin(a),0));vs.append(tuple(v*S))
    for j in range(rows):
        for i in range(ar):
            a=j*ar+i;b=j*ar+(i+1)%ar;fs.append((a,b,b+ar,a+ar))
    fs.extend([tuple(reversed(range(ar))),tuple(rows*ar+i for i in range(ar))])
    shell=mesh('Continuous shoulder to flipper shell '+label,vs,fs,body,navy,sub=1);shell['flipperDeform']=label
    # Channels curve with the actual shell, not an independent floating stick.
    pts=[]
    for u in np.linspace(.14,.94,65):
        c=curve(float(u),side);c.y+=.018;pts.append(tuple(c))
    tr=stroke('Continuous cyan shoulder channel '+label,pts,.0022,body,cyan);tr['flipperDeform']=label
    pts=[]
    for u in np.linspace(.35,.98,49):
        c=curve(float(u),side);c.x+=side*.035*math.sin(math.pi*u);c.y+=.013;pts.append(tuple(c))
    edge=stroke('Warm sculpted outer seam '+label,pts,.0024,body,orange);edge['flipperDeform']=label
    # Broad segmented Scout vanes nest along the same natural flipper.
    for panel in range(3):
        joint=empty('ScoutJoint'+label+str(panel),wing,(side*.030,.012+panel*.006,-.010))
        vv=[];ff=[];rr=40;aa=24
        for j in range(rr+1):
            u=j/rr;cx=side*(.018+.110*math.sin(math.pi*.65*u));h=-.350*u;rear=.009+.008*math.sin(math.pi*u)
            width=(.048-panel*.008)*math.sin(math.pi*u)**.65+.001;th=.008*math.sin(math.pi*u)+.001
            for i in range(aa):
                a=2*math.pi*i/aa;vv.append(((cx+width*math.cos(a))*S,(rear+th*math.sin(a))*S,h*S))
        for j in range(rr):
            for i in range(aa):
                a=j*aa+i;b=j*aa+(i+1)%aa;ff.append((a,b,b+aa,a+aa))
        ff.extend([tuple(reversed(range(aa))),tuple(rr*aa+i for i in range(aa))])
        mesh('Aerodynamic Scout vane '+label+str(panel),vv,ff,joint,navy,sub=1)
        pts=[(side*(.018+.110*math.sin(math.pi*.65*u)),.020+.008*math.sin(math.pi*u),-.350*u) for u in np.linspace(.1,.93,45)]
        stroke('Scout vane energy inlay '+label+str(panel),pts,.0018,joint,cyan)
        if panel==0:empty('ScoutEmitter'+label,joint,(side*.116,.019,-.337))
    empty('GreetingTip'+label,wing,(side*.119,-.010,-.398))
    # Channels leave the recessed core and enter the same shoulder contours.
    pts=[]
    for u in np.linspace(0,1,40):
        x=side*(.060+.135*u);h=.600+.075*u;rx,rz,c=sample(h);rear=rz*math.sqrt(max(.03,1-(x/rx)**2))-c+.018
        pts.append((x,rear,h))
    stroke('Core to shoulder cyan channel '+label,pts,.0024,body,cyan)
# Contact markers describe real surface locations for deterministic animation tests.
empty('WangPackContact',body,(.06,.323,.485))
empty('HeadTapSurface',body,(0,.010,.960))
# Save editable model and a machine-readable, reproducible surface/rig contract.
for o in bpy.context.scene.objects:o.select_set(False)
root.select_set(True);bpy.context.view_layer.objects.active=root
bpy.context.scene['reference']='User supplied current four-view cyber penguin collage; image only visible in conversation'
bpy.context.scene['not_claimed']='No claim of exclusive copyright or rights in unknown upstream reference images'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/wangdoo-coherent.blend')
# glTF export includes expressions, whose visibility is controlled at runtime.
for o in bpy.context.scene.objects:o.hide_viewport=False;o.hide_render=False
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT+'/wangdoo-coherent.glb',export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_animations=False,export_materials='EXPORT')
# Blender flattens a zero-scaled parent's child scale during export. Collapse
# only the exported expression GROUPS afterwards; retain valid child geometry.
path=OUT+'/wangdoo-coherent.glb';raw=open(path,'rb').read()
json_len=struct.unpack_from('<I',raw,12)[0];gltf=json.loads(raw[20:20+json_len])
for n in gltf['nodes']:
    if n.get('name') in ['WangEyeOpenL','WangEyeOpenR','WangBrowL','WangBrowR']:n['scale']=[0,0,0]
j=json.dumps(gltf,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
rest=raw[20+json_len:];header=struct.pack('<4sII',b'glTF',2,20+len(j)+len(rest))
open(path,'wb').write(header+struct.pack('<I4s',len(j),b'JSON')+j+rest)
with open(OUT+'/model-contract.json','w') as f:json.dump({'scale':S,'profile':PROFILE,'headPivot':[0,.620*S,0],'faceForward':'+Z','bodyMesh':'WangHeroSurface','flippersFusedToBody':True,'backCoreProtrusionMetres':0.035,'scoutPanelsIntegrated':True,'continuousSkin':True,'defaultExpression':'happy','skinTexture':'original vertex colours','referenceImageLocalFileAvailable':False,'source':'scripts/call/build_character.py','boundsNominal':[.88,.960*S,.70],'upperDome':{'fromY':.700,'centreY':.680,'radiusY':.280,'radiusX':.326,'radiusDepth':.278},'contactPad':[.081,.46,-.335]},f,indent=2)
print('NEW CONTINUOUS HERO V2 MESH AND EDITABLE BLENDER PROJECT EXPORTED')
