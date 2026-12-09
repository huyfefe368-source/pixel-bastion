extends Node2D
## Match view (spec 6.1): renders SimWorld state with tick interpolation,
## feeds device input into the sim at 30 Hz, plays back sim events as
## muzzle flash / recoil / particles / damage numbers / screen shake.
## Art overhaul: 48px detailed sprites, 8-frame walk cycles driven by
## distance travelled, death animations, props, ambient dust, vignette.
## Screenshot mode for docs: --screenshot=<path> --ticks=<n> runs the bot
## for n ticks, captures one frame, and quits. Sequence mode:
## --sequence=<dir> --ticks=<start> --frames=<n> --step=<ticks/frame>
## captures n consecutive bot frames (for the animated GIF preview).

const TILE_PX: float = 32.0
const TICK_DT: float = 1.0 / 30.0
const CHAR_PX: float = 64.0
# Tile sheet indices (tools/art/build_m1_assets.py TILE_NAMES).
const T_WALL_TOP := 8
const T_WALL_FRONT := 9
const T_GATE := 10
const T_WALL_TOP_CRACK := 11
const T_WALL_FRONT_DMG := 12
# FX sheet indices.
const FX_MUZZLE := 0
const FX_SPARK := 4
const FX_BULLET := 7
const FX_SHADOW := 8
const FX_DIAMOND := 9
const FX_SHELL := 10
const FX_GLOW := 11
const FX_SPLAT := 12
const FX_SMOKE := 13
const FX_SPARKLE := 14
# Visual-only props on m01: [tile_x, tile_y, tile_index]. Never collide.
const PROPS: Array = [
	[2, 2, 16], [33, 2, 16], [2, 19, 17], [33, 19, 16],
	[9, 8, 18], [26, 8, 18], [9, 13, 17], [26, 13, 16],
	[17, 5, 22], [18, 17, 22], [4, 10, 16], [31, 10, 17],
	[4, 3, 19], [31, 3, 19], [4, 18, 19], [31, 18, 19],
	[12, 9, 20], [23, 12, 20], [3, 6, 21], [32, 15, 21],
	[15, 14, 23], [21, 7, 23], [7, 16, 20], [28, 5, 21],
]

var world: SimWorld
var mapper := InputMapper.new()
var accumulator: float = 0.0
var prev_pos: Dictionary = {}  # entity id -> Vector2 (tiles), player = 0
var camera: Vector2 = Vector2.ZERO  # top-left in pixels
var paused: bool = false
var muzzle_timer: float = 0.0
var recoil: float = 0.0
var particles: Array[Dictionary] = []
var decals: Array[Dictionary] = []
var damage_numbers: Array[Dictionary] = []
var shake: float = 0.0
var hurt_flash: float = 0.0
var combo: int = 0
var combo_timer: float = 0.0
var anim_time: float = 0.0
var phase_by_id: Dictionary = {}   # walk-cycle phase (cycles)
var last_pos_by_id: Dictionary = {}
var death_at: Dictionary = {}      # zombie id -> anim_time of death
var player_death_at: float = -1.0
var screenshot_path: String = ""
var screenshot_ticks: int = 0
var sequence_dir: String = ""
var sequence_frames: int = 0
var sequence_step: int = 2
var sequence_done: int = 0
var sequence_busy: bool = false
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
		elif arg.begins_with("--sequence="):
			sequence_dir = arg.trim_prefix("--sequence=")
		elif arg.begins_with("--frames="):
			sequence_frames = int(arg.trim_prefix("--frames="))
		elif arg.begins_with("--step="):
			sequence_step = maxi(1, int(arg.trim_prefix("--step=")))
		elif arg.begins_with("--ticks="):
			screenshot_ticks = int(arg.trim_prefix("--ticks="))
		elif arg.begins_with("--seed="):
			seed_value = int(arg.trim_prefix("--seed="))
	world = SimWorld.new(SimData.load_config(seed_value))
	_load_anchors()
	_snapshot_positions()
	if screenshot_path != "" or sequence_dir != "":
		for t in screenshot_ticks:
			_snapshot_positions()
			world.step([SimBot.decide(world)])
			anim_time += TICK_DT
			_consume_events()
			_update_anim_phases()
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
	if sequence_dir != "":
		if sequence_busy or sequence_done >= sequence_frames:
			return
		sequence_busy = true
		for t in sequence_step:
			_snapshot_positions()
			world.step([SimBot.decide(world)])
			_consume_events()
		_update_anim_phases()
		_decay_fx(TICK_DT * sequence_step)
		camera = camera.lerp(_target_camera(), 0.35)
		queue_redraw()
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.save_png("%s/frame_%03d.png" % [sequence_dir, sequence_done])
		sequence_done += 1
		sequence_busy = false
		if sequence_done >= sequence_frames:
			print("sequence saved: ", sequence_done, " frames to ",
					sequence_dir, " kills=", world.kills)
			get_tree().quit(0)
		return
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
	if paused:
		queue_redraw()
		return
	if world.p_alive:
		accumulator += minf(delta, 0.25)
		while accumulator >= TICK_DT:
			accumulator -= TICK_DT
			_snapshot_positions()
			mapper.aim_current = get_viewport().get_mouse_position() \
					if aim_touch_inactive() else mapper.aim_current
			world.step([mapper.poll(_player_screen_pos())])
			_consume_events()
	_update_anim_phases()
	_decay_fx(delta)
	camera = camera.lerp(_target_camera(), clampf(delta * 7.0, 0.0, 1.0))
	queue_redraw()


func _update_anim_phases() -> void:
	# Walk phase advances with distance travelled: feet stay planted
	# relative to ground speed at any frame rate (smooth, no skating).
	_advance_phase(0, _q_to_tiles(world.p_x, world.p_y))
	for z in world.zombies:
		if not z["dead"]:
			_advance_phase(int(z["id"]),
					_q_to_tiles(int(z["x"]), int(z["y"])))


func _advance_phase(id: int, pos: Vector2) -> void:
	var last: Vector2 = last_pos_by_id.get(id, pos)
	var dist: float = pos.distance_to(last)
	phase_by_id[id] = float(phase_by_id.get(id, 0.0)) + dist / 0.55
	last_pos_by_id[id] = pos


func _decay_fx(delta: float) -> void:
	muzzle_timer = maxf(0.0, muzzle_timer - delta)
	hurt_flash = maxf(0.0, hurt_flash - delta * 2.2)
	combo_timer = maxf(0.0, combo_timer - delta)
	if combo_timer <= 0.0:
		combo = 0
	recoil = maxf(0.0, recoil - delta * 26.0)
	shake = maxf(0.0, shake - delta * 16.0)
	for p in particles:
		p["t"] = float(p["t"]) - delta
		p["x"] = float(p["x"]) + float(p["vx"]) * delta
		p["y"] = float(p["y"]) + float(p["vy"]) * delta
		p["vy"] = float(p["vy"]) + float(p["grav"]) * delta
		p["vx"] = float(p["vx"]) * (1.0 - 3.0 * delta)
	particles = particles.filter(
			func(p: Dictionary) -> bool: return float(p["t"]) > 0.0)
	for dn in damage_numbers:
		dn["age"] = float(dn["age"]) + delta
	damage_numbers = damage_numbers.filter(
			func(dn: Dictionary) -> bool: return float(dn["age"]) < 0.75)
	for dc in decals:
		dc["t"] = float(dc["t"]) - delta
	decals = decals.filter(
			func(dc: Dictionary) -> bool: return float(dc["t"]) > 0.0)


func aim_touch_inactive() -> bool:
	return mapper.aim_touch_id == -1


func _target_camera() -> Vector2:
	var p: Vector2 = _q_to_tiles(world.p_x, world.p_y) * TILE_PX
	var aim_dir := Vector2.from_angle(world.p_aim * TAU / 4096.0)
	p += aim_dir * 16.0  # slight lookahead toward aim
	var view: Vector2 = get_viewport_rect().size
	var max_cam := Vector2(world.width * TILE_PX, world.height * TILE_PX) - view
	return Vector2(clampf(p.x - view.x / 2.0, 0.0, maxf(0.0, max_cam.x)),
			clampf(p.y - view.y / 2.0, 0.0, maxf(0.0, max_cam.y)))


func _player_screen_pos() -> Vector2:
	return _q_to_tiles(world.p_x, world.p_y) * TILE_PX - camera


func _spawn_particle(pos: Vector2, vel: Vector2, life: float,
		color: Color, size: float, grav: float = 0.0, kind: int = 0) -> void:
	if particles.size() > 320:
		particles.pop_front()
	particles.append({"x": pos.x, "y": pos.y, "vx": vel.x, "vy": vel.y,
			"t": life, "life": life, "color": color, "size": size,
			"grav": grav, "kind": kind})


func _burst(pos: Vector2, count: int, colors: Array, speed: float,
		life: float, size: float, grav: float = 0.0) -> void:
	for i in count:
		var a: float = randf() * TAU
		var s: float = speed * randf_range(0.3, 1.0)
		_spawn_particle(pos, Vector2.from_angle(a) * s,
				life * randf_range(0.6, 1.15),
				colors[randi() % colors.size()],
				size * randf_range(0.7, 1.4), grav)


func _consume_events() -> void:
	for e in world.events:
		var pos := Vector2(int(e.get("x", 0)) / 65536.0,
				int(e.get("y", 0)) / 65536.0)
		match String(e.get("type", "")):
			"shot":
				muzzle_timer = 0.09
				recoil = 3.2
				var aim_dir := Vector2.from_angle(
						int(e["aim"]) * TAU / 4096.0)
				var gun_pos: Vector2 = _q_to_tiles(world.p_x, world.p_y) \
						+ aim_dir * 0.55 + Vector2(0, -0.35)
				# Ejected shell arcs sideways and falls.
				_spawn_particle(gun_pos,
						aim_dir.orthogonal() * randf_range(1.2, 2.0)
						+ Vector2(0, -1.6),
						0.55, Color("#ffd23f"), 3.0, 7.0, 1)
				_spawn_particle(gun_pos + aim_dir * 0.4,
						aim_dir * 0.7 + Vector2(0, -0.5),
						0.4, Color(0.72, 0.68, 0.81, 0.5), 9.0, -0.6, 2)
			"hit":
				_burst(pos + Vector2(0, -0.45), 7,
						[Color("#a02e3c"), Color("#e0503f"),
						Color("#ff9a73")], 2.6, 0.38, 3.0, 5.0)
				damage_numbers.append({"x": pos.x, "y": pos.y - 0.95,
						"age": 0.0, "text": str(int(e["dmg"])),
						"crit": bool(e["crit"])})
			"kill":
				combo += 1
				combo_timer = 3.0
				death_at[int(e["id"])] = anim_time
				_burst(pos + Vector2(0, -0.4), 16,
						[Color("#a02e3c"), Color("#e0503f"),
						Color("#86b08a"), Color("#ffd23f")],
						3.4, 0.55, 3.5, 6.0)
				if decals.size() > 40:
					decals.pop_front()
				decals.append({"x": pos.x, "y": pos.y, "t": 14.0})
			"wall_hit":
				_burst(pos, 5, [Color("#ffd23f"), Color("#98a6c4"),
						Color("#f7f3ff")], 2.0, 0.25, 2.5, 4.0)
			"dash":
				var ppos: Vector2 = _q_to_tiles(world.p_x, world.p_y)
				_burst(ppos + Vector2(0, -0.1), 10,
						[Color(0.72, 0.68, 0.81, 0.55),
						Color(0.35, 0.3, 0.5, 0.55)], 1.4, 0.45, 6.0, -0.4)
			"player_hurt":
				shake = 2.6
				hurt_flash = 1.0
				_burst(_q_to_tiles(world.p_x, world.p_y) + Vector2(0, -0.5),
						8, [Color("#e0503f"), Color("#ff9a73")],
						2.4, 0.4, 3.0, 5.0)
			"player_dead":
				shake = 4.0
				player_death_at = anim_time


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
			if screenshot_path == "" and sequence_dir == "" else 1.0
	return prev.lerp(current, alpha)


func _draw() -> void:
	var shake_offset := Vector2.ZERO
	if shake > 0.0:
		shake_offset = Vector2(randf_range(-shake, shake),
				randf_range(-shake, shake))
	draw_set_transform(-camera + shake_offset, 0.0, Vector2.ONE)
	_draw_tiles()
	_draw_helipad()
	_draw_decals()
	_draw_props()
	# Actors sorted by y for simple depth.
	var actors: Array[Dictionary] = []
	for z in world.zombies:
		if z["dead"] and anim_time - float(death_at.get(int(z["id"]),
				anim_time - 99.0)) > 1.7:
			continue  # corpse fully faded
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
	_draw_particles()
	_draw_damage_numbers()
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	_draw_grade_and_vignette()


func _tile_hash(tx: int, ty: int) -> int:
	# Integer mix (low bits of a plain xor hash cluster badly).
	var h: int = (tx * 374761393 + ty * 668265263) ^ ((tx + ty) * 2246822519)
	h = (h ^ (h >> 13)) * 1274126177
	return absi(h ^ (h >> 16))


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
			var h: int = _tile_hash(tx, ty)
			var idx: int
			if world.is_wall_tile(tx, ty):
				if not world.is_wall_tile(tx, ty + 1):
					idx = T_WALL_FRONT_DMG if h % 5 == 0 else T_WALL_FRONT
				else:
					idx = T_WALL_TOP_CRACK if h % 4 == 0 else T_WALL_TOP
			elif Vector2i(tx, ty) in world.spawn_gates:
				idx = T_GATE
			else:
				var r: int = h % 100
				if r < 55:
					idx = 0
				elif r < 85:
					idx = 1
				elif r < 88:
					idx = 2
				elif r < 91:
					idx = 3
				elif r < 94:
					idx = 4
				elif r < 96:
					idx = 5
				elif r < 98:
					idx = 6
				else:
					idx = 7
			draw_texture_rect_region(tex_tiles,
					Rect2(tx * TILE_PX, ty * TILE_PX, TILE_PX, TILE_PX),
					Rect2((idx % 8) * 32, (idx / 8) * 32, 32, 32))
			# Soft shadow cast by a wall onto the floor below it.
			if not world.is_wall_tile(tx, ty) \
					and world.is_wall_tile(tx, ty - 1):
				draw_rect(Rect2(tx * TILE_PX, ty * TILE_PX, TILE_PX, 9),
						Color(0.2, 0.2, 0.28, 0.25))
				draw_rect(Rect2(tx * TILE_PX, ty * TILE_PX + 9, TILE_PX, 5),
						Color(0.2, 0.2, 0.28, 0.12))


func _draw_helipad() -> void:
	# Painted helipad-style circle at map center (decoration only).
	var center := Vector2(world.width, world.height) * TILE_PX * 0.5
	draw_circle(center, 168.0, Color("#8f8a7c"))
	draw_circle(center, 160.0, Color("#a8a294"))
	draw_arc(center, 150.0, 0, TAU, 72, Color("#f7f3ff"), 5.0)
	draw_arc(center, 118.0, 0, TAU, 64, Color(0.56, 0.54, 0.49, 0.6), 3.0)


func _draw_decals() -> void:
	for dc in decals:
		var alpha: float = clampf(float(dc["t"]) / 3.0, 0.0, 0.85)
		var pos := Vector2(float(dc["x"]), float(dc["y"])) * TILE_PX
		draw_texture_rect_region(tex_fx,
				Rect2(pos - Vector2(20, 10), Vector2(40, 24)),
				Rect2(FX_SPLAT * 32, 0, 32, 32),
				Color(1, 1, 1, alpha))


func _draw_props() -> void:
	for prop in PROPS:
		var tx: int = int(prop[0])
		var ty: int = int(prop[1])
		var idx: int = int(prop[2])
		var pos := Vector2(tx, ty) * TILE_PX
		if idx == 19:  # lamp glow
			var flicker: float = 0.75 + 0.25 * sin(anim_time * 7.0
					+ tx * 1.7 + ty)
			draw_texture_rect_region(tex_fx,
					Rect2(pos - Vector2(18, 22), Vector2(68, 68)),
					Rect2(FX_GLOW * 32, 0, 32, 32),
					Color(1, 0.9, 0.55, 0.26 * flicker))
		else:
			draw_texture_rect_region(tex_fx,
					Rect2(pos + Vector2(-2, 14), Vector2(36, 18)),
					Rect2(FX_SHADOW * 32, 0, 32, 32),
					Color(1, 1, 1, 0.8))
		draw_texture_rect_region(tex_tiles,
				Rect2(pos, Vector2(TILE_PX, TILE_PX)),
				Rect2((idx % 8) * 32, (idx / 8) * 32, 32, 32))


func _char_rect(index: int, dir_row: int) -> Rect2:
	# 54 frames packed 8 cols (see builder _sheet).
	var idx: int = dir_row * 18 + index
	return Rect2((idx % 8) * CHAR_PX, (idx / 8) * CHAR_PX,
			CHAR_PX, CHAR_PX)


func _draw_actor(tex: Texture2D, index: int, dir_row: int,
		pos_tiles: Vector2, flip: bool, modulate: Color,
		tilt: float = 0.0, squash: float = 1.0) -> void:
	var pos_px: Vector2 = pos_tiles * TILE_PX
	# Soft ellipse shadow.
	draw_set_transform(pos_px - camera, 0.0, Vector2(1.0, 0.42))
	draw_circle(Vector2(0, 4), 19.0, Color(0.1, 0.1, 0.16, 0.30))
	draw_set_transform(pos_px - camera, tilt,
			Vector2(-1.0 if flip else 1.0, squash))
	draw_texture_rect_region(tex,
			Rect2(-CHAR_PX / 2.0, -56.0, CHAR_PX, CHAR_PX),
			_char_rect(index, dir_row), modulate)
	draw_set_transform(-camera, 0.0, Vector2.ONE)


func _draw_zombie(z: Dictionary) -> void:
	var id: int = int(z["id"])
	var pos: Vector2 = _interp(id, _q_to_tiles(int(z["x"]), int(z["y"])))
	var dx: int = world.p_x - int(z["x"])
	var dy: int = world.p_y - int(z["y"])
	var dir: int = SimTrig.body_dir_from_aim(SimTrig.aim_from_vector(dx, dy))
	var dir_row: int = [2, 0, 2, 1][dir]
	var index: int
	var alpha: float = 1.0
	var tilt: float = sin(anim_time * 3.1 + id * 1.93) * 0.045
	var squash: float = 1.0
	if z["dead"]:
		var age: float = anim_time - float(death_at.get(id, anim_time))
		index = 12 + mini(5, int(age * 9.0))
		alpha = clampf(1.0 - maxf(0.0, age - 0.95) / 0.7, 0.0, 1.0)
		tilt = 0.0
	else:
		var reach_q: int = 82000
		if SimFixed.length_q(dx, dy) <= reach_q and world.p_alive:
			index = 8 + int(anim_time * 7.0 + id) % 4  # attack cycle
		else:
			index = int(float(phase_by_id.get(id, 0.0)) * 8.0) % 8
		if int(z["flash"]) > 0:
			squash = 0.94
	var modulate := Color(2.4, 2.4, 2.4, alpha) if int(z["flash"]) > 0 \
			and not z["dead"] else Color(1, 1, 1, alpha)
	_draw_actor(tex_zombie, index, dir_row, pos, dir == 0, modulate,
			tilt, squash)
	# HP bar when damaged and alive.
	var hp: int = int(z["hp"])
	var max_hp: int = int(world.cfg.get("zombie_hp", 40))
	if hp < max_hp and not z["dead"]:
		var bar_pos: Vector2 = pos * TILE_PX + Vector2(-16, -62)
		draw_rect(Rect2(bar_pos - Vector2(1, 1), Vector2(34, 7)),
				Color("#14111f"))
		draw_rect(Rect2(bar_pos, Vector2(32, 5)), Color("#5a1f3a"))
		var frac: float = clampf(float(hp) / max_hp, 0.0, 1.0)
		draw_rect(Rect2(bar_pos, Vector2(32.0 * frac, 5)), Color("#ff3b30"))
		draw_rect(Rect2(bar_pos, Vector2(32.0 * frac, 2)), Color("#ff9a73"))


func _draw_player() -> void:
	var pos: Vector2 = _interp(0, _q_to_tiles(world.p_x, world.p_y))
	var dir: int = world.p_body_dir
	var dir_row: int = [2, 0, 2, 1][dir]
	var index: int
	if not world.p_alive:
		var age: float = anim_time - player_death_at \
				if player_death_at >= 0.0 else 1.0
		index = 12 + mini(5, int(age * 8.0))
	elif world.p_moving:
		index = 4 + int(float(phase_by_id.get(0, 0.0)) * 8.0) % 8
	else:
		index = int(anim_time * 2.6) % 4  # breathing idle
	var gun_idx: int = SimTrig.gun_frame_idx(world.p_aim)
	var behind: bool = SimTrig.gun_behind_body(gun_idx)
	var modulate := Color(1.6, 0.75, 0.75) if hurt_flash > 0.55 \
			else Color.WHITE
	if behind and world.p_alive:
		_draw_gun(pos, gun_idx)
	_draw_actor(tex_hero, index, dir_row, pos, dir == 0, modulate)
	if not behind and world.p_alive:
		_draw_gun(pos, gun_idx)


func _draw_gun(pos_tiles: Vector2, gun_idx: int) -> void:
	var grip_offset := Vector2(13, -20)
	if world.p_body_dir == 2:
		grip_offset = Vector2(-13, -20)
	elif world.p_body_dir == 1:
		grip_offset = Vector2(14, -17)
	elif world.p_body_dir == 3:
		grip_offset = Vector2(14, -23)
	var aim_dir := Vector2.from_angle(world.p_aim * TAU / 4096.0)
	var grip := Vector2(28, 38)
	if gun_anchors.size() == 32:
		var g: Array = gun_anchors[gun_idx]["grip"]
		grip = Vector2(float(g[0]), float(g[1]))
	var origin: Vector2 = pos_tiles * TILE_PX + grip_offset - grip \
			- aim_dir * recoil
	draw_texture_rect_region(tex_gun, Rect2(origin, Vector2(CHAR_PX, CHAR_PX)),
			Rect2((gun_idx % 8) * CHAR_PX, (gun_idx / 8) * CHAR_PX,
					CHAR_PX, CHAR_PX))
	if muzzle_timer > 0.0 and gun_anchors.size() == 32:
		var muzzle: Array = gun_anchors[gun_idx]["muzzle"]
		var mpos: Vector2 = origin + Vector2(float(muzzle[0]),
				float(muzzle[1]))
		var frame: int = clampi(int((0.09 - muzzle_timer) / 0.09 * 4.0), 0, 3)
		draw_set_transform(mpos - camera,
				world.p_aim * TAU / 4096.0, Vector2.ONE)
		draw_texture_rect_region(tex_fx, Rect2(-16, -24, 48, 48),
				Rect2((FX_MUZZLE + frame) * 32, 0, 32, 32))
		draw_set_transform(-camera, 0.0, Vector2.ONE)
		# Brief light spill at the muzzle.
		draw_texture_rect_region(tex_fx,
				Rect2(mpos - Vector2(30, 30), Vector2(60, 60)),
				Rect2(FX_GLOW * 32, 0, 32, 32),
				Color(1, 0.85, 0.5, muzzle_timer / 0.09 * 0.5))


func _draw_bullets() -> void:
	for b in world.bullets:
		var pos: Vector2 = _interp(int(b["id"]),
				_q_to_tiles(int(b["x"]), int(b["y"])))
		var vel := Vector2(float(int(b["vx"])), float(int(b["vy"])))
		var angle: float = vel.angle()
		var head: Vector2 = pos * TILE_PX + Vector2(0, -14)
		var tail: Vector2 = head - vel.normalized() * 20.0
		draw_line(tail, head, Color(1, 0.62, 0.16, 0.35), 4.0)
		draw_line(tail, head, Color(1, 0.82, 0.25, 0.8), 2.0)
		draw_set_transform(head - camera, angle, Vector2.ONE)
		draw_texture_rect_region(tex_fx, Rect2(-16, -16, 32, 32),
				Rect2(FX_BULLET * 32, 0, 32, 32))
		draw_set_transform(-camera, 0.0, Vector2.ONE)


func _draw_particles() -> void:
	for p in particles:
		var pos := Vector2(float(p["x"]), float(p["y"])) * TILE_PX
		var frac: float = clampf(float(p["t"]) / float(p["life"]), 0.0, 1.0)
		var color: Color = p["color"]
		color.a *= frac
		var size: float = float(p["size"])
		match int(p["kind"]):
			1:  # shell casing sprite
				draw_texture_rect_region(tex_fx,
						Rect2(pos - Vector2(8, 8), Vector2(16, 16)),
						Rect2(FX_SHELL * 32, 0, 32, 32), color)
			2:  # smoke puff
				draw_texture_rect_region(tex_fx,
						Rect2(pos - Vector2(size, size),
								Vector2(size * 2, size * 2)),
						Rect2(FX_SMOKE * 32, 0, 32, 32), color)
			_:
				draw_circle(pos, size * (0.5 + 0.5 * frac), color)


func _draw_damage_numbers() -> void:
	var font: Font = ThemeDB.fallback_font
	for dn in damage_numbers:
		var age: float = float(dn["age"])
		var pop: float = 1.0 - pow(1.0 - clampf(age / 0.16, 0.0, 1.0), 3.0)
		var rise: float = 26.0 * (1.0 - pow(1.0 - clampf(age / 0.75,
				0.0, 1.0), 2.0))
		var pos := Vector2(float(dn["x"]), float(dn["y"])) * TILE_PX \
				+ Vector2(0, -rise)
		var crit: bool = bool(dn["crit"])
		var size: int = int((44.0 if crit else 32.0) * (0.55 + 0.45 * pop))
		var color := Color("#ffcf3f") if crit else Color("#ff8a1e")
		color.a = clampf(1.0 - maxf(0.0, age - 0.5) / 0.25, 0.0, 1.0)
		var text: String = String(dn["text"]) + ("!" if crit else "")
		draw_string_outline(font, pos, text, HORIZONTAL_ALIGNMENT_CENTER,
				80, size, 8, Color(0.05, 0.04, 0.08, color.a))
		draw_string(font, pos, text, HORIZONTAL_ALIGNMENT_CENTER,
				80, size, color)


func _draw_ambient() -> void:
	# Drifting dust motes (deterministic, view-only).
	var view: Vector2 = get_viewport_rect().size
	for i in 34:
		var seed_x: float = fmod(i * 197.31, view.x + 40.0)
		var seed_y: float = fmod(i * 113.77, view.y + 40.0)
		var drift := Vector2(
				sin(anim_time * 0.35 + i * 1.7) * 14.0
				+ anim_time * 4.0,
				cos(anim_time * 0.27 + i * 2.3) * 9.0)
		var p: Vector2 = camera + Vector2(
				fmod(seed_x + drift.x, view.x + 40.0) - 20.0,
				fmod(seed_y + drift.y, view.y + 40.0) - 20.0)
		var twinkle: float = 0.10 + 0.10 * (0.5 + 0.5
				* sin(anim_time * 1.6 + i * 2.9))
		draw_circle(p, 1.6, Color(0.85, 0.82, 0.95, twinkle))


func _draw_grade_and_vignette() -> void:
	# Art v2: bright clean scene, no vignette/grade. Only hurt feedback.
	var view: Vector2 = get_viewport_rect().size
	if hurt_flash > 0.0:
		draw_rect(Rect2(Vector2.ZERO, view),
				Color(0.85, 0.16, 0.14, 0.14 * hurt_flash))
	if world != null and world.p_alive \
			and float(world.p_hp) / maxi(1, world.p_max_hp) < 0.3:
		var pulse: float = 0.08 + 0.05 * sin(anim_time * 5.0)
		draw_rect(Rect2(Vector2.ZERO, view), Color(0.7, 0.1, 0.12, pulse))
