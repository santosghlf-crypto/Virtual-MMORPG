"""Paint modular transit surfaces, wayfinding, plazas, runways and contact markings."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys,math,random
import design
from prepare import compile_blueprint,footprint,shade,rgb
b=compile_blueprint(json.loads(Path(sys.argv[1]).read_text()));out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
W,D=b['size'];scale=2048/max(W,D);rng=random.Random(b['seed']);S=b['sector'];im=Image.new('RGB',(round(W*scale),round(D*scale)),(49,66,84));d=ImageDraw.Draw(im)
def pt(x,z):return round((x+W/2)*scale),round((z+D/2)*scale)
def rect(x,z,X,Z,c,outline=None,width=1):d.rectangle((*pt(x,z),*pt(X,Z)),fill=c,outline=outline,width=width)
def line(coords,c,w=3):d.line([pt(x,z) for x,z in coords],fill=c,width=w)
def poly(coords,c):d.polygon([pt(x,z) for x,z in coords],fill=c)
def ring(x,z,r,rz,c,w=5):d.ellipse((*pt(x-r,z-rz),*pt(x+r,z+rz)),outline=c,width=w)
def label(x,z,s,size=0.40,c=(164,198,220)):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',max(12,int(scale*size)));d.text(pt(x,z),s,font=f,fill=c,stroke_width=1,stroke_fill=(35,48,65))
for room in b['rooms']:
 x,z,X,Z=room['rect'];c=rgb(room['color'])
 if S=='market':
  if room['id']=='bazaar':c=(67,68,100)
  if room['id']=='food':c=(67,86,91)
 if S=='corp' and room['id']=='plaza':c=(81,105,121)
 if S=='industry' and room['id']=='storage':c=(66,67,76)
 rect(x,z,X,Z,c)
 for j in range(math.ceil((Z-z)/1.75)):
  a=z+j*1.75
  for i in range(math.ceil((X-x)/2.1)):
   q=x+i*2.1;q2=min(X,q+2.06);a2=min(Z,a+1.71);t=shade(c,rng.randrange(-11,11));rect(q,a,q2,a2,t,(37,50,68),2)
   line([(q+.03,a+.04),(q2-.03,a+.04)],shade(t,21),2)
   if rng.random()<.24:line([(q+.17,a2-.14),(min(q+.42,q2),a2-.14)],shade(t,33),2)
 label(x+.45,Z-.65,room['label'],.35)
# Transit central runway / promenade, each side delineated with luminous painted lines.
rect(-3.1,-D/2+.8,3.1,D/2-.8,(68,87,111))
for x in (-2.95,2.95):
 line([(x,-D/2+.8),(x,D/2-.8)],(118,208,232),5)
 for z in range(-int(D/2)+2,int(D/2)-1,2):
  rect(x-.07,z,x+.07,z+.6,(187,215,226))
for z in range(-int(D/2)+3,int(D/2)-1,5):
 poly([(-.65,z+.7),(0,z),(+.65,z+.7),(+.38,z+.9),(0,z+.45),(-.38,z+.9)],(130,180,207))
for p in b['props']:
 x,z=p['at'];k=p['kind'];w,h=footprint(p);dark=(42,56,76);bright=(116,161,191)
 if k=='nx_ship':
  for a in (0,1,2):ring(x,z,w/2+.7+a*.18,h/2+.7+a*.18,(130,200,222) if a!=1 else (46,67,87),4)
  label(x-w/2-.3,z+h/2+.8,'PAD A' if x<0 else 'PAD B',.42)
 elif k in ('nx_holo','nx_garden','nx_reactor'):
  ring(x,z,w/2+.35,h/2+.35,(105,193,226) if k!='nx_garden' else (107,178,165),4)
  ring(x,z,w/2+.53,h/2+.53,dark,3)
 elif k in ('nx_freight','nx_tank','nx_workbench','nx_server'):
  rect(x-w/2-.09,z-h/2-.09,x+w/2+.09,z+h/2+.09,None,bright,3)
  if S=='industry':
   for j in range(3):line([(x-w/2+j*.28,z+h/2+.1),(x-w/2+.16+j*.28,z+h/2+.29)],(195,152,93),4)
 else:rect(x-w/2-.06,z-h/2-.06,x+w/2+.06,z+h/2+.06,None,dark,2)
# Distinct large-scale graphic identity by district. Strategic outlines and direction signage.
if S=='market':
 for x in (-15,15):
  for z in (-8,3):
   for dx in (-3.5,3.5):
    line([(x+dx,z-2.4),(x+dx,z+2.4)],(153,111,179) if x<0 else (105,173,164),5)
 for z in (10,-6):label(-2.7,z,'NEXUS',.40,(183,176,232))
if S=='corp':
 for x in (-14,14):
  line([(x-6,8),(x+6,8)],(159,183,207),6);line([(x-6,16),(x+6,16)],(159,183,207),4)
# Painted cable routes, not extra collision geometry.
if S=='industry':
 for x in (-4.2,4.2):
  for dx,c in [(0,(120,165,196)),(.18,(166,119,203)),(-.18,(90,138,164))]:line([(x+dx,-11),(x+dx,9)],c,4)
if S=='corp':
 for x in (-14,14):
  for z in (-11,12):ring(x,z,4.5,4.1,(130,162,205),3)
if S=='market':
 for z in (-8,5):
  for r in (3.6,3.9):ring(0,z,r,r,(145,153,204),4)
for i in range(1100):
 x=rng.randrange(im.width-6);z=rng.randrange(im.height-1);a=im.getpixel((x,z));d.line((x,z,x+rng.randrange(2,7),z),fill=shade(a,rng.choice([-13,12])),width=1)
im.save(out/'floor.png');(out/'compiled.json').write_text(json.dumps(b,ensure_ascii=False,indent=2));print('NEXUS BLUEPRINT PASS',S,b['reachable_cells'])
