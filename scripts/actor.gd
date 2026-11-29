extends Node2D

var actor_id: String
var actor_name: String
var asset: String
var selected := false
var sprite: Sprite2D
var bounds := Rect2(-48, -96, 96, 96)

func configure(data: Dictionary, texture: Texture2D) -> void:
	actor_id = data["id"]
	actor_name = data["name"]
	asset = data["asset"]
	position = Vector2(float(data["x"]), float(data["y"]))
	sprite = Sprite2D.new()
	sprite.texture = texture
	if texture != null:
		var size := texture.get_size()
		var ratio := minf(168.0 / size.y, 220.0 / size.x)
		sprite.scale = Vector2.ONE * ratio
		sprite.offset = Vector2(0, -size.y * 0.5)
		var scaled := size * ratio
		bounds = Rect2(Vector2(-scaled.x * 0.5, -scaled.y), scaled)
	add_child(sprite)
	queue_redraw()

func set_selected(value: bool) -> void:
	selected = value
	queue_redraw()

func hit(world: Vector2) -> bool:
	return bounds.grow(12.0).has_point(to_local(world))

func snapshot() -> Dictionary:
	return {"id": actor_id, "name": actor_name, "asset": asset, "x": position.x, "y": position.y}

func _draw() -> void:
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1, 0.32))
	draw_circle(Vector2.ZERO, 42.0, Color(0, 0, 0, 0.42))
	if selected:
		draw_arc(Vector2.ZERO, 47.0, 0, TAU, 48, Color("#d7bb83"), 5.0, true)
	draw_set_transform(Vector2.ZERO)
	if sprite != null and sprite.texture == null:
		draw_rect(bounds, Color("#594751"))
		draw_line(bounds.position, bounds.end, Color("#d7bb83"), 3)
