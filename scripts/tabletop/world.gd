extends Node3D
signal changed
signal selection_changed(title: String)
const Airport = preload("res://scripts/tabletop/airport.gd")
const Pawn = preload("res://scripts/tabletop/pawn.gd")
const Store = preload("res://scripts/store.gd")
const DEMO = preload("res://assets/explorer.svg")
const SAVE_ROOT = "user://tabletop3d"
var airport: Airport
var layer: Node3D
var camera: Camera3D
var selected: Pawn
var target := Vector3.ZERO
var yaw := 22.0
var pitch := 57.0
var distance := 25.0
var ortho := true
var editing := true
var touches: Dictionary = {}
var drag_actor: Pawn
var drag_start := Vector2.ZERO
var drag_offset := Vector2.ZERO
var dragging := false
var multi := false
var gesture_changed := false
var mouse_down := false

func _ready() -> void:
	var world_env := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#10121d")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#a8b6d2")
	env.ambient_light_energy = 0.75
	world_env.environment = env
	add_child(world_env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55,-35,0)
	sun.light_color = Color("#e3e7ff")
	sun.light_energy = 1.25
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 48
	add_child(sun)
	airport = Airport.new()
	add_child(airport)
	airport.build()
	layer = Node3D.new()
	add_child(layer)
	camera = Camera3D.new()
	add_child(camera)
	camera.current = true
	camera.near = 0.1
	camera.far = 120
	camera.fov = 48
	update_camera()

func update_camera() -> void:
	var a := deg_to_rad(yaw)
	var b := deg_to_rad(pitch)
	camera.position = target + Vector3(sin(a)*cos(b),sin(b),cos(a)*cos(b))*distance
	camera.look_at(target)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL if ortho else Camera3D.PROJECTION_PERSPECTIVE
	camera.size = distance*0.79

func reset_view() -> void:
	target = Vector3.ZERO
	yaw = 22
	pitch = 57
	distance = 25
	update_camera()
	changed.emit()

func toggle_projection() -> void:
	ortho = not ortho
	update_camera()
	changed.emit()

func ground_at(screen: Vector2) -> Variant:
	var origin := camera.project_ray_origin(screen)
	var ray := camera.project_ray_normal(screen)
	return Plane(Vector3.UP,0).intersects_ray(origin,ray)

func choose(actor: Pawn) -> void:
	if is_instance_valid(selected):
		selected.set_selected(false)
	selected = actor
	if is_instance_valid(actor):
		actor.set_selected(editing)
		selection_changed.emit(actor.actor_name)
	else:
		selection_changed.emit("Nenhum personagem")

func pick(screen: Vector2) -> Pawn:
	var best: Pawn
	var depth := INF
	for child in layer.get_children():
		var actor := child as Pawn
		if actor == null:
			continue
		var feet := camera.unproject_position(actor.position)
		var head := camera.unproject_position(actor.position+Vector3.UP*2.05)
		var h := maxf(28, feet.distance_to(head))
		var center := (feet+head)*0.5
		var rect := Rect2(center-Vector2(h*0.32,h*0.58),Vector2(h*0.64,h*1.16)).grow(8)
		var d := camera.position.distance_squared_to(actor.position)
		if rect.has_point(screen) and d < depth:
			best = actor
			depth = d
	return best

func add_actor(data: Dictionary, texture: Texture2D) -> Pawn:
	var actor := Pawn.new()
	layer.add_child(actor)
	actor.configure(data,texture if texture != null else DEMO)
	return actor

func spawn(asset: String, tex: Texture2D) -> Pawn:
	if layer.get_child_count() >= Store.MAX_ACTORS:
		return null
	var p := Vector2(target.x,target.z)
	if not airport.can_walk(p):
		p = Vector2(0,3)
	for i in range(16):
		var occupied := false
		for child in layer.get_children():
			if Vector2(child.position.x,child.position.z).distance_to(p)<0.85:
				occupied = true
		if not occupied and airport.can_walk(p):
			break
		p = Vector2(float(i%5)-2,3.0+float(i/5))
	var actor := add_actor({"id":Store.unique_id(),"name":"Explorador %d" % (layer.get_child_count()+1),"asset":asset,"x":p.x,"y":p.y},tex)
	choose(actor)
	changed.emit()
	return actor

func snapshot() -> Dictionary:
	var actors: Array = []
	for child in layer.get_children():
		actors.append(child.snapshot())
	return {"version":Store.VERSION,"background":"","actors":actors,"camera":{"x":target.x,"y":target.z,"zoom":25.0/distance,"yaw":yaw,"pitch":pitch,"ortho":ortho}}

func restore(data: Dictionary) -> int:
	reset_gesture()
	choose(null)
	for actor in layer.get_children():
		layer.remove_child(actor)
		actor.queue_free()
	var missing := 0
	for entry in data["actors"]:
		var tex: Texture2D = DEMO if entry["asset"] == "demo.png" else Store.texture(entry["asset"],SAVE_ROOT)
		if tex == null:
			missing += 1
		add_actor(entry,tex)
	var c: Dictionary = data["camera"]
	target = Vector3(clampf(c["x"],-14,14),0,clampf(c["y"],-9,9))
	distance = clampf(25.0/float(c["zoom"]),7,42)
	yaw = float(c.get("yaw",22))
	pitch = clampf(float(c.get("pitch",57)),25,82)
	ortho = bool(c.get("ortho",true))
	update_camera()
	return missing

func set_editing(value: bool) -> void:
	reset_gesture()
	editing = value
	if is_instance_valid(selected):
		selected.set_selected(value)

func focus_actor(actor: Pawn) -> void:
	if actor != null:
		target = actor.position
		update_camera()
		changed.emit()

func start_single(point: Vector2, double_tap: bool) -> void:
	drag_start = point
	dragging = false
	drag_actor = null
	var hit := pick(point)
	if double_tap and hit != null:
		focus_actor(hit)
		return
	if editing and hit != null and hit == selected:
		drag_actor = hit
		var g: Variant = ground_at(point)
		if g is Vector3:
			drag_offset = Vector2(hit.position.x-g.x,hit.position.z-g.z)
		else:
			drag_offset = Vector2.ZERO
	if editing:
		choose(hit)

func move_single(point: Vector2, relative: Vector2) -> void:
	if not dragging and point.distance_to(drag_start)<12:
		return
	dragging = true
	if editing and is_instance_valid(drag_actor):
		var g: Variant = ground_at(point)
		if g is Vector3:
			var old := Vector2(drag_actor.position.x,drag_actor.position.z)
			var p := airport.move_clear(old,Vector2(g.x,g.z)+drag_offset)
			drag_actor.position = Vector3(p.x,0,p.y)
	else:
		yaw = fposmod(yaw-relative.x*0.18,360)
		pitch = clampf(pitch+relative.y*0.12,25,82)
		update_camera()
	gesture_changed = true

func move_touch(index: int, point: Vector2) -> void:
	if not touches.has(index):
		return
	var previous: Vector2 = touches[index]
	if touches.size()==2:
		var other := Vector2.ZERO
		for key in touches:
			if key != index:
				other = touches[key]
		var before: Variant = ground_at((previous+other)*0.5)
		var after: Variant = ground_at((point+other)*0.5)
		if before is Vector3 and after is Vector3:
			target += before-after
			target.x = clampf(target.x,-14,14)
			target.z = clampf(target.z,-9,9)
		var old_distance := previous.distance_to(other)
		if old_distance>8:
			distance = clampf(distance*old_distance/maxf(8,point.distance_to(other)),7,42)
		update_camera()
		gesture_changed = true
	elif touches.size()==1 and not multi:
		move_single(point,point-previous)
	touches[index] = point

func reset_gesture() -> void:
	touches.clear()
	drag_actor = null
	dragging = false
	mouse_down = false
	multi = false
	if gesture_changed:
		gesture_changed = false
		changed.emit()

func _input(event: InputEvent) -> void:
	if event is InputEventScreenDrag and touches.has(event.index):
		move_touch(event.index,event.position)
		get_viewport().set_input_as_handled()
	elif event is InputEventScreenTouch and not event.pressed and touches.has(event.index):
		touches.erase(event.index)
		if touches.is_empty():
			reset_gesture()
		get_viewport().set_input_as_handled()
	elif not OS.has_feature("mobile") and mouse_down:
		if event is InputEventMouseMotion:
			move_single(event.position,event.relative)
			get_viewport().set_input_as_handled()
		elif event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT and not event.pressed:
			reset_gesture()
			get_viewport().set_input_as_handled()

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and event.pressed:
		touches[event.index] = event.position
		if touches.size()==1:
			start_single(event.position,event.double_tap)
		else:
			multi = true
			drag_actor = null
		get_viewport().set_input_as_handled()
	elif not OS.has_feature("mobile") and event is InputEventMouseButton and event.pressed:
		if event.button_index==MOUSE_BUTTON_LEFT:
			mouse_down = true
			start_single(event.position,event.double_click)
		elif event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			distance = clampf(distance*(0.88 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1.12),7,42)
			update_camera()
			changed.emit()
