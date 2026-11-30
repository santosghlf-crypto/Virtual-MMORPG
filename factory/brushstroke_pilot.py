"""Real Brushstroke 1.2.3 pilot: one flat panel, projected color export, not a general UV bake."""
import bpy, sys, json, hashlib, pathlib, numpy as np, traceback
from mathutils import Vector
root=pathlib.Path(sys.argv[sys.argv.index("--")+1]).resolve()
root.mkdir(parents=True,exist_ok=True)
report={"status":"started","blender":bpy.app.version_string,"scope":"flat panel orthographic projection, not general multi-surface bake"}
def record(**data):
    report.update(data)
    (root/"production_report.json").write_text(json.dumps(report,indent=2))
def check(ok,msg):
    if not ok: raise RuntimeError(msg)
def select(obj):
    if bpy.context.object and bpy.context.object.mode!="OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
def render(name):
    p=root/(name+".png")
    scene.render.filepath=str(p)
    bpy.ops.render.render(write_still=True)
    check(p.exists() and p.stat().st_size>1000,"render missing "+name)
    return p
def pixels(path):
    image=bpy.data.images.load(str(path),check_existing=False)
    data=np.empty(len(image.pixels),dtype=np.float32)
    image.pixels.foreach_get(data)
    size=tuple(image.size)
    bpy.data.images.remove(image)
    return data.reshape(size[1],size[0],4)
def material(name,color):
    m=bpy.data.materials.new(name);m.use_nodes=True
    m.diffuse_color=(*color,1)
    m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(*color,1)
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value=.85
    return m
try:
    check(bpy.app.version==(4,5,3),"wrong Blender version")
    # Keep enabled extension preferences; remove only startup scene objects.
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=24,y_subdivisions=24,size=2)
    panel=bpy.context.object;panel.name="Brushstroke test panel"
    panel.data.materials.append(material("Slate blue",(.11,.23,.29)))
    check(bool(panel.data.uv_layers),"fixture lacks UV")
    # Export/import the unpainted real GLB fixture before using extension.
    select(panel)
    check("FINISHED" in bpy.ops.export_scene.gltf(filepath=str(root/"baseline.glb"),export_format="GLB",use_selection=True),"baseline export")
    bpy.data.objects.remove(panel,do_unlink=True)
    check("FINISHED" in bpy.ops.import_scene.gltf(filepath=str(root/"baseline.glb")),"baseline import")
    panel=next(o for o in scene.objects if o.type=="MESH")
    scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.cycles.seed=42
    scene.render.resolution_x=768;scene.render.resolution_y=768;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG";scene.render.film_transparent=False
    scene.world=bpy.data.worlds.new("Neutral light");scene.world.use_nodes=True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.7,.7,.7,1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value=.8
    scene.view_settings.view_transform="Standard"
    camera=bpy.data.objects.new("Top camera",bpy.data.cameras.new("Top camera"))
    scene.collection.objects.link(camera);scene.camera=camera
    camera.location=(0,0,5);camera.rotation_euler=(0,0,0);camera.data.type="ORTHO";camera.data.ortho_scale=2
    baseline=render("before")
    select(panel)
    op=bpy.ops.brushstroke_tools.new_brushstrokes
    record(operator_properties=[p.identifier for p in op.get_rna_type().properties])
    check(op.poll(),"Brushstroke surface operator unavailable in background")
    existing={o.as_pointer() for o in bpy.data.objects}
    result=op(method="SURFACE_FILL")
    record(operator_result=sorted(result))
    check("FINISHED" in result,"real Brushstroke operator failed")
    if bpy.context.object and bpy.context.object.mode!="OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()
    new=[o for o in bpy.data.objects if o.as_pointer() not in existing]
    layers=[o for o in new if o.type in {"CURVES","CURVE","GREASEPENCIL","MESH"} and any(m.type=="NODES" for m in o.modifiers)]
    record(created_objects=[{"name":o.name,"type":o.type,"modifiers":[m.name for m in o.modifiers]} for o in new])
    check(layers,"operator did not create stroke geometry nodes")
    painted=render("after")
    before,after=pixels(baseline),pixels(painted)
    delta=np.abs(before[16:-16,16:-16,:3]-after[16:-16,16:-16,:3]).mean(axis=2)
    changed=float(np.mean(delta>.025))
    record(changed_pixel_fraction=changed,mean_color_delta=float(delta.mean()),stroke_layers=[o.name for o in layers])
    check(changed>.015 and float(delta.mean())>.002,"stroke rendering does not visibly differ from control")
    bpy.ops.wm.save_as_mainfile(filepath=str(root/"brushstroke_source.blend"))
    # Flatten only this planar surface into its matching UV image. No geometry/shader
    # from the extension is shipped. Rendered lighting is baked in this experiment.
    for o in list(scene.objects):
        if o!=panel: bpy.data.objects.remove(o,do_unlink=True)
    m=material("Projected Brushstroke color",(.11,.23,.29))
    image=bpy.data.images.load(str(painted),check_existing=False)
    image.pack()
    tex=m.node_tree.nodes.new("ShaderNodeTexImage");tex.image=image
    bs=m.node_tree.nodes.get("Principled BSDF")
    m.node_tree.links.new(tex.outputs["Color"],bs.inputs["Base Color"])
    panel.data.materials.clear();panel.data.materials.append(m)
    select(panel)
    check("FINISHED" in bpy.ops.export_scene.gltf(filepath=str(root/"painted.glb"),export_format="GLB",use_selection=True),"painted export failed")
    record(status="blender_pass",glb_sha256=hashlib.sha256((root/"painted.glb").read_bytes()).hexdigest(),glb_bytes=(root/"painted.glb").stat().st_size,limitations=["one planar UV projection","lighting baked into color","no multi-face UV bake","no mobile profiling"])
except Exception:
    record(status="failed",error=traceback.format_exc())
    raise
