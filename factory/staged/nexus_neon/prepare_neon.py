"""Original night street art and image-generated architectural albedo/emissive maps."""
import design_neon
from prepare import compile_blueprint,footprint,shade
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import json,sys,math,random
import numpy as np
base=Path(__file__).parent;b=compile_blueprint(json.loads((base/'district.json').read_text()));out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);W,D=b['size'];hx,hz=W/2,D/2;s=2048/max(W,D);rng=random.Random(b['seed']);im=Image.new('RGB',(round(W*s),round(D*s)),(35,48,62));d=ImageDraw.Draw(im)
def pt(x,z):return int((x+hx)*s),int((z+hz)*s)
def rect(x,z,X,Z,c,outline=None,width=1):d.rectangle((*pt(x,z),*pt(X,Z)),fill=c,outline=outline,width=width)
def line(q,c,w=2):d.line([pt(x,z) for x,z in q],fill=c,width=w)
def poly(q,c):d.polygon([pt(x,z) for x,z in q],fill=c)
def label(x,z,text,c=(160,192,205),size=.50):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',max(12,int(size*s)));d.text(pt(x,z),text,font=f,fill=c,stroke_width=1,stroke_fill=(25,34,46))
for x,z,X,Z,c in [(-36,-28,-6,-4,(50,59,74)),(6,-28,36,-4,(55,58,77)),(-36,8,-6,28,(64,48,66)),(6,8,36,28,(45,62,72))]:
 rect(x,z,X,Z,c)
 for j in range(int((Z-z)/1.1)+1):
  a=z+j*1.1
  for i in range(int((X-x)/1.4)+1):
   xx=x+i*1.4;xx2=min(X,xx+1.36);a2=min(Z,a+1.06)
   if xx2>xx and a2>a:rect(xx,a,xx2,a2,shade(c,rng.randrange(-10,12)),(28,37,49),1)
for x in (-20.5,20.5):rect(x-1.5,-28,x+1.5,28,(28,39,53))
rect(-6,-28,6,28,(24,36,50));rect(-36,-4,36,8,(28,39,52))
# Wet asphalt and brushed pigment, bounded paint; highlighted curbs.
for a in (-5.9,5.9):
 for z1,z2 in [(-28,-4),(8,28)]:
  line([(a,z1),(a,z2)],(117,151,175),4);line([(a*.90,z1),(a*.90,z2)],(58,112,140),2)
for z in (-3.9,7.9):
 for x1,x2 in [(-36,-6),(6,36)]:line([(x1,z),(x2,z)],(111,153,173),4)
for z in list(range(-27,-5,3))+list(range(10,28,3)):rect(-.06,z,.06,z+1.35,(133,149,170))
for x in list(range(-35,-6,3))+list(range(8,36,3)):rect(x,2.0,x+1.35,2.12,(133,149,170))
for z in (-5.3,9.3):
 for j in range(12):
  x=-5.2+j*.90;rect(x,z-.40,x+.41,z+.40,(135,160,184))
for x in (-7,7):
 for j in range(11):
  z=-3.15+j*.90;rect(x-.42,z,x+.42,z+.42,(135,160,184))
# Reflection strips are baked (cheap) and follow illuminated façades, not arbitrary random neon.
overlay=Image.new('RGB',im.size,(0,0,0));q=ImageDraw.Draw(overlay)
for l in b['lights']:
 x,z=l['at'];c=tuple(int(l['color'][i:i+2],16) for i in (1,3,5))
 for j in range(35):
  xx=x+rng.uniform(-3.8,3.8);zz=z+rng.uniform(-4.6,4.7);length=rng.uniform(.12,1.75);cc=tuple(int(v*rng.uniform(.05,.28)) for v in c)
  q.line([pt(xx,zz),pt(xx+.04,zz+length)],fill=cc,width=rng.choice([1,2,3]))
overlay=overlay.filter(ImageFilter.GaussianBlur(1.4));im=Image.fromarray(np.uint8(np.minimum(255,np.asarray(im,dtype=np.uint16)+np.asarray(overlay,dtype=np.uint16))));d=ImageDraw.Draw(im)
for p in b['props']:
 x,z=p['at'];w,h=footprint(p);k=p['kind']
 if k.startswith('nx_neon_') and w>5:
  rect(x-w/2-.07,z-h/2-.07,x+w/2+.07,z+h/2+.07,None,(85,116,138),3)
 if k=='nx_neon_vendor':line([(x-w/2,z+h/2+.20),(x+w/2,z+h/2+.20)],(142,88,143),4)
for i in range(4400):
 x=rng.randrange(im.width-6);z=rng.randrange(im.height-2);c=im.getpixel((x,z));d.line((x,z,x+rng.randrange(1,7),z),fill=shade(c,rng.randrange(-14,14)),width=1)
label(-5.1,26,'NEXUS • VIA CENTRAL',size=.5)
im.save(out/'floor.png')
# Extract generated original orthographic quadrants. Separate emission map selects lit pixels by brightness & saturation.
a=Image.open(base/'facade_atlas.png').convert('RGB');w,h=a.size
for idx,name in enumerate(['facade_mega','facade_shop','facade_spire','facade_factory']):
 x=idx%2*w//2;y=idx//2*h//2
 tile=a.crop((x+2,y+2,x+w//2-2,y+h//2-2)).resize((512,512),Image.Resampling.LANCZOS)
 tile.save(out/(name+'.png'));ar=np.asarray(tile,dtype=np.float32)/255.;mx=ar.max(axis=-1);mn=ar.min(axis=-1);lum=ar.mean(axis=-1)
 f=np.clip((mx-.32)/.55,0,1)*np.clip((mx-mn+.13)/.32,0,1)*(np.clip((lum-.12)/.32,0,1))
 em=np.uint8(np.clip(ar*f[:,:,None]*255,0,255));Image.fromarray(em).save(out/(name+'_em.png'))
(out/'compiled.json').write_text(json.dumps(b,ensure_ascii=False,indent=2));print('NEON BLUEPRINT PASS',len(b['props']),b['reachable_cells'])
