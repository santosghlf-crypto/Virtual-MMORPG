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
	for sector in ["port","market","corp","industry"]:
		var folder:=base.path_join(sector)
		var md: Variant=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("compiled.json")))
		var scene_path:=folder.path_join(str(md["slug"])+".vscene")
		var im:=Scenes.import_map(scene_path)
		if not im.has("id") or not stage.switch_map(im["id"]):
			quit(1)
			return
		var focus:Dictionary={"port":Vector3(-15,0.5,-9),"market":Vector3(-15,0.5,-6),"corp":Vector3(15,1.8,-9),"industry":Vector3(0,0.5,-4)}
		var second:Dictionary={"port":Vector3(0,0.5,13),"market":Vector3(15,0.5,-4),"corp":Vector3(0,0.5,10),"industry":Vector3(14,0.5,0)}
		var shots:= [["overview",Vector3.ZERO,maxf(md["size"][0],md["size"][1])*1.23,57.0,22.0],["detail",focus[sector],20.0,48.0,22.0],["detail2",second[sector],20.0,48.0,-18.0]]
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
		print("NEXUS RENDER PASS ",sector)
	print("NEXUS ACTUAL GODOT RENDER PASS ",RenderingServer.get_current_rendering_method());quit(0)
