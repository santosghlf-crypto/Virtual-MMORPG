"""Compile an authored blueprint to deterministic geometry/texture inputs, without external assets."""
import argparse, json, math, random, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
KINDS={"bench":(3.0,1.25),"microscope":(2.0,1.3),"cabinet":(1.25,1.5),"sample_rack":(1.8,1.0),"decon":(2.5,2.2),"locker":(1.5,.85),"containment":(3.8,3.8),"console":(2.8,1.25),"island":(2.8,1.5),"archive":(2.0,.9),"desk":(2.2,1.35),"rack":(1.25,1.3),"cart":(1.1,.8),"server":(1.5,1.2),"briefing":(3.8,2.2),"generator":(3.1,2.2),"waiting_seat":(2.2,.75),"sink":(2.0,.95),"shelf":(2.2,.9),"stretcher":(2.15,1.0),"crate":(1.25,.95),"chair":(.72,.72),"waste":(.5,.5),"tool_rack":(1.5,.7),"rail":(2.4,.28),"dune_stall":(4.0,3.0),"dune_crate":(1.5,1.2),"dune_cargo":(3.1,1.8),"dune_rock":(2.3,1.9),"dune_water":(3.2,2.5),"dune_skiff":(6.2,3.0),"dune_pillar":(1.4,1.4),"dune_console":(2.4,1.3),"dune_bench":(2.7,1.0),"dune_throne":(3.4,2.4),"dune_statue":(1.7,1.7),"dune_basin":(4.0,3.4),"dune_relic":(2.1,1.8),"dune_rack":(2.6,1.0),"dune_wind":(2.5,2.5)}
INK=(22,28,32)
def require(ok,msg):
    if not ok: raise ValueError(msg)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
def rgb(c):return tuple(int(c[i:i+2],16) for i in (1,3,5))
def shade(c,v):return tuple(max(0,min(255,i+v)) for i in c)
def footprint(p):
    w,d=KINDS[p['kind']];rot=p.get('rotation',0)
    require(rot in (0,90,180,270),'prop rotation must be a right angle')
    return (d,w) if rot in (90,270) else (w,d)
def compile_blueprint(b):
    require(b.get('version')==1,'unsupported blueprint')
    require(b.get('art','classic') in ('classic','inked','studio','desert_studio'),'unsupported art profile')
    require(re.fullmatch(r'[A-Za-z0-9_-]+',b['slug']),'invalid slug')
    W,D=b['size']; require(all(isinstance(v,(int,float)) and math.isfinite(v) and 6<=v<=80 for v in (W,D)),'invalid bounds')
    hx,hz=W/2,D/2;obs=[];segments=[];doors=[]
    def point(p):return len(p)==2 and all(math.isfinite(v) for v in p) and abs(p[0])<hx and abs(p[1])<hz
    require(point(b['spawn']),'invalid spawn')
    require(len(b['rooms'])<=24 and len({r['id'] for r in b['rooms']})==len(b['rooms']),'room IDs')
    for r in b['rooms']:
        x,z,X,Z=r['rect'];require(-hx<=x<X<=hx and -hz<=z<Z<=hz and point(r['waypoint']),'room bounds')
        require(x<r['waypoint'][0]<X and z<r['waypoint'][1]<Z,'waypoint outside room')
        require(re.fullmatch('#[0-9a-fA-F]{6}',r['color']),'room color')
    for w in b['walls']:
        axis,at,a,e=w['axis'],w['at'],w['from'],w['to'];require(axis in ('x','z') and a<e,'wall axis/range')
        limit=hx if axis=='x' else hz; cross=hz if axis=='x' else hx
        require(-limit<=a<e<=limit and abs(at)+.18<=cross,'wall exceeds stage')
        def wall(lo,hi):
            if hi-lo<.025:return
            p=((lo+hi)/2,at) if axis=='x' else (at,(lo+hi)/2); sized=(hi-lo,.32) if axis=='x' else (.32,hi-lo)
            segments.append({'at':p,'size':sized});obs.append([p[0]-sized[0]/2,p[1]-sized[1]/2,*sized])
        cursor=a
        for center,width in sorted(w['doors']):
            lo,hi=center-width/2,center+width/2
            require(width>=1.4 and cursor<=lo<hi<=e,'door overlaps or is too narrow')
            wall(cursor,lo);cursor=hi;doors.append({'axis':axis,'at':at,'center':center,'width':width})
        wall(cursor,e)
    for p in b['props']:
        require(p['kind'] in KINDS and point(p['at']),'unknown prop or bad position')
        require(p.get('variant','classic') in ('classic','studio') and (p.get('variant')!='studio' or (b.get('art')=='studio' and p['kind'] in ('bench','console','locker'))),'invalid studio variant')
        x,z=p['at'];w,d=footprint(p);rect=[x-w/2,z-d/2,w,d]
        require(abs(x)+w/2<hx and abs(z)+d/2<hz,'prop outside bounds')
        require(not any(rect[0]<q[0]+q[2] and q[0]<rect[0]+w and rect[1]<q[1]+q[3] and q[1]<rect[1]+d for q in obs),'prop intersects wall/prop: '+p['kind']+' '+str(p['at']))
        obs.append(rect)
    require(len(obs)<=256,'collision budget')
    for m in b.get('marks',[]):
        require(point(m['at']) and len(m['size'])==2 and all(0<v<=20 for v in m['size']) and abs(m['at'][0])+m['size'][0]/2<=hx and abs(m['at'][1])+m['size'][1]/2<=hz and re.fullmatch('#[0-9a-fA-F]{6}',m['color']),'invalid floor marking')
    require(len(b['lights'])<=48 and all(point(l['at']) and 0<l['energy']<=4 and .5<=l['range']<=24 and re.fullmatch('#[0-9a-fA-F]{6}',l['color']) for l in b['lights']),'lighting')
    def free(p):
        x,z=p
        return abs(x)<hx-.4 and abs(z)<hz-.4 and not any(a-.35<=x<=a+w+.35 and c-.35<=z<=c+d+.35 for a,c,w,d in obs)
    def key(p):return tuple(round(v*4) for v in p)
    start=key(b['spawn']);require(free(tuple(v/4 for v in start)),'blocked spawn')
    q=[start];seen={start}
    for x,z in q:
        for dx,dz in [(1,0),(-1,0),(0,1),(0,-1)]:
            n=(x+dx,z+dz)
            if n not in seen and free(tuple(v/4 for v in n)):seen.add(n);q.append(n)
    waypoints=[{'id':r['id'],'p':r['waypoint'],'reached':key(r['waypoint']) in seen} for r in b['rooms']]
    require(all(w['reached'] for w in waypoints),'unreachable room: '+str([w for w in waypoints if not w['reached']]))
    return {**b,'segments':segments,'doorframes':doors,'obstacles':obs,'waypoints':waypoints,'reachable_cells':len(seen)}
def draw_floor(b,out):
    W,D=b['size'];s=min(84,2048/max(W,D)); rng=random.Random(b['seed']);im=Image.new('RGB',(round(W*s),round(D*s)),(47,58,62));d=ImageDraw.Draw(im)
    def pt(x,z):return (round((x+W/2)*s),round((z+D/2)*s))
    for r in b['rooms']:
        x,z,X,Z=r['rect'];c=rgb(r['color']);d.rectangle((*pt(x,z),*pt(X,Z)),fill=c)
        for j in range(180):
            a,bz=rng.uniform(x,X-.2),rng.uniform(z,Z-.1); d.line([pt(a,bz),pt(min(X,a+rng.uniform(.04,.28)),bz+.02)],fill=shade(c,rng.choice([-12,-7,8,13])),width=rng.choice([1,2,3]))
        for j in range(math.ceil((X-x)/1.6)):
            a=x+j*1.6; d.line([pt(a,z),pt(a,Z)],fill=shade(c,-27),width=2)
        for j in range(math.ceil((Z-z)/1.6)):
            a=z+j*1.6;d.line([pt(x,a),pt(X,a)],fill=shade(c,-24),width=2)
        d.text(pt(x+.30,Z-.48),r['label'],font=font(max(14,round(s*.23))),fill=shade(c,62),stroke_width=1,stroke_fill=shade(c,-45))
    # Architecture-specific painted markings, contact shadows, service strips and floor mats.
    for r in b['rooms']:
        x,z,X,Z=r['rect'];c=rgb(r['color']);a=shade(c,-32)
        d.rectangle((*pt(x+.18,z+.18),*pt(X-.18,Z-.18)),outline=a,width=3)
        for j in range(3):
            d.line([pt(x+.36,z+.35+j*.1),pt(X-.36,z+.35+j*.1)],fill=shade(c,-13-j*4),width=2)
    for p in b['props']:
        x,z=p['at']; w,dep=footprint(p)
        if b.get('refined'):
            # Draw subtle local wear and grounding paint rather than duplicating dynamic shadows.
            c=(77,92,89);d.rounded_rectangle((*pt(x-w/2-.06,z-dep/2-.06),*pt(x+w/2+.06,z+dep/2+.06)),radius=3,outline=c,width=3)
            if p['kind'] in ('rack','shelf','crate','tool_rack'):
                for i in range(2):
                    xx=x-w/2-.14+i*(w+.28);d.line([pt(xx,z-dep/2-.11),pt(xx,z+dep/2+.11)],fill=(155,132,79),width=3)
        if p['kind']=='containment':
            c=(175,149,75); d.ellipse((*pt(x-2.25,z-2.25),*pt(x+2.25,z+2.25)),outline=c,width=5)
            for j in range(8):
                a=j*math.pi/4;d.line([pt(x+2.05*math.cos(a),z+2.05*math.sin(a)),pt(x+2.38*math.cos(a),z+2.38*math.sin(a))],fill=c,width=8)
        elif p['kind'] in ('island','decon','console','desk'):
            d.rounded_rectangle((*pt(x-w/2-.2,z-dep/2-.2),*pt(x+w/2+.2,z+dep/2+.35)),radius=8,fill=(54,67,68),outline=(107,126,120),width=3)
    # Painted service seams and cable-route lines through the main corridor.
    corridor=next((r for r in b['rooms'] if r['id']=='corridor'),None)
    if corridor:
        x,z,X,Z=corridor['rect']
        for a in (x+.36,X-.36):
            d.line([pt(a,z+.2),pt(a,Z-.2)],fill=(163,143,79),width=4)
            for k in range(math.floor((Z-z)/1.2)):
                c=z+.4+k*1.2;d.rectangle((*pt(a-.06,c),*pt(a+.06,c+.35)),fill=(54,63,61))
    if b.get('refined'):
        for mark in b.get('marks',[]):
            x,z=mark['at'];w,h=mark['size'];c=rgb(mark['color']);a=pt(x-w/2,z-h/2);q=pt(x+w/2,z+h/2)
            d.rounded_rectangle((*a,*q),radius=5,outline=c,width=4)
            if mark.get('label'):d.text(pt(x-w/2+.14,z-h/2+.12),mark['label'],font=font(max(14,round(s*.27))),fill=c,stroke_width=1,stroke_fill=(63,76,74))
            if mark.get('hatch'):
                for i in range(1,int(w/.45)):
                    xx=x-w/2+i*.45;d.line([pt(xx,z+h/2-.16),pt(xx+.12,z+h/2-.04)],fill=c,width=3)
    for door in b['doorframes']:
        ctr,w,at=door['center'],door['width'],door['at']; axis=door['axis']
        for k in range(int(w/.16)):
            a=ctr-w/2+k*.16;c=(185,144,58) if k%2==0 else (39,43,42)
            points=[pt(a,at-.24),pt(a+.16,at+.24)] if axis=='x' else [pt(at-.24,a),pt(at+.24,a+.16)]
            d.rectangle((*points[0],*points[1]),fill=c)
    for z in (-6,2,8):
        d.polygon([pt(0,z-.65),pt(-.38,z-.05),pt(-.13,z-.05),pt(-.13,z+.5),pt(.13,z+.5),pt(.13,z-.05),pt(.38,z-.05)],fill=(190,172,102))
    im.save(out/'floor.png')
def paint_material(name,c,seed,out):
    rng=random.Random(seed);im=Image.new('RGB',(512,512),c);d=ImageDraw.Draw(im)
    for i in range(180):
        x,y=rng.randrange(512),rng.randrange(512);d.line((x,y,x+rng.randrange(8,80),y+rng.randrange(-4,5)),fill=shade(c,rng.choice([-14,-7,6,15])),width=rng.choice([1,2,3]))
    d.rounded_rectangle((9,9,502,502),radius=12,outline=INK,width=7);d.line((23,22,489,22),fill=shade(c,50),width=4);d.line((20,490,490,490),fill=shade(c,-38),width=6)
    if name=='cabinet':
        for y in (70,230,390):
            d.rounded_rectangle((38,y,474,y+100),radius=5,fill=shade(c,-8),outline=INK,width=5);d.rounded_rectangle((185,y+15,327,y+32),radius=5,fill=INK);d.line((51,y+8,462,y+8), fill=shade(c,35),width=3)
    elif name=='wall':
        d.rectangle((22,340,490,391),fill=(59,89,90),outline=INK,width=3); d.line((23,353,489,353),fill=(143,171,163),width=4)
        for x in (38,474):d.line((x,51,x,319),fill=shade(c,-25),width=2)
    elif name=='armor':
        d.rounded_rectangle((48,48,464,464),radius=22,outline=INK,width=7);d.rounded_rectangle((62,62,450,155),radius=12,fill=shade(c,25),outline=INK,width=4)
        for y in range(220,430,31):d.rounded_rectangle((90,y,420,y+13),radius=5,fill=INK)
    elif name=='screen':
        d.rounded_rectangle((28,35,484,477),radius=15,fill=(13,35,33),outline=INK,width=8)
        for k in range(65,470,44):d.line((k,70,k,420),fill=(41,79,67),width=2);d.line((61,k,450,k),fill=(41,79,67),width=2)
        d.text((59,56),'C-07 / ANALYSIS',font=font(28),fill=(174,233,181));d.line([(55,290),(120,290),(155,224),(190,345),(233,245),(277,290),(339,198),(373,290),(452,290)],fill=(133,235,161),width=6)
        d.text((59,383),'SAMPLE / 07',font=font(24),fill=(174,233,181))
    elif name=='counter':
        d.rectangle((36,36,476,476),outline=shade(c,-45),width=4);d.line((38,42,467,42),fill=shade(c,20),width=4)
    elif name=='hazard':
        for x in range(-512,1024,150):d.polygon([(x,0),(x+68,0),(x+580,512),(x+512,512)],fill=INK)
    if name not in ('screen','hazard'):
        for x,y in ((25,25),(487,25),(25,487),(487,487)):d.ellipse((x-6,y-6,x+6,y+6),fill=INK,outline=shade(c,42),width=2)
    im.save(out/(name+'.png'))
def paint_inked_material(name,c,seed,out):
    """Original illustration: broad pigment shapes, dry-brush edges, hand-drawn hatching,
    form-specific panel drawings. No repeating photo noise or baked directional lighting."""
    rng=random.Random(seed);im=Image.new('RGB',(512,512),c);d=ImageDraw.Draw(im)
    def brush(x,y,length,width,color):
        # Irregular, tapered flat-color brush mark; retains deliberately drawn silhouettes.
        d.polygon([(x,y),(x+length*.32,y-rng.randint(1,5)),(x+length,y+rng.randint(-5,4)),(x+length*.88,y+width*.65),(x+length*.1,y+width)],fill=color)
    for j in range(100):
        x,y=rng.randrange(8,500),rng.randrange(8,500);brush(x,y,rng.randint(30,130),rng.randint(4,16),shade(c,rng.choice([-22,-15,-10,12,20])))
    # Edge ink wash and broken strokes (local material cues, not cast shadows).
    d.polygon([(0,0),(512,0),(508,24),(229,18),(0,30)],fill=shade(c,33));d.polygon([(0,475),(248,483),(512,468),(512,512),(0,512)],fill=shade(c,-37))
    for j in range(55):
        x,y=rng.randint(15,480),rng.choice([rng.randint(18,68),rng.randint(418,482)])
        d.line([(x,y),(x+16,y-9),(x+24,y-8)],fill=shade(c,-55),width=rng.choice([1,2,3]))
    d.rounded_rectangle((8,8,504,504),radius=13,outline=INK,width=8)
    d.line((24,27,486,24),fill=shade(c,55),width=4);d.line((21,480,490,486),fill=shade(c,-62),width=4)
    def label(box,text,fg=(220,220,185),bg=(38,50,52),n=29):
        d.rounded_rectangle(box,radius=7,fill=bg,outline=INK,width=4);d.text((box[0]+12,box[1]+8),text,font=font(n),fill=fg)
    def panel(box,fill):
        d.rounded_rectangle(box,radius=10,fill=fill,outline=INK,width=5)
        x,y,X,Y=box;d.line((x+7,y+8,X-8,y+6),fill=shade(fill,33),width=4)
    if name=='bench_panel':
        label((35,42,280,95),'RESEARCH / 07',n=23)
        for i,y in enumerate((126,255,384)):
            panel((35,y,477,y+93),shade(c,-9-i*3));d.rounded_rectangle((180,y+20,332,y+37),radius=7,fill=INK);d.line((191,y+24,321,y+24),fill=shade(c,42),width=2)
        d.polygon([(47,121),(70,121),(51,470),(34,471)],fill=shade(c,28))
    elif name=='worktop':
        panel((35,39,478,473),shade(c,8));d.rectangle((57,62,457,95),fill=(83,118,116),outline=INK,width=3)
        # Hand-drawn sample grid and measurement dashes form part of the surface design.
        for x in range(80,425,48):d.line((x,112,x,145),fill=(78,105,97),width=3)
        for j in range(5):d.line((65,380+j*15,220+rng.randrange(18),379+j*15),fill=shade(c,-46),width=3)
        d.text((311,412),'C-07',font=font(35),fill=shade(c,-46))
    elif name=='console_panel':
        panel((43,60,468,455),shade(c,-15));label((73,81,318,137),'OBSERVACAO',n=24)
        for i in range(5):
            y=181+i*43;d.rounded_rectangle((70,y,442,y+19),radius=6,fill=(25,37,40),outline=INK,width=2);d.line((75,y+2,435,y+2),fill=shade(c,22),width=2)
        for x in (87,120,153):d.ellipse((x,417,x+16,433),fill=(123,198,141),outline=INK,width=3)
    elif name=='console_top':
        panel((36,40,478,468),(48,66,69));d.rounded_rectangle((52,52,460,233),radius=9,fill=(17,30,32),outline=INK,width=5)
        for x in range(77,450,42):d.line((x,75,x,212),fill=(45,85,79),width=2)
        d.line([(70,166),(120,166),(160,112),(200,193),(240,135),(280,166),(330,94),(365,167),(448,166)],fill=(137,223,173),width=5)
        for i in range(7):
            x=58+i*56;panel((x,292,x+40,330),(115,150,137));d.rectangle((x+8,298,x+31,307),fill=(180,232,177))
        d.text((66,391),'SITE // C-07',font=font(29),fill=(172,205,183))
    elif name=='containment_top':
        d.ellipse((26,26,486,486),fill=(74,91,95),outline=INK,width=9);d.ellipse((46,46,466,466),outline=(187,148,72),width=14);d.ellipse((123,123,389,389),fill=(39,69,73),outline=INK,width=8)
        for i in range(12):
            a=i*math.pi/6; x=256+184*math.cos(a);y=256+184*math.sin(a); d.line((x,y,256+208*math.cos(a),256+208*math.sin(a)),fill=(225,191,117),width=7)
        d.text((146,228),'C-07',font=font(78),fill=(174,215,195),stroke_width=3,stroke_fill=INK)
    elif name=='locker_panel':
        panel((38,36,474,475),shade(c,-12));label((63,60,250,115),'AUTHORIZED',n=20)
        for i in range(4):d.rounded_rectangle((90,149+i*29,430,162+i*29),radius=6,fill=INK)
        d.rounded_rectangle((380,272,419,401),radius=7,fill=(29,40,40),outline=INK,width=4);d.line((389,286,389,384),fill=shade(c,50),width=4)
    elif name=='machine_panel':
        panel((48,48,464,464),shade(c,-18));label((65,62,380,116),'POWER / CONTAIN',n=24)
        for i in range(6):
            x=76+i*68;d.rectangle((x,157,x+34,385),fill=(34,44,48),outline=INK,width=3);d.line((x+5,165,x+5,379),fill=shade(c,42),width=3)
        for x in (90,422):d.ellipse((x-12,416,x+12,440),fill=(198,156,79),outline=INK,width=3)
    elif name=='paper':
        d.rectangle((40,38,472,474),fill=(189,184,149),outline=INK,width=3);d.text((65,63),'RELATORIO 07',font=font(32),fill=(64,70,60));d.line((64,116,448,116),fill=(112,78,56),width=5)
        for j in range(9):d.line((64,150+j*27,440-rng.randrange(55),151+j*27),fill=(96,100,83),width=3)
    for x,y in ((25,25),(487,25),(25,487),(487,487)):d.ellipse((x-7,y-7,x+7,y+7),fill=INK,outline=shade(c,40),width=2);d.line((x-3,y+2,x+3,y-2),fill=shade(c,38),width=2)
    im.save(out/(name+'.png'))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('blueprint',type=Path);ap.add_argument('out',type=Path);args=ap.parse_args();b=compile_blueprint(json.loads(args.blueprint.read_text()));args.out.mkdir(parents=True,exist_ok=True);draw_floor(b,args.out)
    for i,(name,c) in enumerate({'wall':(148,157,153),'cabinet':(123,146,139),'armor':(70,83,88),'screen':(31,56,51),'counter':(174,183,171),'hazard':(196,162,68)}.items()):paint_material(name,c,b['seed']+i,args.out)
    if b.get('art') in ('inked','studio'):
        palette={'bench_panel':(126,148,138),'worktop':(163,178,162),'console_panel':(69,93,86),'console_top':(91,126,111),'containment_top':(74,99,103),'locker_panel':(75,94,97),'machine_panel':(102,98,79),'paper':(184,177,143)}
        for i,(n,c) in enumerate(palette.items()):paint_inked_material(n,c,b['seed']+90+i,args.out)
    (args.out/'compiled.json').write_text(json.dumps(b,ensure_ascii=False,indent=2));print('BLUEPRINT PASS:',len(b['segments']),'wall sections;',b['reachable_cells'],'reachable cells')
if __name__=='__main__':main()
