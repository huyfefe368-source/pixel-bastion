class_name SimInput
extends RefCounted
## Per-tick input frame (spec 6.3): 6 bytes little-endian so the server
## can replay a match from the input log (M8).
##   bytes 0-1: move  = aim12 | (magnitude4 << 12)
##   byte  2:   aim low 8 bits
##   byte  3:   aim high 4 bits | (gun_select4 << 4)
##   bytes 4-5: buttons bitmask
## Buttons are levels; one-shot actions trigger on the rising edge in sim.

const BTN_FIRE: int = 1 << 0
const BTN_AUTO_AIM: int = 1 << 1
const BTN_AUTO_FIRE: int = 1 << 2
const BTN_MANUAL_AIM: int = 1 << 3
const BTN_DASH: int = 1 << 4
const BTN_BUY_NEXT: int = 1 << 5
const BTN_BUY_HP: int = 1 << 6
const BTN_SKIP_BREAK: int = 1 << 7
const BTN_SKILL_Q: int = 1 << 8
const BTN_SKILL_E: int = 1 << 9
const BTN_SKILL_R: int = 1 << 10
const BTN_SKILL_ULT: int = 1 << 11
const BTN_GUN_NEXT: int = 1 << 12
const BTN_GUN_PREV: int = 1 << 13
const BTN_REVIVE: int = 1 << 14
const BTN_USE_BOOST: int = 1 << 15

var move_aim: int = 0  # 0..4095
var move_mag: int = 0  # 0..15, 0 = standing still
var aim: int = 0  # manual aim 0..4095
var buttons: int = 0
var gun_select: int = 0  # 0 = keep, 1..4 = slot


func _init(p_move_aim: int = 0, p_move_mag: int = 0, p_aim: int = 0,
		p_buttons: int = 0, p_gun_select: int = 0) -> void:
	move_aim = p_move_aim & 4095
	move_mag = clampi(p_move_mag, 0, 15)
	aim = p_aim & 4095
	buttons = p_buttons & 0xFFFF
	gun_select = clampi(p_gun_select, 0, 15)


func has(btn: int) -> bool:
	return (buttons & btn) != 0


func encode() -> PackedByteArray:
	var move: int = (move_aim & 4095) | ((move_mag & 15) << 12)
	var b := PackedByteArray()
	b.resize(6)
	b[0] = move & 0xFF
	b[1] = (move >> 8) & 0xFF
	b[2] = aim & 0xFF
	b[3] = ((aim >> 8) & 15) | ((gun_select & 15) << 4)
	b[4] = buttons & 0xFF
	b[5] = (buttons >> 8) & 0xFF
	return b


static func decode(b: PackedByteArray) -> SimInput:
	if b.size() < 6:
		return SimInput.new()
	var move: int = b[0] | (b[1] << 8)
	var aim_v: int = b[2] | ((b[3] & 15) << 8)
	return SimInput.new(move & 4095, (move >> 12) & 15, aim_v,
			b[4] | (b[5] << 8), (b[3] >> 4) & 15)


func to_hex() -> String:
	return encode().hex_encode()


static func from_hex(s: String) -> SimInput:
	return decode(s.hex_decode())
