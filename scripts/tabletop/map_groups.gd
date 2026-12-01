extends RefCounted
const Store = preload("res://scripts/store.gd")
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
const ROOT = "user://tabletop3d"
const LIMIT = 24
const TABS = 32

static func blank() -> Dictionary:
	return {"version":1,"active":"","groups":[]}

static func valid(data: Variant) -> bool:
	if not data is Dictionary or data.get("version")!=1 or not data.get("active") is String or not data.get("groups") is Array or data["groups"].size()>LIMIT:
		return false
	var ids := {}
	for g in data["groups"]:
		if not g is Dictionary or not Scenes.safe_id(g.get("id")) or ids.has(g["id"]) or not g.get("name") is String or g["name"].strip_edges().is_empty() or g["name"].length()>64 or not g.get("tabs") is Array or g["tabs"].size()>TABS:
			return false
		ids[g["id"]]=true
		var maps := {}
		for tab in g["tabs"]:
			if not tab is Dictionary or not Scenes.safe_id(tab.get("id")) or maps.has(tab["id"]) or not tab.get("name") is String or tab["name"].strip_edges().is_empty() or tab["name"].length()>80:
				return false
			maps[tab["id"]]=true
	return data["active"].is_empty() or ids.has(data["active"])

static func load_index(path: String=ROOT) -> Dictionary:
	for file in ["groups.json","groups.backup.json"]:
		var d: Variant = Store.read(path.path_join(file))
		if valid(d):
			d["version"] = 1
			return d
	return blank()

static func save_index(data: Dictionary,path: String=ROOT) -> bool:
	if not valid(data) or DirAccess.make_dir_recursive_absolute(path)!=OK:
		return false
	var dest := path.path_join("groups.json")
	var backup := path.path_join("groups.backup.json")
	var tmp := path.path_join("groups.tmp")
	var f := FileAccess.open(tmp,FileAccess.WRITE)
	if f==null:
		return false
	f.store_string(JSON.stringify(data))
	f.flush()
	var err := f.get_error()
	f.close()
	if err!=OK or not valid(Store.read(tmp)):
		return false
	if FileAccess.file_exists(dest):
		if valid(Store.read(dest)):
			if DirAccess.rename_absolute(dest,backup)!=OK:
				return false
		elif DirAccess.rename_absolute(dest,path.path_join("groups_invalid_"+Store.unique_id()+".json"))!=OK:
			return false
	return DirAccess.rename_absolute(tmp,dest)==OK

static func active_group(data: Dictionary) -> Dictionary:
	for g in data["groups"]:
		if g["id"]==data["active"]:
			return g
	return {}

static func create(data: Dictionary,title: String) -> bool:
	title=title.strip_edges().left(64)
	if title.is_empty() or data["groups"].size()>=LIMIT:
		return false
	var id := "g_"+Store.unique_id()
	data["groups"].append({"id":id,"name":title,"tabs":[]})
	data["active"]=id
	return true

static func add_tab(data: Dictionary,id: String,title: String) -> bool:
	var g := active_group(data)
	if g.is_empty() or g["tabs"].size()>=TABS or not Scenes.safe_id(id):
		return false
	for t in g["tabs"]:
		if t["id"]==id:
			return false
	g["tabs"].append({"id":id,"name":title.strip_edges().left(80)})
	return valid(data)
