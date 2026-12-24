extends SceneTree
const Stage = preload("res://scripts/tabletop/world.gd")
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var args:=OS.get_cmdline_user_args()
	if args.size()!=1:
		quit(1)
		return
	var base:=args[0]
	root.size=Vector2i(1280,960)
	var stage:=Stage.new();root.add_child(stage)
	for sector in ["exterior","interior"]:
		var folder:=base.path_join(sector)
		var md: Variant=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("compiled.json")))
		var scene_path:=folder.path_join(str(md["slug"])+".vscene")
		var im:=Scenes.import_map(scene_path)
		if not im.has("id") or not stage.switch_map(im["id"]):
			quit(1)
			return
		var shots:= [["overview",Vector3.ZERO,maxf(md["size"][0],md["size"][1])*1.27,57.0,22.0],["market" if sector=="exterior" else "basin",Vector3(-11,.5,-3) if sector=="exterior" else Vector3(0,.5,-1.7),19.0,50.0,22.0],["gate" if sector=="exterior" else "council",Vector3(0,1.0,-10.0),18.0,48.0,-18.0]]
		var images:={}
		for shot in shots:
			stage.target=shot[1];stage.distance=shot[2];stage.pitch=shot[3];stage.yaw=shot[4];stage.ortho=true;stage.update_camera()
			for i in range(3):await RenderingServer.frame_post_draw
			var f:=folder.path_join("godot_"+str(shot[0])+".png")
			if root.get_texture().get_image().save_png(f)!=OK:
				quit(1)
				return
			images[f.get_file()]=FileAccess.get_sha256(f)
		var evidence:=FileAccess.open(folder.path_join("godot_render_provenance.json"),FileAccess.WRITE)
		evidence.store_string(JSON.stringify({"scene_sha256":FileAccess.get_sha256(scene_path),"renderer":RenderingServer.get_current_rendering_method(),"adapter":RenderingServer.get_video_adapter_name(),"images":images}));evidence.close()
		print("DUNES RENDER PASS ",sector)
	print("DUNES ACTUAL GODOT RENDER PASS ",RenderingServer.get_current_rendering_method());quit(0)
