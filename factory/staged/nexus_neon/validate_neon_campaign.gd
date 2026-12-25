extends SceneTree
const Stage=preload("res://scripts/tabletop/world.gd")
const Campaign=preload("res://scripts/tabletop/campaign_files.gd")
const Groups=preload("res://scripts/tabletop/map_groups.gd")
func _initialize()->void:
	call_deferred("run")
func run()->void:
	var a:=OS.get_cmdline_user_args()
	if a.size()!=1:
		quit(1)
		return
	var previous:=Groups.blank()
	if not Groups.create(previous,"Campanha anterior") or not Groups.add_tab(previous,"builtin","Aeroporto") or not Groups.save_index(previous):
		quit(1)
		return
	var result:=Campaign.import_pack(a[0],previous)
	if result.has("error") or result.get("count")!=1:
		printerr(result)
		quit(1)
		return
	var group:=Groups.active_group(result["groups"])
	if result["groups"]["groups"][0]!=previous["groups"][0] or Groups.load_index()!=result["groups"]:
		quit(1)
		return
	var stage:=Stage.new();root.add_child(stage)
	var tab:Dictionary=group["tabs"][0]
	if tab["name"]!="Nexus | Distrito Neon" or not stage.switch_map(tab["id"]) or not stage.airport.can_walk(stage.spawn_point) or not stage.stage_sun.visible:
		quit(1)
		return
	print("NEON CAMPAIGN PASS: one pilot tab, previous group preserved")
	quit(0)
