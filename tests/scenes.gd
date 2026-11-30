extends SceneTree
const Stage = preload("res://scripts/tabletop/world.gd")
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
const Groups = preload("res://scripts/tabletop/map_groups.gd")
const Store = preload("res://scripts/store.gd")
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
		var fixture := {"position":[0,3,0],"color":"#ffffff","energy":2.0,"range":8.0,"kind":"spot","rotation":[-90,0,0],"shadow":true}
		var inside := {"indoor":true,"ambient_energy":0.27,"quality":"high","local_lights":[fixture,fixture.duplicate(true),fixture.duplicate(true)]}
		ok = ok and Scenes.validate_lighting(inside) and stage.set_lighting_profile(inside)
		ok = ok and not stage.stage_sun.visible and not stage.stage_sun.shadow_enabled
		ok = ok and stage.stage_local_lights.get_child_count()==3
		var shadow_count := 0
		for lamp in stage.stage_local_lights.get_children():
			ok = ok and lamp is SpotLight3D
			if lamp.shadow_enabled:
				shadow_count += 1
		ok = ok and shadow_count==2
		var saved := stage.snapshot()
		ok = ok and Store.valid(saved)
		stage.reset_lighting_profile()
		stage.restore(saved)
		ok = ok and not stage.stage_sun.visible and stage.active_profile["quality"]=="high"
		inside["quality"]="fast"
		ok = ok and stage.set_lighting_profile(inside)
		for lamp in stage.stage_local_lights.get_children():
			ok = ok and not lamp.shadow_enabled
		ok = ok and stage.switch_map(imported["id"])
		ok = ok and stage.stage_sun.visible and stage.stage_local_lights.get_child_count()==0
		var g := Groups.blank()
		ok = ok and Groups.create(g,"Complexo SCP") and Groups.add_tab(g,imported["id"],"Corredor")
		ok = ok and not Groups.add_tab(g,imported["id"],"Duplicado")
		var group_root := "user://test_groups_"+Store.unique_id()
		ok = ok and Groups.save_index(g,group_root) and Groups.load_index(group_root)==g
		var bad_group := g.duplicate(true)
		bad_group["groups"][0]["tabs"].append({"id":"../bad","name":"Inválido"})
		ok = ok and not Groups.save_index(bad_group,group_root) and Groups.load_index(group_root)==g
		stage.queue_free()
	print("SCENE_SMOKE: ","PASS" if ok else "FAIL")
	quit(0 if ok else 1)
