class_name VectorScenario
extends RefCounted
## Shared deterministic scenario for the M1 test vector: fixed seed,
## scripted inputs, fixed zombie spawns. Used by tools/vectors/
## gen_vectors.gd to record hashes and by the tests to replay them.

const SEED: int = 20261209
const TICKS: int = 900


static func make_world() -> SimWorld:
	var cfg: Dictionary = SimData.load_config(SEED)
	cfg["spawn_initial"] = 0
	cfg["spawn_interval_ticks"] = 0
	return SimWorld.new(cfg)


static func scripted_input(t: int) -> SimInput:
	# Patrol a square, auto-aim + auto-fire on, dash every 5 s,
	# manual aim sweep for one second in the middle.
	var phase: int = (t / 75) % 4
	var move_aim: int = phase * 1024
	var buttons: int = SimInput.BTN_AUTO_AIM | SimInput.BTN_AUTO_FIRE
	if t % 150 == 0 and t > 0:
		buttons |= SimInput.BTN_DASH
	var aim: int = 0
	if t >= 450 and t < 480:
		buttons = SimInput.BTN_MANUAL_AIM | SimInput.BTN_FIRE
		aim = (t - 450) * 128
	return SimInput.new(move_aim, 15, aim, buttons, 0)


static func apply_spawns(world: SimWorld, t: int) -> void:
	if t == 0:
		world.spawn_zombie_at(4, 4)
		world.spawn_zombie_at(31, 4)
		world.spawn_zombie_at(4, 18)
		world.spawn_zombie_at(31, 18)
	elif t == 300:
		world.spawn_zombie_at(17, 2)
		world.spawn_zombie_at(17, 20)
	elif t == 600:
		world.spawn_zombie_at(2, 11)
		world.spawn_zombie_at(33, 11)
