"""Actual GLB preview renders, not concept art. Blender CPU/Cycles."""
import bpy, sys, math, hashlib, json
from pathlib import Path
from mathutils import Vector
root=Path(sys.argv[sys.argv.index("--")+1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root/"SCP_Setor_C_Expandido.glb"))
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=32
# Ubuntu Blender lacks OpenImageDenoiser; use CPU sampling without optional denoising.
scene.cycles.use_denoising=False
scene.world=bpy.data.worlds.new('Deep space')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.18,.18,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.55
def light(name, kind, pos, energy, rgb, target=(0,0,0), size=10):
    data=bpy.data.lights.new(name,kind)
    data.energy=energy
    data.color=rgb
    if kind=='AREA': data.shape='DISK';data.size=size
    obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj);obj.location=pos
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    return obj
light('Warm sun','SUN',(35,-40,70),1.4,(1,.85,.68))
light('Blue fill','SUN',(-40,30,50),.55,(.48,.72,1))
for name,pos,energy,rgb in [('Cell',(0,12,4),1600,(.4,.48,1)),('Alarm',(0,8,4),1400,(1,.12,.08)),('Command',(-13,0,4),1000,(.3,1,.5)),('Decon',(0,-10,4),1400,(1,.12,.08))]:
    light(name,'AREA',pos,energy,rgb,size=8)
cam=bpy.data.objects.new('Preview Camera',bpy.data.cameras.new('Preview Camera'));scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=350
scene.render.resolution_x=1200;scene.render.resolution_y=1050;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
views={}
for name,pos,target,scale in [('top',(0,0,150),(0,0,0),80),('iso',(75,-85,135),(0,0,0),100),('opposite',(-75,85,135),(0,0,0),100),('core',(22,9,38),(0,26,0),26),('garage',(-10,-45,35),(-25,-25,0),25)]:
    cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
    scene.render.filepath=str(root/f'preview_{name}.png')
    bpy.ops.render.render(write_still=True)
    views[name]=hashlib.sha256(Path(scene.render.filepath).read_bytes()).hexdigest()
(root/"render_provenance.json").write_text(json.dumps({"glb_sha256":hashlib.sha256((root/"CG42_Estacao_Astral.glb").read_bytes()).hexdigest(),"views":views,"renderer":bpy.app.version_string},indent=2))
