"""Original tabletop adaptation, not a seed-exact game recreation.
Uses the validated containment mesh/atlas builder, with distinct sector geometry.
"""
import sys,json,math
from pathlib import Path
MAPS=json.loads(r'''[["01_Class_D","01 | Classe D e SCP-173",42,40,"#e1e8df","#e0a05a",["CELAS CLASSE D","CAMARA SCP-173","VESTIARIO","SEGURANCA","INTRO / ESCRITORIO","TRIAGEM"],["cells","173","lockers","security","office","decon"]],["02_Contencao_Leve","02 | Contencao leve",54,44,"#dcebf0","#a0dfa7",["SCP-914","SCP-012","SCP-372","SCP-1162","ARQUIVO","VIGILANCIA"],["914","012","372","1162","archive","security"]],["03_Corredores_LCZ","03 | Corredores LCZ e armazenamento",52,42,"#e5e1d1","#ff4b40",["ARMAZENAMENTO 6","SCP-970","TESTES","TESLA","CHECKPOINT HCZ","LOCKROOM"],["storage","970","lab","tesla","checkpoint","decon"]],["04_Contencao_Pesada","04 | Contencao pesada",58,48,"#acbfcd","#ef5442",["SCP-106","SCP-096","SCP-049","SCP-079","SCP-008","SCP-035"],["106","096","049","079","008","035"]],["05_Tuneis","05 | Tuneis e manutencao",56,44,"#e2b27e","#d44f38",["TUNEIS SCP-939","GERADORES","PASSARELA GAS","ELEVADORES","SERVIDORES","OFICINA"],["939","power","gas","lift","server","workshop"]],["06_Entrada","06 | Zona de entrada",52,44,"#e8e7d7","#80cbb4",["ESCRITORIOS","SCP-294","INTERCOM","CENTRAL DE SEGURANCA","ENFERMARIA","CHECKPOINT"],["office","294","intercom","security","med","checkpoint"]],["07_Gate_A","07 | Gate A",54,44,"#cbd7e6","#ffbf65",["PORTAO A","TUNEL DE SAIDA","GUARITA","AREA DE CARGA","GERADOR","ACESSO EZ"],["gate","tunnel","security","storage","power","checkpoint"]],["08_Gate_B","08 | Gate B",54,44,"#b8d0e5","#ef5948",["PORTAO B","PLATAFORMA EXTERNA","CONTROLE","SALA DE EMERGENCIA","MANUTENCAO","ACESSO EZ"],["gate","yard","security","med","workshop","checkpoint"]],["09_Dimensao_106","09 | Dimensao de SCP-106",48,44,"#bc9176","#a63d25",["CAMARA CENTRAL","CORREDOR DE ARCOS","CELA VAZIA","SALAO DE PILARES","PASSAGEM ESCURA","SAIDA"],["altar","arches","void","pillars","tunnel","checkpoint"]],["10_Anomalias","10 | Anomalias e pesquisa",52,44,"#cadfd9","#9386ee",["SCP-860","SCP-1499","SCP-714","SCP-1025","SCP-1123","LABORATORIO"],["forest","1499","714","1025","1123","lab"]]]''')
root=Path(sys.argv[1]);pilot=Path(sys.argv[2]);root.mkdir(parents=True,exist_ok=True)
base=Path(__file__).with_name("containment_scene.py").read_text()
# Reuse the original authored atlas and exact mesh serialization, replacing layout only.
prefix=base[:base.index("W,D=40,32;scale=64")]
helpers=base[base.index("# batches by material"):base.index('quad("floor",[')]
serializer=base[base.index("flat={"):base.index("spawn=[0,14]")]
for config in MAPS:
    slug,title,W,D,cold,warm,labels,kinds=config
    dest=root/slug
    sys.argv=[__file__,str(dest),str(pilot)]
    env={"__name__":"__main__"}
    exec(prefix,env)
    env.update(W=W,D=D,slug=slug,title=title,cold=cold,warm=warm,labels=labels,kinds=kinds)
    exec(r'''
scale=56
floor=Image.new("RGB",(W*scale,D*scale),(81,83,80));fd=ImageDraw.Draw(floor)
def pt(x,z):return (round((x+W/2)*scale),round((z+D/2)*scale))
def frect(x,z,X,Z,fill):fd.rectangle((*pt(x,z),*pt(X,Z)),fill=fill)
def fline(points,fill,width):fd.line([pt(*p) for p in points],fill=fill,width=width)
hx,hz=W/2,D/2
# Broad central spine, six distinct side rooms, alternate routes via inter-room doors.
zones=[]
for row in range(3):
    a=-hz+0.5+row*(D-1)/3;b=-hz+0.5+(row+1)*(D-1)/3
    for side in (-1,1):
        x,X=(-hx+.5,-3.8) if side<0 else (3.8,hx-.5)
        idx=row*2+(side>0)
        zones.append((x,a,X,b,labels[idx],kinds[idx]))
        c=(79+idx*3,85+idx*2,80+idx*2) if slug!="09_Dimensao_106" else (62+idx*3,49+idx,44+idx)
        frect(x,a,X,b,c)
r=np.tile(np.asarray(Image.fromarray(res.astype("float32")).resize((640,512))), (math.ceil(D*scale/512),math.ceil(W*scale/640)))[:D*scale,:W*scale]
floor=Image.fromarray(np.clip(np.asarray(floor,dtype=np.float32)+r[:,:,None]*2,0,255).astype("uint8"));fd=ImageDraw.Draw(floor)
for x in range(-int(hx),int(hx)+1,2):fline([(x,-hz),(x,hz)],(44,48,45),3)
for z in range(-int(hz),int(hz)+1,2):fline([(-hx,z),(hx,z)],(44,48,45),3)
for x in (-2.9,2.9):fline([(x,-hz+.8),(x,hz-.8)],(179,155,75),4)
for i in range(400):
    x,z=rng.uniform(-hx+.3,hx-.3),rng.uniform(-hz+.3,hz-.3)
    fline([(x,z),(x+.15+rng.random()*.3,z+.02)],(104,105,98),1)
for x,a,X,b,label,kind in zones:
    fd.text(pt(x+.65,b-1.2),label,font=font(29),fill=(220,211,181))
    for k in range(8):
        xx=(X-.6 if X<0 else x+.6)
        z=(a+b)/2-1.6+k*.4
        frect(xx-.18,z,xx+.18,z+.18,(184,151,60))
''',env)
    exec(helpers,env)
    exec(r'''
lights=[]
way=[]
def lamp(x,z,color=cold,h=3.3,energy=2.5,reach=11,shadow=True,spot=True):
    # Visible raised light head on a narrow stand; actual light just below source.
    block("ink",x,z,.10,.10,0,h-.2,None,False,0)
    rawbox("armor",x,z,.54,.32,h-.2,.14)
    rawbox("lamp_warm" if color==warm else "lamp_cold",x,z,.43,.25,h-.24,.045)
    lights.append({"position":[x,h-.28,z],"color":color,"energy":energy,"range":reach,"kind":"spot" if spot else "omni","rotation":[-90,0,0],"angle":70,"shadow":shadow,"attenuation":1.2})
def part(axis,c,a,b,doors,gap=3.0):
    cur=a
    for door in sorted(doors):
        lo,hi=door-gap/2,door+gap/2
        require(cur<=lo and hi<=b,"bad partition")
        if lo>cur:
            if axis=="x":wall((cur+lo)/2,c,lo-cur,.38)
            else:wall(c,(cur+lo)/2,.38,lo-cur)
        for e in (lo-.18,hi+.18):
            if axis=="x":block("armor",e,c,.32,.58,0,1.8,"red",False,.03)
            else:block("armor",c,e,.58,.32,0,1.8,"red",False,.03)
        cur=hi
    if cur<b:
        if axis=="x":wall((cur+b)/2,c,b-cur,.38)
        else:wall(c,(cur+b)/2,.38,b-cur)
def rail(x,z,w,d):
    block("hazard",x,z,w,d,0,.85,"hazard",True,.025)
def platform(x,z,r=1.4):
    cyl("armor",x,z,r,0,.35,True,"hazard",24)
    cyl("ink",x,z,r+.025,.32,.035,False,N=24)
def cabinet(x,z):
    block("lab",x,z,1.1,1.4,0,1.65,"paper",True)
def chair(x,z):
    block("dark",x,z,.65,.7,0,.5,"rust",True,.025)
    block("dark",x,z-.28,.65,.12,.5,.6,None,False,.02)
def bed(x,z):
    block("lab",x,z,1.25,2.4,0,.5,"cream",True)
    block("paper",x,z-.78,1.12,.65,.5,.13,None,False,.018)
def machine(x,z):
    block("armor",x,z,2.6,1.5,0,1.6,"hazard",True)
    for dx in (-.8,.8):pipe(x+dx,z-.95,.15,1.8)
def terminal(x,z):
    console(x,z,2.2,1.05);chair(x,z+1.2)
def room(x,a,X,b,label,kind):
    cx=(x+X)/2;cz=(a+b)/2
    # Preserve a broad route near door and through the room center.
    inner=X-2.6 if X<0 else x+2.6
    outer=x+2.1 if X<0 else X-2.1
    lamp(outer,cz,cold,3.5,3.2,12)
    lamp(inner,cz-3,warm,2.8,1.65,8,False,False)
    way.append((inner,cz))
    if kind in ("cells","106","096","049","008","035","173","012","372","939","void"):
        # Distinct containment chambers: open front, accessible around center.
        for dz in (-3.1,3.1):wall(outer,cz+dz,3.5,.35,1.65)
        wall(outer+(-1.75 if X<0 else 1.75),cz,.35,6.1,1.65)
        if kind=="cells":
            bed(outer,cz-1.3);cabinet(outer,cz+1.4)
            for dz in (-2.8,0,2.8):block("armor",cx,cz+dz,.16,.35,0,1.5,None,False,.02)
        elif kind=="106":
            platform(outer,cz,1.2);block("dark",outer,cz,1.2,1.2,.35,1.2,None,False,.035)
            for dx in (-1.4,1.4):pipe(outer+dx,cz-2.3,.2,2.0)
        elif kind=="096":
            block("armor",outer,cz,1.7,1.7,0,1.8,"armor",True)
        elif kind=="049":
            bed(outer,cz);bench(cx,cz-3,2.5)
        elif kind=="008":
            platform(outer,cz,.8);cyl("green",outer,cz,.39,.35,1.15,False,"armor",16)
        elif kind=="035":
            platform(outer,cz,.8);block("cream",outer,cz,.55,.28,.35,.65,None,False,.025)
        elif kind=="173":
            platform(outer,cz,1.05);block("lab",outer,cz,.65,.55,.35,1.3,None,False,.04);cyl("cream",outer,cz,.28,1.65,.42,False,N=12)
        elif kind=="012":
            block("cargo",outer,cz,1.5,1.2,0,.85,"paper",True)
        elif kind=="372":
            platform(outer,cz,1.05);cyl("armor",outer,cz,.45,.35,1.4,False,"green")
        else:
            crate(outer,cz-1,1.1,1.0)
        terminal(cx, a+1.4)
    elif kind=="914":
        for dx in (-2,2):block("armor",outer,cz+dx,2.5,2.4,0,1.85,"hazard",True)
        machine(outer,cz);cyl("rust",outer,cz,1.0,1.6,.35,False,"hazard",24)
        terminal(cx,a+1.7)
    elif kind in ("server","079"):
        for dz in (-3,0,3):
            block("armor",outer,cz+dz,1.6,1.5,0,1.85,"screen",True)
            rawbox("green",outer,cz+dz+.76,1.2,.06,1.25,.12)
        terminal(cx,a+1.6)
    elif kind in ("storage","archive","lockers","1025"):
        for dz in (-3,0,3):
            if kind=="storage":crate(outer,cz+dz,1.8,1.45,1.15)
            else:cabinet(outer,cz+dz)
        crate(cx,b-2.5,1.6,1.2,.7);terminal(cx,a+1.5)
    elif kind in ("office","security","intercom"):
        for dz in (-3,1):terminal(outer,cz+dz)
        cabinet(cx,b-2.4)
        if kind=="intercom":block("screen",outer,cz-4,2.8,.20,1.4,.7,None,False)
    elif kind in ("lab","med","1123","714"):
        bench(outer,a+1.8,2.7,1.3);bench(outer,b-2.1,2.7,1.3)
        if kind=="med":bed(outer,cz)
        else:platform(outer,cz,.8);cyl("purple" if kind=="1123" else "green",outer,cz,.27,.35,.52,False,N=10)
        terminal(cx,a+1.7)
    elif kind in ("power","workshop","gas","lift","tesla"):
        for dz in (-3,3):machine(outer,cz+dz)
        if kind in ("gas","tesla"):
            for dz in (-1.4,1.4):cyl("rust",outer,cz+dz,.45,0,1.6,True,"hazard")
            rawbox("grate",outer,cz,2.6,2.7,.015,.04)
        else:bench(outer,cz,2.6,1.3)
    elif kind in ("checkpoint","decon","gate"):
        for dz in (-2.5,2.5):rail(outer,cz+dz,2.5,.35)
        block("armor",outer,cz,1.3,2.5,0,1.8,"hazard",True)
        terminal(cx,a+1.6)
    elif kind=="294":
        block("rust",outer,cz,1.4,1.2,0,1.7,"screen",True)
        for dz in (-3,3):block("cargo",outer,cz+dz,2,1.2,0,.75,"paper",True)
    elif kind in ("forest","1499"):
        for dz in (-3,0,3):
            cyl("rust",outer,cz+dz,.28,0,1.8,True,N=9)
            cyl("dark",outer,cz+dz,.75,1.2,.75,False,N=7)
        platform(cx,a+2,.85)
    elif kind in ("altar","arches","pillars","tunnel","970","yard","1162"):
        for dz in (-3,0,3):
            cyl("dark" if slug=="09_Dimensao_106" else "concrete",outer,cz+dz,.50,0,2.1,True,N=10)
        if kind=="altar":platform(cx,a+2,1.3)
        elif kind=="1162":block("concrete",cx,a+1.3,2.5,.45,0,1.6,"dark",True)
        else:crate(cx,a+1.6,1.1,.9,.65)
    else:bench(outer,cz,2.6)
    fd.ellipse((*pt(outer-1.15,cz-1.15),*pt(outer+1.15,cz+1.15)),outline=(49,51,48),width=3)
# Bespoke Class-D block: ten 5 x 4.5 m individual cells around 3.2 m aisle.
def class_d():
    global floor,fd
    floor=Image.new("RGB",(W*scale,D*scale),(77,80,77));fd=ImageDraw.Draw(floor)
    frect(-20.5,-17.5,-15.5,5,(92,94,89))
    frect(-12.3,-17.5,-7.3,5,(92,94,89))
    frect(-15.5,-17.5,-12.3,5,(77,83,83))
    frect(3.6,-19.5,20.5,-5,(98,99,91))
    frect(3.6,-5,20.5,1,(70,81,80))
    frect(3.6,1,20.5,8,(88,93,89))
    frect(3.6,8,20.5,19.5,(97,91,79))
    for x in range(-21,22):fline([(x,-20),(x,20)],(53,57,55),2)
    for z in range(-20,21):fline([(-21,z),(21,z)],(53,57,55),2)
    for k in range(350):
        x,z=rng.uniform(-20.3,20.3),rng.uniform(-19.4,19.4)
        fline([(x,z),(x+rng.uniform(.06,.24),z+.015)],(104,105,97),1)
    for x in (-15.0,-12.8,-2.1,3.1):fline([(x,-17.2),(x,18.7)],(181,153,67),4)
    def mark(x,z,txt,n=30):
        fd.text(pt(x,z),txt,font=font(n),fill=(222,213,178))
    def fixture(x,z,h=2.5,color=cold,energy=2.6,reach=7.5,shadow=True):
        # Mounted on wall or implied ceiling, no freestanding streetlight pole.
        rawbox("armor",x,z,.85,.36,h,.13)
        rawbox("lamp_warm" if color==warm else "lamp_cold",x,z,.73,.29,h-.04,.05)
        lights.append({"position":[x,h-.12,z],"color":color,"energy":energy,"range":reach,"kind":"spot","rotation":[-90,0,0],"angle":70,"shadow":shadow,"attenuation":1.15})
    def toilet(x,z):
        cyl("lab",x,z,.32,0,.35,True,"cream",12)
        cyl("cream",x,z,.34,.35,.11,False,"cream",12)
        cyl("dark",x,z,.18,.461,.008,False,N=12)
        block("lab",x,z-.37,.55,.28,.22,.49,"cream",False,.018)
    def sink(x,z):
        block("lab",x,z,.65,.42,.65,.16,"cream",False,.02)
        rawbox("rust",x,z-.15,.07,.07,.81,.16)
        rawbox("dark",x,z,.27,.19,.81,.012)
    def cell_door(x,z,side):
        # Recessed open sliding panel beside real 1.65 m doorway.
        block("armor",x,z+1.35,.24,.97,0,1.75,"armor",True,.04)
        rawbox("dark",x,z+1.35,.26,.40,.95,.21)
        rawbox("red",x-side*.18,z+1.35,.12,.11,1.46,.12)
        rawbox("ink",x,z,.45,1.87,1.9,.11)
    quad("floor",[(-hx,.015,-hz),(-hx,.015,hz),(hx,.015,hz),(hx,.015,-hz)],[(0,0),(0,1),(1,1),(1,0)])
    rawbox("dark",0,0,W,D,-.34,.34)
    wall(0,-19.7,41.4,.4);wall(0,19.7,41.4,.4)
    wall(-20.7,0,.4,39.4);wall(20.7,0,.4,39.4)
    centers=[-15.25,-10.75,-6.25,-1.75,2.75]
    for row,(lo,hi,door,back,side) in enumerate([(-20.5,-15.5,-15.5,-20.3,-1),(-12.3,-7.3,-12.3,-7.5,1)]):
        for k in range(6):
            wall((lo+hi)/2,-17.5+k*4.5,hi-lo,.28,1.65)
        part("z",door,-17.5,5,centers,1.65)
        if row==1:wall(-7.3,-6.25,.32,22.5,1.65)
        for i,z in enumerate(centers):
            cell_door(door,z,side)
            bx=back-side*1.0
            bed(bx,z+.47)
            toilet(bx,z-1.33)
            sink(bx-side*.9,z-1.67)
            block("cargo",bx-side*1.2,z+1.42,.58,.55,0,.48,"paper",True,.02)
            fixture(door+side*.55,z-.65,2.25,cold,1.45,5.5,False)
            mark((lo+hi)/2-.85,z-.44,"D-%03d"%(row*5+i+1),26)
            way.append((door+side*1.5,z))
    for z in (-15.25,-8.5,-1.75,6.7,13.4):
        fixture(-13.9,z,3.0,cold,3.5,10,True)
        way.append((-13.9,z))
    # West guard room and changing area, separated from the cell corridor.
    part("x",8,-20.5,-7.3,[-13.9],2.1)
    wall(-7.3,13.7,.38,11.4)
    part("x",13.5,-20.5,-7.5,[-13.9],2.3)
    for x in (-19,-16):terminal(x,10)
    for x in (-19,-16,-10):cabinet(x,17.5)
    bench(-18,15.3,2.5,1.0)
    fixture(-15,10.5,2.9,cold,3.2,10)
    fixture(-14,16.3,2.9,cold,3,9)
    # Control/escort spine on east side of cell block, connected at both ends.
    for z in (-14,-5,4,14):fixture(.5,z,3.1,cold,3.3,11)
    mark(-6.7,7.2,"ACESSO CLASSE D",25)
    # SCP-173 chamber, separate control observation room, decontamination and intro office.
    part("z",3.6,-19.5,19.5,[-11.5,-2,4.5,13.5],2.6)
    for z in (-5,1,8):part("x",z,3.8,20.5,[8.0],2.5)
    # Containment focal room: enclosed footprint, door and observation opening.
    wall(15.0,-15.2,9.8,.38,1.75)
    wall(19.9,-10.7,.38,9.0,1.75)
    part("x",-6.2,10.1,19.9,[13.4],2.4)
    part("z",10.1,-15.2,-6.2,[-10.7],2.4)
    platform(16,-11.3,1.2)
    block("lab",16,-11.3,.65,.55,.35,1.3,None,False,.04)
    cyl("cream",16,-11.3,.28,1.65,.42,False,N=12)
    for xx in (12,17.5):
        rawbox("armor",xx,-6.2,2.4,.32,.95,.08)
        rawbox("lamp_cold",xx,-6.2,2.12,.10,1.05,.40)
    fixture(15.8,-11.6,3.4,cold,3.8,12)
    fixture(7.0,-11,3.0,warm,2.4,9)
    for x in (12.0,16.5):terminal(x,-3.2)
    fixture(13,-2,3,cold,3.4,10)
    for z in (2.1,6.7):
        for x in (12.5,18.0):block("armor",x,z,.60,.6,0,1.7,"red",True,.035)
    fixture(15.2,4.2,3,cold,3.6,10)
    for x in (12,17):terminal(x,11)
    for x in (12,16,19):cabinet(x,17.5)
    fixture(14.5,14,3,cold,3.2,11)
    mark(5.0,-18.8,"SCP-173 / CONTENCAO",29)
    mark(11.4,-4.7,"OBSERVACAO",26)
    mark(11.2,6.9,"DESCONTAMINACAO",26)
    mark(10.5,18.3,"ESCRITORIO / INTRO",26)
    mark(-19.8,7,"SEGURANCA",27)
    mark(-19.8,18.6,"VESTIARIO",27)
    way.extend([(0,0),(0,-14),(0,14),(7,-11.5),(13.5,-9),(7,-2),(7,4.5),(7,13.5),(-13.9,10.5),(-13.9,16.5),(-5,10),(-5,-11)])
if slug=="01_Class_D":
    class_d()
else:
    quad("floor",[(-hx,.015,-hz),(-hx,.015,hz),(hx,.015,hz),(hx,.015,-hz)],[(0,0),(0,1),(1,1),(1,0)])
    rawbox("dark",0,0,W,D,-.34,.34)
    wall(0,-hz+.3,W-.6,.4);wall(0,hz-.3,W-.6,.4)
    wall(-hx+.3,0,.4,D-.6);wall(hx-.3,0,.4,D-.6)
    for side in (-1,1):
        part("z",side*3.6,-hz+.5,hz-.5,[(a+b)/2 for x,a,X,b,label,kind in zones if (X<0)==(side<0)],3.2)
        for row in (1,2):
            z=-hz+.5+row*(D-1)/3
            a,b=(-hx+.5,-3.8) if side<0 else (3.8,hx-.5)
            part("x",z,a,b,[(a+b)/2],3.3)
    for x,a,X,b,label,kind in zones:room(x,a,X,b,label,kind)
    for z in (-hz+4,0,hz-4):
        lamp(0,z,cold,3.7,2.8,11,True)
        way.append((0,z+1 if z<0 else z-1))
for x,z,w,d in obs:
    fd.rectangle((*pt(x-.05,z-.05),*pt(x+w+.05,z+d+.05)),outline=(29,31,29),width=4)
''',env)
    ser=serializer.replace('flat={"ink":','flat={"lamp_cold":([.78,.88,.9],True),"lamp_warm":([.9,.28,.08],True),"ink":')
    exec(ser,env)
    exec(r'''
spawn=[0,hz-2]
def clear(x,z):
    return abs(x)<hx-.65 and abs(z)<hz-.65 and not any(a-.35<x<a+w+.35 and b-.35<z<b+d+.35 for a,b,w,d in obs)
free={(x,z) for x in range(-W,W+1) for z in range(-D,D+1) if clear(x*.5,z*.5)}
start=(0,int(spawn[1]*2));q=deque([start]);seen={start}
while q:
    x,z=q.popleft()
    for p in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
        if p in free and p not in seen:seen.add(p);q.append(p)
reached=[{"name":str(i),"p":list(p),"reached":any(math.hypot(x*.5-p[0],z*.5-p[1])<=.85 for x,z in seen)} for i,p in enumerate(way)]
require(start in free and all(i["reached"] for i in reached) and len(seen)/len(free)>.95,"navigation "+slug)
require(len(obs)<=256 and len(glb)<16*1024*1024 and sum(a["count"] for a in acc)<1200000,"budget")
lighting={"indoor":slug not in ("07_Gate_A","08_Gate_B"),"quality":"high","background_color":"#101418","ambient_color":"#b5c0bd","ambient_energy":.34,"sun_color":"#d1e1e8","sun_energy":.45,"sun_rotation_degrees":[-55,-35,0],"shadow_enabled":True,"shadow_max_distance":36,"local_lights":lights}
m={"format":"virtual-tabletop","version":1,"name":title,"bounds":[hx,hz],"spawn":spawn,"boxes":[],"obstacles":obs,"glb":base64.b64encode(glb).decode(),"lighting":lighting}
raw=json.dumps(m,separators=(",",":")).encode()
require(len(raw)<24*1024*1024,"scene bytes")
(out/(slug+".vscene")).write_bytes(raw)
report={"individual_cells":10 if slug=="01_Class_D" else 0,"file":slug+".vscene","name":title,"dimensions":[W,D],"spawn":spawn,"indoor":lighting["indoor"],"lights":len(lights),"sha256":sha(raw),"bytes":len(raw),"triangles":sum(len(v[3])//3 for v in geo.values()),"obstacles":len(obs),"waypoints":reached,"reachable_fraction":len(seen)/len(free),"rooms":labels}
(out/"report.json").write_text(json.dumps(report,indent=2));print(json.dumps(report))
''',env)
(root/"LEIA-ME.txt").write_text("SCP Containment Breach - adaptacao tabletop original\nImporte cada .vscene no APK Abas e Luz. Em Abas, crie um grupo e adicione os mapas em ordem. Nao existe importacao de colecao em um unico clique nesta versao.\nInspirado nas zonas e salas do jogo SCP - Containment Breach (Regalis, CC BY-SA 3.0). Layout e arte novos, nao replica exata de seed. Referencia: https://github.com/Regalis11/scpcb e https://scpcb.fandom.com/wiki/Rooms . Adaptacao disponibilizada sob CC BY-SA 3.0 https://creativecommons.org/licenses/by-sa/3.0/ .\n")
