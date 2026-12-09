extends Control
## Boot scene: shows the game title and version, then enters the match
## (M1 combat core; lobby arrives at M5 per spec section 23).

@onready var _version_label: Label = $Center/VBox/VersionLabel

var _elapsed: float = 0.0
var _entered: bool = false


func _ready() -> void:
	var version: String = ProjectSettings.get_setting(
			"application/config/version", "0.0.0")
	_version_label.text = "v" + version


func _process(delta: float) -> void:
	_elapsed += delta
	if _elapsed >= 1.2:
		_enter_match()


func _unhandled_input(event: InputEvent) -> void:
	if (event is InputEventScreenTouch and event.pressed) \
			or (event is InputEventKey and event.pressed) \
			or (event is InputEventMouseButton and event.pressed):
		_enter_match()


func _enter_match() -> void:
	if _entered:
		return
	_entered = true
	get_tree().change_scene_to_file("res://scenes/match/Match.tscn")
