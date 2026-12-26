extends RefCounted
## Quiet, high-contrast chrome for illustrated maps. No external fonts/textures.
const INK = Color("#11151d")
const SURFACE = Color("#191f2a")
const EDGE = Color("#363d4a")
const TEXT = Color("#e6e9ef")
const MUTED = Color("#a5afbd")
const GOLD = Color("#d9b873")
const DARK_GOLD = Color("#453a29")
const CYAN = Color("#83d3ce")

static func box(bg:Color, edge:Color, radius:int=10, pad_x:float=12, pad_y:float=7)->StyleBoxFlat:
	var s:=StyleBoxFlat.new()
	s.bg_color=bg
	s.border_color=edge
	s.set_border_width_all(1)
	s.set_corner_radius_all(radius)
	s.content_margin_left=pad_x
	s.content_margin_right=pad_x
	s.content_margin_top=pad_y
	s.content_margin_bottom=pad_y
	return s

static func panel()->StyleBoxFlat:
	var s:=box(Color(INK,0.96),EDGE,14,12,8)
	s.shadow_color=Color(0,0,0,0.28)
	s.shadow_size=5
	s.shadow_offset=Vector2(0,2)
	return s

static func theme()->Theme:
	var t:=Theme.new()
	t.default_font_size=17
	for type in ["Button","MenuButton","OptionButton","CheckBox","Label","LineEdit","ItemList","PopupMenu"]:
		t.set_color("font_color",type,TEXT)
		t.set_color("font_hover_color",type,TEXT)
		t.set_color("font_pressed_color",type,GOLD)
		t.set_color("font_focus_color",type,TEXT)
		t.set_color("font_disabled_color",type,MUTED)
	for type in ["Button","MenuButton","OptionButton"]:
		t.set_stylebox("normal",type,box(SURFACE,EDGE,8))
		t.set_stylebox("hover",type,box(Color("#252d3a"),GOLD,8))
		t.set_stylebox("pressed",type,box(DARK_GOLD,GOLD,8))
		t.set_stylebox("hover_pressed",type,box(DARK_GOLD,GOLD,8))
		t.set_stylebox("disabled",type,box(Color("#141923"),Color("#2b323e"),8))
		var focused:=box(Color(0,0,0,0),CYAN,8)
		focused.draw_center=false
		focused.set_border_width_all(2)
		t.set_stylebox("focus",type,focused)
	t.set_stylebox("panel","PanelContainer",panel())
	t.set_stylebox("panel","PopupPanel",panel())
	t.set_stylebox("panel","PopupMenu",panel())
	t.set_stylebox("hover","PopupMenu",box(DARK_GOLD,GOLD,6,8,6))
	t.set_constant("v_separation","PopupMenu",12)
	t.set_stylebox("normal","LineEdit",box(Color("#10151d"),EDGE,8))
	t.set_stylebox("read_only","LineEdit",box(INK,EDGE,8))
	t.set_color("font_placeholder_color","LineEdit",MUTED)
	t.set_color("caret_color","LineEdit",GOLD)
	t.set_stylebox("panel","ItemList",box(Color("#10151d"),EDGE,8))
	t.set_stylebox("selected","ItemList",box(DARK_GOLD,GOLD,6,8,4))
	t.set_stylebox("selected_focus","ItemList",box(DARK_GOLD,GOLD,6,8,4))
	t.set_constant("separation","VBoxContainer",8)
	t.set_constant("separation","HBoxContainer",8)
	t.set_stylebox("scroll","HScrollBar",box(Color("#11151d"),Color("#11151d"),4,0,1))
	t.set_stylebox("grabber","HScrollBar",box(Color("#596276"),Color("#596276"),4,0,1))
	t.set_stylebox("grabber_highlight","HScrollBar",box(GOLD,GOLD,4,0,1))
	t.set_stylebox("grabber_pressed","HScrollBar",box(GOLD,GOLD,4,0,1))
	return t

static func accent(b:Button)->void:
	b.add_theme_stylebox_override("normal",box(DARK_GOLD,GOLD,8))
	b.add_theme_color_override("font_color",GOLD)

static func heading(title:String)->Label:
	var l:=Label.new()
	l.text=title
	l.add_theme_color_override("font_color",GOLD)
	l.add_theme_font_size_override("font_size",20)
	return l

static func action(title:String,callback:Callable)->Button:
	var b:=Button.new()
	b.text=title
	b.custom_minimum_size.y=44
	b.pressed.connect(callback)
	return b

static func menu(title:String, labels:Array[String], callbacks:Array[Callable])->MenuButton:
	var b:=MenuButton.new()
	b.text=title
	b.custom_minimum_size.y=44
	var p:=b.get_popup()
	p.theme=theme()
	for i in range(labels.size()):p.add_item(labels[i],i)
	p.id_pressed.connect(func(id:int):callbacks[id].call())
	return b
