--!nonstrict
local Convert=require(script.Parent.Convert)
local AssetData=require(script.Parent.AssetData)
local Penguin={};Penguin.__index=Penguin
local function named(model,name)
 for _,o in model:GetDescendants()do if o:IsA('BasePart')and(o.Name==name or o.Name==name..'_Node')then return o end end
 error('Imported Wangdoo is missing '..name..'. Import with Merge Meshes OFF and Keep Zero Influence Bones ON.')
end
local function baseName(name) return name:gsub('_Node$',''):gsub('%.%d+$','') end
function Penguin.validate(template)
 assert(template and template:IsA('Model'),'Import Wangdoo-Scout-Rig.fbx and name its Model Wangdoo in ReplicatedStorage/AltWing/Assets.')
 assert(not template:FindFirstChildWhichIsA('Humanoid',true),'Import Wangdoo as a Custom rig, not an R15 avatar; his natural plush anatomy must remain intact.')
 for _,name in AssetData.requiredMarkers do named(template,name)end
 local body,hasSkin,openEyes=nil,false,0
 for _,o in template:GetDescendants()do
  if o:IsA('BasePart')then
   local n=baseName(o.Name)
   if n:match('^Body_')then body=o end
   if n:match('^FaceOpen_')and math.min(o.Size.X,o.Size.Y)>0 then openEyes+=1 end
  elseif o:IsA('Bone')and o.Name=='FlipperL'then hasSkin=true end
 end
 assert(body and hasSkin and openEyes>=4,'Imported plush geometry, open eyes or natural-flipper skin is missing. Do not substitute a block avatar.')
 local appearance=body:FindFirstChildOfClass('SurfaceAppearance')
 assert((appearance and appearance.ColorMap~='')or(body:IsA('MeshPart')and body.TextureID~=''),'Assign Wangdoo-Albedo.png as the Body mesh color map; the white/gray markings are required.')
 return true
end
function Penguin.new(template,parent,name,role,scale)
 Penguin.validate(template)
 local model=template:Clone();model.Name=name;model.Parent=parent
 local origin,up,front=named(model,'MarkerOrigin'),named(model,'MarkerUp'),named(model,'MarkerFront')
 local distance=(up.Position-origin.Position).Magnitude;assert(distance>1e-5,'Import has collapsed unit markers')
 model:ScaleTo(model:GetScale()*3.2*(scale or 1)/distance)
 origin,up,front=named(model,'MarkerOrigin'),named(model,'MarkerUp'),named(model,'MarkerFront')
 local source=CFrame.lookAt(origin.Position,front.Position,(up.Position-origin.Position).Unit);local inverse=source:Inverse()
 local joints={};for _,s in {'L','R'}do local p=named(model,'MarkerHinge'..s).Position;joints[s]=inverse*Convert.normalFrame(p,named(model,'MarkerHinge'..s..'Up').Position-p,named(model,'MarkerHinge'..s..'Front').Position-p)end
 local parts={};local bones={};local metadata={}
 for _,d in AssetData.wingParts do metadata[d.name]=d end
 local backAnchor=CFrame.new(source:PointToObjectSpace(named(model,'MarkerBackMount').Position))
 for _,o in model:GetDescendants()do
  if o:IsA('BasePart')then
   local n=baseName(o.Name);local base=inverse*o.CFrame;local group
   if n:match('^BackWingL_')or n=='MarkerEmitterL'then group='L'elseif n:match('^BackWingR_')or n=='MarkerEmitterR'then group='R'end
   o.Anchored=true;o.CanCollide=false;o.CanTouch=false;o.CanQuery=false;o.CastShadow=not n:match('^Marker')
   local meta=metadata[n]
   if meta then local appearance=o:FindFirstChildOfClass('SurfaceAppearance');if appearance then appearance:Destroy()end;if o:IsA('MeshPart')then o.TextureID=''end;o.Color=Convert.color(meta.linearColor);o.Material=if meta.cyan or meta.core then Enum.Material.Neon else Enum.Material.SmoothPlastic end
   table.insert(parts,{object=o,name=n,base=base,group=group,fromJoint=if group then joints[group]:Inverse()*base else nil,transparency=o.Transparency,tech=n:match('^Back')~=nil,marker=n:match('^Marker')~=nil,cyan=meta and meta.cyan})
  elseif o:IsA('Bone')then table.insert(bones,o)end
 end
 local self=setmetatable({model=model,parts=parts,bones=bones,joints=joints,backAnchor=backAnchor,role=role or'hero',scale=scale or 1,modelScale=model:GetScale(),emitterPart=named(model,'MarkerEmitterL')},Penguin)
 if role=='captive'then
  local plate=Instance.new('Part');plate.Name='EmptyBackReceiver';plate.Shape=Enum.PartType.Ball;plate.Size=Vector3.new(.58,.58,.10);plate.Color=Color3.fromRGB(13,24,35);plate.Anchored=true;plate.CanCollide=false;plate.CanQuery=false;plate.Parent=model;self.receiver=plate
 end
 if role=='visitor'then
  local gray={};for _,spec in {{Vector3.new(0,0,0),Vector3.new(.55,.7,.25)},{Vector3.new(-.55,0,0),Vector3.new(.9,.48,.18)},{Vector3.new(.55,0,0),Vector3.new(.9,.48,.18)}}do
   local p=Instance.new('Part');p.Name='SameGrayWing';p.Shape=Enum.PartType.Ball;p.Size=spec[2]*(scale or 1);p.Color=Color3.fromRGB(167,178,184);p.Material=Enum.Material.SmoothPlastic;p.Anchored=true;p.CanCollide=false;p.CanQuery=false;p.Parent=model;table.insert(gray,{p=p,offset=CFrame.new(spec[1]*(scale or 1))})
  end;self.gray=gray
 end
 return self
end
function Penguin:update(state,deploy,power)
 local r=state.root;local yaw=r.yaw or 0;local cf=CFrame.new(Convert.vec(r.p))*CFrame.Angles(0,yaw,0);local bob=state.bob or 0;local body=CFrame.new(0,bob,0)
 self.cf=cf;self.state=state
 local techVisible=self.role=='hero'
 for _,d in self.parts do
  local relative=d.base
  if d.group then local side=if d.group=='L'then-1 else 1;relative=body*self.joints[d.group]*CFrame.Angles(0,0,side*1.18*deploy)*d.fromJoint
  elseif d.tech or d.marker then relative=body*relative end
  d.object.CFrame=cf*relative
  local alpha=d.transparency
  if d.marker or(d.tech and not techVisible)then alpha=1
  elseif d.name:match('^FaceSmile_')then alpha=if state.smile or(state.blink or 0)>.4 then 0 else 1
  elseif d.name:match('^FaceOpen_')or d.name:match('^FaceBrow_')then alpha=if state.smile or(state.blink or 0)>.4 then 1 else 0 end
  d.object.Transparency=alpha
  if d.cyan and techVisible then d.object.Material=if power>.05 then Enum.Material.Neon else Enum.Material.SmoothPlastic;d.object.Color=Color3.fromRGB(35,70,95):Lerp(Color3.fromRGB(69,217,255),math.clamp(power,0,1))end
 end
 for _,b in self.bones do
  if b.Name=='Body'then b.Transform=CFrame.new(0,bob,0)
  elseif b.Name=='Head'then b.Transform=CFrame.Angles(state.headPitch or 0,state.headYaw or 0,0)
  elseif b.Name=='FlipperL'then b.Transform=CFrame.Angles(0,0,state.flipper or 0)
  elseif b.Name=='FlipperR'then b.Transform=CFrame.Angles(0,0,-(state.flipper or 0))
  elseif b.Name=='FootL'then b.Transform=CFrame.new(0,state.footLiftL or 0,0)
  elseif b.Name=='FootR'then b.Transform=CFrame.new(0,state.footLiftR or 0,0)end
 end
 if self.receiver then self.receiver.CFrame=cf*body*self.backAnchor*CFrame.new(0,0,.32)end
 if self.gray then for _,g in self.gray do g.p.CFrame=cf*body*self.backAnchor*CFrame.new(0,0,.40*self.scale)*g.offset end end
end
function Penguin:emitter()
 return self.emitterPart.Position
end
return Penguin
