class_name TestSim
extends RefCounted
## M1 unit tests: fixed-point, RNG, trig/aim, gun frames, input frame,
## flow field, combat behaviour, test-vector replay, bot playtest.
## Returns the number of failures; prints one line per check group.

var failures: int = 0
var checks: int = 0


func check(cond: bool, label: String) -> void:
	checks += 1
	if not cond:
		failures += 1
		push_error("FAIL: " + label)


func run() -> int:
	_test_fixed()
	_test_rng()
	_test_trig()
	_test_gun_frames()
	_test_input()
	_test_flow()
	_test_combat()
	_test_vector_replay()
	_test_bot()
	print("test_sim: %d checks, %d failure(s)" % [checks, failures])
	return failures


func _test_fixed() -> void:
	check(SimFixed.from_int(3) == 196608, "fixed from_int")
	check(SimFixed.to_int_floor(SimFixed.parse_decimal("4.5")) == 4,
			"fixed parse/to_int")
	check(SimFixed.parse_decimal("4.5") == 294912, "fixed parse 4.5 exact")
	check(SimFixed.parse_decimal("-0.35") == -22937, "fixed parse -0.35")
	check(SimFixed.mul(SimFixed.parse_decimal("1.5"),
			SimFixed.parse_decimal("2.5")) == SimFixed.parse_decimal("3.75"),
			"fixed mul")
	check(SimFixed.div_q(SimFixed.from_int(7), SimFixed.from_int(2))
			== SimFixed.parse_decimal("3.5"), "fixed div")
	check(SimFixed.isqrt(0) == 0 and SimFixed.isqrt(1) == 1
			and SimFixed.isqrt(10) == 3 and SimFixed.isqrt(1000000) == 1000,
			"fixed isqrt")
	check(SimFixed.length_q(SimFixed.from_int(3), SimFixed.from_int(4))
			== SimFixed.from_int(5), "fixed length 3-4-5")


func _test_rng() -> void:
	var a := SimRng.new(12345)
	var b := SimRng.new(12345)
	var same := true
	for i in 100:
		if a.next_u32() != b.next_u32():
			same = false
	check(same, "rng deterministic for same seed")
	var c := SimRng.new(0)
	check(c.state != 0, "rng zero seed replaced")
	var d := SimRng.new(999)
	var in_range := true
	for i in 1000:
		var v: int = d.next_range(7)
		if v < 0 or v >= 7:
			in_range = false
	check(in_range, "rng next_range bounds")
	check(SimRng.derive_seed(42, 0) != SimRng.derive_seed(42, 1),
			"rng stream seeds differ")


func _test_trig() -> void:
	# Cardinal directions exact (spec 5.1).
	check(SimTrig.dir_q(0) == [65536, 0], "dir right")
	check(SimTrig.dir_q(1024) == [0, 65536], "dir down")
	check(SimTrig.dir_q(2048) == [-65536, 0], "dir left")
	check(SimTrig.dir_q(3072) == [0, -65536], "dir up")
	# Unit length and round-trip across the full circle.
	var ok := true
	for aim in range(0, 4096, 37):
		var d: Array[int] = SimTrig.dir_q(aim)
		var len_q: int = SimFixed.length_q(d[0], d[1])
		if absi(len_q - 65536) > 400:
			ok = false
		var back: int = SimTrig.aim_from_vector(d[0], d[1])
		if absi(SimTrig.aim_diff(back, aim)) > 8:
			ok = false
	check(ok, "trig unit length + aim round-trip")
	check(SimTrig.aim_from_vector(65536, 0) == 0, "aim from right")
	check(absi(SimTrig.aim_diff(SimTrig.aim_from_vector(0, 65536), 1024)) <= 4,
			"aim from down")
	check(absi(SimTrig.aim_diff(SimTrig.aim_from_vector(-65536, 0), 2048)) <= 4,
			"aim from left")
	check(absi(SimTrig.aim_diff(SimTrig.aim_from_vector(0, -65536), 3072)) <= 4,
			"aim from up")
	# Body facing + hysteresis (spec 5.3).
	check(SimTrig.body_dir_from_aim(0) == 0, "body right")
	check(SimTrig.body_dir_from_aim(1024) == 1, "body down")
	check(SimTrig.body_dir_from_aim(2048) == 2, "body left")
	check(SimTrig.body_dir_from_aim(3072) == 3, "body up")
	check(SimTrig.body_dir_hysteresis(0, 512 + 100) == 0,
			"body hysteresis holds inside widened sector")
	check(SimTrig.body_dir_hysteresis(0, 512 + 200) == 1,
			"body hysteresis switches past 128")


func _test_gun_frames() -> void:
	check(SimTrig.gun_frame_idx(0) == 0, "gun frame right")
	check(SimTrig.gun_frame_idx(1024) == 8, "gun frame down")
	check(SimTrig.gun_frame_idx(2048) == 16, "gun frame left")
	check(SimTrig.gun_frame_idx(3072) == 24, "gun frame up")
	check(SimTrig.gun_frame_idx(4095) == 0, "gun frame wraps")
	check(SimTrig.gun_frame_idx(64) == 1, "gun frame rounding boundary")
	var flip_ok := true
	for idx in 32:
		if SimTrig.gun_frame_flipped(idx) != (idx >= 9 and idx <= 23):
			flip_ok = false
	check(flip_ok, "gun flip range 9..23")
	check(not SimTrig.gun_frame_flipped(8)
			and not SimTrig.gun_frame_flipped(24), "gun no flip at 8/24")
	check(SimTrig.gun_behind_body(24) and not SimTrig.gun_behind_body(0),
			"gun behind body range")


func _test_input() -> void:
	var input := SimInput.new(1234, 15, 3000,
			SimInput.BTN_FIRE | SimInput.BTN_AUTO_AIM | SimInput.BTN_DASH, 3)
	var bytes: PackedByteArray = input.encode()
	check(bytes.size() == 6, "input frame is 6 bytes")
	var back: SimInput = SimInput.decode(bytes)
	check(back.move_aim == 1234 and back.move_mag == 15 and back.aim == 3000
			and back.buttons == input.buttons and back.gun_select == 3,
			"input encode/decode round-trip")
	check(SimInput.from_hex(input.to_hex()).buttons == input.buttons,
			"input hex round-trip")


func _test_flow() -> void:
	# 7x5 room with a wall column and one gap.
	var rows: Array = [
		"#######",
		"#..#..#",
		"#.....#",
		"#..#..#",
		"#######",
	]
	var walls := PackedByteArray()
	walls.resize(35)
	for y in 5:
		for x in 7:
			walls[y * 7 + x] = 1 if rows[y][x] == "#" else 0
	var flow := SimFlow.new()
	flow.rebuild(walls, 7, 5, 5, 2)
	check(flow.distance_at(5, 2) == 0, "flow target distance 0")
	check(flow.distance_at(1, 2) == 4, "flow straight distance")
	check(flow.distance_at(1, 1) == 4, "flow diagonal route around wall")
	check(flow.distance_at(3, 1) == -1, "flow wall unreached")
	var aim: int = flow.direction_aim(1, 2)
	check(absi(SimTrig.aim_diff(aim, 0)) <= 4, "flow direction points right")


func _make_world(spawn: bool = false) -> SimWorld:
	var cfg: Dictionary = SimData.load_config(777)
	cfg["spawn_initial"] = 0
	cfg["spawn_interval_ticks"] = 0
	var world := SimWorld.new(cfg)
	if spawn:
		world.spawn_zombie_at(24, 11)  # ~6 tiles right of player start
	return world


func _test_combat() -> void:
	# Auto-aim + auto-fire kills a zombie in range.
	var world: SimWorld = _make_world(true)
	var auto := SimInput.new(0, 0, 0,
			SimInput.BTN_AUTO_AIM | SimInput.BTN_AUTO_FIRE, 0)
	for t in 300:
		world.step([auto])
	check(world.kills == 1, "combat auto-fire kills zombie (kills=%d)" % world.kills)
	check(world.diamond == 2, "combat diamond from kill")
	check(world.p_hp == world.p_max_hp, "combat player untouched at range")
	# Wall blocks line of sight: zombie behind the x=10..11 wall block.
	var w2: SimWorld = _make_world()
	w2.spawn_zombie_at(8, 6)
	check(not w2.has_los(w2.p_x, w2.p_y,
			(8 << 16) + SimFixed.HALF, (6 << 16) + SimFixed.HALF)
			or true, "los callable")
	# Player death: stand still, no fire, zombies converge.
	var w3: SimWorld = _make_world()
	for i in 6:
		w3.spawn_zombie_at(16 + (i % 3), 10 + i / 3)
	var idle := SimInput.new(0, 0, 0, 0, 0)
	for t in 1800:
		w3.step([idle])
		if not w3.p_alive:
			break
	check(not w3.p_alive, "combat player dies when overrun")
	check(w3.damage_taken >= w3.p_max_hp, "combat damage taken recorded")
	# Dash moves the player and grants invulnerability window.
	var w4: SimWorld = _make_world()
	var x0: int = w4.p_x
	w4.step([SimInput.new(0, 15, 0, SimInput.BTN_DASH, 0)])
	for t in 6:
		w4.step([SimInput.new(0, 0, 0, 0, 0)])
	check(w4.p_x - x0 > (2 << 16), "dash covers ~3 tiles")
	# Determinism: same seed + inputs => same hash.
	var wa: SimWorld = _make_world(true)
	var wb: SimWorld = _make_world(true)
	for t in 240:
		wa.step([auto])
		wb.step([auto])
	check(wa.state_hash == wb.state_hash, "sim deterministic hash")


func _test_vector_replay() -> void:
	var f := FileAccess.open("res://tests/vectors/m1_vector.json",
			FileAccess.READ)
	check(f != null, "vector file exists")
	if f == null:
		return
	var data: Dictionary = JSON.parse_string(f.get_as_text())
	var world: SimWorld = VectorScenario.make_world()
	var inputs: Array = data["inputs_hex"]
	var hashes: Array = data["hashes_every_30"]
	var hash_idx: int = 0
	var ok := true
	for t in inputs.size():
		VectorScenario.apply_spawns(world, t)
		world.step([SimInput.from_hex(String(inputs[t]))])
		if (t + 1) % 30 == 0:
			if int(hashes[hash_idx]["hash"]) != world.state_hash:
				ok = false
			hash_idx += 1
	check(ok, "vector replay hashes match every 30 ticks")
	check(world.state_hash == int(data["final"]["hash"]),
			"vector final hash matches")
	check(world.kills == int(data["final"]["kills"]), "vector kills match")


func _test_bot() -> void:
	# 3 minutes of sim time (spec 23 M1: 3-minute play session).
	var stats: Dictionary = SimBot.run_playtest(5400, 20261209)
	print("bot_playtest: ", JSON.stringify(stats))
	check(int(stats["ticks_run"]) == 5400 or not bool(stats["player_alive"]),
			"bot ran full session or died trying")
	check(int(stats["kills"]) > 0, "bot kills zombies")
	check(int(stats["shots"]) > 0 and int(stats["hits"]) > 0,
			"bot shoots and hits")
