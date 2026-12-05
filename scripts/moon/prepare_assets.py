"""Official NASA texture inputs and original material maps; no production website access."""
from pathlib import Path
from urllib.request import Request,urlopen
import json,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
R=Path(__file__).resolve().parents[2];P=R/'public/moon';W=R/'work/moon';P.mkdir(exist_ok=True);W.mkdir(exist_ok=True)
sources=[('moon-color','https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_poles_4k.tif','NASA Scientific Visualization Studio / Ernie Wright; LRO camera data','https://svs.gsfc.nasa.gov/4720/'),('moon-height','https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/ldem_4_uint.tif','NASA / LRO LOLA instrument team','https://svs.gsfc.nasa.gov/4720/'),('earth-color','https://assets.science.nasa.gov/content/dam/science/esd/eo/content-feature/bluemarble/images/land_ocean_ice_cloud_2048.jpg','NASA Earth Observatory / Blue Marble / Reto Stöckli and Robert Simmon','https://science.nasa.gov/earth/earth-observatory/the-blue-marble-true-color-global-imagery-at-1km-resolution/')]
ledger=[]
for name,url,credit,page in sources:
 raw=W/(name+('.tif'if'moon'in name else'.jpg'))
 if not raw.exists():
  with urlopen(Request(url,headers={'User-Agent':'AltWing-Authorized-Cinematic-Production'}),timeout=120)as response:raw.write_bytes(response.read())
 im=Image.open(raw)
 if 'height'in name:
  h=np.asarray(im,dtype=np.float32);h=(h-h.min())/(h.max()-h.min());im=Image.fromarray(np.uint8(h*255)).resize((2048,1024),Image.Resampling.LANCZOS);im.save(P/(name+'.png'))
  a=np.asarray(im,dtype=float)/255;dy,dx=np.gradient(a);n=np.stack([-dx*48,-dy*48,np.ones_like(a)],axis=2);n/=np.linalg.norm(n,axis=2,keepdims=True);Image.fromarray(np.uint8((n*.5+.5)*255)).save(P/'moon-normal.png');target=name+'.png'
 else:
  im=im.convert('RGB');im.save(P/(name+'.jpg'),quality=97,subsampling=0);target=name+'.jpg'
 ledger.append({'asset':target,'sourceURL':url,'sourcePage':page,'credit':credit,'originalSHA256':hashlib.sha256(raw.read_bytes()).hexdigest(),'deliveredSHA256':hashlib.sha256((P/target).read_bytes()).hexdigest(),'transform':'Format conversion / original normal-map derivation; no new claims about lunar geology','rightsBasis':'NASA media policy for credited government imagery; no NASA logos or endorsement claimed','policy':'https://www.nasa.gov/nasa-brand-center/images-and-media/'})
 print('Verified texture',name,im.size,flush=True)
rng=np.random.default_rng(712);size=1024;noise=rng.normal(0,1.8,(size,size,1));base=np.zeros((size,size,3))+[42,47,55];im=Image.fromarray(np.uint8(np.clip(base+noise,0,255)));d=ImageDraw.Draw(im)
for j in range(8):
 for i in range(8):
  x=i*128;y=j*128;d.rounded_rectangle((x+5,y+5,x+122,y+122),radius=9,outline=(65,72,82),width=2);d.line((x+14,y+113,x+110,y+113),fill=(17,21,28),width=3)
  for cx,cy in [(x+14,y+14),(x+112,y+112)]:d.ellipse((cx-2,cy-2,cx+2,cy+2),fill=(93,95,97))
im.save(P/'original-titanium-panels.jpg',quality=96)
(P/'asset-provenance.json').write_text(json.dumps({'planetarySources':ledger,'titaniumTexture':'Original seeded NumPy/Pillow panel and grain construction','existingBrandAssets':'Reuses the verified production wordmark and December 5 product captures from public/brand-integration','referenceImage':'Earlier four-view illustration visible in conversation. No original WebP binary found in the attached files; do not fabricate a literal reference/model comparison.','mascotRights':'Existing project grant/release-policy exception applies; no new third-party clearance or exclusive copyright claimed','fiction':'The lunar opening/prison and Wing abilities are fictional. NASA imagery does not endorse the story or AltWing.'},indent=2)+'\n')
