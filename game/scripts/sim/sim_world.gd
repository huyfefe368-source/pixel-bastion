class_name SimWorld
extends RefCounted
## Deterministic combat sim (spec 6): 30 Hz tick, Q16.16 positions,
## integer math only, entities iterated in id order. The view layer reads
## state + events; it never writes back. M1 scope: one player (Xạ Thủ),
## pistol g101, zombie z01, tile walls, flow field, auto/manual aim.

const TICK_RATE: int = 30
const CRIT_CHANCE_PM: int = 500  # 5% (spec 7.1)
const CRIT_MULT_PM: int = 20000  # x2.0
const DASH_TILES_Q: int = 3 << 16  # 3 tiles over 6 ticks (spec 7.1)
const DASH_TICKS: int = 6
const DASH_COOLDOWN: int = 120  # 4 s

var cfg: Dictionary
var tick: int = 0
var width: int = 0
var height: int = 0
var walls := PackedByteArray()
var spawn_gates: Array[Vector2i] = []
var flow := SimFlow.new()

var rng_wave: SimRng
var rng_drop: SimRng
var rng_crit: SimRng
var rng_shop: SimRng

# Player state (all Q16.16 positions).
var p_x: int = 0
var p_y: int = 0
var p_hp: int = 1
var p_max_hp: int = 1
var p_aim: int = 0
var p_body_dir: int = 1
var p_alive: bool = true
var p_target_id: int = -1
var p_fire_cd: int = 0
var p_dash_cd: int = 0
var p_dash_ticks: int = 0
var p_dash_aim: int = 0
var p_prev_buttons: int = 0
var p_moving: bool = false

var zombies: Array[Dictionary] = []  # {id,x,y,hp,attack_cd,flash,dead}
var bullets: Array[Dictionary] = []  # {id,x,y,vx,vy,life,dead}
var next_id: int = 1
var events: Array[Dictionary] = []

var kills: int = 0
var shots: int = 0
var hits: int = 0
var damage_taken: int = 0
var diamond: int = 0
var state_hash: int = 0


func _init(config: Dictionary) -> void:
	cfg = config
	var seed_value: int = int(cfg.get("seed", 1))
	rng_wave = SimRng.new(SimRng.derive_seed(seed_value, 0))
	rng_drop = SimRng.new(SimRng.derive_seed(seed_value, 1))
	rng_crit = SimRng.new(SimRng.derive_seed(seed_value, 2))
	rng_shop = SimRng.new(SimRng.derive_seed(seed_value, 3))
	_parse_grid(cfg.get("grid", []))
	p_max_hp = int(cfg.get("player_hp", 90))
	p_hp = p_max_hp
	_rebuild_flow()
	var initial: int = int(cfg.get("spawn_initial", 0))
	for i in initial:
		_spawn_zombie()
	state_hash = _compute_hash()


func _parse_grid(rows: Array) -> void:
	height = rows.size()
	width = 0
	for r in rows:
		width = maxi(width, String(r).length())
	walls.resize(width * height)
	var start := Vector2i(width / 2, height / 2)
	for y in height:
		var row: String = String(rows[y])
		for x in width:
			var ch: String = row[x] if x < row.length() else "#"
			if ch == "#":
				walls[y * width + x] = 1
			elif ch == "G":
				spawn_gates.append(Vector2i(x, y))
			elif ch == "P":
				start = Vector2i(x, y)
	p_x = (start.x << 16) + SimFixed.HALF
	p_y = (start.y << 16) + SimFixed.HALF


func is_wall_tile(tx: int, ty: int) -> bool:
	if tx < 0 or ty < 0 or tx >= width or ty >= height:
		return true
	return walls[ty * width + tx] != 0


func _rebuild_flow() -> void:
	flow.rebuild(walls, width, height,
			SimFixed.to_int_floor(p_x), SimFixed.to_int_floor(p_y))


## Line of sight between two Q16.16 points: integer DDA-style sampling
## every 1/8 tile; blocked by any wall tile the segment enters.
func has_los(x0: int, y0: int, x1: int, y1: int) -> bool:
	var dx: int = x1 - x0
	var dy: int = y1 - y0
	var steps: int = maxi(1, SimFixed.length_q(dx, dy) >> 13)  # per 1/8 tile
	for i in range(1, steps):
		var x: int = x0 + dx * i / steps
		var y: int = y0 + dy * i / steps
		if is_wall_tile(SimFixed.to_int_floor(x), SimFixed.to_int_floor(y)):
			return false
	return true


func spawn_zombie_at(tile_x: int, tile_y: int) -> int:
	var id: int = next_id
	next_id += 1
	zombies.append({
		"id": id,
		"x": (tile_x << 16) + SimFixed.HALF,
		"y": (tile_y << 16) + SimFixed.HALF,
		"hp": int(cfg.get("zombie_hp", 40)),
		"attack_cd": 0,
		"flash": 0,
		"dead": false,
	})
	events.append({"type": "spawn", "id": id})
	return id


func _spawn_zombie() -> void:
	if spawn_gates.is_empty():
		return
	# Spec 3.1: spawn at least 8 tiles from the player when possible.
	var best: Vector2i = spawn_gates[0]
	var best_d2: int = -1
	for i in 4:
		var g: Vector2i = spawn_gates[rng_wave.next_range(spawn_gates.size())]
		var d2: int = SimFixed.dist2_tiles_q16(
				(g.x << 16) - p_x, (g.y << 16) - p_y)
		if d2 > best_d2:
			best_d2 = d2
			best = g
		if d2 >= (64 << 16):
			break
	spawn_zombie_at(best.x, best.y)


func alive_zombies() -> int:
	var n: int = 0
	for z in zombies:
		if not z["dead"]:
			n += 1
	return n


func step(inputs: Array) -> void:
	events.clear()
	tick += 1
	var input: SimInput = inputs[0] if inputs.size() > 0 else SimInput.new()
	if p_alive:
		_step_player(input)
	_step_bullets()
	_step_zombies()
	# Playtest spawner (wave director is M2).
	var interval: int = int(cfg.get("spawn_interval_ticks", 0))
	if interval > 0 and p_alive and tick % interval == 0:
		if alive_zombies() < int(cfg.get("spawn_max_alive", 0)):
			_spawn_zombie()
	if tick % 10 == 0:
		_rebuild_flow()
	# Prune dead entities, preserving id order.
	zombies = zombies.filter(func(z: Dictionary) -> bool: return not z["dead"])
	bullets = bullets.filter(func(b: Dictionary) -> bool: return not b["dead"])
	state_hash = _compute_hash()


func _step_player(input: SimInput) -> void:
	var pressed: int = input.buttons & ~p_prev_buttons
	p_prev_buttons = input.buttons
	# Dash (rising edge): 3 tiles in 6 ticks, invulnerable (spec 7.1).
	if (pressed & SimInput.BTN_DASH) != 0 and p_dash_cd <= 0:
		p_dash_ticks = DASH_TICKS
		p_dash_cd = DASH_COOLDOWN
		p_dash_aim = input.move_aim if input.move_mag > 0 else p_aim
		events.append({"type": "dash"})
	if p_dash_cd > 0:
		p_dash_cd -= 1
	# Movement.
	p_moving = input.move_mag > 0 or p_dash_ticks > 0
	if p_dash_ticks > 0:
		p_dash_ticks -= 1
		var d: Array[int] = SimTrig.dir_q(p_dash_aim)
		var step_q: int = DASH_TILES_Q / DASH_TICKS
		_move_circle(d[0] * step_q >> 16, d[1] * step_q >> 16, true)
	elif input.move_mag > 0:
		var d: Array[int] = SimTrig.dir_q(input.move_aim)
		var speed_q: int = int(cfg.get("player_speed_q", 4 << 16))
		var dist_q: int = speed_q * input.move_mag / 15 / TICK_RATE
		_move_circle(d[0] * dist_q >> 16, d[1] * dist_q >> 16, true)
	# Aim: manual drag overrides auto-aim while held (spec 4.1/4.3).
	var manual: bool = input.has(SimInput.BTN_MANUAL_AIM)
	if manual:
		p_aim = input.aim
		p_target_id = -1
	elif input.has(SimInput.BTN_AUTO_AIM):
		var target: Dictionary = _pick_target()
		if not target.is_empty():
			p_aim = SimTrig.aim_from_vector(
					int(target["x"]) - p_x, int(target["y"]) - p_y)
	elif input.move_mag > 0:
		p_aim = input.move_aim
	p_body_dir = SimTrig.body_dir_hysteresis(p_body_dir, p_aim)
	# Fire (spec 4.3 matrix).
	if p_fire_cd > 0:
		p_fire_cd -= 1
	var want_fire: bool = false
	if input.has(SimInput.BTN_AUTO_FIRE) and input.has(SimInput.BTN_AUTO_AIM) \
			and not manual:
		want_fire = p_target_id != -1
	elif input.has(SimInput.BTN_AUTO_FIRE):
		want_fire = true
	else:
		want_fire = input.has(SimInput.BTN_FIRE)
	if want_fire and p_fire_cd <= 0:
		_fire_bullet()
		p_fire_cd = int(cfg.get("gun_fire_ticks", 10))


## Auto-aim target selection (spec 4.4): in range, line of sight, lowest
## score; keep the current target until it dies / leaves / is blocked.
func _pick_target() -> Dictionary:
	var range_q: int = int(cfg.get("gun_range_q", 9 << 16))
	var range2: int = SimFixed.dist2_tiles_q16(range_q, 0)
	if p_target_id != -1:
		for z in zombies:
			if int(z["id"]) == p_target_id and not z["dead"]:
				var d2: int = SimFixed.dist2_tiles_q16(
						int(z["x"]) - p_x, int(z["y"]) - p_y)
				if d2 <= range2 and has_los(p_x, p_y, int(z["x"]), int(z["y"])):
					return z
				break
		p_target_id = -1
	var best: Dictionary = {}
	var best_score: int = 0
	for z in zombies:  # id order: ties keep the smaller id
		if z["dead"]:
			continue
		var d2: int = SimFixed.dist2_tiles_q16(
				int(z["x"]) - p_x, int(z["y"]) - p_y)
		if d2 > range2:
			continue
		if not has_los(p_x, p_y, int(z["x"]), int(z["y"])):
			continue
		var score: int = d2
		# Attacking bonus: zombie within melee reach of the player.
		var reach_q: int = int(cfg.get("player_radius_q", 0)) \
				+ int(cfg.get("zombie_radius_q", 0)) + (1 << 14)
		if d2 <= SimFixed.dist2_tiles_q16(reach_q, 0):
			score -= 2 << 16
		if best.is_empty() or score < best_score:
			best = z
			best_score = score
	p_target_id = int(best["id"]) if not best.is_empty() else -1
	return best


func _fire_bullet() -> void:
	var spread: int = int(cfg.get("gun_spread_aim", 0))
	var aim: int = p_aim
	if spread > 0:
		aim = SimTrig.wrap_aim(aim + rng_crit.next_int(-spread / 2, spread / 2))
	var d: Array[int] = SimTrig.dir_q(aim)
	var speed_q: int = int(cfg.get("gun_bullet_speed_q", 18 << 16))
	var range_q: int = int(cfg.get("gun_range_q", 9 << 16))
	var id: int = next_id
	next_id += 1
	bullets.append({
		"id": id,
		"x": p_x + (d[0] * (3 << 14) >> 16),
		"y": p_y + (d[1] * (3 << 14) >> 16),
		"vx": d[0] * (speed_q / TICK_RATE) >> 16,
		"vy": d[1] * (speed_q / TICK_RATE) >> 16,
		"life": range_q * TICK_RATE / speed_q,
		"dead": false,
	})
	shots += 1
	events.append({"type": "shot", "aim": aim, "x": p_x, "y": p_y})


func _step_bullets() -> void:
	var zr: int = int(cfg.get("zombie_radius_q", 0))
	for b in bullets:
		if b["dead"]:
			continue
		b["life"] = int(b["life"]) - 1
		if int(b["life"]) <= 0:
			b["dead"] = true
			continue
		# Sub-step so fast bullets cannot tunnel through zombies/walls.
		for s in 3:
			b["x"] = int(b["x"]) + int(b["vx"]) / 3
			b["y"] = int(b["y"]) + int(b["vy"]) / 3
			if is_wall_tile(SimFixed.to_int_floor(int(b["x"])),
					SimFixed.to_int_floor(int(b["y"]))):
				b["dead"] = true
				events.append({"type": "wall_hit", "x": b["x"], "y": b["y"]})
				break
			var hit_done := false
			for z in zombies:
				if z["dead"]:
					continue
				var dx: int = int(z["x"]) - int(b["x"])
				var dy: int = int(z["y"]) - int(b["y"])
				if SimFixed.dist2_tiles_q16(dx, dy) \
						<= SimFixed.dist2_tiles_q16(zr + (1 << 13), 0):
					_damage_zombie(z)
					b["dead"] = true
					hit_done = true
					break
			if hit_done:
				break


func _damage_zombie(z: Dictionary) -> void:
	hits += 1
	# Spec 7.2: floor after each fixed-point step.
	var dmg: int = int(cfg.get("gun_dmg", 7)) \
			* int(cfg.get("weapon_dmg_mult_pm", 10000)) / 10000
	var crit: bool = rng_crit.chance(CRIT_CHANCE_PM)
	if crit:
		dmg = dmg * CRIT_MULT_PM / 10000
	dmg = maxi(1, dmg)
	z["hp"] = int(z["hp"]) - dmg
	z["flash"] = 2
	events.append({"type": "hit", "id": z["id"], "dmg": dmg, "crit": crit,
			"x": z["x"], "y": z["y"]})
	if int(z["hp"]) <= 0 and not z["dead"]:
		z["dead"] = true
		kills += 1
		diamond += int(cfg.get("zombie_diamond", 2))
		if p_target_id == int(z["id"]):
			p_target_id = -1
		events.append({"type": "kill", "id": z["id"], "x": z["x"], "y": z["y"]})


func _step_zombies() -> void:
	var speed_q: int = int(cfg.get("zombie_speed_q", 2 << 16))
	var step_q: int = speed_q / TICK_RATE
	var reach_q: int = int(cfg.get("player_radius_q", 0)) \
			+ int(cfg.get("zombie_radius_q", 0)) + (1 << 13)
	for z in zombies:
		if z["dead"]:
			continue
		if int(z["flash"]) > 0:
			z["flash"] = int(z["flash"]) - 1
		if int(z["attack_cd"]) > 0:
			z["attack_cd"] = int(z["attack_cd"]) - 1
		if not p_alive:
			continue
		var dx: int = p_x - int(z["x"])
		var dy: int = p_y - int(z["y"])
		var dist_q: int = SimFixed.length_q(dx, dy)
		if dist_q <= reach_q:
			if int(z["attack_cd"]) <= 0:
				z["attack_cd"] = int(cfg.get("zombie_attack_ticks", 30))
				_damage_player(int(cfg.get("zombie_damage", 8)))
			continue
		# Chase: straight line with LOS, else follow the flow field.
		var aim: int
		if has_los(int(z["x"]), int(z["y"]), p_x, p_y):
			aim = SimTrig.aim_from_vector(dx, dy)
		else:
			aim = flow.direction_aim(SimFixed.to_int_floor(int(z["x"])),
					SimFixed.to_int_floor(int(z["y"])))
			if aim < 0:
				aim = SimTrig.aim_from_vector(dx, dy)
		var d: Array[int] = SimTrig.dir_q(aim)
		var old_x: int = int(z["x"])
		var old_y: int = int(z["y"])
		z["x"] = old_x + (d[0] * step_q >> 16)
		if _circle_hits_wall(int(z["x"]), old_y, int(cfg.get("zombie_radius_q", 0))):
			z["x"] = old_x
		z["y"] = old_y + (d[1] * step_q >> 16)
		if _circle_hits_wall(int(z["x"]), int(z["y"]),
				int(cfg.get("zombie_radius_q", 0))):
			z["y"] = old_y
	_separate_zombies()


## Light separation so zombies do not stack into one sprite (spec 10.2).
func _separate_zombies() -> void:
	var min_d: int = int(cfg.get("zombie_radius_q", 0)) * 2
	for i in zombies.size():
		var a: Dictionary = zombies[i]
		if a["dead"]:
			continue
		for j in range(i + 1, zombies.size()):
			var b: Dictionary = zombies[j]
			if b["dead"]:
				continue
			var dx: int = int(b["x"]) - int(a["x"])
			var dy: int = int(b["y"]) - int(a["y"])
			if absi(dx) >= min_d or absi(dy) >= min_d:
				continue
			var dist_q: int = SimFixed.length_q(dx, dy)
			if dist_q == 0:
				b["x"] = int(b["x"]) + (1 << 12)
				continue
			if dist_q < min_d:
				var push: int = (min_d - dist_q) / 2
				var px: int = dx * push / dist_q
				var py: int = dy * push / dist_q
				if not _circle_hits_wall(int(a["x"]) - px, int(a["y"]) - py,
						int(cfg.get("zombie_radius_q", 0))):
					a["x"] = int(a["x"]) - px
					a["y"] = int(a["y"]) - py
				if not _circle_hits_wall(int(b["x"]) + px, int(b["y"]) + py,
						int(cfg.get("zombie_radius_q", 0))):
					b["x"] = int(b["x"]) + px
					b["y"] = int(b["y"]) + py


func _damage_player(dmg: int) -> void:
	if not p_alive or p_dash_ticks > 0:
		return
	p_hp -= dmg
	damage_taken += dmg
	events.append({"type": "player_hurt", "dmg": dmg, "hp": p_hp})
	if p_hp <= 0:
		p_hp = 0
		p_alive = false
		events.append({"type": "player_dead"})


func _circle_hits_wall(x: int, y: int, radius_q: int) -> bool:
	var min_tx: int = SimFixed.to_int_floor(x - radius_q)
	var max_tx: int = SimFixed.to_int_floor(x + radius_q)
	var min_ty: int = SimFixed.to_int_floor(y - radius_q)
	var max_ty: int = SimFixed.to_int_floor(y + radius_q)
	for ty in range(min_ty, max_ty + 1):
		for tx in range(min_tx, max_tx + 1):
			if not is_wall_tile(tx, ty):
				continue
			var near_x: int = clampi(x, tx << 16, (tx + 1) << 16)
			var near_y: int = clampi(y, ty << 16, (ty + 1) << 16)
			if SimFixed.dist2_tiles_q16(x - near_x, y - near_y) \
					< SimFixed.dist2_tiles_q16(radius_q, 0):
				return true
	return false


func _move_circle(dx: int, dy: int, is_player: bool) -> void:
	var radius_q: int = int(cfg.get("player_radius_q", 0))
	if not _circle_hits_wall(p_x + dx, p_y, radius_q):
		p_x += dx
	if not _circle_hits_wall(p_x, p_y + dy, radius_q):
		p_y += dy


func _compute_hash() -> int:
	var h := SimHash.new()
	h.feed_int(tick)
	h.feed_int(p_x)
	h.feed_int(p_y)
	h.feed_int(p_hp)
	h.feed_int(p_aim)
	h.feed_int(1 if p_alive else 0)
	h.feed_int(diamond)
	h.feed_int(kills)
	for z in zombies:
		h.feed_int(int(z["id"]))
		h.feed_int(int(z["x"]))
		h.feed_int(int(z["y"]))
		h.feed_int(int(z["hp"]))
	for b in bullets:
		h.feed_int(int(b["id"]))
		h.feed_int(int(b["x"]))
		h.feed_int(int(b["y"]))
	h.feed_int(rng_wave.state)
	h.feed_int(rng_drop.state)
	h.feed_int(rng_crit.state)
	h.feed_int(rng_shop.state)
	return h.value()
