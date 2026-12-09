class_name SimData
extends RefCounted
## Loads balance JSON (spec 17) and converts decimals to Q16.16 / ticks
## once, at load time. The sim itself only ever sees integers.


static func _read_json(path: String) -> Dictionary:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("SimData: cannot open " + path)
		return {}
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	return parsed if parsed is Dictionary else {}


static func _q(v: Variant) -> int:
	# JSON numbers arrive as int/float; convert once here (load time only).
	if v is int:
		return v << 16
	return int(round(float(v) * 65536.0))


static func _permyriad(v: Variant) -> int:
	return int(round(float(v) * 10000.0))


## Build the integer config SimWorld consumes. Defaults: Xạ Thủ (c03),
## starter pistol g101, zombie z01, map m01 (M1 scope).
static func load_config(seed_value: int) -> Dictionary:
	var weapons: Dictionary = _read_json("res://data/weapons.json")
	var classes: Dictionary = _read_json("res://data/classes.json")
	var enemies: Dictionary = _read_json("res://data/enemies.json")
	var map_data: Dictionary = _read_json("res://data/maps/m01.json")
	var gun: Dictionary = weapons.get("weapons", [{}])[0]
	var cls: Dictionary = classes.get("classes", [{}])[0]
	var zed: Dictionary = enemies.get("enemies", [{}])[0]
	var fire_rate: float = float(gun.get("fire_rate", 3.0))
	var attacks: float = float(zed.get("attacks_per_sec", 1.0))
	return {
		"seed": seed_value,
		"grid": map_data.get("grid", []),
		"player_hp": int(cls.get("hp", 90)),
		"player_speed_q": _q(cls.get("move_speed_tiles", 4.5)),
		"player_radius_q": _q(0.35),
		"weapon_dmg_mult_pm": _permyriad(cls.get("weapon_dmg_mult", 1.0)),
		"gun_dmg": int(gun.get("dmg", 7)),
		"gun_fire_ticks": maxi(1, int(round(30.0 / fire_rate))),
		"gun_range_q": _q(gun.get("range_tiles", 9)),
		"gun_bullet_speed_q": _q(gun.get("bullet_speed_tiles", 18)),
		"gun_spread_aim": int(round(float(gun.get("spread_deg", 0)) * 4096.0 / 360.0)),
		"zombie_hp": int(zed.get("hp", 40)),
		"zombie_speed_q": _q(zed.get("move_speed_tiles", 2.0)),
		"zombie_damage": int(zed.get("damage", 8)),
		"zombie_attack_ticks": maxi(1, int(round(30.0 / attacks))),
		"zombie_radius_q": _q(zed.get("radius_tiles", 0.35)),
		"zombie_diamond": int(zed.get("diamond", 2)),
		# Playtest spawner (M1 only; the wave director is M2).
		"spawn_interval_ticks": 75,
		"spawn_max_alive": 12,
		"spawn_initial": 4,
	}
