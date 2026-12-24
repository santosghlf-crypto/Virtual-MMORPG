"""Original desert ambience from an authored blueprint; no franchise assets."""
import sys,json,math,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));from prepare import compile_blueprint,rgb,shade
b=compile_blueprint(json.loads(Path(sys.argv[1]).read_text()));out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);W,D=b['size'];S=min(63,2048/max(W,D));width,height=round(W*S),round(D*S);rng=random.Random(b['seed']);inner=b['indoor']
base=(135,104,71) if inner else (189,145,84);im=Image.new('RGB',(width,height),base);dr=ImageDraw.Draw(im);defpt=lambda x,z:(round((x+W/2)*S),round((z+D/2)*S))
def pt(x,z):return defpt(x,z)
def polygon(coords,color):dr.polygon([pt(x,z) for x,z in coords],fill=color)
def line(coords,color,w=2):dr.line([pt(x,z) for x,z in coords],fill=color,width=max(1,w))
def rect(a,c,e,g,col):dr.rectangle((*pt(a,c),*pt(e,g)),fill=col)
def ellipse(x,z,rx,rz,col,width=3):dr.ellipse((*pt(x-rx,z-rz),*pt(x+rx,z+rz)),outline=col,width=width)
if not inner:
 # Broad wind-swept color ribbons, then individually drawn contours and grains.
 for i in range(25):
  z=-D/2+i*D/23;phase=rng.uniform(-2,2);pts=[(-W/2,z)]+[(x,z+math.sin(x*.17+phase)*.65+math.sin(x*.4+phase)*.24) for x in range(-int(W/2),int(W/2)+1)]+[(W/2,z+1.2),(-W/2,z+1.2)];polygon(pts,shade(base,rng.choice([-15,-9,-5,5,12,17])))
 for j in range(250):
  x=rng.uniform(-W/2,W/2);z=rng.uniform(-D/2,D/2);l=rng.uniform(.18,1.25);line([(x,z),(x+l*.45,z-.12),(x+l,z-.04)],shade(base,rng.choice([-23,-16,14,20])),rng.choice([1,2,3]))
 # Stone apron and irregular paved terraces. A central route visually connects gate and desert.
 rect(-3.8,-11.9,3.8,7.1,(151,117,77));rect(-18.8,-11.6,-4.3,5.5,(172,134,88));rect(4.3,-11.6,18.8,5.5,(174,139,93))
 for xx,a,z0,z1 in [(-18.8,-4.3,-11.6,5.5),(4.3,18.8,-11.6,5.5),(-3.8,3.8,-11.9,7.1)]:
  x=xx
  while x<a:
   z=z0
   while z<z1:
    ww=rng.uniform(.6,.95);hh=rng.uniform(1.1,1.6);rect(x,z,min(a,x+ww-.04),min(z1,z+hh-.04),shade((170,133,88),rng.randrange(-12,12)));z+=hh
   x+=.94
 for x in (-3.3,3.3):line([(x,-11.8),(x,7.3)],(212,170,104),4)
 for x,z in [(-16.7,12.7),(-9.5,11.8),(17.8,12.1),(20,4.5),(15.7,9.4)]:
  line([(x-1.4,z+.8),(x-.2,z+1.02),(x+1.3,z+.8)],(145,108,69),6)
 # Mark skiff landing apron with a nonliteral geometric craft emblem and dashed boundary.
 ellipse(11.3,-6.7,3.2,4.2,(213,179,119),5)
 for i in range(8):
  t=math.pi*i/4;line([(11.3+3.0*math.cos(t),-6.7+4*math.sin(t)),(11.3+3.35*math.cos(t),-6.7+4.35*math.sin(t))],(101,79,59),4)
else:
 # Tile tessellation is deliberately hand-varied rather than repeated uniform checker.
 for j in range(-int(D/2),int(D/2),2):
  for i in range(-int(W/2),int(W/2),2):
   c=shade(base,rng.randrange(-12,13));rect(i+.02,j+.02,i+1.96,j+1.96,c);line([(i+.08,j+.08),(i+1.87,j+.08)],shade(c,24),2);line([(i+.09,j+1.9),(i+1.91,j+1.86)],shade(c,-20),2)
 for x,g in [(-17.3,-6.2),(6.2,17.3)]:
  rect(x,-7.7,g,5.7,(150,120,87));
  for xx in (x+.25,g-.25):line([(xx,-7.4),(xx,5.4)],(90,68,50),5)
 # Ceremonial runner and compass mosaic around the water basin.
 rect(-3.2,-12.4,3.2,12.4,(91,79,62));rect(-2.9,-12.4,2.9,12.4,(108,90,67))
 for z in range(-11,12,2):polygon([(-2.6,z),(0,z+1.4),(2.6,z),(0,z-1.4)],(159,124,72));polygon([(-1.6,z),(0,z+.8),(1.6,z),(0,z-.8)],(68,100,91))
 for r in (2.55,3.0,3.3):ellipse(0,-1.7,r,r,(205,160,91),5)
 for i in range(12):
  t=i*math.pi/6;polygon([(3.15*math.cos(t),-1.7+3.15*math.sin(t)),(3.6*math.cos(t+.055),-1.7+3.6*math.sin(t+.055)),(3.6*math.cos(t-.055),-1.7+3.6*math.sin(t-.055))],(65,112,107))
# Warm inked seams, narrow service routes and ground contact embellishments.
for p in b['props']:
 x,z=p['at'];k=p['kind'];
 if k in ('dune_pillar','dune_statue','dune_water','dune_crate','dune_wind'):
  ellipse(x,z,0.93,0.62,(116,90,63),2)
im.save(out/'floor.png')
# Reusable hand-painted cloth texture with asymmetrical bands and controlled detail.
for name,c0 in [('cloth_rust',(153,83,57)),('cloth_teal',(75,115,108)),('cloth_sand',(205,170,112))]:
 image=Image.new('RGB',(512,512),c0);d=ImageDraw.Draw(image)
 for i in range(160):
  x,y=rng.randrange(512),rng.randrange(512);l=rng.randrange(10,85);d.polygon([(x,y),(x+l,y+rng.randrange(-3,4)),(x+l*.8,y+4),(x,y+6)],fill=shade(c0,rng.choice([-18,-10,10,18])))
 for z in (20,470):d.rectangle((0,z,512,z+13),fill=shade(c0,-65));d.line((0,z+4,512,z+4),fill=shade(c0,70),width=3)
 for x in range(20,500,50):d.line((x,35,x+9,61),fill=shade(c0,-40),width=2);d.line((x,450,x+7,469),fill=shade(c0,-40),width=2)
 image.save(out/(name+'.png'))
# Hand-painted water surface; circular, broken highlights and ripples, no high-cost reflection shader.
if inner:
 image=Image.new('RGB',(512,512),(46,113,103));d=ImageDraw.Draw(image)
 for i in range(110):
  x,y=rng.randrange(512),rng.randrange(512);l=rng.randrange(15,83);d.polygon([(x,y),(x+l*.6,y-4),(x+l,y+2),(x+l*.25,y+7)],fill=rng.choice([(58,135,122),(42,101,97),(55,129,116),(68,143,125)]))
 for i in range(14):
  r=50+i*15;a=rng.randrange(0,300);d.arc((256-r,256-r,256+r,256+r),a,a+rng.randrange(24,110),fill=rng.choice([(144,190,147),(99,170,148),(79,154,132)]),width=rng.choice([2,3,4]))
 for x,y in ((144,158),(201,141),(332,305),(277,350)):
  d.line((x-15,y,x+15,y-3),fill=(171,208,181),width=3)
 image.save(out/'water.png')
(out/'compiled.json').write_text(json.dumps(b,ensure_ascii=False,indent=2));print('DESERT BLUEPRINT PASS',b['name'],b['reachable_cells'])
