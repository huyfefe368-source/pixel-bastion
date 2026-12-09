class_name SimBot
extends RefCounted
## Headless playtest bot (spec 7.7 idea, M1 scale): kites away from the
## nearest zombie with auto-aim/auto-fire on, dashes when crowded.
## Pure integer decisions from sim state, so runs are reproducible.


static func decide(world: SimWorld) -> SimInput:
	var buttons: int = SimInput.BTN_AUTO_AIM | SimInput.BTN_AUTO_FIRE
	var nearest: Dictionary = {}
	var best_d2: int = 0
	var cx: int = 0
	var cy: int = 0
	var crowd: int = 0
	for z in world.zombies:
		if z["dead"]:
			continue
		var dx: int = int(z["x"]) - world.p_x
		var dy: int = int(z["y"]) - world.p_y
		var d2: int = SimFixed.dist2_tiles_q16(dx, dy)
		if nearest.is_empty() or d2 < best_d2:
			nearest = z
			best_d2 = d2
		if d2 < (16 << 16):  # within 4 tiles
			crowd += 1
			cx += dx
			cy += dy
	if nearest.is_empty():
		return SimInput.new(0, 0, 0, buttons, 0)
	# Run away from the crowd centroid, biased toward map center so the
	# bot does not pin itself in a corner.
	var away_x: int = -cx
	var away_y: int = -cy
	if crowd == 0:
		away_x = world.p_x - int(nearest["x"])
		away_y = world.p_y - int(nearest["y"])
	var center_x: int = (world.width << 15) - world.p_x
	var center_y: int = (world.height << 15) - world.p_y
	var move_aim: int = SimTrig.aim_from_vector(
			away_x * 2 + center_x, away_y * 2 + center_y)
	var mag: int = 15 if best_d2 < (36 << 16) else 8  # full speed < 6 tiles
	if crowd >= 3 and world.p_dash_cd <= 0:
		buttons |= SimInput.BTN_DASH
	return SimInput.new(move_aim, mag, 0, buttons, 0)


## Run the bot for `ticks` sim ticks; returns a stats dictionary.
static func run_playtest(ticks: int, seed_value: int) -> Dictionary:
	var cfg: Dictionary = SimData.load_config(seed_value)
	var world := SimWorld.new(cfg)
	var peak_alive: int = 0
	for t in ticks:
		world.step([decide(world)])
		peak_alive = maxi(peak_alive, world.alive_zombies())
		if not world.p_alive:
			break
	return {
		"ticks_run": world.tick,
		"kills": world.kills,
		"shots": world.shots,
		"hits": world.hits,
		"damage_taken": world.damage_taken,
		"player_hp": world.p_hp,
		"player_alive": world.p_alive,
		"diamond": world.diamond,
		"peak_alive_zombies": peak_alive,
		"final_hash": world.state_hash,
	}
