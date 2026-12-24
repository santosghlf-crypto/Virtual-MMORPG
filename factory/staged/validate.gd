extends SceneTree
const Stage = preload("res://scripts/tabletop/world.gd")
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
func _initialize() -> void:
	call_deferred("run")
func fail(message: String) -> void:
	printerr("STAGED SCENE FAIL: ",message)
	quit(1)
func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size()!=1:
		fail("expected output directory")
		return
	var folder := args[0]
	var compiled: Variant = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("compiled.json")))
	if not compiled is Dictionary:
		fail("missing compiled blueprint")
		return
	var imported := Scenes.import_map(folder.path_join(compiled["slug"]+".vscene"))
	if not imported.has("id"):
		fail("real import failed")
		return
	var stage := Stage.new()
	root.add_child(stage)
	if not stage.switch_map(imported["id"]):
		fail("switch map failed")
		return
	var spawn := Vector2(compiled["spawn"][0],compiled["spawn"][1])
	if stage.stage_sun.visible==bool(compiled.get("indoor",true)) or stage.stage_local_lights.get_child_count()!=compiled["lights"].size() or not stage.airport.can_walk(spawn):
		fail("indoor lighting/spawn failed")
		return
	var start := Vector2i(spawn*4)
	var q: Array[Vector2i] = [start]
	var seen := {start:true}
	var cursor := 0
	while cursor<q.size():
		var p := q[cursor]
		cursor+=1
		for d in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			var n: Vector2i = p+d
			if not seen.has(n) and stage.airport.can_walk(Vector2(n)*0.25):
				seen[n]=true
				q.append(n)
	for w in compiled["waypoints"]:
		var target := Vector2i(Vector2(w["p"][0],w["p"][1])*4)
		if not seen.has(target):
			fail("unreachable waypoint "+w["id"])
			return
	for r in compiled["obstacles"]:
		if stage.airport.can_walk(Vector2(r[0]+r[2]/2,r[1]+r[3]/2)):
			fail("collision center walkable")
			return
	if not stage.switch_map("builtin") or not stage.stage_sun.visible:
		fail("failed to restore prior lighting")
		return
	print("STAGED SCENE PASS: ",compiled["waypoints"].size()," room waypoints; ",q.size()," reachable cells; ",compiled["obstacles"].size()," obstacle centers; ",compiled["lights"].size()," fixtures")
	quit(0)
