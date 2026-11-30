extends RefCounted
# ZIP transport only. Never extract arbitrary archive paths to disk.
const Scenes = preload("res://scripts/tabletop/scene_files.gd")
const Groups = preload("res://scripts/tabletop/map_groups.gd")
const MAX_ARCHIVE = 96*1024*1024
const MAX_TOTAL = 256*1024*1024
const MAX_ENTRIES = 128
const MAX_INDEX = 128*1024

static func safe_name(name: String) -> bool:
	if name.is_empty() or name.length()>240 or name.begins_with("/") or name.contains("\\") or name.contains(":"):
		return false
	var normalized := name.trim_suffix("/")
	for part in normalized.split("/",true):
		if part.is_empty() or part=="." or part=="..":
			return false
	return true

# Validate central directory sizes BEFORE ZIPReader can allocate decompressed bytes.
# Reject ZIP64, multi-disk, encryption, duplicate paths and unsupported compression.
static func inspect(path: String) -> Dictionary:
	var f := FileAccess.open(path,FileAccess.READ)
	if f==null:
		return {}
	var length := f.get_length()
	if length<22 or length>MAX_ARCHIVE:
		return {}
	var tail_size := mini(length,65557)
	f.seek(length-tail_size)
	var tail := f.get_buffer(tail_size)
	var e := -1
	for i in range(tail.size()-22,-1,-1):
		if tail.decode_u32(i)==0x06054b50 and i+22+tail.decode_u16(i+20)==tail.size():
			e=i
			break
	if e<0 or tail.decode_u16(e+4)!=0 or tail.decode_u16(e+6)!=0:
		return {}
	var count := tail.decode_u16(e+10)
	var size := tail.decode_u32(e+12)
	var start := tail.decode_u32(e+16)
	if count<1 or count>MAX_ENTRIES or tail.decode_u16(e+8)!=count or size>MAX_INDEX or start+size!=length-tail_size+e:
		return {}
	f.seek(start)
	var central := f.get_buffer(size)
	var pos := 0
	var total := 0
	var entries := {}
	var folded := {}
	for i in range(count):
		if pos+46>central.size() or central.decode_u32(pos)!=0x02014b50:
			return {}
		var flags := central.decode_u16(pos+8)
		var method := central.decode_u16(pos+10)
		var compressed := central.decode_u32(pos+20)
		var unpacked := central.decode_u32(pos+24)
		var n := central.decode_u16(pos+28)
		var extra := central.decode_u16(pos+30)
		var comment := central.decode_u16(pos+32)
		var offset := central.decode_u32(pos+42)
		var end := pos+46+n+extra+comment
		if end>central.size() or n==0 or n>240 or (flags & 0x2041)!=0 or method not in [0,8] or central.decode_u16(pos+34)!=0:
			return {}
		var name := central.slice(pos+46,pos+46+n).get_string_from_utf8()
		if not safe_name(name) or folded.has(name.to_lower()) or unpacked>Scenes.MAX_SCENE or compressed>MAX_ARCHIVE or offset+30>start:
			return {}
		if method==0 and compressed!=unpacked:
			return {}
		total+=unpacked
		if total>MAX_TOTAL:
			return {}
		f.seek(offset)
		var local := f.get_buffer(30)
		if local.size()!=30 or local.decode_u32(0)!=0x04034b50 or local.decode_u16(6)!=flags or local.decode_u16(8)!=method or local.decode_u16(26)!=n:
			return {}
		var local_extra := local.decode_u16(28)
		if offset+30+n+local_extra+compressed>start or f.get_buffer(n)!=central.slice(pos+46,pos+46+n):
			return {}
		if (flags & 8)==0 and (local.decode_u32(18)!=compressed or local.decode_u32(22)!=unpacked):
			return {}
		folded[name.to_lower()]=true
		entries[name]=unpacked
		pos=end
	if pos!=central.size():
		return {}
	return entries

static func digest(bytes: PackedByteArray) -> String:
	var context := HashingContext.new()
	context.start(HashingContext.HASH_SHA256)
	context.update(bytes)
	return context.finish().hex_encode()

static func rollback(ids: Array) -> void:
	# Only folders created by this invocation; never touch older maps/saves.
	for id in ids:
		var folder := Scenes.ROOT.path_join(id)
		DirAccess.remove_absolute(folder.path_join("scene.vscene"))
		DirAccess.remove_absolute(folder)

static func import_pack(path: String,current: Dictionary) -> Dictionary:
	if not Groups.valid(current) or current["groups"].size()>=Groups.LIMIT:
		return {"error":"Limite de campanhas ou índice inválido."}
	var entries := inspect(path)
	if entries.is_empty():
		return {"error":"Pacote ZIP inválido ou acima dos limites."}
	var reader := ZIPReader.new()
	if reader.open(path)!=OK:
		return {"error":"Não foi possível abrir a campanha."}
	var names := reader.get_files()
	if names.size()!=entries.size():
		return {"error":"Índice ZIP inconsistente."}
	for name in names:
		if not entries.has(name):
			return {"error":"Índice ZIP inconsistente."}
	var maps: Array = []
	for name in names:
		if name.to_lower().ends_with(".vscene"):
			maps.append({"path":name})
	maps.sort_custom(func(a: Dictionary,b: Dictionary): return a["path"]<b["path"])
	if maps.is_empty() or maps.size()>Groups.TABS:
		return {"error":"A campanha precisa ter de 1 a 32 mapas VSCENE."}
	var title := path.get_file().get_basename().replace("_"," ").left(64)
	if entries.has("campaign.json"):
		if entries["campaign.json"]>MAX_INDEX:
			return {"error":"Manifesto de campanha muito grande."}
		var index_bytes := reader.read_file("campaign.json")
		var index: Variant = JSON.parse_string(index_bytes.get_string_from_utf8())
		if index_bytes.size()!=entries["campaign.json"] or not index is Dictionary or index.get("format")!="virtual-tabletop-campaign" or index.get("version")!=1 or not index.get("name") is String or not index.get("maps") is Array or index["maps"].size()!=maps.size():
			return {"error":"Manifesto de campanha inválido."}
		title=index["name"]
		var seen := {}
		for item in index["maps"]:
			if not item is Dictionary or not item.get("path") is String or not entries.has(item["path"]) or not item["path"].to_lower().ends_with(".vscene") or seen.has(item["path"]) or not item.get("sha256") is String or item["sha256"].length()!=64:
				return {"error":"Mapa repetido ou inválido no manifesto."}
			seen[item["path"]]=true
		maps=index["maps"]
	elif path.get_extension().to_lower()=="vcampaign":
		return {"error":"Arquivo VCAMPAIGN sem manifesto."}
	var candidate := current.duplicate(true)
	if not Groups.create(candidate,title):
		return {"error":"Nome de campanha inválido."}
	var ids: Array = []
	for item in maps:
		var name: String = item["path"]
		var bytes := reader.read_file(name)
		if bytes.is_empty() or bytes.size()!=entries[name] or (item.has("sha256") and digest(bytes)!=item["sha256"]):
			rollback(ids)
			return {"error":"Mapa incompleto ou assinatura de integridade inválida."}
		var parser := JSON.new()
		if parser.parse(bytes.get_string_from_utf8())!=OK or not Scenes.validate_manifest(parser.data):
			rollback(ids)
			return {"error":"VSCENE inválido: "+name.get_file()}
		var result := Scenes.import_map_bytes(bytes,name.get_file().get_basename())
		if not result.has("id"):
			rollback(ids)
			return {"error":"Falha ao importar "+name.get_file()+": "+str(result.get("error",""))}
		ids.append(result["id"])
		if not Groups.add_tab(candidate,result["id"],result["name"]):
			rollback(ids)
			return {"error":"Falha ao organizar as abas."}
	reader.close()
	if not Groups.save_index(candidate):
		rollback(ids)
		return {"error":"Não foi possível salvar a campanha."}
	return {"groups":candidate,"first":ids[0],"count":ids.size()}
