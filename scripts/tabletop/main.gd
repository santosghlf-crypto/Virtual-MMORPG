extends Node

const Store = preload("res://scripts/store.gd")
const Stage = preload("res://scripts/tabletop/world.gd")
var stage: Stage
var ui: CanvasLayer
var status: Label
var selection: Label
var editor_bar: PanelContainer
var footer: PanelContainer
var show_button: Button
var file_dialog: FileDialog
var confirm: ConfirmationDialog

const Scenes = preload("res://scripts/tabletop/scene_files.gd")
const Groups = preload("res://scripts/tabletop/map_groups.gd")
const Campaign = preload("res://scripts/tabletop/campaign_files.gd")
const Chrome = preload("res://scripts/tabletop/ui_theme.gd")
const BUILD_LABEL = "0.4.3 · UI02"
var chrome_theme:Theme
var scene_title:Label
var scene_mode:Label
var view_menu:MenuButton
const Map25Files=preload("res://scripts/tabletop/map25d_files.gd")
const Map25View=preload("res://scripts/tabletop/map25d_view.gd")
var map25: Map25View
var mode25:=false
var group_data: Dictionary = {}
var tab_panel: PanelContainer
var tab_row: HBoxContainer
var group_panel: PopupPanel
var group_select: OptionButton
var group_title: LineEdit
var group_map: OptionButton
var light_panel: PopupPanel
var light_mode: OptionButton
var light_quality: OptionButton
var light_kind: OptionButton
var light_color: ColorPickerButton
var light_energy: SpinBox
var light_range: SpinBox
var light_height: SpinBox
var light_shadow: CheckBox
var light_list: OptionButton
var import_mode := 0
var library: PopupPanel
var library_list: ItemList
var object_panel: PopupPanel
var object_list: OptionButton
var dirty := false
var saving_allowed := true
var autosave: Timer
var pawn_panel: PopupPanel
var pawn_list: OptionButton
var pawn_name: LineEdit
var pawn_height: SpinBox
var pawn_heading: SpinBox
var pawn_color: OptionButton
var pawn_models: OptionButton
var pending_pawn := ""
var pending_map := ""
var remove_pawn_confirm: ConfirmationDialog
const BASE_COLORS = ["#242a32","#ba8547","#a34848","#4d87bc","#4a9b75","#916db5","#e1dfd5"]

func _ready() -> void:
	Engine.max_fps = 60
	stage = Stage.new()
	add_child(stage)
	group_data = Groups.load_index()
	build_ui()
	stage.changed.connect(mark_dirty)
	stage.selection_changed.connect(func(title: String): selection.text = title)
	autosave = Timer.new()
	autosave.wait_time = 1.0
	autosave.one_shot = true
	autosave.timeout.connect(save_if_dirty)
	add_child(autosave)
	load_local()

func button(title:String,callback:Callable)->Button:
	return Chrome.action(title,callback)

func build_ui()->void:
	ui=CanvasLayer.new()
	add_child(ui)
	var root:=Control.new()
	ui.add_child(root)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter=Control.MOUSE_FILTER_IGNORE
	chrome_theme=Chrome.theme()
	root.theme=chrome_theme
	map25=Map25View.new()
	root.add_child(map25)
	map25.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	map25.message.connect(message)
	map25.selection_changed.connect(func(title:String):selection.text=title)
	map25.request_sprite.connect(open_25d_sprite)

	editor_bar=PanelContainer.new()
	root.add_child(editor_bar)
	editor_bar.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	editor_bar.offset_left=12
	editor_bar.offset_right=-12
	editor_bar.offset_top=10
	editor_bar.offset_bottom=72
	var row:=HBoxContainer.new()
	editor_bar.add_child(row)
	var identity:=VBoxContainer.new()
	identity.add_theme_constant_override("separation",0)
	identity.custom_minimum_size.x=220
	identity.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	row.add_child(identity)
	var eyebrow:=HBoxContainer.new()
	eyebrow.add_theme_constant_override("separation",8)
	identity.add_child(eyebrow)
	var brand:=Label.new()
	brand.text="VIRTUAL  /  TABLETOP"
	brand.add_theme_color_override("font_color",Chrome.GOLD)
	brand.add_theme_font_size_override("font_size",13)
	eyebrow.add_child(brand)
	scene_title=Label.new()
	scene_title.text=stage.map_name
	scene_title.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	scene_title.add_theme_font_size_override("font_size",23)
	identity.add_child(scene_title)
	scene_mode=Label.new()
	scene_mode.text="MESA 3D"
	scene_mode.add_theme_color_override("font_color",Chrome.CYAN)
	scene_mode.add_theme_font_size_override("font_size",12)
	eyebrow.add_child(scene_mode)
	identity.move_child(scene_title,1)
	# Scroll rather than clipping or widening the entire scene on narrow displays.
	var actions_scroll:=ScrollContainer.new()
	actions_scroll.vertical_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	actions_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_AUTO
	actions_scroll.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	actions_scroll.size_flags_stretch_ratio=3.0
	row.add_child(actions_scroll)
	var actions:=HBoxContainer.new()
	actions_scroll.add_child(actions)
	var library_button:=button("Cenários",show_library)
	Chrome.accent(library_button)
	actions.add_child(library_button)
	actions.add_child(button("Campanhas",show_groups))
	actions.add_child(button("Miniaturas",show_pawns))
	actions.add_child(button("Salvar",save_manual))
	actions.add_child(button("Apresentar",toggle_presentation))
	view_menu=Chrome.menu("Opções  ▾",["Centralizar câmera","60 FPS","30 FPS","Luz do cenário (3D)","Objetos (3D)","Alternar vista (3D)"],[center_current,func():Engine.max_fps=60,func():Engine.max_fps=30,show_lighting,show_objects,stage.toggle_projection])
	actions.add_child(view_menu)

	tab_panel=PanelContainer.new()
	root.add_child(tab_panel)
	tab_panel.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	tab_panel.offset_left=12
	tab_panel.offset_right=-12
	tab_panel.offset_top=88
	tab_panel.offset_bottom=150
	var tab_layout:=HBoxContainer.new()
	tab_panel.add_child(tab_layout)
	var tab_label:=Chrome.heading("ABAS")
	tab_label.add_theme_font_size_override("font_size",14)
	tab_layout.add_child(tab_label)
	var tabs:=ScrollContainer.new()
	tabs.vertical_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	tabs.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	tab_layout.add_child(tabs)
	tab_row=HBoxContainer.new()
	tabs.add_child(tab_row)
	refresh_tabs()

	footer=PanelContainer.new()
	root.add_child(footer)
	footer.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	footer.offset_left=12
	footer.offset_right=-12
	footer.offset_top=-64
	footer.offset_bottom=-10
	var bottom:=HBoxContainer.new()
	footer.add_child(bottom)
	var selected_col:=VBoxContainer.new()
	selected_col.add_theme_constant_override("separation",0)
	selected_col.custom_minimum_size.x=205
	bottom.add_child(selected_col)
	var selection_caption:=Label.new()
	selection_caption.text="PERSONAGEM"
	selection_caption.add_theme_color_override("font_color",Chrome.MUTED)
	selection_caption.add_theme_font_size_override("font_size",12)
	selected_col.add_child(selection_caption)
	selection=Label.new()
	selection.text="Nenhum selecionado"
	selection.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	selection.add_theme_color_override("font_color",Chrome.GOLD)
	selected_col.add_child(selection)
	status=Label.new()
	status.text="Selecione uma miniatura. Dois dedos: câmera e zoom."
	status.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	status.tooltip_text=status.text
	status.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	status.add_theme_color_override("font_color",Chrome.MUTED)
	status.add_theme_font_size_override("font_size",15)
	bottom.add_child(status)
	var build:=Label.new()
	build.text=BUILD_LABEL
	build.add_theme_font_size_override("font_size",12)
	build.add_theme_color_override("font_color",Chrome.MUTED)
	bottom.add_child(build)
	show_button=button("Voltar ao editor",toggle_presentation)
	Chrome.accent(show_button)
	root.add_child(show_button)
	show_button.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	show_button.offset_left=-195
	show_button.offset_right=-12
	show_button.offset_top=10
	show_button.hide()
	file_dialog=FileDialog.new()
	file_dialog.access=FileDialog.ACCESS_FILESYSTEM
	file_dialog.file_mode=FileDialog.FILE_MODE_OPEN_FILE
	file_dialog.use_native_dialog=true
	file_dialog.filters=PackedStringArray(["*.png,*.jpg,*.jpeg,*.webp;Imagens;image/png,image/jpeg,image/webp"])
	file_dialog.file_selected.connect(import_file)
	add_child(file_dialog)
	confirm=ConfirmationDialog.new()
	confirm.title="Carregar palco salvo?"
	confirm.dialog_text="Alterações ainda não salvas podem ser perdidas."
	confirm.confirmed.connect(load_local)
	add_child(confirm)
	build_library()
	build_objects()
	build_pawns()
	build_groups()
	build_lighting()
	for window in [file_dialog,confirm,library,object_panel,pawn_panel,group_panel,light_panel,remove_pawn_confirm]:
		window.theme=chrome_theme
	refresh_chrome()

func refresh_chrome()->void:
	if is_instance_valid(scene_title):
		scene_title.text=map25.map_name if mode25 else stage.map_name
		scene_mode.text="MESA 2.5D" if mode25 else "MESA 3D"
	if is_instance_valid(view_menu):
		for i in range(3,6):view_menu.get_popup().set_item_disabled(i,mode25)
	if is_instance_valid(map25) and is_instance_valid(tab_panel):
		map25.set_hud_insets(158.0 if tab_panel.visible else 88.0,136.0)

func message(text: String) -> void:
	status.text = text
	status.tooltip_text = text

func add_demo() -> void:
	if not saving_allowed:
		return
	if stage.spawn("demo.png",Stage.DEMO) == null:
		message("Limite de 16 miniaturas.")
		return
	save_if_dirty()

func open_import() -> void:
	import_mode = 0
	file_dialog.filters = PackedStringArray(["*.png,*.jpg,*.jpeg,*.webp;Imagens;image/png,image/jpeg,image/webp"])
	if not saving_allowed:
		return
	if stage.layer.get_child_count() >= Store.MAX_ACTORS:
		message("Limite de 16 miniaturas.")
		return
	file_dialog.popup_centered_ratio(0.8)

func import_file(path: String) -> void:
	if mode25 and not map25.save_state():
		message("Importação bloqueada para preservar dados 2.5D não salvos.")
		return
	if import_mode==7 or (import_mode==1 and path.get_extension().to_lower()=="vmap25d"):
		var result25:=Map25Files.import_pack(path)
		if result25.has("error"):
			message(result25["error"])
			return
		activate_map(result25["id"])
		return
	if import_mode==8:
		if not mode25:return
		var result:=Store.import_image(path,false,Map25View.ART_ROOT)
		if result.has("error"):
			message(result["error"])
			return
		map25.add_pawn(result["asset"],path.get_file().get_basename())
		return
	if not saving_allowed:
		message("Salvamento bloqueado; preserve os dados existentes.")
		return
	if import_mode in [3,5]:
		if import_mode==5 and (stage.map_id!=pending_map or stage.actor_by_id(pending_pawn)==null):
			message("Miniatura não encontrada.")
			return
		if import_mode==3 and stage.layer.get_child_count()>=Store.MAX_ACTORS:
			message("Limite de miniaturas.")
			return
		var model_result := Scenes.import_pawn_model(path)
		if model_result.has("error"):
			message(model_result["error"])
			return
		var ok := false
		if import_mode==5:
			ok = stage.replace_actor(pending_pawn,"demo.png",Stage.DEMO,model_result["id"])
		else:
			ok = stage.spawn("demo.png",Stage.DEMO,model_result["id"],model_result["name"])!=null
		if not ok:
			message("Modelo salvo na biblioteca, mas não foi possível posicionar a miniatura.")
			return
		save_if_dirty()
		show_pawns()
		return
	if import_mode==4:
		if stage.map_id!=pending_map or stage.actor_by_id(pending_pawn)==null:
			message("Miniatura não encontrada.")
			return
		var replacement := Store.import_image(path,false,Stage.SAVE_ROOT)
		if replacement.has("error"):
			message(replacement["error"])
			return
		if stage.replace_actor(pending_pawn,replacement["asset"],replacement["texture"]):
			var saved := Scenes.save_pawn_sprite(replacement["asset"],path.get_file().get_basename(),Stage.SAVE_ROOT)
			if saved.has("error"):
				message(saved["error"])
			save_if_dirty()
			show_pawns()
		return
	if import_mode==6 or (import_mode==1 and path.get_extension().to_lower() in ["zip","vcampaign"]):
		save_if_dirty()
		if dirty or not saving_allowed:
			message("Importação bloqueada para preservar dados não salvos.")
			return
		var imported := Campaign.import_pack(path,group_data)
		if imported.has("error"):
			message(imported["error"])
			return
		group_data=imported["groups"]
		refresh_tabs()
		activate_map(imported["first"])
		message("%d mapas importados como abas." % imported["count"])
		return
	if import_mode==1:
		var map_result := Scenes.import_map(path)
		if map_result.has("error"):
			message(map_result["error"])
			return
		activate_map(map_result["id"])
		return
	if import_mode==2:
		var object_result := Scenes.import_object(path)
		if object_result.has("error"):
			message(object_result["error"])
			return
		if stage.add_object(object_result["id"],object_result["name"]):
			save_if_dirty()
		else:
			message("Limite de objetos ou falha de carregamento.")
		return
	var result := Store.import_image(path,false,Stage.SAVE_ROOT)
	if result.has("error"):
		message(result["error"])
		return
	var saved_sprite := Scenes.save_pawn_sprite(result["asset"],path.get_file().get_basename(),Stage.SAVE_ROOT)
	if saved_sprite.has("error"):
		message(saved_sprite["error"])
	if stage.spawn(result["asset"],result["texture"],"",path.get_file().get_basename())==null:
		message("Sem espaço livre para a miniatura.")
		return
	save_if_dirty()
	show_pawns()

func mark_dirty() -> void:
	if mode25:return
	dirty = true
	if saving_allowed and is_instance_valid(autosave):
		autosave.start()

func save_manual() -> void:
	if mode25:
		message("Mapa salvo." if map25.save_state() else "Falha ao salvar 2.5D.")
		return
	dirty = true
	save_if_dirty()

func save_if_dirty() -> void:
	if mode25:
		map25.save_state()
		return
	if not dirty or not saving_allowed:
		return
	var err := Store.save_stage(stage.snapshot(),stage.save_root())
	if err == OK:
		dirty = false
		message(stage.map_name+" — salvo localmente.")
	else:
		message("Falha ao salvar. Seus arquivos anteriores foram preservados. Código: %s" % err)

func request_load() -> void:
	if dirty:
		confirm.popup_centered()
	else:
		load_local()

func load_local() -> void:
	autosave.stop()
	var loaded := Store.load_stage(stage.save_root())
	saving_allowed = loaded["state"] != "corrupt"
	var missing: int = stage.restore(loaded["data"])
	dirty = false
	if not saving_allowed:
		message("Dados danificados. Salvamento bloqueado para proteger os arquivos existentes.")
	elif loaded["state"] == "backup":
		message("Palco recuperado da cópia anterior.")
	elif missing > 0:
		message("%d recurso(s) ausente(s). Os dados foram preservados." % missing)
	elif loaded["state"] == "ok":
		message("Palco carregado.")
	else:
		stage.spawn("demo.png",Stage.DEMO)
		message("Arraste o chão para girar. Selecione a miniatura antes de mover. Dois dedos: câmera e zoom.")

func toggle_presentation() -> void:
	var edit: bool = not editor_bar.visible
	if mode25:map25.set_presenting(not edit)
	stage.set_editing(edit)
	editor_bar.visible = edit
	tab_panel.visible = edit and not Groups.active_group(group_data).get("tabs",[]).is_empty()
	footer.visible = edit
	show_button.visible = not edit
	refresh_chrome()

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_WM_CLOSE_REQUEST:
		if is_instance_valid(stage) and is_instance_valid(autosave):
			stage.reset_gesture()
			if mode25:map25.reset_gesture()
			save_if_dirty()

func build_library() -> void:
	library=PopupPanel.new()
	add_child(library)
	var col:=VBoxContainer.new()
	col.custom_minimum_size=Vector2(500,360)
	library.add_child(col)
	col.add_child(Chrome.heading("Biblioteca de cenários"))
	var subtitle:=Label.new()
	subtitle.text="Escolha um mapa salvo ou importe um novo cenário."
	subtitle.add_theme_color_override("font_color",Chrome.MUTED)
	subtitle.add_theme_font_size_override("font_size",15)
	col.add_child(subtitle)
	library_list=ItemList.new()
	library_list.size_flags_vertical=Control.SIZE_EXPAND_FILL
	library_list.add_theme_font_size_override("font_size",19)
	library_list.add_theme_constant_override("v_separation",12)
	col.add_child(library_list)
	var open:=button("Abrir selecionado",func():
		var indices:=library_list.get_selected_items()
		if not indices.is_empty():
			var id:String=library_list.get_item_metadata(indices[0])
			library.hide()
			activate_map(id))
	Chrome.accent(open)
	col.add_child(open)
	library_list.item_activated.connect(func(index:int):
		var id:String=library_list.get_item_metadata(index)
		library.hide()
		activate_map(id))
	col.add_child(button("+ Importar mapa 2.5D",func():
		library.hide()
		import_mode=7
		file_dialog.filters=PackedStringArray(["*.vmap25d;Mapa 2.5D;application/zip,application/octet-stream"])
		file_dialog.popup_centered_ratio(0.8)))
	var formats:=HBoxContainer.new()
	col.add_child(formats)
	var glb:=button("Importar 3D",func():
		library.hide()
		import_mode=1
		file_dialog.filters=PackedStringArray(["*.glb,*.vscene;Cenários 3D;model/gltf-binary,application/octet-stream,application/json"])
		file_dialog.popup_centered_ratio(0.8))
	glb.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	formats.add_child(glb)
	var campaign:=button("Importar campanha",func():
		library.hide()
		import_mode=6
		file_dialog.filters=PackedStringArray(["*.vcampaign,*.zip;Campanhas;application/zip,application/octet-stream"])
		file_dialog.popup_centered_ratio(0.8))
	campaign.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	formats.add_child(campaign)

func show_library() -> void:
	library_list.clear()
	for entry in all_maps():
		var idx := library_list.add_item(entry["name"])
		library_list.set_item_metadata(idx,entry["id"])
		if entry["id"]==active_map_id():library_list.select(idx)
	var screen:=get_viewport().get_visible_rect().size
	library.popup_centered(Vector2i(minf(630,screen.x-32),minf(550,screen.y-32)))

func all_maps()->Array[Dictionary]:
	var result:=Scenes.list_maps()
	result.append_array(Map25Files.list_maps())
	return result

func active_map_id()->String:
	return map25.map_id if mode25 else stage.map_id

func center_current()->void:
	if mode25:map25.reset_view()
	else:stage.reset_view()

func open_25d_sprite()->void:
	import_mode=8
	file_dialog.filters=PackedStringArray(["*.png,*.jpg,*.jpeg,*.webp;Imagens;image/png,image/jpeg,image/webp"])
	file_dialog.popup_centered_ratio(0.8)

func set_25_mode(active:bool)->void:
	mode25=active
	stage.visible=not active
	stage.set_process_input(not active)
	stage.set_process_unhandled_input(not active)
	refresh_chrome()
	if active:
		map25.show()
	else:
		map25.hide()
		map25.set_process(false)

func activate_map(id: String) -> void:
	if id==active_map_id():return
	if mode25:
		if not map25.save_state():
			message("Troca bloqueada para preservar o mapa 2.5D.")
			return
	else:
		save_if_dirty()
		if dirty or not saving_allowed:
			message("Troca bloqueada para preservar dados não salvos.")
			return
	autosave.stop()
	stage.reset_gesture()
	if Map25Files.safe_id(id):
		if not map25.open_map(id):
			message("Não foi possível abrir o mapa 2.5D.")
			return
		set_25_mode(true)
		message(map25.map_name+" · 2.5D")
	else:
		if id!=stage.map_id and not stage.switch_map(id):
			message("Não foi possível abrir o cenário.")
			return
		var was25:=mode25
		if was25:map25.close_map()
		set_25_mode(false)
		dirty=false
		load_local()
		message(stage.map_name)
	refresh_tabs()

func build_objects() -> void:
	object_panel = PopupPanel.new()
	add_child(object_panel)
	var col := VBoxContainer.new()
	col.custom_minimum_size = Vector2(420,310)
	object_panel.add_child(col)
	object_list = OptionButton.new()
	object_list.custom_minimum_size.y = 50
	col.add_child(object_list)
	col.add_child(button("Importar objeto GLB",func():
		object_panel.hide()
		import_mode = 2
		file_dialog.filters = PackedStringArray(["*.glb;Modelo 3D;model/gltf-binary,application/octet-stream"])
		file_dialog.popup_centered_ratio(0.8)))
	for spec in [["X -", -0.5,0,0,1],["X +",0.5,0,0,1],["Z -",0,-0.5,0,1],["Z +",0,0.5,0,1],["Girar 15 graus",0,0,15,1],["Aumentar",0,0,0,1.15],["Diminuir",0,0,0,1.0/1.15]]:
		var action: Array = spec.duplicate()
		col.add_child(button(action[0],func(): stage.edit_object(object_list.selected,action[1],action[2],action[3],action[4])))
	col.add_child(button("Luz neste objeto",func():
		object_panel.hide()
		show_lighting()))
	col.add_child(button("Fechar",func(): object_panel.hide()))

func show_objects() -> void:
	object_list.clear()
	for entry in stage.object_data:
		object_list.add_item(entry["name"])
	object_panel.popup_centered()

func build_pawns() -> void:
	pawn_panel = PopupPanel.new()
	add_child(pawn_panel)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(600,480)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	pawn_panel.add_child(scroll)
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.add_theme_constant_override("separation",8)
	scroll.add_child(col)
	var title := Label.new()
	title.text = "MINIATURAS  /  EDITOR"
	title.add_theme_font_size_override("font_size",22)
	title.add_theme_color_override("font_color",Color("#d7bb83"))
	col.add_child(title)
	pawn_list = OptionButton.new()
	pawn_list.custom_minimum_size.y = 48
	col.add_child(pawn_list)
	pawn_list.item_selected.connect(func(index: int):
		var id: String = pawn_list.get_item_metadata(index)
		stage.choose(stage.actor_by_id(id))
		load_pawn_fields())
	pawn_name = LineEdit.new()
	pawn_name.placeholder_text = "Nome do personagem"
	pawn_name.max_length = 64
	pawn_name.custom_minimum_size.y = 48
	col.add_child(pawn_name)
	var settings := HBoxContainer.new()
	col.add_child(settings)
	pawn_height = SpinBox.new()
	pawn_height.min_value = 0.5
	pawn_height.max_value = 4.0
	pawn_height.step = 0.05
	pawn_height.suffix = " m"
	pawn_heading = SpinBox.new()
	pawn_heading.min_value = 0
	pawn_heading.max_value = 359
	pawn_heading.step = 5
	pawn_heading.suffix = "°"
	pawn_color = OptionButton.new()
	for label_text in ["Grafite","Dourado","Vermelho","Azul","Verde","Roxo","Claro"]:
		pawn_color.add_item(label_text)
	for item in [["Altura / tamanho",pawn_height],["Giro 3D",pawn_heading],["Cor da base",pawn_color]]:
		var field := VBoxContainer.new()
		field.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var label := Label.new()
		label.text = item[0]
		field.add_child(label)
		item[1].custom_minimum_size.y = 48
		field.add_child(item[1])
		settings.add_child(field)
	col.add_child(button("Aplicar alterações",func():
		if stage.edit_selected(pawn_name.text,pawn_height.value,pawn_heading.value,BASE_COLORS[maxi(0,pawn_color.selected)]):
			save_if_dirty()
			refresh_pawns()
		else:
			message("Selecione uma miniatura e preencha o nome.")))
	var add_row := HBoxContainer.new()
	col.add_child(add_row)
	add_row.add_child(button("+ Padrão",func(): add_demo(); refresh_pawns()))
	add_row.add_child(button("+ Imagem",func(): open_pawn_file(0)))
	add_row.add_child(button("+ Modelo GLB",func(): open_pawn_file(3)))
	var replace_row := HBoxContainer.new()
	col.add_child(replace_row)
	replace_row.add_child(button("Trocar imagem",func(): open_pawn_file(4)))
	replace_row.add_child(button("Trocar modelo",func(): open_pawn_file(5)))
	var lib_title := Label.new()
	lib_title.text = "BIBLIOTECA DE MINIATURAS · IMAGENS E 3D"
	col.add_child(lib_title)
	pawn_models = OptionButton.new()
	pawn_models.custom_minimum_size.y = 48
	col.add_child(pawn_models)
	var lib_row := HBoxContainer.new()
	col.add_child(lib_row)
	lib_row.add_child(button("Adicionar modelo salvo",func(): use_saved_model(false)))
	lib_row.add_child(button("Usar no selecionado",func(): use_saved_model(true)))
	col.add_child(button("Salvar imagem selecionada na biblioteca",save_selected_sprite))
	var actions := HBoxContainer.new()
	col.add_child(actions)
	actions.add_child(button("Centralizar",func():
		if is_instance_valid(stage.selected):
			stage.focus_actor(stage.selected)
			pawn_panel.hide()))
	actions.add_child(button("Remover",func():
		if is_instance_valid(stage.selected):
			pending_pawn = stage.selected.actor_id
			pending_map = stage.map_id
			remove_pawn_confirm.popup_centered()))
	actions.add_child(button("Fechar",func(): pawn_panel.hide()))
	remove_pawn_confirm = ConfirmationDialog.new()
	remove_pawn_confirm.title = "Remover miniatura?"
	remove_pawn_confirm.dialog_text = "O modelo salvo na biblioteca será preservado."
	remove_pawn_confirm.confirmed.connect(func():
		if stage.map_id==pending_map and stage.actor_by_id(pending_pawn)!=null:
			stage.choose(stage.actor_by_id(pending_pawn))
			stage.remove_selected()
			save_if_dirty()
			refresh_pawns())
	add_child(remove_pawn_confirm)

func load_pawn_fields() -> void:
	var actor := stage.selected
	if not is_instance_valid(actor):
		pawn_name.text = ""
		pawn_height.value = 2.05
		pawn_heading.value = 0
		pawn_color.select(0)
		pawn_name.editable = false
		return
	pawn_name.editable = true
	pawn_name.text = actor.actor_name
	pawn_height.value = actor.height
	pawn_heading.value = actor.heading
	pawn_color.select(maxi(0,BASE_COLORS.find(actor.base_color)))

func refresh_pawns() -> void:
	pawn_list.clear()
	var index := -1
	for actor in stage.layer.get_children():
		pawn_list.add_item(actor.actor_name+(" · 3D" if not actor.model_id.is_empty() else " · Sprite"))
		var i := pawn_list.item_count-1
		pawn_list.set_item_metadata(i,actor.actor_id)
		if actor==stage.selected:
			index = i
	if index<0 and pawn_list.item_count>0:
		index = 0
		stage.choose(stage.actor_by_id(pawn_list.get_item_metadata(0)))
	pawn_list.select(index)
	load_pawn_fields()
	pawn_models.clear()
	for entry in Scenes.list_pawn_models():
		pawn_models.add_item(entry["name"]+" · 3D")
		pawn_models.set_item_metadata(pawn_models.item_count-1,{"id":entry["id"],"name":entry["name"],"kind":"model"})
	for entry in Scenes.list_pawn_sprites(Stage.SAVE_ROOT):
		pawn_models.add_item(entry["name"]+" · Imagem")
		pawn_models.set_item_metadata(pawn_models.item_count-1,entry)
	if pawn_models.item_count>0:
		pawn_models.select(0)

func show_pawns() -> void:
	if mode25:
		map25.cycle_pawn()
		message("Miniatura selecionada. A barra inferior permite editar tamanho e adicionar personagens.")
		return
	if not saving_allowed:
		message("Salvamento bloqueado para proteger dados existentes.")
		return
	refresh_pawns()
	var screen := get_viewport().get_visible_rect().size
	pawn_panel.popup_centered(Vector2i(minf(650,screen.x-40),minf(620,screen.y-40)))

func open_pawn_file(mode: int) -> void:
	if not saving_allowed:
		return
	if mode in [4,5]:
		if not is_instance_valid(stage.selected):
			message("Selecione uma miniatura primeiro.")
			return
		pending_pawn = stage.selected.actor_id
		pending_map = stage.map_id
	elif stage.layer.get_child_count()>=Store.MAX_ACTORS:
		message("Limite de miniaturas.")
		return
	pawn_panel.hide()
	import_mode = mode
	if mode in [3,5]:
		file_dialog.filters = PackedStringArray(["*.glb;Modelo 3D;model/gltf-binary,application/octet-stream"])
	else:
		file_dialog.filters = PackedStringArray(["*.png,*.jpg,*.jpeg,*.webp;Imagens;image/png,image/jpeg,image/webp"])
	file_dialog.popup_centered_ratio(0.8)

func use_saved_model(replace_current: bool) -> void:
	if pawn_models.selected<0:
		message("Importe uma imagem ou modelo GLB primeiro.")
		return
	var entry: Dictionary = pawn_models.get_item_metadata(pawn_models.selected)
	var asset: String = entry.get("asset","demo.png")
	var id: String = entry.get("id","")
	var tex: Texture2D = Stage.DEMO if id!="" else Store.texture(asset,Stage.SAVE_ROOT)
	if tex==null:
		message("Imagem salva não encontrada.")
		return
	var ok := false
	if replace_current and is_instance_valid(stage.selected):
		ok = stage.replace_actor(stage.selected.actor_id,asset,tex,id)
	elif not replace_current:
		ok = stage.spawn(asset,tex,id,entry["name"])!=null
	if ok:
		save_if_dirty()
		refresh_pawns()
	else:
		message("Não foi possível usar este modelo.")

func save_selected_sprite() -> void:
	if not saving_allowed or not is_instance_valid(stage.selected):
		message("Selecione uma miniatura primeiro.")
		return
	var actor := stage.selected
	if not actor.model_id.is_empty() or actor.asset=="demo.png":
		message("Selecione uma miniatura de imagem importada.")
		return
	var result := Scenes.save_pawn_sprite(actor.asset,pawn_name.text,Stage.SAVE_ROOT)
	if result.has("error"):
		message(result["error"])
		return
	refresh_pawns()
	message("Imagem salva na biblioteca: "+result["name"])

func persist_groups(candidate: Dictionary) -> bool:
	if not Groups.save_index(candidate):
		message("Não foi possível salvar as abas.")
		return false
	group_data = candidate
	refresh_tabs()
	return true

func refresh_tabs() -> void:
	for child in tab_row.get_children():
		tab_row.remove_child(child)
		child.queue_free()
	var g := Groups.active_group(group_data)
	var entries: Array = g.get("tabs",[])
	tab_panel.visible = stage.editing and not entries.is_empty()
	for entry in entries:
		var id: String = entry["id"]
		var b := button(entry["name"],func(): activate_map(id))
		b.toggle_mode = true
		b.button_pressed = id==active_map_id()
		b.disabled = id==active_map_id()
		if b.disabled:
			b.add_theme_stylebox_override("disabled",Chrome.box(Chrome.DARK_GOLD,Chrome.GOLD,8))
			b.add_theme_color_override("font_disabled_color",Chrome.GOLD)
		tab_row.add_child(b)
	refresh_chrome()

func build_groups() -> void:
	group_panel = PopupPanel.new()
	add_child(group_panel)
	var col := VBoxContainer.new()
	col.custom_minimum_size = Vector2(510,380)
	group_panel.add_child(col)
	group_select = OptionButton.new()
	col.add_child(group_select)
	group_select.item_selected.connect(func(i: int):
		var candidate := group_data.duplicate(true)
		candidate["active"]=group_select.get_item_metadata(i)
		persist_groups(candidate))
	group_title = LineEdit.new()
	group_title.placeholder_text = "Nome do complexo / campanha"
	group_title.max_length = 64
	col.add_child(group_title)
	col.add_child(button("Criar grupo",func():
		var candidate := group_data.duplicate(true)
		if Groups.create(candidate,group_title.text) and persist_groups(candidate):
			group_title.clear()
			show_groups()))
	col.add_child(button("Renomear grupo",func():
		var candidate := group_data.duplicate(true)
		var g := Groups.active_group(candidate)
		if not g.is_empty() and not group_title.text.strip_edges().is_empty():
			g["name"]=group_title.text.strip_edges().left(64)
			if persist_groups(candidate):
				show_groups()))
	group_map = OptionButton.new()
	col.add_child(group_map)
	col.add_child(button("Adicionar mapa selecionado à aba",func():
		if group_map.selected<0:
			return
		var candidate := group_data.duplicate(true)
		if Groups.add_tab(candidate,group_map.get_item_metadata(group_map.selected),group_map.get_item_text(group_map.selected)):
			persist_groups(candidate)
		else:
			message("Crie um grupo ou escolha um mapa ainda não incluído.")))
	col.add_child(button("Remover aba do mapa selecionado",func():
		if group_map.selected<0:
			return
		var candidate := group_data.duplicate(true)
		var g := Groups.active_group(candidate)
		var tabs: Array = g.get("tabs",[])
		for i in range(tabs.size()-1,-1,-1):
			if tabs[i]["id"]==group_map.get_item_metadata(group_map.selected):
				tabs.remove_at(i)
		persist_groups(candidate)))
	col.add_child(button("Fechar",func(): group_panel.hide()))

func show_groups() -> void:
	group_select.clear()
	group_select.add_item("Sem grupo")
	group_select.set_item_metadata(0,"")
	var index := 0
	for g in group_data["groups"]:
		group_select.add_item(g["name"])
		var i := group_select.item_count-1
		group_select.set_item_metadata(i,g["id"])
		if g["id"]==group_data["active"]:
			index=i
	group_select.select(index)
	group_map.clear()
	for entry in all_maps():
		group_map.add_item(entry["name"])
		var i := group_map.item_count-1
		group_map.set_item_metadata(i,entry["id"])
		if entry["id"]==active_map_id():
			group_map.select(i)
	group_panel.popup_centered()

func light_spin(lo: float,hi: float,step: float,value: float) -> SpinBox:
	var n := SpinBox.new()
	n.min_value=lo
	n.max_value=hi
	n.step=step
	n.value=value
	return n

func light_field(col: VBoxContainer,title: String,control: Control) -> void:
	var row := HBoxContainer.new()
	var label := Label.new()
	label.text=title
	label.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	row.add_child(label)
	control.custom_minimum_size.x=180
	row.add_child(control)
	col.add_child(row)

func build_lighting() -> void:
	light_panel = PopupPanel.new()
	add_child(light_panel)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size=Vector2(540,500)
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	light_panel.add_child(scroll)
	var col := VBoxContainer.new()
	col.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	scroll.add_child(col)
	light_mode=OptionButton.new()
	for title in ["Exterior / sol","Interior / sem sol"]:
		light_mode.add_item(title)
	light_field(col,"Ambiente",light_mode)
	light_quality=OptionButton.new()
	for title in ["Leve (sem sombras locais)","Equilibrado","Alto"]:
		light_quality.add_item(title)
	light_field(col,"Qualidade",light_quality)
	col.add_child(button("Aplicar ambiente",func():
		var profile := stage.active_profile.duplicate(true)
		profile["indoor"]=light_mode.selected==1
		profile["quality"]=["fast","balanced","high"][light_quality.selected]
		if profile["indoor"]:
			profile["ambient_energy"]=0.27
		else:
			profile["ambient_energy"]=Scenes.resolved_lighting(stage.map_lighting)["ambient_energy"]
		stage.set_lighting_profile(profile)
		save_if_dirty()))
	light_kind=OptionButton.new()
	light_kind.add_item("Lâmpada")
	light_kind.add_item("Holofote para baixo")
	light_field(col,"Tipo",light_kind)
	light_color=ColorPickerButton.new()
	light_color.color=Color("#fff1d4")
	light_color.edit_alpha=false
	light_field(col,"Cor",light_color)
	light_energy=light_spin(0.1,4,0.1,1.8)
	light_field(col,"Intensidade",light_energy)
	light_range=light_spin(0.5,24,0.5,9)
	light_field(col,"Alcance (m)",light_range)
	light_height=light_spin(0.25,12,0.25,3)
	light_field(col,"Altura (m)",light_height)
	light_shadow=CheckBox.new()
	light_shadow.text="Projetar sombra"
	light_shadow.button_pressed=true
	col.add_child(light_shadow)
	col.add_child(button("Adicionar luz no centro da câmera",func():
		var profile := stage.active_profile.duplicate(true)
		var entries: Array = profile["local_lights"]
		if entries.size()>=Scenes.MAX_LOCAL_LIGHTS:
			message("Limite de luzes do mapa.")
			return
		entries.append(fixture_data(Vector3(stage.target.x,light_height.value,stage.target.z)))
		if stage.set_lighting_profile(profile):
			save_if_dirty()
			show_lighting()))
	light_list=OptionButton.new()
	col.add_child(light_list)
	col.add_child(button("Remover luz selecionada",func():
		var profile := stage.active_profile.duplicate(true)
		var entries: Array = profile["local_lights"]
		if light_list.selected>=0 and light_list.selected<entries.size():
			entries.remove_at(light_list.selected)
			stage.set_lighting_profile(profile)
			save_if_dirty()
			show_lighting()))
	col.add_child(button("Vincular luz ao objeto selecionado",func():
		if stage.set_object_fixture(object_list.selected,fixture_data(Vector3(0,light_height.value,0))):
			save_if_dirty()
			message("Luz vinculada ao objeto.")
		else:
			message("Selecione um objeto em Objetos primeiro.")))
	col.add_child(button("Remover luz do objeto selecionado",func():
		if stage.set_object_fixture(object_list.selected,{}):
			save_if_dirty()))
	col.add_child(button("Restaurar iluminação original",func():
		stage.reset_lighting_profile()
		save_if_dirty()
		show_lighting()))
	col.add_child(button("Fechar",func(): light_panel.hide()))

func fixture_data(pos: Vector3) -> Dictionary:
	return {"position":[pos.x,pos.y,pos.z],"color":"#"+light_color.color.to_html(false),"energy":light_energy.value,"range":light_range.value,"kind":"omni" if light_kind.selected==0 else "spot","rotation":[-90,0,0],"angle":55,"shadow":light_shadow.button_pressed,"attenuation":1.5}

func show_lighting() -> void:
	light_mode.select(1 if stage.active_profile.get("indoor",false) else 0)
	light_quality.select(maxi(0,["fast","balanced","high"].find(stage.active_profile.get("quality","balanced"))))
	light_list.clear()
	var entries: Array = stage.active_profile.get("local_lights",[])
	for i in range(entries.size()):
		light_list.add_item("%d · %s · %s" % [i+1,entries[i].get("kind","omni"),entries[i]["color"]])
	light_panel.popup_centered()
