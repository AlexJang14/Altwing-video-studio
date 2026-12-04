"""Wangdoo Hero V2: new connected, sculpted surface, not the legacy sphere rig.
Blender 4.3.2, metres; export glTF +Y up, +Z face. No external textures/assets.
"""
import bpy, bmesh, math, json, os, struct
import numpy as np
from mathutils import Vector

OUT = os.path.abspath('public/hero-v2')
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
S = .94
PROFILE = [
    [.085,.050,.050,.010],[.110,.200,.150,.010],
    [.180,.305,.240,.015],[.280,.357,.288,.025],
    [.380,.358,.292,.018],[.480,.326,.274,.005],
    [.550,.303,.260,-.001],[.610,.317,.270,-.004],
    [.700,.324,.278,-.008],[.780,.305,.263,-.010],
    [.840,.266,.232,-.010],[.880,.219,.191,-.010],
    [.915,.158,.139,-.010],[.940,.094,.083,-.010],
    [.950,.050,.044,-.010],[.955,.001,.001,-.010]]

def sample(y):
    if y>=.700:
        q=math.sqrt(max(.000001,1-((y-.680)/.280)**2))
        return [.326*q,.278*q,-.010]
    k = next((i for i in range(len(PROFILE)-1) if y <= PROFILE[i+1][0]), len(PROFILE)-2)
    a,b = PROFILE[k:k+2]; u = max(0,min(1,(y-a[0])/(b[0]-a[0])))
    p=PROFILE[max(0,k-1)]; q=PROFILE[min(len(PROFILE)-1,k+2)]
    h=b[0]-a[0]; out=[]
    for n in range(1,4):
        m0=(b[n]-p[n])/(b[0]-p[0]); m1=(q[n]-a[n])/(q[0]-a[0])
        out.append((2*u**3-3*u*u+1)*a[n]+(u**3-2*u*u+u)*h*m0+(-2*u**3+3*u*u)*b[n]+(u**3-u*u)*h*m1)
    return out

def cheek(x,y):
    return .018*(math.exp(-((x-.140)/.083)**2-((y-.640)/.077)**2)+math.exp(-((x+.140)/.083)**2-((y-.640)/.077)**2))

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

grey=material('Hero satin grey lavender','#918899',.61)
ivory=material('Hero warm ivory','#f5f0e8',.57)
navy=material('Wing satin navy enamel','#26384d',.38,.28)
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
root=empty('WangdooHeroV2'); body=empty('WangBody',root)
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

# Connected closed quad surface with feathered white face and belly in one UV map.
N=96; H=96; verts=[];uv=[];faces=[]
for j in range(H+1):
    y=.085+(.960-.085)*j/H; rx,rz,c=sample(y)
    for i in range(N+1):
        phi=-math.pi+2*math.pi*i/N; x=rx*math.sin(phi)
        z=c+rz*math.cos(phi)+cheek(x,y)*max(0,math.cos(phi))**4
        verts.append((x*S,-z*S,y*S)); uv.append((i/N,j/H))
for j in range(H):
    for i in range(N):
        a=j*(N+1)+i; faces.append((a,a+1,a+N+2,a+N+1))
faces.extend([tuple(reversed(range(N))),tuple(H*(N+1)+i for i in range(N))])
skin=mesh('WangHeroSurface',verts,faces,body,grey,uv,1)
# Weld the coincident UV seam before subdivision; UV loop coordinates remain split.
bm=bmesh.new();bm.from_mesh(skin.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(skin.data);bm.free();skin.data.update()
skin['deformation']='Continuous weighted head/neck bend; base positions and normals retained'

W=2048; T=2048
phi=np.linspace(-math.pi,math.pi,W,dtype=np.float32)[None,:]
ys=np.linspace(.085,.960,T,dtype=np.float32)[:,None]
rxs=np.array([sample(float(y))[0] for y in ys[:,0]],dtype=np.float32)[:,None]
xx=rxs*np.sin(phi); cosine=np.broadcast_to(np.cos(phi),(T,W))
def smooth(a,b,x):
    v=np.clip((x-a)/(b-a),0,1); return v*v*(3-2*v)
belly=(1-smooth(.87,1.02,(xx/.340)**2+((ys-.305)/.340)**2))*smooth(.08,.15,cosine)
face=np.maximum(np.exp(-(((xx-.128)/.127)**2+((ys-.694)/.164)**2)**3),np.exp(-(((xx+.128)/.127)**2+((ys-.694)/.164)**2)**3))
face=smooth(.24,.37,face)*smooth(.40,.48,cosine)
chin=(1-smooth(.86,1.03,(xx/.245)**2+((ys-.565)/.130)**2))*smooth(.35,.42,cosine)
white=np.maximum(np.maximum(belly,face),chin)
pixels=np.empty((T,W,4),dtype=np.float32)
g=np.array(color('#918899')); w=np.array(color('#f5f0e8'))
pixels[:,:,:3]=g[None,None,:]*(1-white[:,:,None])+w[None,None,:]*white[:,:,None]
blush=(np.exp(-((xx-.193)/.040)**2-((ys-.646)/.022)**2)+np.exp(-((xx+.193)/.040)**2-((ys-.646)/.022)**2))*smooth(.35,.55,cosine)*.48
pixels[:,:,:3]=pixels[:,:,:3]*(1-blush[:,:,None])+np.array(color('#efb9a3'))[None,None,:]*blush[:,:,None]
pixels[:,:,:3]=np.where(pixels[:,:,:3]<=.0031308,pixels[:,:,:3]*12.92,1.055*np.power(pixels[:,:,:3],1/2.4)-.055)
pixels[:,:,3]=1
im=bpy.data.images.new('Wangdoo original painted face and belly',width=W,height=T,alpha=True)
im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(pixels.ravel());im.filepath_raw=OUT+'/hero-surface.png';im.file_format='PNG';im.save()
# Read the encoded PNG as sRGB for both Blender and glTF; do not double-gamma.
im=bpy.data.images.load(OUT+'/hero-surface.png',check_existing=False);im.colorspace_settings.name='sRGB';im.pack()
skinmat=grey.copy();skinmat.name='Hero continuous satin skin, original UV colour'
tex=skinmat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
skinmat.node_tree.links.new(tex.outputs['Color'],skinmat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
skin.data.materials[0]=skinmat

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

# Face elements follow WangHead; sculpted onto the actual new continuous surface.
for side,label in [(-1,'L'),(1,'R')]:
    ex=side*.117;ey=.715;ez=front(ex,ey)+.004
    eye=empty('WangEye'+label,head,(ex,-ez,ey-.620))
    op=empty('WangEyeOpen'+label,eye);sm=empty('WangEyeSmile'+label,eye)
    # Restrained opened eye, with a properly curved surface behind it.
    ell('WangEyeButton'+label,(0,0,0),(.022,.010,.029),op,black)
    ell('WangEyeGlint'+label,(-.006,-.009,.010),(.0055,.0025,.006),op,glint,24,16)
    pts=[]
    for i in range(33):
        a=math.pi*i/32; dx=.033*math.cos(a);dy=.024*math.sin(a)
        z=front(ex+dx,ey+dy)+.006-ez
        pts.append((dx,-z,dy))
    stroke('WangEyeCrescent'+label,pts,.0078,sm,black)
    for j in [0,-1]:ell('SmileRoundedEnd'+label+str(j),pts[j],(.0078,.0078,.0078),sm,black,20,12)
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
            yy=-.040-.061*py
            if not upper:yy+=.006
            v.append((px*(.070 if upper else .064)*S,yy*S,(zz+(.005 if upper else -.004))*S))
    for j in range(nr):
        for i in range(na):
            a=j*na+i;b=j*na+(i+1)%na;f.append((a,b,b+na,a+na))
    return mesh(name,v,f,beak,gold if upper else billbottom,sub=1)
bill('Sculpted upper beak');bill('Sculpted lower beak',False)

# Substantial rounded feet with low dark soles and toes; planted root siblings.
for side,label in [(-1,'L'),(1,'R')]:
    foot=empty('WangFoot'+label,root,(side*.115,0,-.014))
    ell('WangFootSatin'+label,(0,-.030,.051),(.094,.126,.047),foot,gold)
    ell('WangFootHeel'+label,(0,.028,.055),(.078,.075,.048),foot,gold)
    ell('Dark rounded sole'+label,(0,-.030,.016),(.095,.126,.016),foot,rubber)
    empty('WangSole'+label,foot,(0,0,0))
    for x in [-.030,.030]:
        stroke('Gentle toe crease'+label+str(x),[(x,-.139,.043),(x,-.133,.054),(x,-.121,.063)],.0015,foot,billbottom)

# Curved plush flippers with conforming, swept navy shells. No flat plates.
for side,label in [(-1,'L'),(1,'R')]:
    wing=empty('WangWing'+label,body,(side*.258,.010,.535))
    verts=[];faces=[];rows=40;around=40
    def wingpoint(u,a,expand=0):
        width=(.080*math.sin(math.pi*u)**.65+.003)*(1+expand)
        depth=(.030*math.sin(math.pi*u)**.6+.002)*(1+expand)
        cx=side*(.020+.195*math.sin(math.pi*.65*u)); cy=-.012-.035*u;cz=-.325*u
        return ((cx+side*width*math.cos(a))*S,(cy+depth*math.sin(a))*S,cz*S)
    for j in range(rows+1):
        for i in range(around):verts.append(wingpoint(j/rows,2*math.pi*i/around))
    for j in range(rows):
        for i in range(around):
            a=j*around+i;b=j*around+(i+1)%around
            faces.append((a,a+around,b+around,b) if side<0 else (a,b,b+around,a+around))
    fl=mesh('WangFlipper'+label,verts,faces,wing,navy,sub=1)
    # The top/front arc is a separate precisely conforming shell, blended edges.
    vv=[];ff=[];rr=36;aa=24
    for j in range(rr+1):
        u=.045+.91*j/rr
        for i in range(aa+1):
            a=math.pi+math.pi*i/aa
            vv.append(wingpoint(u,a,.065))
    for j in range(rr):
        for i in range(aa):
            a=j*(aa+1)+i;ff.append((a,a+aa+1,a+aa+2,a+1) if side<0 else (a,a+1,a+aa+2,a+aa+1))
    ar=mesh('Swept navy armour'+label,vv,ff,wing,navy,sub=1)
    so=ar.modifiers.new('Rounded shell thickness','SOLIDIFY');so.thickness=.003*S
    # Restrained warm edging and cyan node/trace are physically on the shell.
    pts=[tuple(c/S for c in wingpoint(.08+.84*i/40,math.pi, .08)) for i in range(41)]
    stroke('Warm armour seam'+label,pts,.0028,wing,orange)
    pts=[tuple(c/S for c in wingpoint(.22+.52*i/32,math.pi*1.52,.085)) for i in range(33)]
    stroke('Cyan flipper trace'+label,pts,.0018,wing,cyan)
    u=.74;cx=side*(.020+.195*math.sin(math.pi*.65*u));cz=-.325*u
    ring=[]
    for a in np.linspace(0,2*math.pi,49):
        xx=cx+.017*math.cos(a);zz=cz+.017*math.sin(a);uu=-zz/.325
        center=side*(.020+.195*math.sin(math.pi*.65*uu))
        width=.080*math.sin(math.pi*uu)**.65+.003
        depth=(.030*math.sin(math.pi*uu)**.6+.002)*1.10
        yy=-.012-.035*uu-depth*math.sqrt(max(.01,1-((xx-center)/width)**2))-.003
        ring.append((xx,yy,zz))
    stroke('Circular cyan flipper node'+label,ring,.0028,wing,cyan)

# Integrated circular upper-back mechanism. The deployable Wing kit adds iris.
hub=empty('HeroCircularBackMount',body,(0,.244,.487))
ell('Flush curved back shell',(0,.003,0),(.174,.062,.183),hub,navy)
ell('Round propulsion well',(0,.055,0),(.114,.031,.114),hub,rubber)
for radius,mat,r in [(.117,orange,.0035),(.131,navy,.005)]:
    stroke('Circular propulsion ring'+str(radius),[(radius*math.cos(a),.080,radius*math.sin(a)) for a in np.linspace(0,2*math.pi,97)],r,hub,mat)
ell('Back propulsion core',(0,.084,0),(.073,.009,.073),hub,rubber)
ell('Amber propulsion lens',(0,.096,0),(.037,.007,.037),hub,orange)
# Real small inspection/contact pad preserves the existing careful pack check.
ell('Circular inspection pad',(.081/S,.329/S-.244,.46/S-.487),(.019,.010,.019),hub,navy)
empty('WangPackContact',body,(.081,.335,.46),scaled=False)

# Save editable model and a machine-readable, reproducible surface/rig contract.
for o in bpy.context.scene.objects:o.select_set(False)
root.select_set(True);bpy.context.view_layer.objects.active=root
bpy.context.scene['reference']='User supplied current four-view cyber penguin collage; image only visible in conversation'
bpy.context.scene['not_claimed']='No claim of exclusive copyright or rights in unknown upstream reference images'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/wangdoo-hero-v2.blend')
# glTF export includes expressions, whose visibility is controlled at runtime.
for o in bpy.context.scene.objects:o.hide_viewport=False;o.hide_render=False
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT+'/wangdoo-hero-v2.glb',export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_animations=False,export_materials='EXPORT')
# Blender flattens a zero-scaled parent's child scale during export. Collapse
# only the exported expression GROUPS afterwards; retain valid child geometry.
path=OUT+'/wangdoo-hero-v2.glb';raw=open(path,'rb').read()
json_len=struct.unpack_from('<I',raw,12)[0];gltf=json.loads(raw[20:20+json_len])
for n in gltf['nodes']:
    if n.get('name') in ['WangEyeOpenL','WangEyeOpenR','WangBrowL','WangBrowR']:n['scale']=[0,0,0]
j=json.dumps(gltf,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
rest=raw[20+json_len:];header=struct.pack('<4sII',b'glTF',2,20+len(j)+len(rest))
open(path,'wb').write(header+struct.pack('<I4s',len(j),b'JSON')+j+rest)
with open(OUT+'/model-contract.json','w') as f:json.dump({'scale':S,'profile':PROFILE,'headPivot':[0,.620*S,0],'faceForward':'+Z','bodyMesh':'WangHeroSurface','continuousSkin':True,'defaultExpression':'happy','skinTexture':'hero-surface.png','referenceImageLocalFileAvailable':False,'source':'scripts/hero-v2/build_character.py','boundsNominal':[.72,.960*S,.66],'upperDome':{'fromY':.700,'centreY':.680,'radiusY':.280,'radiusX':.326,'radiusDepth':.278},'contactPad':[.081,.46,-.335]},f,indent=2)
print('NEW CONTINUOUS HERO V2 MESH AND EDITABLE BLENDER PROJECT EXPORTED')
