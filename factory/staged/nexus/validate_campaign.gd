extends SceneTree
const Stage = preload("res://scripts/tabletop/world.gd")
const Campaign = preload("res://scripts/tabletop/campaign_files.gd")
const Groups = preload("res://scripts/tabletop/map_groups.gd")
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var args:=OS.get_cmdline_user_args()
	if args.size()!=1:
		quit(1)
		return
	var prior:=Groups.blank()
	if not Groups.create(prior,"Campanha anterior") or not Groups.add_tab(prior,"builtin","Aeroporto") or not Groups.save_index(prior):
		quit(1)
		return
	var result:=Campaign.import_pack(args[0],prior)
	if result.has("error") or result.get("count")!=4:
		printerr(result)
		quit(1)
		return
	var group:=Groups.active_group(result["groups"])
	if result["groups"]["groups"][0]!=prior["groups"][0] or Groups.load_index()!=result["groups"]:
		quit(1)
		return
	var stage:=Stage.new();root.add_child(stage)
	for i in range(4):
		var tab:Dictionary=group["tabs"][i]
		if tab["name"]!=["01 | Porto Orbital","02 | Distrito Comercial","03 | Centro Corporativo","04 | Subsolo Industrial"][i] or not stage.switch_map(tab["id"]) or not stage.airport.can_walk(stage.spawn_point) or stage.stage_sun.visible!=(i==0 or i==2):
			printerr("invalid tab or lighting",tab)
			quit(1)
			return
		print("NEXUS TAB PASS ",tab["name"]," sun=",stage.stage_sun.visible)
		await process_frame
	if not stage.switch_map(group["tabs"][0]["id"]) or not stage.stage_sun.visible:
		quit(1)
		return
	print("NEXUS CAMPAIGN PASS: four ordered tabs, exterior and interior lighting, prior group preserved")
	quit(0)
