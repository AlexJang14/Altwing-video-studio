local M=require('../src/ReplicatedStorage/AltWing/Motion')
local function json(v)
 local t=type(v)
 if t=='nil' then return 'null' elseif t=='boolean'or t=='number'then return tostring(v) elseif t=='string'then return '"'..v:gsub('\\','\\\\'):gsub('"','\\"'):gsub('\n','\\n')..'"'end
 local a={};if #v>0 then for _,x in v do table.insert(a,json(x))end;return '['..table.concat(a,',')..']'end
 for k,x in v do table.insert(a,json(tostring(k))..':'..json(x))end;return '{'..table.concat(a,',')..'}'
end
local clips={}
for _,c in {{'Walk',6,7.2},{'Run',20.6,22},{'Turn',40.3,42.6},{'React',23.3,24.7},{'Reach',42.8,44.5}} do
 local frames={};local first=M.r15(c[2]);local n=math.floor((c[3]-c[2])*30+.5)
 for i=0,n do
  local t=c[2]+(c[3]-c[2])*i/n;local r=M.r15(t);local tr={}
  for k,v in r.transforms do tr[k]={p={v.p[1],v.p[2],v.p[3]},q={v.q[1],v.q[2],v.q[3],v.q[4]}}end
  -- Put vertical root movement on the root joint for Animation Editor inspection.
  tr.Root.p[2]+=r.frames.HumanoidRootPart.p[2]-2.95
  table.insert(frames,{time=t-c[2],transforms=tr,rootMotion={p=M.math.V.sub(r.root.p,first.root.p),yaw=r.root.yaw-first.root.yaw}})
 end
 table.insert(clips,{name=c[1],duration=c[3]-c[2],loop=false,rootMotionIsSeparate=true,sourceEpisodeStart=c[2],frames=frames})
end
print(json({parts=M.parts,joints=M.joints,clips=clips}))
