"""Compile an authored blueprint to deterministic geometry/texture inputs, without external assets."""
import argparse, json, math, random, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
KINDS={"bench":(3.0,1.25),"microscope":(2.0,1.3),"cabinet":(1.25,1.5),"sample_rack":(1.8,1.0),"decon":(2.5,2.2),"locker":(1.5,.85),"containment":(3.8,3.8),"console":(2.8,1.25),"island":(2.8,1.5),"archive":(2.0,.9),"desk":(2.2,1.35),"rack":(1.25,1.3),"cart":(1.1,.8)}
INK=(22,28,32)
def require(ok,msg):
    if not ok: raise ValueError(msg)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
def rgb(c):return tuple(int(c[i:i+2],16) for i in (1,3,5))
def shade(c,v):return tuple(max(0,min(255,i+v)) for i in c)
def compile_blueprint(b):
    require(b.get('version')==1,'unsupported blueprint')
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
        x,z=p['at'];w,d=KINDS[p['kind']];rect=[x-w/2,z-d/2,w,d]
        require(abs(x)+w/2<hx and abs(z)+d/2<hz,'prop outside bounds')
        require(not any(rect[0]<q[0]+q[2] and q[0]<rect[0]+w and rect[1]<q[1]+q[3] and q[1]<rect[1]+d for q in obs),'prop intersects wall/prop: '+p['kind'])
        obs.append(rect)
    require(len(obs)<=256,'collision budget')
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
    require(all(w['reached'] for w in waypoints),'unreachable room')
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
        x,z=p['at']; w,dep=KINDS[p['kind']]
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
def main():
    ap=argparse.ArgumentParser();ap.add_argument('blueprint',type=Path);ap.add_argument('out',type=Path);args=ap.parse_args();b=compile_blueprint(json.loads(args.blueprint.read_text()));args.out.mkdir(parents=True,exist_ok=True);draw_floor(b,args.out)
    for i,(name,c) in enumerate({'wall':(148,157,153),'cabinet':(123,146,139),'armor':(70,83,88),'screen':(31,56,51),'counter':(174,183,171),'hazard':(196,162,68)}.items()):paint_material(name,c,b['seed']+i,args.out)
    (args.out/'compiled.json').write_text(json.dumps(b,ensure_ascii=False,indent=2));print('BLUEPRINT PASS:',len(b['segments']),'wall sections;',b['reachable_cells'],'reachable cells')
if __name__=='__main__':main()
