--!nonstrict
local CaptionData=require(script.Parent.CaptionData)
local Hud={};Hud.__index=Hud
local pearl=Color3.fromRGB(247,242,230);local gold=Color3.fromRGB(230,187,101);local cyan=Color3.fromRGB(69,217,255)
local function label(parent,name,pos,size,text,color)
 local l=Instance.new('TextLabel');l.Name=name;l.Position=UDim2.fromScale(pos[1],pos[2]);l.Size=UDim2.fromScale(size[1],size[2]);l.BackgroundTransparency=1;l.Font=Enum.Font.GothamBold;l.TextColor3=color or pearl;l.TextScaled=true;l.TextWrapped=true;l.Text=text;l.Parent=parent
 local limit=Instance.new('UITextSizeConstraint');limit.MinTextSize=12;limit.MaxTextSize=76;limit.Parent=l;return l
end
function Hud.new(playerGui)
 local old=playerGui:FindFirstChild('AltWingCinema');if old then old:Destroy()end
 local gui=Instance.new('ScreenGui');gui.Name='AltWingCinema';gui.IgnoreGuiInset=true;gui.ResetOnSpawn=false;gui.DisplayOrder=1000;gui.Parent=playerGui
 local frame=Instance.new('Frame');frame.Name='PortraitSafeFrame';frame.AnchorPoint=Vector2.new(.5,.5);frame.Position=UDim2.fromScale(.5,.5);frame.Size=UDim2.fromScale(1,1);frame.BackgroundTransparency=1;frame.Parent=gui
 local aspect=Instance.new('UIAspectRatioConstraint');aspect.AspectRatio=9/16;aspect.DominantAxis=Enum.DominantAxis.Height;aspect.Parent=frame
 local black=Instance.new('Frame');black.Name='CutToBlack';black.Size=UDim2.fromScale(1,1);black.BackgroundColor3=Color3.new(0,0,0);black.BorderSizePixel=0;black.ZIndex=20;black.Visible=false;black.Parent=gui
 local self=setmetatable({gui=gui,frame=frame,black=black},Hud)
 self.brand=label(frame,'Brand',{.06,.06},{.88,.07},'AN ALTWING ORIGINAL.',gold)
 self.intro=label(frame,'Intro',{.06,.18},{.88,.13},'',pearl)
 self.caption=label(frame,'Captions',{.055,.73},{.89,.11},'',pearl);self.caption.BackgroundColor3=Color3.fromRGB(10,22,34);self.caption.BackgroundTransparency=.13
 self.choice=Instance.new('Frame');self.choice.Name='AudienceVote';self.choice.Position=UDim2.fromScale(.06,.59);self.choice.Size=UDim2.fromScale(.88,.21);self.choice.BackgroundColor3=Color3.fromRGB(13,24,35);self.choice.BackgroundTransparency=.12;self.choice.BorderSizePixel=0;self.choice.Parent=frame
 label(self.choice,'A',{.03,.05},{.45,.30},'A — RELEASE THE WING',cyan)
 label(self.choice,'B',{.52,.05},{.45,.30},'B — RISK THE BOOST',gold)
 label(self.choice,'AText',{.03,.38},{.45,.28},'Detach. Try to escape.',pearl)
 label(self.choice,'BText',{.52,.38},{.45,.28},'Try an unstable Boost.',pearl)
 label(self.choice,'Comment',{.05,.74},{.90,.20},'COMMENT A OR B.',pearl)
 self.invitation=label(frame,'Invitation',{.06,.82},{.88,.055},'FIND MY WING — ALTWING.ORG.',cyan)
 self.purpose=label(frame,'RealPurpose',{.08,.88},{.84,.045},'Explore your engineering interests.',pearl)
 self.message=label(frame,'Message',{.06,.10},{.88,.12},'',gold)
 self.count=label(frame,'Countdown',{.10,.12},{.8,.14},'',gold)
 return self
end
function Hud:status(text)
 self.frame.Visible=true;self.black.Visible=false;self.brand.Text='ALTWING · STUDIO SOURCE';self.brand.Visible=true;self.intro.Text=text;self.intro.Visible=true
 self.caption.Visible=false;self.choice.Visible=false;self.invitation.Visible=false;self.purpose.Visible=false;self.message.Visible=false;self.count.Visible=false
end
function Hud:update(t,props,mode)
 self.frame.Visible=not props.black;self.black.Visible=props.black;if props.black then return end
 self.brand.Visible=t<3;self.brand.Text='AN ALTWING ORIGINAL.'
 self.intro.Visible=t>=5 and t<7.2;self.intro.Text='HELP.\nTHEY TOOK MY WING.'
 self.message.Visible=(t>=7.2 and t<10.8)or(t>=20.9 and t<23)or(props.choice and t<51)
 self.message.Text=if t<10.8 then 'WANGDOO — YOUR ALTWING GUIDE.'elseif t<23 then 'UNREGISTERED WING'else 'EVERYONE HAS THEIR OWN WINGS.'
 local choice=mode~='proof'and props.choice and(t<51 or t>=57.5);self.choice.Visible=choice;self.invitation.Visible=choice and t<51;self.purpose.Visible=self.invitation.Visible
 self.count.Visible=props.countdown~=nil;self.count.Text=if props.countdown then 'REPLACEMENT IN\n'..tostring(props.countdown)..'…'else''
 self.caption.Position=UDim2.fromScale(.055,if choice then .43 elseif t>=55.4 and t<57.5 then .10 else .73)
 local text='';if mode~='proof'then for _,c in CaptionData do if t>=c.at and t<c.finish then text=c.text;break end end end
 self.caption.Text=text;self.caption.Visible=text~=''
 if mode=='proof'then self.brand.Visible=true;self.brand.Text='12-SECOND STUDIO PROOF';self.message.Visible=true;self.message.Text=if t<6 then'WALK · R15 + WANGDOO'else'SCOUT WING · BACK DEPLOYMENT';self.intro.Visible=false;self.count.Visible=false;self.choice.Visible=false;self.invitation.Visible=false;self.purpose.Visible=false end
end
function Hud:destroy() self.gui:Destroy()end
return Hud
