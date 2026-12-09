extends Node2D
## Match view (spec 6.1): renders SimWorld state with tick interpolation,
## feeds device input into the sim at 30 Hz, plays back sim events as
## muzzle flash / hit sparks / damage numbers / screen shake.
## Screenshot mode for docs: --screenshot=<path> --ticks=<n> runs the bot
## for n ticks, captures one frame, and quits.

const TILE_PX: float = 32.0
const TICK_DT: float = 1.0 / 30.0

var world: SimWorld
var mapper := InputMapper.new()
var accumulator: float = 0.0
var prev_pos: Dictionary = {}  # entity id -> Vector2 (tiles), player = 0
var camera: Vector2 = Vector2.ZERO  # top-left in pixels
var paused: bool = false
var muzzle_timer: float = 0.0
var muzzle_aim: int = 0
var sparks: Array[Dictionary] = []
var damage_numbers: Array[Dictionary] = []
var shake: float = 0.0
var anim_time: float = 0.0
var screenshot_path: String = ""
var screenshot_ticks: int = 0
var frames_rendered: int = 0

var tex_hero: Texture2D = preload("res://assets/sprites/hero_c03.png")
var tex_zombie: Texture2D = preload("res://assets/sprites/zombie_z01.png")
var tex_gun: Texture2D = preload("res://assets/sprites/gun_g101.png")
var tex_tiles: Texture2D = preload("res://assets/tiles/tiles_m01.png")
var tex_fx: Texture2D = preload("res://assets/sprites/fx.png")
var gun_anchors: Array = []


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var seed_value: int = 20261209
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--screenshot="):
			screenshot_path = arg.trim_prefix("--screenshot=")
		elif arg.begins_with("--ticks="):
			screenshot_ticks = int(arg.trim_prefix("--ticks="))
		elif arg.begins_with("--seed="):
			seed_value = int(arg.trim_prefix("--seed="))
	world = SimWorld.new(SimData.load_config(seed_value))
	_load_anchors()
	_snapshot_positions()
	if screenshot_path != "":
		for t in screenshot_ticks:
			_snapshot_positions()
			world.step([SimBot.decide(world)])
			_consume_events()
			_decay_fx(TICK_DT)
		_snapshot_positions()
		camera = _target_camera()


func _load_anchors() -> void:
	var f := FileAccess.open("res://data/gun_anchors.json", FileAccess.READ)
	if f != null:
		var data: Dictionary = JSON.parse_string(f.get_as_text())
		gun_anchors = data.get("guns", {}).get("g101", {}).get("frames", [])


func _snapshot_positions() -> void:
	prev_pos[0] = _q_to_tiles(world.p_x, world.p_y)
	for z in world.zombies:
		prev_pos[int(z["id"])] = _q_to_tiles(int(z["x"]), int(z["y"]))
	for b in world.bullets:
		prev_pos[int(b["id"])] = _q_to_tiles(int(b["x"]), int(b["y"]))


static func _q_to_tiles(x: int, y: int) -> Vector2:
	return Vector2(x / 65536.0, y / 65536.0)


func _process(delta: float) -> void:
	anim_time += delta
	if screenshot_path != "":
		frames_rendered += 1
		queue_redraw()
		if frames_rendered == 5:
			await RenderingServer.frame_post_draw
			var img: Image = get_viewport().get_texture().get_image()
			img.save_png(screenshot_path)
			print("screenshot saved: ", screenshot_path, " ", img.get_size(),
					" player_tiles=", _q_to_tiles(world.p_x, world.p_y),
					" camera=", camera, " kills=", world.kills,
					" zombies=", world.alive_zombies())
			get_tree().quit(0)
		return
	if paused or not world.p_alive:
		queue_redraw()
		return
	accumulator += minf(delta, 0.25)
	while accumulator >= TICK_DT:
		accumulator -= TICK_DT
		_snapshot_positions()
		mapper.aim_current = get_viewport().get_mouse_position() \
				if aim_touch_inactive() else mapper.aim_current
		world.step([mapper.poll(_player_screen_pos())])
		_consume_events()
	_decay_fx(delta)
	shake = maxf(0.0, shake - delta * 14.0)
	camera = camera.lerp(_target_camera(), clampf(delta * 8.0, 0.0, 1.0))
	queue_redraw()


func _decay_fx(delta: float) -> void:
	muzzle_timer = maxf(0.0, muzzle_timer - delta)
	for s in sparks:
		s["t"] = float(s["t"]) - delta
	sparks = sparks.filter(func(s: Dictionary) -> bool: return float(s["t"]) > 0.0)
	for dn in damage_numbers:
		dn["t"] = float(dn["t"]) - delta
		dn["y"] = float(dn["y"]) - delta * 0.7
	damage_numbers = damage_numbers.filter(
			func(dn: Dictionary) -> bool: return float(dn["t"]) > 0.0)


func aim_touch_inactive() -> bool:
	return mapper.aim_touch_id == -1


func _target_camera() -> Vector2:
	var p: Vector2 = _q_to_tiles(world.p_x, world.p_y) * TILE_PX
	var view: Vector2 = get_viewport_rect().size
	var max_cam := Vector2(world.width * TILE_PX, world.height * TILE_PX) - view
	return Vector2(clampf(p.x - view.x / 2.0, 0.0, maxf(0.0, max_cam.x)),
			clampf(p.y - view.y / 2.0, 0.0, maxf(0.0, max_cam.y)))


func _player_screen_pos() -> Vector2:
	return _q_to_tiles(world.p_x, world.p_y) * TILE_PX - camera


func _consume_events() -> void:
	for e in world.events:
		match String(e.get("type", "")):
			"shot":
				muzzle_timer = 0.06
				muzzle_aim = int(e["aim"])
			"hit":
				sparks.append({"x": int(e["x"]) / 65536.0,
						"y": int(e["y"]) / 65536.0, "t": 0.12})
				damage_numbers.append({"x": int(e["x"]) / 65536.0,
						"y": int(e["y"]) / 65536.0 - 0.6, "t": 0.7,
						"text": str(int(e["dmg"])),
						"crit": bool(e["crit"])})
			"kill":
				sparks.append({"x": int(e["x"]) / 65536.0,
						"y": int(e["y"]) / 65536.0, "t": 0.2})
			"player_hurt":
				shake = 3.0
			"player_dead":
				shake = 5.0


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_ESCAPE or \
				event.physical_keycode == KEY_P:
			if world.p_alive:
				paused = not paused
		if event.physical_keycode == KEY_R and not world.p_alive:
			get_tree().reload_current_scene()
	mapper.handle_event(event, get_viewport_rect().size)


func _interp(id: int, current: Vector2) -> Vector2:
	var prev: Vector2 = prev_pos.get(id, current)
	var alpha: float = clampf(accumulator / TICK_DT, 0.0, 1.0) \
			if screenshot_path == "" else 1.0
	return prev.lerp(current, alpha)


func _draw() -> void:
	var shake_offset := Vector2.ZERO
	if shake > 0.0:
		shake_offset = Vector2(randf_range(-shake, shake),
				randf_range(-shake, shake))
	draw_set_transform(-camera + shake_offset, 0.0, Vector2.ONE)
	_draw_tiles()
	# Actors sorted by y for simple depth.
	var actors: Array[Dictionary] = []
	for z in world.zombies:
		actors.append({"y": int(z["y"]), "zombie": z})
	actors.append({"y": world.p_y, "zombie": {}})
	actors.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return int(a["y"]) < int(b["y"]))
	for a in actors:
		if (a["zombie"] as Dictionary).is_empty():
			_draw_player()
		else:
			_draw_zombie(a["zombie"])
	_draw_bullets()
	_draw_fx()
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _draw_tiles() -> void:
	var view: Vector2 = get_viewport_rect().size
	var x0: int = clampi(int(camera.x / TILE_PX) - 1, 0, world.width - 1)
	var y0: int = clampi(int(camera.y / TILE_PX) - 1, 0, world.height - 1)
	var x1: int = clampi(int((camera.x + view.x) / TILE_PX) + 1,
			0, world.width - 1)
	var y1: int = clampi(int((camera.y + view.y) / TILE_PX) + 1,
			0, world.height - 1)
	for ty in range(y0, y1 + 1):
		for tx in range(x0, x1 + 1):
			var idx: int
			if world.is_wall_tile(tx, ty):
				# Front face when the tile below is floor, else top.
				idx = 6 if not world.is_wall_tile(tx, ty + 1) else 5
			elif Vector2i(tx, ty) in world.spawn_gates:
				idx = 7
			else:
				var h: int = (tx * 73856093) ^ (ty * 19349663)
				idx = 2 + (h % 3) if h % 17 == 0 else h % 2
			draw_texture_rect_region(tex_tiles,
					Rect2(tx * TILE_PX, ty * TILE_PX, TILE_PX, TILE_PX),
					Rect2(idx * 32, 0, 32, 32))


func _frame_rect(col: int, row: int) -> Rect2:
	return Rect2(col * 32, row * 32, 32, 32)


func _draw_shadow(pos_tiles: Vector2) -> void:
	draw_texture_rect_region(tex_fx,
			Rect2(pos_tiles * TILE_PX - Vector2(16, 8), Vector2(32, 32)),
			_frame_rect(6, 0))


func _draw_zombie(z: Dictionary) -> void:
	var pos: Vector2 = _interp(int(z["id"]),
			_q_to_tiles(int(z["x"]), int(z["y"])))
	_draw_shadow(pos)
	var dx: int = world.p_x - int(z["x"])
	var dy: int = world.p_y - int(z["y"])
	var dir: int = SimTrig.body_dir_from_aim(SimTrig.aim_from_vector(dx, dy))
	var row: int = [2, 0, 2, 1][dir]  # right uses side row, flipped
	var col: int = int(anim_time * 6.0 + int(z["id"])) % 4
	var reach_q: int = 80000
	if SimFixed.length_q(dx, dy) <= reach_q and world.p_alive:
		col = 4 + int(anim_time * 4.0) % 2  # attack frames
	var dest := Rect2(pos * TILE_PX - Vector2(16, 26), Vector2(32, 32))
	var modulate := Color(3, 3, 3) if int(z["flash"]) > 0 else Color.WHITE
	if dir == 0:  # flip side sprite for right
		draw_set_transform(-camera, 0.0, Vector2(-1, 1))
		dest.position.x = -dest.position.x - 32.0
		draw_texture_rect_region(tex_zombie, dest, _frame_rect(col, row),
				modulate)
		draw_set_transform(-camera, 0.0, Vector2.ONE)
	else:
		draw_texture_rect_region(tex_zombie, dest, _frame_rect(col, row),
				modulate)
	# HP bar when damaged.
	var hp: int = int(z["hp"])
	var max_hp: int = int(world.cfg.get("zombie_hp", 40))
	if hp < max_hp:
		var bar_pos: Vector2 = pos * TILE_PX + Vector2(-11, -30)
		draw_rect(Rect2(bar_pos, Vector2(22, 3)), Color("#14111f"))
		draw_rect(Rect2(bar_pos + Vector2(1, 1),
				Vector2(20.0 * hp / max_hp, 1)), Color("#e0503f"))


func _draw_player() -> void:
	var pos: Vector2 = _interp(0, _q_to_tiles(world.p_x, world.p_y))
	_draw_shadow(pos)
	var dir: int = world.p_body_dir
	var row: int = [2, 0, 2, 1][dir]
	var col: int
	if not world.p_alive:
		col = 9
	elif world.p_moving:
		col = 2 + int(anim_time * 9.0) % 4
	else:
		col = int(anim_time * 2.0) % 2
	var dest := Rect2(pos * TILE_PX - Vector2(16, 26), Vector2(32, 32))
	var gun_idx: int = SimTrig.gun_frame_idx(world.p_aim)
	var behind: bool = SimTrig.gun_behind_body(gun_idx)
	if behind and world.p_alive:
		_draw_gun(pos, gun_idx)
	if dir == 0:
		draw_set_transform(-camera, 0.0, Vector2(-1, 1))
		var flipped := dest
		flipped.position.x = -dest.position.x - 32.0
		draw_texture_rect_region(tex_hero, flipped, _frame_rect(col, row))
		draw_set_transform(-camera, 0.0, Vector2.ONE)
	else:
		draw_texture_rect_region(tex_hero, dest, _frame_rect(col, row))
	if not behind and world.p_alive:
		_draw_gun(pos, gun_idx)


func _draw_gun(pos_tiles: Vector2, gun_idx: int) -> void:
	# Grip anchor sits at the hand: offset from body center by facing.
	var grip_offset := Vector2(6, -12)
	if world.p_body_dir == 2:
		grip_offset = Vector2(-6, -12)
	elif world.p_body_dir == 1:
		grip_offset = Vector2(8, -10)
	elif world.p_body_dir == 3:
		grip_offset = Vector2(8, -14)
	var origin: Vector2 = pos_tiles * TILE_PX + grip_offset - Vector2(9, 17)
	draw_texture_rect_region(tex_gun, Rect2(origin, Vector2(32, 32)),
			Rect2((gun_idx % 8) * 32, (gun_idx / 8) * 32, 32, 32))
	if muzzle_timer > 0.0 and gun_anchors.size() == 32:
		var muzzle: Array = gun_anchors[gun_idx]["muzzle"]
		var mpos: Vector2 = origin + Vector2(float(muzzle[0]),
				float(muzzle[1]))
		var frame: int = 1 if muzzle_timer > 0.03 else 2
		draw_texture_rect_region(tex_fx,
				Rect2(mpos - Vector2(16, 16), Vector2(32, 32)),
				_frame_rect(frame, 0))


func _draw_bullets() -> void:
	for b in world.bullets:
		var pos: Vector2 = _interp(int(b["id"]),
				_q_to_tiles(int(b["x"]), int(b["y"])))
		var angle: float = atan2(float(int(b["vy"])), float(int(b["vx"])))
		draw_set_transform(pos * TILE_PX - camera, angle, Vector2.ONE)
		draw_texture_rect_region(tex_fx, Rect2(-16, -16, 32, 32),
				_frame_rect(5, 0))
		draw_set_transform(-camera, 0.0, Vector2.ONE)


func _draw_fx() -> void:
	for s in sparks:
		var pos := Vector2(float(s["x"]), float(s["y"])) * TILE_PX
		draw_texture_rect_region(tex_fx,
				Rect2(pos - Vector2(16, 16), Vector2(32, 32)),
				_frame_rect(3 if float(s["t"]) > 0.06 else 4, 0))
	var font: Font = ThemeDB.fallback_font
	for dn in damage_numbers:
		var pos := Vector2(float(dn["x"]), float(dn["y"])) * TILE_PX
		var color := Color("#ffd23f") if bool(dn["crit"]) else Color.WHITE
		draw_string_outline(font, pos, String(dn["text"]),
				HORIZONTAL_ALIGNMENT_CENTER, 40, 16, 4, Color("#14111f"))
		draw_string(font, pos, String(dn["text"]),
				HORIZONTAL_ALIGNMENT_CENTER, 40, 16, color)
