extends SceneTree
const Store = preload("res://scripts/store.gd")
const Stage = preload("res://scripts/stage.gd")

func _initialize() -> void:
	call_deferred("run")

func check(ok: bool, label: String) -> bool:
	if not ok:
		printerr("FAIL: ", label)
	return ok

func run() -> void:
	var success := true
	var path := "user://test_" + Store.unique_id()
	var d := Store.blank()
	success = check(Store.valid(d), "valid empty") and success
	success = check(not Store.valid({"version": 99}), "reject schema") and success
	success = check(not Store.valid_asset("../bad.png"), "reject path traversal") and success
	success = check(Store.save_stage(d, path) == OK, "first save") and success
	d["camera"]["x"] = 80.0
	success = check(Store.save_stage(d, path) == OK, "second save") and success
	success = check(Store.load_stage(path)["data"]["camera"]["x"] == 80.0, "round trip") and success
	var broken := FileAccess.open(path.path_join("stage.json"), FileAccess.WRITE)
	if broken != null:
		broken.store_string("{broken")
		broken.close()
	success = check(Store.load_stage(path)["state"] == "backup", "recover backup") and success
	var img := Image.create_empty(16, 16, false, Image.FORMAT_RGBA8)
	img.fill(Color(1, 1, 1, 0.5))
	var src := path.path_join("sample.png")
	success = check(img.save_png(src) == OK, "test image") and success
	var imported := Store.import_image(src, false, path)
	success = check(imported.has("asset"), "image copy") and success
	if imported.has("asset"):
		success = check(Store.texture(imported["asset"], path) != null, "asset reload") and success
	var stage := Stage.new()
	root.add_child(stage)
	stage.restore(Store.blank())
	var data := {"id": "a", "name": "A", "asset": "test.png", "x": 10, "y": 20}
	var actor := stage.add_actor(data, null)
	stage.choose(actor)
	success = check(stage.pick(Vector2(10, 0)) == actor, "hit test") and success
	success = check(stage.snapshot()["actors"].size() == 1, "stage snapshot") and success
	stage.queue_free()
	print("PHASE_1_SMOKE: ", "PASS" if success else "FAIL")
	quit(0 if success else 1)
