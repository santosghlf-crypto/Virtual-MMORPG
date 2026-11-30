"""Original illustrated containment facility; deterministic GLB + VSCENE."""
import sys, math, json, base64, struct, hashlib, io, random
from pathlib import Path
from collections import defaultdict, deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
pilot=Path(sys.argv[2])
def require(x,msg):
    if not x: raise RuntimeError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
before=(pilot/"before.png").read_bytes(); after=(pilot/"after.png").read_bytes()
require(sha(before)=="dba43c6a8e859203102160c2d0020ce454b22dd6dbdaecaa8315cac3056fcf4f","wrong Brushstroke before")
require(sha(after)=="3ebca10ad48e89e07cad1a0332cb95e28061e0d49c710d422920b301f59b25f7","wrong Brushstroke after")
def gray(b): return np.asarray(Image.open(io.BytesIO(b)).convert("L").resize((768,768)),dtype=np.float32)
res=gray(after)-gray(before); res=(res-np.mean(res))/max(1,np.std(res));res=np.clip(res,-2,2)
rng=random.Random(612)
fontpath="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(n): return ImageFont.truetype(fontpath,n)
def png(im):
    o=io.BytesIO();im.save(o,format="PNG",compress_level=7);return o.getvalue()
ink=(17,16,16); cream=(211,195,153)
names=["concrete","armor","screen","cargo","lab","grate","rust","hazard","paper"]
colors=[(129,125,119),(73,83,82),(29,62,52),(119,100,65),(166,174,164),(61,65,64),(119,62,49),(182,148,62),(190,181,151)]
atlas=Image.new("RGB",(3072,2304))
for i,(name,col) in enumerate(zip(names,colors)):
    # brush-derived variation stays secondary to authored object drawings
    a=np.clip(np.array(col)[None,None,:]+np.rot90(res,i%4)[:,:,None]*(4 if name=="concrete" else 3),0,255).astype("uint8")
    im=Image.fromarray(a);d=ImageDraw.Draw(im)
    for k in range(60):
        x,y=rng.randrange(768),rng.randrange(768);l=rng.randrange(15,110)
        c=tuple(max(0,min(255,q+rng.choice([-12,-8,8,12]))) for q in col)
        d.line((x,y,x+l,y+rng.randrange(-8,9)),fill=c,width=rng.choice([2,3,5]))
    if name in ("concrete","armor","cargo","lab","rust"):
        d.rounded_rectangle((10,10,757,757),radius=16,outline=ink,width=9)
        d.line((22,22,745,22),fill=tuple(min(255,q+40) for q in col),width=6)
        if name=="concrete":
            d.line((0,380,768,380),fill=(62,62,59),width=5)
            for k in range(12):
                x,y=rng.randrange(40,725),rng.randrange(40,725)
                d.line([(x,y),(x+17,y+23),(x+10,y+38)],fill=(81,78,72),width=3)
        elif name=="armor":
            d.rounded_rectangle((65,75,700,680),radius=28,outline=ink,width=8)
            for y in range(215,570,43): d.rounded_rectangle((130,y,638,y+20),radius=6,fill=(28,35,34),outline=(16,21,20),width=3)
        elif name=="cargo":
            for x in (84,600): d.rectangle((x,35,x+80,730),fill=(73,66,52),outline=ink,width=7)
            d.rounded_rectangle((222,240,546,450),radius=12,fill=(164,147,104),outline=ink,width=8);d.text((244,280),"C-12",font=font(80),fill=ink)
        elif name=="lab":
            for y in (190,365,540):
                d.rectangle((55,y,713,y+130),outline=(42,49,45),width=6);d.rounded_rectangle((285,y+35,485,y+60),radius=8,fill=(43,55,52))
        else:
            d.rectangle((60,80,708,680),outline=ink,width=8);d.line((80,520,680,520),fill=(64,35,28),width=18)
        for x,y in [(40,40),(728,40),(40,728),(728,728)]: d.ellipse((x-10,y-10,x+10,y+10),fill=ink,outline=cream,width=3)
    elif name=="screen":
        d.rounded_rectangle((25,25,742,742),radius=28,fill=(12,32,25),outline=(12,15,13),width=14)
        for n in range(110,700,80):
            d.line((75,n,695,n),fill=(37,83,62),width=3);d.line((n,85,n,690),fill=(37,83,62),width=3)
        d.text((80,63),"SITE C / LIVE",font=font(49),fill=(162,235,160))
        d.line([(80,420),(170,420),(220,300),(260,510),(325,365),(420,420),(480,255),(540,420),(680,420)],fill=(136,230,154),width=9)
        for x in range(80,670,100): d.rectangle((x,600,x+54,630),fill=(89,173,103))
    elif name=="grate":
        for y in range(20,768,48): d.rounded_rectangle((20,y,748,y+23),radius=7,fill=(18,21,20),outline=(100,102,97),width=3)
    elif name=="hazard":
        for x in range(-768,1536,175): d.polygon([(x,0),(x+80,0),(x+848,768),(x+768,768)],fill=(26,25,21))
    else:
        d.rectangle((30,30,738,738),outline=(105,93,72),width=8);d.text((60,65),"RESTRITO",font=font(64),fill=(75,53,45))
        for y in range(185,650,50): d.line((70,y,670-rng.randrange(100),y),fill=(95,86,71),width=5)
    atlas.paste(im,((i%4)*768,(i//4)*768))
W,D=76,68;scale=44
floor=Image.new("RGB",(W*scale,D*scale),(78,80,75)); fd=ImageDraw.Draw(floor)
def pt(x,z):return (round((x+W/2)*scale),round((z+D/2)*scale))
def frect(x,z,X,Z,fill):fd.rectangle((*pt(x,z),*pt(X,Z)),fill=fill)
def fline(points,fill,width):fd.line([pt(*p) for p in points],fill=fill,width=width)
zones=[(-19.5,-15.5,-4.6,-5.3,"07 ARQUIVO",(79,82,77)),(-19.5,-4.7,-4.6,4.7,"04 COMANDO",(69,79,75)),(-19.5,5.3,-4.6,15.5,"01 SEGURANCA",(89,86,77)),(4.6,-15.5,19.5,-5.3,"06 LABORATORIO",(104,112,106)),(4.6,-4.7,19.5,4.7,"08 MANUTENCAO",(81,76,69)),(4.6,5.3,19.5,15.5,"09 DEPOSITO",(85,78,65)),(-4.3,-15.5,4.3,-8.1,"05 CELA C-12",(69,77,85)),(-4.3,8.5,4.3,15.5,"03 TRIAGEM",(90,85,76))]
zones += [
(-37.5,-33.5,-12.2,-15.9,"10 ISOLAMENTO",(92,96,93)),
(-11.8,-33.5,11.8,-15.9,"11 CONTENCAO PESADA",(78,82,91)),
(12.2,-33.5,37.5,-15.9,"12 TESTES",(91,104,103)),
(-37.5,-15.5,-19.9,-.2,"13 SERVIDORES",(62,74,72)),
(-37.5,.2,-19.9,15.5,"14 REFEITORIO",(107,97,82)),
(19.9,-15.5,37.5,-.2,"15 TRATAMENTO",(108,118,110)),
(19.9,.2,37.5,15.5,"16 OFICINA",(93,83,73)),
(-37.5,15.9,-12.2,33.5,"17 GARAGEM",(85,81,70)),
(-11.8,15.9,11.8,33.5,"18 RECEPCAO",(101,103,94)),
(12.2,15.9,37.5,33.5,"19 ENFERMARIA",(105,117,111))]
for x,z,X,Z,label,c in zones:frect(x,z,X,Z,c)
# subdued brush residual, never a repeated full-strength stroke wallpaper
r=np.tile(np.asarray(Image.fromarray(res.astype("float32")).resize((640,512))), (math.ceil(D*scale/512),math.ceil(W*scale/640)))[:D*scale,:W*scale]
floor=Image.fromarray(np.clip(np.asarray(floor,dtype=np.float32)+r[:,:,None]*2.0,0,255).astype("uint8"));fd=ImageDraw.Draw(floor)
for x in range(-38,39,2):fline([(x,-34),(x,34)],(48,51,48),2)
for z in range(-34,35,2):fline([(-38,z),(38,z)],(48,51,48),2)
for i in range(950):
    x,z=rng.uniform(-37,37),rng.uniform(-33,33);fline([(x,z),(x+rng.uniform(.08,.45),z+.025)],(107,106,96),1)
for x,z,X,Z,label,c in zones:
    fd.text(pt(x+.55,Z-1.0),label,font=font(28),fill=(211,204,174))
for x in (-3.2,3.2):fline([(x,-7.5),(x,33.4)],(181,153,70),4)
for x in (-28,28):
    for z in (-15.7,15.7):
        for k in range(10):frect(x-2+k*.4,z-.28,x-1.8+k*.4,z+.28,(190,153,64))
for z in (-8,8):
    for i in range(12):frect(-3.0+i*.5,z-.18,-2.77+i*.5,z+.18,(187,154,63))
for z in (-5,5,12):
    fd.polygon([pt(0,z-.6),pt(-.55,z+.1),pt(-.2,z+.1),pt(-.2,z+.65),pt(.2,z+.65),pt(.2,z+.1),pt(.55,z+.1)],fill=(182,163,91))
fd.ellipse((*pt(-2.7,-14.1),*pt(2.7,-8.7)),outline=(180,157,75),width=8)
# batches by material, face-specific normals, UV atlas with pixel padding
geo=defaultdict(lambda:[[],[],[],[]]);obs=[]
def quad(mat,p,uv=None):
    p=np.array(p,float);n=np.cross(p[1]-p[0],p[2]-p[0]);n/=np.linalg.norm(n)
    if uv is None:uv=[(0,0),(1,0),(1,1),(0,1)][:len(p)]
    if mat in names:
        i=names.index(mat);uv=[((i%4*768+4+u*760)/3072,(i//4*768+4+v*760)/2304) for u,v in uv]
    v,nm,t,idx=geo[mat];k=len(v);v.extend(p.tolist());nm.extend([n.tolist()]*len(p));t.extend(uv);idx.extend([k,k+1,k+2] if len(p)==3 else [k,k+1,k+2,k,k+2,k+3])
def rawbox(mat,x,z,w,d,y,h,top=None):
    a,b=x-w/2,x+w/2;c,e=z-d/2,z+d/2;u=y+h
    quad(top or mat,[(a,u,c),(a,u,e),(b,u,e),(b,u,c)])
    quad(mat,[(a,u,c),(b,u,c),(b,y,c),(a,y,c)])
    quad(mat,[(b,u,e),(a,u,e),(a,y,e),(b,y,e)])
    quad(mat,[(a,u,e),(a,u,c),(a,y,c),(a,y,e)])
    quad(mat,[(b,u,c),(b,u,e),(b,y,e),(b,y,c)])
def block(mat,x,z,w,d,y,h,top=None,solid=False,line=.035):
    rawbox(mat,x,z,w,d,y,h,top)
    if solid:obs.append([x-w/2,z-d/2,w,d])
    if line:
        t=line
        for zz in (z-d/2,z+d/2):rawbox("ink",x,zz,w+t,t,y+h-t/2,t)
        for xx in (x-w/2,x+w/2):
            rawbox("ink",xx,z,t,d+t,y+h-t/2,t)
            for zz in (z-d/2,z+d/2):rawbox("ink",xx,zz,t,t,y,h)
def cyl(mat,x,z,r,y,h,solid=False,top=None,N=16):
    for i in range(N):
        a,b=2*math.pi*i/N,2*math.pi*(i+1)/N
        x1,z1=x+r*math.cos(a),z+r*math.sin(a);x2,z2=x+r*math.cos(b),z+r*math.sin(b)
        quad(mat,[(x1,y,z1),(x1,y+h,z1),(x2,y+h,z2),(x2,y,z2)])
        quad(top or mat,[(x,y+h,z),(x2,y+h,z2),(x1,y+h,z1)])
    if solid:obs.append([x-r,z-r,2*r,2*r])
def wall(x,z,w,d,h=1.45):
    long=w>=d;L=w if long else d;N=max(1,math.ceil(L/1.65))
    for k in range(N):
        p=-L/2+(k+.5)*L/N
        block("concrete",x+p if long else x,z if long else z+p,L/N if long else w,d if long else L/N,0,h,"concrete",False,.025)
    obs.append([x-w/2,z-d/2,w,d])
def split(x,z1,z2,door):
    for a,b in [(z1,door-1.4),(door+1.4,z2)]:
        if b>a:wall(x,(a+b)/2,.38,b-a)
    for zz in [door-1.52,door+1.52]:
        block("armor",x,zz,.68,.34,0,1.8,"red",True,.035)
def console(x,z,w=2.6,d=1.1):
    block("armor",x,z,w,d,0,.88,"screen",True)
    block("screen",x,z-.37,w,.24,.88,.45,"armor",False,.025)
def crate(x,z,w=1.4,d=1.2,h=.95):
    block("cargo",x,z,w,d,0,h,"cargo",True,.035)
def bench(x,z,w=3,d=1.15):
    block("lab",x,z,w,d,0,.85,"lab",True)
    for dx in [-w*.29,w*.29]:cyl("rust",x+dx,z,.13,.85,.35,False,"cream",10)
def pipe(x,z,r=.18,h=1.8):
    cyl("rust",x,z,r,0,h,False,"rust",12);cyl("ink",x,z,r+.025,.34,.055,False,N=12)
def partition(axis,constant,start,end,doors,gap=3.6):
    cursor=start
    for door in sorted(doors):
        lo,hi=door-gap/2,door+gap/2
        require(cursor<=lo and hi<=end,"partition gap")
        if lo>cursor:
            if axis=="x":wall((cursor+lo)/2,constant,lo-cursor,.38)
            else:wall(constant,(cursor+lo)/2,.38,lo-cursor)
        # narrow door markers never cross the walking route
        for edge in (lo-.20,hi+.20):
            if axis=="x":block("armor",edge,constant,.38,.58,0,1.65,"red",False,.03)
            else:block("armor",constant,edge,.58,.38,0,1.65,"red",False,.03)
        cursor=hi
    if cursor<end:
        if axis=="x":wall((cursor+end)/2,constant,end-cursor,.38)
        else:wall(constant,(cursor+end)/2,.38,end-cursor)
quad("floor",[(-38,.015,-34),(-38,.015,34),(38,.015,34),(38,.015,-34)],[(0,0),(0,1),(1,1),(1,0)])
rawbox("dark",0,0,76,68,-.34,.34)
wall(0,-33.7,75.4,.4);wall(0,33.7,75.4,.4)
wall(-37.7,0,.4,67.4);wall(37.7,0,.4,67.4)
# Original sector remains physically unchanged except for exits into the new wings.
for z in (-15.7,15.7):
    partition("x",z,-37.5,37.5,[-28,-10,0,10,28],3.4)
for x in (-19.7,19.7):
    partition("z",x,-15.5,15.5,[-10,0,10],3.3)
for x in (-12,12):
    for start,end,door in [(-33.5,-15.9,-24.5),(15.9,33.5,24.5)]:
        partition("z",x,start,end,[door],4.4)
for x in (-28.7,28.7):
    partition("x",0,x-8.8,x+8.8,[x],4.2)
for xx in (-4.5,4.5):
    for a,b,c in [(-15.5,-5,-10.4),(-5,5,0),(5,15.5,10.4)]:split(xx,a,b,c)
for zz in (-5,5):
    for xx in (-12.1,12.1):wall(xx,zz,14.8,.38)
for xx in (-3.1,3.1):wall(xx,-8,2.65,.48,1.85)
for xx in (-1.75,1.75):block("armor",xx,-8,.5,.8,0,2.1,"red",True)
# security: inspection gates, security desks and lockers
console(-16.4,12.7,3.8);console(-16.4,7.2,3.5)
for z in (7.5,9.2,10.9,12.6):block("armor",-18.3,z,1.05,1.45,0,1.6,"armor",True)
# archive shelving and specimen jars
for x in (-17,-13,-9):
    block("lab",x,-13.8,2.5,1.4,0,1.45,"paper",True)
    block("lab",x,-7.2,2.1,1.15,0,.88,"paper",True)
    cyl("cream",x,-13.8,.31,1.45,.6,False,"green",12)
# command
for x in (-17,-13.5,-10):console(x,-3.5,2.9)
console(-15,3.3,4.6,1.35);crate(-8.2,3.1,1.5,1.2)
for x in (-17,-13.5,-10):block("dark",x,-1.7,.65,.65,0,.58,"rust",True,.025)
# lab benches, containers, microscope-like instrument
for x in (8,12,16):bench(x,-13.7,2.8)
bench(13,-8,4.2,1.5);cyl("armor",17.3,-8.2,.65,0,1.1,True,"purple")
for x in (11.7,14.2):block("paper",x,-8,.48,.65,.85,.04,None,False,.01)
# utilities, tanks, pipe banks, service equipment
for x in (8,13,17):
    block("armor",x,-3.4,2.8,1.5,0,1.15,"hazard",True)
    pipe(x,-4.3)
for x in (10,15):cyl("rust",x,3.1,.73,0,1.5,True,"armor")
# storage asymmetric stacks
for x,z,w,d,h in [(7.8,7,2,1.4,1),(11,7,1.4,1.2,1.5),(15,7,2.5,1.4,1.1),(17,13.4,2.6,1.7,1.6),(12.6,13.7,2.1,1.5,.95),(7.8,13.5,1.5,1.3,.85)]:crate(x,z,w,d,h)
for x in (16,17.6):cyl("rust",x,10.6,.42,0,.95,True,"hazard")
# decontamination corridor: open passage and inspection equipment
for z in (10,13):
    for x in (-3.7,3.7):block("armor",x,z,.55,.55,0,1.5,"green",True)
# focal anomaly: black/purple crystal assembly, deliberately non-character
cyl("armor",0,-11.9,1.35,0,.48,True,"hazard",24)
for i in range(6):
    a=i*math.pi/3;r=.43; x,z=r*math.cos(a),-11.9+r*math.sin(a)
    h=1.35+(i%3)*.38
    cyl("purple",x,z,.28,.53,h,False,"purple",5)
for x in (-3,3):
    block("armor",x,-14,1.05,1.1,0,1.4,"red",True)
# New wings are fully furnished at the original human scale, not stretched.
# Isolation wing: three open-front observation pods and a medical station.
for x in (-33,-25,-17):
    wall(x,-30.4,5.4,.35,1.7)
    for xx in (x-2.65,x+2.65):wall(xx,-28.1,.35,4.3,1.4)
    block("lab",x,-29,2.4,1.2,0,.65,"paper",True)
    block("armor",x+1.8,-26.7,.7,.7,0,1.2,"red",True)
console(-33,-18.2,4.6)
# High containment hall: elevated-looking equipment, accessible perimeter.
cyl("armor",0,-26,2.6,0,.55,True,"hazard",32)
for i in range(8):
    a=i*math.pi/4;x=1.7*math.cos(a);z=-26+1.7*math.sin(a)
    cyl("purple",x,z,.33,.55,1.7+(i%3)*.30,False,"purple",6)
for x in (-7,7):
    block("armor",x,-30.5,2.8,1.5,0,1.6,"screen",True)
    cyl("rust",x,-20.1,.72,0,1.3,True,"hazard")
# Test hall: benches, test enclosures, sample racks.
for x in (16,22,32):bench(x,-31,3.3,1.4)
for x in (19,31):
    block("armor",x,-21.2,3.8,2.0,0,1.0,"grate",True)
    cyl("purple",x,-21.2,.55,1,1.1,False,"cream",8)
console(34,-25.1,3)
# Server farm: four rows, side aisles clear
for z in (-12.5,-6):
    for x in (-34,-30,-25):
        block("armor",x,z,1.8,2.0,0,2.0,"screen",True)
        block("green",x,z+.91,1.4,.09,1.25,.12,None,False,.01)
console(-22,-2.3,2.5)
# Cafeteria: tables, seating, serving counter
block("lab",-34,13.1,4.8,1.35,0,.95,"lab",True)
for x,z in [(-32,4),(-25,4),(-32,10),(-25,10)]:
    block("cargo",x,z,2.3,1.1,0,.75,"paper",True)
    for zz in (z-.95,z+.95):block("dark",x,zz,2.1,.36,0,.47,"rust",True,.025)
# Treatment plant: tanks, manifolds, filter units.
for x,z in [(24,-11),(32,-11),(24,-4),(32,-4)]:
    cyl("armor",x,z,1.35,0,1.65,True,"hazard",24)
    pipe(x+1.6,z,.25,1.5)
# Workshop: workbenches, tools, generators, varied crates.
for z in (3.5,12.5):bench(24,z,4.0,1.4)
for x in (31,35):
    block("armor",x,12,2.1,2.1,0,1.4,"hazard",True)
    pipe(x,13.4)
crate(34,4,2,1.5,1.1);crate(31,5,1.6,1.4,.75)
# Vehicle garage: two low service vehicles with cabin and wheel geometry.
for x in (-31,-19):
    block("armor",x,28.2,2.8,5.3,0,.85,"armor",True,.045)
    block("dark",x,26.6,2.6,1.75,.85,.85,"screen",False,.035)
    for xx in (x-1.48,x+1.48):
        for zz in (26.6,29.8):block("dark",xx,zz,.5,1.05,.12,.55,None,False,.02)
crate(-34,19,2,1.7);crate(-16,19,2.5,1.5)
# Reception: checkpoints and registration island, keep central lane open.
for z in (20,28):
    for x in (-3.6,3.6):block("armor",x,z,.62,.7,0,1.45,"green",True)
console(-8.5,30,3.5);console(8.5,30,3.5)
for x in (-8,8):block("lab",x,19.7,3.5,1.3,0,.72,"paper",True)
# Infirmary: patient beds, carts, medical counters; no actors.
for x in (16,22,32):
    block("lab",x,30.4,2.0,3.1,0,.56,"cream",True)
    block("paper",x,31.2,1.75,.85,.56,.16,None,False,.018)
    block("lab",x+1.6,29.7,.6,.7,0,.8,"paper",True)
bench(25,19,4.5,1.3);cyl("armor",35,19,.85,0,1.7,True,"green")
# floor contact shadow footprints, carefully confined
fd=ImageDraw.Draw(floor)
for x,z,w,d in obs:
    fd.rectangle((*pt(x-.07,z-.07),*pt(x+w+.08,z+d+.08)),outline=(28,31,29),width=5)
flat={"ink":([.0024282158683907]*3,True),"dark":([.045,.051,.049],False),"cream":([.62,.58,.43],False),"red":([.7,.025,.016],True),"green":([.07,.55,.16],True),"purple":([.34,.12,.49],False)}
buf=bytearray();views=[];acc=[]
def data(b,target=None):
    while len(buf)%4:buf.append(0)
    i=len(views);v={"buffer":0,"byteOffset":len(buf),"byteLength":len(b)}
    if target:v["target"]=target
    views.append(v);buf.extend(b);return i
def accessor(a,typ,code,target):
    ar=np.asarray(a,dtype=code);n=len(ar)
    v=data(ar.tobytes(),target);j={"bufferView":v,"componentType":5125 if code=="<u4" else 5126,"count":n,"type":typ}
    if typ=="VEC3" and target==34962:j.update(min=ar.min(axis=0).tolist(),max=ar.max(axis=0).tolist())
    acc.append(j);return len(acc)-1
images=[{"name":"Surface artwork atlas","mimeType":"image/png","bufferView":data(png(atlas))},{"name":"Painted floor","mimeType":"image/png","bufferView":data(png(floor))}]
materials=[];meshes=[];nodes=[]
for name,(p,n,uv,idx) in geo.items():
    require(len(p)==len(n)==len(uv) and np.isfinite(p).all() and np.isfinite(n).all() and np.isfinite(uv).all(),"invalid vertex data")
    require(np.min(uv)>=0 and np.max(uv)<=1 and max(idx)<len(p),"invalid UV/index")
    xyz=np.asarray(p)[np.asarray(idx).reshape(-1,3)]
    require(np.all(np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)>1e-10),"degenerate triangle")
    m={"name":name,"pbrMetallicRoughness":{"metallicFactor":0,"roughnessFactor":.92}}
    if name in names or name=="floor":m["pbrMetallicRoughness"]["baseColorTexture"]={"index":1 if name=="floor" else 0}
    else:
        color,unlit=flat[name];m["pbrMetallicRoughness"]["baseColorFactor"]=color+[1]
        if unlit:m["extensions"]={"KHR_materials_unlit":{}}
    m["doubleSided"]=False;materials.append(m)
    prim={"attributes":{"POSITION":accessor(p,"VEC3","<f4",34962),"NORMAL":accessor(n,"VEC3","<f4",34962),"TEXCOORD_0":accessor(uv,"VEC2","<f4",34962)},"indices":accessor(idx,"SCALAR","<u4",34963),"material":len(materials)-1}
    meshes.append({"name":name,"primitives":[prim]});nodes.append({"mesh":len(meshes)-1,"name":name})
while len(buf)%4:buf.append(0)
g={"asset":{"version":"2.0","generator":"Containment tabletop factory"},"extensionsUsed":["KHR_materials_unlit"],"scene":0,"scenes":[{"nodes":list(range(len(nodes)))}],"nodes":nodes,"meshes":meshes,"materials":materials,"textures":[{"source":0,"sampler":0},{"source":1,"sampler":0}],"samplers":[{"magFilter":9729,"minFilter":9987,"wrapS":33071,"wrapT":33071}],"images":images,"buffers":[{"byteLength":len(buf)}],"bufferViews":views,"accessors":acc}
js=json.dumps(g,separators=(",",":")).encode();js+=b" "*(-len(js)%4)
glb=struct.pack("<III",0x46546c67,2,28+len(js)+len(buf))+struct.pack("<II",len(js),0x4e4f534a)+js+struct.pack("<II",len(buf),0x004e4942)+buf
spawn=[0,31];way=[(0,0),(0,-9.2),(-7,-10.4),(-7,0),(-7,10.4),(7,-10.4),(7,0),(7,10.4),(-28,-24),(0,-20),(28,-24),(-28,-8),(-28,7),(28,-8),(28,8),(-25,24),(0,24),(27,24)]
def clear(x,z):
    return abs(x)<37.35 and abs(z)<33.35 and not any(a-.35<x<a+w+.35 and b-.35<z<b+d+.35 for a,b,w,d in obs)
free={(x,z) for x in range(-75,76) for z in range(-67,68) if clear(x*.5,z*.5)}
q=deque([(0,62)]);seen={(0,62)}
while q:
    x,z=q.popleft()
    for a,b in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
        if (a,b) in free and (a,b) not in seen:seen.add((a,b));q.append((a,b))
reached=[{"name":str(i),"p":list(p),"reached":any(math.hypot(x*.5-p[0],z*.5-p[1])<=.85 for x,z in seen)} for i,p in enumerate(way)]
require((0,62) in free and all(x["reached"] for x in reached) and len(seen)/len(free)>.98,"navigation failed")
require(len(obs)<=256 and len(glb)<16*1024*1024 and sum(a["count"] for a in acc)<1200000,"budget")
lighting={"background_color":"#101418","ambient_color":"#929ea2","ambient_energy":.55,"sun_color":"#d4e1e0","sun_energy":.7,"sun_rotation_degrees":[-58,-32,0],"shadow_enabled":True,"shadow_max_distance":48,"local_lights":[{"position":[0,3,-8],"color":"#ff3434","energy":1.7,"range":8},{"position":[0,3,10],"color":"#ff4941","energy":1.4,"range":8},{"position":[-13,3,0],"color":"#67e58c","energy":.9,"range":7},{"position":[0,3,-12],"color":"#8e9cff","energy":1.3,"range":6}]}
m={"format":"virtual-tabletop","version":1,"name":"SCP | Setor C - Complexo Expandido","bounds":[38,34],"spawn":spawn,"boxes":[],"obstacles":obs,"glb":base64.b64encode(glb).decode(),"lighting":lighting}
raw=json.dumps(m,separators=(",",":")).encode()
require(len(raw)<24*1024*1024,"scene size")
(out/"SCP_Setor_C_Expandido.vscene").write_bytes(raw);(out/"SCP_Setor_C_Expandido.glb").write_bytes(glb)
report={"sha256":sha(raw),"glb_sha256":sha(glb),"bytes":len(raw),"triangles":sum(len(v[3])//3 for v in geo.values()),"meshes":len(meshes),"images":2,"obstacles":len(obs),"accessors":sum(a["count"] for a in acc),"waypoints":reached,"reachable_fraction":len(seen)/len(free),"art":"Original atlas and geometry, actual pinned Brushstroke pilot residual reused; not fresh per-face bake","texture_memory_mib_estimate":round((3072*2304+(W*scale)*(D*scale))*4*4/3/1048576,2)}
(out/"report.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
