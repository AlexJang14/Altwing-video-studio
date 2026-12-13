--!nonstrict
-- Source-only production controller. Never labels an unexecuted proof as passed.
local RunService=game:GetService('RunService')
if not RunService:IsStudio()then warn('AltWing cinema is a Studio-only film set.');return end
local Players=game:GetService('Players');local ContentProvider=game:GetService('ContentProvider');local HttpService=game:GetService('HttpService');local UserInputService=game:GetService('UserInputService')
local pkg=game:GetService('ReplicatedStorage'):WaitForChild('AltWing')
local Motion=require(pkg.Motion);local Convert=require(pkg.Convert);local Penguin=require(pkg.WangdooController);local R15=require(pkg.R15Controller);local World=require(pkg.WorldController);local Hud=require(pkg.Hud)
local player=Players.LocalPlayer;local hud=Hud.new(player:WaitForChild('PlayerGui'));hud:status('Import Wangdoo-Scout-Rig.fbx into Assets as Wangdoo, then press Play again.')
local assets=pkg:WaitForChild('Assets');local imported=assets:FindFirstChild('Wangdoo')
local ok,problem=pcall(function()Penguin.validate(imported)end)
if not ok then hud:status(tostring(problem));warn('ALTWING_PREFLIGHT_BLOCKED',problem);return end
local fetchFailed=0;local content={}
for _,o in imported:GetDescendants()do if o:IsA('MeshPart')or o:IsA('SurfaceAppearance')then table.insert(content,o)end end
hud:status('Loading your imported meshes and textures…')
local loaded,loadError=pcall(function()ContentProvider:PreloadAsync(content,function(_,status)if status~=Enum.AssetFetchStatus.Success then fetchFailed+=1 end end)end)
if not loaded or fetchFailed>0 then hud:status('Asset loading failed. Check the imported mesh/texture permissions and Importer warnings.');warn('ALTWING_ASSET_LOAD_BLOCKED',fetchFailed,loadError);return end
local old=workspace:FindFirstChild('AltWingActors');if old then old:Destroy()end
local actors=Instance.new('Folder');actors.Name='AltWingActors';actors.Parent=workspace
local hero=Penguin.new(imported,actors,'Wangdoo','hero',1);local explorer=R15.new(assets.AstronautR15,actors);local world=World.new(workspace:WaitForChild('AltWingWorld'),actors,imported)
local camera=workspace.CurrentCamera;while not camera do workspace:GetPropertyChangedSignal('CurrentCamera'):Wait();camera=workspace.CurrentCamera end
camera.CameraType=Enum.CameraType.Scriptable;camera.FieldOfViewMode=Enum.FieldOfViewMode.Vertical
local running=false;local start=0;local mode='proof';local currentTime=0;local proofFinished=false;local proofVisual='UNVERIFIED';local record={frames=0,elapsed=0,errors={},proofVisual='UNVERIFIED',studioExecuted=true}
local panel=Instance.new('Frame');panel.Name='StudioControls';panel.Position=UDim2.fromScale(.10,.65);panel.Size=UDim2.fromScale(.80,.25);panel.BackgroundColor3=Color3.fromRGB(15,25,37);panel.Parent=hud.frame
local function button(text,y)
 local b=Instance.new('TextButton');b.Size=UDim2.fromScale(.9,.26);b.Position=UDim2.fromScale(.05,y);b.Text=text;b.TextScaled=true;b.Font=Enum.Font.GothamBold;b.TextColor3=Color3.fromRGB(247,242,230);b.BackgroundColor3=Color3.fromRGB(35,75,95);b.Parent=panel;return b
end
local proofButton=button('Run 12-second Studio proof',.05);local episodeButton=button('Inspect proof before enabling episode',.38);episodeButton.Active=false;episodeButton.AutoButtonColor=false
local note=Instance.new('TextLabel');note.Size=UDim2.fromScale(.9,.22);note.Position=UDim2.fromScale(.05,.72);note.Text='Audio is supplied separately for capture muxing. No finished video is assumed.';note.TextScaled=true;note.TextWrapped=true;note.TextColor3=Color3.fromRGB(220,219,205);note.BackgroundTransparency=1;note.Parent=panel
local function report()
 local result={environment='Roblox Studio',scope='Actual current Studio session only',mode=mode,renderedFramesObserved=record.frames,elapsedSeconds=currentTime,averageObservedRenderFPS=if currentTime>0 then record.frames/currentTime else 0,errors=record.errors,proofVisual=proofVisual,r15=explorer:report(),world=world:report(),finalMP4Exists=false,frameCapturePerformedByThisScript=false}
 print('ALTWING_STUDIO_RESULT '..HttpService:JSONEncode(result));return result
end
local function stop(reason)
 running=false;UserInputService.MouseIconEnabled=true;panel.Visible=true
 if mode=='proof'and currentTime>=11.95 and not reason then
  local poseReport=explorer:report();proofFinished=poseReport.enginePoseStatus=='PASS'and record.frames>=300
  if proofFinished then episodeButton.Active=true;episodeButton.AutoButtonColor=true;episodeButton.Text='I inspected this proof — run 60s episode';hud:status('Proof playback completed. Visually check proportions, steps, wings, camera and clipping before continuing.')
  else episodeButton.Active=false;episodeButton.AutoButtonColor=false;hud:status('Proof runtime/frame-rate check failed. Inspect Output; the full episode remains blocked.')end
 else hud:status(reason or 'Episode timeline ended. Verify your actual capture before exporting any final MP4.')end
 report()
end
local function begin(nextMode)
 if running then return end
 if nextMode=='proof'then proofFinished=false;proofVisual='UNVERIFIED';episodeButton.Active=false;episodeButton.AutoButtonColor=false;episodeButton.Text='Inspect proof before enabling episode'end
 if nextMode=='episode'then
  if not proofFinished or not episodeButton.Active then return end
  local aspect=camera.ViewportSize.X/camera.ViewportSize.Y
  if math.abs(aspect-9/16)>.035 then hud:status('Use Studio Device Emulator: custom1080×1920 portrait. Then start the episode again.');return end
  proofVisual='OWNER_REPORTED_PASS';record.proofVisual=proofVisual
 end
 mode=nextMode;record.frames=0;record.errors={};explorer.observedFrames=0;explorer.maxObservedPositionError=0;explorer.maxObservedRotationError=0;explorer.minObservedBootY=math.huge;explorer.maxObservedBothBootHover=0;currentTime=0;panel.Visible=false;UserInputService.MouseIconEnabled=false
 for n=3,1,-1 do hud:status('CAPTURE LEADER\n'..n);task.wait(1)end
 start=os.clock();running=true;print('ALTWING_TIMELINE_START '..mode..' '..tostring(start))
end
proofButton.Activated:Connect(function()begin('proof')end)
episodeButton.Activated:Connect(function()begin('episode')end)
UserInputService.InputBegan:Connect(function(input,processed)if not processed and input.KeyCode==Enum.KeyCode.Escape and running then stop('Stopped by operator; no acceptance result inferred.')end end)
local pre=RunService.PreSimulation:Connect(function()
 if not running then return end
 currentTime=math.min(os.clock()-start,if mode=='proof'then 12 else 60)
 local success,err=pcall(function()
  local w=Motion.wang(currentTime,mode);local props=Motion.props(currentTime,mode)
  hero:update(w,props.deploy,props.scan);explorer:update(currentTime,mode);world:update(currentTime,mode,hero)
 end)
 if not success then table.insert(record.errors,tostring(err));stop('Runtime error: '..tostring(err))end
end)
local render=RunService.RenderStepped:Connect(function()
 if not running then return end
 explorer:observe();record.frames+=1
 local c=Motion.camera(currentTime,mode);camera.CFrame=CFrame.lookAt(Convert.vec(c.p),Convert.vec(c.look));camera.FieldOfView=c.fov
 hud:update(currentTime,Motion.props(currentTime,mode),mode)
 if currentTime>=(if mode=='proof'then 12 else 60)then stop()end
end)
hero:update(Motion.wang(0,'proof'),0,0);explorer:update(0,'proof');world:update(0,'proof',hero)
local first=Motion.camera(0,'proof');camera.CFrame=CFrame.lookAt(Convert.vec(first.p),Convert.vec(first.look));camera.FieldOfView=first.fov
hud:status('Meshes loaded. Start the Studio proof; inspect it before the full episode.');panel.Visible=true
script.Destroying:Connect(function()pre:Disconnect();render:Disconnect();UserInputService.MouseIconEnabled=true;actors:Destroy();hud:destroy()end)
