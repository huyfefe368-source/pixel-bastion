class_name SimFixed
extends RefCounted
## Q16.16 fixed-point helpers (spec 6.1/6.2). Integers only: no float,
## no Time, no physics anywhere in the sim. 1 tile = 65536 units.

const ONE: int = 65536
const HALF: int = 32768


static func from_int(v: int) -> int:
	return v << 16


static func to_int_floor(v: int) -> int:
	return v >> 16  # arithmetic shift: floors for negatives too


static func mul(a: int, b: int) -> int:
	return (a * b) >> 16


static func div_q(a: int, b: int) -> int:
	if b == 0:
		return 0
	return (a << 16) / b


static func clamp_q(v: int, lo: int, hi: int) -> int:
	return clampi(v, lo, hi)


static func abs_q(v: int) -> int:
	return -v if v < 0 else v


## Integer square root (floor) for non-negative values.
static func isqrt(v: int) -> int:
	if v <= 0:
		return 0
	var x: int = v
	var y: int = (x + 1) >> 1
	while y < x:
		x = y
		y = (x + v / x) >> 1
	return x


## Length of a Q16.16 vector, returned in Q16.16.
static func length_q(x: int, y: int) -> int:
	return isqrt(x * x + y * y)


## Squared distance in "tiles^2" Q16.16 (spec 4.4 score unit).
static func dist2_tiles_q16(dx: int, dy: int) -> int:
	return (dx * dx + dy * dy) >> 16


## Parse a decimal string like "4.5" / "-0.35" / "9" into Q16.16 without
## float, so data loading stays exact and identical on every platform.
static func parse_decimal(s: String) -> int:
	var neg := false
	var t := s.strip_edges()
	if t.begins_with("-"):
		neg = true
		t = t.substr(1)
	elif t.begins_with("+"):
		t = t.substr(1)
	var parts := t.split(".")
	var whole: int = int(parts[0]) if parts[0] != "" else 0
	var frac_q: int = 0
	if parts.size() > 1 and parts[1] != "":
		var digits: String = parts[1]
		var denom: int = 1
		for i in digits.length():
			denom *= 10
		frac_q = (int(digits) << 16) / denom
	var v: int = (whole << 16) + frac_q
	return -v if neg else v
