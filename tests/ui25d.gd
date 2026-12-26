extends SceneTree
const Main=preload("res://scenes/tabletop.tscn")
const Groups=preload("res://scripts/tabletop/map_groups.gd")
func _initialize()->void:call_deferred("run")
func fail(s:String)->void:
	printerr("UI25D FAIL: ",s)
	quit(1)
func frame()->void:
	for i in range(4):await process_frame
func inside(c:Control,bounds:Rect2)->bool:
	var r:=c.get_global_rect()
	return bounds.grow(1.0).encloses(r)
func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.is_empty():fail("map required");return
	root.size=Vector2i(1280,720)
	var app:=Main.instantiate()
	root.add_child(app)
	await frame()
	var old:String=app.active_map_id()
	app.import_mode=7
	app.import_file(args[0])
	await frame()
	if not app.mode25 or app.scene_mode.text!="MESA 2.5D" or app.scene_title.text!=app.map25.map_name:
		fail("scene identity");return
	for i in range(3,6):
		if not app.view_menu.get_popup().is_item_disabled(i):
			fail("3D command exposed on 2.5D");return
	var view=app.map25
	var old_scale:float=view.pawns[0]["visual_scale"]
	if not view.adjust_pawn_scale(.25) or view.scale_label.text!="%d%%"%roundi((old_scale+.25)*100):
		fail("live pawn scale");return
	var data:Dictionary=app.group_data.duplicate(true)
	if not Groups.create(data,"Campanha UI") or not Groups.add_tab(data,old,"Aeroporto") or not Groups.add_tab(data,app.active_map_id(),"Sietch Aurum") or not app.persist_groups(data):
		fail("tabs");return
	for dimensions in [Vector2i(1280,720),Vector2i(1600,720),Vector2i(960,540)]:
		root.size=dimensions
		await frame()
		var bounds:Rect2=root.get_visible_rect()
		for panel in [app.editor_bar,app.tab_panel,app.footer,view.controls]:
			if not panel.visible or not inside(panel,bounds):
				fail("panel out of bounds "+str(dimensions)+" "+str(panel.get_global_rect()));return
		if app.editor_bar.get_global_rect().end.y>app.tab_panel.get_global_rect().position.y or view.controls.get_global_rect().end.y>app.footer.get_global_rect().position.y:
			fail("chrome overlap "+str(dimensions)+" header "+str(app.editor_bar.get_global_rect())+" tabs "+str(app.tab_panel.get_global_rect())+" tools "+str(view.controls.get_global_rect())+" footer "+str(app.footer.get_global_rect()));return
		var map_rect:=Rect2(view.view_center()-Vector2(view.nav.dimensions)*view.fit/2,Vector2(view.nav.dimensions)*view.fit)
		if map_rect.position.y<app.tab_panel.get_global_rect().end.y-1 or map_rect.end.y>view.controls.get_global_rect().position.y+1:
			fail("map overlapped by HUD "+str(dimensions)+" "+str(map_rect));return
	var prev_fit:float=view.fit
	app.toggle_presentation()
	await frame()
	if app.editor_bar.visible or app.footer.visible or app.tab_panel.visible or view.controls.visible or not app.show_button.visible or view.fit<=prev_fit:
		fail("presentation does not free map space");return
	app.toggle_presentation()
	await frame()
	if not view.controls.visible or not app.tab_panel.visible or app.show_button.visible:
		fail("return from presentation");return
	app.save_manual()
	var id:String=app.active_map_id()
	app.activate_map(old)
	if app.scene_mode.text!="MESA 3D":fail("3D label");return
	for i in range(3,6):
		if app.view_menu.get_popup().is_item_disabled(i):fail("3D command unavailable");return
	app.activate_map(id)
	if not is_equal_approx(float(view.pawns[0]["visual_scale"]),old_scale+.25):
		fail("visual state not retained");return
	for candidate in app.editor_bar.find_children("*","Button",true,false):
		if candidate.text=="Cenários":candidate.pressed.emit();break
	await frame()
	if not app.library.visible or app.library_list.item_count<2:fail("library");return
	app.library.hide()
	print("UI25D PASS: responsive panels, no overlap, tabs, presentation, scene labels, command availability, scale and persistence.")
	quit(0)
