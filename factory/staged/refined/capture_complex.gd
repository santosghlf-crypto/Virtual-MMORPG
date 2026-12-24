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
	var stage:=Stage.new()
	root.add_child(stage)
	var targets := {"entrance":Vector2(9,8),"lab_inked":Vector2(-7,-3),"heavy":Vector2(-11,8)}
	for sector in ["entrance","lab_inked","heavy"]:
		var folder:=base.path_join(sector)
		var metadata: Variant=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("compiled.json")))
		if not metadata is Dictionary:
			quit(1)
			return
		var scene_path:=folder.path_join(str(metadata["slug"])+".vscene")
		var imported:=Scenes.import_map(scene_path)
		if not imported.has("id") or not stage.switch_map(imported["id"]):
			printerr("FAIL sector ",sector)
			quit(1)
			return
		stage.yaw=22
		stage.pitch=57
		stage.ortho=true
		stage.target=Vector3.ZERO
		stage.distance=maxf(metadata["size"][0],metadata["size"][1])*1.30
		stage.update_camera()
		var screenshots := {}
		for frame in range(3):
			await RenderingServer.frame_post_draw
		var out_file:=folder.path_join("godot_overview.png")
		if root.get_texture().get_image().save_png(out_file)!=OK:
			quit(1)
			return
		screenshots["godot_overview.png"]=FileAccess.get_sha256(out_file)
		var t:Vector2=targets[sector]
		stage.target=Vector3(t.x,.5,t.y)
		stage.pitch=49
		stage.distance=12
		stage.update_camera()
		for frame in range(3):
			await RenderingServer.frame_post_draw
		out_file=folder.path_join("godot_detail.png")
		if root.get_texture().get_image().save_png(out_file)!=OK:
			quit(1)
			return
		screenshots["godot_detail.png"]=FileAccess.get_sha256(out_file)
		var evidence:=FileAccess.open(folder.path_join("godot_render_provenance.json"),FileAccess.WRITE)
		evidence.store_string(JSON.stringify({"scene_sha256":FileAccess.get_sha256(scene_path),"renderer":RenderingServer.get_current_rendering_method(),"adapter":RenderingServer.get_video_adapter_name(),"images":screenshots}));evidence.close()
		print("COMPLEX RENDER PASS ",sector)
	print("COMPLEX ACTUAL GODOT RENDER PASS ",RenderingServer.get_current_rendering_method())
	quit(0)
