extends Node3D
signal changed
signal selection_changed(title: String)
const Airport = preload("res://scripts/tabletop/airport.gd")
const Pawn = preload("res://scripts/tabletop/pawn.gd")
const Store = preload("res://scripts/store.gd")
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
const DEMO = preload("res://assets/explorer.svg")
const SAVE_ROOT = "user://tabletop3d"
var airport: Airport
var map_id := "builtin"
var map_name := "Chronus Gate — Aeroporto"
var spawn_point := Vector2(0,3)
var objects: Node3D
var object_data: Array[Dictionary] = []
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
var stage_environment: Environment
var stage_sun: DirectionalLight3D
var stage_local_lights: Node3D
var map_lighting: Dictionary = {}
var lighting_override: Dictionary = {}
var active_profile: Dictionary = {}

func _ready() -> void:
	var world_env := WorldEnvironment.new()
	stage_environment = Environment.new()
	stage_environment.background_mode = Environment.BG_COLOR
	stage_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world_env.environment = stage_environment
	add_child(world_env)
	stage_sun = DirectionalLight3D.new()
	add_child(stage_sun)
	stage_local_lights = Node3D.new()
	add_child(stage_local_lights)
	apply_lighting({})
	airport = Airport.new()
	add_child(airport)
	airport.build()
	objects = Node3D.new()
	add_child(objects)
	layer = Node3D.new()
	add_child(layer)
	camera = Camera3D.new()
	add_child(camera)
	camera.current = true
	camera.near = 0.1
	camera.far = 120
	camera.fov = 48
	update_camera()

# Apply only after a scene has been successfully loaded; empty metadata restores defaults.
func apply_lighting(metadata: Dictionary) -> void:
	var profile := Scenes.resolved_lighting(metadata)
	active_profile = profile
	stage_environment.background_color = Color.html(profile["background_color"])
	stage_environment.ambient_light_color = Color.html(profile["ambient_color"])
	stage_environment.ambient_light_energy = float(profile["ambient_energy"])
	stage_sun.light_color = Color.html(profile["sun_color"])
	stage_sun.light_energy = 0.0 if profile["indoor"] else float(profile["sun_energy"])
	stage_sun.rotation_degrees = Scenes.vector(profile["sun_rotation_degrees"])
	stage_sun.shadow_enabled = profile["shadow_enabled"] and not profile["indoor"]
	stage_sun.visible = not profile["indoor"] and stage_sun.light_energy>0
	stage_sun.directional_shadow_max_distance = float(profile["shadow_max_distance"])
	for child in stage_local_lights.get_children():
		stage_local_lights.remove_child(child)
		child.queue_free()
	for entry in profile["local_lights"]:
		var lamp := make_fixture(entry)
		stage_local_lights.add_child(lamp)
	refresh_light_budget()

func make_fixture(entry: Dictionary) -> Light3D:
	var lamp: Light3D
	if entry.get("kind","omni")=="spot":
		var spot := SpotLight3D.new()
		spot.spot_range = float(entry["range"])
		spot.spot_angle = float(entry.get("angle",55))
		spot.spot_attenuation = float(entry.get("attenuation",1.5))
		lamp = spot
	else:
		var omni := OmniLight3D.new()
		omni.omni_range = float(entry["range"])
		omni.omni_attenuation = float(entry.get("attenuation",1.5))
		lamp = omni
	lamp.position = Scenes.vector(entry["position"])
	lamp.rotation_degrees = Scenes.vector(entry.get("rotation",[-90,0,0]))
	lamp.light_color = Color.html(entry["color"])
	lamp.light_energy = float(entry["energy"])
	lamp.shadow_bias = 0.04
	lamp.shadow_normal_bias = 0.5
	lamp.set_meta("fixture_shadow",entry.get("shadow",false))
	lamp.shadow_enabled = false
	return lamp

# Only nearby lights are active; local shadow maps are bounded independently.
func refresh_light_budget() -> void:
	if not is_instance_valid(stage_local_lights):
		return
	var lights: Array[Light3D] = []
	for child in stage_local_lights.get_children():
		if child is Light3D:
			lights.append(child)
	if is_instance_valid(objects):
		for wrapper in objects.get_children():
			for child in wrapper.get_children():
				if child is Light3D:
					lights.append(child)
	lights.sort_custom(func(a: Light3D,b: Light3D): return a.global_position.distance_squared_to(target)<b.global_position.distance_squared_to(target))
	var quality: String = active_profile.get("quality","balanced")
	var limit := 4 if quality=="fast" else (8 if quality=="high" else 6)
	var shadow_limit := 0 if quality=="fast" else (2 if quality=="high" else 1)
	var count := 0
	var shadows := 0
	for lamp in lights:
		var enabled := count<limit
		var shadow := enabled and bool(lamp.get_meta("fixture_shadow",false)) and shadows<shadow_limit
		lamp.visible = enabled
		lamp.shadow_enabled = shadow
		if enabled:
			count += 1
		if shadow:
			shadows += 1

func set_lighting_profile(profile: Dictionary) -> bool:
	if not Scenes.validate_lighting(profile):
		return false
	lighting_override = profile.duplicate(true)
	apply_lighting(lighting_override)
	changed.emit()
	return true

func reset_lighting_profile() -> void:
	lighting_override = {}
	apply_lighting(map_lighting)
	changed.emit()

func set_object_fixture(index: int, entry: Dictionary) -> bool:
	if index<0 or index>=object_data.size():
		return false
	if not entry.is_empty() and not Scenes.validate_fixture(entry):
		return false
	var wrapper := objects.get_child(index) as Node3D
	for child in wrapper.get_children():
		if child is Light3D:
			wrapper.remove_child(child)
			child.queue_free()
	if entry.is_empty():
		object_data[index].erase("light")
	else:
		object_data[index]["light"] = entry.duplicate(true)
		wrapper.add_child(make_fixture(entry))
	refresh_light_budget()
	changed.emit()
	return true

func update_camera() -> void:
	var a := deg_to_rad(yaw)
	var b := deg_to_rad(pitch)
	camera.position = target + Vector3(sin(a)*cos(b),sin(b),cos(a)*cos(b))*distance
	camera.look_at(target)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL if ortho else Camera3D.PROJECTION_PERSPECTIVE
	camera.size = distance*0.79
	refresh_light_budget()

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
		var head := camera.unproject_position(actor.position+Vector3.UP*actor.height)
		var h := maxf(28, feet.distance_to(head))
		var center := (feet+head)*0.5
		var rect := Rect2(center-Vector2(h*0.32,h*0.58),Vector2(h*0.64,h*1.16)).grow(8)
		var d := camera.position.distance_squared_to(actor.position)
		if rect.has_point(screen) and d < depth:
			best = actor
			depth = d
	return best

func add_actor(data: Dictionary, texture: Texture2D, imported_model: Node3D = null) -> Pawn:
	var actor := Pawn.new()
	layer.add_child(actor)
	actor.configure(data,texture if texture != null else DEMO,imported_model)
	return actor

func spawn(asset: String, tex: Texture2D, model_id: String = "", title: String = "") -> Pawn:
	if layer.get_child_count() >= Store.MAX_ACTORS:
		return null
	var candidates: Array[Vector2] = [Vector2(target.x,target.z),spawn_point]
	for row in range(-3,4):
		for col in range(-3,4):
			candidates.append(spawn_point+Vector2(col,row))
	var found := false
	var p := Vector2.ZERO
	for candidate in candidates:
		if not airport.can_walk(candidate):
			continue
		var occupied := false
		for child in layer.get_children():
			if Vector2(child.position.x,child.position.z).distance_to(candidate)<0.85:
				occupied = true
				break
		if not occupied:
			p = candidate
			found = true
			break
	if not found:
		return null
	var imported_model: Node3D = null
	if not model_id.is_empty():
		imported_model = Scenes.pawn_model(model_id)
		if imported_model == null:
			return null
	var actor := add_actor({"id":Store.unique_id(),"name":title.left(64) if not title.is_empty() else "Explorador %d" % (layer.get_child_count()+1),"asset":asset,"model":model_id,"x":p.x,"y":p.y},tex,imported_model)
	choose(actor)
	changed.emit()
	return actor

func actor_by_id(id: String) -> Pawn:
	for child in layer.get_children():
		var actor := child as Pawn
		if actor != null and actor.actor_id == id:
			return actor
	return null

func edit_selected(title: String,new_height: float,rotation: float,color: String) -> bool:
	if not is_instance_valid(selected) or title.strip_edges().is_empty():
		return false
	if not Store.finite_number(new_height) or not Store.finite_number(rotation) or not Color.html_is_valid(color) or color.length()!=7 or not color.begins_with("#"):
		return false
	selected.actor_name = title.strip_edges().left(64)
	selected.height = clampf(new_height,0.5,4.0)
	selected.heading = fposmod(rotation,360)
	selected.base_color = color
	selected.apply_style()
	selection_changed.emit(selected.actor_name)
	changed.emit()
	return true

func replace_actor(id: String,asset: String,tex: Texture2D,model_id: String = "") -> bool:
	var actor := actor_by_id(id)
	if actor == null or not Store.valid_asset(asset):
		return false
	var model: Node3D = null
	if not model_id.is_empty():
		model = Scenes.pawn_model(model_id)
		if model == null:
			return false
	elif tex == null:
		return false
	actor.asset = asset
	actor.model_id = model_id
	actor.set_visual(tex if tex != null else DEMO,model)
	choose(actor)
	changed.emit()
	return true

func remove_selected() -> bool:
	if not is_instance_valid(selected):
		return false
	reset_gesture()
	var actor := selected
	choose(null)
	layer.remove_child(actor)
	actor.queue_free()
	changed.emit()
	return true

func snapshot() -> Dictionary:
	var actors: Array = []
	for child in layer.get_children():
		actors.append(child.snapshot())
	return {"version":Store.VERSION,"background":"","objects":object_data.duplicate(true),"lighting_override":lighting_override.duplicate(true),"actors":actors,"camera":{"x":target.x,"y":target.z,"zoom":25.0/distance,"yaw":yaw,"pitch":pitch,"ortho":ortho}}

func restore(data: Dictionary) -> int:
	reset_gesture()
	choose(null)
	for actor in layer.get_children():
		layer.remove_child(actor)
		actor.queue_free()
	var saved_light: Variant = data.get("lighting_override",{})
	lighting_override = saved_light.duplicate(true) if saved_light is Dictionary and Scenes.validate_lighting(saved_light) else {}
	apply_lighting(map_lighting if lighting_override.is_empty() else lighting_override)
	var missing := restore_objects(data.get("objects",[]))
	for entry in data["actors"]:
		var tex: Texture2D = DEMO if entry["asset"] == "demo.png" else Store.texture(entry["asset"],SAVE_ROOT)
		var imported_model: Node3D = null
		var model_id: String = entry.get("model","")
		if not model_id.is_empty():
			imported_model = Scenes.pawn_model(model_id)
			if imported_model == null:
				missing += 1
		elif tex == null:
			missing += 1
		add_actor(entry,tex,imported_model)
	var c: Dictionary = data["camera"]
	target = Vector3(clampf(c["x"],-airport.limit.x,airport.limit.x),0,clampf(c["y"],-airport.limit.y,airport.limit.y))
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
			gesture_changed = true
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
			target.x = clampf(target.x,-airport.limit.x,airport.limit.x)
			target.z = clampf(target.z,-airport.limit.y,airport.limit.y)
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

func save_root() -> String:
	return SAVE_ROOT if map_id=="builtin" else Scenes.ROOT.path_join(map_id)

func switch_map(id: String) -> bool:
	var new_airport := Airport.new()
	var title := "Chronus Gate — Aeroporto"
	var spawn_at := Vector2(0,3)
	var lighting: Dictionary = {}
	if id=="builtin":
		new_airport.build()
	else:
		var manifest := Scenes.load_manifest(id)
		if manifest.is_empty():
			new_airport.free()
			return false
		lighting = manifest.get("lighting",{})
		title = manifest["name"]
		new_airport.limit = Vector2(manifest["bounds"][0],manifest["bounds"][1])
		spawn_at = Vector2(manifest["spawn"][0],manifest["spawn"][1])
		for item in manifest.get("boxes",[]):
			new_airport.box(Scenes.vector(item["position"]),Scenes.vector(item["size"]),Color.html(item["color"]),item.get("solid",false),item.get("glow",false))
		var encoded: String = manifest.get("glb","")
		if not encoded.is_empty():
			var model := Scenes.model(Marshalls.base64_to_raw(encoded))
			if model==null:
				new_airport.free()
				return false
			new_airport.add_child(model)
			if manifest.get("obstacles",[]).is_empty():
				auto_obstacles(model,Transform3D.IDENTITY,new_airport)
		for rect in manifest.get("obstacles",[]):
			new_airport.obstacles.append(Rect2(rect[0],rect[1],rect[2],rect[3]))
	reset_gesture()
	choose(null)
	remove_child(airport)
	airport.queue_free()
	airport = new_airport
	add_child(airport)
	map_id = id
	map_name = title
	spawn_point = spawn_at
	map_lighting = lighting.duplicate(true)
	lighting_override = {}
	apply_lighting(map_lighting)
	reset_view()
	return true

func auto_obstacles(node: Node3D,parent: Transform3D,level: Airport) -> void:
	var transform3 := parent*node.transform
	if node is MeshInstance3D and node.mesh!=null:
		var a: AABB = transform3*node.get_aabb()
		# Approximate only ground-level solid meshes, never floors/ceilings.
		if a.position.y<1.5 and a.end.y>0.45 and a.size.y>0.35 and a.size.x>0.05 and a.size.z>0.05:
			level.obstacles.append(Rect2(a.position.x,a.position.z,a.size.x,a.size.z))
	for child in node.get_children():
		if child is Node3D:
			auto_obstacles(child,transform3,level)

func restore_objects(entries: Variant) -> int:
	for child in objects.get_children():
		objects.remove_child(child)
		child.queue_free()
	object_data.clear()
	var missing := 0
	if not entries is Array:
		return 1
	for entry in entries.slice(0,32):
		if not entry is Dictionary or not Scenes.safe_id(entry.get("id")) or not entry.get("name") is String or not Scenes.numbers(entry.get("transform"),4,360):
			missing += 1
			continue
		var t: Array = entry["transform"]
		if t[3]<0.25 or t[3]>3 or absf(t[0])>40 or absf(t[1])>40:
			missing += 1
			continue
		var node := Scenes.object_model(entry["id"])
		if node==null:
			missing += 1
			continue
		var wrapper := Node3D.new()
		objects.add_child(wrapper)
		wrapper.add_child(node)
		var b := Scenes.bounds(node)
		node.position -= Vector3(b.get_center().x,b.position.y,b.get_center().z)
		object_data.append(entry.duplicate(true))
		apply_object(object_data.size()-1)
		var fixture: Variant = entry.get("light",{})
		if fixture is Dictionary and not fixture.is_empty() and Scenes.validate_fixture(fixture):
			wrapper.add_child(make_fixture(fixture))
		else:
			object_data[object_data.size()-1].erase("light")
	rebuild_object_obstacles()
	refresh_light_budget()
	return missing

func add_object(id: String,title: String) -> bool:
	if object_data.size()>=32:
		return false
	var model := Scenes.object_model(id)
	if model==null:
		return false
	var wrapper := Node3D.new()
	objects.add_child(wrapper)
	wrapper.add_child(model)
	var b := Scenes.bounds(model)
	model.position -= Vector3(b.get_center().x,b.position.y,b.get_center().z)
	object_data.append({"id":id,"name":title,"transform":[target.x,target.z,0.0,1.0]})
	apply_object(object_data.size()-1)
	rebuild_object_obstacles()
	changed.emit()
	return true

func apply_object(index: int) -> void:
	var node := objects.get_child(index) as Node3D
	var t: Array = object_data[index]["transform"]
	node.position = Vector3(t[0],0,t[1])
	node.rotation_degrees.y = t[2]
	node.scale = Vector3.ONE*float(t[3])

func edit_object(index: int,dx: float,dz: float,rotation: float,factor: float) -> void:
	if index<0 or index>=object_data.size():
		return
	var t: Array = object_data[index]["transform"]
	t[0] = clampf(t[0]+dx,-airport.limit.x,airport.limit.x)
	t[1] = clampf(t[1]+dz,-airport.limit.y,airport.limit.y)
	t[2] = fposmod(t[2]+rotation,360)
	t[3] = clampf(t[3]*factor,0.25,3)
	apply_object(index)
	rebuild_object_obstacles()
	refresh_light_budget()
	changed.emit()

func rebuild_object_obstacles() -> void:
	airport.object_obstacles.clear()
	for child in objects.get_children():
		var b := Scenes.bounds(child)
		if b.size.y>0.35:
			airport.object_obstacles.append(Rect2(b.position.x,b.position.z,b.size.x,b.size.z))
