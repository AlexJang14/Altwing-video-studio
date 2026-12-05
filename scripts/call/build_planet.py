"""Bake an original spherical fractal-albedo map once; no online imagery or per-frame noise cost."""
from pathlib import Path
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[2];W=1536;H=768;out=np.zeros((H,W,3),np.uint8)
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def h(x,y,z):return np.mod(np.sin(x*127.1+y*311.7+z*74.7)*43758.5453,1)
def noise(p):
 i=np.floor(p);f=p-i;f=f*f*(3-2*f);x,y,z=i[...,0],i[...,1],i[...,2];a,b,c=f[...,0],f[...,1],f[...,2]
 def mix(v,w,t):return v*(1-t)+w*t
 return mix(mix(mix(h(x,y,z),h(x+1,y,z),a),mix(h(x,y+1,z),h(x+1,y+1,z),a),b),mix(mix(h(x,y,z+1),h(x+1,y,z+1),a),mix(h(x,y+1,z+1),h(x+1,y+1,z+1),a),b),c)
def fbm(p):
 x=0;a=.5
 for _ in range(5):x=x+a*noise(p);p=p*2.03+np.array([4.3,1.7,6.1]);a*=.5
 return x
phi=np.arange(W)/W*2*np.pi
for row in range(0,H,32):
 theta=np.arange(row,min(row+32,H))/(H-1)*np.pi
 n=np.stack(np.broadcast_arrays(-np.sin(theta[:,None])*np.cos(phi[None,:]),np.cos(theta[:,None]),np.sin(theta[:,None])*np.sin(phi[None,:])),axis=-1)
 land=smooth(.47,.57,fbm(n*5.2));a=np.array([.015,.065,.13])*(1-land[...,None])+np.array([.11,.19,.15])*land[...,None];cloud=smooth(.51,.66,fbm(n*21+np.array([5,0,2])))*.77;a=a*(1-cloud[...,None])+np.array([.72,.78,.80])*cloud[...,None]
 a=np.where(a<=.0031308,a*12.92,1.055*np.power(a,1/2.4)-.055);out[row:row+len(theta)]=np.clip(a*255,0,255).astype(np.uint8)
Image.fromarray(out).save(R/'public/call/original-planet.png',optimize=True)
print('Original spherical albedo map baked; no external source image')
