extends Control
signal message(text:String)
signal selection_changed(text:String)
signal request_sprite
const Chrome=preload("res://scripts/tabletop/ui_theme.gd")
const Files=preload("res://scripts/tabletop/map25d_files.gd")
const Nav=preload("res://scripts/tabletop/map25d_nav.gd")
const Store=preload("res://scripts/store.gd")
const SHADER=preload("res://scripts/tabletop/map25d_depth.gdshader")
const DEMO=preload("res://assets/explorer.svg")
const ART_ROOT="user://tabletop25d"
const VIEW_PREFS="user://tabletop25d_view.cfg"
const DEFAULT_VISUAL_SCALE:=1.85
const MIN_VISUAL_SCALE:=1.0
const MAX_VISUAL_SCALE:=3.5
const MIN_SCREEN_HEIGHT:=27.0
var map_id:=""
var map_name:=""
var nav:Nav
var art:ImageTexture
var depth_tex:ImageTexture
var content:Node2D
var pawns:Array[Dictionary]=[]
var selected:=-1
var moving:=false
var dirty:=false
var saving_allowed:=true
var center:=Vector2.ZERO
var fit:=1.0
var zoom:=1.0
var occlusion:=true
var show_nav:=false
var show_path:=false
var board_angle:=0.0
var layers_menu:MenuButton
var rotate_menu:MenuButton
var controls:PanelContainer
var hud_top:=88.0
var hud_bottom:=136.0
var presenting:=false
var scale_label:Label
var remove_confirm:ConfirmationDialog
var remove_id:=""
var touches:Dictionary={}
var gesture_start:=Vector2.ZERO
var camera_start:=Vector2.ZERO
var dragged:=false
var pinch:=false
var pinch_distance:=1.0
var pinch_zoom:=1.0
var pinch_world:=Vector2.ZERO
var pinch_angle:=0.0
var pinch_board_angle:=0.0
var pinch_twisting:=false
var mouse_down:=false

func _ready()->void:
	mouse_filter=Control.MOUSE_FILTER_STOP
	clip_contents=true
	content=Node2D.new()
	add_child(content)
	load_view_prefs()
	build_controls()
	resized.connect(_resize)
	hide()
	set_process(false)

func button(title:String,callback:Callable)->Button:
	return Chrome.action(title,callback)

func build_controls()->void:
	controls=PanelContainer.new()
	add_child(controls)
	controls.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	controls.offset_left=12
	controls.offset_right=-12
	controls.offset_top=-134
	controls.offset_bottom=-72
	var scroll:=ScrollContainer.new()
	scroll.vertical_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	controls.add_child(scroll)
	var row:=HBoxContainer.new()
	row.add_theme_constant_override("separation",7)
	scroll.add_child(row)
	var add:=Chrome.menu("+ Miniatura  ▾",["Personagem padrão","Importar imagem"],[func():add_pawn("demo.png","Agente"),func():request_sprite.emit()])
	Chrome.accent(add)
	row.add_child(add)
	row.add_child(button("Selecionar",cycle_pawn))
	row.add_child(button("Boneco −",func():adjust_pawn_scale(-0.25)))
	scale_label=Label.new()
	scale_label.text="185%"
	scale_label.custom_minimum_size.x=48
	scale_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	scale_label.add_theme_color_override("font_color",Chrome.GOLD)
	row.add_child(scale_label)
	row.add_child(button("Boneco +",func():adjust_pawn_scale(0.25)))
	row.add_child(button("Remover",func():
		if selected>=0:
			remove_id=pawns[selected]["id"]
			remove_confirm.popup_centered()))
	var separator:=VSeparator.new()
	row.add_child(separator)
	row.add_child(button("Zoom −",func():zoom_at(view_center(),0.8)))
	row.add_child(button("Zoom +",func():zoom_at(view_center(),1.25)))
	row.add_child(button("Centro",reset_view))
	rotate_menu=Chrome.menu("Girar  ▾",["Girar −15°","Girar +15°","Girar −90°","Girar +90°","Restaurar orientação"],[func():rotate_board(-15),func():rotate_board(15),func():rotate_board(-90),func():rotate_board(90),reset_orientation])
	row.add_child(rotate_menu)
	layers_menu=Chrome.menu("Camadas  ▾",["Oclusão","Áreas livres","Linha de trajetória"],[func():occlusion=not occlusion;refresh_layer_menu();update_pawns();message.emit("Oclusão ligada." if occlusion else "Oclusão desligada."),func():show_nav=not show_nav;refresh_layer_menu();queue_redraw(),toggle_path])
	row.add_child(layers_menu)
	for i in range(3):layers_menu.get_popup().set_item_as_checkable(i,true)
	refresh_layer_menu()
	remove_confirm=ConfirmationDialog.new()
	remove_confirm.title="Remover miniatura?"
	remove_confirm.dialog_text="A imagem original será preservada."
	remove_confirm.theme=Chrome.theme()
	remove_confirm.confirmed.connect(func():
		for i in range(pawns.size()):
			if pawns[i]["id"]==remove_id:
				choose(i)
				remove_pawn()
				break)
	add_child(remove_confirm)

func update_scale_label()->void:
	if is_instance_valid(scale_label):
		scale_label.text="%d%%" % roundi(float(pawns[selected]["visual_scale"])*100) if selected>=0 and selected<pawns.size() else "—"

func set_hud_insets(top:float,bottom:float)->void:
	if is_equal_approx(hud_top,top) and is_equal_approx(hud_bottom,bottom):return
	hud_top=top
	hud_bottom=bottom
	_resize()

func view_center()->Vector2:
	if presenting:return size/2.0
	return Vector2(size.x/2.0,(hud_top+maxf(hud_top,size.y-hud_bottom))/2.0)

func load_view_prefs()->void:
	var prefs:=ConfigFile.new()
	if prefs.load(VIEW_PREFS)==OK:
		var value:Variant=prefs.get_value("display","show_path",false)
		if value is bool:show_path=value

func refresh_layer_menu()->void:
	if not is_instance_valid(layers_menu):return
	var p:=layers_menu.get_popup()
	p.set_item_checked(0,occlusion)
	p.set_item_checked(1,show_nav)
	p.set_item_checked(2,show_path)

func toggle_path()->void:
	show_path=not show_path
	refresh_layer_menu()
	queue_redraw()
	var prefs:=ConfigFile.new()
	prefs.set_value("display","show_path",show_path)
	var err:=prefs.save(VIEW_PREFS)
	message.emit(("Trajetória visível." if show_path else "Trajetória oculta.") if err==OK else "Preferência alterada nesta sessão; não foi possível salvar.")

func rotated_extent(extent:Vector2)->Vector2:
	var c:=absf(cos(board_angle))
	var s:=absf(sin(board_angle))
	return Vector2(c*extent.x+s*extent.y,s*extent.x+c*extent.y)

func fit_scale()->float:
	var available:=size.y if presenting else size.y-hud_top-hud_bottom
	var extent:=rotated_extent(Vector2(nav.dimensions))
	return maxf(.08,minf(size.x/extent.x,maxf(140.0,available)/extent.y))

# Art, depth mask, sprites and route all live in the original map pixel space.
# Rotate only the common screen transform; hit testing uses its exact inverse.
func map_transform()->Transform2D:
	return Transform2D(board_angle,Vector2.ONE*zoom,0.0,view_center()-center.rotated(board_angle)*zoom)

func update_camera()->void:
	if not is_instance_valid(content):return
	content.transform=map_transform()
	update_pawns()

func _resize()->void:
	if nav==null:return
	var old:=fit
	fit=fit_scale()
	zoom=clampf(zoom*fit/maxf(old,.001),fit,fit*6)
	clamp_camera()
	update_camera()

func clamp_camera()->void:
	var span:=rotated_extent(size)/zoom
	var d:=Vector2(nav.dimensions)
	center.x=d.x/2 if span.x>d.x else clampf(center.x,span.x*.18,d.x-span.x*.18)
	center.y=d.y/2 if span.y>d.y else clampf(center.y,span.y*.12,d.y-span.y*.12)

func reset_view()->void:
	if nav==null:return
	fit=fit_scale()
	center=Vector2(nav.dimensions)/2
	zoom=fit
	update_camera()

func to_map(p:Vector2)->Vector2:
	return map_transform().affine_inverse()*p

func to_screen(p:Vector2)->Vector2:
	return map_transform()*p

func screen_delta_to_map(p:Vector2)->Vector2:
	return p.rotated(-board_angle)/maxf(zoom,.001)

func zoom_at(p:Vector2,factor:float)->void:
	if nav==null:return
	var q:=to_map(p)
	zoom=clampf(zoom*factor,fit,fit*6)
	center=q-screen_delta_to_map(p-view_center())
	clamp_camera()
	update_camera()

func rotate_board(degrees:float)->void:
	if nav==null:return
	reset_gesture()
	var old_fit:=fit
	board_angle=wrapf(board_angle+deg_to_rad(degrees),-PI,PI)
	fit=fit_scale()
	zoom=clampf(zoom*fit/maxf(old_fit,.001),fit,fit*6)
	clamp_camera()
	update_camera()
	message.emit("Rotação da mesa: %d°"%roundi(rad_to_deg(board_angle)))

func reset_orientation()->void:
	if nav==null:return
	rotate_board(-rad_to_deg(board_angle))

func open_map(id:String)->bool:
	var data:=Files.load_map(id)
	if data.is_empty():return false
	if map_id!="" and not save_state():return false
	for p in pawns:free_pawn(p)
	pawns.clear()
	selected=-1
	moving=false
	nav=data["nav"]
	art=ImageTexture.create_from_image(data["image"])
	var img:=Image.create_from_data(nav.dimensions.x,nav.dimensions.y,false,Image.FORMAT_RG8,data["depth"])
	if img==null or img.is_empty():return false
	depth_tex=ImageTexture.create_from_image(img)
	map_id=id
	map_name=data["manifest"]["title"]
	saving_allowed=true
	board_angle=0.0
	reset_gesture()
	load_state()
	show()
	set_process(true)
	reset_view()
	if pawns.is_empty() and saving_allowed:add_pawn("demo.png","Agente")
	if not pawns.is_empty():choose(0)
	update_pawns()
	return true

func close_map()->bool:
	if not save_state():return false
	reset_gesture()
	hide()
	set_process(false)
	return true

func reset_gesture()->void:
	touches.clear()
	pinch=false
	pinch_twisting=false
	dragged=false
	mouse_down=false

func set_presenting(active:bool)->void:
	presenting=active
	controls.visible=not active
	reset_gesture()
	_resize()

func _draw()->void:
	draw_rect(Rect2(Vector2.ZERO,size),Chrome.INK)
	if art==null or nav==null:return
	draw_set_transform_matrix(map_transform())
	draw_texture(art,Vector2.ZERO)
	if show_nav:
		var n:Dictionary=nav.info["nav"]
		for j in range(nav.rows):
			for pair in n["rows"][j]:
				var a:float=int(pair[0])-.5
				var b:float=int(pair[1])+.5
				var o:=nav.origin
				var s:=nav.step
				var poly:=PackedVector2Array([nav.project(o+Vector2(a,j-.5)*s),nav.project(o+Vector2(b,j-.5)*s),nav.project(o+Vector2(b,j+.5)*s),nav.project(o+Vector2(a,j+.5)*s)])
				draw_colored_polygon(poly,Color(0.18,0.85,0.94,0.15))
	if show_path and selected>=0 and selected<pawns.size():
		var p:Dictionary=pawns[selected]
		var path:PackedVector2Array=p["path"]
		if path.size()>0:
			var points:=PackedVector2Array([nav.project(p["p"])])
			for i in range(p["index"],path.size()):
				points.append(nav.project(path[i]))
			if points.size()>1:draw_polyline(points,Color(p["color"]),1.8,true)
	draw_set_transform(Vector2.ZERO)

func ring_texture(color:Color,sel:bool)->ImageTexture:
	var im:=Image.create(64,32,false,Image.FORMAT_RGBA8)
	var ring:=Color(color,1)
	for y in range(32):
		for x in range(64):
			var r:=Vector2((x-31.5)/30.0,(y-15.5)/14.0).length()
			if r<=1:
				if r>0.82:im.set_pixel(x,y,ring if sel else Color(color,0.65))
				else:im.set_pixel(x,y,Color(0.025,0.055,0.08,0.65))
	return ImageTexture.create_from_image(im)

func make_sprite(texture:Texture2D)->Sprite2D:
	var s:=Sprite2D.new()
	s.centered=false
	s.texture=texture
	var mat:=ShaderMaterial.new()
	mat.shader=SHADER
	mat.set_shader_parameter("scene_depth",depth_tex)
	mat.set_shader_parameter("map_dimensions",Vector2(nav.dimensions))
	mat.set_shader_parameter("quantization",nav.quant)
	s.material=mat
	content.add_child(s)
	return s

func load_texture(asset:String)->Texture2D:
	if asset=="demo.png":return DEMO
	var result:=Store.texture(asset,ART_ROOT)
	return result if result!=null else DEMO

func create_pawn(data:Dictionary)->Dictionary:
	var p:=Nav.vec(data["p"])
	var sprite:=make_sprite(load_texture(data.get("asset","demo.png")))
	var ring_idle:=ring_texture(Color(data["color"]),false)
	var ring_selected:=ring_texture(Color(data["color"]),true)
	var ring:=make_sprite(ring_idle)
	return {"id":data["id"],"name":data["name"],"p":p,"asset":data["asset"],"height":float(data.get("height",1.65)),"visual_scale":float(data.get("visual_scale",DEFAULT_VISUAL_SCALE)),"color":data["color"],"sprite":sprite,"ring":ring,"ring_idle":ring_idle,"ring_selected":ring_selected,"path":PackedVector2Array(),"index":0}

func free_pawn(p:Dictionary)->void:
	if is_instance_valid(p.get("sprite")):p["sprite"].free()
	if is_instance_valid(p.get("ring")):p["ring"].free()

func add_pawn(asset:String,title:String)->bool:
	if not saving_allowed or pawns.size()>=Store.MAX_ACTORS or nav==null:
		message.emit("Limite de miniaturas ou mapa bloqueado.")
		return false
	var spawn:=Nav.vec(nav.info["spawn"])
	var pt:Variant=null
	for radius in range(0,6):
		for j in range(8):
			var p:Variant=nav.nearest(spawn+Vector2.from_angle(j*TAU/8)*radius*.75,0.5)
			if p==null:continue
			if not pawns.any(func(actor:Dictionary): return Vector2(actor["p"]).distance_to(p)<0.65):
				pt=p
				break
		if pt!=null:break
	if pt==null:
		message.emit("Sem posição livre para miniatura.")
		return false
	var color:String=["#75e8fb","#ffbc6e","#f67bd6","#8bdfa0"][pawns.size()%4]
	var p:=create_pawn({"id":Store.unique_id(),"name":title.strip_edges().left(64) if not title.strip_edges().is_empty() else "Agente","p":[pt.x,pt.y],"asset":asset,"height":1.65,"visual_scale":DEFAULT_VISUAL_SCALE,"color":color})
	pawns.append(p)
	choose(pawns.size()-1)
	dirty=true
	save_state()
	return true

func choose(index:int)->void:
	selected=index if index>=0 and index<pawns.size() else -1
	selection_changed.emit(pawns[selected]["name"]+" · 2.5D · "+str(roundi(float(pawns[selected]["visual_scale"])*100))+"%" if selected>=0 else "Nenhuma miniatura")
	update_pawns()

func cycle_pawn()->void:
	if not pawns.is_empty():choose((selected+1)%pawns.size())

func adjust_pawn_scale(delta:float)->bool:
	if selected<0 or not saving_allowed:return false
	var p:Dictionary=pawns[selected]
	var old:float=p["visual_scale"]
	p["visual_scale"]=clampf(old+delta,MIN_VISUAL_SCALE,MAX_VISUAL_SCALE)
	if is_equal_approx(old,p["visual_scale"]):return true
	dirty=true
	if not save_state():
		p["visual_scale"]=old
		update_pawns()
		message.emit("Não foi possível salvar o tamanho.")
		return false
	choose(selected)
	message.emit("Tamanho visual: "+str(roundi(float(p["visual_scale"])*100))+"%")
	return true

func remove_pawn()->void:
	if selected<0 or not saving_allowed:return
	var p:Dictionary=pawns[selected]
	free_pawn(p)
	pawns.remove_at(selected)
	choose(mini(selected,pawns.size()-1))
	dirty=true
	save_state()

func set_sprite(s:Sprite2D,rect:Rect2,foot_depth:float,height_depth:float,zorder:int)->void:
	s.position=rect.position
	s.scale=rect.size/Vector2(s.texture.get_size())
	s.z_index=zorder
	var mat:ShaderMaterial=s.material
	mat.set_shader_parameter("sprite_rect",Vector4(rect.position.x,rect.position.y,rect.size.x,rect.size.y))
	mat.set_shader_parameter("foot_depth",foot_depth)
	mat.set_shader_parameter("height_depth",height_depth)
	mat.set_shader_parameter("use_occlusion",occlusion)

func update_pawns()->void:
	update_scale_label()
	if nav==null:return
	var ordered:=pawns.duplicate()
	ordered.sort_custom(func(a:Dictionary,b:Dictionary):return nav.depth_at(a["p"])>nav.depth_at(b["p"]))
	for rank in range(ordered.size()):
		var p:Dictionary=ordered[rank]
		var foot:=nav.project(p["p"])
		var head:=nav.project(p["p"],p["height"])
		var vscale:float=p["visual_scale"]
		# Screen-space readability floor at overview, natural world zoom when close.
		var h:=maxf(maxf(12.0,foot.y-head.y)*vscale,MIN_SCREEN_HEIGHT*vscale/DEFAULT_VISUAL_SCALE/maxf(zoom,.001))
		var sprite:Sprite2D=p["sprite"]
		var aspect:=float(sprite.texture.get_width())/float(sprite.texture.get_height())
		var w:=h*clampf(aspect,.25,1.6)
		var fd:=nav.depth_at(p["p"])
		var ring:Sprite2D=p["ring"]
		ring.texture=p["ring_selected"] if pawns.find(p)==selected else p["ring_idle"]
		var ring_w:=maxf(12.0/maxf(zoom,.001),absf(nav.basis_x.x)*.70)
		var ring_h:=maxf(4.0,ring_w*.46)
		set_sprite(ring,Rect2(foot-Vector2(ring_w,ring_h)*.5,Vector2(ring_w,ring_h)),fd,0,rank*2)
		set_sprite(sprite,Rect2(Vector2(foot.x-w*.5,foot.y-h),Vector2(w,h)),fd,float(nav.depth_coeff[3])*float(p["height"]),rank*2+1)
	queue_redraw()

func move_selected(destination:Vector2)->bool:
	if not saving_allowed or selected<0:return false
	var path:=nav.route(pawns[selected]["p"],destination)
	if path.is_empty():
		message.emit("Área bloqueada ou sem trajeto.")
		return false
	pawns[selected]["path"]=path
	pawns[selected]["index"]=0
	moving=true
	queue_redraw()
	message.emit("Movendo "+pawns[selected]["name"]+"…")
	return true

func _process(delta:float)->void:
	if not moving:return
	var any_moving:=false
	for p in pawns:
		var path:PackedVector2Array=p["path"]
		var i:int=p["index"]
		if path.is_empty():continue
		var distance:=delta*2.9
		while i<path.size() and distance>0:
			var pos:Vector2=p["p"]
			var d:=pos.distance_to(path[i])
			if d<=distance:
				p["p"]=path[i]
				i+=1
				distance-=d
			else:
				p["p"]=pos.move_toward(path[i],distance)
				distance=0
		p["index"]=i
		if i>=path.size():
			p["path"]=PackedVector2Array()
			p["index"]=0
			dirty=true
			save_state()
			message.emit("Destino alcançado · "+p["name"])
		else:
			any_moving=true
	moving=any_moving
	update_pawns()

func tap(screen:Vector2)->void:
	var px:=to_map(screen)
	var nearest:=-1
	var best_depth:=INF
	for i in range(pawns.size()):
		var actor:Dictionary=pawns[i]
		var sprite:Sprite2D=actor["sprite"]
		var rect:=Rect2(sprite.position,Vector2(sprite.texture.get_size())*sprite.scale)
		if not rect.grow(7.0/maxf(zoom,.001)).has_point(px):continue
		if occlusion:
			var frac:=clampf((rect.end.y-px.y)/maxf(rect.size.y,.001),0,1)
			if nav.is_occluded(px,actor["p"],float(actor["height"])*frac,.10):continue
		var depth:=nav.depth_at(actor["p"])
		if depth<best_depth:
			nearest=i
			best_depth=depth
	if nearest>=0:
		choose(nearest)
		return
	var p:Variant=nav.ground_hit(px)
	if p==null:message.emit("Área bloqueada ou sem trajeto.")
	else:move_selected(p)

func _gui_input(event:InputEvent)->void:
	if nav==null:return
	if event is InputEventScreenTouch:
		if event.pressed:
			touches[event.index]=event.position
			if touches.size()==1:
				gesture_start=event.position;camera_start=center;dragged=false;pinch=false
			elif touches.size()==2:
				var points:=touches.values()
				pinch=true;dragged=true
				pinch_distance=maxf(1,Vector2(points[0]).distance_to(points[1]))
				pinch_zoom=zoom
				pinch_world=to_map((Vector2(points[0])+Vector2(points[1]))/2)
				pinch_angle=(Vector2(points[1])-Vector2(points[0])).angle()
				pinch_board_angle=board_angle
				pinch_twisting=false
		elif touches.has(event.index):
			touches.erase(event.index)
			if touches.is_empty():
				if not dragged and not pinch:tap(event.position)
				reset_gesture()
			else:
				gesture_start=touches.values()[0];camera_start=center;dragged=true;pinch=false
		accept_event()
	elif event is InputEventScreenDrag and touches.has(event.index):
		touches[event.index]=event.position
		if touches.size()==2 and pinch:
			var points:=touches.values()
			var middle:Vector2=(Vector2(points[0])+Vector2(points[1]))/2
			var angle_delta:=wrapf((Vector2(points[1])-Vector2(points[0])).angle()-pinch_angle,-PI,PI)
			if absf(angle_delta)>=deg_to_rad(10.0):pinch_twisting=true
			if pinch_twisting:
				board_angle=wrapf(pinch_board_angle+angle_delta,-PI,PI)
				fit=fit_scale()
			zoom=clampf(pinch_zoom*Vector2(points[0]).distance_to(points[1])/pinch_distance,fit,fit*6)
			center=pinch_world-screen_delta_to_map(middle-view_center())
		elif touches.size()==1:
			var d:Vector2=event.position-gesture_start
			if d.length()>8:dragged=true
			if dragged:center=camera_start-screen_delta_to_map(d)
		clamp_camera();update_camera();accept_event()
	elif event is InputEventMouseButton and not OS.has_feature("mobile"):
		if event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			zoom_at(event.position,1.2 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 0.83)
		elif event.button_index==MOUSE_BUTTON_LEFT:
			if event.pressed:
				mouse_down=true;dragged=false;gesture_start=event.position;camera_start=center
			elif mouse_down:
				if not dragged:tap(event.position)
				mouse_down=false
		accept_event()
	elif event is InputEventMouseMotion and mouse_down and not OS.has_feature("mobile"):
		var d:Vector2=event.position-gesture_start
		if d.length()>7:dragged=true
		if dragged:
			center=camera_start-screen_delta_to_map(d);clamp_camera();update_camera()
		accept_event()

func valid_state(v:Variant)->bool:
	if not v is Dictionary or v.get("version")!=1 or not v.get("pawns") is Array or v["pawns"].size()>Store.MAX_ACTORS:return false
	var ids:={}
	for p in v["pawns"]:
		if not p is Dictionary or not p.get("id") is String or p["id"].is_empty() or ids.has(p["id"]) or not p.get("name") is String or p["name"].length()>64 or not Store.valid_asset(p.get("asset")) or not p.get("color") is String or not Color.html_is_valid(p["color"]) or not Files.finite_vec(p.get("p"),2,40) or nav.nearest(Nav.vec(p["p"]),.40)==null or not Store.finite_number(p.get("height")) or p["height"]<.5 or p["height"]>4:return false
		if p.has("visual_scale") and (not Store.finite_number(p["visual_scale"]) or p["visual_scale"]<MIN_VISUAL_SCALE or p["visual_scale"]>MAX_VISUAL_SCALE):return false
		ids[p["id"]]=true
	return true

func load_state()->void:
	var folder:=Files.ROOT.path_join(map_id)
	var had:=false
	for name in ["state.json","state.backup.json"]:
		var path:=folder.path_join(name)
		if not FileAccess.file_exists(path):continue
		had=true
		var data:Variant=Store.read(path)
		if valid_state(data):
			for p in data["pawns"]:pawns.append(create_pawn(p))
			dirty=false
			return
	if had:
		saving_allowed=false
		message.emit("Estado 2.5D danificado. Salvamento bloqueado para proteger o backup.")
	dirty=false

func save_state()->bool:
	if map_id=="" or not dirty and not moving:return true
	if not saving_allowed:return false
	var folder:=Files.ROOT.path_join(map_id)
	var records:Array=[]
	for p in pawns:
		var pos:Variant=nav.nearest(p["p"],0.55)
		if pos==null:return false
		records.append({"id":p["id"],"name":p["name"],"asset":p["asset"],"height":p["height"],"visual_scale":p["visual_scale"],"color":p["color"],"p":[pos.x,pos.y]})
	var state:={"version":1,"pawns":records}
	if not valid_state(state):return false
	var temp:=folder.path_join("state.tmp")
	var dest:=folder.path_join("state.json")
	var backup:=folder.path_join("state.backup.json")
	var f:=FileAccess.open(temp,FileAccess.WRITE)
	if f==null:return false
	f.store_string(JSON.stringify(state));f.flush();var err:=f.get_error();f.close()
	if err!=OK or not valid_state(Store.read(temp)):return false
	if FileAccess.file_exists(dest):
		if valid_state(Store.read(dest)):
			if DirAccess.rename_absolute(dest,backup)!=OK:return false
		elif DirAccess.rename_absolute(dest,folder.path_join("state_invalid_"+Store.unique_id()+".json"))!=OK:return false
	if DirAccess.rename_absolute(temp,dest)!=OK:return false
	dirty=false
	return true
