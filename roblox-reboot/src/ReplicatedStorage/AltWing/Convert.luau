--!nonstrict
local C={}
function C.vec(v) return Vector3.new(v[1],v[2],v[3]) end
function C.frame(f)
 local q=f.q;local x,y,z,w=q[1],q[2],q[3],q[4]
 return CFrame.fromMatrix(C.vec(f.p),Vector3.new(1-2*(y*y+z*z),2*(x*y+z*w),2*(x*z-y*w)),Vector3.new(2*(x*y-z*w),1-2*(x*x+z*z),2*(y*z+x*w)),Vector3.new(2*(x*z+y*w),2*(y*z-x*w),1-2*(x*x+y*y)))
end
function C.srgb(x) return if x<=.0031308 then x*12.92 else 1.055*x^(1/2.4)-.055 end
function C.color(v) return Color3.new(C.srgb(v[1]),C.srgb(v[2]),C.srgb(v[3])) end
function C.normalFrame(p,up,positiveZ)
 local back=positiveZ.Unit;local right=up:Cross(back).Unit;return CFrame.fromMatrix(p,right,back:Cross(right).Unit,back)
end
return C
