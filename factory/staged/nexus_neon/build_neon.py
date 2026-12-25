"""Nexus intergalactic city. Original sci-fi silhouettes and Studio B atlases."""
import bpy,sys,json,math,base64,hashlib,random
from pathlib import Path
from collections import defaultdict
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();b=json.loads((out/'compiled.json').read_text());inner=b['indoor'];W,D=b['size'];rotation=None;rng=random.Random(b['seed'])
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;batches=defaultdict(lambda:[[],[],[]])
def V(x,y,z):
    if rotation:
        px,pz,theta=rotation;dx=x-px;dz=z-pz;x,z=px+dx*math.cos(theta)-dz*math.sin(theta),pz+dx*math.sin(theta)+dz*math.cos(theta)
    return (x,-z,y)
def face(mat,pts,uv=None):
    v,f,t=batches[mat];i=len(v);v.extend(V(*p) for p in pts);f.append(tuple(range(i,i+len(pts))));t.append(uv or [(0,1),(0,0),(1,0),(1,1)][:len(pts)])
def atlas_uv(mat,face,uv):
    if not mat.startswith('studio_'):return uv
    # Map local upright UVs to the six-face 3x2 vector/brush atlas with texel guard.
    return [((face%3+(3+u*378)/384)/3,(1-face//3+(3+v*378)/384)/2) for u,v in uv]
def box(mat,x,z,w,d,y,h,top=None):
    a,c=x-w/2,z-d/2;e,g=x+w/2,z+d/2;u=y+h
    face(top or mat,[(a,u,c),(a,u,g),(e,u,g),(e,u,c)],atlas_uv(top or mat,4,[(0,1),(0,0),(1,0),(1,1)]))
    # Each illustrated face reads upright when viewed from outside; normals point out.
    side=[(0,0),(1,0),(1,1),(0,1)]
    face(mat,[(e,y,c),(a,y,c),(a,u,c),(e,u,c)],atlas_uv(mat,1,side))
    face(mat,[(a,y,g),(e,y,g),(e,u,g),(a,u,g)],atlas_uv(mat,0,side))
    face(mat,[(a,y,c),(a,y,g),(a,u,g),(a,u,c)],atlas_uv(mat,2,side))
    face(mat,[(e,y,g),(e,y,c),(e,u,c),(e,u,g)],atlas_uv(mat,3,side))
    face(mat,[(a,y,c),(e,y,c),(e,y,g),(a,y,g)],atlas_uv(mat,5,[(0,0),(1,0),(1,1),(0,1)]))
def outlined(mat,x,z,w,d,y,h,top=None,line=.034):
    box(mat,x,z,w,d,y,h,top)
    if line:
        for zz in (z-d/2,z+d/2):box('ink',x,zz,w+line,line,y+h-line/2,line)
        for xx in (x-w/2,x+w/2):
            box('ink',xx,z,line,d+line,y+h-line/2,line)
            for zz in (z-d/2,z+d/2):box('ink',xx,zz,line,line,y,h)

def chamfered(mat,x,z,w,d,y,h,top=None,bevel=.09):
    # Distinct flat face artwork remains correctly oriented; narrow chamfers are dark solid trim.
    a,c=x-w/2,z-d/2;e,g=x+w/2,z+d/2;v=min(bevel,w/5,d/5);u=y+h
    ring=[(a+v,c),(a,c+v),(a,g-v),(a+v,g),(e-v,g),(e,g-v),(e,c+v),(e-v,c)]
    face(top or mat,[(X,u,Z) for X,Z in ring],atlas_uv(top or mat,4,[((X-a)/w,1-(Z-c)/d) for X,Z in ring]))
    face('cap',[(X,y,Z) for X,Z in ring[::-1]],[((X-a)/w,(Z-c)/d) for X,Z in ring[::-1]])
    sides=[None,2,None,0,None,3,None,1]
    for i,(X,Z) in enumerate(ring):
        P,Q=ring[(i+1)%8];index=sides[i];surface='cap' if index is None else mat
        face(surface,[(X,y,Z),(P,y,Q),(P,u,Q),(X,u,Z)],atlas_uv(surface,index or 0,[(0,0),(1,0),(1,1),(0,1)]))
def sloped_top(mat,x,z,w,d,y,front=.08,back=.18):
    a,c=x-w/2,z-d/2;e,g=x+w/2,z+d/2
    face(mat,[(a,y+back,c),(a,y+front,g),(e,y+front,g),(e,y+back,c)],atlas_uv(mat,4,[(0,1),(0,0),(1,0),(1,1)]))
    face('cap',[(a,y,g),(e,y,g),(e,y+front,g),(a,y+front,g)],[(0,0),(1,0),(1,1),(0,1)])
    face('cap',[(e,y,c),(a,y,c),(a,y+back,c),(e,y+back,c)],[(0,0),(1,0),(1,1),(0,1)])
    face('cap',[(a,y,c),(a,y,g),(a,y+front,g),(a,y+back,c)])
    face('cap',[(e,y,g),(e,y,c),(e,y+back,c),(e,y+front,g)])

def cylinder(mat,x,z,r,y,h,n=16,r_top=None,top=None):
    rt=r if r_top is None else r_top
    for i in range(n):
        a=2*math.pi*i/n; aa=2*math.pi*(i+1)/n
        p=(x+r*math.cos(a),y,z+r*math.sin(a));q=(x+r*math.cos(aa),y,z+r*math.sin(aa))
        P=(x+rt*math.cos(a),y+h,z+rt*math.sin(a));Q=(x+rt*math.cos(aa),y+h,z+rt*math.sin(aa))
        face(mat,[p,P,Q,q],[(i/n,0),(i/n,1),((i+1)/n,1),((i+1)/n,0)])
        face(top or mat,[(x,y+h,z),Q,P],[(.5,.5),(.5+.5*math.cos(aa),.5+.5*math.sin(aa)),(.5+.5*math.cos(a),.5+.5*math.sin(a))])
        face(mat,[(x,y,z),p,q],[(.5,.5),(0,0),(1,0)])
def prism(mat,ring,y,h,top=None,rt=.89):
    cx=sum(x for x,z in ring)/len(ring);cz=sum(z for x,z in ring)/len(ring);upper=[(cx+(x-cx)*rt,cz+(z-cz)*rt) for x,z in ring]
    for i,(x,z) in enumerate(ring):
        X,Z=ring[(i+1)%len(ring)];u,v=upper[i];U,Vv=upper[(i+1)%len(ring)];face(mat,[(x,y,z),(X,y,Z),(U,y+h,Vv),(u,y+h,v)])
    face(top or mat,[(x,y+h,z) for x,z in upper],[(.5+(x-cx)/max(.1,max(abs(q-cx) for q,z in upper)*2),.5+(z-cz)/max(.1,max(abs(q-cz) for x,q in upper)*2)) for x,z in upper])
ALLOY='facade_factory';FREIGHT='facade_factory';TECH='facade_spire'
S=b['sector']
def slab(mat,x,z,w,d,y,h,top=None):chamfered(mat,x,z,w,d,y,h,top,.10)
def LED(x,z,w,d,y,h=.055,col='lamp_cyan'):box(col,x,z,w,d,y,h)
def station_column(x,z,h=3.0):
 slab(ALLOY,x,z,.88,.88,0,.18,'chrome');slab(ALLOY,x,z,.62,.62,.18,h-.4,'chrome')
 slab('navy',x,z,1.05,1.05,h-.22,.22,'chrome');LED(x,z,.80,.80,h,.07)
 for dz in [-.33,.33]:LED(x,z+dz,.10,.03,.32,h-.65)
def seat(x,z,mat='seat_blue'):
 for dx in (-.98,.98):slab('navy',x+dx,z,.30,.70,0,.43,'chrome')
 slab(mat,x,z,2.7,.82,.43,.19,mat)
 slab(mat,x,z-.43,2.7,.17,.62,.50,mat)
 for dx in (-1.28,0,1.28):box('chrome',x+dx,z,.10,.9,.62,.14)
def console(x,z,w=2.40,d=1.20):
 slab(ALLOY,x,z,w*.89,d*.83,0,.72,'chrome');sloped_top(TECH,x,z,w,d,.70,.08,.30)
 slab('navy',x,z-d*.28,w*.75,.16,1.00,.43,'chrome')
 box('glass',x,z-d*.28+.093,w*.66,.03,1.03,.31);LED(x,z-d*.28+.115,w*.60,.025,1.05,.045)
 for dx in (-w*.32,-w*.13,w*.10,w*.30):LED(x+dx,z+d*.28,.13,.13,.84,.045,'lamp_violet' if dx<0 else 'lamp_cyan')
def crate(x,z,w=1.4,d=1.2,h=.68,y=0):
 slab(FREIGHT,x,z,w,d,y,h,FREIGHT)
 for dx in (-w*.36,w*.36):box('chrome',x+dx,z,.08,d*.99,y+h-.07,.08)
 LED(x,z+d/2+.012,w*.42,.025,y+h*.56,.04)
def planter(x,z,r=1.28):
 cylinder('navy',x,z,r,0,.28,20,r_top=r*.92);cylinder('chrome',x,z,r*.95,.28,.11,20);cylinder('soil',x,z,r*.82,.39,.05,20)
 for i in range(7):
    a=i*math.tau/7+.3;xx=x+r*.58*math.cos(a);zz=z+r*.58*math.sin(a)
    cylinder('leaf_dark',xx,zz,.16,.44,.63,8,r_top=.12)
    for j in range(4):
      theta=a+j*math.pi/2;dx=.43*math.cos(theta);dz=.43*math.sin(theta)
      face('leaf_light' if j%2 else 'leaf',[(xx,.9,zz),(xx+dx*.60-dz*.20,1.07,zz+dz*.60+dx*.20),(xx+dx,1.23+(i%3)*.11,zz+dz),(xx+dx*.51+dz*.18,1.02,zz+dz*.51-dx*.18)])
 # luminous botanical spire, illustration-style broad simple faceted petals.
 cylinder('leaf_dark',x,z,.14,.44,1.14,10,r_top=.08)
 for j in range(6):
    t=j*math.tau/6;dx=.60*math.cos(t);dz=.60*math.sin(t)
    face('leaf_light',[(x,1.43,z),(x+dx*.6-dz*.25,1.56,z+dz*.6+dx*.25),(x+dx,1.95,z+dz),(x+dx*.60+dz*.25,1.56,z+dz*.60-dx*.25)])
 cylinder('lamp_cyan',x,z,.12,1.58,.26,10,r_top=.05)
def holo(x,z):
 cylinder('navy',x,z,.94,0,.23,16,r_top=.85);cylinder('chrome',x,z,.78,.23,.11,16);cylinder('lamp_cyan',x,z,.60,.34,.07,16)
 # weightless stylized display using actual emissive geometric rings and translucent-look opaque facets.
 for y,r in [(1.05,.40),(1.6,.52),(2.04,.27)]:
    for i in range(12):
      a=i*math.tau/12;A=(i+1)*math.tau/12
      face('lamp_cyan' if i%3 else 'lamp_violet',[(x+r*math.cos(a),y,z+r*math.sin(a)),(x+r*math.cos(A),y,z+r*math.sin(A)),(x+r*math.cos(A),y+.045,z+r*math.sin(A)),(x+r*math.cos(a),y+.045,z+r*math.sin(a))])
 for i in range(6):
    a=i*math.tau/6;A=a+math.tau/6
    face('glass',[(x,2.18,z),(x+.38*math.cos(a),1.56,z+.38*math.sin(a)),(x+.38*math.cos(A),1.56,z+.38*math.sin(A))],[(.5,1),(0,0),(1,0)])
    face('glass_dark',[(x,.97,z),(x+.38*math.cos(A),1.56,z+.38*math.sin(A)),(x+.38*math.cos(a),1.56,z+.38*math.sin(a))],[(.5,0),(1,1),(0,1)])
def ship(x,z):
 # Original civilian passenger shuttle: swept nacelles, dark illustrated cockpit and berth stripes.
 ring=[(x-4.45,z),(x-3.35,z-1.25),(x-1.2,z-1.46),(x+.95,z-2.05),(x+4.1,z-2.55),(x+4.40,z-1.30),(x+3.88,z),(x+4.40,z+1.30),(x+4.1,z+2.55),(x+.95,z+2.05),(x-1.2,z+1.46),(x-3.35,z+1.25)][::-1]
 prism('navy',ring,.24,.38,'chrome',.96);prism('chrome',ring,.62,.32,'chrome',.88)
 core=[(x-3.60,z),(x-2.45,z+1.01),(x+1.95,z+1.17),(x+3.20,z+.65),(x+3.20,z-.65),(x+1.95,z-1.17),(x-2.45,z-1.01)]
 prism('glass_dark',core,.92,.70,'glass',.78)
 slab(ALLOY,x+.55,z,3.2,1.24,1.52,.24,'chrome')
 for dz in (-1.76,1.76):
  slab('navy',x+1.85,z+dz,3.7,.60,.52,.52,'chrome')
  slab(ALLOY,x+1.30,z+dz,2.2,.56,1.04,.18,'chrome')
  LED(x+3.56,z+dz,.14,.41,.71,.28,'lamp_violet')
  LED(x+.36,z+dz,1.45,.085,1.23,.04)
 for dx in (-.7,.15,1.,1.85):LED(x+dx,z+.67,.45,.035,1.05,.18);LED(x+dx,z-.67,.45,.035,1.05,.18)
 for dx in (-2.4,2.4):
  for dz in (-.75,.75):slab('navy',x+dx,z+dz,.44,.34,0,.27,'chrome')
# Open-city facades. Footprints remain solid; streets and plazas between buildings are playable.
def facade_sign(x,z,w,y,h,mat):
 # Thin double-sided front-facing plate, no extra floor collision.
 box('navy',x,z,w+.12,.14,y-.04,h+.08)
 face(mat,[(x-w/2,y,z+.075),(x+w/2,y,z+.075),(x+w/2,y+h,z+.075),(x-w/2,y+h,z+.075)],[(0,0),(1,0),(1,1),(0,1)])
def city_building(x,z,w,d,h,mode,idx):
 slab('navy',x,z,w,d,0,.20,'chrome')
 slab(ALLOY,x,z,w*.96,d*.96,.20,h-.40,'chrome')
 # Alternating recessed storefront windows and structural mullions along public-facing elevations.
 front=z+d*.482
 slab('navy',x,front,w*.86,.085,.28,1.65,'chrome')
 for j in range(4):
  xx=x-w*.33+j*w*.22
  box('glass_dark',xx,front+.052,w*.19,.024,.38,1.31)
  LED(xx,front+.072,w*.17,.021,1.62,.055,'lamp_violet' if mode=='cafe' else 'lamp_cyan')
  box('chrome',xx+w*.104,front+.03,.065,.065,.30,1.65)
 if mode in ('shop','cafe','arcade'):
  slab('seat_purple' if mode=='cafe' else 'glass_dark',x,z+d*.40,w*.95,d*.15,1.96,.14,'seat_purple' if mode=='cafe' else 'seat_blue')
  facade_sign(x,front,w*.67,2.22,.69,'sign_cafe' if mode=='cafe' else 'sign_trade')
 elif mode in ('hangar','factory'):
  # Tall illustrated loading bay door, rim lighting and overhead transit sign.
  slab('navy',x,front,w*.58,.12,.24,2.45,'chrome')
  for j in range(7):
   box('glass_dark' if mode=='hangar' else 'navy',x,front+.065,w*.52,.038,.32+j*.29,.25)
  for dx in (-w*.28,w*.28):LED(x+dx,front+.08,.095,.035,.37,2.16,'lamp_violet' if mode=='factory' else 'lamp_cyan')
  facade_sign(x,front,w*.55,2.91,.70,'sign_ind' if mode=='factory' else 'sign_dock')
 # Side-window bands and upper-level rhythm all around the volume.
 for side in (-1,1):
  for y in range(3,int(h-.35),1):
   for j in range(3):
    zz=z-d*.30+j*d*.30
    box('glass' if (idx+j+y)%3 else 'glass_dark',x+side*w*.484,zz,.028,d*.25,y,.62)
   for j in range(4):
    xx=x-w*.33+j*w*.22
    box('glass_dark' if (idx+y+j)%4==0 else 'glass',xx,z+side*d*.484,w*.18,.027,y,.62)
  LED(x+side*w*.482,z,.05,d*.84,h-.10,.055)
 slab('chrome',x,z,w*.95,d*.95,h-.22,.22,'chrome')
 slab('navy',x,z,w*.76,d*.75,h,.17,'glass_dark')
 # Distinct roof equipment and skyline silhouette.
 if mode=='tower':
  y=h+.17;slab('glass_dark',x,z,w*.62,d*.58,y,1.12,'glass')
  slab(ALLOY,x,z,w*.47,d*.42,y+1.12,.48,'chrome')
  cylinder('chrome',x,z,.14,y+1.60,1.35,10,r_top=.065);cylinder('lamp_violet',x,z,.12,y+2.95,.20,10)
  for dx in [-w*.28,w*.28]:
   LED(x+dx,z,w*.18,d*.45,y+.03,.09)
 else:
  for dx in (-w*.26,w*.26):
   slab(ALLOY,x+dx,z,d*.29,d*.36,h+.17,.36,'chrome')
   for dz in (-d*.08,d*.04,d*.16):box('navy',x+dx,z+dz,d*.24,.045,h+.53,.035)
  slab('glass_dark',x,z-d*.27,w*.52,d*.12,h+.2,.20,'glass')
def city_dome(x,z):
 slab('navy',x,z,6.32,5.25,0,.18,'chrome');cylinder('chrome',x,z,2.54,.18,.28,24)
 cylinder('glass_dark',x,z,2.19,.46,1.95,24,r_top=1.88);cylinder('glass',x,z,1.88,2.41,.72,24,r_top=.92);cylinder('chrome',x,z,.92,3.13,.28,20,r_top=.60);cylinder('lamp_cyan',x,z,.48,3.41,.12,20)
 facade_sign(x,z+2.34,2.4,.55,.68,'sign_corp')
 for i in range(8):
  a=i*math.tau/8;X=x+2.18*math.cos(a);Z=z+2.18*math.sin(a);cylinder('chrome',X,Z,.09,.45,1.75,8,r_top=.065)
def city_transit(x,z):
 slab(ALLOY,x,z,4.54,3.10,0,.16,'chrome')
 for dx in (-1.87,1.87):
  for dz in (-1.12,1.12):slab('chrome',x+dx,z+dz,.22,.22,.16,2.37,'chrome')
 slab('glass_dark',x,z,4.46,2.98,2.52,.20,'glass');LED(x,z+1.46,4.20,.07,2.65,.065)
 facade_sign(x,z+1.47,3.05,2.00,.49,'sign_dock')
 console(x,z-.60,2.1,1.20)
def city_vehicle(x,z,w,d,tram=False):
 # Smooth civilian vehicle silhouette, recessed glazing, front and rear lights.
 slab('navy',x,z,w,d,.10,.33,'chrome')
 ring=[(x-w*.48,z),(x-w*.36,z+d*.43),(x+w*.36,z+d*.43),(x+w*.48,z+d*.24),(x+w*.48,z-d*.24),(x+w*.36,z-d*.43),(x-w*.36,z-d*.43)]
 prism('glass_dark' if tram else 'seat_blue',ring,.43,.33,'chrome',.94)
 slab('glass_dark',x,z,w*.60,d*.79,.76,.38 if not tram else .62,'glass')
 if tram:
  for dz in (-d*.41,d*.41):
   for dx in (-w*.25,0,w*.25):LED(x+dx,z+dz,w*.20,.04,.91,.13)
 for dz in (-d*.28,d*.28):
  LED(x-w*.44,z+dz,.08,.13,.56,.08);LED(x+w*.44,z+dz,.08,.13,.56,.08,'lamp_violet')
# Detailed architecture: texture-rich faces combined with silhouette-changing geometry and real recesses.
def trim_box(x,z,w,d,y,h,mat='steel_dark'):
 box(mat,x,z,w,d,y,h,'roof')
def neon_facade(x,z,w,d,y,h,mat):
 # All sides use straight-on illustrated elevation, correctly oriented by the box UVs.
 box(mat,x,z,w,d,y,h,'roof')
def main_tower(x,z,w,d,h,mat,index,kind):
 trim_box(x,z,w,d,0,.25,'steel_dark')
 # Commercial podium accurately sits within the solid building collision footprint.
 neon_facade(x,z,w*.96,d*.96,.25,3.8,'facade_shop' if kind!='factory' else 'facade_factory')
 for dz in (-d*.485,d*.485):
  box('steel_dark',x,z+dz,w*.93,.12,4.04,.24)
  LED(x,z+dz,w*.91,.06,4.12,.06,'lamp_magenta' if index%3==0 else 'lamp_cyan')
 # Main vertical mass is set back from podium, facades divided into real structural tiers.
 corew=w*.76;cored=d*.77
 y=4.25
 remaining=h-y
 tiers=max(1,round(remaining/5.4))
 th=remaining/tiers
 for j in range(tiers):
  wf=1.0-.035*j;df=1.0-.025*j
  ww=corew*wf;dd=cored*df
  neon_facade(x,z,ww,dd,y+j*th,th-.13,mat)
  trim_box(x,z,ww+.12,dd+.12,y+j*th+th-.13,.14,'steel_dark')
  # real protruding structural ribs and inset bands, breaking box silhouettes
  for side in (-1,1):
   for dx in (-ww*.34,ww*.34):trim_box(x+dx,z+side*dd*.503,.22,.25,y+j*th+.15,th-.34,'steel')
   for dz in (-dd*.34,dd*.34):trim_box(x+side*ww*.503,z+dz,.25,.22,y+j*th+.15,th-.34,'steel')
   if j%2==0:
    LED(x,z+side*dd*.51,ww*.80,.055,y+j*th+th-.30,.055,'lamp_cyan' if index%2 else 'lamp_violet')
   # thin vertical neon accents, not across walkable street
   if j%2==1:LED(x+side*ww*.505,z,.035,dd*.045,y+j*th+.25,th-.55,'lamp_magenta' if mat=='facade_shop' else 'lamp_cyan')
 # dramatic buttresses on all four corners anchored inside footprint
 for dx in (-w*.43,w*.43):
  for dz in (-d*.43,d*.43):
   trim_box(x+dx,z+dz,.37,.42,.26,4.0,'steel')
   LED(x+dx,z+dz+.20,.10,.025,1.0,2.65,'lamp_cyan')
 # Upper mechanical roof section, another setback and a directional mast.
 trim_box(x,z,w*.65,d*.62,h,.24,'steel_dark')
 neon_facade(x,z,w*.47,d*.43,h+.24,1.25,'facade_factory')
 trim_box(x,z,w*.52,d*.49,h+1.49,.16,'steel')
 for dx in (-w*.19,w*.19):
  for dz in (-d*.18,d*.18):
   trim_box(x+dx,z+dz,.55,.72,h+1.65,.40,'steel_dark')
   LED(x+dx,z+dz,.45,.48,h+2.03,.06,'lamp_violet')
 if kind in ('mega','spire'):
  cylinder('steel',x,z,.28,h+1.65,1.8,12,r_top=.13)
  cylinder('lamp_cyan',x,z,.14,h+3.45,.25,10,r_top=.10)
  for dx in (-w*.24,w*.24):trim_box(x+dx,z,1.0,d*.3,h+.24,.9,'roof')
def arcade(x,z,w,d,h,index):
 trim_box(x,z,w,d,0,.20)
 # Actual floors with recessed ground-level glazing and continuous shadow canopies.
 neon_facade(x,z,w*.96,d*.96,.20,3.4,'facade_shop')
 for dz in (-d*.45,d*.45):
  trim_box(x,z+dz,w*.98,d*.095,3.55,.30,'steel')
  LED(x,z+dz,w*.94,.055,3.82,.07,'lamp_magenta' if index%2 else 'lamp_cyan')
 for j in range(2):
  y=3.86+j*(h-3.86)/2
  ww=w*(.82-.08*j);dd=d*(.82-.08*j);th=(h-3.86)/2
  neon_facade(x,z,ww,dd,y,th-.16,'facade_shop')
  trim_box(x,z,ww+.20,dd+.20,y+th-.16,.18)
  for side in (-1,1):LED(x,z+side*dd*.51,ww*.78,.06,y+.12,.085,'lamp_violet' if j else 'lamp_cyan')
 # Vertical signage stacks and awnings on building corners.
 for dx in (-w*.39,w*.39):
  for j in range(3):
   zfront=z+d*.487
   trim_box(x+dx,zfront,.85,.17,.42+j*1.03,.87,'steel')
   box('facade_shop',x+dx,zfront+.10,.72,.04,.47+j*1.03,.74)
   LED(x+dx,zfront+.125,.65,.03,.44+j*1.03,.05,'lamp_magenta' if j%2 else 'lamp_amber')
 trim_box(x,z,w*.61,d*.55,h,.27,'steel_dark')
 neon_facade(x,z,w*.40,d*.32,h+.27,.68,'facade_factory')
 for dx in (-w*.22,w*.22):trim_box(x+dx,z,.72,d*.20,h+.27,.59,'steel')
def night_terminal(x,z):
 trim_box(x,z,8.45,5.55,0,.17)
 neon_facade(x,z-1.2,8.2,3.0,.17,3.8,'facade_shop')
 trim_box(x,z,8.36,5.40,3.98,.28,'steel_dark')
 LED(x,z+2.6,8.10,.055,4.22,.085,'lamp_cyan')
 for dx in (-3.7,3.7):trim_box(x+dx,z+2.05,.21,.23,.17,3.8,'steel')
 console(x,z+.65,2.3,1.10)
def vendor(x,z,index):
 trim_box(x,z,2.78,2.05,0,.20)
 neon_facade(x,z-.48,2.68,1.05,.20,1.88,'facade_shop')
 trim_box(x,z,2.73,1.98,2.08,.19,'steel_dark')
 LED(x,z+.98,2.60,.055,2.22,.07,'lamp_magenta' if index%2 else 'lamp_amber')
 for dx in (-1.15,1.15):trim_box(x+dx,z+.76,.15,.16,.2,1.90,'steel')
 trim_box(x,z+.62,2.4,.66,.20,.82,'steel_dark')
 for dx in (-.85,-.25,.35,.85):slab('facade_factory',x+dx,z+.62,.39,.40,1.02,.34,'roof')
def city_panel(x,z,index):
 trim_box(x,z,2.0,1.05,0,.14)
 trim_box(x,z,.25,.27,.14,2.85,'steel')
 trim_box(x,z,1.85,.21,1.30,1.35,'steel_dark')
 box('facade_shop',x,z+.13,1.71,.04,1.38,1.18)
 LED(x,z+.15,1.64,.035,2.56,.07,'lamp_magenta' if index%2 else 'lamp_cyan')
 LED(x,z+.15,.12,.035,1.40,1.17,'lamp_violet')
# Floor and modular walls; cutaway height ensures sightlines and pawn access.
face('floor',[(-W/2,0,-D/2),(-W/2,0,D/2),(W/2,0,D/2),(W/2,0,-D/2)],[(0,1),(0,0),(1,0),(1,1)])
for wall in b['segments']:
 x,z=wall['at'];w,d=wall['size'];along=w>d;L=max(w,d);count=max(1,math.ceil(L/2.4));h=1.65 if inner else 1.25
 for i in range(count):
    a=-L/2+(i+.5)*L/count;X=x+a if along else x;Z=z if along else z+a;ww=w/count if along else w;dd=d if along else d/count
    slab(ALLOY,X,Z,ww,dd,0,h,'chrome')
    LED(X,Z,ww*.88 if along else ww+.01,dd+.01 if along else dd*.88,h-.08,.06,'lamp_cyan' if S!='industry' else 'lamp_violet')
 box('navy',x,z,w+.06,d+.06,0,.16)
for door in b['doorframes']:
 along=door['axis']=='x';at=door['at'];c=door['center'];w=door['width']
 for sign in (-1,1):
    a=c+sign*(w/2+.04);x,z=(a,at) if along else (at,a)
    slab(ALLOY,x,z,.22 if along else .48,.48 if along else .22,0,2.4,'chrome')
    LED(x,z,.22 if along else .48,.48 if along else .22,2.4,.075)
 if along and abs(c)<.2:
    slab(ALLOY,c,at,w+.35,.58,2.40,.27,'chrome')
    LED(c,at,w*.76,.59,2.64,.045,'lamp_violet')
for idx,p in enumerate(b['props']):
 x,z=p['at'];k=p['kind'][3:];rotation=(x,z,math.radians(p.get('rotation',0))) if p.get('rotation',0) else None
 if k.startswith('neon_'):
    kind=k[5:]
    if kind=='mega':main_tower(x,z,10.6,9.4,17.0+(idx%4)*2.5,'facade_mega',idx,kind)
    elif kind=='spire':main_tower(x,z,9.0,9.2,22.0+(idx%3)*2.8,'facade_spire',idx,kind)
    elif kind=='hab':main_tower(x,z,9.0,8.0,12.3+(idx%4)*1.9,'facade_mega',idx,kind)
    elif kind=='arcade':arcade(x,z,10.0,8.0,8.7+(idx%3)*1.4,idx)
    elif kind=='factory':main_tower(x,z,10.4,8.4,10.0,'facade_factory',idx,kind)
    elif kind=='terminal':night_terminal(x,z)
    elif kind=='vendor':vendor(x,z,idx)
    elif kind=='panel':city_panel(x,z,idx)
    elif kind=='transformer':
      trim_box(x,z,2.55,2.01,0,.18);neon_facade(x,z,2.43,1.9,.18,1.6,'facade_factory');LED(x,z,2.2,.16,1.80,.06,'lamp_cyan')
    elif kind=='bin':crate(x,z,1.1,1.0,.85)
    else:raise RuntimeError(kind)
 elif k.startswith('city_'):
    kind=k[5:]
    if kind=='shop':city_building(x,z,6.2,4.4,3.7+(idx%2)*.7,'shop',idx)
    elif kind=='tower':city_building(x,z,5.8,5.8,6.3+(idx%4)*1.1,'tower',idx)
    elif kind=='arcade':city_building(x,z,7.8,4.6,4.3+(idx%2)*.70,'arcade',idx)
    elif kind=='hangar':city_building(x,z,8.2,6.1,4.3,'hangar',idx)
    elif kind=='factory':city_building(x,z,7.4,5.2,4.6,'factory',idx)
    elif kind=='cafe':city_building(x,z,5.8,4.2,3.3,'cafe',idx)
    elif kind=='dome':city_dome(x,z)
    elif kind=='transit':city_transit(x,z)
    elif kind=='billboard':
      slab('navy',x,z,2.32,1.1,0,.18,'chrome');slab(ALLOY,x,z,.22,.25,.18,2.6,'chrome')
      facade_sign(x,z,2.2,1.7,.91,'sign_trade' if S=='market' else 'sign_corp')
    elif kind=='lamp':
      cylinder('navy',x,z,.32,0,.17,10);cylinder('chrome',x,z,.11,.17,2.75,10,r_top=.075)
      slab('navy',x,z,.75,.37,2.92,.17,'chrome');LED(x,z,.65,.30,2.89,.035)
    elif kind=='car':city_vehicle(x,z,3.9,1.8)
    elif kind=='tram':city_vehicle(x,z,6.8,2.7,True)
    else:raise RuntimeError(kind)
 elif k=='ship':ship(x,z)
 elif k=='shuttle':
    hull=[(x-2.75,z),(x-1.75,z+1.32),(x+2.30,z+1.19),(x+2.75,z+.40),(x+2.75,z-.40),(x+2.30,z-1.19),(x-1.75,z-1.32)]
    prism('navy',hull,.18,.42,'chrome',.88);slab(ALLOY,x+.50,z,3.24,1.75,.60,.52,'chrome')
    slab('glass_dark',x-1.22,z,1.53,1.50,.63,.47,'glass');LED(x+2.15,z,.12,1.22,.45,.19,'lamp_violet')
    for dz in (-.95,.95):LED(x+.36,z+dz,1.55,.075,1.1,.045)
 elif k=='gantry':
    for dx in (-2.2,2.2):
      slab(ALLOY,x+dx,z,.78,1.90,0,.36,'chrome');slab(ALLOY,x+dx,z,.46,.78,.36,3.45,'chrome');LED(x+dx,z,.22,.80,1.0,2.5,'lamp_violet')
    slab(ALLOY,x,z,5.35,.64,3.75,.34,'chrome');LED(x,z,4.75,.65,4.08,.06)
    slab('navy',x+1.35,z,.78,.70,3.10,.55,'chrome')
 elif k=='checkpoint':console(x,z,2.76,1.58);slab('navy',x-1.34,z,.14,1.77,0,1.3,'chrome')
 elif k=='pod':
    slab(ALLOY,x,z,3.18,2.56,0,.32,'chrome');slab('navy',x,z,2.85,2.30,.32,1.42,'chrome');slab('glass_dark',x,z,2.64,2.09,1.74,.55,'glass')
    LED(x,z+.88,2.28,.08,2.27,.07,'lamp_violet')
    for dx in (-1.09,1.09):LED(x+dx,z+1.16,.08,.04,.42,1.19)
 elif k=='freight':
    slab('navy',x,z,3.32,1.92,0,.18,'chrome');crate(x-.80,z,1.40,1.63,.88,.18);crate(x+.85,z,1.42,1.63,.70,.18);crate(x-.8,z,1.14,1.24,.59,1.06)
 elif k=='box':crate(x,z)
 elif k=='bench':seat(x,z,'seat_purple' if idx%3==0 else 'seat_blue')
 elif k=='kiosk':
    slab(ALLOY,x,z,3.75,2.60,0,.14,'chrome')
    for dx in (-1.6,1.6):slab('chrome',x+dx,z-.65,.16,.16,.14,2.42,'chrome')
    slab('seat_purple' if idx%2 else 'seat_blue',x,z-.68,3.65,1.0,2.45,.16,'seat_purple' if idx%2 else 'seat_blue');LED(x,z-.15,3.30,.07,2.51,.075,'lamp_violet' if idx%2 else 'lamp_cyan')
    slab(ALLOY,x,z+.61,3.35,1.05,.14,.84,'chrome')
    for dx in (-1.05,-.25,.55,1.15):
      slab(TECH,x+dx,z+.55,.40,.42,.98,.38,'glass')
    for dx in (-1.11,0,1.11):crate(x+dx,z-.8,.70,.68,.56,.14)
 elif k=='shop':
    slab(ALLOY,x,z,4.9,3.28,0,.14,'chrome');slab('navy',x,z-1.46,4.66,.25,.14,2.58,'chrome')
    for dx in (-1.94,0,1.94):
      slab(ALLOY,x+dx,z-1.20,.54,.75,.14,2.27,'chrome');LED(x+dx,z-.81,.14,.035,.45,1.66)
    slab('seat_purple' if idx%2 else 'seat_blue',x,z-1.22,4.65,.46,2.69,.38,'glass');LED(x,z-.95,3.8,.05,2.80,.09,'lamp_violet')
    slab(ALLOY,x-.95,z+.70,2.68,1.10,.14,.76,'chrome');sloped_top(TECH,x-.95,z+.70,2.68,1.1,.90,.04,.19)
    for dz in (-.50,.55):slab(FREIGHT,x+1.7,z+dz,.66,.66,.14,.85,'glass')
 elif k=='cafe':
    slab('navy',x,z,3.4,2.8,0,.11,'chrome');cylinder('chrome',x,z,.17,.11,.63,10);cylinder('seat_blue',x,z,.83,.74,.13,16)
    for dx in (-1.24,1.24):
      cylinder('navy',x+dx,z,.17,.11,.42,10);cylinder('seat_purple',x+dx,z,.39,.53,.12,12)
    for dz in (-1.04,1.04):
      cylinder('navy',x,z+dz,.17,.11,.42,10);cylinder('seat_blue',x,z+dz,.39,.53,.12,12)
    for dx in (-.32,.31):cylinder('lamp_cyan',x+dx,z,.08,.87,.19,8,r_top=.062)
 elif k=='garden':planter(x,z)
 elif k=='holo':holo(x,z)
 elif k=='tower':
    # Architectural silhouette; low, cutaway-scaled towers around playable public square.
    h=6.25+(idx%3)*.9
    slab(ALLOY,x,z,4.76,3.95,0,.36,'chrome')
    slab('navy',x,z,4.35,3.51,.36,h-.95,'chrome')
    slab('glass_dark',x,z,3.58,2.91,h-.55,.67,'glass')
    for side in (-1,1):
      for y in (.69,1.54,2.39,3.24,4.09,4.94):
       if y<h-.60:
        for dx in (-1.49,-.51,.51,1.49):box('glass' if (idx+int(y*10))%3 else 'glass_dark',x+dx,z+side*1.77,.83,.035,y,.49)
        LED(x,z+side*1.78,4.1,.035,y+.52,.04)
      for dz in (-1.26,-.4,.4,1.26):box('glass',x+side*2.19,z+dz,.035,.60,.77,h-1.56)
      slab(ALLOY,x+side*2.12,z,.33,3.45,.36,h-.64,'chrome')
    slab('chrome',x,z,1.68,1.27,h+.12,.31,'glass')
    LED(x,z,1.38,1.10,h+.43,.065,'lamp_violet')
 elif k=='board':
    slab(ALLOY,x,z,4.30,2.72,0,.12,'chrome');slab('navy',x,z,3.70,1.12,.12,.56,'chrome');slab(TECH,x,z,4.18,1.28,.68,.17,'chrome')
    for dx in (-1.3,0,1.3):
      for dz in (-1.07,1.07):
       slab('seat_blue',x+dx,z+dz,.58,.51,.12,.53,'seat_blue')
       slab('seat_purple',x+dx,z+dz+(.23 if dz>0 else -.23),.58,.11,.64,.29,'seat_purple')
 elif k=='desk':console(x,z,2.55,1.45)
 elif k=='column':station_column(x,z)
 elif k=='reactor':
    cylinder('navy',x,z,2.25,0,.25,24,r_top=2.10);cylinder('chrome',x,z,1.86,.25,.20,24);cylinder('glass_dark',x,z,1.39,.45,1.82,24,r_top=1.30);cylinder('lamp_cyan',x,z,.88,2.27,.32,20,r_top=.70)
    for i in range(8):
      a=i*math.tau/8;X=x+1.65*math.cos(a);Z=z+1.65*math.sin(a)
      cylinder('navy',X,Z,.25,.45,2.15,10);cylinder('lamp_violet',X,Z,.19,2.6,.14,10)
    cylinder('chrome',x,z,1.88,2.64,.22,24,r_top=1.7);cylinder('lamp_cyan',x,z,1.35,2.86,.13,24)
 elif k=='pipe':
    slab('navy',x,z,3.95,1.35,0,.14,'chrome')
    for dz in (-.32,.32):
     slab('chrome',x,z+dz,3.75,.39,.18,.42,'chrome')
     for dx in (-1.25,0,1.25):slab('navy',x+dx,z+dz,.23,.55,.16,.50,'chrome')
     LED(x,z+dz,3.20,.09,.60,.05,'lamp_violet')
 elif k=='server':
    for dx in (-.82,0,.82):
      slab(ALLOY,x+dx,z,.73,1.36,0,1.72,TECH)
      for y in (.28,.62,.96,1.30):LED(x+dx,z+.685,.49,.033,y,.044)
 elif k=='tank':
    cylinder('navy',x,z,1.06,0,.23,20);cylinder('glass_dark',x,z,.80,.23,1.67,20);cylinder('chrome',x,z,.95,1.90,.19,20,r_top=.76);cylinder('lamp_cyan',x,z,.55,2.09,.10,20)
    for i in range(4):
     a=i*math.pi/2;X=x+.83*math.cos(a);Z=z+.83*math.sin(a);cylinder('chrome',X,Z,.13,.23,1.68,10)
 elif k=='workbench':
    slab(ALLOY,x,z,3.25,1.68,0,.74,'chrome');sloped_top(TECH,x,z,3.35,1.68,.74,.10,.19)
    for dx in (-1.18,1.18):crate(x+dx,z-.28,.51,.55,.31,.94)
 elif k=='sign':
    slab('navy',x,z,1.55,.80,0,.18,'chrome');slab(ALLOY,x,z,.28,.30,.18,1.85,'chrome');slab('navy',x,z,1.47,.21,1.50,.64,'chrome');box('glass',x,z+.12,1.25,.035,1.60,.43);LED(x,z+.14,.82,.025,1.81,.05)
 else:raise RuntimeError(k)
rotation=None
# Suspended transit walkways are visual geometry above the playable ground level; supports remain inside tower footprints.
for z,y in [(-22,8.7),(23,7.3)]:
 trim_box(0,z,17.4,1.65,y,.38,'steel_dark')
 for dz in (-.80,.80):
  box('glass_dark',0,z+dz,17.3,.10,y+.38,1.08);LED(0,z+dz,17.15,.07,y+1.44,.055,'lamp_cyan')
  for xx in range(-8,9,2):trim_box(xx,z+dz,.16,.14,y+.38,1.14,'steel')
 for xx in (-7.6,7.6):trim_box(xx,z,1.0,2.2,y-.42,.38,'steel')
 # small lower strut with visible accent at realistic suspension height.
 LED(0,z,16.8,.20,y-.035,.055,'lamp_violet')
# Decorative skyline beyond the playable boundary; silhouettes and depth, never additional collision or playable space.
# Only the northern background is extended, preserving the view of the actual district from its southern approach.
for j,(x,z,w,d,h) in enumerate([(-31,-38,7.4,8.0,25),(-19,-40,8.2,7.5,31),(-5,-44,7.0,7.6,28),(8,-39,9,8,23),(21,-42,8,7.7,33),(32,-36,7.2,7.6,22),(-27,-53,7.5,6,33),(-11,-54,7,6,37),(15,-53,7,6,32),(31,-52,7,6,27)]):
 trim_box(x,z,w,d,0,.18,'steel_dark')
 for q in range(3):
  ww=w*(1-.10*q);dd=d*(1-.09*q);y=.18+q*h/3
  neon_facade(x,z,ww,dd,y,h/3-.16,'facade_mega' if j%2 else 'facade_spire')
  trim_box(x,z,ww+.14,dd+.14,y+h/3-.16,.16,'steel_dark')
 trim_box(x,z,w*.55,d*.52,h+.18,.60,'steel_dark');cylinder('steel',x,z,.12,h+.78,1.3,8,r_top=.07)
# Slender rooftop exhaust fans, pipes and lit roof trim, without extra scene textures.
for pp in b['props']:
 kk=pp['kind']
 if kk not in ('nx_neon_mega','nx_neon_spire','nx_neon_hab','nx_neon_arcade','nx_neon_factory'):continue
 ix=b['props'].index(pp);x,z=pp['at']
 h=(17.0+(ix%4)*2.5 if kk=='nx_neon_mega' else 22.0+(ix%3)*2.8 if kk=='nx_neon_spire' else 12.3+(ix%4)*1.9 if kk=='nx_neon_hab' else 8.7+(ix%3)*1.4 if kk=='nx_neon_arcade' else 10.0)
 for dx in (-1.72,1.72):
  for dz in (-.82,.82):
   trim_box(x+dx,z+dz,.78,.70,h+.32,.19,'steel')
   cylinder('steel_dark',x+dx,z+dz,.29,h+.51,.055,10)
   for n in range(5):
    a=n*math.tau/5;X=x+dx+.19*math.cos(a);Z=z+dz+.19*math.sin(a)
    face('steel',[(x+dx,h+.575,z+dz),(X,h+.575,Z),(x+dx+.19*math.cos(a+.38),h+.575,z+dz+.19*math.sin(a+.38))],[(.5,.5),(0,0),(1,0)])
# Non-interactive hovering civilian shuttles provide vertical city depth, not combat units.
for x,z,y in [(-1,-8,9.3),(19,3,11.1),(-19,5,8.6)]:
 ring=[(x-2.15,z),(x-1.1,z+.85),(x+1.7,z+.76),(x+2.15,z+.27),(x+2.15,z-.27),(x+1.7,z-.76),(x-1.1,z-.85)]
 prism('steel',ring,y,.38,'roof',.88);slab('glass_dark',x-.55,z,1.6,1.0,y+.38,.31,'glass')
 for dz in (-.59,.59):slab('steel_dark',x+.66,z+dz,1.8,.28,y-.12,.28,'steel')
 for dz in (-.59,.59):LED(x+1.49,z+dz,.12,.20,y+.02,.15,'lamp_amber')
lights=[]
for l in b['lights']:
 x,z=l['at'];Y=3.7
 lights.append(dict(position=[x,Y,z],color=l['color'],energy=round(l['energy']*1.05,2),range=l['range'],kind='omni',rotation=[-90,0,0],angle=65,shadow=True,attenuation=1.1))
colors={'chrome':(.15,.20,.27),'navy':(.035,.055,.095),'cap':(.06,.09,.14),'steel':(.105,.16,.23),'steel_dark':(.035,.055,.09),'roof':(.055,.075,.11),'lamp_magenta':(.93,.16,.56),'lamp_amber':(.92,.42,.07),'ink':(.07,.12,.22),'glass':(.09,.22,.34),'glass_dark':(.035,.075,.15),'lamp_cyan':(.26,.83,1.0),'lamp_violet':(.68,.50,1.0),'seat_blue':(.21,.37,.58),'seat_purple':(.44,.33,.67),'soil':(.14,.24,.23),'leaf_dark':(.12,.38,.30),'leaf':(.23,.60,.45),'leaf_light':(.40,.77,.56)}
for name,(verts,faces,uvs) in batches.items():
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.78;bs.inputs['Specular IOR Level'].default_value=.17
 texpath=out/(name+'.png')
 if texpath.exists():
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(texpath),check_existing=True);tex.image.pack();nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    emission=out/(name+'_em.png')
    if emission.exists():
       em=nt.nodes.new('ShaderNodeTexImage');em.image=bpy.data.images.load(str(emission),check_existing=True);em.image.pack();nt.links.new(em.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1.40
 else:
    c=colors[name];bs.inputs['Base Color'].default_value=(*c,1);m.diffuse_color=(*c,1)
    if name.startswith('lamp_'):bs.inputs['Emission Color'].default_value=(*c,1);bs.inputs['Emission Strength'].default_value=1.2
 if name.startswith('leaf'):m.use_backface_culling=False
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();uv=mesh.uv_layers.new(name='UVMap')
 for poly,coords in zip(mesh.polygons,uvs):
    if len(poly.loop_indices)!=len(coords):raise RuntimeError('UV count mismatch '+name)
    for i,p in zip(poly.loop_indices,coords):uv.data[i].uv=p
 ob=bpy.data.objects.new(name,mesh);scene.collection.objects.link(ob);mesh.materials.append(m)
path=out/(b['slug']+'.glb');assert 'FINISHED' in bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_cameras=False,export_lights=False,export_yup=True,export_image_format='AUTO')
raw=path.read_bytes();ambient={'port':.55,'market':.59,'corp':.56,'industry':.49}[S]
lighting={'background_color':'#10182c','ambient_color':'#98b5e8','ambient_energy':.48,'sun_color':'#ccdef9','sun_energy':.12,'sun_rotation_degrees':[-43,-36,0],'shadow_enabled':True,'shadow_max_distance':60.0,'indoor':inner,'quality':'balanced','local_lights':lights}
m={'format':'virtual-tabletop','version':1,'name':b['name'],'bounds':[W/2,D/2],'spawn':b['spawn'],'boxes':[],'obstacles':b['obstacles'],'lighting':lighting,'glb':base64.b64encode(raw).decode()}
scene_path=out/(b['slug']+'.vscene');scene_path.write_text(json.dumps(m,ensure_ascii=False,separators=(',',':')))
print('NEXUS GLB PASS',scene_path,flush=True)
# CPU preview from exact reimported GLB, separate from actual Godot captures.
for ob in list(scene.objects):bpy.data.objects.remove(ob,do_unlink=True)
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(path))
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=10;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=2
scene.render.resolution_x=1000;scene.render.resolution_y=820;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.world=bpy.data.worlds.new('Nexus atmosphere');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.72,.80,.97,1);bg.inputs[1].default_value=.25
scene.view_settings.view_transform='Standard';scene.view_settings.exposure=-.3
if not inner:
 sun=bpy.data.lights.new('Nexus sun','SUN');sun.energy=.16;sun.color=(.78,.88,1);o=bpy.data.objects.new('Nexus sun',sun);scene.collection.objects.link(o);o.rotation_euler=(math.radians(27),math.radians(-36),math.radians(-20))
for i,l in enumerate(lights):
 data=bpy.data.lights.new('Fixture '+str(i),'AREA');data.shape='DISK';data.size=1.5;data.energy=65*l['energy'];data.color=tuple(int(l['color'][j:j+2],16)/255 for j in (1,3,5));o=bpy.data.objects.new(data.name,data);scene.collection.objects.link(o);x,y,z=l['position'];o.location=(x,-z,y)
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=200
span=max(W,D);fx,fz=(0,-5);views={}
for label,pos,target,scale in [('top',(0,0,span*2),(0,0,0),span*1.12),('iso',(span*.76,-span*1.19,span*1.56),(0,0,0),span*1.22),('opposite',(-span*.76,span*1.19,span*1.56),(0,0,0),span*1.22),('detail',(fx+14,-fz-17,15),(fx,-fz,5),30)]:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;f=out/('preview_'+label+'.png');scene.render.filepath=str(f);bpy.ops.render.render(write_still=True);views[label]=hashlib.sha256(f.read_bytes()).hexdigest()
(out/'render_provenance.json').write_text(json.dumps({'glb_sha256':hashlib.sha256(raw).hexdigest(),'views':views,'renderer':bpy.app.version_string,'note':'actual reimported GLB; CPU preview lighting approximate'},indent=2))
