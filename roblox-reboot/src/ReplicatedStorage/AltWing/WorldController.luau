--!nonstrict
local Motion=require(script.Parent.Motion)
local Convert=require(script.Parent.Convert)
local Penguin=require(script.Parent.WangdooController)
local SceneData=require(script.Parent.SceneData)
local World={};World.__index=World
local function descendants(root,class)
 local a={};for _,o in root:GetDescendants()do if o:IsA(class)then table.insert(a,o)end end;return a
end
local function beam(parent,name,color)
 local p=Instance.new('Part');p.Name=name;p.Anchored=true;p.CanCollide=false;p.CanQuery=false;p.CanTouch=false;p.CastShadow=false;p.Material=Enum.Material.Neon;p.Color=color;p.Transparency=1;p.Parent=parent;return p
end
local function segment(part,a,b,width,alpha)
 local len=(b-a).Magnitude;if len<.001 then part.Transparency=1;return end
 part.Size=Vector3.new(width,width,len);part.CFrame=CFrame.lookAt(a:Lerp(b,.5),b);part.Transparency=1-alpha
end
function World.new(root,actors,penguinTemplate)
 local self=setmetatable({root=root,actors=actors,groups={},actualPulseRaycast='UNVERIFIED'},World)
 for _,model in root:GetChildren()do
  if model:IsA('Model')then local pivot=model:FindFirstChild('Pivot');if pivot then model.PrimaryPart=pivot;self.groups[model.Name]={model=model,base=model:GetPivot()}end end
 end
 self.scan=beam(actors,'ActualScoutEmitterScan',Color3.fromRGB(69,217,255));self.pulse=beam(actors,'DroneWarningPulse',Color3.fromRGB(255,163,85))
 self.captive=Penguin.new(penguinTemplate,actors,'WinglessCaptive','captive',1)
 self.visitors={}
 for i,spec in SceneData.visitors do local rig=Penguin.new(penguinTemplate,actors,'FictionalVisitor'..i,'visitor',spec.scale);rig:update({root={p=spec.p,yaw=spec.yaw},smile=true},0,0);table.insert(self.visitors,{rig=rig,spec=spec})end
 self.hidden={};for _,p in descendants(root.HiddenControl,'BasePart')do table.insert(self.hidden,{p=p,alpha=p.Transparency})end
 return self
end
function World:move(name,cf) self.groups[name].model:PivotTo(cf)end
function World:update(t,mode,hero)
 local props=Motion.props(t,mode);local ramp=Motion.math.ramp
 self:move('GateLeft',CFrame.new(-3-6*props.gate,4.3,-7));self:move('GateRight',CFrame.new(3+6*props.gate,4.3,-7))
 for _,d in self.hidden do d.p.Transparency=d.alpha+(1-d.alpha)*(1-props.reveal)end
 for _,gui in self.root.HiddenControl:GetDescendants()do if gui:IsA('SurfaceGui')then gui.Enabled=props.reveal>.02 end end
 self.root.Gate.SignalLabel.Sign.Text.Text=if props.gate>.5 then'ROUTE OPEN'else'SIGNAL ROOM · LOCKED'
 self:move('SecurityCamera',CFrame.new(6.7,8.4,-6.6)*CFrame.Angles(0,-.9*props.security,0));self.root.SecurityCamera.Eye.Color=if props.security>.5 then Color3.fromRGB(255,117,86)else Color3.fromRGB(69,217,255)
 self:move('BayDoor',CFrame.new(9,4.6+5.2*props.bay,-22))
 local roots=Motion.roots(t,mode);local dp=Motion.drone(t);local target=Convert.vec(roots.wang.p)+Vector3.new(0,1.8,0)
 self:move('Drone',CFrame.lookAt(Convert.vec(dp),target)*CFrame.Angles(0,math.pi,0))
 local opened=if mode=='proof'then 1 else 1-ramp(t,39.2,40.2)
 self:move('SignalLeft',CFrame.new(-4.5-7.5*opened,4.5,-34));self:move('SignalRight',CFrame.new(4.5+7.5*opened,4.5,-34))
 self:move('Magnet',CFrame.new(.25,9.4-7.55*props.trap,-39.5));self:move('Replacement',CFrame.new(Convert.vec(Motion.replacement(t)))*CFrame.Angles(0,math.pi/2,0))
 self:move('FactoryPress',CFrame.new(0,30.5-3.25*Motion.math.window(t,53.65,54.9,.30),-67))
 local removed=ramp(t,54.05,54.4);self:move('FactoryInput',CFrame.new(0,26.8-3*removed,-67));self:move('FactoryOutput',CFrame.new(0,22.2+4.6*ramp(t,54.40,54.85),-70))
 local cp=Motion.Captive;local yaw=Motion.math.aim(cp,Motion.WangdooHold)
 self.captive:update({root={p=cp,yaw=yaw},headPitch=.035*math.sin(t*2),flipper=if t>34 and t<39 then .10*math.sin(t*3)else 0,smile=false},0,0)
 local scanAlpha=props.scan
 segment(self.scan,hero:emitter(),Convert.vec(Motion.DoorPoint)+Vector3.new(0,.35*math.sin(t*7),0),.045,scanAlpha*.65)
 local pulseAlpha=if mode=='proof'then 0 else Motion.pulse(t)
 local eye=self.root.Drone.Eye.Position;local hit=Convert.vec(Motion.CoverHit);segment(self.pulse,eye,hit,.12,pulseAlpha)
 if pulseAlpha>.2 and self.actualPulseRaycast=='UNVERIFIED'then
  local params=RaycastParams.new();params.FilterType=Enum.RaycastFilterType.Exclude;params.FilterDescendantsInstances={actors,self.root.Drone}
  local result=workspace:Raycast(eye,(hit-eye).Unit*((hit-eye).Magnitude+.1),params)
  self.actualPulseRaycast=if result and result.Instance==self.root.Corridor.SharedCover then'PASS'else'FAIL'
 end
 local light=game:GetService('Lighting');local u=if mode=='proof'then 0 else ramp(t,21.5,32)
 light.Ambient=Color3.fromRGB(142,172,194):Lerp(Color3.fromRGB(91,120,149),u);light.Brightness=2.2-.2*u
 return props
end
function World:report() return {warningPulseHitsPhysicalCover=self.actualPulseRaycast,scope='Raycast status is recorded only if the actual Studio engine executed the warning pulse'}end
return World
