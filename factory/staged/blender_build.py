"""Blender geometry and actual GLB previews. Run in Blender background mode."""
import bpy,sys,json,math,base64,hashlib,struct
from pathlib import Path
from collections import defaultdict
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]).resolve(); b=json.loads((out/'compiled.json').read_text()); inked=b.get('art') in ('inked','studio')
def art(new,old):return new if inked else old
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene; batches=defaultdict(lambda:[[],[],[]]); W,D=b['size'];refined=b.get('refined',False);rotation=None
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
# Low cutaway wall panels with shaped cap and painted stripe, no opaque roof.
face('floor',[(-W/2,0,-D/2),(-W/2,0,D/2),(W/2,0,D/2),(W/2,0,-D/2)],[(0,1),(0,0),(1,0),(1,1)])
for wall in b['segments']:
    x,z=wall['at'];w,d=wall['size'];along=w>d;L=max(w,d);n=max(1,math.ceil(L/1.50))
    for i in range(n):
        a=-L/2+(i+.5)*L/n;cx=x+a if along else x;cz=z if along else z+a
        outlined('wall',cx,cz,w/n if along else w,d if along else d/n,0,1.22,'cap',.035)
    box('ink',x,z,w+.04,d+.04,0,.095)
for door in b['doorframes']:
    along=door['axis']=='x';at=door['at'];c=door['center'];w=door['width']
    for sign in (-1,1):
        p=c+sign*(w/2+.02);x,z=(p,at) if along else (at,p)
        outlined('armor',x,z,.16 if along else .48,.48 if along else .16,0,1.36,'hazard',.028)
        box('lamp_green',x,z,.20 if along else .52,.52 if along else .20,1.36,.06)
# Furniture is built by role from the shared prop grammar; footprints match the blueprint.
for p in b['props']:
    x,z=p['at'];k=p['kind'];studio=p.get('variant')=='studio';rotation=(x,z,math.radians(p.get('rotation',0))) if p.get('rotation',0) else None
    def base(w,d,control=False):
        panel=art('console_panel' if control else 'bench_panel','cabinet');surface=art('console_top' if control else 'worktop','counter')
        if studio:
            panel='studio_console' if control else 'studio_bench';surface=panel
        if refined and k=='bench':
            # Twin pedestal drawers, open knee-space, slim back rail, physical handles.
            for dx in (-w*.32,w*.32):
                chamfered(panel,x+dx,z,w*.31,d*.84,.08,.70,'cap',.045)
                for H in (.30,.52,.72):box('ink',x+dx,z+d*.43,w*.16,.04,H,.032)
                for dz in (-d*.35,d*.35):box('cap',x+dx,z+dz,w*.25,.11,0,.09)
            box('cap',x,z-d*.40,w*.67,.09,.53,.25)
            chamfered('counter',x,z,w,d,.78,.13,surface,.055)
        elif refined and k=='console':
            chamfered(panel,x,z,w*.89,d*.88,.08,.68,'cap',.10)
            box('ink',x,z,w*.75,d*.79,.02,.08)
            sloped_top(surface,x,z,w,d,.79,.10,.18)
            for dx in (-w*.37,w*.37):box('cap',x+dx,z+d*.43,.11,.04,.19,.48)
        else:
            outlined(panel,x,z,w,d,.08,.74,'cap');box('counter' if studio else surface,x,z,w+.06,d+.06,.82,.09,surface if studio else None)
        # Chamfered-looking edging and toe-kick under the illustrated front panel.
        if not (refined and k=='bench'):box('ink',x,z,w-.06,d-.04,.025,.115)
        if inked and not (refined and k=='bench'):
            for zz in (z-d/2,z+d/2):box('cap',x,zz,w,.035,.77,.055)
    def monitor(dx=0,dz=0):
        cylinder('armor',x+dx,z+dz,.15,.91,.24,n=12)
        outlined('armor',x+dx,z+dz-.05,.68,.16,1.13,.46,'cap',.025)
        box('screen',x+dx,z+dz+.04,.60,.025,1.18,.35)
        if refined:
            box('ink',x+dx,z+dz-.17,.038,.12,.94,.15)
            box('ink',x+dx,z+dz-.25,.038,.17,.92,.025)
            box('lamp_green',x+dx+.24,z+dz+.057,.032,.03,1.19,.025)
    if k=='bench':
        base(3,1.25)
        for dx in (-.95,-.63,-.31):
            cylinder('armor',x+dx,z-.32,.10,.91,.26,n=10);cylinder('sample',x+dx,z-.32,.077,1.02,.19,n=10);cylinder('ink',x+dx,z-.32,.09,1.20,.05,n=10)
        monitor(.70,-.28);box('paper',x+.66,z+.26,.42,.27,.92,.014)
        for i in range(4):box('ink',x+.66,z+.17+i*.06,.32,.017,.938,.006)
    elif k=='microscope':
        base(2,1.3);cylinder('cap',x-.35,z,.28,.91,.095,n=12);cylinder('armor',x-.39,z,.095,1.0,.65,n=12)
        outlined('counter',x-.19,z,.50,.27,1.45,.18,'cap');cylinder('ink',x+.06,z,.065,1.40,.18,n=10);cylinder('sample',x+.06,z,.10,1.18,.15,n=12);monitor(.65,-.28)
    elif k=='sample_rack':
        base(1.8,1.0);outlined('armor',x,z,1.45,.70,.91,.09)
        for i in range(5):
            for j in (-1,1):
                X=x-.56+i*.28;Z=z+j*.18;cylinder('sample',X,Z,.085,1.0,.23,n=10);cylinder('cap',X,Z,.10,1.23,.055,n=10)
    elif k=='cabinet':
        outlined(art('bench_panel','cabinet'),x,z,1.25,1.5,0,1.6,'cap');box('hazard',x,z+.76,1.12,.025,1.34,.16)
    elif k=='locker':
        for dx in (-.37,.37):
            mat='studio_locker' if studio else art('locker_panel','armor')
            if refined:
                chamfered(mat,x+dx,z,.73,.85,.07,1.48,mat if studio else 'cap',.045);box('ink',x+dx,z,.68,.75,.01,.11)
                for H in (1.08,1.15,1.22):box('cap',x+dx,z+.428,.41,.028,H,.024)
                box('ink',x+dx+.20,z+.44,.10,.04,.71,.38);box('counter',x+dx+.20,z+.469,.045,.035,.76,.28)
            else:outlined(mat,x+dx,z,.73,.85,0,1.55,mat if studio else 'cap');box('cap',x+dx+.2,z+.43,.06,.04,.75,.38)
    elif k=='console':
        base(2.8,1.25,True);monitor(-.72,-.27);monitor(0,-.27);monitor(.72,-.27)
        for i in range(7):box('lamp_green' if i%3 else 'lamp_amber',x-.8+i*.24,z+.25,.10,.14,.915,.045)
    elif k=='decon':
        outlined('armor',x,z,2.3,2.0,0,.16,'grate');
        for j in range(11):box('ink',x,z-.86+j*.17,2.05,.035,.167,.018)
        for dx in (-1.11,1.11):
            for dz in (-.78,.78):outlined('wall',x+dx,z+dz,.17,.18,.16,1.62,'cap')
            box('armor',x+dx,z,.18,1.62,1.63,.13);box('lamp_green',x+dx,z,.19,1.35,1.76,.05)
        outlined('armor',x,z-.87,2.23,.19,1.65,.13,'hazard')
    elif k=='island':
        base(2.8,1.5);box('paper',x-.8,z+.05,.65,.42,.92,.015)
        for i in range(5):box('ink',x-.8,z-.10+i*.065,.55,.018,.94,.005)
        outlined('armor',x+.45,z-.22,.92,.57,.91,.22,'cap');box('screen',x+.45,z-.22,.80,.46,1.14,.025)
        for dx in (-.31,0,.31):cylinder('sample',x+.44+dx,z+.36,.085,.92,.27,n=12);cylinder('cap',x+.44+dx,z+.36,.10,1.19,.04,n=12)
    elif k=='archive':
        outlined(art('bench_panel','cabinet'),x,z,2.0,.9,0,1.4,'cap');box('paper',x,z+.46,1.5,.035,1.14,.16)
        for i in range(5):box('ink',x-.60+i*.3,z+.482,.15,.014,1.18,.025)
    elif k=='desk':
        # Open-legged observation desk, with a chair tucked inside the footprint.
        for dx in (-.90,.90):
            for dz in (-.45,.45):box('ink',x+dx,z+dz,.10,.10,0,.78)
        outlined('counter',x,z,2.2,1.35,.78,.13,art('worktop','counter'));monitor(-.55,-.35);box('paper',x+.46,z+.24,.55,.38,.92,.018)
        cylinder('armor',x+.4,z+.41,.22,0,.42,n=12);outlined('armor',x+.4,z+.41,.51,.43,.42,.12);outlined('armor',x+.4,z+.61,.51,.12,.54,.40)
    elif k=='rack':
        for dx in (-.54,.54):
            for dz in (-.54,.54):box('ink',x+dx,z+dz,.09,.09,0,1.72)
        for y in (.18,.85,1.52):
            outlined('armor',x,z,1.22,1.22,y,.09,'cap')
            for dx in (-.3,.3):outlined(art('bench_panel','cabinet'),x+dx,z,.42,.77,y+.1,.40,'hazard',.023)
    elif k=='cart':
        for dx in (-.42,.42):
            for dz in (-.26,.26):cylinder('ink',x+dx,z+dz,.10,0,.13,n=10);box('armor',x+dx,z+dz,.11,.11,.13,.68)
        outlined('counter',x,z,1.1,.8,.25,.07);outlined('counter',x,z,1.1,.8,.80,.08)
        for dx in (-.30,.0,.30):cylinder('sample',x+dx,z,.10,.88,.28,n=10);cylinder('cap',x+dx,z,.11,1.16,.04,n=10)
    elif k=='server':
        outlined(art('machine_panel','armor'),x,z,1.50,1.20,0,1.85,'cap',.045)
        box('screen',x,z+.61,1.24,.025,1.24,.48)
        for j in range(5):
            box('ink',x,z+.625,1.24,.035,.24+j*.17,.076);box('lamp_green',x+.48,z+.65,.09,.04,.25+j*.17,.045)
    elif k=='briefing':
        # Rounded conference table, chairs within the declared envelope, paper and map screen.
        for dx in (-1.18,1.18):box('cap',x+dx,z,.20,1.02,0,.76)
        outlined('counter',x,z,3.05,1.15,.76,.13,art('worktop','counter'),.045)
        box('paper',x-.66,z,.70,.42,.90,.018);box('paper',x+.61,z,.65,.39,.90,.018)
        for dx in (-1.0,0,1.0):
            for sign in (-1,1):
                zz=z+sign*.88;cylinder('ink',x+dx,zz,.12,0,.36,n=10);outlined('armor',x+dx,zz,.48,.35,.36,.12);box('cap',x+dx,zz+sign*.13,.48,.10,.48,.28)
    elif k=='generator':
        outlined(art('machine_panel','armor'),x,z,3.1,2.2,0,.30,'hazard',.04)
        outlined(art('machine_panel','armor'),x-.54,z,1.85,1.64,.30,1.05,'cap',.04)
        for dz in (-.63,.63):
            cylinder('armor',x+1.0,z+dz,.25,.30,1.28,n=12,r_top=.20);cylinder('lamp_amber',x+1.0,z+dz,.23,1.56,.05,n=12)
        cylinder('ink',x-.54,z,.50,1.35,.13,n=16);cylinder('containment_top' if inked else 'hazard',x-.54,z,.43,1.48,.08,n=16)
        for dx in (-.94,-.50,-.06):box('lamp_amber',x+dx,z+.85,.14,.08,.89,.13)
    elif k=='waiting_seat':
        for dx in (-.92,.92):
            for dz in (-.23,.23):box('cap',x+dx,z+dz,.085,.085,0,.42)
        for dx in (-.68,0,.68):
            chamfered('armor',x+dx,z,.62,.58,.42,.13,'cap',.07);chamfered('armor',x+dx,z-.26,.62,.17,.55,.40,'cap',.055)
        for dx in (-1.02,1.02):box('ink',x+dx,z,.07,.59,.50,.14)
    elif k=='chair':
        cylinder('ink',x,z,.22,0,.12,n=12)
        for dx,dz in [(-.26,-.24),(.26,-.24),(-.26,.24),(.26,.24)]:box('cap',x+dx,z+dz,.065,.065,.02,.36)
        chamfered('armor',x,z,.57,.52,.38,.13,'cap',.05);chamfered('armor',x,z-.25,.54,.12,.50,.43,'cap',.055)
    elif k=='sink':
        chamfered('cabinet',x,z,1.9,.87,.07,.75,'counter',.06)
        chamfered('counter',x,z,2.0,.95,.82,.12,'counter',.07)
        for dx in (-.49,.49):
            chamfered('cap',x+dx,z,.65,.57,.94,.035,'ink',.065)
            cylinder('counter',x+dx,z-.24,.045,.95,.31,n=10);box('counter',x+dx,z-.10,.075,.28,1.23,.06)
            cylinder('ink',x+dx,z,.06,.984,.015,n=12)
        box('paper',x+.79,z+.14,.22,.25,.945,.05)
    elif k=='shelf':
        for dx in (-1.03,1.03):
            for dz in (-.39,.39):box('cap',x+dx,z+dz,.085,.085,.04,1.65)
        for H in (.16,.80,1.49):
            chamfered('armor',x,z,2.20,.90,H,.075,'cap',.035)
            for dx in (-.69,0,.69):
                if (int((x+z)*10)+round(H*10)+int(dx*5))%3:
                    chamfered('cabinet',x+dx,z,.52,.60,H+.09,.36 if H<1 else .26,'paper',.035)
                    box('cap',x+dx,z+.31,.26,.018,H+.24,.055)
                else:
                    for X in (-.16,.16):cylinder('sample',x+dx+X,z,.13,H+.08,.24,n=10);cylinder('cap',x+dx+X,z,.14,H+.32,.04,n=10)
    elif k=='crate':
        chamfered('cabinet',x,z,1.25,.95,0,.58,'hazard',.05)
        for dx in (-.42,.42):box('armor',x+dx,z,.08,.95,.56,.075)
        box('paper',x,z+.48,.58,.022,.20,.18)
        box('ink',x,z+.495,.24,.018,.31,.035)
    elif k=='stretcher':
        for dx in (-.83,.83):
            for dz in (-.36,.36):cylinder('ink',x+dx,z+dz,.085,.015,.21,n=10);box('cap',x+dx,z+dz,.085,.085,.19,.50)
        chamfered('armor',x,z,2.15,.94,.65,.12,'cap',.065);chamfered('paper',x,z,1.99,.87,.77,.14,'counter',.09)
        chamfered('paper',x-.70,z,.44,.68,.91,.10,'paper',.08)
        for dz in (-.44,.44):box('cap',x+.24,z+dz,1.1,.065,.93,.12)
    elif k=='waste':
        cylinder('armor',x,z,.24,.02,.51,n=12,r_top=.25);cylinder('cap',x,z,.25,.53,.035,n=12);box('hazard',x,z+.245,.28,.021,.24,.12)
    elif k=='tool_rack':
        chamfered('armor',x,z,1.5,.7,.04,.73,'counter',.045)
        box('cap',x,z-.29,1.47,.13,.78,.9)
        for j in range(7):
            xx=x-.60+j*.20;box('ink',xx,z-.20,.045,.055,1.03,.30+(j%3)*.07)
            cylinder('hazard',xx,z-.15,.044,1.01,.08,n=8)
        for dx in (-.43,0,.43):box('counter',x+dx,z+.06,.25,.32,.79,.035)
    elif k=='rail':
        for dx in (-1.05,0,1.05):box('cap',x+dx,z,.16,.19,0,.87)
        box('hazard',x,z,2.40,.15,.70,.16)
        box('ink',x,z,2.40,.10,.40,.09)
    elif k=='containment':
        cylinder('armor',x,z,1.90,0,.22,n=12,top='hazard');cylinder('ink',x,z,1.54,.22,.10,n=16);cylinder('cap',x,z,1.30,.32,.20,n=16)
        for dx,dz in [(-1.22,-1.22),(1.22,-1.22),(-1.22,1.22),(1.22,1.22)]:
            cylinder('armor',x+dx,z+dz,.15,.22,1.8,n=10);cylinder('lamp_blue',x+dx,z+dz,.18,1.88,.12,n=10)
        cylinder('ink',x,z,.66,.52,.18,n=20);cylinder('sample',x,z,.5,.70,1.0,n=20,r_top=.43,top='sample');cylinder('cap',x,z,.52,1.70,.18,n=20)
        cylinder('lamp_blue',x,z,.34,1.88,.06,n=20);cylinder('armor',x,z,1.14,2.05,.16,n=16,r_top=.93,top=art('containment_top','hazard'))
        if refined:
            for a in (0,math.pi/2,math.pi,3*math.pi/2):
                dx,dz=1.2*math.cos(a),1.2*math.sin(a);box('cap',x+dx,z+dz,.26,.22,.30,.28);cylinder('ink',x+dx,z+dz,.095,.57,.20,n=8)
        for i in range(8):
            a=i*math.pi/4;cylinder('lamp_amber',x+1.7*math.cos(a),z+1.7*math.sin(a),.09,.23,.08,n=8)
rotation=None
# Hidden roof implied, emitters placed at the visible thin overhead fixtures; no poles.
lights=[]
for l in b['lights']:
    x,z=l['at'];box('counter' if refined else 'armor',x,z,.82 if refined else 1.15,.19 if refined else .25,2.55,.10 if refined else .12);box('lamp_blue' if l['color']=='#9acfff' else 'lamp_amber' if l['color']=='#e9b474' else 'lamp_white',x,z,.79 if refined else 1.04,.15 if refined else .19,2.51,.045)
    lights.append({'position':[x,2.49,z],'color':l['color'],'energy':l['energy'],'range':l['range'],'kind':'omni','rotation':[-90,0,0],'angle':65,'shadow':True,'attenuation':1.1})
materials={}
colors={'ink':(.025,.035,.042),'cap':(.16,.20,.21),'sample':(.14,.59,.50),'lamp_green':(.20,.90,.52),'lamp_blue':(.35,.68,1),'lamp_amber':(1,.57,.12),'lamp_white':(.8,.95,1),'paper':(.66,.57,.42),'grate':(.22,.28,.30)}
for name,(verts,faces,uvs) in batches.items():
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.96 if inked else .88;bs.inputs['Specular IOR Level'].default_value=.12 if inked else .5
    texpath=out/(name+'.png')
    if texpath.exists():
        tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(texpath),check_existing=True);tex.image.pack();nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    else:
        c=colors[name];bs.inputs['Base Color'].default_value=(*c,1);m.diffuse_color=(*c,1)
        if name.startswith('lamp_') or name=='sample':bs.inputs['Emission Color'].default_value=(*c,1);bs.inputs['Emission Strength'].default_value=.6 if name.startswith('lamp_') else .16
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();uv=mesh.uv_layers.new(name='UVMap')
    for poly,coords in zip(mesh.polygons,uvs):
        for idx,p in zip(poly.loop_indices,coords):uv.data[idx].uv=p
    ob=bpy.data.objects.new(name,mesh);scene.collection.objects.link(ob);mesh.materials.append(m)
# Export geometry prior to adding preview cameras/lights (runtime builds real lights from metadata).
path=out/(b['slug']+'.glb');assert 'FINISHED' in bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_cameras=False,export_lights=False,export_yup=True,export_image_format='AUTO')
raw=path.read_bytes();m={'format':'virtual-tabletop','version':1,'name':b['name'],'bounds':[W/2,D/2],'spawn':b['spawn'],'boxes':[],'obstacles':b['obstacles'],'lighting':{'background_color':'#11191f','ambient_color':'#c4d5d9','ambient_energy':.53 if refined else .65,'sun_energy':0,'indoor':True,'quality':'balanced','local_lights':lights},'glb':base64.b64encode(raw).decode()}
scene_path=out/(b['slug']+'.vscene');scene_path.write_text(json.dumps(m,ensure_ascii=False,separators=(',',':')))
# Round-trip actual exported GLB before rendering, to ensure preview is of delivered asset.
for ob in list(scene.objects):bpy.data.objects.remove(ob,do_unlink=True)
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(path))
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=20 if b.get('art')=='studio' else 32;scene.cycles.use_denoising=False
scene.render.resolution_x=1000;scene.render.resolution_y=850;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.threads_mode='FIXED';scene.render.threads=3
scene.world=bpy.data.worlds.new('Preview ambient');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.62,.75,.80,1);bg.inputs[1].default_value=.48
scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=-.2
for i,l in enumerate(lights):
    data=bpy.data.lights.new('Fixture '+str(i),'AREA');data.shape='DISK';data.size=1.1;data.energy=(67 if inked else 82)*l['energy'];hex=l['color'];data.color=tuple(int(hex[j:j+2],16)/255 for j in (1,3,5));ob=bpy.data.objects.new(data.name,data);scene.collection.objects.link(ob);x,y,z=l['position'];ob.location=V(x,y,z)
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=150
views={}
span=max(W,D);focus=next((p['at'] for p in b['props'] if p['kind']=='containment'),next((p['at'] for p in b['props'] if p['kind']=='briefing'),[0,0]));fx,fz=focus
shots=[('top',(0,0,span*2),(0,0,0),span*1.13),('iso',(span*.92,-span*1.29,span*1.42),(0,0,0),span*1.30),('opposite',(-span*.92,span*1.29,span*1.42),(0,0,0),span*1.30),('detail',(fx+9,-fz-9,19),(fx,-fz,0),14)]
for name,pos,target,scale in shots:
    cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
    target_file=out/('preview_'+name+'.png');scene.render.filepath=str(target_file);bpy.ops.render.render(write_still=True);views[name]=hashlib.sha256(target_file.read_bytes()).hexdigest()
(out/'render_provenance.json').write_text(json.dumps({'glb_sha256':hashlib.sha256(raw).hexdigest(),'views':views,'renderer':bpy.app.version_string,'note':'actual reimported GLB; approximate indoor preview lights, not Godot Android'},indent=2))
print('STAGED GLB AND PREVIEWS PASS',scene_path)
