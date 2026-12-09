class_name SimFlow
extends RefCounted
## Flow field (spec 10.2): BFS distance field from the target tile over
## the walkable grid, refreshed every 10 ticks, so 100+ zombies path
## without per-zombie A*. Directions point to the lowest-distance
## neighbour; ties break in a fixed neighbour order (deterministic).

var width: int = 0
var height: int = 0
var dist: PackedInt32Array = PackedInt32Array()  # -1 = wall/unreached

# Fixed neighbour order: right, down, left, up, then diagonals.
const NEIGHBORS: Array = [
	[1, 0], [0, 1], [-1, 0], [0, -1],
	[1, 1], [-1, 1], [-1, -1], [1, -1],
]


## walls: PackedByteArray of width*height, 1 = wall.
func rebuild(walls: PackedByteArray, w: int, h: int, tx: int, ty: int) -> void:
	width = w
	height = h
	dist.resize(w * h)
	for i in dist.size():
		dist[i] = -1
	if tx < 0 or ty < 0 or tx >= w or ty >= h:
		return
	if walls[ty * w + tx] != 0:
		return
	var queue: Array[int] = [ty * w + tx]
	dist[ty * w + tx] = 0
	var head: int = 0
	while head < queue.size():
		var cur: int = queue[head]
		head += 1
		var cx: int = cur % w
		var cy: int = cur / w
		for n in NEIGHBORS:
			var nx: int = cx + n[0]
			var ny: int = cy + n[1]
			if nx < 0 or ny < 0 or nx >= w or ny >= h:
				continue
			# No corner cutting through diagonal wall pairs.
			if n[0] != 0 and n[1] != 0:
				if walls[cy * w + nx] != 0 or walls[ny * w + cx] != 0:
					continue
			var ni: int = ny * w + nx
			if walls[ni] != 0 or dist[ni] != -1:
				continue
			dist[ni] = dist[cur] + 1
			queue.append(ni)


func distance_at(tx: int, ty: int) -> int:
	if tx < 0 or ty < 0 or tx >= width or ty >= height:
		return -1
	return dist[ty * width + tx]


## Aim angle (0..4095) toward the best neighbouring tile, or -1 when the
## tile is the target / unreachable.
func direction_aim(tx: int, ty: int) -> int:
	var here: int = distance_at(tx, ty)
	if here <= 0:
		return -1
	var best_d: int = here
	var best: Array = []
	for n in NEIGHBORS:
		var d: int = distance_at(tx + n[0], ty + n[1])
		if d >= 0 and d < best_d:
			best_d = d
			best = n
	if best.is_empty():
		return -1
	return SimTrig.aim_from_vector(best[0] << 16, best[1] << 16)
