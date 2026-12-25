extends SceneTree
const Stage=preload("res://scripts/tabletop/world.gd")
const Scenes=preload("res://scripts/tabletop/scene_files.gd")
func _initialize()->void:
	call_deferred("run")
func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()!=1:
		quit(1)
		return
	var folder:=args[0]
	root.size=Vector2i(1440,1080)
	var stage:=Stage.new();root.add_child(stage)
	var scene_path:=folder.path_join("Nexus_Distrito_Neon.vscene")
	var imp:=Scenes.import_map(scene_path)
	if not imp.has("id") or not stage.switch_map(imp["id"]):
		quit(1)
		return
	var shots:=[["overview",Vector3(0,4,0),92.0,72.0,14.0,true],["cinematic",Vector3(0,8,-4),48.0,37.0,12.0,false],["avenue",Vector3(0,5,-12),42.0,17.0,4.0,false],["bazaar",Vector3(-15,4,10),23.0,37.0,30.0,false],["top",Vector3.ZERO,95.0,89.0,0.0,true]]
	var images:={}
	for shot in shots:
		stage.target=shot[1];stage.distance=shot[2];stage.pitch=shot[3];stage.yaw=shot[4];stage.ortho=shot[5];stage.update_camera()
		for i in range(4):await RenderingServer.frame_post_draw
		var f:=folder.path_join("godot_"+str(shot[0])+".png")
		if root.get_texture().get_image().save_png(f)!=OK:
			quit(1)
			return
		images[f.get_file()]=FileAccess.get_sha256(f)
	var ev:=FileAccess.open(folder.path_join("godot_render_provenance.json"),FileAccess.WRITE)
	ev.store_string(JSON.stringify({"scene_sha256":FileAccess.get_sha256(scene_path),"renderer":RenderingServer.get_current_rendering_method(),"adapter":RenderingServer.get_video_adapter_name(),"images":images}));ev.close()
	print("NEON ACTUAL GODOT RENDER PASS ",RenderingServer.get_current_rendering_method());quit(0)
