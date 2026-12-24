extends SceneTree
const Stage = preload("res://scripts/tabletop/world.gd")
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		quit(1)
		return
	var folder: String = args[0]
	var imported := Scenes.import_map(folder.path_join("SCP_Setor_C_Expandido.vscene"))
	if not imported.has("id"):
		print("SCP_C_IMPORT: FAIL ", imported)
		quit(1)
		return
	var stage := Stage.new()
	root.add_child(stage)
	if not stage.switch_map(imported["id"]):
		print("SCP_C_IMPORT: FAIL switch")
		quit(1)
		return
	var ok := stage.stage_local_lights.get_child_count() == 4
	ok = ok and stage.airport.can_walk(Vector2(0,31))
	ok = ok and not stage.airport.can_walk(Vector2(0,-11.9))
	var report: Variant = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("report.json")))
	if not report is Dictionary:
		quit(1)
		return
	# Traverse the actual engine collision map at 0.5 m intervals.
	var queue: Array[Vector2i] = [Vector2i(0,62)]
	var seen := {Vector2i(0,62):true}
	var cursor := 0
	while cursor < queue.size():
		var p := queue[cursor]
		cursor += 1
		for delta in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			var q: Vector2i = p + delta
			if not seen.has(q) and stage.airport.can_walk(Vector2(q)*0.5):
				seen[q] = true
				queue.append(q)
	for entry in report["waypoints"]:
		var target := Vector2(entry["p"][0],entry["p"][1])
		var reached := false
		for q in queue:
			if (Vector2(q)*0.5).distance_to(target) <= 0.85:
				reached = true
				break
		if not reached:
			print("Unreachable: ",entry["name"])
			ok = false
	print("SCP_C engine reachable grid cells: ",queue.size())
	print("SCP_C_IMPORT: ","PASS" if ok else "FAIL")
	stage.queue_free()
	quit(0 if ok else 1)
