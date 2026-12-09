class_name SimTrig
extends RefCounted
## Aim convention (spec 5.1): aim is an int 0..4095, 0 = right,
## 1024 = down, 2048 = left, 3072 = up, increasing clockwise on screen
## (+X right, +Y down). Direction vectors come from integer CORDIC, so the
## sim never touches float atan2/cos (spec 5.1 allows table/CORDIC).
## Results match a Q16.16 sin/cos table to within a few units, which the
## unit tests pin down; the same algorithm ports 1:1 to TypeScript (M8).

const AIM_FULL: int = 4096
const AIM_QUARTER: int = 1024
# atan(2^-i) expressed in aim units (4096 = 360 deg), i = 0..15.
const CORDIC_ATAN: Array[int] = [
	512, 302, 160, 81, 41, 20, 10, 5, 3, 1, 1, 0, 0, 0, 0, 0,
]
# CORDIC gain compensation 1/K ~= 0.6072529350088814 in Q16.16.
const CORDIC_GAIN_Q: int = 39797


static func wrap_aim(aim: int) -> int:
	return aim & 4095


## Smallest signed difference a-b in aim units, in [-2048, 2048).
static func aim_diff(a: int, b: int) -> int:
	var d: int = (a - b) & 4095
	if d >= 2048:
		d -= 4096
	return d


## Unit direction for an aim angle as Q16.16 [x, y].
static func dir_q(aim: int) -> Array[int]:
	var a: int = wrap_aim(aim)
	var quadrant: int = a >> 10
	var rem: int = a & 1023
	if rem == 0:
		match quadrant:
			0:
				return [65536, 0]
			1:
				return [0, 65536]
			2:
				return [-65536, 0]
			_:
				return [0, -65536]
	# CORDIC rotation for the in-quadrant angle.
	var x: int = CORDIC_GAIN_Q
	var y: int = 0
	var z: int = rem
	for i in 16:
		var x_new: int
		if z >= 0:
			x_new = x - (y >> i)
			y = y + (x >> i)
			z -= CORDIC_ATAN[i]
		else:
			x_new = x + (y >> i)
			y = y - (x >> i)
			z += CORDIC_ATAN[i]
		x = x_new
	match quadrant:
		0:
			return [x, y]
		1:
			return [-y, x]
		2:
			return [-x, -y]
		_:
			return [y, -x]


## Aim angle for a Q16.16 vector (integer CORDIC vectoring mode).
static func aim_from_vector(dx: int, dy: int) -> int:
	if dx == 0 and dy == 0:
		return 0
	var x: int = dx
	var y: int = dy
	var base: int = 0
	# Fold into the right half-plane, tracking the quadrant offset.
	if x < 0:
		if y >= 0:
			base = 2048
			x = -x
			y = -y
		else:
			base = 2048
			x = -x
			y = -y
	# Now angle is in [-1024, 1024]; vectoring drives y to 0.
	var z: int = 0
	for i in 16:
		var x_new: int
		if y > 0:
			x_new = x + (y >> i)
			y = y - (x >> i)
			z += CORDIC_ATAN[i]
		else:
			x_new = x - (y >> i)
			y = y + (x >> i)
			z -= CORDIC_ATAN[i]
		x = x_new
	return wrap_aim(base + z)


## Gun sprite frame index for an aim angle (spec 5.2):
## idx = ((aim + 64) >> 7) & 31; 0 = right, 8 = down, 16 = left, 24 = up.
static func gun_frame_idx(aim: int) -> int:
	return ((wrap_aim(aim) + 64) >> 7) & 31


## Frames 9..23 are built from a vertically flipped sprite (spec 5.2) so
## the barrel does not appear upside down when aiming left.
static func gun_frame_flipped(idx: int) -> bool:
	return idx >= 9 and idx <= 23


## Frames 20..28 draw behind the body (spec 5.2 default).
static func gun_behind_body(idx: int) -> bool:
	return idx >= 20 and idx <= 28


# Body facing (spec 5.3): 0 = right, 1 = down, 2 = left, 3 = up.
static func body_dir_from_aim(aim: int) -> int:
	var a: int = wrap_aim(aim)
	if a < 512 or a >= 3584:
		return 0
	if a < 1536:
		return 1
	if a < 2560:
		return 2
	return 3


## Facing with 128-unit hysteresis so the body does not flicker on a
## boundary (spec 5.3): only switch once aim is 128 past the boundary.
static func body_dir_hysteresis(current: int, aim: int) -> int:
	var candidate: int = body_dir_from_aim(aim)
	if candidate == current:
		return current
	# Center of the current sector; stay until aim leaves the widened sector.
	var center: int = current * 1024
	if absi(aim_diff(aim, center)) <= 512 + 128:
		return current
	return candidate
