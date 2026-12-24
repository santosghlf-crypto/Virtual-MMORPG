"""Run inside Blender: import a base GLB, apply textures and place external props."""
import bpy, hashlib, json, math, sys
from pathlib import Path
from mathutils import Vector

job=json.loads(Path(sys.argv[sys.argv.index("--")+1]).read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=job["base"])
for name,maps in job.get("textures",{}).items():
    material=bpy.data.materials.get(name)
    if material is None: raise ValueError("Unknown material: "+name)
    material.use_nodes=True
    nodes=material.node_tree.nodes
    shader=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
    image=bpy.data.images.load(maps["file"],check_existing=True)
    tex=nodes.new("ShaderNodeTexImage");tex.image=image
    material.node_tree.links.new(tex.outputs["Color"],shader.inputs["Base Color"])
    if maps.get("normal"):
        normal=bpy.data.images.load(maps["normal"],check_existing=True)
        normal.colorspace_settings.name="Non-Color"
        nt=nodes.new("ShaderNodeTexImage");nt.image=normal
        nm=nodes.new("ShaderNodeNormalMap");nm.space="TANGENT"
        material.node_tree.links.new(nt.outputs["Color"],nm.inputs["Color"])
        material.node_tree.links.new(nm.outputs["Normal"],shader.inputs["Normal"])
rects=[]
for prop in job.get("props",[]):
    before=set(bpy.data.objects)
    path=prop["file"];ext=Path(path).suffix.lower()
    if ext in (".glb",".gltf"): bpy.ops.import_scene.gltf(filepath=path)
    elif ext==".fbx": bpy.ops.import_scene.fbx(filepath=path)
    elif ext==".obj": bpy.ops.wm.obj_import(filepath=path)
    else: raise ValueError("Unsupported model")
    added=set(bpy.data.objects)-before
    meshes=[o for o in added if o.type=="MESH"]
    if not meshes: raise ValueError("No mesh: "+path)
    root=bpy.data.objects.new("prop_"+Path(path).stem,None);bpy.context.collection.objects.link(root)
    for o in added:
        if o.parent not in added:
            mat=o.matrix_world.copy();o.parent=root;o.matrix_world=mat
    bpy.context.view_layer.update()
    def bounds():
        coords=[o.matrix_world@Vector(c) for o in meshes for c in o.bound_box]
        return [min(v[i] for v in coords) for i in range(3)],[max(v[i] for v in coords) for i in range(3)]
    lo,hi=bounds();span=max(hi[i]-lo[i] for i in range(3))
    if span<=0: raise ValueError("Empty model")
    scale=prop["size"]/span
    root.scale=(scale,)*3;root.rotation_euler.z=math.radians(-prop.get("yaw",0))
    bpy.context.view_layer.update()
    lo,hi=bounds()
    # glTF Y up -> Blender Z up; Godot +Z corresponds to Blender -Y.
    x,z=prop["position"]
    root.location=(x-(lo[0]+hi[0])/2,-z-(lo[1]+hi[1])/2,-lo[2])
    bpy.context.view_layer.update()
    lo,hi=bounds()
    if prop.get("solid",True): rects.append([lo[0],-hi[1],hi[0]-lo[0],hi[1]-lo[1]])
    for o in added:
        if o.type not in ("EMPTY","MESH"):
            bpy.data.objects.remove(o,do_unlink=True)
    for o in meshes:
        if len(o.data.polygons)>15000:
            bpy.context.view_layer.objects.active=o
            mod=o.modifiers.new("Mobile reduction","DECIMATE");mod.ratio=15000/len(o.data.polygons)
            bpy.ops.object.modifier_apply(modifier=mod.name)
# Reject missing resources referenced by used materials before exporting.
used_materials={m for o in bpy.context.scene.objects if o.type=="MESH" for m in o.data.materials if m is not None}
seen={}
images=set()
for material in used_materials:
    if not material.use_nodes: continue
    for node in material.node_tree.nodes:
        if node.type!="TEX_IMAGE" or not any(out.is_linked for out in node.outputs): continue
        image=node.image
        if image is None or min(image.size)<1 or not image.has_data:
            raise RuntimeError("Missing or undecodable texture in "+material.name)
        if not image.packed_file:
            image.pack()
        if not image.packed_file:
            raise RuntimeError("Cannot embed texture "+image.name)
        key=(hashlib.sha256(bytes(image.packed_file.data)).hexdigest(),image.colorspace_settings.name)
        if key in seen: node.image=seen[key]
        else: seen[key]=image
        images.add(node.image)
# Limit only textures actually referenced by materials.
for image in images:
    if image.size[0]>512 or image.size[1]>512:
        factor=512/max(image.size)
        image.scale(max(1,round(image.size[0]*factor)),max(1,round(image.size[1]*factor)))
        image.pack()
bpy.ops.export_scene.gltf(filepath=job["output"],export_format="GLB",export_animations=False,export_cameras=False,export_lights=False,export_apply=True,export_draco_mesh_compression_enable=False)
Path(job["rects"]).write_text(json.dumps(rects))
