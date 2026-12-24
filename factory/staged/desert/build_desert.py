"""Original sculptural desert outpost and citadel. Shared low-poly geometry grammar, Studio B atlases."""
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
STONE='studio_dune_sandstone';CARGO='studio_dune_cargo';MACHINE='studio_dune_machine'
def prism(mat,ring,y,h,top=None,rt=.89):
    cx=sum(x for x,z in ring)/len(ring);cz=sum(z for x,z in ring)/len(ring);upper=[(cx+(x-cx)*rt,cz+(z-cz)*rt) for x,z in ring]
    for i,(x,z) in enumerate(ring):
        X,Z=ring[(i+1)%len(ring)];u,v=upper[i];U,Vv=upper[(i+1)%len(ring)];face(mat,[(x,y,z),(X,y,Z),(U,y+h,Vv),(u,y+h,v)])
    face(top or mat,[(x,y+h,z) for x,z in upper],[(.5+(x-cx)/max(.1,max(abs(q-cx) for q,z in upper)*2),.5+(z-cz)/max(.1,max(abs(q-cz) for x,q in upper)*2)) for x,z in upper])
def rock(x,z,w,d):
    N=7;theta=rng.uniform(0,.8);ring=[];radii=[]
    for i in range(N):
        a=theta-i*2*math.pi/N;r=rng.uniform(.68,1.0);ring.append((x+math.cos(a)*w*.5*r,z+math.sin(a)*d*.5*r))
    mid=[(x+(X-x)*.76+rng.uniform(-.1,.1),rng.uniform(.36,.65),z+(Z-z)*.76+rng.uniform(-.08,.08)) for X,Z in ring];peak=(x+rng.uniform(-.32,.32),rng.uniform(.85,1.2),z+rng.uniform(-.24,.24))
    for i,(X,Z) in enumerate(ring):
        j=(i+1)%N;A,B=ring[j];m,n=mid[i],mid[j];mat=rng.choice(['rock','rock_dark','rock_light']);face(mat,[(X,0,Z),(A,0,B),n,m]);face(rng.choice(['rock','rock_light']),[m,n,peak],[(0,0),(1,0),(.5,1)])
def pillar(x,z,y=0,h=2.6,w=1.15,d=1.1):
    chamfered(STONE,x,z,w,d,y,.23,'stone_cap',.12);chamfered(STONE,x,z,w*.73,d*.73,y+.23,h-.46,STONE,.10);chamfered(STONE,x,z,w*.94,d*.94,y+h-.23,.23,'stone_cap',.12)
    for dz in (-d*.40,d*.40):box('bronze',x,z+dz,w*.63,.06,y+.36,.12);box('bronze',x,z+dz,w*.62,.05,y+h-.48,.07)
def medallion(x,z,r,y):
    cylinder('bronze',x,z,r,y,.05,n=16);cylinder('teal',x,z,r*.69,y+.05,.03,n=16);cylinder('lamp_teal',x,z,r*.29,y+.08,.015,n=12)
def shade_stall(x,z,variant=0):
    mat=['cloth_rust','cloth_teal','cloth_sand'][variant%3]
    for dx in (-1.75,1.75):
        for dz in (-1.25,1.25):chamfered('bronze',x+dx,z+dz,.13,.13,0,2.2,'stone_cap',.02)
    # Only rear half sheltered, front and counter visible for miniatures; broken edge of cloth.
    for i in range(8):
        a=x-1.82+i*.455;e=a+.455; y1=2.22+.22*math.sin(i*math.pi/8);y2=2.22+.22*math.sin((i+1)*math.pi/8)
        face(mat,[(a,y1,z-1.33),(a,2.02,z-.25),(e,2.02,z-.25),(e,y2,z-1.33)],[(i/8,1),(i/8,0),((i+1)/8,0),((i+1)/8,1)])
        face(mat,[(a,2.02,z-.25),(a,1.86+rng.uniform(-.05,.05),z-.21),(e,1.86+rng.uniform(-.05,.05),z-.21),(e,2.02,z-.25)],[(0,1),(0,0),(1,0),(1,1)])
    for dx in (-1.05,1.05):chamfered(CARGO,x+dx,z+.65,1.18,1.12,.08,.75,'stone_cap',.08)
    chamfered('bronze',x,z+.66,3.7,1.18,.79,.10,'stone_cap',.09)
    for i in range(5):
        xx=x-1.25+i*.61;cylinder('pot',xx,z+.47,.14,.89,.32,n=10,r_top=.17);cylinder('bronze',xx,z+.47,.15,1.20,.05,n=10)
    for dx in (-.9,.6):chamfered(CARGO,x+dx,z-.8,.84,.68,0,.57,CARGO,.06)
# Floor plane, irregularly painted wind trails / interior tessellation, no height terrain.
face('floor',[(-W/2,0,-D/2),(-W/2,0,D/2),(W/2,0,D/2),(W/2,0,-D/2)],[(0,1),(0,0),(1,0),(1,1)])
# Architectural segments differ by sector, with carved face motifs and stepped caps.
for wall in b['segments']:
    x,z=wall['at'];w,d=wall['size'];along=w>d;L=max(w,d);count=max(1,math.ceil(L/2.2));h=1.4 if inner else (2.05 if along and z< -11 else 1.50)
    for i in range(count):
        a=-L/2+(i+.5)*L/count;X=x+a if along else x;Z=z if along else z+a;ww=w/count if along else w;dd=d if along else d/count
        chamfered(STONE,X,Z,ww,dd,0,h,'stone_cap',.045);box('bronze',X,Z,ww+.04,dd+.04,h-.15,.075)
    box('stone_dark',x,z,w+.055,d+.055,0,.13)
for door in b['doorframes']:
    along=door['axis']=='x';at=door['at'];c=door['center'];w=door['width'];h=2.0 if inner else 3.05
    for sign in (-1,1):
        a=c+sign*(w/2+.04);x,z=(a,at) if along else (at,a)
        chamfered(STONE,x,z,.22 if along else .48,.48 if along else .22,0,h,'stone_cap',.08)
        box('lamp_teal',x,z,.21 if along else .50,.50 if along else .21,h,.065)
    if along and abs(c)<.2 and (not inner or at<0):
        # Stepped stone ceremonial lintel suspended over real open passage; no collision above play floor.
        for i,(length,y,t) in enumerate([(w+.48,h-.10,.36),(w+.16,h+.26,.26),(w-.5,h+.52,.23)]):chamfered(STONE,c,at,length,.71-i*.11,y,t,'stone_cap',.09)
        box('bronze',c,at,w+.50,.75,h-.14,.065)
# Semantically distinct clustered objects, not the prior SCP mesh set.
for idx,p in enumerate(b['props']):
    x,z=p['at'];k=p['kind'];rotation=(x,z,math.radians(p.get('rotation',0))) if p.get('rotation',0) else None
    if k=='dune_rock':rock(x,z,2.3,1.9)
    elif k=='dune_stall':shade_stall(x,z,idx)
    elif k=='dune_crate':
        chamfered(CARGO,x,z,1.50,1.2,0,.65,CARGO,.08)
        for dx in (-.48,.48):box('bronze',x+dx,z,.10,1.18,.64,.065)
    elif k=='dune_cargo':
        chamfered(CARGO,x,z,3.10,1.8,0,.37,CARGO,.09)
        for dx in (-.93,0,.93):chamfered(CARGO,x+dx,z,.84,1.51,.37,.72,CARGO,.065)
        for dz in (-.80,.80):box('bronze',x,z+dz,2.95,.08,.38,.16)
    elif k=='dune_bench':
        for dx in (-.92,.92):chamfered(STONE,x+dx,z,.36,.78,0,.44,'stone_cap',.08)
        chamfered(STONE,x,z,2.70,.93,.44,.18,'stone_cap',.11)
        for dx in (-.68,.67):chamfered('cloth_rust' if inner else 'cloth_sand',x+dx,z,.96,.72,.62,.11,'cloth_rust' if inner else 'cloth_sand',.08)
    elif k=='dune_rack':
        for dx in (-1.17,1.17):chamfered('bronze',x+dx,z,.15,.88,0,1.48,'stone_cap',.02)
        for y in (.22,.79,1.35):
            chamfered('bronze',x,z,2.60,1.0,y,.10,'stone_cap',.07)
            for dx in (-.80,0,.80):
                if (idx+round(y*10))%2:chamfered(CARGO,x+dx,z,.66,.70,y+.10,.40,CARGO,.045)
                else:cylinder('pot',x+dx,z,.23,y+.10,.39,n=12,r_top=.18);cylinder('bronze',x+dx,z,.20,y+.48,.055,n=12)
    elif k=='dune_console':
        chamfered(MACHINE,x,z,2.18,1.15,0,.72,'stone_cap',.13);sloped_top(MACHINE,x,z,2.40,1.30,.70,.10,.26)
        for dx in (-.73,-.36,0,.36,.73):cylinder('lamp_teal' if dx else 'bronze',x+dx,z+.33,.08,.86,.055,n=12)
        chamfered('bronze',x,z-.32,1.65,.18,.96,.37,'stone_cap',.05);box('teal',x,z-.215,1.43,.035,1.01,.25)
    elif k=='dune_water':
        chamfered(STONE,x,z,3.2,2.5,0,.24,'stone_cap',.13);cylinder('bronze',x,z,1.02,.24,.24,n=16,r_top=.93);cylinder('teal',x,z,.87,.48,1.05,n=20,r_top=.76);cylinder('bronze',x,z,.90,1.53,.25,n=16,r_top=.63);cylinder('lamp_teal',x,z,.45,1.78,.10,n=16)
        for dx in (-1.19,1.19):cylinder('machine_shell',x+dx,z,.20,.24,1.2,n=10);box('bronze',x+dx*.77,z,.62,.14,1.31,.12)
    elif k=='dune_skiff':
        # Original civilian transport; angular aerodynamic silhouette, no weaponry.
        ring=[(x-2.9,z),(x-2.3,z+1.2),(x+1.65,z+1.45),(x+3.1,z+.53),(x+3.1,z-.53),(x+1.65,z-1.45),(x-2.3,z-1.2)]
        prism('bronze',ring,.18,.50,'stone_cap',.87);prism('machine_shell',[(x-2.1,z),(x-1.4,z+1.0),(x+1.7,z+1.05),(x+2.65,z),(x+1.7,z-1.05),(x-1.4,z-1.0)],.68,.43,'bronze',.82)
        chamfered('teal',x-1.1,z,1.5,1.03,1.1,.30,'lamp_teal',.15)
        for dz in (-.91,.91):chamfered('bronze',x+.82,z+dz,2.55,.52,.12,.23,'stone_cap',.10);box('lamp_teal',x+2.05,z+dz,.10,.28,.21,.13)
        for dx in (.45,1.35):chamfered(CARGO,x+dx,z,.74,.76,1.11,.37,CARGO,.05)
    elif k=='dune_pillar':pillar(x,z,h=2.3 if inner else 2.85)
    elif k=='dune_statue':
        chamfered(STONE,x,z,1.65,1.65,0,.23,'stone_cap',.12);cylinder('bronze',x,z,.57,.23,.15,n=8)
        prism('stone_ochre',[(x-.51,z-.38),(x-.51,z+.38),(x+.51,z+.38),(x+.51,z-.38)],.38,1.13,'stone_cap',.52);cylinder('bronze',x,z,.31,1.51,.18,n=8);cylinder('teal',x,z,.22,1.69,.44,n=8,r_top=.08);medallion(x,z,.38,2.13)
    elif k=='dune_relic':
        chamfered(STONE,x,z,2.1,1.8,0,.30,'stone_cap',.15);cylinder('bronze',x,z,.68,.30,.15,n=12);cylinder('machine_shell',x,z,.61,.45,.73,n=8,r_top=.42);cylinder('lamp_teal',x,z,.34,1.18,.13,n=12)
    elif k=='dune_wind':
        chamfered(STONE,x,z,2.45,2.45,0,.23,'stone_cap',.12);cylinder('machine_shell',x,z,.40,.23,2.0,n=12,r_top=.31);cylinder('bronze',x,z,.40,2.23,.15,n=12)
        for i in range(3):
            a=i*2*math.pi/3;U=x+math.cos(a)*.8;Vv=z+math.sin(a)*.8;X=x+math.cos(a+.25)*.24;Z=z+math.sin(a+.25)*.24;face('cloth_sand',[(X,2.25,Z),(U,2.08,Vv),(x+math.cos(a+.33)*.8,2.65,z+math.sin(a+.33)*.8),(X,2.65,Z)])
    elif k=='dune_basin':
        # Decagonal ceremonial basin, actual teal water inside a stone ring; red/teal etched design.
        cylinder(STONE,x,z,1.98,0,.18,n=16);cylinder('bronze',x,z,1.68,.18,.15,n=20);cylinder('teal',x,z,1.50,.33,.02,n=32);cylinder('water',x,z,1.45,.35,.022,n=48,top='water')
        for i in range(16):
            a=i*math.pi/8;X=x+1.69*math.cos(a);Z=z+1.69*math.sin(a);cylinder('stone_cap',X,Z,.13,.25,.18,n=8)
        for i in range(4):
            a=i*math.pi/2;X=x+1.75*math.cos(a);Z=z+1.75*math.sin(a);cylinder('bronze',X,Z,.19,.24,.43,n=12);cylinder('lamp_teal',X,Z,.13,.67,.075,n=12)
    elif k=='dune_throne':
        chamfered(STONE,x,z,3.4,2.4,0,.20,'stone_cap',.16);chamfered('bronze',x,z,2.3,1.75,.20,.18,'stone_cap',.11);chamfered(STONE,x,z,1.7,1.13,.38,.58,STONE,.16);chamfered('cloth_rust',x,z+.10,1.44,.76,.96,.15,'cloth_rust',.06)
        chamfered(STONE,x,z-.52,1.7,.27,.78,1.32,STONE,.09)
        for dx in (-.83,.83):chamfered('bronze',x+dx,z,.27,.96,.88,.36,'stone_cap',.05)
rotation=None
# Visible fixtures intentionally thin and placed on implied wall/ceiling rather than large poles.
lights=[]
for l in b['lights']:
    x,z=l['at'];Y=2.7 if inner else 2.9
    if inner:chamfered('bronze',x,z,.38,.38,Y,.15,'stone_cap',.05);box('lamp_teal' if l['color']=='#8fe3d9' else 'lamp_amber',x,z,.27,.27,Y-.045,.05)
    lights.append({'position':[x,Y-.06,z],'color':l['color'],'energy':round(l['energy']*(.62 if not inner else .83),2),'range':l['range'],'kind':'omni','rotation':[-90,0,0],'angle':65,'shadow':True,'attenuation':1.1})
# Solid non-photoreal pigments complement the face-specific artist atlases.
colors={'stone_cap':(.62,.42,.23),'stone_dark':(.23,.15,.095),'bronze':(.24,.17,.087),'teal':(.10,.40,.35),'lamp_teal':(.24,.74,.59),'lamp_amber':(.94,.53,.18),'pot':(.48,.24,.106),'water':(.08,.36,.30),'rock':(.48,.30,.155),'rock_dark':(.35,.23,.13),'rock_light':(.61,.40,.21),'cap':(.29,.19,.115),'machine_shell':(.21,.25,.20),'stone_ochre':(.58,.39,.21)}
for name,(verts,faces,uvs) in batches.items():
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.94;bs.inputs['Specular IOR Level'].default_value=.13
    texpath=out/(name+'.png')
    if texpath.exists():
        tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(texpath),check_existing=True);tex.image.pack();nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    else:
        c=colors[name];bs.inputs['Base Color'].default_value=(*c,1);m.diffuse_color=(*c,1)
        if name.startswith('lamp_'):bs.inputs['Emission Color'].default_value=(*c,1);bs.inputs['Emission Strength'].default_value=.48
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();uv=mesh.uv_layers.new(name='UVMap')
    for poly,coords in zip(mesh.polygons,uvs):
        if len(poly.loop_indices)!=len(coords):raise RuntimeError('UV count mismatch '+name)
        for i,p in zip(poly.loop_indices,coords):uv.data[i].uv=p
    ob=bpy.data.objects.new(name,mesh);scene.collection.objects.link(ob);mesh.materials.append(m)
path=out/(b['slug']+'.glb');assert 'FINISHED' in bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_cameras=False,export_lights=False,export_yup=True,export_image_format='AUTO')
raw=path.read_bytes();lighting={'background_color':'#1b1a19' if inner else '#8d7758','ambient_color':'#d6c9ad' if inner else '#d6c3a2','ambient_energy':.60 if inner else .42,'sun_color':'#f4e5ce','sun_energy':0 if inner else .55,'sun_rotation_degrees':[-43,-36,0],'shadow_enabled':True,'shadow_max_distance':50.0,'indoor':inner,'quality':'balanced','local_lights':lights}
m={'format':'virtual-tabletop','version':1,'name':b['name'],'bounds':[W/2,D/2],'spawn':b['spawn'],'boxes':[],'obstacles':b['obstacles'],'lighting':lighting,'glb':base64.b64encode(raw).decode()}
scene_path=out/(b['slug']+'.vscene');scene_path.write_text(json.dumps(m,ensure_ascii=False,separators=(',',':')))
# Actual rendered GLB with approximate lights; actual Godot images are independently captured later.
for ob in list(scene.objects):bpy.data.objects.remove(ob,do_unlink=True)
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(path))
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=4
scene.render.resolution_x=1100;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.world=bpy.data.worlds.new('Desert atmosphere');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.87,.76,.53,1) if not inner else (.65,.53,.31,1);bg.inputs[1].default_value=.55 if not inner else .42
scene.view_settings.view_transform='Standard';scene.view_settings.exposure=-.2
if not inner:
    sun=bpy.data.lights.new('Desert sun','SUN');sun.energy=.62;sun.color=(1,.89,.72);o=bpy.data.objects.new('Desert sun',sun);scene.collection.objects.link(o);o.rotation_euler=(math.radians(27),math.radians(-36),math.radians(-20))
for i,l in enumerate(lights):
    data=bpy.data.lights.new('Fixture '+str(i),'AREA');data.shape='DISK';data.size=1.1;data.energy=70*l['energy'];data.color=tuple(int(l['color'][j:j+2],16)/255 for j in (1,3,5));o=bpy.data.objects.new(data.name,data);scene.collection.objects.link(o);x,y,z=l['position'];o.location=(x,-z,y)
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=200
span=max(W,D);fx,fz=(0,-1.7) if inner else (-11,-5);views={}
for label,pos,target,scale in [('top',(0,0,span*2),(0,0,0),span*1.12),('iso',(span*.76,-span*1.19,span*1.56),(0,0,0),span*1.22),('opposite',(-span*.76,span*1.19,span*1.56),(0,0,0),span*1.22),('detail',(fx+11,-fz-12,21),(fx,-fz,0),19)]:
    cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;f=out/('preview_'+label+'.png');scene.render.filepath=str(f);bpy.ops.render.render(write_still=True);views[label]=hashlib.sha256(f.read_bytes()).hexdigest()
(out/'render_provenance.json').write_text(json.dumps({'glb_sha256':hashlib.sha256(raw).hexdigest(),'views':views,'renderer':bpy.app.version_string,'note':'actual reimported GLB; CPU preview lighting approximate'},indent=2));print('DESERT GLB PASS',scene_path)
