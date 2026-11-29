extends SceneTree
const Stage = preload("res://scripts/tabletop/world.gd")
const Store = preload("res://scripts/store.gd")

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var stage := Stage.new()
	root.add_child(stage)
	var ok := stage.airport.obstacles.size()>10
	ok = ok and stage.airport.can_walk(Vector2(0,3))
	ok = ok and not stage.airport.can_walk(Vector2(10,-1.7))
	var p := stage.airport.move_clear(Vector2(10,0),Vector2(10,-4))
	ok = ok and p.y > -1.0
	var actor := stage.spawn("demo.png",Stage.DEMO)
	ok = ok and actor != null
	var data := stage.snapshot()
	ok = ok and Store.valid(data)
	var path := "user://tabletop_test_"+Store.unique_id()
	ok = ok and Store.save_stage(data,path)==OK
	ok = ok and stage.restore(Store.load_stage(path)["data"])==0
	ok = ok and stage.layer.get_child_count()==1
	stage.toggle_projection()
	ok = ok and stage.camera.projection==Camera3D.PROJECTION_PERSPECTIVE
	stage.queue_free()
	print("TABLETOP_SMOKE: ","PASS" if ok else "FAIL")
	quit(0 if ok else 1)
