extends SceneTree
const Stage = preload("res://scripts/tabletop/world.gd")
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var d := {"format":"virtual-tabletop","version":1,"name":"Teste","bounds":[8,6],"spawn":[0,2],"boxes":[{"position":[0,-0.2,0],"size":[16,0.4,12],"color":"#334455"},{"position":[2,1,0],"size":[1,2,2],"color":"#223344","solid":true}]}
	var ok := Scenes.validate_manifest(d) and not Scenes.validate_manifest({"version":2})
	ok = ok and not Scenes.glb_safe(PackedByteArray([1,2,3]))
	var warm := {"background_color":"#22151b","ambient_color":"#c09883","ambient_energy":0.55,"sun_color":"#ffad62","sun_energy":1.1,"sun_rotation_degrees":[-35,-50,0],"shadow_enabled":true,"shadow_max_distance":64,"local_lights":[{"position":[0,3,0],"color":"#ffb761","energy":0.8,"range":6}]}
	var lit := d.duplicate(true)
	lit["lighting"] = warm
	ok = ok and Scenes.validate_manifest(lit)
	for invalid in [null,[],{"sun_color":"bad"},{"sun_energy":-1},{"sun_energy":3},{"ambient_energy":"1"},{"shadow_enabled":1},{"shadow_max_distance":81},{"sun_rotation_degrees":[0,0]},{"local_lights":[{}, {}, {}, {}, {}]},{"local_lights":[{"position":[0,3,0],"color":"#ffffff","energy":1,"range":99}]},{"unexpected":true}]:
		var bad := d.duplicate(true)
		bad["lighting"] = invalid
		ok = ok and not Scenes.validate_manifest(bad)
	var lit_path := "user://sample_lighting.vscene"
	var lf := FileAccess.open(lit_path,FileAccess.WRITE)
	lf.store_string(JSON.stringify(lit))
	lf.close()
	var imported_lit := Scenes.import_map(lit_path)
	ok = ok and imported_lit.has("id")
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
		if imported_lit.has("id"):
			ok = ok and stage.switch_map(imported_lit["id"])
			ok = ok and stage.stage_sun.light_color.is_equal_approx(Color("#ffad62"))
			ok = ok and is_equal_approx(stage.stage_sun.light_energy,1.1)
			ok = ok and stage.stage_environment.background_color.is_equal_approx(Color("#22151b"))
			ok = ok and is_equal_approx(stage.stage_environment.ambient_light_energy,0.55)
			ok = ok and stage.stage_local_lights.get_child_count()==1
			if stage.stage_local_lights.get_child_count()==1:
				var lamp := stage.stage_local_lights.get_child(0) as OmniLight3D
				ok = ok and lamp!=null and not lamp.shadow_enabled and is_equal_approx(lamp.omni_range,6)
			ok = ok and not stage.switch_map("missing_lighting_map")
			ok = ok and stage.stage_sun.light_color.is_equal_approx(Color("#ffad62"))
			ok = ok and stage.switch_map(imported["id"])
			ok = ok and stage.stage_sun.light_color.is_equal_approx(Color("#e3e7ff"))
			ok = ok and stage.stage_local_lights.get_child_count()==0
			ok = ok and stage.switch_map(imported_lit["id"])
			ok = ok and stage.switch_map("builtin")
			ok = ok and stage.stage_environment.background_color.is_equal_approx(Color("#10121d"))
			ok = ok and stage.stage_local_lights.get_child_count()==0
		stage.queue_free()
	print("SCENE_SMOKE: ","PASS" if ok else "FAIL")
	quit(0 if ok else 1)
