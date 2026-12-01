extends Node3D
## Original modular airport: actual meshes, not a flat image.
const LIMIT := Vector2(14.2, 9.2)
var obstacles: Array[Rect2] = []
var object_obstacles: Array[Rect2] = []
var limit := LIMIT
var materials: Dictionary = {}

func material(color: Color, glow: bool = false) -> StandardMaterial3D:
	var key := str(color) + str(glow)
	if materials.has(key):
		return materials[key]
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.82
	if glow:
		m.emission_enabled = true
		m.emission = color
		m.emission_energy_multiplier = 1.5
	materials[key] = m
	return m

func box(pos: Vector3, size: Vector3, color: Color, solid: bool = false, glow: bool = false) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = material(color, glow)
	node.position = pos
	add_child(node)
	if solid:
		obstacles.append(Rect2(Vector2(pos.x - size.x/2, pos.z - size.z/2), Vector2(size.x, size.z)))
	return node

func label_at(title: String, pos: Vector3) -> void:
	var sign := Label3D.new()
	sign.text = title
	sign.font_size = 64
	sign.pixel_size = 0.009
	sign.modulate = Color("#94d9de")
	sign.outline_size = 4
	sign.position = pos
	add_child(sign)

func build() -> void:
	var metal := Color("#303e4e")
	var wall := Color("#202b39")
	var trim := Color("#526374")
	var light := Color("#61bfc9")
	var amber := Color("#e0a866")
	box(Vector3(0,-0.2,0), Vector3(30,0.4,20), Color("#39434e"))
	# Thin seams and guidance strips, kept flush with the floor.
	for x in range(-14,15,2):
		box(Vector3(x,0.008,0),Vector3(0.025,0.015,19.8),Color("#28323d"))
	for z in range(-9,10,2):
		box(Vector3(0,0.009,z),Vector3(29.8,0.015,0.025),Color("#28323d"))
	for x in [-5.0,5.0]:
		box(Vector3(x,0.026,1.5),Vector3(0.08,0.025,14),amber,false,true)
	# Low cutaway perimeter and taller terminal structures.
	for x in [-14.7,14.7]:
		box(Vector3(x,0.55,0),Vector3(0.45,1.1,20),wall,true)
		box(Vector3(x,1.13,0),Vector3(0.5,0.06,20),trim)
	box(Vector3(0,0.25,9.7),Vector3(30,0.5,0.45),wall,true)
	box(Vector3(0,0.9,-9.65),Vector3(30,1.8,0.6),wall,true)
	for x in [-12.0,-6.0,0.0,6.0,12.0]:
		box(Vector3(x,2,-9.5),Vector3(0.45,4,0.6),metal,true)
		box(Vector3(x,2.9,-9.16),Vector3(0.1,1.2,0.05),light,false,true)
	# Boarding gates: frames and luminous portal disks.
	for i in range(3):
		var x := float(i-1)*8.0
		box(Vector3(x,0.12,-7.7),Vector3(4.8,0.24,2.0),trim)
		box(Vector3(x-2,1.7,-8),Vector3(0.36,3.4,0.7),metal,true)
		box(Vector3(x+2,1.7,-8),Vector3(0.36,3.4,0.7),metal,true)
		box(Vector3(x,3.4,-8),Vector3(4.4,0.35,0.7),metal)
		var ring := MeshInstance3D.new()
		var torus := TorusMesh.new()
		torus.inner_radius = 1.25
		torus.outer_radius = 1.62
		torus.rings = 24
		torus.ring_segments = 16
		ring.mesh = torus
		ring.rotation_degrees.x = 90
		ring.position = Vector3(x,1.75,-8.0)
		ring.material_override = material(Color("#a775d9"),true)
		add_child(ring)
		var disk := MeshInstance3D.new()
		var cylinder := CylinderMesh.new()
		cylinder.top_radius = 1.27
		cylinder.bottom_radius = 1.27
		cylinder.height = 0.05
		cylinder.radial_segments = 32
		disk.mesh = cylinder
		disk.rotation_degrees.x = 90
		disk.position = Vector3(x,1.75,-8.12)
		disk.material_override = material(Color("#29204b"),true)
		add_child(disk)
		label_at("PORTAL %02d" % (i+1),Vector3(x,3.85,-7.6))
		obstacles.append(Rect2(x-1.7,-8.4,3.4,0.8))
	# Check-in counters and independent furniture.
	for x in [-10.0,10.0]:
		box(Vector3(x,0.57,-1.7),Vector3(5,1.14,1.25),metal,true)
		box(Vector3(x,1.17,-1.7),Vector3(5.2,0.15,1.45),trim)
		box(Vector3(x,1.35,-2),Vector3(2.0,0.38,0.15),light,false,true)
		label_at("CHECK-IN",Vector3(x,2.05,-2))
		for z in [2.5,6.0]:
			box(Vector3(x,0.42,z),Vector3(4.2,0.84,0.9),Color("#384959"),true)
			box(Vector3(x,0.95,z+0.35),Vector3(4.2,0.7,0.2),metal)
			box(Vector3(x,0.12,z),Vector3(4.2,0.07,0.95),light,false,true)
	for p in [Vector3(-3,0.45,-4.5),Vector3(3,0.45,-4.5),Vector3(11,0.45,0.5)]:
		box(p,Vector3(1.25,0.9,1.05),Color("#66574d"),true)
		box(p+Vector3(0,0.12,0.53),Vector3(0.55,0.15,0.03),amber,false,true)
	# Distant pylons create a sense of scale without heavy textures.
	for x in [-13.0,13.0]:
		for z in [-5.0,4.0]:
			box(Vector3(x,1.5,z),Vector3(0.7,3,0.7),metal,true)
			box(Vector3(x,2.5,z+0.37),Vector3(0.13,0.8,0.06),light,false,true)

func can_walk(p: Vector2, radius: float = 0.32) -> bool:
	if absf(p.x) > limit.x-radius or absf(p.y) > limit.y-radius:
		return false
	for rect in obstacles:
		if rect.grow(radius).has_point(p):
			return false
	for rect in object_obstacles:
		if rect.grow(radius).has_point(p):
			return false
	return true

func move_clear(start: Vector2, destination: Vector2) -> Vector2:
	var goal := destination.clamp(-limit, limit)
	var delta := goal - start
	var count := maxi(1, ceili(delta.length()/0.16))
	var step := delta/float(count)
	var p := start
	for i in range(count):
		var next_x := p + Vector2(step.x,0)
		if can_walk(next_x):
			p = next_x
		var next_z := p + Vector2(0,step.y)
		if can_walk(next_z):
			p = next_z
	return p
