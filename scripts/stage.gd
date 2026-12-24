extends Node2D
## World coordinates are screen-like XY. The actors sort by their foot position.
signal changed
signal selection_changed(title: String)
const Actor = preload("res://scripts/actor.gd")
const Store = preload("res://scripts/store.gd")

var camera: Camera2D
var backdrop: Sprite2D
var layer: Node2D
var background_asset := ""
var selected: Actor
var editing := true
var touches: Dictionary = {}
var drag_actor: Actor
var drag_start := Vector2.ZERO
var drag_offset := Vector2.ZERO
var dragging := false
var multi := false
var gesture_changed := false
var mouse_down := false

func _ready() -> void:
	backdrop = Sprite2D.new()
	backdrop.z_index = -1
	add_child(backdrop)
	layer = Node2D.new()
	layer.y_sort_enabled = true
	add_child(layer)
	camera = Camera2D.new()
	add_child(camera)
	camera.make_current()

func _draw() -> void:
	# Grid is only shown on an empty stage.
	if backdrop != null and backdrop.texture != null:
		return
	for i in range(-24, 25):
		var v := float(i * 64)
		draw_line(Vector2(v, -1536), Vector2(v, 1536), Color(0.12, 0.15, 0.19, 0.5), 1)
		draw_line(Vector2(-1536, v), Vector2(1536, v), Color(0.12, 0.15, 0.19, 0.5), 1)

func world_at(screen: Vector2) -> Vector2:
	return get_global_transform_with_canvas().affine_inverse() * screen

func set_background(asset: String, texture: Texture2D) -> void:
	background_asset = asset
	backdrop.texture = texture
	if texture != null:
		backdrop.scale = Vector2.ONE * minf(1.0, 1800.0 / maxf(texture.get_width(), texture.get_height()))
	queue_redraw()

func add_actor(data: Dictionary, texture: Texture2D) -> Actor:
	var actor := Actor.new()
	layer.add_child(actor)
	actor.configure(data, texture)
	return actor

func choose(actor: Actor) -> void:
	if is_instance_valid(selected):
		selected.set_selected(false)
	selected = actor
	if is_instance_valid(actor):
		actor.set_selected(editing)
		selection_changed.emit(actor.actor_name)
	else:
		selection_changed.emit("Nenhum personagem selecionado")

func pick(world: Vector2) -> Actor:
	var best: Actor
	for actor in layer.get_children():
		if actor.hit(world) and (best == null or actor.position.y >= best.position.y):
			best = actor
	return best

func snapshot() -> Dictionary:
	var actors: Array = []
	for actor in layer.get_children():
		actors.append(actor.snapshot())
	return {"version": Store.VERSION, "background": background_asset, "actors": actors, "camera": {"x": camera.position.x, "y": camera.position.y, "zoom": camera.zoom.x}}

func restore(data: Dictionary) -> int:
	reset_gesture()
	choose(null)
	for actor in layer.get_children():
		layer.remove_child(actor)
		actor.queue_free()
	var missing := 0
	var bg: String = data["background"]
	var tex: Texture2D = Store.texture(bg) if not bg.is_empty() else null
	if not bg.is_empty() and tex == null:
		missing += 1
	set_background(bg, tex)
	for entry in data["actors"]:
		var t := Store.texture(entry["asset"])
		if t == null:
			missing += 1
		add_actor(entry, t)
	var c: Dictionary = data["camera"]
	camera.position = Vector2(float(c["x"]), float(c["y"]))
	camera.zoom = Vector2.ONE * float(c["zoom"])
	camera.force_update_scroll()
	return missing

func set_editing(value: bool) -> void:
	reset_gesture()
	editing = value
	if is_instance_valid(selected):
		selected.set_selected(value)

func reset_view() -> void:
	camera.position = Vector2.ZERO
	camera.zoom = Vector2.ONE
	camera.force_update_scroll()
	changed.emit()

func zoom_at(factor: float, point: Vector2) -> void:
	var before := world_at(point)
	camera.zoom = Vector2.ONE * clampf(camera.zoom.x * factor, 0.25, 4.0)
	camera.force_update_scroll()
	camera.position += before - world_at(point)
	camera.force_update_scroll()

func focus_actor(actor: Actor) -> void:
	if is_instance_valid(actor):
		camera.position = actor.position + Vector2(0, -60)
		camera.force_update_scroll()
		changed.emit()

func start_single(point: Vector2, double_tap: bool) -> void:
	drag_start = point
	dragging = false
	drag_actor = null
	var target := pick(world_at(point))
	if double_tap and target != null:
		focus_actor(target)
		return
	if editing and target != null and target == selected:
		drag_actor = target
		drag_offset = target.position - world_at(point)
	if editing:
		choose(target)

func move_single(point: Vector2, relative: Vector2, desktop: bool = false) -> void:
	if not dragging and point.distance_to(drag_start) < 12.0:
		return
	dragging = true
	if editing and is_instance_valid(drag_actor):
		drag_actor.position = world_at(point) + drag_offset
		gesture_changed = true
	elif desktop and drag_actor == null:
		camera.position -= relative / camera.zoom
		camera.force_update_scroll()
		gesture_changed = true

func move_touch(index: int, point: Vector2) -> void:
	if not touches.has(index):
		return
	var previous: Vector2 = touches[index]
	if touches.size() == 2:
		var other := Vector2.ZERO
		for key in touches:
			if key != index:
				other = touches[key]
		var old_center := (previous + other) * 0.5
		var center := (point + other) * 0.5
		var distance := previous.distance_to(other)
		camera.position -= (center - old_center) / camera.zoom
		camera.force_update_scroll()
		if distance > 8.0:
			zoom_at(point.distance_to(other) / distance, center)
		gesture_changed = true
	elif touches.size() == 1 and not multi:
		move_single(point, point - previous)
	touches[index] = point

func finish_touch(index: int) -> void:
	touches.erase(index)
	if touches.is_empty():
		reset_gesture()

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
	# Capture only gestures that started on the stage, even if they end over UI.
	if event is InputEventScreenDrag and touches.has(event.index):
		move_touch(event.index, event.position)
		get_viewport().set_input_as_handled()
	elif event is InputEventScreenTouch and not event.pressed and touches.has(event.index):
		finish_touch(event.index)
		get_viewport().set_input_as_handled()
	elif not OS.has_feature("mobile") and mouse_down:
		if event is InputEventMouseMotion:
			move_single(event.position, event.relative, true)
			get_viewport().set_input_as_handled()
		elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and not event.pressed:
			reset_gesture()
			get_viewport().set_input_as_handled()

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and event.pressed:
		touches[event.index] = event.position
		if touches.size() == 1:
			start_single(event.position, event.double_tap)
		else:
			multi = true
			drag_actor = null
		get_viewport().set_input_as_handled()
	elif not OS.has_feature("mobile") and event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_LEFT:
			mouse_down = true
			start_single(event.position, event.double_click)
		elif event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			zoom_at(1.12 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0 / 1.12, event.position)
			changed.emit()
