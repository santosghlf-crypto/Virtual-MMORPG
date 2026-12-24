extends SceneTree
const Stage = preload("res://scripts/tabletop/world.gd")
const Campaign = preload("res://scripts/tabletop/campaign_files.gd")
const Groups = preload("res://scripts/tabletop/map_groups.gd")
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
func _initialize() -> void:
	call_deferred("run")
func fail(message: String) -> void:
	printerr("STAGED CAMPAIGN FAIL: ",message)
	quit(1)
func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size()!=1:
		fail("expected campaign path")
		return
	var prior := Groups.blank()
	if not Groups.create(prior,"Campanha anterior") or not Groups.add_tab(prior,"builtin","Aeroporto") or not Groups.save_index(prior):
		fail("test setup")
		return
	var result := Campaign.import_pack(args[0],prior)
	if result.has("error") or result.get("count")!=3:
		fail("actual campaign import failed: "+str(result.get("error","wrong count")))
		return
	var group := Groups.active_group(result["groups"])
	if result["groups"]["groups"][0]!=prior["groups"][0] or group["tabs"].size()!=3 or group["tabs"][0]["id"]!=result["first"] or Groups.load_index()!=result["groups"]:
		fail("prior campaign or persisted tab index changed")
		return
	var stage := Stage.new()
	root.add_child(stage)
	var expected := ["01 | Entrada e segurança","02 | Laboratório C-07","03 | Contenção pesada"]
	for i in range(3):
		var tab: Dictionary = group["tabs"][i]
		if tab["name"]!=expected[i] or not stage.switch_map(tab["id"]) or not stage.airport.can_walk(stage.spawn_point):
			fail("tab order or switch failed "+str(tab))
			return
		if stage.stage_sun.visible or stage.stage_local_lights.get_child_count()<6:
			fail("indoor lighting missing "+str(tab))
			return
		print("CAMPAIGN TAB PASS: ",tab["name"]," ",stage.stage_local_lights.get_child_count()," fixtures")
		await process_frame
	if not stage.switch_map(group["tabs"][0]["id"]):
		fail("reverse switch failed")
		return
	print("STAGED CAMPAIGN PASS: 3 ordered tabs, prior group preserved, reverse switch passed")
	quit(0)
