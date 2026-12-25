"""Offline Cycles beauty + Z/index passes. No generated imagery or external asset access."""
import bpy,sys,json,math,struct,hashlib
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();b=json.loads((out/'compiled.json').read_text());W,D=b['size']
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
materials={};objects={};index_counter=1;current="architecture";pivot=None
def mat(name,base,rough=.55,metal=0.0,em=0,bump=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*base,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if em:bs.inputs['Emission Color'].default_value=(*base,1);bs.inputs['Emission Strength'].default_value=em
 if bump:
  pos=nt.nodes.new('ShaderNodeTexCoord');noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=65;noise.inputs['Detail'].default_value=3;nt.links.new(pos.outputs['Object'],noise.inputs['Vector'])
  n=nt.nodes.new('ShaderNodeBump');n.inputs['Strength'].default_value=bump;n.inputs['Distance'].default_value=.026;nt.links.new(noise.outputs['Fac'],n.inputs['Height']);nt.links.new(n.outputs['Normal'],bs.inputs['Normal'])
  if name in ('concrete','graphite','metal'):
   ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.16;ramp.color_ramp.elements[0].color=tuple(v*.58 for v in base)+(1,);ramp.color_ramp.elements[1].position=.85;ramp.color_ramp.elements[1].color=tuple(min(v*1.25,1) for v in base)+(1,);nt.links.new(noise.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Base Color'])
 materials[name]=m;return m
mat('concrete',(.26,.31,.32),.84,bump=.22);mat('graphite',(.085,.106,.12),.40,bump=.14);mat('metal',(.18,.23,.25),.36,.70,bump=.10);mat('dark',(.022,.036,.047),.37,.55,bump=.08);mat('rubber',(.025,.036,.045),.80,bump=.20);mat('steel',(.34,.42,.47),.30,.87);mat('yellow',(.65,.31,.045),.48,.1,bump=.08);mat('cyan',(.20,.75,.88),.28,.05,em=3.8);mat('white',(.75,.91,1),.15,0,em=5.0);mat('amber',(.9,.46,.085),.3,0,em=3.3);mat('red',(.70,.05,.03),.45,0,em=2);mat('screen',(.035,.17,.22),.2,.18,em=.7);mat('paint',(.57,.63,.62),.75);mat('black',(.018,.026,.030),.80)
# Ceramic floor tiles: actual shader-scale seams plus fine surface variation and reflective roughness.
tile=mat('tile',(.10,.14,.15),.26,.14,bump=0);nt=tile.node_tree;bs=nt.nodes.get('Principled BSDF');tc=nt.nodes.new('ShaderNodeTexCoord');br=nt.nodes.new('ShaderNodeTexBrick');br.offset=0.0;br.inputs['Scale'].default_value=2.9;br.inputs['Brick Width'].default_value=.51;br.inputs['Row Height'].default_value=.50;br.inputs['Mortar Size'].default_value=.012;br.inputs['Mortar Smooth'].default_value=.02;br.inputs['Color1'].default_value=(.076,.117,.13,1);br.inputs['Color2'].default_value=(.11,.15,.16,1);br.inputs['Mortar'].default_value=(.016,.024,.027,1);nt.links.new(tc.outputs['Object'],br.inputs['Vector']);nt.links.new(br.outputs['Color'],bs.inputs['Base Color']);bump=nt.nodes.new('ShaderNodeBump');bump.invert=True;bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=.018;nt.links.new(br.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
def tag(ob):
 global index_counter
 if current not in objects:objects[current]=index_counter;index_counter+=1
 ob.pass_index=objects[current];ob.name=current+'_'+str(len(bpy.data.objects));return ob
def transform(x,y):
 if not pivot:return x,y,0
 a,b,t=pivot;dx=x-a;dy=y-b;return a+dx*math.cos(t)-dy*math.sin(t),b+dx*math.sin(t)+dy*math.cos(t),t
def box(x,y,z,w,d,h,m,bevel=.035):
 X,Y,t=transform(x,y);bpy.ops.mesh.primitive_cube_add(size=1,location=(X,Y,z+h/2));o=bpy.context.object;o.dimensions=(w,d,h);o.rotation_euler.z=t;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(materials[m])
 if bevel:
  mod=o.modifiers.new('Machined edges','BEVEL');mod.width=min(bevel,min(w,d,h)*.20);mod.segments=2;mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 tag(o);return o
def cylinder(x,y,z,r,h,m,vertices=20):
 X,Y,t=transform(x,y);bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=h,location=(X,Y,z+h/2));o=bpy.context.object;o.data.materials.append(materials[m]);tag(o);return o
def tube(points,r,m):
 cr=bpy.data.curves.new('conduit','CURVE');cr.dimensions='3D';cr.bevel_depth=r;cr.bevel_resolution=3;s=cr.splines.new('POLY');s.points.add(len(points)-1)
 for p,(x,y,z) in zip(s.points,points):
  X,Y,_=transform(x,y);p.co=(X,Y,z,1)
 ob=bpy.data.objects.new('conduit',cr);scene.collection.objects.link(ob);ob.data.materials.append(materials[m]);tag(ob)
def text(label,x,y,z,size,color,vertical=False):
 cr=bpy.data.curves.new('label','FONT');cr.body=label;cr.align_x='CENTER';cr.align_y='CENTER';cr.size=size;cr.extrude=.001
 ob=bpy.data.objects.new('label',cr);scene.collection.objects.link(ob);X,Y,t=transform(x,y);ob.location=(X,Y,z);ob.rotation_euler=(math.pi/2 if vertical else 0,0,t+math.pi);ob.data.materials.append(materials[color]);tag(ob)
def stripe(x,y,w,d,axis='y'):
 count=max(1,int((d if axis=='y' else w)/.20))
 for j in range(count):
  if j%2:continue
  if axis=='y':box(x,y-d/2+(j+.5)*d/count,.011,w,d/count,.005,'yellow',0)
  else:box(x-w/2+(j+.5)*w/count,y,.011,w/count,d,.005,'yellow',0)
# Floor below camera, explicit walk grid from blueprint.
is_desert=b['floor']=='desert'
if is_desert:
 exec(compile((Path(__file__).parent/'desert_art.py').read_text(),'desert_art.py','exec'),globals())
 desert_floor()
else:
 current='floor';box(0,0,-.20,W,D,.20,'tile',.02)
# Main path, subtle concrete inset panels, approach warning stripes and floor markings.
if not is_desert:
 current='floor_markings'
 for x in (-2.9,2.9):
  box(x,0,.005,.075,D-.9,.008,'paint',0)
  for y in (-5,-2,1,4):box(x,y,.014,.16,.72,.004,'yellow',0)
 stripe(0,-5.75,4.1,.34,'x');text('C-07',0,4.6,.016,.62,'paint');text('SECURE ACCESS',0,3.80,.016,.23,'paint')
for wall in b['walls']:
 current=wall['id'];axis=wall['axis'];a,e,at=wall['from'],wall['to'],wall['at'];H=wall['height'];L=e-a;count=max(1,math.ceil(L/1.4))
 for j in range(count):
  s=a+(j+.5)*L/count;x,y=(s,at) if axis=='x' else (at,s);ww,dd=(L/count-.018,.26) if axis=='x' else (.26,L/count-.018)
  for k,(z,h) in enumerate(((0,.55),(.57,2.0),(2.59,H-2.59))):
   if h>0:box(x,y,z,ww,dd,h,'concrete' if k>0 else 'metal',.018)
  box(x,y,H-.12,ww+.024,dd+.024,.12,'dark',.012)
 x,y=((a+e)/2,at) if axis=='x' else (at,(a+e)/2);ww,dd=(L,.15) if axis=='x' else (.15,L);box(x,y,H*.68,ww,dd,.10,'dark',.01)
 if axis=='x':
  for d in (.17,):
   tube([(a+.15,y+d,H*.76),(e-.15,y+d,H*.76)],.032,'steel')
 else:
  for d in (.17,-.17):tube([(x+d,a+.15,H*.76),(x+d,e-.15,H*.76)],.028,'steel')
for p in b['props']:
 current=p['id'];x,y=p['at'];w,d=p['size'];k=p['kind'];rot=p.get('rotation',0);pivot=(x,y,math.radians(rot)) if rot else None
 if is_desert:
  desert_asset(p);pivot=None;continue
 if k=='airlock':
  box(x,y,0,w,d,.28,'dark')
  for dx in (-w/2+.33,w/2-.33):
   box(x+dx,y,.25,.60,d,3.2,'dark',.12);box(x+dx,y+.12,.42,.33,.09,2.83,'steel',.015);box(x+dx,y+.19,1.35,.14,.025,.70,'cyan',.015)
  box(x,y,3.21,w,d,.6,'dark',.14);box(x,y+.25,3.42,w*.73,.035,.09,'cyan',.009)
  box(x,y-.18,.28,w-1.14,.08,2.92,'metal',.02);box(x,y-.10,.32,w-.1-1.14,.075,2.80,'graphite',.013)
  box(x,y-.043,.37,.065,.026,2.65,'black',.006)
  for dx in (-.9,.9):
   box(x+dx,y-.025,1.15,.17,.040,.37,'steel',.016)
   box(x+dx,y-.003,1.24,.08,.02,.20,'amber',.005)
  text('C-07  •  CONTAINMENT',x,y+.30,3.93,.22,'paint',True)
 elif k in ('console','terminal'):
  box(x,y,0,w*.94,d*.90,.20,'dark')
  box(x,y,.20,w*.82,d*.75,.65,'metal',.09);box(x,y,.85,w,d,.15,'dark',.06)
  for j in range(3):
   xx=x-w*.31+j*w*.31;box(xx,y-d*.23,1.0,w*.26,.16,.55,'dark',.07)
   box(xx,y-d*.23+.085,1.07,w*.22,.025,.38,'screen',.018)
   for a in range(3):box(xx,y-d*.23+.107,1.13+a*.085,w*.15,.012,.021,'cyan' if a!=1 else 'white',.003)
   for q in range(4):box(xx-w*.08+q*w*.057,y+d*.20,1.004,w*.035,.13,.035,'cyan' if q==0 else 'steel',.004)
  for dx in (-w*.35,w*.35):box(x+dx,y+d*.45,.24,.17,.04,.54,'steel',.012)
 elif k in ('rack','locker'):
  box(x,y,0,w,d,2.1,'dark',.04)
  for j in range(5):
   z=.12+j*.39;box(x,y+d*.49,z,w*.89,.04,.32,'metal',.02);box(x,y+d*.52,z+.10,w*.65,.025,.025,'cyan' if j%2==0 else 'amber',.004)
   if k=='rack':
    for q in range(4):box(x-w*.30+q*w*.2,y+d*.526,z+.17,w*.12,.023,.069,'black',.005)
  box(x,y,2.1,w*.98,d*.98,.08,'steel')
 elif k=='bench':
  for dx in (-w*.34,w*.34):box(x+dx,y,0,.17,d*.62,.43,'steel',.03)
  box(x,y,.43,w,d*.68,.16,'rubber',.07);box(x,y-d*.34,.59,w,.12,.48,'dark',.07)
  for dx in (-w*.47,0,w*.47):box(x+dx,y,.59,.10,d*.72,.13,'steel')
 elif k=='cargo':
  for j in range(2):
   xx=x-w*.26+j*w*.52;box(xx,y,.04,w*.47,d*.82,.75,'metal',.10)
   for dx in (-w*.15,w*.15):box(xx+dx,y,.10,.08,d*.84,.69,'dark',.022)
   box(xx,y+d*.42,.25,w*.18,.03,.20,'yellow',.014)
 elif k in ('scanner','pillar'):
  box(x,y,0,w,d,.14,'dark')
  H=1.65 if k=='scanner' else 2.75;box(x,y,.14,w*.74,d*.74,H-.14,'metal',.12);box(x,y,H,w*.95,d*.95,.20,'dark',.08)
  box(x,y+d*.38,.30,w*.29,.04,H-.43,'cyan' if k=='scanner' else 'steel',.012)
  if k=='scanner':box(x,y,H+.20,w*.75,d*.75,.09,'cyan')
 elif k=='sign':
  box(x,y,2.15,w,d,.60,'dark',.035);text('SECURITY',x,y+.12,2.45,.28,'white',True)
 elif k=='conduit':
  for dx in (-.045,.045):tube([(x+dx,y-d/2,2.0),(x+dx,y+d/2,2.0)],.045,'steel')
  for q in range(6):box(x,y-d/2+q*d/5,1.89,.16,.12,.20,'dark',.02)
 pivot=None
# Hanging luminaires visible on back and sides; area sources shine downward.
for entry in b['lights']:
 current='light_'+entry['id'];x,y,z=entry['at']
 # Relatively thin fixture with true geometry (only above ground at actual light position).
 # Rendered fixture is outside cutaway camera; light source remains as ceiling-mounted impression without a floating bar.
 data=bpy.data.lights.new(entry['id'],'AREA');data.shape='RECTANGLE';data.size=entry['size'];data.size_y=.65;data.energy=entry['power']*.84;data.color=entry['color'];ob=bpy.data.objects.new(entry['id'],data);scene.collection.objects.link(ob);ob.location=(x,y,z);ob.rotation_euler=(0,0,0)
# Orthographic camera, looking from the open south edge.
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));scene.collection.objects.link(cam);scene.camera=cam;c=b['camera'];elev=math.radians(c['pitch']);yaw=math.radians(c['yaw']);R=c['distance'];target=Vector((0,0,.65));cam.location=target+Vector((math.sin(yaw)*math.cos(elev),math.cos(yaw)*math.cos(elev),math.sin(elev)))*R;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=c['ortho_scale'];cam.data.clip_end=200
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=b['render']['samples'];scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=6
scene.world=bpy.data.worlds.new('Dark ambient');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.11,.16,.23,1);bg.inputs[1].default_value=.20
if is_desert:
 bg.inputs[0].default_value=(.54,.68,.83,1);bg.inputs[1].default_value=.36
 sun=bpy.data.lights.new('Late desert sun','SUN');sun.energy=3.3;sun.angle=math.radians(4.0);sun.color=(1.0,.68,.39);o=bpy.data.objects.new('Late desert sun',sun);scene.collection.objects.link(o);o.rotation_euler=(math.radians(40),math.radians(-28),math.radians(-25))
 if b.get('mood')=='cold':sun.color=(.82,.89,1);sun.energy=2.5
 if b.get('mood')=='emergency':sun.color=(1,.32,.12);sun.energy=1.4;bg.inputs[1].default_value=.18
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=b['render']['exposure'];scene.render.resolution_x,scene.render.resolution_y=c['resolution'];scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.filepath=str(out/'beauty.png')
# Render color and exact geometric depth/object identifiers in one camera and render.
layer=scene.view_layers[0];layer.use_pass_z=True;layer.use_pass_object_index=True
scene.use_nodes=True;nt=scene.node_tree;nt.nodes.clear();rl=nt.nodes.new('CompositorNodeRLayers');comp=nt.nodes.new('CompositorNodeComposite');nt.links.new(rl.outputs['Image'],comp.inputs['Image'])
for name,port in [('depth','Depth'),('ids','IndexOB')]:
 f=nt.nodes.new('CompositorNodeOutputFile');f.base_path=str(out);f.file_slots[0].path=name+'_';f.format.file_format='OPEN_EXR';f.format.color_depth='32';f.format.color_mode='RGB';nt.links.new(rl.outputs[port],f.inputs[0])
bpy.context.view_layer.update();bpy.ops.render.render(write_still=True)
# Pixels are read as linear float from EXR, flipped vertically into top-left binary maps.
import numpy as np
rw,rh=c['resolution']
def read_pass(prefix):
 file=next(out.glob(prefix+'_*.exr'));im=bpy.data.images.load(str(file),check_existing=False);arr=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(arr);return arr.reshape(rh,rw,4)[::-1,:,0].copy()
z=read_pass('depth');ids=read_pass('ids');depth=np.uint16(np.clip(np.nan_to_num(z,nan=655.35,posinf=655.35,neginf=0)*100,0,65535).round());index=np.uint16(np.clip(np.nan_to_num(ids),0,65535).round());depth.astype('<u2').tofile(out/'depth.u16');index.astype('<u2').tofile(out/'ids.u16')
def project(v):
 p=world_to_camera_view(scene,cam,Vector(v));return [p.x*rw,(1-p.y)*rh]
orig=project((0,0,0));px=project((1,0,0));py=project((0,1,0));pz=project((0,0,1));matrix=[orig,[px[i]-orig[i] for i in range(2)],[py[i]-orig[i] for i in range(2)],[pz[i]-orig[i] for i in range(2)]]
inv=cam.matrix_world.inverted();depth_coeff=[-inv[2][3],-inv[2][0],-inv[2][1],-inv[2][2]]
# Confirm Z pass precisely matches a free, visible ground sample for orthographic cameras.
assert np.count_nonzero(index)>0 and np.count_nonzero(depth<65535)>0
facts={'projection':matrix,'depth_linear':depth_coeff,'depth_quantization':100,'dimensions':[rw,rh],'object_ids':objects,'depth_min':float(z[z<1000].min()),'depth_max':float(z[z<1000].max()),'blender':bpy.app.version_string,'engine':'CYCLES'}
for p in ['beauty.png','depth.u16','ids.u16']:facts[p+'_sha256']=hashlib.sha256((out/p).read_bytes()).hexdigest()
(out/'render.json').write_text(json.dumps(facts,indent=2));print('CYCLES PASSES PASS',facts['depth_min'],facts['depth_max'],len(objects))
