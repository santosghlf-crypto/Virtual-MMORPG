extends SceneTree
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size()!=1:
		quit(1)
		return
	var model := Scenes.model(FileAccess.get_file_as_bytes(args[0]))
	if model==null:
		push_error("BRUSHSTROKE_IMPORT: FAIL")
		quit(1)
		return
	var b := Scenes.bounds(model)
	var ok := b.size.is_finite() and b.size.length()>1.0
	model.free()
	print("BRUSHSTROKE_IMPORT: ", "PASS" if ok else "FAIL")
	quit(0 if ok else 1)
