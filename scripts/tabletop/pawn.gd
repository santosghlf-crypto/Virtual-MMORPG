extends Node3D
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
var actor_id := ""
var actor_name := ""
var asset := ""
var model_id := ""
var height := 2.05
var heading := 0.0
var base_color := "#242a32"
var sprite: Sprite3D
var visual: Node3D
var ring: MeshInstance3D
var disc: MeshInstance3D
var visual_is_model := false
var visual_is_flat_card := false
var base_material: StandardMaterial3D

func configure(data: Dictionary, texture: Texture2D, imported_model: Node3D = null) -> void:
	actor_id = data["id"]
	actor_name = data["name"]
	asset = data["asset"]
	model_id = data.get("model","")
	position = Vector3(float(data["x"]),0,float(data["y"]))
	height = clampf(float(data.get("height",2.05)),0.5,4.0)
	heading = fposmod(float(data.get("heading",0.0)),360)
	base_color = data.get("base_color","#242a32")
	disc = MeshInstance3D.new()
	var cylinder := CylinderMesh.new()
	cylinder.top_radius = 0.39
	cylinder.bottom_radius = 0.42
	cylinder.height = 0.06
	cylinder.radial_segments = 20
	disc.mesh = cylinder
	base_material = StandardMaterial3D.new()
	disc.material_override = base_material
	disc.position.y = 0.03
	add_child(disc)
	ring = MeshInstance3D.new()
	var torus := TorusMesh.new()
	torus.inner_radius = 0.42
	torus.outer_radius = 0.48
	torus.rings = 20
	torus.ring_segments = 8
	ring.mesh = torus
	var gold := StandardMaterial3D.new()
	gold.albedo_color = Color("#e3bc73")
	gold.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring.material_override = gold
	ring.position.y = 0.07
	add_child(ring)
	ring.hide()
	set_visual(texture,imported_model)

func set_visual(texture: Texture2D, imported_model: Node3D = null) -> void:
	if is_instance_valid(visual):
		remove_child(visual)
		visual.queue_free()
	visual = Node3D.new()
	add_child(visual)
	sprite = null
	visual_is_model = imported_model != null
	visual_is_flat_card = false
	if visual_is_model:
		var b := Scenes.bounds(imported_model)
		# Upright XY illustration GLBs need camera-facing yaw, just like 2D sprites.
		visual_is_flat_card = b.size.y > 0.01 and b.size.x > 0.01 and b.size.z <= maxf(0.0001,b.size.y * 0.005)
		var normalizer := Node3D.new()
		visual.add_child(normalizer)
		normalizer.add_child(imported_model)
		imported_model.position -= Vector3(b.get_center().x,b.position.y,b.get_center().z)
		# Fit the entire model in a bounded footprint even if it is unusually wide.
		normalizer.scale = Vector3.ONE * (2.05 / maxf(0.01,maxf(b.size.y,maxf(b.size.x,b.size.z))))
	else:
		sprite = Sprite3D.new()
		sprite.texture = texture
		sprite.pixel_size = 2.05 / maxf(1,texture.get_height())
		sprite.position.y = 1.025
		sprite.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		sprite.shaded = true
		sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
		sprite.double_sided = true
		sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
		visual.add_child(sprite)
	set_process(visual_is_flat_card)
	apply_style()
	if visual_is_flat_card:
		update_card_facing(get_viewport().get_camera_3d())

func _process(_delta: float) -> void:
	update_card_facing(get_viewport().get_camera_3d())

func update_card_facing(camera: Camera3D) -> void:
	if not visual_is_flat_card or not is_instance_valid(camera) or not is_instance_valid(visual):
		return
	var direction := camera.global_basis.z if camera.projection == Camera3D.PROJECTION_ORTHOGONAL else camera.global_position - visual.global_position
	if Vector2(direction.x,direction.z).length_squared() > 0.000001:
		visual.global_rotation = Vector3(0,atan2(direction.x,direction.z),0)

func apply_style() -> void:
	visual.scale = Vector3.ONE * (height/2.05)
	if not visual_is_flat_card:
		visual.rotation_degrees.y = heading if visual_is_model else 0.0
	base_material.albedo_color = Color.html(base_color)

func set_selected(value: bool) -> void:
	ring.visible = value

func snapshot() -> Dictionary:
	return {"id":actor_id,"name":actor_name,"asset":asset,"model":model_id,"height":height,"heading":heading,"base_color":base_color,"x":position.x,"y":position.z}
