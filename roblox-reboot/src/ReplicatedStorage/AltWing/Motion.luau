--!nonstrict
-- Portable Luau production math. Runs unchanged in Studio and the Luau CLI.
-- This is not a Roblox engine emulator; engine behavior is tested separately.
local M = {Duration=60, FPS=30, BlackAt=59.84, ProofDuration=12}
local V = {}
function V.add(a,b) return {a[1]+b[1],a[2]+b[2],a[3]+b[3]} end
function V.sub(a,b) return {a[1]-b[1],a[2]-b[2],a[3]-b[3]} end
function V.mul(a,s) return {a[1]*s,a[2]*s,a[3]*s} end
function V.dot(a,b) return a[1]*b[1]+a[2]*b[2]+a[3]*b[3] end
function V.cross(a,b) return {a[2]*b[3]-a[3]*b[2],a[3]*b[1]-a[1]*b[3],a[1]*b[2]-a[2]*b[1]} end
function V.len(a) return math.sqrt(V.dot(a,a)) end
function V.unit(a) local n=V.len(a); return if n<1e-9 then {0,1,0} else V.mul(a,1/n) end
function V.lerp(a,b,t) return V.add(a,V.mul(V.sub(b,a),t)) end
local function clamp(x,a,b) return math.max(a,math.min(b,x)) end
local function smooth(x) x=clamp(x,0,1);return x*x*(3-2*x) end
local function ramp(t,a,b) return smooth((t-a)/(b-a)) end
local function window(t,a,b,e) return ramp(t,a,a+e)*(1-ramp(t,b-e,b)) end
local function yawLerp(a,b,t) return a+math.atan2(math.sin(b-a),math.cos(b-a))*t end
local Q={}
function Q.mul(a,b) return {a[4]*b[1]+a[1]*b[4]+a[2]*b[3]-a[3]*b[2],a[4]*b[2]-a[1]*b[3]+a[2]*b[4]+a[3]*b[1],a[4]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[4],a[4]*b[4]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3]} end
function Q.conj(a) return {-a[1],-a[2],-a[3],a[4]} end
function Q.rotate(q,v) local u={q[1],q[2],q[3]};local c=V.cross(u,v);return V.add(v,V.mul(V.add(V.mul(c,q[4]),V.cross(u,c)),2)) end
function Q.euler(x,y,z) return Q.mul(Q.mul({math.sin(x/2),0,0,math.cos(x/2)},{0,math.sin(y/2),0,math.cos(y/2)}),{0,0,math.sin(z/2),math.cos(z/2)}) end
function Q.basis(r,u,b)
 local m00,m01,m02=r[1],u[1],b[1];local m10,m11,m12=r[2],u[2],b[2];local m20,m21,m22=r[3],u[3],b[3]
 local tr=m00+m11+m22;local q
 if tr>0 then local s=math.sqrt(tr+1)*2;q={(m21-m12)/s,(m02-m20)/s,(m10-m01)/s,s/4}
 elseif m00>m11 and m00>m22 then local s=math.sqrt(1+m00-m11-m22)*2;q={s/4,(m01+m10)/s,(m02+m20)/s,(m21-m12)/s}
 elseif m11>m22 then local s=math.sqrt(1+m11-m00-m22)*2;q={(m01+m10)/s,s/4,(m12+m21)/s,(m02-m20)/s}
 else local s=math.sqrt(1+m22-m00-m11)*2;q={(m02+m20)/s,(m12+m21)/s,s/4,(m10-m01)/s} end
 local n=math.sqrt(q[1]^2+q[2]^2+q[3]^2+q[4]^2);for i=1,4 do q[i]/=n end;return q
end
local T={}
function T.new(p,q) return {p=p or {0,0,0},q=q or {0,0,0,1}} end
function T.mul(a,b) return T.new(V.add(a.p,Q.rotate(a.q,b.p)),Q.mul(a.q,b.q)) end
function T.inv(a) local q=Q.conj(a.q);return T.new(Q.rotate(q,V.mul(a.p,-1)),q) end
function T.point(a,p) return V.add(a.p,Q.rotate(a.q,p)) end
function T.yaw(p,y) return T.new(p,Q.euler(0,y,0)) end
local function aim(p,q) local d=V.sub(q,p);return math.atan2(-d[1],-d[3]) end
local function alongY(center,up,forward)
 up=V.unit(up);local right=V.cross(forward,up)
 if V.len(right)<.01 then right=V.cross({1,0,0},up) end
 right=V.unit(right);local back=V.unit(V.cross(right,up));return T.new(center,Q.basis(right,up,back))
end
M.math={V=V,Q=Q,T=T,clamp=clamp,smooth=smooth,ramp=ramp,window=window,yawLerp=yawLerp,aim=aim}
M.DoorPoint={5.66,3.70,-5.20};M.CancelPoint={-8.60,4.45,-43.60};M.HoverPoint={-8.15,3.75,-43.60}
M.Captive={3.0,0,-46.2};M.WangdooHold={-1.7,0,-39.5};M.CoverHit={-.1,3.0,-18.96}
local function key(t,x,z,yaw) return {t=t,p={x,0,z},yaw=yaw or 0} end
local wang={key(0,-1.8,17),key(5,-1.8,17),key(12,-1.8,-2),key(20.6,-1.8,-2),key(22,-1.8,-11),key(23.8,-3.5,-16.7),key(24.5,-3.5,-16.7),key(25.1,3.4,-16.7,-math.pi/2),key(26.4,3.4,-21),key(30,3.4,-31.5),key(31.4,-1.7,-39.5,-.62),key(40.2,-1.7,-39.5,-.62),key(41.4,-1.7,-39.5,math.pi/2),key(60,-1.7,-39.5,math.pi/2)}
local astro={key(0,1.6,17.8),key(5,1.6,17.8),key(12,1.6,-1.4),key(17.2,1.6,-1.4),key(18.15,3.55,-4,-math.pi/2),key(19.55,3.55,-4,-math.pi/2),key(22,1.6,-10.4),key(23.8,0,-16),key(24.5,0,-16),key(25.1,6.5,-16,-math.pi/2),key(26.4,6.5,-20.5),key(30,6.5,-31),key(31.3,6.5,-34.5),key(32.2,-4.1,-35.8,math.pi/2),key(33.3,-5.2,-38.8,-.62),key(40.3,-5.2,-38.8,-.62),key(42.6,-6.85,-42.2,math.pi/2),key(60,-6.85,-42.2,math.pi/2)}
local function prepare(keys)
 local d=0;keys[1].d=0
 for i=2,#keys do d+=V.len(V.sub(keys[i].p,keys[i-1].p));keys[i].d=d end
 return keys
end
prepare(wang);prepare(astro);M.paths={wang=wang,astro=astro}
local function at(keys,t)
 t=clamp(t,0,60);local lastMovingEnd=0
 for i=2,#keys do
  local a,b=keys[i-1],keys[i];local len=b.d-a.d
  if t<=b.t then
   local u=clamp((t-a.t)/(b.t-a.t),0,1);local s=smooth(u)
   return {p=V.lerp(a.p,b.p,s),yaw=yawLerp(a.yaw,b.yaw,s),d=a.d+len*s,speed=len*6*u*(1-u)/(b.t-a.t),stopAge=if len<1e-7 then t-lastMovingEnd else 0}
  end
  if len>1e-7 then lastMovingEnd=b.t end
 end
 local k=keys[#keys];return {p=k.p,yaw=k.yaw,d=k.d,speed=0,stopAge=t-lastMovingEnd}
end
local function atDistance(keys,d)
 d=clamp(d,0,keys[#keys].d)
 for i=2,#keys do local a,b=keys[i-1],keys[i];if b.d>a.d and d<=b.d then local u=(d-a.d)/(b.d-a.d);return {p=V.lerp(a.p,b.p,u),yaw=yawLerp(a.yaw,b.yaw,u)} end end
 return keys[#keys]
end
M.pathAt=at;M.atDistance=atDistance
function M.roots(t,mode)
 if mode=='proof' then
  local p=math.min(t,12);local d=ramp(p,1,6)*6
  return {wang={p={-1.9,0,12-d},yaw=.08*ramp(p,6,9),d=d,speed=if p>1 and p<6 then 1.2 else 0,stopAge=math.max(0,p-6)},astro={p={1.6,0,12.7-d},yaw=0,d=d,speed=if p>1 and p<6 then 1.2 else 0,stopAge=math.max(0,p-6)}}
 end
 return {wang=at(wang,t),astro=at(astro,t)}
end
function M.props(t,mode)
 if mode=='proof' then return {deploy=ramp(t,6.5,8.2),scan=window(t,8.3,10.7,.12),reveal=ramp(t,9.1,9.6),gate=0,bay=0,security=0,trap=0,selected=nil,extract=0,install=0,wingAttached=true,black=false,choice=false,countdown=nil} end
 return {deploy=ramp(t,13,14.3),scan=window(t,14.4,17.0,.12),reveal=ramp(t,16.2,16.8),gate=ramp(t,19.6,20.6),bay=ramp(t,22.1,22.9),security=ramp(t,20.9,21.8),trap=ramp(t,39.8,42),selected=nil,extract=0,install=0,wingAttached=true,black=t>=M.BlackAt,choice=t>=46.8 and t<M.BlackAt,countdown=if t>=59.18 then 2 elseif t>=58.45 then 3 else nil}
end
function M.drone(t)
 if t<22.9 then return {11.8,4.6,-22} end
 if t<23.7 then return V.lerp({11.8,4.6,-22},{1.0,4.5,-22},ramp(t,22.9,23.7)) end
 return V.lerp({1,4.5,-22},{3.9,4.8,-33.1},ramp(t,25.2,32.2))
end
function M.pulse(t) return window(t,24.15,24.45,.035) end
function M.replacement(t) return V.lerp({3.8,6.7,-39.5},{.90,2.35,-39.5},ramp(t,48.0,59.80)) end
function M.wang(t,mode)
 local r=M.roots(t,mode).wang;local moving=clamp(r.speed/3,0,1);local phase=r.d*math.pi/1.1
 return {root=r,bob=.065*math.abs(math.sin(phase))*moving,headYaw=if t>32 and t<40 then -.10 else .04*math.sin(t*1.7),headPitch=if t>42 and mode~='proof' then -.08 else .035*math.sin(t*2),flipper=.07*math.sin(phase)*moving,footLiftL=.12*math.max(0,math.sin(phase))*moving,footLiftR=.12*math.max(0,-math.sin(phase))*moving,smile=(mode=='proof' and t<6)or(t<10),blink=window(t,8.8,8.96,.06)+window(t,35.8,35.96,.06)+window(t,52.3,52.46,.06)}
end
-- Original block NPC dimensions, not copied from any Roblox creator's avatar.
M.parts={HumanoidRootPart={size={2,2,1},p={0,2.95,0}},LowerTorso={size={1.65,.7,.9},p={0,2.95,0}},UpperTorso={size={1.9,1.4,1.0},p={0,4,0}},Head={size={1.45,1.35,1.35},p={0,5.35,0}}}
M.joints={{name='Root',parent='HumanoidRootPart',child='LowerTorso',point={0,2.95,0}},{name='Waist',parent='LowerTorso',child='UpperTorso',point={0,3.3,0}},{name='Neck',parent='UpperTorso',child='Head',point={0,4.7,0}}}
for _,side in {-1,1} do
 local s=if side<0 then 'Left'else'Right'
 for _,d in {{'UpperArm',{.7,1.05,.8},{side*1.35,3.975,0}},{'LowerArm',{.65,1.05,.75},{side*1.35,2.925,0}},{'Hand',{.68,.45,.78},{side*1.35,2.175,0}},{'UpperLeg',{.73,1.05,.85},{side*.48,2.075,0}},{'LowerLeg',{.70,1.05,.82},{side*.48,1.025,0}},{'Foot',{.84,.5,1.18},{side*.48,.25,-.12}}} do M.parts[s..d[1]]={size=d[2],p=d[3]} end
 for _,j in {{'Shoulder','UpperTorso',s..'UpperArm',{side*1.35,4.5,0}},{'Elbow',s..'UpperArm',s..'LowerArm',{side*1.35,3.45,0}},{'Wrist',s..'LowerArm',s..'Hand',{side*1.35,2.4,0}},{'Hip','LowerTorso',s..'UpperLeg',{side*.48,2.6,0}},{'Knee',s..'UpperLeg',s..'LowerLeg',{side*.48,1.55,0}},{'Ankle',s..'LowerLeg',s..'Foot',{side*.48,.5,0}}} do table.insert(M.joints,{name=s..j[1],parent=j[2],child=j[3],point=j[4]}) end
end
for _,j in M.joints do j.c0=T.new(V.sub(j.point,M.parts[j.parent].p));j.c1=T.new(V.sub(j.point,M.parts[j.child].p)) end
local function stepFoot(root,side,keys)
 local stride=2.2;local offset=if side<0 then 0 else .5;local cycle=root.d/stride+offset;local i=math.floor(cycle);local ph=cycle-i
 local d0=(i-offset)*stride;local a=atDistance(keys,d0);local b=atDistance(keys,d0+stride)
 local function footpoint(k) return V.add(k.p,Q.rotate(Q.euler(0,k.yaw,0),{side*.48,.25,-.12})) end
 local p=footpoint(a);local yaw=a.yaw;local lift=0
 if ph>.60 then local s=(ph-.60)/.40;p=V.lerp(p,footpoint(b),smooth(s));yaw=yawLerp(a.yaw,b.yaw,smooth(s));lift=math.sin(math.pi*s)*.32 end
 if root.stopAge>0 then
  local settle=clamp((root.stopAge-(if side<0 then 0 else .32))/.32,0,1);local rest=V.add(root.p,Q.rotate(Q.euler(0,root.yaw,0),{side*.48,.25,-.12}));local dist=V.len(V.sub(rest,p));p=V.lerp(p,rest,smooth(settle));yaw=yawLerp(yaw,root.yaw,smooth(settle));lift=if dist>.04 then math.sin(math.pi*settle)*.12 else 0
 end
 p[2]=.25+lift;return T.yaw(p,yaw)
end
local function ik(a,b,l1,l2,pole)
 local raw=V.len(V.sub(b,a));local d=clamp(raw,1e-5,l1+l2-1e-6);local dir=V.unit(V.sub(b,a));local proj=V.sub(pole,V.mul(dir,V.dot(pole,dir)))
 if V.len(proj)<.01 then proj=V.cross(dir,{1,0,0}) end
 local along=(l1*l1-l2*l2+d*d)/(2*d);local h=math.sqrt(math.max(0,l1*l1-along*along));return V.add(a,V.add(V.mul(dir,along),V.mul(V.unit(proj),h))),math.max(0,raw-l1-l2)
end
M.ik=ik
function M.r15(t,mode)
 local roots=M.roots(t,mode);local root=roots.astro;local keys=astro
 if mode=='proof' then keys=prepare({key(0,1.6,12.7),key(1,1.6,12.7),key(6,1.6,6.7),key(12,1.6,6.7)}) end
 local feet={Left=stepFoot(root,-1,keys),Right=stepFoot(root,1,keys)};local crouch=if mode~='proof' then .24*window(t,23.3,24.7,.25)else 0
 local function rootFrame(drop) return T.yaw(V.add(root.p,{0,2.95-crouch-drop,0}),root.yaw) end
 local function reaches(drop)
  local cf=rootFrame(drop);local maxD=0
  for _,side in {-1,1} do local s=if side<0 then'Left'else'Right';local hip=T.point(cf,{side*.48,-.35,0});local ankle=T.point(feet[s],{0,.25,.12});maxD=math.max(maxD,V.len(V.sub(ankle,hip))) end
  return maxD
 end
 local drop=0
 if reaches(0)>2.08 then local lo,hi=0,1.1;for _=1,28 do local mid=(lo+hi)/2;if reaches(mid)>2.08 then lo=mid else hi=mid end end;drop=hi end
 local rf=rootFrame(drop);local phase=root.d*math.pi/1.1;local walk=clamp(root.speed/4,0,1);local forward=Q.rotate(rf.q,{0,0,-1});local frames={HumanoidRootPart=rf,LowerTorso=rf}
 frames.UpperTorso=T.mul(rf,T.new({0,1.05,0},Q.euler(.03*walk, .04*math.sin(phase)*walk,.025*math.sin(phase)*walk)))
 frames.Head=T.mul(frames.UpperTorso,T.new({0,1.35,0},Q.euler(0,if t>32 and t<40 then -.12 else 0,0)))
 local maxReachError=0;local palms={};local wristTargets={}
 for _,side in {-1,1} do
  local s=if side<0 then 'Left'else'Right';local hip=T.point(rf,{side*.48,-.35,0});local ankle=T.point(feet[s],{0,.25,.12});local knee,e=ik(hip,ankle,1.05,1.05,forward);maxReachError=math.max(maxReachError,e)
  frames[s..'UpperLeg']=alongY(V.lerp(hip,knee,.5),V.sub(hip,knee),forward);frames[s..'LowerLeg']=alongY(V.lerp(knee,ankle,.5),V.sub(knee,ankle),forward);frames[s..'Foot']=feet[s]
  local shoulder=T.point(frames.UpperTorso,{side*1.35,.5,0});local swing=side*.50*math.sin(phase)*walk
  local upperQ=Q.mul(frames.UpperTorso.q,Q.euler(swing,0,side*.025));local elbow=V.add(shoulder,Q.rotate(upperQ,{0,-1.05,0}));local lowerQ=Q.mul(upperQ,Q.euler(.10+.25*math.max(0,-math.sin(phase)*side)*walk,0,0));local wrist=V.add(elbow,Q.rotate(lowerQ,{0,-1.05,0}));local down=Q.rotate(lowerQ,{0,-1,0});local palm=V.add(wrist,V.mul(down,.45))
  local target,weight,direction=nil,0,nil
  if mode~='proof' and side<0 then weight=window(t,18.30,19.50,.18);target=M.DoorPoint;direction={1,0,0} end
  if mode~='proof' and side>0 then
   weight=window(t,43,44.4,.20);target=M.CancelPoint;direction={-1,0,0}
   local h=window(t,46,59.84,.22);if h>weight then weight=h;target=M.HoverPoint end
  end
  if target and weight>0 then
   palm=V.lerp(palm,target,weight);down=V.unit(V.lerp(down,direction,weight));wrist=V.sub(palm,V.mul(down,.45));local pole=V.add(Q.rotate(rf.q,{side,0,0}),V.mul(forward,.35));elbow,e=ik(shoulder,wrist,1.05,1.05,pole);maxReachError=math.max(maxReachError,e);wristTargets[s]=target
  end
  frames[s..'UpperArm']=alongY(V.lerp(shoulder,elbow,.5),V.sub(shoulder,elbow),forward);frames[s..'LowerArm']=alongY(V.lerp(elbow,wrist,.5),V.sub(elbow,wrist),forward);frames[s..'Hand']=alongY(V.sub(palm,V.mul(down,.225)),V.mul(down,-1),forward);palms[s]=palm
 end
 local transforms={}
 for _,j in M.joints do transforms[j.name]=T.mul(T.inv(T.mul(frames[j.parent],j.c0)),T.mul(frames[j.child],j.c1)) end
 return {frames=frames,transforms=transforms,palms=palms,feet=feet,root=root,pelvisDrop=drop,maxReachError=maxReachError,wristTargets=wristTargets}
end
-- Shot layout uses real openings and a reserved empty slot. No shaky camera.
local function shot(p,look,fov) return {p=p,look=look,fov=fov or 65} end
function M.camera(t,mode)
 if mode=='proof' then
  local r=M.roots(t,mode);local center=V.add(V.lerp(r.wang.p,r.astro.p,.5),{0,2.6,0})
  local p=if t<6 then {-6,6,-4}else V.lerp({-6,6,-4},{-5,5,15},ramp(t,6,9.3))
  return shot(p,center,70)
 end
 if t<1.4 then return shot(V.lerp({17,26,46},{15,23,42},ramp(t,0,1.4)),{0,6,8},62) end
 if t<5 then return shot({0,8,23},{0,3.2,3},66) end
 if t<7.2 then return shot({3,2.3,-49},{3,1.6,-46.2},56) end
 if t<12 then local r=M.roots(t);local center=V.lerp(r.wang.p,r.astro.p,.5);return shot(V.add(center,{-1.5,5,-10}),V.add(center,{0,2.7,0}),66) end
 if t<13 then return shot({0,7,5},{0,3.1,-4.3},65) end
 if t<15 then return shot({-1.8,3.4,2.5},{-1.8,1.9,-2},62) end
 if t<17.25 then return shot({-3.7,5.9,2},{2.3,3.2,-5},72) end
 if t<19.6 then return shot({3.2,4.7,-6.4},M.DoorPoint,58) end
 if t<20.9 then return shot({0,7.4,5},{0,3.3,-6},65) end
 if t<22 then return shot({5.2,8.1,-3.5},{6.7,8.4,-6.6},63) end
 if t<26.5 then return shot({0,10,2},{1,2.8,-20},68) end
 if t<32 then return shot({-6.3,7,-38},{4.0,2.6,-23},72) end
 if t<34 then return shot({3,2.4,-49},{3,1.6,-46.2},55) end
 if t<36.8 then return shot({-6.8,7.8,-36},{3,1.9,-46.2},67) end
 if t<39.8 then return shot({-.7,4.7,-39},{3,2.4,-46.2},63) end
 if t<42.8 then return shot({2.0,4.9,-42.1},{-1.0,2.1,-39.5},66) end
 if t<44.7 then return shot({-5.8,4.6,-44.7},M.CancelPoint,59) end
 if t<46.8 then return shot({-6.4,3,-38},{-1.7,1.8,-39.5},58) end
 if t<51 then return shot({-8,6.8,-28.5},{-4.2,2.6,-40.7},65) end
 if t<51.7 then return shot(V.lerp({0,16,-46},{0,30,-46},ramp(t,51,51.7)),{0,28,-65},72) end
 if t<52.3 then return shot(V.lerp({0,30,-46},{0,30,-56},ramp(t,51.7,52.3)),{0,28,-65},72) end
 if t<53.6 then return shot({17.5,32,-53},{-7,28,-72},74) end
 if t<55.4 then return shot({-4.4,27.8,-63},{0,26.3,-67},62) end
 if t<57.5 then return shot(V.lerp({0,28.6,-72.4},{0,28.6,-74.2},ramp(t,55.4,57.5)),{0,28.5,-79.0},57) end
 if t<59.0 then return shot({-6.4,3,-38},{-1.7,1.8,-39.5},58) end
 return shot({-8,6.8,-28.5},{-4.2,2.6,-40.7},65)
end
return M
