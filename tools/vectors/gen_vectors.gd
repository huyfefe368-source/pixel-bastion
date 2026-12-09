extends SceneTree
## Regenerate game/tests/vectors/m1_vector.json (spec 6.5/23 M1).
## Run: godot --headless --path game --script res://../tools/vectors/gen_vectors.gd
## (path is relative to the project; see README for the exact command.)


func _init() -> void:
	var world: SimWorld = VectorScenario.make_world()
	var inputs: Array[String] = []
	var hashes: Array = []
	for t in VectorScenario.TICKS:
		VectorScenario.apply_spawns(world, t)
		var input: SimInput = VectorScenario.scripted_input(t)
		inputs.append(input.to_hex())
		world.step([input])
		if (t + 1) % 30 == 0:
			hashes.append({"tick": t + 1, "hash": world.state_hash})
	var data := {
		"schema_version": 1,
		"milestone": "m1",
		"seed": VectorScenario.SEED,
		"ticks": VectorScenario.TICKS,
		"inputs_hex": inputs,
		"hashes_every_30": hashes,
		"final": {
			"hash": world.state_hash,
			"kills": world.kills,
			"shots": world.shots,
			"hits": world.hits,
			"player_hp": world.p_hp,
			"diamond": world.diamond,
		},
	}
	var path := "res://tests/vectors/m1_vector.json"
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(data, "\t"))
	f.close()
	print("gen_vectors: wrote ", path, " final_hash=", world.state_hash,
			" kills=", world.kills)
	quit(0)
