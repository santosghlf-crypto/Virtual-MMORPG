extends Node

const Store = preload("res://scripts/store.gd")
const Stage = preload("res://scripts/stage.gd")
var stage: Node2D
var ui: CanvasLayer
var status: Label
var selection: Label
var editor_bar: PanelContainer
var footer: PanelContainer
var show_button: Button
var file_dialog: FileDialog
var confirm: ConfirmationDialog
var import_background := true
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
	brand.text = "VIRTUAL  /  PALCO"
	brand.add_theme_color_override("font_color", Color("#d7bb83"))
	brand.add_theme_font_size_override("font_size", 20)
	row.add_child(brand)
	row.add_child(button("+ Cenário", func(): open_import(true)))
	row.add_child(button("+ Personagem", func(): open_import(false)))
	row.add_child(button("Salvar", save_manual))
	row.add_child(button("Carregar", request_load))
	row.add_child(button("Centralizar", stage.reset_view))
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
	status.text = "Importe um cenário e personagens. Selecione antes de arrastar. Dois dedos: câmera e zoom."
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

func message(text: String) -> void:
	status.text = text

func open_import(background: bool) -> void:
	if not saving_allowed:
		message("Dados danificados: carregamento bloqueado para proteger os arquivos.")
		return
	if not background and stage.layer.get_child_count() >= Store.MAX_ACTORS:
		message("Limite inicial: 16 personagens por palco.")
		return
	import_background = background
	file_dialog.popup_centered_ratio(0.8)

func import_file(path: String) -> void:
	var result := Store.import_image(path, import_background)
	if result.has("error"):
		message(result["error"])
		return
	if import_background:
		stage.set_background(result["asset"], result["texture"])
	else:
		var pos: Vector2 = stage.camera.position
		var data := {"id": Store.unique_id(), "name": "Personagem %d" % (stage.layer.get_child_count() + 1), "asset": result["asset"], "x": pos.x, "y": pos.y}
		var actor: Node2D = stage.add_actor(data, result["texture"])
		stage.choose(actor)
	mark_dirty()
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
	var err := Store.save_stage(stage.snapshot())
	if err == OK:
		dirty = false
		message("Palco salvo neste aparelho.  •  Toque duplo: foco.  •  Dois dedos: câmera e zoom.")
	else:
		message("Falha ao salvar. Seus arquivos anteriores foram preservados. Código: %s" % err)

func request_load() -> void:
	if dirty:
		confirm.popup_centered()
	else:
		load_local()

func load_local() -> void:
	autosave.stop()
	var loaded := Store.load_stage()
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
		message("Importe um cenário e personagens. Selecione antes de arrastar. Dois dedos: câmera e zoom.")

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
