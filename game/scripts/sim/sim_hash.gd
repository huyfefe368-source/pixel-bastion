class_name SimHash
extends RefCounted
## FNV-1a 32-bit state hash (spec 6.5), fed with int32 little-endian
## values in a fixed order so GDScript and the TypeScript port (M8)
## produce identical hashes for identical states.

const OFFSET_BASIS: int = 2166136261
const PRIME: int = 16777619

var h: int = OFFSET_BASIS


func feed_byte(b: int) -> void:
	h = ((h ^ (b & 0xFF)) * PRIME) & 0xFFFFFFFF


func feed_int(v: int) -> void:
	feed_byte(v)
	feed_byte(v >> 8)
	feed_byte(v >> 16)
	feed_byte(v >> 24)


func value() -> int:
	return h
