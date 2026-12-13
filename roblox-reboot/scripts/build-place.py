"""Build original Roblox geometry with Rojo and wire real R15 instance references.
No Studio render, asset upload, paid service or live AltWing operation occurs.
"""
from pathlib import Path
import json,math,subprocess,xml.etree.ElementTree as ET,hashlib,os,shutil
P=Path(__file__).resolve().parents[1];R=P.parent;W=P/'build';G=P/'generated';G.mkdir(exist_ok=True)
def tool(name,fallback):
 value=os.environ.get(name.upper())or shutil.which(name)or(fallback if Path(fallback).is_file()else None)
 if not value:raise SystemExit('Install '+name+' and add it to PATH, or set '+name.upper()+'. See README.md.')
 return value
LUAU=tool('luau','/tmp/altwing-roblox-tools/luau/luau');ROJO=tool('rojo','/tmp/altwing-roblox-tools/rojo/rojo')
data=json.loads(subprocess.check_output([LUAU,str(P/'tests/export-data.luau')],cwd=R,text=True));(G/'animation-samples.json').write_text(json.dumps(data,indent=2)+'\n')
def lua(v):
 if v is None:return'nil'
 if isinstance(v,bool):return str(v).lower()
 if isinstance(v,(float,int)):return repr(v)
 if isinstance(v,str):return json.dumps(v,ensure_ascii=False)
 if isinstance(v,list):return'{'+','.join(lua(x)for x in v)+'}'
 return'{'+','.join('['+lua(k)+']='+lua(x)for k,x in v.items())+'}'
def rgb(h):return[int(h[i:i+2],16)/255 for i in (1,3,5)]
C={'pearl':'#F1EEDB','teal':'#36B5B8','gold':'#E6BB65','lavender':'#B8A3DD','navy':'#234863','blue':'#397A9E','dark':'#172F43','cyan':'#45D9FF','white':'#F7F6EF','orange':'#FA9C56','black':'#111722','gray':'#A8B3BA'}
layout=[];labels=[];tree={'$className':'Model'};groups={}
def group(name,origin=(0,0,0)):
 m={'$className':'Model'};tree[name]=m;groups[name]=m
 part(name,'Pivot',origin,(.04,.04,.04),'black',solid=False,trans=1)
 return m
def part(g,name,p,size,color='pearl',angle=(0,0,0),material='SmoothPlastic',shape='Block',solid=True,trans=0):
 props={'Anchored':True,'CanCollide':solid,'CanTouch':False,'CanQuery':solid,'CastShadow':solid,'Position':list(p),'Size':list(size),'Color':rgb(C.get(color,color)),'Orientation':list(angle),'Material':material,'Transparency':trans}
 if shape!='Block':props['Shape']=shape
 node={'$className':'Part','$properties':props};groups[g][name]=node
 layout.append({'group':g,'name':name,'p':list(p),'size':list(size),'angle':list(angle),'solid':solid,'shape':shape,'color':props['Color']})
 return node
def label(g,name,p,size,text,normal=(0,0,1),color='navy',bg='pearl'):
 angle=(0,180,0)if normal==(0,0,1)else(0,90,0)if normal==(-1,0,0)else(0,-90,0)if normal==(1,0,0)else(0,0,0)
 node=part(g,name,p,size,bg,angle=angle,solid=False)
 node['Sign']={'$className':'SurfaceGui','$properties':{'Face':'Front','AlwaysOnTop':False,'SizingMode':'PixelsPerStud','PixelsPerStud':75,'LightInfluence':0},'Text':{'$className':'TextLabel','$properties':{'Size':{'UDim2':[[1,0],[1,0]]},'BackgroundTransparency':1,'Text':text,'TextColor3':rgb(C.get(color,color)),'Font':'GothamBold','TextScaled':True,'TextWrapped':True}}}
 labels.append({'group':g,'name':name,'text':text})
 return node
def module(g,p,color,index=0,scale=1):
 x,y,z=p;kind=index%4
 part(g,f'Module{index}Core',p,(.52*scale,.65*scale,.26*scale),color,shape='Ball',solid=False)
 for s in [-1,1]:
  if kind==0:size=(.85,.44,.18);sh='Ball'
  elif kind==1:size=(.70,.55,.20);sh='Block'
  elif kind==2:size=(1.0,.24,.20);sh='Block'
  else:size=(.64,.72,.18);sh='Ball'
  part(g,f'Module{index}Panel{s}',(x+s*.52*scale,y,z),tuple(v*scale for v in size),color,angle=(0,0,s*(12 if kind==1 else 0)),shape=sh,solid=False)

group('Space')
for name,p,size in [('Back',(0,70,-260),(600,600,1)),('Left',(-300,70,0),(1,600,600)),('Right',(300,70,0),(1,600,600)),('Top',(0,300,0),(600,1,600)),('Bottom',(0,-100,0),(600,1,600)),('Front',(0,70,270),(600,600,1))]:part('Space',name,p,size,'#050B18',solid=False)
part('Space','OriginalBluePlanet',(-65,15,-95),(76,76,76),'blue',shape='Ball',solid=False)
part('Space','PlanetIceCap',(-65,42,-95),(52,20,53),'pearl',shape='Ball',solid=False)
for i in range(90):
 x=((i*67)%281)-140;y=20+((i*41)%125);z=-120-((i*29)%100)
 part('Space',f'Star{i}',(x,y,z),(.12,.12,.12),'white',material='Neon',shape='Ball',solid=False)
group('Welcome')
part('Welcome','FloatingFoundation',(0,-1,9),(30,2,37),'navy')
part('Welcome','WelcomeFloor',(0,-.35,9),(18,.7,34),'pearl')
for s in [-1,1]:
 part('Welcome',f'FriendlyWall{s}',(s*9,5.5,8),(.6,11,32),'teal')
 part('Welcome',f'OuterPod{s}',(s*15,3.7,8),(8,8,18),'lavender')
 part('Welcome',f'OuterWindow{s}',(s*15,5.5,17.1),(5,3,.3),'cyan',material='SmoothPlastic')
 for z in [18,10,2,-4]:
  part('Welcome',f'GoldColumn{s}_{z}',(s*8.3,5.4,z),(.40,10.8,.60),'gold')
 for k,z in enumerate([13,7,1]):module('Welcome',(s*7.7,6.8,z),['gold','cyan','lavender'][k],1000+(0 if s<0 else 10)+k,1.4)
part('Welcome','Ceiling',(0,11.3,8),(18,.5,32),'white')
for z in [19,10,1]:part('Welcome',f'CeilingLight{z}',(0,10.95,z),(10,.08,.6),'white',material='Neon',solid=False)
label('Welcome','Promise',(0,12.4,25.5),(15,1.5,.22),'FIND YOUR PERFECT WING.',color='navy')
label('Welcome','InteriorPromise',(0,8.9,-4),(15,1.4,.22),'FIND YOUR PERFECT WING.',color='navy')
label('Welcome','DockName',(0,2.4,26.3),(9,1.3,.25),'WING MATCHING STATION',bg='navy',color='pearl')
group('Gate')
for s in [-1,1]:part('Gate',f'Post{s}',(s*6.8,4.8,-7),(1.5,9.6,.9),'gold')
part('Gate','Lintel',(0,9.8,-7),(15.1,.8,1.0),'teal')
label('Gate','SignalLabel',(0,8.7,-6.5),(9,1,.2),'SIGNAL ROOM · LOCKED',color='navy')
for s in [-1,1]:
 name='GateLeft'if s<0 else'GateRight';group(name,(s*3,4.3,-7));part(name,'Panel',(s*3,4.3,-7),(6,8.6,.44),'teal');part(name,'Edge',(s*.18,4.3,-6.75),(.25,8,.08),'cyan',material='Neon',solid=False)
group('HiddenControl',(5.78,3.7,-5.2));part('HiddenControl','Plinth',(5.97,2,-5.2),(.55,4,1.7),'navy')
label('HiddenControl','Release',(5.78,3.7,-5.2),(1.1,1.0,.24),'RELEASE',normal=(-1,0,0),bg='gold',color='navy')
group('SecurityCamera',(6.7,8.4,-6.6));part('SecurityCamera','Mount',(6.7,9.2,-6.6),(.35,1.6,.35),'navy');part('SecurityCamera','Camera',(6.7,8.4,-6.6),(1.15,.7,.8),'black');part('SecurityCamera','Eye',(6.7,8.4,-6.15),(.3,.3,.12),'cyan',material='Neon',solid=False)
group('Corridor')
part('Corridor','Floor',(0,-.35,-20.5),(18,.7,27),'blue');part('Corridor','Roof',(0,11,-20.5),(18,.5,27),'dark')
part('Corridor','LeftWall',(-9,5.3,-20.5),(.5,10.6,27),'navy')
for name,z,length in [('RightFront',-13.5,13),('RightRear',-29,10)]:part('Corridor',name,(9,5.3,z),(.5,10.6,length),'navy')
part('Corridor','BaySill',(9,1.2,-22),(.5,2.4,4),'navy');part('Corridor','BayHeader',(9,9,-22),(.5,4,4),'dark')
for i,z in enumerate([-10,-15,-20,-25,-30]):
 part('Corridor',f'Lamp{i}',(0,10.6,z),(9,.12,.6),'white',material='Neon',solid=False)
 for s in [-1,1]:part('Corridor',f'Rail{i}_{s}',(s*8.68,1.4,z),(.10,.17,4.4),'cyan',material='Neon',solid=False)
part('Corridor','SharedCover',(-2.0,3,-18.6),(7.8,6,.72),'navy')
for x in [-5.7,1.7]:part('Corridor','CoverGold'+str(x),(x,3,-18.15),(.2,5.7,.10),'gold',solid=False)
group('BayDoor',(9,4.6,-22));part('BayDoor','Panel',(9,4.6,-22),(.5,4.2,4),'blue')
group('Drone',(11.8,4.6,-22));part('Drone','Body',(11.8,4.6,-22),(2.1,.8,1.3),'gray');part('Drone','Eye',(11.8,4.6,-21.27),(.4,.3,.12),'orange',material='Neon',solid=False)
for side in [-1,1]:part('Drone','Fin'+str(side),(11.8+side*1.45,4.55,-22),(.9,.28,.95),'dark',solid=False)
group('SignalRoom')
part('SignalRoom','Floor',(0,-.35,-41.5),(18,.7,15),'blue');part('SignalRoom','Ceiling',(0,11.0,-41.5),(18,.5,15),'dark')
for side in [-1,1]:part('SignalRoom','Wall'+str(side),(side*9,5.4,-41.5),(.5,10.8,15),'navy')
part('SignalRoom','BackLeft',(-4.5,5.4,-49),(9,10.8,.5),'navy');part('SignalRoom','CaptiveBack',(4.5,5.4,-49.5),(9,10.8,.5),'dark')
part('SignalRoom','CaptiveGlass',(4.6,4.4,-44.5),(8.4,8.8,.12),'cyan',material='Glass',trans=.75)
for x in [.4,8.8]:part('SignalRoom','GlassFrame'+str(x),(x,4.4,-44.45),(.18,8.8,.24),'pearl')
label('SignalRoom','CaptiveWarning',(4.6,8.6,-44.35),(8.8,1.05,.12),"DON'T LET IT CHOOSE.",color='gold',bg='dark')
for i,z in enumerate([-36,-41,-47]):part('SignalRoom','Lamp'+str(i),(0,10.6,z),(8,.1,.6),'white',material='Neon',solid=False)
for s in [-1,1]:
 name='SignalLeft'if s<0 else'SignalRight';group(name,(s*12,4.5,-34));part(name,'Panel',(s*12,4.5,-34),(9,9,.45),'navy')
group('EmergencyControls')
part('EmergencyControls','Panel',(-8.87,3.8,-43.6),(.18,3.8,3.3),'dark')
label('EmergencyControls','Stop',(-8.72,4.45,-43.6),(.75,.7,.24),'STOP',normal=(1,0,0),bg='gold',color='black')
label('EmergencyControls','A',(-8.72,3.75,-43.0),(.70,.70,.24),'A',normal=(1,0,0),bg='cyan',color='black')
label('EmergencyControls','B',(-8.72,3.75,-44.2),(.70,.70,.24),'B',normal=(1,0,0),bg='gold',color='black')
label('EmergencyControls','Title',(-8.72,5.7,-43.6),(2.4,.7,.1),'EMERGENCY',normal=(1,0,0),color='pearl',bg='navy')
group('Magnet',(.25,9.4,-39.5))
for i in range(24):
 a=2*math.pi*i/24;part('Magnet',f'Ring{i}',(.25,9.4+1.8*math.cos(a),-39.5+1.8*math.sin(a)),(.18,.49,.18),'gray',angle=(math.degrees(a),0,0),solid=True)
part('Magnet','Core',(.25,11.3,-39.5),(.8,.6,.8),'dark')
part('SignalRoom','MagnetGuide',(.25,6.4,-39.5),(.16,8.8,.16),'gold',solid=False)
group('Replacement',(3.8,6.7,-39.5));module('Replacement',(3.8,6.7,-39.5),'gray',2000,1.4)

group('Factory')
# The rising camera crosses a real6x6 floor opening, not a solid plane.
part('Factory','FloorLeft',(-12.5,23.6,-62),(19,.8,38),'dark');part('Factory','FloorRight',(12.5,23.6,-62),(19,.8,38),'dark');part('Factory','FloorRear',(0,23.6,-65),(6,.8,32),'dark')
for s in [-1,1]:part('Factory','SideWall'+str(s),(s*22,31.5,-62),(.7,15,38),'navy')
part('Factory','RearWall',(0,31.5,-81),(44,15,.7),'navy');part('Factory','Roof',(0,39,-62),(44,.7,38),'dark')
for i,z in enumerate([-50,-60,-70,-78]):part('Factory','Lamp'+str(i),(0,38.6,z),(28,.15,.7),'white',material='Neon',solid=False)
colors=['cyan','gold','lavender','teal','orange','pearl'];n=0
for row in range(5):
 y=26.5+row*2.35
 for col in range(17):
  x=(col-8)*2.45
  if row in [0,1]and abs(x)<3.2:continue
  module('Factory',(x,y,-80.25),colors[n%len(colors)],n,.95);n+=1
  if col==0:part('Factory','RearShelf'+str(row),(0,y-.58,-80.0),(43,.12,1.1),'pearl',solid=False)
for s in [-1,1]:
 for row in range(5):
  for col in range(12):
   # Side inventory uses slim original block silhouettes, rotated to face aisle.
   x=s*21.4;z=-49.5-col*2.55;y=26.5+row*2.35
   part('Factory',f'SideCore{n}',(x,y,z),(.25,.60,.50),colors[n%6],shape='Ball',solid=False)
   for dz in [-.50,.50]:part('Factory',f'SidePanel{n}_{dz}',(x,y,z+dz),(.18,.45,.85),colors[n%6],shape='Ball',solid=False)
   n+=1
group('FactoryPress',(0,30.5,-67));part('FactoryPress','PressHead',(0,30.5,-67),(5,.8,4),'pearl')
for x in [-3.0,3.0]:part('Factory','PressPost'+str(x),(x,28,-67),(.5,8,.5),'gold')
part('Factory','Conveyor',(0,25.8,-70),(5,.5,15),'blue')
group('FactoryInput',(0,26.8,-67));module('FactoryInput',(0,26.8,-67),'orange',3000,1.1)
group('FactoryOutput',(0,26.8,-70));module('FactoryOutput',(0,26.8,-70),'gray',3001,1.1)
for row in range(8):
 for col in range(6):module('Factory',(-8+col*2.5,24.7,-51-row*2.3),'gray',4000+row*6+col,.85)
label('Factory','StandardSign',(8,32,-80.2),(15,1.2,.2),'ONE STANDARD WING.',color='pearl',bg='dark')
group('ReservedSlot')
for side in [-1,1]:part('ReservedSlot','Side'+str(side),(side*2.9,28.5,-79.5),(.18,4.5,.25),'gold',material='Neon',solid=False)
for y in [26.25,30.75]:part('ReservedSlot','Horizontal'+str(y),(0,y,-79.5),(5.8,.18,.25),'gold',material='Neon',solid=False)
for x in [-.9,.9]:part('ReservedSlot','Contact'+str(x),(x,28.5,-79.45),(.24,.24,.18),'gray',shape='Ball',solid=False)
label('ReservedSlot','Nameplate',(0,25.75,-79.2),(5.8,.85,.18),'WANGDOO',color='gold',bg='dark')

# Original R15 NPC with properly named joints and an opaque helmet.
rig={'$className':'Model'}
for name,d in data['parts'].items():
 color='black'if name in ['Head','LeftHand','RightHand','LeftFoot','RightFoot']else'#202B36'
 props={'Position':d['p'],'Size':d['size'],'Color':rgb(C.get(color,color)),'Material':'SmoothPlastic','Anchored':name=='HumanoidRootPart','CanCollide':False,'CanTouch':False,'CanQuery':False,'Massless':name!='HumanoidRootPart','RootPriority':127 if name=='HumanoidRootPart'else-127,'Transparency':1 if name=='HumanoidRootPart'else 0}
 if name=='Head':props['Shape']='Ball'
 rig[name]={'$className':'Part','$properties':props}
for j in data['joints']:rig[j['parent']][j['name']]={'$className':'Motor6D'}
rig['Humanoid']={'$className':'Humanoid','$properties':{'RigType':'R15','AutoRotate':False,'EvaluateStateMachine':False,'BreakJointsOnDeath':False,'DisplayDistanceType':'None'},'Animator':{'$className':'Animator'}}
rig['CyanVisor']={'$className':'Part','$properties':{'Position':[0,5.48,-.68],'Size':[1.02,.065,.06],'Color':rgb(C['cyan']),'Material':'Neon','Anchored':False,'CanCollide':False,'Massless':True},'VisorWeld':{'$className':'WeldConstraint'}}
rig['AltWingShoulder']={'$className':'Part','$properties':{'Position':[-1.35,4.06,-.415],'Size':[.56,.38,.04],'Color':rgb(C['black']),'Material':'SmoothPlastic','Anchored':False,'CanCollide':False,'Massless':True},'BadgeWeld':{'$className':'WeldConstraint'},'Insignia':{'$className':'SurfaceGui','$properties':{'Face':'Front','PixelsPerStud':180,'SizingMode':'PixelsPerStud','LightInfluence':0},'Text':{'$className':'TextLabel','$properties':{'Size':{'UDim2':[[1,0],[1,0]]},'BackgroundTransparency':1,'Text':'ALTWING','Font':'GothamBold','TextScaled':True,'TextColor3':rgb(C['gold'])}}}}
(G/'world-layout.json').write_text(json.dumps({'parts':layout,'labels':labels,'inventoryModules':n,'grayOutputProps':48,'fictionalSceneObjectsNotImpactStatistics':True},indent=2)+'\n')
(G/'r15-definition.json').write_text(json.dumps({'parts':data['parts'],'joints':data['joints']},indent=2)+'\n')
(P/'src/ReplicatedStorage/AltWing/AssetData.luau').write_text('return '+lua(json.loads((P/'assets/asset-manifest.json').read_text()))+'\n')
visitor=[{'p':[s*5.4,0,z],'yaw':0,'scale':.72}for z in [12,5,-2]for s in [-1,1]]
(P/'src/ReplicatedStorage/AltWing/SceneData.luau').write_text('return '+lua({'visitors':visitor,'fictionalInventoryModules':n,'grayOutputProps':48})+'\n')
project={'name':'AltWingThePerfectWingRoblox','tree':{'$className':'DataModel','Workspace':{'$className':'Workspace','$properties':{'Gravity':196.2,'StreamingEnabled':False},'AltWingWorld':tree},'Lighting':{'$className':'Lighting','$properties':{'ClockTime':0,'Brightness':2.2,'GlobalShadows':True,'Ambient':rgb('#8EACC2'),'OutdoorAmbient':rgb('#748DA9'),'ExposureCompensation':.15,'FogEnd':10000}},'ReplicatedStorage':{'$className':'ReplicatedStorage','AltWing':{'$className':'Folder','$path':'src/ReplicatedStorage/AltWing','Assets':{'$className':'Folder','AstronautR15':rig}}},'StarterPlayer':{'$className':'StarterPlayer','StarterPlayerScripts':{'$className':'StarterPlayerScripts','$path':'src/StarterPlayer/StarterPlayerScripts'}},'ServerScriptService':{'$className':'ServerScriptService','$path':'src/ServerScriptService'}}}
(P/'default.project.json').write_text(json.dumps(project,indent=2)+'\n')
subprocess.run([ROJO,'build',str(P/'default.project.json'),'-o',str(P/'AltWing-The-Perfect-Wing-Roblox.rbxlx')],cwd=R,check=True)
path=P/'AltWing-The-Perfect-Wing-Roblox.rbxlx';xml=ET.parse(path);root=xml.getroot()
def prop(item,name):return next((x for x in item.find('Properties')if x.get('name')==name),None)
def named(item):
 p=prop(item,'Name');return p.text if p is not None else None
model=next(i for i in root.iter('Item')if i.get('class')=='Model'and named(i)=='AstronautR15')
parts={named(i):i for i in model.findall('Item')if i.get('class')=='Part'}
def ref(item,name,target):
 props=item.find('Properties');old=prop(item,name)
 if old is not None:props.remove(old)
 ET.SubElement(props,'Ref',name=name).text=target.get('referent')
def coord(props,name,p,q=(0,0,0,1)):
 x,y,z,w=q;values=[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]
 node=ET.SubElement(props,'CoordinateFrame',name=name)
 for k,v in zip(['X','Y','Z','R00','R01','R02','R10','R11','R12','R20','R21','R22'],list(p)+values):ET.SubElement(node,k).text=str(v)
ref(model,'PrimaryPart',parts['HumanoidRootPart'])
for j in data['joints']:
 m=next(i for i in parts[j['parent']].findall('Item')if named(i)==j['name']);ref(m,'Part0',parts[j['parent']]);ref(m,'Part1',parts[j['child']]);coord(m.find('Properties'),'C0',j['c0']['p'],j['c0']['q']);coord(m.find('Properties'),'C1',j['c1']['p'],j['c1']['q'])
for child,weld,parent in [('CyanVisor','VisorWeld','Head'),('AltWingShoulder','BadgeWeld','LeftUpperArm')]:
 m=next(i for i in parts[child].findall('Item')if named(i)==weld);ref(m,'Part0',parts[parent]);ref(m,'Part1',parts[child])
xml.write(path,encoding='utf-8',xml_declaration=True)
standalone=ET.Element('roblox',version='4');standalone.append(model);ET.ElementTree(standalone).write(P/'assets/Astronaut-R15.rbxmx',encoding='utf-8',xml_declaration=True)

# Standard KeyframeSequence/Pose objects for the original R15 rig; no asset IDs.
clipsroot=ET.Element('roblox',version='4');folder=ET.SubElement(clipsroot,'Item',{'class':'Folder','referent':'AltWingClips'});props=ET.SubElement(folder,'Properties');ET.SubElement(props,'string',name='Name').text='AltWingR15AnimationClips'
def simple(item,typ,name,text):ET.SubElement(item.find('Properties'),typ,name=name).text=str(text)
for clip in data['clips']:
 seq=ET.SubElement(folder,'Item',{'class':'KeyframeSequence'});ET.SubElement(seq,'Properties');simple(seq,'string','Name',clip['name']);simple(seq,'bool','Loop','false');simple(seq,'token','Priority',4)
 for f in clip['frames']:
  k=ET.SubElement(seq,'Item',{'class':'Keyframe'});ET.SubElement(k,'Properties');simple(k,'string','Name','Keyframe');simple(k,'float','Time',f['time'])
  base=ET.SubElement(k,'Item',{'class':'Pose'});ET.SubElement(base,'Properties');simple(base,'string','Name','HumanoidRootPart');simple(base,'float','Weight',1);coord(base.find('Properties'),'CFrame',[0,0,0]);poses={'HumanoidRootPart':base}
  for j in data['joints']:
   node=ET.SubElement(poses[j['parent']],'Item',{'class':'Pose'});ET.SubElement(node,'Properties');simple(node,'string','Name',j['child']);simple(node,'float','Weight',1);coord(node.find('Properties'),'CFrame',f['transforms'][j['name']]['p'],f['transforms'][j['name']]['q']);poses[j['child']]=node
for index,item in enumerate(clipsroot.iter('Item')):item.set('referent',f'RBX{1000000+index:032X}')
ET.ElementTree(clipsroot).write(P/'assets/Astronaut-Animation-Clips.rbxmx',encoding='utf-8',xml_declaration=True)
report={'status':'OFFLINE_ROJO_BUILD_PASS_STUDIO_OPEN_UNVERIFIED','worldParts':len(layout),'worldSigns':len(labels),'originalR15BodyParts':15,'motorJoints':len(data['joints']),'jointReferencesResolved':True,'originalAnimationClips':len(data['clips']),'studioExecution':False,'proofRenderedInStudio':False,'finalMP4Rendered':False,'placeFile':path.name,'placeSHA256':hashlib.sha256(path.read_bytes()).hexdigest()}
(P/'tests/place-build-result.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
