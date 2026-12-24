"""Apply the actual Blender Studio extension to a six-faced UV cube and capture every face.
The six orthographic projections are transformed into lightweight albedo atlas in blend_atlas.py.
Not a general arbitrary mesh UV bake; only cuboid body surfaces are qualified here.
"""
import bpy,sys,json,random,hashlib,math,traceback
from pathlib import Path
from mathutils import Vector
root=Path(sys.argv[sys.argv.index('--')+1]).resolve();kind=sys.argv[sys.argv.index('--')+2];out=root/kind;out.mkdir(parents=True,exist_ok=True)
assert bpy.app.version==(4,5,3)
assert any(m.endswith('.brushstroke_tools') for m in bpy.context.preferences.addons.keys()),'Brushstroke not enabled'
assert kind in ('bench','console','locker')
random.seed({'bench':901,'console':902,'locker':903}[kind]);report={'kind':kind,'blender':bpy.app.version_string,'extension':'brushstroke_tools 1.2.3','scope':'six orthographic faces of a real cube; neutral-material residual for SVG atlas; no live stroke geometry shipped','faces':[],'status':'started'}
def save_report(): (out/'brush_report.json').write_text(json.dumps(report,indent=2))
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def select(o):
    if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
# index order = front/back/left/right/top/bottom, matching SVG tiles and runtime UV mapping.
faces=[('front',(0,-6,0),'+Y'),('back',(0,6,0),'-Y'),('left',(-6,0,0),'+X'),('right',(6,0,0),'-X'),('top',(0,0,6),'-Z'),('bottom',(0,0,-6),'+Z')]
def project_uv(p,n):
    x,y,z=p;nx,ny,nz=n
    if ny<-.5:i,u,v=0,(x+1)/2,(z+1)/2
    elif ny>.5:i,u,v=1,(-x+1)/2,(z+1)/2
    elif nx<-.5:i,u,v=2,(-y+1)/2,(z+1)/2
    elif nx>.5:i,u,v=3,(y+1)/2,(z+1)/2
    elif nz>.5:i,u,v=4,(x+1)/2,(y+1)/2
    else:i,u,v=5,(x+1)/2,(-y+1)/2
    return ((i%3+u)/3,(1-i//3+v)/2)
def render(scene, cam,category):
    for i,(name,pos,_) in enumerate(faces):
        cam.location=pos
        cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler() if i<4 else ((0,0,0) if i==4 else (math.pi,0,0))
        p=out/f'{category}_{name}.png';scene.render.filepath=str(p);bpy.ops.render.render(write_still=True);require(p.exists() and p.stat().st_size>1000,'render missing')
        report['faces'].append({'name':name,'category':category,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    save_report()
try:
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene
    bpy.ops.mesh.primitive_cube_add(size=2);cube=bpy.context.object;cube.name=kind+' six-face hull'
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.subdivide(number_cuts=7);bpy.ops.object.mode_set(mode='OBJECT')
    uv=cube.data.uv_layers.active or cube.data.uv_layers.new(name='UVMap')
    for poly in cube.data.polygons:
        for l in poly.loop_indices:uv.data[l].uv=project_uv(cube.data.vertices[cube.data.loops[l].vertex_index].co,poly.normal)
    m=bpy.data.materials.new(kind+' control');m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');color={'bench':(.24,.33,.27),'console':(.15,.27,.25),'locker':(.18,.26,.30)}[kind];bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=.95;cube.data.materials.append(m)
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.cycles.use_denoising=False;scene.cycles.seed=901;scene.render.threads_mode='FIXED';scene.render.threads=3
    scene.world=bpy.data.worlds.new('Neutral diffuse world');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.75,.75,.75,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.9
    scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False;scene.view_settings.view_transform='Standard'
    cam=bpy.data.objects.new('Orthographic projection camera',bpy.data.cameras.new('Camera'));scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=2.04
    render(scene,cam,'before')
    select(cube);op=bpy.ops.brushstroke_tools.new_brushstrokes;require(op.poll(),'Brushstroke unavailable');old={ob.as_pointer() for ob in scene.objects};require('FINISHED' in op(method='SURFACE_FILL'),'brushstroke generation failed')
    if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update();new=[o for o in scene.objects if o.as_pointer() not in old];layers=[o for o in new if any(m.type=='NODES' for m in o.modifiers) and 'BSBST_active' in o.keys()];require(layers,'no actual brushstroke layers')
    # Reduce the stock gigantic black strokes to fine pigment marks on all six faces.
    layer=layers[0];mod=next(m for m in layer.modifiers if m.name=='Brushstrokes')
    target_settings={'Brush Width':.032,'Brush Length':.24,'Density':29.0,'Normal Offset':.003,'Trim to Mesh':True,'Random Flow':.18}
    for socket in mod.node_group.interface.items_tree:
        if socket.item_type=='SOCKET' and socket.in_out=='INPUT' and socket.name in target_settings:
            mod[socket.identifier]=target_settings[socket.name]
    layer.update_tag();cube.update_tag();bpy.context.view_layer.update();report['brush_settings']=target_settings
    report['brush_layers']=[{'name':o.name,'type':o.type,'modifiers':[m.name for m in o.modifiers]} for o in layers];save_report()
    render(scene,cam,'after')
    report['status']='brush_projection_pass';save_report();print('BRUSHSTROKE SIX FACE PASS',kind)
except Exception:
    report['status']='failed';report['error']=traceback.format_exc();save_report();raise
