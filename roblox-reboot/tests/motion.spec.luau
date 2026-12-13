-- Run with the official Luau CLI; no Roblox identities, services or engine mocks.
local M=require('../src/ReplicatedStorage/AltWing/Motion')
local V,Q,T=M.math.V,M.math.Q,M.math.T
local count=0;local minCrew=math.huge;local maxReach=0;local maxRootDelta=0;local maxMotorError=0
local last=nil;local failures={};local samples={}
local function check(ok,why) count+=1;if not ok and #failures<40 then table.insert(failures,why) end end
local function finite(x) return x==x and math.abs(x)<1e8 end
for i=0,1799 do
 local t=i/30;local roots=M.roots(t);local p=M.props(t);local r=M.r15(t)
 check(p.selected==nil and p.extract==0 and p.install==0 and p.wingAttached,'premature outcome '..t)
 local sep=V.len(V.sub(roots.wang.p,roots.astro.p));minCrew=math.min(minCrew,sep)
 check(sep>3.0,'crew overlap envelope '..t..' sep '..sep)
 maxReach=math.max(maxReach,r.maxReachError)
 check(r.maxReachError<.003,'unreachable limb '..t..' error '..r.maxReachError)
 for name,f in r.frames do
  for _,x in f.p do check(finite(x),'nonfinite position '..name) end
  for _,x in f.q do check(finite(x),'nonfinite rotation '..name) end
 end
 for _,j in M.joints do
  local fromParent=T.mul(T.mul(r.frames[j.parent],j.c0),r.transforms[j.name]);local fromChild=T.mul(r.frames[j.child],j.c1);local err=V.len(V.sub(fromParent.p,fromChild.p));maxMotorError=math.max(maxMotorError,err);check(err<1e-6,'joint equation '..j.name..' '..t)
 end
 local left=r.feet.Left.p[2]-.25;local right=r.feet.Right.p[2]-.25
 check(left>=-1e-5 and right>=-1e-5,'foot below floor '..t)
 check(math.min(left,right)<.015,'both feet unsupported '..t..' '..left..' '..right)
 if t>20.6 and t<32 then
  for _,a in {roots.wang,roots.astro} do check(math.abs(a.p[1])<6.7,'corridor bounds '..t) end
 end
 if t<20.55 then check(roots.wang.p[3]>-6,'Wangdoo crosses closed gate '..t) end
 if t>=42 then check(V.len(V.sub(roots.wang.p,M.WangdooHold))<1e-8,'held root moved '..t) end
 if t>46.4 and t<59.5 then check(V.len(V.sub(r.palms.Right,M.HoverPoint))<1e-5,'hover hand must not select '..t) end
 if last then
  for _,who in {'wang','astro'} do local delta=V.len(V.sub(roots[who].p,last[who].p));maxRootDelta=math.max(maxRootDelta,delta);check(delta<.66,'root teleport '..who..' '..t..' '..delta) end
 end
 last=roots
 if i%150==0 then table.insert(samples,{t=t,sep=sep,reach=r.maxReachError,drop=r.pelvisDrop}) end
end
for _,t in {18.8,43.6} do
 local r=M.r15(t);local side=if t<20 then'Left'else'Right';local point=if t<20 then M.DoorPoint else M.CancelPoint
 check(V.len(V.sub(r.palms[side],point))<1e-6,'palm misses authored button '..t)
end
for i=0,359 do local t=i/30;local r=M.r15(t,'proof');check(r.maxReachError<.003,'proof reach '..t);local c=M.camera(t,'proof');check(c.fov>40 and c.fov<90,'proof camera') end
local c1=M.camera(51.4);check(math.abs(c1.p[1])<3 and c1.p[3]>-49 and c1.p[3]<-43,'factory shaft crossing is outside opening')
check(M.props(59.5).countdown==2 and M.props(59.9).black,'unresolved final cut')
print('OFFLINE_LUAU_ASSERTIONS',count,'FAILURES',#failures)
print('MIN_CREW_ROOT_STUDS',minCrew,'MAX_REACH_ERROR_STUDS',maxReach,'MAX_ROOT_DELTA_PER_FRAME_STUDS',maxRootDelta,'MAX_MOTOR_EQUATION_ERROR',maxMotorError)
for _,s in samples do print('SAMPLE',s.t,s.sep,s.reach,s.drop) end
for _,f in failures do print('FAIL',f) end
assert(#failures==0,'Portable math checks failed. This is not a Studio test.')
print('PASS_PORTABLE_MATH_ONLY__ROBLOX_STUDIO_UNVERIFIED')
