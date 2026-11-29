extends Node3D
var actor_id := ""
var actor_name := ""
var asset := ""
var sprite: Sprite3D
var ring: MeshInstance3D

func configure(data: Dictionary, texture: Texture2D) -> void:
	actor_id = data["id"]
	actor_name = data["name"]
	asset = data["asset"]
	position = Vector3(float(data["x"]),0,float(data["y"]))
	sprite = Sprite3D.new()
	sprite.texture = texture
	sprite.pixel_size = 2.05 / maxf(1, texture.get_height())
	sprite.position.y = 1.025
	sprite.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	sprite.shaded = true
	sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	sprite.double_sided = true
	add_child(sprite)
	var disc := MeshInstance3D.new()
	var cylinder := CylinderMesh.new()
	cylinder.top_radius = 0.39
	cylinder.bottom_radius = 0.42
	cylinder.height = 0.06
	cylinder.radial_segments = 20
	disc.mesh = cylinder
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("#242a32")
	disc.material_override = mat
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

func set_selected(value: bool) -> void:
	ring.visible = value

func snapshot() -> Dictionary:
	return {"id":actor_id,"name":actor_name,"asset":asset,"x":position.x,"y":position.z}
