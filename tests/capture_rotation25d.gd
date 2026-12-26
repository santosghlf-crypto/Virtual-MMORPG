extends SceneTree
const Main=preload("res://scenes/tabletop.tscn")
func _initialize()->void:call_deferred("run")
func shot(folder:String,name:String)->Image:
	for i in range(5):await RenderingServer.frame_post_draw
	var im:=root.get_texture().get_image()
	if im.save_png(folder.path_join(name+".png"))!=OK:return null
	return im
func center_pixels(im:Image)->PackedByteArray:
	var h:=im.get_height()
	return im.get_region(Rect2i(0,160,im.get_width(),h-310)).get_data()
func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()!=2:quit(1);return
	root.size=Vector2i(1280,720)
	var app:=Main.instantiate()
	root.add_child(app)
	await process_frame
	app.import_mode=7
	app.import_file(args[0])
	if not app.mode25:quit(1);return
	var view=app.map25
	var n=view.nav
	view.rotate_board(90)
	view.reset_view()
	view.set_process(false)
	var target:Vector2=n.vec(n.info["nav"]["waypoints"][-1])
	if not view.move_selected(target):quit(1);return
	view.show_path=true
	view.refresh_layer_menu()
	view.queue_redraw()
	var shown:=await shot(args[1],"rotated_path_on")
	view.show_path=false
	view.refresh_layer_menu()
	view.queue_redraw()
	var hidden:=await shot(args[1],"rotated_path_off")
	if shown==null or hidden==null or center_pixels(shown)==center_pixels(hidden) or not view.moving:
		printerr("Trajectory rendering difference missing or movement lost")
		quit(1);return
	view.pawns[0]["path"]=PackedVector2Array()
	view.pawns[0]["index"]=0
	view.moving=false
	var best:Variant=null
	for y in range(n.rows):
		for x in range(n.cols):
			var k:int=y*n.cols+x
			if n.grid[k]==0:continue
			var q:Vector2=n.point(k)
			if n.is_occluded(n.project(q),q,0,.16) and not n.is_occluded(n.project(q,1.65),q,1.65,.16):
				best=q;break
		if best!=null:break
	if best==null:
		printerr("No partially occluded fixture point");quit(1);return
	view.pawns[0]["p"]=best
	view.center=n.project(best)
	view.zoom=view.fit*2.7
	view.update_camera()
	view.occlusion=false
	view.refresh_layer_menu()
	view.update_pawns()
	var depth_off:=await shot(args[1],"rotated_depth_off")
	view.occlusion=true
	view.refresh_layer_menu()
	view.update_pawns()
	var depth_on:=await shot(args[1],"rotated_depth_on")
	if depth_off==null or depth_on==null or center_pixels(depth_off)==center_pixels(depth_on):
		printerr("Rotated GPU depth rendering difference missing")
		quit(1);return
	print("ROTATION25D RENDER PASS: actual rotated frame changes when path or depth is toggled.")
	quit(0)
