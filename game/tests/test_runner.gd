extends SceneTree
## Minimal GDScript test runner (spec 19.4). Add test_*.gd checks here as
## milestones land; quit(1) on any failure so CI goes red.


func _init() -> void:
	var failures := 0
	failures += _check_boot_scene()
	failures += TestSim.new().run()
	if failures > 0:
		push_error("test_runner: %d failure(s)" % failures)
		quit(1)
	else:
		print("test_runner: all tests passed")
		quit(0)


func _check_boot_scene() -> int:
	var scene: PackedScene = load("res://scenes/boot/Boot.tscn")
	if scene == null:
		push_error("Boot.tscn failed to load")
		return 1
	var node: Node = scene.instantiate()
	var title: Label = node.get_node_or_null("Center/VBox/TitleLabel")
	var ok := title != null and title.text == "PIXEL BASTION"
	node.free()
	if not ok:
		push_error("Boot title label missing or wrong")
		return 1
	return 0
