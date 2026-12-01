extends SceneTree
const Stage = preload("res://scripts/tabletop/world.gd")
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
const Groups = preload("res://scripts/tabletop/map_groups.gd")
const Campaign = preload("res://scripts/tabletop/campaign_files.gd")
const Store = preload("res://scripts/store.gd")
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var d := {"format":"virtual-tabletop","version":1,"name":"Teste","bounds":[8,6],"spawn":[0,2],"boxes":[{"position":[0,-0.2,0],"size":[16,0.4,12],"color":"#334455"},{"position":[2,1,0],"size":[1,2,2],"color":"#223344","solid":true}]}
	var ok := Scenes.validate_manifest(d) and not Scenes.validate_manifest({"version":2})
	ok = verify(not Scenes.glb_safe(PackedByteArray([1,2,3])), "scene check 11") and ok
	var warm := {"background_color":"#22151b","ambient_color":"#c09883","ambient_energy":0.55,"sun_color":"#ffad62","sun_energy":1.1,"sun_rotation_degrees":[-35,-50,0],"shadow_enabled":true,"shadow_max_distance":64,"local_lights":[{"position":[0,3,0],"color":"#ffb761","energy":0.8,"range":6}]}
	var lit := d.duplicate(true)
	lit["lighting"] = warm
	ok = verify(Scenes.validate_manifest(lit), "scene check 15") and ok
	for invalid in [null,[],{"sun_color":"bad"},{"sun_energy":-1},{"sun_energy":3},{"ambient_energy":"1"},{"shadow_enabled":1},{"shadow_max_distance":81},{"sun_rotation_degrees":[0,0]},{"local_lights":[{}, {}, {}, {}, {}]},{"local_lights":[{"position":[0,3,0],"color":"#ffffff","energy":1,"range":99}]},{"unexpected":true}]:
		var bad := d.duplicate(true)
		bad["lighting"] = invalid
		ok = verify(not Scenes.validate_manifest(bad), "scene check 19") and ok
	var lit_path := "user://sample_lighting.vscene"
	var lf := FileAccess.open(lit_path,FileAccess.WRITE)
	lf.store_string(JSON.stringify(lit))
	lf.close()
	var imported_lit := Scenes.import_map(lit_path)
	ok = verify(imported_lit.has("id"), "scene check 25") and ok
	var path := "user://sample.vscene"
	var f := FileAccess.open(path,FileAccess.WRITE)
	f.store_string(JSON.stringify(d))
	f.close()
	var imported := Scenes.import_map(path)
	ok = verify(imported.has("id"), "scene check 31") and ok
	if imported.has("id"):
		var stage := Stage.new()
		root.add_child(stage)
		ok = verify(stage.switch_map(imported["id"]), "scene check 35") and ok
		ok = verify(not stage.airport.can_walk(Vector2(2,0)), "scene check 36") and ok
		ok = verify(stage.airport.can_walk(Vector2(0,2)), "scene check 37") and ok
		ok = verify(stage.save_root()!=Stage.SAVE_ROOT, "scene check 38") and ok
		ok = verify(stage.spawn("demo.png",Stage.DEMO)!=null, "scene check 39") and ok
		if imported_lit.has("id"):
			ok = verify(stage.switch_map(imported_lit["id"]), "scene check 41") and ok
			ok = verify(stage.stage_sun.light_color.is_equal_approx(Color("#ffad62")), "scene check 42") and ok
			ok = verify(is_equal_approx(stage.stage_sun.light_energy,1.1), "scene check 43") and ok
			ok = verify(stage.stage_environment.background_color.is_equal_approx(Color("#22151b")), "scene check 44") and ok
			ok = verify(is_equal_approx(stage.stage_environment.ambient_light_energy,0.55), "scene check 45") and ok
			ok = verify(stage.stage_local_lights.get_child_count()==1, "scene check 46") and ok
			if stage.stage_local_lights.get_child_count()==1:
				var lamp := stage.stage_local_lights.get_child(0) as OmniLight3D
				ok = verify(lamp!=null and not lamp.shadow_enabled and is_equal_approx(lamp.omni_range,6), "scene check 49") and ok
			ok = verify(not stage.switch_map("missing_lighting_map"), "scene check 50") and ok
			ok = verify(stage.stage_sun.light_color.is_equal_approx(Color("#ffad62")), "scene check 51") and ok
			ok = verify(stage.switch_map(imported["id"]), "scene check 52") and ok
			ok = verify(stage.stage_sun.light_color.is_equal_approx(Color("#e3e7ff")), "scene check 53") and ok
			ok = verify(stage.stage_local_lights.get_child_count()==0, "scene check 54") and ok
			ok = verify(stage.switch_map(imported_lit["id"]), "scene check 55") and ok
			ok = verify(stage.switch_map("builtin"), "scene check 56") and ok
			ok = verify(stage.stage_environment.background_color.is_equal_approx(Color("#10121d")), "scene check 57") and ok
			ok = verify(stage.stage_local_lights.get_child_count()==0, "scene check 58") and ok
		var fixture := {"position":[0,3,0],"color":"#ffffff","energy":2.0,"range":8.0,"kind":"spot","rotation":[-90,0,0],"shadow":true}
		var inside := {"indoor":true,"ambient_energy":0.27,"quality":"high","local_lights":[fixture,fixture.duplicate(true),fixture.duplicate(true)]}
		ok = verify(Scenes.validate_lighting(inside) and stage.set_lighting_profile(inside), "scene check 61") and ok
		ok = verify(not stage.stage_sun.visible and not stage.stage_sun.shadow_enabled, "scene check 62") and ok
		ok = verify(stage.stage_local_lights.get_child_count()==3, "scene check 63") and ok
		var shadow_count := 0
		for lamp in stage.stage_local_lights.get_children():
			ok = verify(lamp is SpotLight3D, "scene check 66") and ok
			if lamp.shadow_enabled:
				shadow_count += 1
		ok = verify(shadow_count==2, "scene check 69") and ok
		var saved := stage.snapshot()
		ok = verify(Store.valid(saved), "scene check 71") and ok
		stage.reset_lighting_profile()
		stage.restore(saved)
		ok = verify(not stage.stage_sun.visible and stage.active_profile["quality"]=="high", "scene check 74") and ok
		inside["quality"]="fast"
		ok = verify(stage.set_lighting_profile(inside), "scene check 76") and ok
		for lamp in stage.stage_local_lights.get_children():
			ok = verify(not lamp.shadow_enabled, "scene check 78") and ok
		ok = verify(stage.switch_map(imported["id"]), "scene check 79") and ok
		ok = verify(stage.stage_sun.visible and stage.stage_local_lights.get_child_count()==0, "scene check 80") and ok
		var g := Groups.blank()
		ok = verify(Groups.create(g,"Complexo SCP") and Groups.add_tab(g,imported["id"],"Corredor"), "scene check 82") and ok
		ok = verify(not Groups.add_tab(g,imported["id"],"Duplicado"), "scene check 83") and ok
		var group_root := "user://test_groups_"+Store.unique_id()
		ok = verify(Groups.save_index(g,group_root) and JSON.stringify(Groups.load_index(group_root))==JSON.stringify(g), "scene check 85") and ok
		var bad_group := g.duplicate(true)
		bad_group["groups"][0]["tabs"].append({"id":"../bad","name":"Inválido"})
		ok = verify(not Groups.save_index(bad_group,group_root) and JSON.stringify(Groups.load_index(group_root))==JSON.stringify(g), "scene check 88") and ok
		stage.queue_free()
	ok = verify(test_campaign(d,lit), "campaign ZIP, order and rollback") and ok
	print("SCENE_SMOKE: ","PASS" if ok else "FAIL")
	quit(0 if ok else 1)

func verify(value: bool, label: String) -> bool:
	if not value:
		printerr("CHECK_FAILED: "+label)
	return value

func write_zip(path: String,entries: Dictionary) -> bool:
	var zip := ZIPPacker.new()
	if zip.open(path)!=OK:
		return false
	for name in entries:
		if zip.start_file(name)!=OK or zip.write_file(entries[name].to_utf8_buffer())!=OK or zip.close_file()!=OK:
			return false
	return zip.close()==OK

func test_campaign(first: Dictionary,second: Dictionary) -> bool:
	var a := first.duplicate(true)
	var b := second.duplicate(true)
	a["name"]="Corredor"
	b["name"]="Contenção"
	var path := "user://test_campaign.zip"
	if not write_zip(path,{"02/map.vscene":JSON.stringify(b),"01/map.vscene":JSON.stringify(a),"LEIA-ME.txt":"Teste"}):
		return false
	var original := Groups.load_index()
	var result := Campaign.import_pack(path,original)
	if result.has("error"):
		printerr(result["error"])
		return false
	var group := Groups.active_group(result["groups"])
	var ok: bool = group["tabs"].size()==2 and group["tabs"][0]["name"]=="Corredor" and group["tabs"][1]["name"]=="Contenção"
	var stage := Stage.new()
	root.add_child(stage)
	for tab in group["tabs"]:
		ok = stage.switch_map(tab["id"]) and ok
	stage.free()
	var native := "user://test_campaign.vcampaign"
	var a_text := JSON.stringify(a)
	var b_text := JSON.stringify(b)
	var manifest := {"format":"virtual-tabletop-campaign","version":1,"name":"Ordem definida","maps":[{"path":"b.vscene","sha256":Campaign.digest(b_text.to_utf8_buffer())},{"path":"a.vscene","sha256":Campaign.digest(a_text.to_utf8_buffer())}]}
	ok = write_zip(native,{"a.vscene":a_text,"b.vscene":b_text,"campaign.json":JSON.stringify(manifest)}) and ok
	var native_result := Campaign.import_pack(native,result["groups"])
	if native_result.has("error"):
		printerr(native_result["error"])
		return false
	ok = Groups.active_group(native_result["groups"])["tabs"][0]["name"]=="Contenção" and ok
	var before := Scenes.list_maps().size()
	var bad := "user://test_bad_campaign.zip"
	ok = write_zip(bad,{"01.vscene":a_text,"02.vscene":"invalid"}) and ok
	ok = Campaign.import_pack(bad,native_result["groups"]).has("error") and Scenes.list_maps().size()==before and ok
	ok = JSON.stringify(Groups.load_index())==JSON.stringify(native_result["groups"]) and ok
	ok = not Campaign.safe_name("../outside.vscene") and not Campaign.safe_name("/absolute.vscene") and ok
	return ok
