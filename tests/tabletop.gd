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
	ok = ok and stage.edit_selected("Capitao",2.75,45,"#4d87bc")
	ok = ok and is_equal_approx(actor.height,2.75)
	var data := stage.snapshot()
	var invalid := data.duplicate(true)
	invalid["actors"][0]["model"] = "../invalid"
	ok = ok and not Store.valid(invalid)
	invalid = data.duplicate(true)
	invalid["actors"][0]["height"] = 99
	ok = ok and not Store.valid(invalid)
	ok = ok and Store.valid(data)
	var path := "user://tabletop_test_"+Store.unique_id()
	ok = ok and Store.save_stage(data,path)==OK
	ok = ok and stage.restore(Store.load_stage(path)["data"])==0
	ok = ok and stage.layer.get_child_count()==1
	var restored := stage.layer.get_child(0)
	ok = ok and restored.actor_name=="Capitao" and is_equal_approx(restored.height,2.75)
	ok = ok and is_equal_approx(restored.heading,45) and restored.base_color=="#4d87bc"
	# A small self-contained GLB fixture: actual export, import, reuse and replacement.
	var fixture := Node3D.new()
	var mesh := MeshInstance3D.new()
	mesh.mesh = BoxMesh.new()
	fixture.add_child(mesh)
	mesh.owner = fixture
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var export_err := doc.append_from_scene(fixture,state)
	var model_path := "user://miniature_fixture.glb"
	if export_err==OK:
		export_err = doc.write_to_filesystem(state,model_path)
	fixture.free()
	ok = ok and export_err==OK
	var Scenes = preload("res://scripts/tabletop/scene_files.gd")
	var imported := Scenes.import_pawn_model(model_path) if export_err==OK else {}
	ok = ok and imported.has("id")
	if imported.has("id"):
		var actor_id: String = restored.actor_id
		ok = ok and stage.replace_actor(actor_id,"demo.png",Stage.DEMO,imported["id"])
		ok = ok and restored.visual_is_model
		ok = ok and is_equal_approx(restored.visual.rotation_degrees.y,45)
		var model_data := stage.snapshot()
		ok = ok and Store.save_stage(model_data,path)==OK
		ok = ok and stage.restore(Store.load_stage(path)["data"])==0
		var model_actor := stage.actor_by_id(actor_id)
		ok = ok and model_actor!=null and model_actor.visual_is_model and model_actor.model_id==imported["id"]
		ok = ok and stage.spawn("demo.png",Stage.DEMO,imported["id"],"Outro")!=null
		ok = ok and stage.remove_selected() and stage.layer.get_child_count()==1
	stage.toggle_projection()
	ok = ok and stage.camera.projection==Camera3D.PROJECTION_PERSPECTIVE
	stage.queue_free()
	print("TABLETOP_SMOKE: ","PASS" if ok else "FAIL")
	quit(0 if ok else 1)
