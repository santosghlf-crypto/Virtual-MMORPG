"""Original desert-futurist assets drawn from the same physical footprints as navigation."""
import random
rng=random.Random(b['seed'])
def stone(name,base,scale=5.5):
 m=mat(name,base,.84,bump=.36);n=m.node_tree;bs=n.nodes.get('Principled BSDF')
 tc=n.nodes.new('ShaderNodeTexCoord');tex=n.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=5;tex.inputs['Roughness'].default_value=.74;n.links.new(tc.outputs['Object'],tex.inputs['Vector'])
 ramp=n.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.25;ramp.color_ramp.elements[0].color=tuple(v*.52 for v in base)+(1,);ramp.color_ramp.elements[1].position=.74;ramp.color_ramp.elements[1].color=tuple(min(1,v*1.32) for v in base)+(1,);n.links.new(tex.outputs['Fac'],ramp.inputs[0]);n.links.new(ramp.outputs[0],bs.inputs['Base Color']);return m
for n,c in [('sand',(.53,.31,.14)),('sandstone',(.47,.32,.20)),('stone_light',(.66,.48,.29)),('stone_dark',(.24,.14,.075)),('paver',(.39,.29,.19)),('dusty_red',(.39,.13,.065))]:stone(n,c)
# Sand has broad wind-shaped pigment variation as well as grain.
sand=materials['sand'];nt=sand.node_tree;bs=nt.nodes.get('Principled BSDF');tc=nt.nodes.new('ShaderNodeTexCoord');scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(.30,1.8,.70);nt.links.new(tc.outputs['Object'],scale.inputs[0]);no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=.42;no.inputs['Detail'].default_value=4;no.inputs['Roughness'].default_value=.68;nt.links.new(scale.outputs['Vector'],no.inputs['Vector']);rr=nt.nodes.new('ShaderNodeValToRGB');rr.color_ramp.elements[0].position=.24;rr.color_ramp.elements[0].color=(.32,.17,.065,1);rr.color_ramp.elements[1].position=.78;rr.color_ramp.elements[1].color=(.66,.40,.17,1);nt.links.new(no.outputs['Fac'],rr.inputs[0]);nt.links.new(rr.outputs[0],bs.inputs['Base Color'])
# Warm carved paving laid in staggered stone courses.
pav=materials['paver'];nt=pav.node_tree;bs=nt.nodes.get('Principled BSDF');coord=nt.nodes.new('ShaderNodeTexCoord');brick=nt.nodes.new('ShaderNodeTexBrick');brick.inputs['Scale'].default_value=1.38;brick.inputs['Brick Width'].default_value=.62;brick.inputs['Row Height'].default_value=.39;brick.inputs['Mortar Size'].default_value=.012;brick.inputs['Mortar Smooth'].default_value=.015;brick.inputs['Color1'].default_value=(.42,.32,.22,1);brick.inputs['Color2'].default_value=(.53,.41,.28,1);brick.inputs['Mortar'].default_value=(.28,.20,.13,1);nt.links.new(coord.outputs['Object'],brick.inputs['Vector']);nt.links.new(brick.outputs['Color'],bs.inputs['Base Color'])
mat('bronze',(.26,.13,.05),.48,.65,bump=.12);mat('cloth_rust',(.40,.12,.05),.93,bump=.14);mat('cloth_ochre',(.70,.37,.12),.93,bump=.13);mat('cloth_cream',(.74,.57,.35),.95,bump=.13);mat('deep_shadow',(.026,.021,.018),.94);mat('glass_teal',(.063,.19,.18),.24,.5);mat('copper_light',(.58,.29,.095),.48,.60);mat('water_lamp',(.1,.52,.55),.3,0,em=2.4)
def mesh(name,verts,faces,m,bev=0):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);scene.collection.objects.link(o);me.materials.append(materials[m]);tag(o)
 if bev:
  mod=o.modifiers.new('Worn edges','BEVEL');mod.width=bev;mod.segments=2
  mod=o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def taper(x,y,z,w,d,ww,dd,h,m,bev=.06):
 v=[(x+a*w/2,y+c*d/2,z) for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]]+[(x+a*ww/2,y+c*dd/2,z+h) for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 return mesh('battered masonry',v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,bev)
def ellipsoid(x,y,z,w,d,h,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=(x,y,z));o=bpy.context.object;o.scale=(w/2,d/2,h/2);o.data.materials.append(materials[m]);tag(o)
 for f in o.data.polygons:f.use_smooth=True
 return o
def grille(x,y,z,w,h):
 box(x,y,z,w,.04,h,'deep_shadow',.01)
 for j in range(5):box(x-w*.39+j*w*.195,y+.025,z+.04,.025,.06,h-.08,'bronze',.005)
def roof_vent(x,y,z,w,d):
 box(x,y,z,w,d,.19,'stone_dark',.035);box(x,y,z+.19,w*.85,d*.80,.18,'bronze',.045)
 for i in range(4):box(x-w*.29+i*w*.19,y,z+.37,w*.095,d*.65,.04,'deep_shadow',.005)
def fabric(x,y,z,w,d,m):
 # A tightly stretched shade canopy with slack between ribs.
 verts=[]
 for j in range(7):
  yy=y-d/2+d*j/6;zz=z+.23*math.cos((j/6-.5)*math.pi)-.06*math.cos(j*math.pi)
  verts.extend([(x-w/2,yy,zz),(x+w/2,yy,zz)])
 o=mesh('weathered shade cloth',verts,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(6)],m)
 mod=o.modifiers.new('Cloth thickness','SOLIDIFY');mod.thickness=.025
 for dx in [-w*.47,w*.47]:
  for dy in [-d*.47,d*.47]:cylinder(x+dx,y+dy,0,.045,z+.02,'bronze',12)
def urn(x,y,z,r,h,m):
 cylinder(x,y,z,r*.66,h*.13,'stone_dark',12);ellipsoid(x,y,z+h*.48,r*2,r*2,h*.88,m);cylinder(x,y,z+h*.80,r*.55,h*.18,'bronze',20);cylinder(x,y,z+h*.98,r*.52,.03,'deep_shadow',20)
def desert_floor():
 global current
 current='floor';box(0,0,-.35,W*2.0,D*2.0,.35,'sand',0)
 # Paved ceremonial spine and east-west traffic artery, with geometric stone inlays.
 sx,sy=W/48,D/36
 # Low sculpted wind deposits only outside navigable map; no enclosing wall.
 current='outer_dunes'
 for i,(cx,cy,lx,ly,h) in enumerate([(-25,-13,5.4,11,1.15),(24.8,10,5.6,12,1.0),(-5,19.7,13,4.2,.9),(10,-19.9,14,4.4,1.15)]):
  cx*=sx;cy*=sy;lx*=sx;ly*=sy
  verts=[];faces=[];n=20
  for j in range(n+1):
   for k in range(n+1):
    u=(k/n-.5)*2;v=(j/n-.5)*2;xx=cx+u*lx/2;yy=cy+v*ly/2
    edge=max(0,min(1,(abs(xx)-W/2)*2 if abs(xx)>W/2 else (abs(yy)-D/2)*2))
    z=h*max(0,1-u*u)**2*max(0,1-v*v)**2*edge*(.78+.22*math.sin(u*3+v))
    verts.append((xx,yy,z-.018))
  for j in range(n):
   for k in range(n):
    a=j*(n+1)+k;faces.append((a,a+1,a+n+2,a+n+1))
  ob=mesh('wind-cut sand drift',verts,faces,'sand')
  for f in ob.data.polygons:f.use_smooth=True
 current='floor_markings'
 for i,(x,y,w,d) in enumerate([(0,0,7.3*sx,D),(0,0,W,3.3*sy),(11* sx,0,19*sx,11*sy),(-15*sx,9.6*sy,16*sx,2.1*sy),(0,-13.8*sy,11*sx,7*sy)]):
  box(x,y,.001+i*.003,w,d,.002,'paver',0)
 for side in [-1,1]:
  x=side*3.45*sx
  box(x,0,.012,.16*sx,D,.009,'stone_light',0)
  for i in range(-8,9):
   y=i*2*sy
   box(x,y,.023,.34*sx,.12*sy,.006,'bronze',0)
  box(0,side*1.53*sy,.012,W,.10*sy,.008,'stone_light',0)
 # Circular plaza motif and compass-like design, no collision.
 for rad,thick in [(3.4,.065),(3.05,.08),(2.1,.04)]:
  pts=[(rad*math.cos(a*math.tau/96),rad*math.sin(a*math.tau/96),.028) for a in range(97)];tube(pts,thick*.32,'stone_light')
 for side in [-1,1]:
  for j in range(5):
   box(side*(.83+j*.43),0,.032,.07,.70,.007,'bronze',0)
 # Fine roadway expansion joints and faded patterns.
 for i in range(-7,8):
  y=i*2.2
  for x in [-2.4,2.4]:box(x,y,.015,1.7,.025,.005,'stone_dark',0)
 # Desert street drainage grates at curb.
 for x,y in [(-4,3),(4,-3),(-4,11),(4,-11),(-11,1.8),(11,-1.8)]:
  box(x*sx,y*sy,.012,.72,.38,.015,'bronze',0)
  for k in range(5):box(x*sx-.26+k*.13,y*sy,.029,.04,.29,.004,'deep_shadow',0)
def desert_asset(p):
 global current
 current=p['id'];x,y=p['at'];w,d=p['size'];H=p['height'];k=p['kind']
 if k in ('desert_house','desert_palace','desert_tower'):
  major=k!='desert_house';low=H*.65 if major else H*.80
  box(x,y,0,w,d,.16,'stone_dark',.04)
  taper(x,y,.16,w*.96,d*.96,w*.82,d*.84,low-.16,'sandstone')
  box(x,y,low,w*.86,d*.87,.18,'stone_light',.035)
  taper(x,y,low+.18,w*.80,d*.79,w*.65,d*.65,H-low-.18,'stone_light')
  box(x,y,H,w*.68,d*.67,.13,'stone_dark',.035)
  # Slotted monumental facade: structural ribs with shaded apertures on front and flank.
  n=5 if major else (4 if w>8 else 3)
  for j in range(n):
   xx=x-w*.35+w*.70*j/(n-1);taper(xx,y+d*.406,.16,w*.055,d*.14,w*.043,d*.076,low*.90,'stone_light',.025)
  for j in range(n-1):
   xx=x-w*.35+w*.70*(j+.5)/(n-1);grille(xx,y+d*.452,low*.30,w*.086,low*.29)
   box(xx,y+d*.455,low*.27,w*.105,.11,.08,'stone_light',.01)
   if major:box(xx,y+d*.394,low*.85,w*.08,.05,.14,'water_lamp',.012)
  for j in range(3):
   yy=y-d*.28+j*d*.28;taper(x+w*.412,yy,.18,w*.13,d*.065,w*.08,d*.04,low*.86,'stone_light',.025)
  # Recessed dark portal, stepped plinth, bold bronze door frame.
  yy=y+d*.443;doorw=min(w*.23,1.85);dh=min(low*.55,2.35)
  box(x,yy,.12,doorw,.10,dh,'deep_shadow',.02);box(x,yy+.05,.16,doorw*.88,.045,dh*.90,'bronze',.027)
  box(x,yy+.085,.30,.055,.018,dh*.75,'water_lamp',.008)
  for j in range(3):box(x,y+d*.468-j*d*.024,.035+j*.075,doorw*(1.38-j*.12),d*.055,.075,'stone_light',.012)
  # Roof: ventilation, collectors, terraces and carved raised parapets.
  for side in [-1,1]:
   box(x+side*w*.306,y,H+.13,.11,d*.62,.22,'stone_light',.015)
   box(x,y+side*d*.298,H+.13,w*.62,.11,.22,'stone_light',.015)
  for j in range(3):roof_vent(x-w*.22+j*w*.22,y-d*.19,H+.13,w*.12,d*.16)
  if k=='desert_palace':
   taper(x,y-d*.04,H+.13,w*.32,d*.31,w*.18,d*.20,H*.27,'stone_dark')
   box(x,y-d*.04,H*1.27+.13,w*.19,d*.21,.14,'bronze')
   for side in [-1,1]:
    taper(x+side*w*.23,y+d*.04,H+.13,w*.10,d*.22,w*.055,d*.13,H*.30,'stone_light')
    box(x+side*w*.23,y+d*.04,H*1.30+.13,w*.052,d*.12,.13,'water_lamp')
  elif k=='desert_tower':
   # Wind-extraction fins with a distinctly sculptural silhouette.
   for side in [-1,1]:
    taper(x+side*w*.18,y-d*.03,H+.13,w*.11,d*.33,w*.045,d*.20,H*.27,'stone_dark')
    box(x+side*w*.18,y-d*.03,H*1.27+.13,w*.044,d*.18,.10,'bronze')
   taper(x,y,H+.13,w*.28,d*.28,w*.14,d*.14,H*.39,'sandstone')
   cylinder(x,y,H*1.39+.13,w*.048,.22,'bronze',32)
   cylinder(x,y,H*1.39+.35,.035,H*.19,'bronze',12)
  else:
   for side in [-1,1]:urn(x+side*w*.20,y+d*.16,H+.13,min(w,d)*.055,.50,'stone_dark')
   if p['id'] in ('old_quarter','residence'):
    for side in [-1,1]:
     xx=x+side*w*.15;cylinder(xx,y+d*.076,H+.13,min(w,d)*.145,.23,'stone_dark',24)
     ellipsoid(xx,y+d*.076,H+.35,min(w,d)*.27,min(w,d)*.27,min(w,d)*.25,'stone_light')
   elif p['id']=='guild':
    for j in range(3):
     xx=x-w*.18+j*w*.18;box(xx,y+d*.095,H+.13,w*.16,d*.22,.13,'bronze')
     box(xx,y+d*.095,H+.26,w*.14,d*.20,.05,'glass_teal',.015)
   elif p['id']=='customs':
    box(x,y+d*.04,H+.13,w*.40,d*.23,.33,'stone_dark')
    taper(x,y+d*.04,H+.46,w*.40,d*.23,w*.24,d*.16,.46,'stone_light')
   else:
    for j in range(4):roof_vent(x-w*.23+j*w*.15,y+d*.10,H+.13,w*.12,d*.15)
   # Side-mounted shutters, parapet corner blocks and downpipe stay within footprint.
   for j in range(3):
    yy=y-d*.25+j*d*.25;box(x+w*.47,yy,low*.34,.055,d*.14,.52,'deep_shadow',.018)
    for t in range(3):box(x+w*.478,yy-d*.055+t*d*.055,low*.36,.025,.035,.42,'bronze',.003)
   for a in [-1,1]:
    for c in [-1,1]:box(x+a*w*.30,y+c*d*.29,H+.13,.28,.28,.38,'stone_light',.035)
   tube([(x-w*.42,y+d*.22,low*.82),(x-w*.46,y+d*.22,low*.82),(x-w*.46,y+d*.22,.25)],.055,'bronze')
 elif k=='desert_cistern':
  box(x,y,0,w,d,.18,'stone_dark')
  taper(x,y,.18,w*.93,d*.93,w*.82,d*.82,H*.34,'sandstone')
  for idx in [-1,1]:
   xx=x+idx*w*.22;cylinder(xx,y,H*.34,.20*d,H*.37,'bronze',32);ellipsoid(xx,y,H*.72,.46*d,.46*d,H*.45,'stone_light');cylinder(xx,y,H*.94,.055*d,.18,'water_lamp',24)
   for j in range(8):
    ang=j*math.tau/8;cylinder(xx+math.cos(ang)*d*.204,y+math.sin(ang)*d*.204,H*.35,.055,H*.39,'stone_dark',12)
  box(x,y+d*.43,.22,w*.43,.24,H*.38,'stone_light')
  for j in range(4):box(x-w*.15+j*w*.10,y+d*.47,.39,w*.046,.025,.65,'glass_teal')
  tube([(x-w*.35,y-d*.35,.4),(x-w*.35,y-d*.35,H*.45),(x+w*.35,y-d*.35,H*.45),(x+w*.35,y-d*.35,.4)],.10,'bronze')
 elif k=='desert_stall':
  box(x,y,.05,w*.89,d*.65,.72,'stone_dark')
  box(x,y,.77,w*.94,d*.72,.10,'stone_light')
  for j in range(3):
   urn(x-w*.28+j*w*.28,y-d*.12,.87,min(w,d)*.095,.38 if j%2==0 else .51,'dusty_red' if j%2==0 else 'stone_light')
   box(x-w*.28+j*w*.28,y+d*.17,.87,w*.19,d*.13,.13,'cloth_rust',.025)
  fabric(x,y,H,w*.98,d*.98,rng.choice(['cloth_rust','cloth_ochre','cloth_cream']))
  # Hanging fabric edge segments.
  for j in range(6):box(x-w*.41+j*w*.164,y+d*.49,H-.14,w*.14,.025,.18,'cloth_ochre',.006)
 elif k=='desert_obelisk':
  box(x,y,0,w,d,.15,'stone_dark');taper(x,y,.15,w*.87,d*.87,w*.66,d*.66,H*.24,'stone_light');taper(x,y,H*.24+.15,w*.63,d*.63,w*.28,d*.28,H*.68,'sandstone');taper(x,y,H*.92+.15,w*.28,d*.28,.03,.03,H*.10,'bronze');box(x,y+d*.235,H*.28,.065,.04,H*.38,'water_lamp')
 elif k=='desert_vehicle':
  box(x,y,0.14,w*.92,d*.90,.31,'stone_dark',.13);taper(x,y,.45,w*.90,d*.87,w*.72,d*.65,.40,'bronze',.08)
  taper(x-w*.21,y,.85,w*.40,d*.65,w*.28,d*.54,.44,'stone_light',.08)
  box(x-w*.21,y,.99,w*.27,d*.53,.24,'glass_teal',.06)
  for side in [-1,1]:
   box(x+w*.28,y+side*d*.31,.5,w*.32,d*.13,.17,'water_lamp',.05)
  for j in range(3):box(x+w*.06+j*w*.12,y,.86,w*.09,d*.40,.10,'stone_dark',.018)
 elif k=='desert_supplies':
  box(x,y,0,w,d,.09,'stone_dark')
  for i in [-1,1]:urn(x+i*w*.24,y,.10,min(w,d)*.20,.65+rng.uniform(-.08,.12),'dusty_red' if i<0 else 'sandstone')
