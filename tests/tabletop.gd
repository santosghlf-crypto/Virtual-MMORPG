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
		ok = ok and restored.visual_is_model and not restored.visual_is_flat_card
		ok = ok and is_equal_approx(restored.visual.rotation_degrees.y,45)
		var model_data := stage.snapshot()
		ok = ok and Store.save_stage(model_data,path)==OK
		ok = ok and stage.restore(Store.load_stage(path)["data"])==0
		var model_actor := stage.actor_by_id(actor_id)
		ok = ok and model_actor!=null and model_actor.visual_is_model and model_actor.model_id==imported["id"]
		ok = ok and stage.spawn("demo.png",Stage.DEMO,imported["id"],"Outro")!=null
		ok = ok and stage.remove_selected() and stage.layer.get_child_count()==1
	# A reusable illustrated GLB is an upright card, not a volumetric pawn.
	var flat_fixture := Node3D.new()
	var flat_mesh := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(0.94,2.05)
	flat_mesh.mesh = quad
	flat_fixture.add_child(flat_mesh)
	flat_mesh.owner = flat_fixture
	var flat_doc := GLTFDocument.new()
	var flat_state := GLTFState.new()
	var flat_err := flat_doc.append_from_scene(flat_fixture,flat_state)
	var flat_path := "user://miniature_flat_fixture.glb"
	if flat_err==OK:
		flat_err = flat_doc.write_to_filesystem(flat_state,flat_path)
	flat_fixture.free()
	var flat_import := Scenes.import_pawn_model(flat_path) if flat_err==OK else {}
	ok = ok and flat_import.has("id")
	if flat_import.has("id"):
		var card := stage.spawn("demo.png",Stage.DEMO,flat_import["id"],"Agente")
		ok = ok and card!=null and card.visual_is_flat_card
		if card!=null:
			var test_camera := Camera3D.new()
			root.add_child(test_camera)
			test_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
			for yaw in [0.0,90.0,180.0,270.0]:
				test_camera.rotation_degrees = Vector3(-35,yaw,0)
				card.update_card_facing(test_camera)
				var facing := card.visual.global_basis.z.normalized()
				var target := test_camera.global_basis.z
				target.y = 0
				ok = ok and facing.dot(target.normalized()) > 0.999
			test_camera.projection = Camera3D.PROJECTION_PERSPECTIVE
			test_camera.global_position = card.global_position + Vector3(5,3,0)
			card.update_card_facing(test_camera)
			ok = ok and card.visual.global_basis.z.normalized().dot(Vector3.RIGHT) > 0.999
			test_camera.free()
			var card_id: String = card.actor_id
			var card_data := stage.snapshot()
			ok = ok and Store.save_stage(card_data,path)==OK
			ok = ok and stage.restore(Store.load_stage(path)["data"])==0
			var saved_card := stage.actor_by_id(card_id)
			ok = ok and saved_card!=null and saved_card.visual_is_flat_card and saved_card.model_id==flat_import["id"]
	# PNG library entries must reuse the existing asset across stage instances.
	var source := Image.create(32,64,false,Image.FORMAT_RGBA8)
	source.fill(Color(0.2,0.4,0.6,0.5))
	var source_path := "user://sprite_fixture_"+Store.unique_id()+".png"
	ok = ok and source.save_png(source_path)==OK
	var sprite_import := Store.import_image(source_path,false,Stage.SAVE_ROOT)
	ok = ok and sprite_import.has("asset")
	if sprite_import.has("asset"):
		var asset: String = sprite_import["asset"]
		var saved := Scenes.save_pawn_sprite(asset,"Agente PNG",Stage.SAVE_ROOT)
		ok = ok and saved.get("asset")==asset
		var found := false
		for entry in Scenes.list_pawn_sprites(Stage.SAVE_ROOT):
			if entry["asset"]==asset and entry["name"]=="Agente PNG":
				found = true
		ok = ok and found
		ok = ok and Scenes.save_pawn_sprite("../invalid.png","Bad",Stage.SAVE_ROOT).has("error")
		var tex := Store.texture(asset,Stage.SAVE_ROOT)
		ok = ok and tex!=null
		var sprite_actor := stage.spawn(asset,tex,"","Agente PNG")
		ok = ok and sprite_actor!=null and not sprite_actor.visual_is_model
		if sprite_actor!=null:
			var sprite_id: String = sprite_actor.actor_id
			var sprite_data := stage.snapshot()
			ok = ok and Store.save_stage(sprite_data,path)==OK
			ok = ok and stage.restore(Store.load_stage(path)["data"])==0
			var restored_sprite := stage.actor_by_id(sprite_id)
			ok = ok and restored_sprite!=null and restored_sprite.asset==asset and not restored_sprite.visual_is_model
			stage.choose(restored_sprite)
			ok = ok and stage.remove_selected()
			var second_stage := Stage.new()
			root.add_child(second_stage)
			var reused := second_stage.spawn(asset,Store.texture(asset,Stage.SAVE_ROOT),"","Agente PNG")
			ok = ok and reused!=null and not reused.visual_is_model
			second_stage.queue_free()
		var still_saved := false
		for entry in Scenes.list_pawn_sprites(Stage.SAVE_ROOT):
			if entry["asset"]==asset:
				still_saved = true
		ok = ok and still_saved
	stage.toggle_projection()
	ok = ok and stage.camera.projection==Camera3D.PROJECTION_PERSPECTIVE
	stage.queue_free()
	print("TABLETOP_SMOKE: ","PASS" if ok else "FAIL")
	quit(0 if ok else 1)
