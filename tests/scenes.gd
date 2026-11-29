extends SceneTree
const Stage = preload("res://scripts/tabletop/world.gd")
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var d := {"format":"virtual-tabletop","version":1,"name":"Teste","bounds":[8,6],"spawn":[0,2],"boxes":[{"position":[0,-0.2,0],"size":[16,0.4,12],"color":"#334455"},{"position":[2,1,0],"size":[1,2,2],"color":"#223344","solid":true}]}
	var ok := Scenes.validate_manifest(d) and not Scenes.validate_manifest({"version":2})
	ok = ok and not Scenes.glb_safe(PackedByteArray([1,2,3]))
	var path := "user://sample.vscene"
	var f := FileAccess.open(path,FileAccess.WRITE)
	f.store_string(JSON.stringify(d))
	f.close()
	var imported := Scenes.import_map(path)
	ok = ok and imported.has("id")
	if imported.has("id"):
		var stage := Stage.new()
		root.add_child(stage)
		ok = ok and stage.switch_map(imported["id"])
		ok = ok and not stage.airport.can_walk(Vector2(2,0))
		ok = ok and stage.airport.can_walk(Vector2(0,2))
		ok = ok and stage.save_root()!=Stage.SAVE_ROOT
		ok = ok and stage.spawn("demo.png",Stage.DEMO)!=null
		stage.queue_free()
	print("SCENE_SMOKE: ","PASS" if ok else "FAIL")
	quit(0 if ok else 1)
