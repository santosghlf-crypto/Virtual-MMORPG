extends RefCounted
const Store = preload("res://scripts/store.gd")
const ROOT = "user://tabletop3d/library"
const MAX_GLB = 16*1024*1024
const MAX_SCENE = 24*1024*1024
const MAX_BOXES = 256

static func read_bytes(path: String, limit: int) -> PackedByteArray:
	var f := FileAccess.open(path,FileAccess.READ)
	if f == null or f.get_length() <= 0 or f.get_length() > limit:
		return PackedByteArray()
	return f.get_buffer(f.get_length())

static func safe_id(id: Variant) -> bool:
	return id is String and id.length() <= 80 and not id.is_empty() and id.is_valid_identifier()

static func numbers(a: Variant,n: int,limit: float=100.0) -> bool:
	if not a is Array or a.size()!=n:
		return false
	for v in a:
		if not Store.finite_number(v) or absf(float(v))>limit:
			return false
	return true

static func vector(a: Array) -> Vector3:
	return Vector3(float(a[0]),float(a[1]),float(a[2]))

# Lighting is declarative, bounded and optional; never imports arbitrary GLB lights.
const MAX_LOCAL_LIGHTS = 48
const DEFAULT_LIGHTING = {
	"background_color":"#10121d", "ambient_color":"#a8b6d2", "ambient_energy":0.75,
	"sun_color":"#e3e7ff", "sun_energy":1.25, "sun_rotation_degrees":[-55,-35,0],
	"shadow_enabled":true, "shadow_max_distance":48.0, "local_lights":[],
	"indoor":false, "quality":"balanced"
}

static func lighting_color(v: Variant) -> bool:
	return v is String and v.length()==7 and v.begins_with("#") and Color.html_is_valid(v)

static func lighting_number(v: Variant,lo: float,hi: float) -> bool:
	return Store.finite_number(v) and float(v)>=lo and float(v)<=hi

static func validate_lighting(value: Variant) -> bool:
	if not value is Dictionary:
		return false
	for key in value:
		if not DEFAULT_LIGHTING.has(key):
			return false
	for key in ["background_color","ambient_color","sun_color"]:
		if value.has(key) and not lighting_color(value[key]):
			return false
	for key in ["ambient_energy","sun_energy"]:
		if value.has(key) and not lighting_number(value[key],0,2):
			return false
	if value.has("sun_rotation_degrees") and not numbers(value["sun_rotation_degrees"],3,360):
		return false
	if value.has("shadow_enabled") and not value["shadow_enabled"] is bool:
		return false
	if value.has("shadow_max_distance") and not lighting_number(value["shadow_max_distance"],8,80):
		return false
	if not value.get("indoor",false) is bool or value.get("quality","balanced") not in ["fast","balanced","high"]:
		return false
	var lights: Variant = value.get("local_lights",[])
	if not lights is Array or lights.size()>MAX_LOCAL_LIGHTS:
		return false
	for light in lights:
		if not validate_fixture(light):
			return false
	return true

static func validate_fixture(light: Variant) -> bool:
	if not light is Dictionary:
		return false
	for key in light:
		if key not in ["position","color","energy","range","kind","rotation","angle","shadow","attenuation"]:
			return false
	if not numbers(light.get("position"),3,80):
		return false
	if not lighting_color(light.get("color")) or not lighting_number(light.get("energy"),0,4) or not lighting_number(light.get("range"),0.5,24):
		return false
	if light.get("kind","omni") not in ["omni","spot"] or not light.get("shadow",false) is bool:
		return false
	return numbers(light.get("rotation",[-90,0,0]),3,360) and lighting_number(light.get("angle",55),10,80) and lighting_number(light.get("attenuation",1.5),0.5,3)

static func resolved_lighting(value: Dictionary) -> Dictionary:
	var result := DEFAULT_LIGHTING.duplicate(true)
	if validate_lighting(value):
		result.merge(value.duplicate(true),true)
	return result

static func validate_manifest(data: Variant) -> bool:
	if not data is Dictionary or data.get("format")!="virtual-tabletop" or data.get("version")!=1:
		return false
	if not data.get("name") is String or data["name"].length()>80 or data["name"].is_empty():
		return false
	if not numbers(data.get("bounds"),2,40) or minf(data["bounds"][0],data["bounds"][1])<3:
		return false
	if not numbers(data.get("spawn"),2,40):
		return false
	if absf(data["spawn"][0])>=data["bounds"][0] or absf(data["spawn"][1])>=data["bounds"][1]:
		return false
	if not validate_lighting(data.get("lighting",{})):
		return false
	var boxes: Variant = data.get("boxes",[])
	if not boxes is Array or boxes.size()>MAX_BOXES:
		return false
	for item in boxes:
		if not item is Dictionary or not numbers(item.get("position"),3) or not numbers(item.get("size"),3,80):
			return false
		if minf(item["size"][0],minf(item["size"][1],item["size"][2]))<=0:
			return false
		if not item.get("color") is String or not Color.html_is_valid(item["color"]):
			return false
		if not item.get("solid",false) is bool or not item.get("glow",false) is bool:
			return false
	var glb: Variant = data.get("glb","")
	if not glb is String or glb.length()>MAX_GLB*2:
		return false
	if boxes.is_empty() and glb.is_empty():
		return false
	var col: Variant = data.get("obstacles",[])
	if not col is Array or col.size()>256:
		return false
	for rect in col:
		if not numbers(rect,4) or rect[2]<=0 or rect[3]<=0:
			return false
	return true

static func glb_safe(bytes: PackedByteArray) -> bool:
	if bytes.size()<20 or bytes.size()>MAX_GLB or bytes.decode_u32(0)!=0x46546c67 or bytes.decode_u32(4)!=2 or bytes.decode_u32(8)!=bytes.size():
		return false
	var length := bytes.decode_u32(12)
	if length>2*1024*1024 or length+20>bytes.size() or bytes.decode_u32(16)!=0x4e4f534a:
		return false
	var json := JSON.new()
	if json.parse(bytes.slice(20,20+length).get_string_from_utf8().strip_edges())!=OK or not json.data is Dictionary:
		return false
	var d: Dictionary = json.data
	if d.has("extensionsRequired") and not d["extensionsRequired"].is_empty():
		return false
	for key in ["buffers","images"]:
		for item in d.get(key,[]):
			if not item is Dictionary or item.has("uri"):
				return false
	if d.get("nodes",[]).size()>512 or d.get("meshes",[]).size()>256 or d.get("images",[]).size()>16:
		return false
	var total := 0.0
	for a in d.get("accessors",[]):
		if not a is Dictionary or not Store.finite_number(a.get("count")) or a["count"]<0:
			return false
		total += float(a["count"])
		if total>1200000:
			return false
	return true

static func model(bytes: PackedByteArray) -> Node3D:
	if not glb_safe(bytes):
		return null
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_buffer(bytes,"",state)!=OK:
		return null
	var node := doc.generate_scene(state)
	if not node is Node3D:
		if node != null:
			node.free()
		return null
	# No imported cameras, lights or animation players take over the stage.
	sanitize(node)
	filter_materials(node)
	return node

# Smooth oblique textures without changing imported UVs or geometry.
static func filter_materials(node: Node) -> void:
	if node is MeshInstance3D and node.mesh != null:
		for i in range(node.mesh.get_surface_count()):
			var mat := node.get_active_material(i) as BaseMaterial3D
			if mat != null and mat.albedo_texture != null:
				mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	for child in node.get_children():
		filter_materials(child)

static func sanitize(node: Node) -> void:
	for child in node.get_children():
		if child is Camera3D or child is Light3D or child is AnimationPlayer:
			node.remove_child(child)
			child.free()
		else:
			sanitize(child)

static func bounds(node: Node3D, parent: Transform3D=Transform3D.IDENTITY) -> AABB:
	var local := parent*node.transform
	var found := false
	var result := AABB()
	if node is MeshInstance3D and node.mesh!=null:
		result = local*node.get_aabb()
		found = true
	for child in node.get_children():
		if child is Node3D:
			var b := bounds(child,local)
			if b.size.length_squared()>0:
				result = result.merge(b) if found else b
				found = true
	return result

static func load_manifest(id: String) -> Dictionary:
	if not safe_id(id):
		return {}
	var bytes := read_bytes(ROOT.path_join(id).path_join("scene.vscene"),MAX_SCENE)
	var json := JSON.new()
	if bytes.is_empty() or json.parse(bytes.get_string_from_utf8())!=OK or not validate_manifest(json.data):
		return {}
	return json.data

static func import_map(path: String) -> Dictionary:
	return import_map_bytes(read_bytes(path,MAX_SCENE),path.get_file().get_basename())

static func import_map_bytes(bytes: PackedByteArray,title: String) -> Dictionary:
	if bytes.is_empty() or bytes.size()>MAX_SCENE:
		return {"error":"Arquivo vazio ou acima de 24 MB."}
	var d: Dictionary
	if bytes.size()>=4 and bytes.decode_u32(0)==0x46546c67:
		var node := model(bytes)
		if node==null:
			return {"error":"GLB inválido, externo ou acima dos limites."}
		var b := bounds(node)
		node.free()
		if not b.position.is_finite() or not b.size.is_finite() or b.size.length()<0.1 or b.size.length()>100:
			return {"error":"Modelo fora da escala suportada."}
		var half := Vector2(maxf(absf(b.position.x),absf(b.end.x)),maxf(absf(b.position.z),absf(b.end.z)))+Vector2.ONE
		if half.x>40 or half.y>40:
			return {"error":"Centralize o GLB na origem (máximo 80 m)."}
		d = {"format":"virtual-tabletop","version":1,"name":title.left(80),"bounds":[maxf(3,half.x),maxf(3,half.y)],"spawn":[0,0],"boxes":[],"glb":Marshalls.raw_to_base64(bytes)}
	else:
		var parser := JSON.new()
		if parser.parse(bytes.get_string_from_utf8())!=OK or not validate_manifest(parser.data):
			return {"error":"VSCENE inválido ou versão não suportada."}
		d = parser.data
		if not d.get("glb","").is_empty():
			var node := model(Marshalls.base64_to_raw(d["glb"]))
			if node==null:
				return {"error":"Modelo incorporado inválido."}
			node.free()
	if not validate_manifest(d):
		return {"error":"Mapa inválido."}
	var id := "m_"+Store.unique_id()
	var folder := ROOT.path_join(id)
	if DirAccess.make_dir_recursive_absolute(folder)!=OK:
		return {"error":"Não foi possível criar a pasta."}
	var f := FileAccess.open(folder.path_join("scene.vscene"),FileAccess.WRITE)
	if f==null:
		DirAccess.remove_absolute(folder)
		return {"error":"Falha ao copiar cenário."}
	f.store_string(JSON.stringify(d))
	f.flush()
	var err := f.get_error()
	f.close()
	if err!=OK or load_manifest(id).is_empty():
		DirAccess.remove_absolute(folder.path_join("scene.vscene"))
		DirAccess.remove_absolute(folder)
		return {"error":"Falha ao verificar cenário salvo."}
	return {"id":id,"name":d["name"]}

static func list_maps() -> Array[Dictionary]:
	var out: Array[Dictionary] = [{"id":"builtin","name":"Chronus Gate — Aeroporto"}]
	var dir := DirAccess.open(ROOT)
	if dir==null:
		return out
	for id in dir.get_directories():
		var d := load_manifest(id)
		if not d.is_empty():
			out.append({"id":id,"name":d["name"]})
	return out

static func import_object(path: String) -> Dictionary:
	var bytes := read_bytes(path,MAX_GLB)
	var node := model(bytes)
	if node==null:
		return {"error":"GLB inválido ou acima dos limites."}
	var b := bounds(node)
	node.free()
	if not b.position.is_finite() or not b.size.is_finite() or b.size.length()<0.05 or b.size.length()>40:
		return {"error":"Objeto fora da escala suportada."}
	var dir := ROOT.path_join("objects")
	if DirAccess.make_dir_recursive_absolute(dir)!=OK:
		return {"error":"Falha ao criar pasta."}
	var id := "o_"+Store.unique_id()
	var f := FileAccess.open(dir.path_join(id+".glb"),FileAccess.WRITE)
	if f==null:
		return {"error":"Falha ao salvar objeto."}
	f.store_buffer(bytes)
	f.flush()
	var err := f.get_error()
	f.close()
	if err!=OK:
		return {"error":"Falha ao salvar objeto."}
	return {"id":id,"name":path.get_file().get_basename().left(64)}

static func object_model(id: String) -> Node3D:
	if not safe_id(id):
		return null
	return model(read_bytes(ROOT.path_join("objects").path_join(id+".glb"),MAX_GLB))

# Separate reusable miniature library, with stricter size cap than environment GLBs.
const PAWN_ROOT = ROOT + "/miniatures"
const MAX_PAWN_GLB = 8 * 1024 * 1024

static func pawn_model(id: String) -> Node3D:
	if not safe_id(id) or not id.begins_with("p_"):
		return null
	var node := model(read_bytes(PAWN_ROOT.path_join(id+".glb"),MAX_PAWN_GLB))
	if node == null:
		return null
	var b := bounds(node)
	if not b.position.is_finite() or not b.size.is_finite() or b.size.length()<0.01 or b.size.length()>1000 or b.position.length()>10000:
		node.free()
		return null
	return node

static func import_pawn_model(path: String) -> Dictionary:
	var bytes := read_bytes(path,MAX_PAWN_GLB)
	if bytes.is_empty():
		return {"error":"Modelo vazio ou maior que 8 MiB."}
	var node := model(bytes)
	if node == null:
		return {"error":"Use um GLB válido, com texturas incorporadas."}
	var b := bounds(node)
	node.free()
	if not b.position.is_finite() or not b.size.is_finite() or b.size.length()<0.01 or b.size.length()>1000 or b.position.length()>10000:
		return {"error":"Modelo sem geometria válida ou fora da escala."}
	if DirAccess.make_dir_recursive_absolute(PAWN_ROOT)!=OK:
		return {"error":"Falha ao criar biblioteca de miniaturas."}
	var id := "p_"+Store.unique_id()
	var file := FileAccess.open(PAWN_ROOT.path_join(id+".glb"),FileAccess.WRITE)
	if file == null:
		return {"error":"Falha ao salvar modelo."}
	file.store_buffer(bytes)
	file.flush()
	var err := file.get_error()
	file.close()
	if err!=OK:
		DirAccess.remove_absolute(PAWN_ROOT.path_join(id+".glb"))
		return {"error":"Falha ao copiar modelo."}
	var title := path.get_file().get_basename().left(64)
	var meta := FileAccess.open(PAWN_ROOT.path_join(id+".txt"),FileAccess.WRITE)
	if meta != null:
		meta.store_string(title)
		meta.close()
	return {"id":id,"name":title}

static func list_pawn_models() -> Array[Dictionary]:
	var entries: Array[Dictionary] = []
	var dir := DirAccess.open(PAWN_ROOT)
	if dir == null:
		return entries
	for filename in dir.get_files():
		if not filename.ends_with(".glb"):
			continue
		var id := filename.get_basename()
		if not safe_id(id) or not id.begins_with("p_"):
			continue
		var title := id
		var meta := FileAccess.open(PAWN_ROOT.path_join(id+".txt"),FileAccess.READ)
		if meta != null and meta.get_length()<=512:
			title = meta.get_as_text().strip_edges().left(64)
		entries.append({"id":id,"name":title if not title.is_empty() else id})
	return entries

# Illustrated miniatures reference the same app-owned PNG used by stage saves.
# The independent library index survives map changes and pawn removal.
const SPRITE_ROOT = ROOT + "/sprites"

static func save_pawn_sprite(asset: String, title: String, asset_root: String) -> Dictionary:
	if not Store.valid_asset(asset) or asset=="demo.png" or Store.texture(asset,asset_root)==null:
		return {"error":"Imagem da miniatura não encontrada."}
	if DirAccess.make_dir_recursive_absolute(SPRITE_ROOT)!=OK:
		return {"error":"Falha ao criar biblioteca de imagens."}
	var name := title.strip_edges().left(64)
	if name.is_empty():
		name = asset.get_basename()
	var file := FileAccess.open(SPRITE_ROOT.path_join(asset+".txt"),FileAccess.WRITE)
	if file==null:
		return {"error":"Falha ao salvar imagem na biblioteca."}
	file.store_string(name)
	file.flush()
	var err := file.get_error()
	file.close()
	if err!=OK:
		return {"error":"Falha ao gravar nome da imagem."}
	return {"asset":asset,"name":name,"kind":"sprite"}

static func list_pawn_sprites(asset_root: String) -> Array[Dictionary]:
	var entries: Array[Dictionary] = []
	var dir := DirAccess.open(SPRITE_ROOT)
	if dir==null:
		return entries
	for filename in dir.get_files():
		if not filename.ends_with(".png.txt"):
			continue
		var asset := filename.get_basename()
		if not Store.valid_asset(asset) or not FileAccess.file_exists(asset_root.path_join("assets").path_join(asset)):
			continue
		var meta := FileAccess.open(SPRITE_ROOT.path_join(filename),FileAccess.READ)
		if meta==null or meta.get_length()>512:
			continue
		var title := meta.get_as_text().strip_edges().left(64)
		entries.append({"asset":asset,"name":title if not title.is_empty() else asset,"kind":"sprite"})
	return entries
