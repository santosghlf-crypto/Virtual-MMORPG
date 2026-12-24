extends SceneTree
const Stage = preload("res://scripts/tabletop/world.gd")
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
const Groups = preload("res://scripts/tabletop/map_groups.gd")
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size()!=1:
		quit(1)
		return
	var folder: String = args[0]
	var dir := DirAccess.open(folder)
	var stage := Stage.new()
	root.add_child(stage)
	var group := Groups.blank()
	Groups.create(group,"Containment Breach")
	var count := 0
	for sub in dir.get_directories():
		var path := folder.path_join(sub)
		var report: Variant = JSON.parse_string(FileAccess.get_file_as_string(path.path_join("report.json")))
		if not report is Dictionary:
			quit(1)
			return
		var imported := Scenes.import_map(path.path_join(report["file"]))
		if not imported.has("id") or not stage.switch_map(imported["id"]):
			print("FAIL import ",sub," ",imported)
			quit(1)
			return
		var spawn := Vector2(report["spawn"][0],report["spawn"][1])
		if not stage.airport.can_walk(spawn) or stage.stage_local_lights.get_child_count()!=int(report["lights"]) or stage.stage_sun.visible==bool(report["indoor"]):
			print("FAIL lighting/spawn ",sub)
			quit(1)
			return
		var start := Vector2i(spawn*2)
		var q: Array[Vector2i] = [start]
		var seen := {start:true}
		var cursor := 0
		while cursor<q.size():
			var p := q[cursor]
			cursor+=1
			for d in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
				var n: Vector2i = p+d
				if not seen.has(n) and stage.airport.can_walk(Vector2(n)*0.5):
					seen[n]=true
					q.append(n)
		for entry in report["waypoints"]:
			var pos := Vector2(entry["p"][0],entry["p"][1])
			var reached := false
			for cell in q:
				if (Vector2(cell)*0.5).distance_to(pos)<=0.85:
					reached=true
					break
			if not reached:
				print("FAIL route ",sub," ",entry)
				quit(1)
				return
		if not Groups.add_tab(group,imported["id"],report["name"]):
			quit(1)
			return
		count+=1
		print("BREACH MAP PASS ",sub," cells ",q.size())
		await process_frame
	if count!=10 or not Groups.valid(group):
		quit(1)
		return
	print("BREACH_CAMPAIGN: PASS")
	quit(0)
