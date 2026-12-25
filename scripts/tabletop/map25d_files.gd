extends RefCounted
const Store=preload("res://scripts/store.gd")
const Scenes=preload("res://scripts/tabletop/scene_files.gd")
const Zip=preload("res://scripts/tabletop/campaign_files.gd")
const Nav=preload("res://scripts/tabletop/map25d_nav.gd")
const ROOT="user://tabletop25d/library"
const MAX_BYTES=24*1024*1024
const MAX_PIXELS=4194304
const CONTENT=["scene.json","beauty.png","depth.u16","ids.u16"]
const OPTIONAL=["index.html","core.js","player.js"]

static func safe_id(id: Variant) -> bool:
	return Scenes.safe_id(id) and id.begins_with("p25_")

static func integer(n: Variant,lo:int,hi:int) -> bool:
	return Store.finite_number(n) and int(n)==n and int(n)>=lo and int(n)<=hi

static func finite_vec(v:Variant,n:int,limit:float) -> bool:
	return Scenes.numbers(v,n,limit)

static func manifest_valid(m: Variant) -> bool:
	if not m is Dictionary or m.get("format")!="virtual-tabletop-25d" or m.get("schema")!=1:
		return false
	if not m.get("title") is String or m["title"].strip_edges().is_empty() or m["title"].length()>90:
		return false
	if not m.get("id") is String or m["id"].length()>80 or m["id"].is_empty():
		return false
	var res:Variant=m.get("resolution")
	if not res is Array or res.size()!=2 or not integer(res[0],16,4096) or not integer(res[1],16,4096) or int(res[0])*int(res[1])>MAX_PIXELS:
		return false
	if not finite_vec(m.get("size"),2,80) or minf(m["size"][0],m["size"][1])<3 or not finite_vec(m.get("spawn"),2,40):
		return false
	if not m.get("projection") is Array or m["projection"].size()!=4 or not finite_vec(m.get("depth_linear"),4,1000) or not integer(m.get("depth_quantization"),1,1000):
		return false
	for v in m["projection"]:
		if not finite_vec(v,2,10000):
			return false
	if absf(Nav.vec(m["projection"][1]).cross(Nav.vec(m["projection"][2])))<0.001:
		return false
	if m.get("beauty")!="beauty.png" or m.get("depth")!="depth.u16" or m.get("object_index")!="ids.u16":
		return false
	if not m.get("hashes") is Dictionary:
		return false
	for k in CONTENT.slice(1):
		if not m["hashes"].get(k) is String or m["hashes"][k].length()!=64:
			return false
	var n: Variant=m.get("nav")
	if not n is Dictionary or not finite_vec(n.get("origin"),2,40) or not finite_vec(n.get("dimensions"),2,801):
		return false
	var c: int=int(n["dimensions"][0])
	var r: int=int(n["dimensions"][1])
	if not integer(n["dimensions"][0],2,801) or not integer(n["dimensions"][1],2,801) or c*r>400000 or not Store.finite_number(n.get("step")) or n["step"]<0.10 or n["step"]>1:
		return false
	if not n.get("rows") is Array or n["rows"].size()!=r:
		return false
	var count:=0
	for row in n["rows"]:
		if not row is Array or row.size()>c:
			return false
		var last:=-1
		for pair in row:
			if not pair is Array or pair.size()!=2 or not integer(pair[0],0,c-1) or not integer(pair[1],0,c-1) or pair[0]<=last or pair[1]<pair[0]:
				return false
			last=int(pair[1])
			count+=int(pair[1])-int(pair[0])+1
	if not integer(n.get("reachable"),1,c*r) or count!=int(n["reachable"]):
		return false
	if not n.get("waypoints") is Array or n["waypoints"].size()>128:
		return false
	for pt in n["waypoints"]:
		if not finite_vec(pt,2,40):
			return false
	if not m.get("levels") is Array or m["levels"].size()!=1 or not m["levels"][0] is Dictionary or m["levels"][0].get("id")!="ground" or m["levels"][0].get("z")!=0:
		return false
	return true

static func read_payload(m:Dictionary,beauty:PackedByteArray,depth:PackedByteArray,ids:PackedByteArray) -> Dictionary:
	if not manifest_valid(m):
		return {}
	var W:=int(m["resolution"][0])
	var H:=int(m["resolution"][1])
	if beauty.size()<24 or beauty.size()>MAX_BYTES or depth.size()!=W*H*2 or ids.size()!=W*H*2:
		return {}
	# PNG IHDR is big-endian, verify dimensions before allocating decoded texture.
	if beauty.slice(0,8)!=PackedByteArray([137,80,78,71,13,10,26,10]) or beauty.slice(12,16).get_string_from_ascii()!="IHDR":
		return {}
	var iw: int=(int(beauty[16])<<24)|(int(beauty[17])<<16)|(int(beauty[18])<<8)|int(beauty[19])
	var ih: int=(int(beauty[20])<<24)|(int(beauty[21])<<16)|(int(beauty[22])<<8)|int(beauty[23])
	if iw!=W or ih!=H:
		return {}
	if Zip.digest(beauty)!=m["hashes"]["beauty.png"] or Zip.digest(depth)!=m["hashes"]["depth.u16"] or Zip.digest(ids)!=m["hashes"]["ids.u16"]:
		return {}
	var im:=Image.new()
	if im.load_png_from_buffer(beauty)!=OK or im.get_width()!=W or im.get_height()!=H:
		return {}
	var nav:=Nav.new()
	nav.setup(m,depth)
	if nav.nearest(Nav.vec(m["spawn"]),0.4)==null:
		return {}
	return {"manifest":m,"image":im,"depth":depth,"nav":nav}

static func fail_copy(folder:String,reason:String)->Dictionary:
	for name in CONTENT:
		DirAccess.remove_absolute(folder.path_join(name))
	DirAccess.remove_absolute(folder.path_join("ready.txt"))
	DirAccess.remove_absolute(folder)
	return {"error":reason}

static func import_pack(path:String) -> Dictionary:
	var entries:=Zip.inspect(path)
	if entries.is_empty() or not entries.has("scene.json") or int(entries["scene.json"])>256*1024:
		return {"error":"VMAP25D inválido ou acima dos limites."}
	var file:=FileAccess.open(path,FileAccess.READ)
	if file==null or file.get_length()>MAX_BYTES:
		return {"error":"Pacote acima de 24 MB."}
	for k in CONTENT:
		if not entries.has(k):
			return {"error":"Pacote incompleto."}
	for k in entries:
		if k not in CONTENT and k not in OPTIONAL:
			return {"error":"Arquivo não permitido no VMAP25D."}
		# Bundled web scripts are never extracted or executed in the native engine.
		if k in OPTIONAL and int(entries[k])>512*1024:
			return {"error":"Recurso auxiliar acima do limite."}
	var reader:=ZIPReader.new()
	if reader.open(path)!=OK:
		return {"error":"Não foi possível abrir VMAP25D."}
	var bytes:=reader.read_file("scene.json")
	var parser:=JSON.new()
	if bytes.size()!=entries["scene.json"] or parser.parse(bytes.get_string_from_utf8())!=OK or not manifest_valid(parser.data):
		reader.close()
		return {"error":"Manifesto 2.5D inválido."}
	var m:Dictionary=parser.data
	var expect:=int(m["resolution"][0])*int(m["resolution"][1])*2
	if entries["depth.u16"]!=expect or entries["ids.u16"]!=expect or entries["beauty.png"]>MAX_BYTES:
		reader.close()
		return {"error":"Dimensões de camadas incorretas."}
	var beauty:=reader.read_file("beauty.png")
	var depth:=reader.read_file("depth.u16")
	var ids:=reader.read_file("ids.u16")
	reader.close()
	if read_payload(m,beauty,depth,ids).is_empty():
		return {"error":"Falha de integridade das camadas."}
	var id:="p25_"+Store.unique_id()
	var folder:=ROOT.path_join(id)
	if DirAccess.make_dir_recursive_absolute(folder)!=OK:
		return {"error":"Falha ao criar biblioteca 2.5D."}
	var data:=[bytes,beauty,depth,ids]
	for i in range(CONTENT.size()):
		var f:=FileAccess.open(folder.path_join(CONTENT[i]),FileAccess.WRITE)
		if f==null:
			return fail_copy(folder,"Falha ao salvar mapa; importação não concluída.")
		f.store_buffer(data[i])
		f.flush()
		var err:=f.get_error()
		f.close()
		if err!=OK:
			return fail_copy(folder,"Falha ao copiar mapa; importação não concluída.")
	var marker:=FileAccess.open(folder.path_join("ready.txt"),FileAccess.WRITE)
	if marker==null:
		return fail_copy(folder,"Não foi possível concluir a importação.")
	marker.store_string("ready")
	marker.flush()
	var marker_error:=marker.get_error()
	marker.close()
	if marker_error!=OK:return fail_copy(folder,"Não foi possível confirmar a importação.")
	return {"id":id,"name":m["title"]}

static func load_manifest(id:String) -> Dictionary:
	if not safe_id(id) or not FileAccess.file_exists(ROOT.path_join(id).path_join("ready.txt")):
		return {}
	var m:Variant=Store.read(ROOT.path_join(id).path_join("scene.json"))
	return m if manifest_valid(m) else {}

static func load_map(id:String) -> Dictionary:
	var m:=load_manifest(id)
	if m.is_empty():return {}
	var folder:=ROOT.path_join(id)
	var limit:=int(m["resolution"][0])*int(m["resolution"][1])*2
	return read_payload(m,Scenes.read_bytes(folder.path_join("beauty.png"),MAX_BYTES),Scenes.read_bytes(folder.path_join("depth.u16"),limit),Scenes.read_bytes(folder.path_join("ids.u16"),limit))

static func list_maps() -> Array[Dictionary]:
	var result:Array[Dictionary]=[]
	var dir:=DirAccess.open(ROOT)
	if dir==null:return result
	for id in dir.get_directories():
		var m:=load_manifest(id)
		if not m.is_empty():
			result.append({"id":id,"name":m["title"]+" · 2.5D"})
	return result
