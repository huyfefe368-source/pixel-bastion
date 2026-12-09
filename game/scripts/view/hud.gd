extends Control
## Match HUD (spec 14.2 subset for M1), art-overhaul edition: segmented
## HP bar with shine + low-HP pulse, Diamond/KILL chips with icons,
## AUTO pill with state dot, DASH button with cooldown sweep, polished
## joystick, pause/death overlays.

var view: Node2D
var font: Font = preload("res://assets/fonts/VT323-Regular.ttf")


func _ready() -> void:
	view = get_parent().get_parent()
	mouse_filter = MOUSE_FILTER_IGNORE


func _process(_delta: float) -> void:
	queue_redraw()


func _panel(rect: Rect2, fill: Color, accent: Color) -> void:
	# Drop shadow, dark frame, fill, top shine, corner accents.
	draw_rect(Rect2(rect.position + Vector2(0, 3), rect.size),
			Color(0.03, 0.02, 0.07, 0.45))
	draw_rect(rect, Color("#14111f"))
	draw_rect(rect.grow(-2), fill)
	draw_rect(Rect2(rect.position + Vector2(2, 2),
			Vector2(rect.size.x - 4, 3)), Color(1, 1, 1, 0.13))
	for corner in [rect.position, rect.position + Vector2(rect.size.x - 6, 0),
			rect.position + Vector2(0, rect.size.y - 6),
			rect.position + rect.size - Vector2(6, 6)]:
		draw_rect(Rect2(corner, Vector2(6, 6)), accent)
		draw_rect(Rect2(corner + Vector2(2, 2), Vector2(2, 2)),
				Color("#14111f"))


func _text(pos: Vector2, s: String, size: int = 24,
		color: Color = Color("#f7f3ff")) -> void:
	draw_string(font, pos + Vector2(2, 2), s, HORIZONTAL_ALIGNMENT_LEFT,
			-1, size, Color(0.05, 0.04, 0.1, 0.8))
	draw_string(font, pos, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)


func _draw() -> void:
	if view == null or view.world == null:
		return
	var world: SimWorld = view.world
	var t: float = view.anim_time
	# --- HP bar top-left: 10 segments, shine, ghost trail color.
	_panel(Rect2(8, 8, 196, 34), Color("#231d38"), Color("#6f9a44"))
	var frac: float = clampf(float(world.p_hp) / world.p_max_hp, 0.0, 1.0)
	var bar := Rect2(13, 13, 186, 24)
	draw_rect(bar, Color("#14111f"))
	var seg_w: float = bar.size.x / 10.0
	var hp_color := Color("#e0503f") if frac < 0.3 else Color("#6f9a44")
	if frac < 0.3:
		hp_color = hp_color.lerp(Color("#ff9a73"),
				0.35 + 0.35 * sin(t * 6.0))
	for i in 10:
		var seg_frac: float = clampf(frac * 10.0 - i, 0.0, 1.0)
		if seg_frac <= 0.0:
			continue
		var seg := Rect2(bar.position + Vector2(i * seg_w + 1, 1),
				Vector2((seg_w - 2) * seg_frac, bar.size.y - 2))
		draw_rect(seg, hp_color)
		draw_rect(Rect2(seg.position, Vector2(seg.size.x, 6)),
				Color(1, 1, 1, 0.28))
		draw_rect(Rect2(seg.position + Vector2(0, seg.size.y - 5),
				Vector2(seg.size.x, 5)), Color(0, 0, 0, 0.22))
	_text(Vector2(18, 33), "HP %d/%d" % [world.p_hp, world.p_max_hp], 24)
	# --- Diamond + kills top-center chips.
	_panel(Rect2(238, 8, 164, 34), Color("#231d38"), Color("#5ac8e0"))
	draw_texture_rect_region(view.tex_fx, Rect2(240, 9, 32, 32),
			Rect2(9 * 32, 0, 32, 32))
	_text(Vector2(274, 33), "%d" % world.diamond, 26, Color("#b5f0f2"))
	draw_line(Vector2(322, 14), Vector2(322, 36), Color("#4d4574"), 2.0)
	# Skull-ish kill icon: white rounded square + eye holes.
	draw_rect(Rect2(330, 15, 16, 14), Color("#f7f3ff"))
	draw_rect(Rect2(333, 28, 10, 5), Color("#f7f3ff"))
	draw_rect(Rect2(333, 19, 4, 5), Color("#14111f"))
	draw_rect(Rect2(340, 19, 4, 5), Color("#14111f"))
	_text(Vector2(352, 33), "%d" % world.kills, 26, Color("#ffd23f"))
	# --- AUTO pill top-right with state dot.
	var auto_on: bool = view.mapper.auto_enabled
	var auto_rect: Rect2 = InputMapper.AUTO_RECT
	_panel(auto_rect, Color("#466b3a") if auto_on else Color("#342c52"),
			Color("#ffd23f") if auto_on else Color("#4d4574"))
	draw_circle(auto_rect.position + Vector2(16, 21), 6,
			Color("#14111f"))
	draw_circle(auto_rect.position + Vector2(16, 21), 4,
			Color("#a4c95a") if auto_on else Color("#7b72a3"))
	if auto_on:
		draw_circle(auto_rect.position + Vector2(14, 19), 1.6,
				Color("#f7f3ff"))
	_text(auto_rect.position + Vector2(28, 30), "AUTO", 26,
			Color("#ffd23f") if auto_on else Color("#b3adce"))
	# --- Combo counter (view-only), reference style.
	if view.combo >= 2:
		var cpos := Vector2(548, 96)
		draw_string(font, cpos, "COMBO", HORIZONTAL_ALIGNMENT_LEFT, -1, 22,
				Color("#1b1b2e"))
		var ctext: String = "x%d" % view.combo
		draw_string_outline(font, cpos + Vector2(0, 34), ctext,
				HORIZONTAL_ALIGNMENT_LEFT, -1, 40, 8, Color("#1b1b2e"))
		draw_string(font, cpos + Vector2(0, 34), ctext,
				HORIZONTAL_ALIGNMENT_LEFT, -1, 40, Color("#ff8a1e"))
	# --- Dash button bottom-right with cooldown sweep.
	var dash_ready: bool = world.p_dash_cd <= 0
	var center: Vector2 = InputMapper.DASH_CENTER
	var radius: float = InputMapper.DASH_RADIUS
	var pressed: bool = view.mapper.dash_touch_id != -1
	if pressed:
		radius -= 2.0
		center.y += 2.0
	draw_circle(center + Vector2(0, 3), radius + 2,
			Color(0.03, 0.02, 0.07, 0.45))
	draw_circle(center, radius + 2, Color("#14111f"))
	draw_circle(center, radius,
			Color("#2f86b8") if dash_ready else Color("#342c52"))
	draw_circle(center + Vector2(-8, -10), radius * 0.42,
			Color(1, 1, 1, 0.16))
	if not dash_ready:
		var cd_frac: float = clampf(float(world.p_dash_cd) / 120.0, 0.0, 1.0)
		draw_arc(center, radius - 4, -PI / 2.0,
				-PI / 2.0 + TAU * (1.0 - cd_frac), 32,
				Color("#5ac8e0"), 4.0)
	elif dash_ready:
		var pulse: float = 0.5 + 0.5 * sin(t * 4.0)
		draw_arc(center, radius + 4 + pulse * 2.0, 0, TAU, 40,
				Color(0.35, 0.78, 0.88, 0.35 + 0.3 * pulse), 2.0)
	_text(center + Vector2(-23, 8), "DASH", 24,
			Color.WHITE if dash_ready else Color("#b3adce"))
	# --- Floating joystick: base ring, direction ticks, knob with shine.
	if view.mapper.joy_touch_id != -1:
		var origin: Vector2 = view.mapper.joy_origin
		draw_circle(origin, InputMapper.JOY_RADIUS,
				Color(0.08, 0.07, 0.14, 0.42))
		draw_arc(origin, InputMapper.JOY_RADIUS, 0, TAU, 48,
				Color(0.72, 0.68, 0.81, 0.65), 3.0)
		for i in 4:
			var dir := Vector2.from_angle(i * PI / 2.0)
			draw_line(origin + dir * (InputMapper.JOY_RADIUS - 12),
					origin + dir * (InputMapper.JOY_RADIUS - 4),
					Color(0.72, 0.68, 0.81, 0.8), 3.0)
		var knob: Vector2 = origin + (view.mapper.joy_current - origin) \
				.limit_length(InputMapper.JOY_RADIUS)
		draw_circle(knob + Vector2(0, 3), 24, Color(0.03, 0.02, 0.07, 0.4))
		draw_circle(knob, 24, Color(0.3, 0.24, 0.48, 0.85))
		draw_circle(knob, 19, Color(0.48, 0.42, 0.66, 0.9))
		draw_circle(knob + Vector2(-6, -7), 7, Color(1, 1, 1, 0.35))
	if view.paused:
		_overlay("TẠM DỪNG", "Esc/P: tiếp tục")
	elif not world.p_alive:
		_overlay("BỊ TIÊU DIỆT", "KILL %d · Diamond %d · R: chơi lại"
				% [world.kills, world.diamond])


func _overlay(title: String, subtitle: String) -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.05, 0.04, 0.1, 0.72))
	_panel(Rect2(150, 118, 340, 118), Color("#231d38"), Color("#e0503f"))
	draw_string(font, Vector2(2, 170), title, HORIZONTAL_ALIGNMENT_CENTER,
			640, 58, Color(0.05, 0.04, 0.1, 0.9))
	draw_string(font, Vector2(0, 168), title, HORIZONTAL_ALIGNMENT_CENTER,
			640, 58, Color("#e0503f"))
	draw_string(font, Vector2(0, 208), subtitle,
			HORIZONTAL_ALIGNMENT_CENTER, 640, 28, Color("#f7f3ff"))
