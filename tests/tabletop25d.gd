extends SceneTree
const Main=preload("res://scenes/tabletop.tscn")
const Files=preload("res://scripts/tabletop/map25d_files.gd")
const Scenes=preload("res://scripts/tabletop/scene_files.gd")
const Groups=preload("res://scripts/tabletop/map_groups.gd")
const Store=preload("res://scripts/store.gd")
func _initialize()->void:
	call_deferred("run")
func fail(s:String)->void:
	printerr("TABLETOP25D FAIL: ",s)
	quit(1)
func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.is_empty():fail("package argument missing");return
	var app:=Main.instantiate()
	root.add_child(app)
	await process_frame
	var old:String=app.stage.map_id
	app.import_mode=7
	app.import_file(args[0])
	await process_frame
	if not app.mode25 or not app.map25.visible or app.stage.visible or app.map25.pawns.size()!=1:
		fail("import/activation failed: "+app.status.text);return
	var id:String=app.active_map_id()
	if not Files.safe_id(id) or not app.all_maps().any(func(a:Dictionary):return a["id"]==id):
		fail("library entry missing");return
	if Files.load_manifest(id).is_empty():
		fail("manifest missing");return
	# Old saves omit visual_scale and remain loadable. New scale has an independent
	# persisted field, never mutates true height/footprint/route.
	var view=app.map25
	var old_height:float=view.pawns[0]["height"]
	var old_position:Vector2=view.pawns[0]["p"]
	var original_scale:float=view.pawns[0]["visual_scale"]
	var sprite:Sprite2D=view.pawns[0]["sprite"]
	var original_h:float=sprite.texture.get_height()*sprite.scale.y*view.zoom
	if original_scale<1.5 or original_h<26.0 or not view.adjust_pawn_scale(.25):
		fail("default readability/visual scale");return
	if view.pawns[0]["visual_scale"]<=original_scale or view.pawns[0]["height"]!=old_height or Vector2(view.pawns[0]["p"])!=old_position:
		fail("visual scaling mutated physical state");return
	var enlarged_scale:float=view.pawns[0]["visual_scale"]
	var enlarged_h:float=sprite.texture.get_height()*sprite.scale.y*view.zoom
	if enlarged_h<=original_h:
		fail("sprite geometry did not enlarge");return
	var legacy:Dictionary={"version":1,"pawns":[{"id":"legacy","name":"Legacy","asset":"demo.png","height":old_height,"color":"#75e8fb","p":[old_position.x,old_position.y]}]}
	if not view.valid_state(legacy):
		fail("legacy save rejected");return
	legacy["pawns"][0]["visual_scale"]=100.0
	if view.valid_state(legacy):
		fail("invalid visual scale accepted");return
	var n=app.map25.nav
	var spawn:Vector2=n.vec(n.info["spawn"])
	for q in n.info["nav"]["waypoints"]:
		var p:Vector2=n.vec(q)
		if n.project(p).distance_to(n.project(n.unproject(n.project(p))))>0.01 or n.route(spawn,p).is_empty():
			fail("projection or required route");return
	var occluded:=0
	var visible_ground:=0
	for j in range(n.rows):
		for i in range(n.cols):
			if n.grid[j*n.cols+i]==0:continue
			var p:Vector2=n.point(j*n.cols+i)
			if n.is_occluded(n.project(p),p,0,.16):occluded+=1
			elif n.ground_hit(n.project(p))!=null:visible_ground+=1
	if occluded<1 or visible_ground<10:
		fail("missing depth/visible samples");return
	var target:Vector2=n.vec(n.info["nav"]["waypoints"][-1])
	if not app.map25.move_selected(target):
		fail("could not move");return
	for i in range(240):
		app.map25._process(0.10)
		if not app.map25.moving:break
	var pos:Vector2=app.map25.pawns[0]["p"]
	if pos.distance_to(target)>.5 or app.map25.moving:
		fail("movement not complete");return
	var path:=Files.ROOT.path_join(id).path_join("beauty.png")
	app.import_mode=8
	app.import_file(path)
	if app.map25.pawns.size()!=2:
		fail("custom sprite failed");return
	app.map25.choose(0)
	if not app.map25.save_state():
		fail("save failed");return
	# actual UI group tab data is able to coexist with old 3D entries
	var candidate:Dictionary=app.group_data.duplicate(true)
	if not Groups.create(candidate,"Teste misto") or not Groups.add_tab(candidate,old,"Aeroporto") or not Groups.add_tab(candidate,id,"Pré-render") or not app.persist_groups(candidate):
		fail("mixed tab index failed");return
	app.activate_map(old)
	if app.mode25 or not app.stage.visible or app.stage.map_id!=old:
		fail("old map return failed");return
	app.activate_map(id)
	if not app.mode25 or app.map25.pawns.size()!=2 or Vector2(app.map25.pawns[0]["p"]).distance_to(pos)>.1 or not is_equal_approx(float(app.map25.pawns[0]["visual_scale"]),enlarged_scale):
		fail("2.5D persistence reopen failed");return
	if args.size()>1 and Files.import_pack(args[1]).has("id"):
		fail("invalid archive accepted");return
	print("TABLETOP25D PASS: import, ",visible_ground," visible and ",occluded," occluded samples; path, custom pawn, persisted positions, mixed tabs, 3D restore, visual scale.")
	quit(0)
