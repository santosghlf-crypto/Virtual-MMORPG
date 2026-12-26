extends SceneTree
const Main=preload("res://scenes/tabletop.tscn")
const Groups=preload("res://scripts/tabletop/map_groups.gd")
func _initialize()->void:call_deferred("run")
func shot(folder:String,name:String)->bool:
	for i in range(6):await RenderingServer.frame_post_draw
	return root.get_texture().get_image().save_png(folder.path_join(name+".png"))==OK
func run()->void:
	var a:=OS.get_cmdline_user_args()
	if a.size()!=2:quit(1);return
	root.size=Vector2i(1280,720)
	var app:=Main.instantiate()
	root.add_child(app)
	await process_frame
	var old:String=app.active_map_id()
	app.import_mode=7
	app.import_file(a[0])
	if not app.mode25:printerr(app.status.text);quit(1);return
	var data:Dictionary=app.group_data.duplicate(true)
	if not Groups.create(data,"Demonstração") or not Groups.add_tab(data,old,"Aeroporto") or not Groups.add_tab(data,app.active_map_id(),app.map25.map_name) or not app.persist_groups(data):
		quit(1);return
	app.map25.reset_view()
	if not await shot(a[1],"editor_1280x720"):quit(1);return
	root.size=Vector2i(1600,720)
	if not await shot(a[1],"editor_1600x720"):quit(1);return
	app.toggle_presentation()
	if not await shot(a[1],"presentacao"):quit(1);return
	app.toggle_presentation()
	app.show_library()
	if not await shot(a[1],"biblioteca"):quit(1);return
	print("UI25D RENDER PASS")
	quit(0)
