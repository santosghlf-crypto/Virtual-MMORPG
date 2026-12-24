extends RefCounted
## Versioned local storage. All assets are copied into app-owned storage.
const VERSION = 1
const ROOT = "user://stage"
const MAX_ACTORS = 16
const MAX_SOURCE = 32 * 1024 * 1024

static func blank() -> Dictionary:
	return {"version": VERSION, "background": "", "actors": [], "camera": {"x": 0.0, "y": 0.0, "zoom": 1.0}}

static func valid_asset(value: Variant, allow_empty: bool = false) -> bool:
	if not value is String:
		return false
	var name: String = value
	if name.is_empty():
		return allow_empty
	return name.length() <= 80 and name == name.get_file() and name.ends_with(".png") and not name.contains("..") and not name.contains("\\") and not name.contains(":")

static func finite_number(value: Variant) -> bool:
	return (value is float or value is int) and is_finite(float(value)) and absf(float(value)) <= 1000000.0

static func valid(data: Variant) -> bool:
	if not data is Dictionary:
		return false
	if data.get("version") != VERSION or not valid_asset(data.get("background"), true):
		return false
	var actors: Variant = data.get("actors")
	var camera: Variant = data.get("camera")
	if not actors is Array or actors.size() > MAX_ACTORS or not camera is Dictionary:
		return false
	for key in ["x", "y", "zoom"]:
		if not finite_number(camera.get(key)):
			return false
	if float(camera["zoom"]) < 0.25 or float(camera["zoom"]) > 4.0:
		return false
	var ids: Dictionary = {}
	for actor in actors:
		if not actor is Dictionary:
			return false
		if not actor.get("id") is String or actor["id"].is_empty() or ids.has(actor["id"]):
			return false
		ids[actor["id"]] = true
		if not actor.get("name") is String or not valid_asset(actor.get("asset")):
			return false
		if not finite_number(actor.get("x")) or not finite_number(actor.get("y")):
			return false
		var model_id: Variant = actor.get("model","")
		if not model_id is String or model_id.length()>80 or (not model_id.is_empty() and (not model_id.begins_with("p_") or not model_id.is_valid_identifier())):
			return false
		if not finite_number(actor.get("height",2.05)) or float(actor.get("height",2.05))<0.5 or float(actor.get("height",2.05))>4:
			return false
		if not finite_number(actor.get("heading",0.0)) or float(actor.get("heading",0.0))<0 or float(actor.get("heading",0.0))>=360:
			return false
		var base_color: Variant = actor.get("base_color","#242a32")
		if not base_color is String or base_color.length()!=7 or not base_color.begins_with("#") or not Color.html_is_valid(base_color):
			return false
	return true

static func read(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		return null
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null or f.get_length() > 1024 * 1024:
		return null
	return JSON.parse_string(f.get_as_text())

static func load_stage(root: String = ROOT) -> Dictionary:
	for name in ["stage.json", "stage.backup.json"]:
		var data: Variant = read(root.path_join(name))
		if valid(data):
			return {"data": data, "state": "ok" if name == "stage.json" else "backup"}
	if FileAccess.file_exists(root.path_join("stage.json")) or FileAccess.file_exists(root.path_join("stage.backup.json")):
		return {"data": blank(), "state": "corrupt"}
	return {"data": blank(), "state": "new"}

static func save_stage(data: Dictionary, root: String = ROOT) -> Error:
	if not valid(data):
		return ERR_INVALID_DATA
	var err := DirAccess.make_dir_recursive_absolute(root)
	if err != OK:
		return err
	var current := root.path_join("stage.json")
	var backup := root.path_join("stage.backup.json")
	var temp := root.path_join("stage.tmp")
	var f := FileAccess.open(temp, FileAccess.WRITE)
	if f == null:
		return FileAccess.get_open_error()
	f.store_string(JSON.stringify(data))
	f.flush()
	err = f.get_error()
	f.close()
	if err != OK or not valid(read(temp)):
		return ERR_FILE_CANT_WRITE
	# Preserve the last valid snapshot even when current is corrupted.
	if FileAccess.file_exists(current):
		if valid(read(current)):
			err = DirAccess.rename_absolute(current, backup)
		else:
			var quarantine := root.path_join("invalid_%s.json" % unique_id())
			err = DirAccess.rename_absolute(current, quarantine)
		if err != OK:
			return err
	err = DirAccess.rename_absolute(temp, current)
	if err != OK and not FileAccess.file_exists(current) and FileAccess.file_exists(backup):
		# Keep backup intact; loader can recover it.
		return err
	return err

static func unique_id() -> String:
	return "%s_%s" % [str(Time.get_ticks_usec()), Crypto.new().generate_random_bytes(8).hex_encode()]

static func import_image(path: String, background: bool, root: String = ROOT) -> Dictionary:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return {"error": "Não foi possível abrir a imagem."}
	var length := f.get_length()
	if length <= 0 or length > MAX_SOURCE:
		return {"error": "Imagem vazia ou maior que 32 MB."}
	var bytes := f.get_buffer(length)
	f.close()
	if bytes.size() != length or bytes.size() < 12:
		return {"error": "Arquivo incompleto."}
	var img := Image.new()
	var err: Error = ERR_FILE_UNRECOGNIZED
	if bytes[0] == 137 and bytes[1] == 80 and bytes[2] == 78 and bytes[3] == 71:
		err = img.load_png_from_buffer(bytes)
	elif bytes[0] == 255 and bytes[1] == 216:
		err = img.load_jpg_from_buffer(bytes)
	elif bytes.slice(0, 4).get_string_from_ascii() == "RIFF" and bytes.slice(8, 12).get_string_from_ascii() == "WEBP":
		err = img.load_webp_from_buffer(bytes)
	if err != OK or img.is_empty():
		return {"error": "Use uma imagem PNG, JPEG ou WebP válida."}
	var limit: int = 3072 if background else 1024
	var largest := maxi(img.get_width(), img.get_height())
	if largest > limit:
		var ratio := float(limit) / float(largest)
		img.resize(maxi(1, roundi(img.get_width() * ratio)), maxi(1, roundi(img.get_height() * ratio)), Image.INTERPOLATE_BILINEAR)
	err = DirAccess.make_dir_recursive_absolute(root.path_join("assets"))
	if err != OK:
		return {"error": "Não foi possível criar a pasta de imagens."}
	var asset := unique_id() + ".png"
	err = img.save_png(root.path_join("assets").path_join(asset))
	if err != OK:
		return {"error": "Falha ao copiar a imagem para o projeto."}
	return {"asset": asset, "texture": ImageTexture.create_from_image(img)}

static func texture(asset: String, root: String = ROOT) -> Texture2D:
	if not valid_asset(asset):
		return null
	var img := Image.load_from_file(root.path_join("assets").path_join(asset))
	if img == null or img.is_empty():
		return null
	return ImageTexture.create_from_image(img)
