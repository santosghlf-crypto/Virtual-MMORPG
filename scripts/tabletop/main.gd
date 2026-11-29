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
var import_mode := 0
var library: PopupPanel
var library_list: ItemList
var object_panel: PopupPanel
var object_list: OptionButton
var dirty := false
var saving_allowed := true
var autosave: Timer

func _ready() -> void:
	Engine.max_fps = 60
	stage = Stage.new()
	add_child(stage)
	build_ui()
	stage.changed.connect(mark_dirty)
	stage.selection_changed.connect(func(title: String): selection.text = title)
	autosave = Timer.new()
	autosave.wait_time = 1.0
	autosave.one_shot = true
	autosave.timeout.connect(save_if_dirty)
	add_child(autosave)
	load_local()

func style(bg: Color, border_color: Color, radius: int = 9) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.set_corner_radius_all(radius)
	s.set_border_width_all(1)
	s.border_color = border_color
	s.content_margin_left = 12
	s.content_margin_right = 12
	s.content_margin_top = 8
	s.content_margin_bottom = 8
	return s

func button(title: String, callback: Callable) -> Button:
	var b := Button.new()
	b.text = title
	b.custom_minimum_size.y = 48
	b.add_theme_font_size_override("font_size", 19)
	b.add_theme_stylebox_override("normal", style(Color("#202836"), Color("#3a4657")))
	b.add_theme_stylebox_override("hover", style(Color("#303b4d"), Color("#bda472")))
	b.add_theme_stylebox_override("pressed", style(Color("#39495a"), Color("#d7bb83")))
	b.pressed.connect(callback)
	return b

func build_ui() -> void:
	ui = CanvasLayer.new()
	add_child(ui)
	var root := Control.new()
	ui.add_child(root)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	editor_bar = PanelContainer.new()
	root.add_child(editor_bar)
	editor_bar.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	editor_bar.offset_left = 16
	editor_bar.offset_right = -16
	editor_bar.offset_top = 16
	editor_bar.add_theme_stylebox_override("panel", style(Color("#101722"), Color("#303949")))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	editor_bar.add_child(row)
	var brand := Label.new()
	brand.text = "VIRTUAL / 3D"
	brand.add_theme_color_override("font_color", Color("#d7bb83"))
	brand.add_theme_font_size_override("font_size", 20)
	row.add_child(brand)
	row.add_child(button("Cenários", show_library))
	row.add_child(button("+ Miniatura", add_demo))
	row.add_child(button("Sprite", open_import))
	row.add_child(button("Objetos", show_objects))
	row.add_child(button("Salvar", save_manual))
	row.add_child(button("Vista", stage.toggle_projection))
	row.add_child(button("Centro", stage.reset_view))
	row.add_child(button("Apresentar", toggle_presentation))
	var filler := Control.new()
	filler.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	filler.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(filler)
	var fps := OptionButton.new()
	fps.add_item("60 FPS", 60)
	fps.add_item("30 FPS", 30)
	fps.custom_minimum_size = Vector2(98, 48)
	fps.item_selected.connect(func(index: int): Engine.max_fps = fps.get_item_id(index))
	row.add_child(fps)
	footer = PanelContainer.new()
	root.add_child(footer)
	footer.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	footer.offset_left = 16
	footer.offset_right = -16
	footer.offset_top = -86
	footer.offset_bottom = -16
	footer.add_theme_stylebox_override("panel", style(Color("#101722"), Color("#303949")))
	var bottom := VBoxContainer.new()
	footer.add_child(bottom)
	selection = Label.new()
	selection.text = "Nenhum personagem selecionado"
	selection.add_theme_color_override("font_color", Color("#d7bb83"))
	bottom.add_child(selection)
	status = Label.new()
	status.text = "Arraste o chão para girar. Selecione a miniatura antes de mover. Dois dedos: câmera e zoom."
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	bottom.add_child(status)
	show_button = button("Voltar ao editor", toggle_presentation)
	root.add_child(show_button)
	show_button.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	show_button.offset_left = -200
	show_button.offset_right = -16
	show_button.offset_top = 16
	show_button.hide()
	file_dialog = FileDialog.new()
	file_dialog.access = FileDialog.ACCESS_FILESYSTEM
	file_dialog.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	file_dialog.use_native_dialog = true
	file_dialog.filters = PackedStringArray(["*.png,*.jpg,*.jpeg,*.webp;Imagens;image/png,image/jpeg,image/webp"])
	file_dialog.file_selected.connect(import_file)
	add_child(file_dialog)
	confirm = ConfirmationDialog.new()
	confirm.title = "Carregar palco salvo?"
	confirm.dialog_text = "Alterações ainda não salvas podem ser perdidas."
	confirm.confirmed.connect(load_local)
	add_child(confirm)
	build_library()
	build_objects()

func message(text: String) -> void:
	status.text = text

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
	if not saving_allowed:
		message("Importação bloqueada para preservar dados existentes.")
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
	stage.spawn(result["asset"],result["texture"])
	save_if_dirty()

func mark_dirty() -> void:
	dirty = true
	if saving_allowed and is_instance_valid(autosave):
		autosave.start()

func save_manual() -> void:
	dirty = true
	save_if_dirty()

func save_if_dirty() -> void:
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
	if missing > 0:
		saving_allowed = false
	dirty = false
	if not saving_allowed:
		message("Dados ou recursos ausentes. Salvamento bloqueado para proteger os arquivos existentes.")
	elif loaded["state"] == "backup":
		message("Palco recuperado da cópia anterior.")
	elif missing > 0:
		message("%d recurso(s) ausente(s). Os dados foram preservados." % missing)
	elif loaded["state"] == "ok":
		message("Palco carregado.")
	else:
		stage.target = Vector3(stage.spawn_point.x,0,stage.spawn_point.y)
		stage.update_camera()
		stage.spawn("demo.png",Stage.DEMO)
		message("Arraste o chão para girar. Selecione a miniatura antes de mover. Dois dedos: câmera e zoom.")

func toggle_presentation() -> void:
	var edit: bool = not stage.editing
	stage.set_editing(edit)
	editor_bar.visible = edit
	footer.visible = edit
	show_button.visible = not edit

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_WM_CLOSE_REQUEST:
		if is_instance_valid(stage) and is_instance_valid(autosave):
			stage.reset_gesture()
			save_if_dirty()

func build_library() -> void:
	library = PopupPanel.new()
	add_child(library)
	var col := VBoxContainer.new()
	col.custom_minimum_size = Vector2(500,360)
	library.add_child(col)
	var title := Label.new()
	title.text = "BIBLIOTECA DE CENÁRIOS"
	col.add_child(title)
	library_list = ItemList.new()
	library_list.size_flags_vertical = Control.SIZE_EXPAND_FILL
	library_list.add_theme_font_size_override("font_size",22)
	library_list.add_theme_constant_override("v_separation",12)
	col.add_child(library_list)
	col.add_child(button("Abrir selecionado",func():
		var indices := library_list.get_selected_items()
		if not indices.is_empty():
			var id: String = library_list.get_item_metadata(indices[0])
			library.hide()
			activate_map(id)))
	col.add_child(button("Importar GLB / VSCENE",func():
		library.hide()
		import_mode = 1
		file_dialog.filters = PackedStringArray(["*.glb,*.vscene;Cenários 3D;model/gltf-binary,application/octet-stream,application/json"])
		file_dialog.popup_centered_ratio(0.8)))

func show_library() -> void:
	library_list.clear()
	for entry in Scenes.list_maps():
		var idx := library_list.add_item(entry["name"])
		library_list.set_item_metadata(idx,entry["id"])
	library.popup_centered()

func activate_map(id: String) -> void:
	if id==stage.map_id:
		return
	save_if_dirty()
	if dirty or not saving_allowed:
		message("Troca bloqueada para preservar dados não salvos.")
		return
	autosave.stop()
	if not stage.switch_map(id):
		message("Não foi possível abrir o cenário.")
		return
	dirty = false
	load_local()
	message(stage.map_name)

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
	col.add_child(button("Fechar",func(): object_panel.hide()))

func show_objects() -> void:
	if not saving_allowed:
		message("Edição bloqueada para preservar os dados.")
		return
	object_list.clear()
	for entry in stage.object_data:
		object_list.add_item(entry["name"])
	object_panel.popup_centered()
