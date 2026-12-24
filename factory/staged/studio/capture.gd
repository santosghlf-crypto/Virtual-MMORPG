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
	var out:=args[0]
	var result:=Scenes.import_map(out.path_join("C07_Atelie_Comparacao.vscene"))
	if not result.has("id"):
		printerr("import failed")
		quit(1)
		return
	root.size=Vector2i(1280,960)
	var stage:=Stage.new()
	root.add_child(stage)
	if not stage.switch_map(result["id"]):
		quit(1)
		return
	stage.yaw=22.0
	stage.pitch=48.0
	stage.ortho=true
	for variant in [["A",-5.0],["B",5.0]]:
		var x:float=variant[1]
		stage.target=Vector3(x,0.5,0)
		stage.distance=11.5
		stage.update_camera()
		for i in range(3):
			await RenderingServer.frame_post_draw
		var img:=root.get_texture().get_image()
		if img==null or img.is_empty() or img.save_png(out.path_join("godot_"+variant[0]+".png"))!=OK:
			printerr("capture failed")
			quit(1)
			return
		for i in range(3):
			var z:float=[-3.0,0.0,3.0][i]
			stage.target=Vector3(x,0.65,z)
			stage.distance=4.6
			stage.update_camera()
			for frame in range(3):
				await RenderingServer.frame_post_draw
			var detail:=root.get_texture().get_image()
			if detail==null or detail.is_empty() or detail.save_png(out.path_join("godot_"+variant[0]+"_"+str(i)+".png"))!=OK:
				quit(1)
				return
	var evidence:={} 
	for variant in ["A","B"]:
		for suffix in ["","_0","_1","_2"]:
			var filename: String="godot_"+variant+suffix+".png"
			evidence[filename]=FileAccess.get_sha256(out.path_join(filename))
	var meta:={"scene_sha256":FileAccess.get_sha256(out.path_join("C07_Atelie_Comparacao.vscene")),"renderer":RenderingServer.get_current_rendering_method(),"adapter":RenderingServer.get_video_adapter_name(),"camera_yaw":22,"camera_pitch":48,"images":evidence}
	var f:=FileAccess.open(out.path_join("godot_capture_provenance.json"),FileAccess.WRITE)
	f.store_string(JSON.stringify(meta));f.close()
	print("STUDIO GODOT RENDER PASS: ",RenderingServer.get_current_rendering_method()," ",RenderingServer.get_video_adapter_name())
	quit(0)
