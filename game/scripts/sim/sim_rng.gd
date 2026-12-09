class_name SimRng
extends RefCounted
## xorshift32 RNG (spec 6.4). State is a non-zero uint32 kept in a GDScript
## int and masked after every step, so results are identical everywhere.

var state: int


func _init(seed_value: int) -> void:
	state = seed_value & 0xFFFFFFFF
	if state == 0:
		state = 0x9E3779B9


func next_u32() -> int:
	var x: int = state
	x ^= (x << 13) & 0xFFFFFFFF
	x ^= x >> 17
	x ^= (x << 5) & 0xFFFFFFFF
	state = x & 0xFFFFFFFF
	return state


## Uniform integer in [0, n). n must be > 0.
func next_range(n: int) -> int:
	return next_u32() % n


## Uniform integer in [lo, hi] inclusive.
func next_int(lo: int, hi: int) -> int:
	return lo + next_range(hi - lo + 1)


## True with probability permyriad/10000 (spec uses permyriad bonuses).
func chance(permyriad: int) -> bool:
	return next_range(10000) < permyriad


## Derive an independent stream seed from the match seed (spec 6.4:
## rng_wave / rng_drop / rng_crit / rng_shop each get their own seed).
static func derive_seed(match_seed: int, stream_index: int) -> int:
	var r := SimRng.new((match_seed ^ (0x85EBCA6B * (stream_index + 1))) & 0xFFFFFFFF)
	# Warm up so nearby stream indices decorrelate immediately.
	for i in 4:
		r.next_u32()
	return r.state
