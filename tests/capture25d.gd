extends SceneTree
const Main=preload("res://scenes/tabletop.tscn")
func _initialize()->void:call_deferred("run")
func shot(folder:String,name:String)->bool:
	for i in range(4):await RenderingServer.frame_post_draw
	return root.get_texture().get_image().save_png(folder.path_join(name+".png"))==OK
func run()->void:
	var a:=OS.get_cmdline_user_args()
	if a.size()!=2:quit(1);return
	root.size=Vector2i(1440,900)
	var app:=Main.instantiate()
	root.add_child(app)
	await process_frame
	app.import_mode=7
	app.import_file(a[0])
	if not app.mode25:printerr(app.status.text);quit(1);return
	var view=app.map25
	view.add_pawn("demo.png","Técnico")
	view.choose(0)
	view.reset_view()
	if not await shot(a[1],"native_overview"):quit(1);return
	var nav=view.nav
	var best:Variant=null
	for y in range(nav.rows):
		for x in range(nav.cols):
			var k:int=y*nav.cols+x
			if nav.grid[k]==0:continue
			var q:Vector2=nav.point(k)
			var foot:Vector2=nav.project(q)
			var head:Vector2=nav.project(q,1.65)
			if nav.is_occluded(foot,q,0,.16) and not nav.is_occluded(head,q,1.65,.16):
				best=q
				break
		if best!=null:break
	if best==null:
		printerr("No partial occlusion point")
		quit(1);return
	view.pawns[0]["p"]=best
	view.center=nav.project(best)
	view.zoom=view.fit*2.7
	view.update_camera()
	view.occlusion=false
	view.update_pawns()
	if not await shot(a[1],"native_depth_off"):quit(1);return
	view.occlusion=true
	view.update_pawns()
	if not await shot(a[1],"native_depth_on"):quit(1);return
	print("NATIVE 25D RENDER PASS: actual shader and camera ",RenderingServer.get_current_rendering_method()," occluded point ",best)
	quit(0)
