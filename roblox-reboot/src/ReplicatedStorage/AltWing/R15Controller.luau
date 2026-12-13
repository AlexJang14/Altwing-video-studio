--!nonstrict
local Motion=require(script.Parent.Motion)
local Convert=require(script.Parent.Convert)
local Rig={};Rig.__index=Rig
function Rig.new(template,parent)
 local model=template:Clone();model.Name='Explorer';model.Parent=parent
 local root=model:FindFirstChild('HumanoidRootPart');local human=model:FindFirstChildOfClass('Humanoid')
 assert(root and human,'Original R15 prefab is incomplete')
 assert(human.RigType==Enum.HumanoidRigType.R15,'Prefab must retain R15 RigType')
 model.PrimaryPart=root;root.Anchored=true;root.RootPriority=127
 human.AutoRotate=false;human.EvaluateStateMachine=false;human.AutomaticScalingEnabled=false;human.BreakJointsOnDeath=false
 local motors={}
 for _,d in Motion.joints do
  local joint=model[d.parent]:FindFirstChild(d.name)
  assert(joint and joint:IsA('Motor6D') and joint.Part0==model[d.parent] and joint.Part1==model[d.child],'Unresolved R15 joint: '..d.name)
  joint.C0=Convert.frame(d.c0);joint.C1=Convert.frame(d.c1);motors[d.name]=joint
 end
 for name in Motion.parts do local p=model[name];p.CanCollide=false;p.CanTouch=false;p.CanQuery=false;if p~=root then p.Anchored=false;p.Massless=true end end
 return setmetatable({model=model,root=root,motors=motors,maxObservedPositionError=0,maxObservedRotationError=0,minObservedBootY=math.huge,maxObservedBothBootHover=0,observedFrames=0},Rig)
end
function Rig:update(t,mode)
 local pose=Motion.r15(t,mode);self.pose=pose
 self.root.CFrame=Convert.frame(pose.frames.HumanoidRootPart)
 -- Called in PreSimulation, after Animator and before Motor6D's batch update.
 for name,f in pose.transforms do self.motors[name].Transform=Convert.frame(f) end
 return pose
end
function Rig:observe()
 if not self.pose then return end
 self.observedFrames+=1
 for name,f in self.pose.frames do
  local expected=Convert.frame(f);local actual=self.model[name].CFrame;local e=(actual.Position-expected.Position).Magnitude;local _,angle=(expected:Inverse()*actual):ToAxisAngle()
  self.maxObservedPositionError=math.max(self.maxObservedPositionError,e)
  self.maxObservedRotationError=math.max(self.maxObservedRotationError,math.abs(angle))
 end
 local minima={}
 for _,name in {'LeftFoot','RightFoot'}do local p=self.model[name];local low=math.huge
  for _,x in {-1,1}do for _,z in {-1,1}do low=math.min(low,p.CFrame:PointToWorldSpace(Vector3.new(x*p.Size.X/2,-p.Size.Y/2,z*p.Size.Z/2)).Y)end end
  table.insert(minima,low);self.minObservedBootY=math.min(self.minObservedBootY,low)
 end
 self.maxObservedBothBootHover=math.max(self.maxObservedBothBootHover,math.min(minima[1],minima[2]))
end
function Rig:report()
 local pass=self.maxObservedPositionError<.10 and self.maxObservedRotationError<.05 and self.minObservedBootY>-.05 and self.maxObservedBothBootHover<.08
 return {engineObservedFrames=self.observedFrames,maxObservedPartPositionErrorStuds=self.maxObservedPositionError,maxObservedRotationErrorRadians=self.maxObservedRotationError,minObservedBootY=if self.observedFrames>0 then self.minObservedBootY else nil,maxObservedBothBootHoverStuds=self.maxObservedBothBootHover,enginePoseStatus=if self.observedFrames==0 then'UNVERIFIED'elseif pass then'PASS'else'FAIL',scope='Actual Studio part transforms and boot corners after simulation, not synthetic identities or assumed engine results'}
end
return Rig
