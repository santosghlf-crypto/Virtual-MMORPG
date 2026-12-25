"""Hand-painted urban road network with lane markings, pavement, crosswalks and city blocks."""
import design_city
from prepare import compile_blueprint,footprint,shade,rgb
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys,math,random
b=compile_blueprint(json.loads(Path(sys.argv[1]).read_text()));out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);W,D=b['size'];hx,hz=W/2,D/2;S=b['sector'];scale=2048/max(W,D);rng=random.Random(b['seed']);im=Image.new('RGB',(round(W*scale),round(D*scale)),(65,82,102));d=ImageDraw.Draw(im)
def pt(x,z):return round((x+hx)*scale),round((z+hz)*scale)
def rect(x,z,X,Z,c,outline=None,width=1):d.rectangle((*pt(x,z),*pt(X,Z)),fill=c,outline=outline,width=width)
def line(coords,c,w=3):d.line([pt(x,z) for x,z in coords],fill=c,width=w)
def poly(coords,c):d.polygon([pt(x,z) for x,z in coords],fill=c)
def ring(x,z,r,rz,c,w=5):d.ellipse((*pt(x-r,z-rz),*pt(x+r,z+rz)),outline=c,width=w)
def label(x,z,s,size=.4,c=(207,225,239)):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',max(12,int(scale*size)));d.text(pt(x,z),s,font=f,fill=c,stroke_width=1,stroke_fill=(41,51,68))
# Four fully open blocks. Paved sidewalks, distinct pavement mosaic and raised-looking curbs.
for room in b['rooms'][:4]:
 x,z,X,Z=room['rect'];c=rgb(room['color']);rect(x,z,X,Z,c)
 for j in range(math.ceil((Z-z)/1.5)):
  a=z+j*1.5
  for i in range(math.ceil((X-x)/1.8)):
   q=x+i*1.8;q2=min(X,q+1.76);a2=min(Z,a+1.46);t=shade(c,rng.randrange(-10,11));rect(q,a,q2,a2,t,(64,78,94),1)
   line([(q+.03,a+.04),(q2-.03,a+.04)],shade(t,15),1)
 # Frontage curb in light and shadow, inset walkable public strip.
 sx=X if X<0 else x;sz=Z if Z<0 else z
 line([(sx,z),(sx,Z)],(177,192,205),5)
 line([(x,sz),(X,sz)],(177,192,205),5)
 label(x+.45,Z-.65,room['label'],.44)
# Intersecting wide dark asphalt strips and bright road edges.
rect(-5,-hz,5,hz,(42,54,73));rect(-hx,-4,hx,4,(42,54,73))
for x in [-4.85,4.85]:
 for a,Z in [(-hz,-4),(4,hz)]:
  line([(x,a),(x,Z)],(182,200,210),4)
  line([(x*.87,a),(x*.87,Z)],(107,167,190),2)
for z in [-3.85,3.85]:
 for a,X in [(-hx,-5),(5,hx)]:
  line([(a,z),(X,z)],(182,200,210),4)
  line([(a,z*.87),(X,z*.87)],(107,167,190),2)
for z in list(range(-int(hz)+1,-5,3))+list(range(6,int(hz),3)):rect(-.08,z,.08,z+1.30,(194,203,220))
for x in list(range(-int(hx)+1,-6,3))+list(range(7,int(hx),3)):rect(x,-.08,x+1.30,.08,(194,203,220))
# Crosswalks all four arms of the junction; no barricades in circulation.
for z in (-5.2,5.2):
 for j in range(10):
  x=-4.1+j*.86;rect(x,z-.40,x+.42,z+.40,(193,207,221))
for x in (-6.25,6.25):
 for j in range(8):
  z=-3.1+j*.87;rect(x-.42,z,x+.42,z+.42,(193,207,221))
# Road markings: long flow arrows and a district transit route.
for z in (-hz+6,-11,11,hz-6):
 for x,sgn in [(-2,-1),(2,1)]:
  poly([(x,z+sgn*.65),(x-.52,z-sgn*.07),(x-.18,z-sgn*.07),(x-.18,z-sgn*.70),(x+.18,z-sgn*.70),(x+.18,z-sgn*.07),(x+.52,z-sgn*.07)],(109,151,175))
for x in (-hx+6,-15,15,hx-6):
 for z,sgn in [(-1,1),(1,-1)]:
  poly([(x+sgn*.7,z),(x-sgn*.08,z-.48),(x-sgn*.08,z-.16),(x-sgn*.65,z-.16),(x-sgn*.65,z+.16),(x-sgn*.08,z+.16),(x-sgn*.08,z+.48)],(109,151,175))
# Painted curb frontage pads, ship apron, sidewalk planters and cable routes.
for p in b['props']:
 x,z=p['at'];k=p['kind'];w,h=footprint(p)
 if k=='nx_ship':
  rect(x-w/2-.65,z-h/2-.65,x+w/2+.65,z+h/2+.65,(57,73,92),(154,191,210),4)
  ring(x,z,w/2+.35,h/2+.35,(127,209,234),5)
  label(x-w/2,z+h/2+.45,'DOCA A' if x<0 else 'DOCA B',.45)
 elif k.startswith('nx_city_') and k not in ('nx_city_car','nx_city_tram','nx_city_lamp','nx_city_billboard'):
  rect(x-w/2-.22,z-h/2-.22,x+w/2+.22,z+h/2+.22,(107,127,144),(53,74,93),3)
  # Front plaza strips and entrance paint.
  line([(x-w/2,z+h/2+.25),(x+w/2,z+h/2+.25)],(177,194,206),4)
 elif k=='nx_garden' or k=='nx_holo':
  ring(x,z,w/2+.15,h/2+.15,(117,185,182),4)
 elif k in ('nx_freight','nx_tank','nx_reactor','nx_server','nx_pipe'):
  rect(x-w/2-.08,z-h/2-.08,x+w/2+.08,z+h/2+.08,None,(154,189,209),3)
for j in range(1600):
 x=rng.randrange(im.width-6);z=rng.randrange(im.height-1);c=im.getpixel((x,z));d.line((x,z,x+rng.randrange(2,7),z),fill=shade(c,rng.choice([-11,10])),width=1)
# Building-specific illustrated signs on small shared atlas textures; typography stays crisp.
for key,word,sub,col in [('sign_trade','NEXUS','TRADE EXCHANGE',(101,217,246)),('sign_dock','ORBITAL','TRANSIT HUB',(138,201,250)),('sign_cafe','NEBULA','CAFÉ',(216,169,251)),('sign_corp','HELIOS','DIPLOMATIC',(130,219,222)),('sign_ind','AURORA','POWER SYSTEMS',(230,188,131))]:
 a=Image.new('RGB',(320,128),(25,39,62));q=ImageDraw.Draw(a);q.rounded_rectangle((5,5,315,123),radius=12,outline=col,width=4)
 q.line((14,26,306,26),fill=col,width=2);q.line((14,105,306,105),fill=col,width=2)
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',45);g=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
 q.text((160,55),word,font=f,fill=col,anchor='mm');q.text((160,93),sub,font=g,fill=(189,208,228),anchor='mm');a.save(out/(key+'.png'))
im.save(out/'floor.png');(out/'compiled.json').write_text(json.dumps(b,ensure_ascii=False,indent=2));print('CITY BLUEPRINT PASS',S,b['reachable_cells'])
