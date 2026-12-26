extends SceneTree
const Main=preload("res://scenes/tabletop.tscn")
func _initialize()->void:call_deferred("run")
func fail(s:String)->void:
	printerr("ROTATION25D FAIL: ",s)
	quit(1)
func touch(v:Control,index:int,p:Vector2,pressed:bool)->void:
	var ev:=InputEventScreenTouch.new()
	ev.index=index;ev.position=p;ev.pressed=pressed
	v._gui_input(ev)
func drag(v:Control,index:int,p:Vector2)->void:
	var ev:=InputEventScreenDrag.new()
	ev.index=index;ev.position=p
	v._gui_input(ev)
func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.is_empty():fail("map required");return
	root.size=Vector2i(1280,720)
	var app:=Main.instantiate()
	root.add_child(app)
	await process_frame
	app.import_mode=7
	app.import_file(args[0])
	if not app.mode25:fail("import");return
	var view=app.map25
	var n=view.nav
	var p0:Vector2=view.pawns[0]["p"]
	var depth:float=n.depth_at(p0)
	var dims:=Vector2(n.dimensions)
	# Camera transforms are inverses at arbitrary angles and do not move actors.
	for step in [15.0,75.0,-225.0,45.0,180.0]:
		view.rotate_board(step)
		for q in [Vector2.ZERO,dims,Vector2(dims.x*.3,dims.y*.7),n.project(p0)]:
			if view.to_map(view.to_screen(q)).distance_to(q)>.01 or (view.content.transform*q).distance_to(view.to_screen(q))>.01:
				fail("transform/inverse");return
		if Vector2(view.pawns[0]["p"])!=p0 or not is_equal_approx(n.depth_at(p0),depth):
			fail("camera changed physical state");return
	view.reset_orientation()
	if absf(view.board_angle)>.0001:fail("reset");return
	view.rotate_menu.get_popup().id_pressed.emit(3)
	if absf(rad_to_deg(view.board_angle)-90.0)>0.01:fail("rotate menu");return
	view.choose(-1)
	var sprite:Sprite2D=view.pawns[0]["sprite"]
	var sprite_rect:=Rect2(sprite.position,Vector2(sprite.texture.get_size())*sprite.scale)
	var selected_ok:=false
	for fraction in [.3,.5,.7]:
		var q:=sprite_rect.position+sprite_rect.size*Vector2(.5,fraction)
		view.tap(view.to_screen(q))
		if view.selected==0:selected_ok=true;break
	if not selected_ok:fail("tap pawn after rotation");return
	var target:Variant=null
	for q in n.info["nav"]["waypoints"]:
		var pt:Vector2=n.vec(q)
		var uv:Vector2=n.project(pt)
		if pt.distance_to(p0)>2.0 and not sprite_rect.grow(20.0/view.zoom).has_point(uv) and n.ground_hit(uv)!=null:
			target=pt;break
	if target==null:fail("visible waypoint");return
	# User taps the rotated art, not an unrotated underlying collision plane.
	view.tap(view.to_screen(n.project(target)))
	if not view.moving or view.pawns[0]["path"].is_empty():fail("rotated route");return
	var route:PackedVector2Array=view.pawns[0]["path"]
	view.layers_menu.get_popup().id_pressed.emit(2)
	if not view.show_path or not view.layers_menu.get_popup().is_item_checked(2):
		fail("show path toggle");return
	view.toggle_path()
	if view.show_path or view.layers_menu.get_popup().is_item_checked(2) or view.pawns[0]["path"]!=route or not view.moving:
		fail("hide path changed route");return
	for i in range(400):
		view._process(.10)
		if not view.moving:break
	if view.moving or Vector2(view.pawns[0]["p"]).distance_to(target)>.5:
		fail("hidden trajectory prevented movement");return
	# Attempt a blocked cell through the rotated board; it must not issue a route.
	var blocked:Variant=null
	for i in range(n.grid.size()):
		if n.grid[i]==0 and n.ground_hit(n.project(n.point(i)))==null:
			blocked=n.point(i);break
	if blocked==null:fail("blocked fixture");return
	view.tap(view.to_screen(n.project(blocked)))
	if view.moving:fail("blocked tap started movement");return
	view.toggle_path()
	view.show_path=false
	view.load_view_prefs()
	if not view.show_path:fail("path preference not persisted");return
	view.toggle_path()
	# Model an actual two-finger twist: both pointers swing 90 degrees
	# about a common screen point. It must not issue an accidental map tap.
	view.reset_orientation()
	view.reset_view()
	var c:Vector2=view.view_center()
	touch(view,0,c+Vector2(-80,0),true)
	touch(view,1,c+Vector2(80,0),true)
	drag(view,0,c+Vector2(0,-80))
	drag(view,1,c+Vector2(0,80))
	if absf(rad_to_deg(view.board_angle)-90.0)>1.0:
		fail("twist gesture");return
	touch(view,0,c+Vector2(0,-80),false)
	touch(view,1,c+Vector2(0,80),false)
	if view.moving:fail("gesture issued route");return
	view.zoom_at(c,2.0)
	var d:=Vector2(35,20)
	var expected:Vector2=d.rotated(-view.board_angle)/view.zoom
	if view.screen_delta_to_map(d).distance_to(expected)>.001:
		fail("rotated pan");return
	view.reset_orientation()
	view.reset_view()
	if absf(view.board_angle)>.001 or view.center.distance_to(dims/2)>.01:
		fail("restore board");return
	print("ROTATION25D PASS: transform, rotated selection and movement, path toggle/persistence, twist, pan and reset.")
	quit(0)
