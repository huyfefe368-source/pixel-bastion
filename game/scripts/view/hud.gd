extends Control
## Match HUD (spec 14.2 subset for M1): HP bar, Diamond, kills, AUTO
## button, joystick + dash button visuals, pause/death overlays.

var view: Node2D
var font: Font = preload("res://assets/fonts/VT323-Regular.ttf")


func _ready() -> void:
	view = get_parent().get_parent()
	mouse_filter = MOUSE_FILTER_IGNORE


func _process(_delta: float) -> void:
	queue_redraw()


func _panel(rect: Rect2, fill: Color) -> void:
	draw_rect(rect, Color("#14111f"))
	draw_rect(rect.grow(-2), fill)


func _text(pos: Vector2, s: String, size: int = 24,
		color: Color = Color("#f7f3ff")) -> void:
	draw_string(font, pos, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)


func _draw() -> void:
	if view == null or view.world == null:
		return
	var world: SimWorld = view.world
	# HP bar top-left.
	_panel(Rect2(8, 8, 184, 30), Color("#231d38"))
	var frac: float = clampf(float(world.p_hp) / world.p_max_hp, 0.0, 1.0)
	draw_rect(Rect2(12, 12, 176 * frac, 22),
			Color("#e0503f") if frac < 0.3 else Color("#6f9a44"))
	_text(Vector2(16, 32), "HP %d/%d" % [world.p_hp, world.p_max_hp])
	# Diamond + kills top-center.
	_panel(Rect2(252, 8, 136, 30), Color("#231d38"))
	draw_texture_rect_region(view.tex_fx, Rect2(256, 7, 32, 32),
			Rect2(7 * 32, 0, 32, 32))
	_text(Vector2(290, 32), "%d" % world.diamond)
	_text(Vector2(330, 32), "KILL %d" % world.kills, 24, Color("#ffd23f"))
	# AUTO button top-right (>=48px touch target height with padding).
	var auto_on: bool = view.mapper.auto_enabled
	_panel(InputMapper.AUTO_RECT,
			Color("#466b3a") if auto_on else Color("#342c52"))
	_text(Vector2(560, 36), "AUTO", 24,
			Color("#ffd23f") if auto_on else Color("#b3adce"))
	# Dash button bottom-right.
	var dash_ready: bool = world.p_dash_cd <= 0
	draw_circle(InputMapper.DASH_CENTER, InputMapper.DASH_RADIUS,
			Color("#14111f"))
	draw_circle(InputMapper.DASH_CENTER, InputMapper.DASH_RADIUS - 3,
			Color("#2f86b8") if dash_ready else Color("#342c52"))
	_text(InputMapper.DASH_CENTER + Vector2(-22, 8), "DASH", 24)
	# Floating joystick.
	if view.mapper.joy_touch_id != -1:
		draw_circle(view.mapper.joy_origin, InputMapper.JOY_RADIUS,
				Color(0.14, 0.11, 0.22, 0.45))
		var knob: Vector2 = view.mapper.joy_origin + (
				view.mapper.joy_current - view.mapper.joy_origin
				).limit_length(InputMapper.JOY_RADIUS)
		draw_circle(knob, 24, Color(0.97, 0.95, 1.0, 0.55))
	if view.paused:
		_overlay("TẠM DỪNG", "Esc/P: tiếp tục")
	elif not world.p_alive:
		_overlay("BỊ TIÊU DIỆT", "KILL %d · Diamond %d · R: chơi lại"
				% [world.kills, world.diamond])


func _overlay(title: String, subtitle: String) -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.08, 0.07, 0.12, 0.72))
	draw_string(font, Vector2(0, 168), title, HORIZONTAL_ALIGNMENT_CENTER,
			640, 64, Color("#e0503f"))
	draw_string(font, Vector2(0, 208), subtitle,
			HORIZONTAL_ALIGNMENT_CENTER, 640, 28, Color("#f7f3ff"))
