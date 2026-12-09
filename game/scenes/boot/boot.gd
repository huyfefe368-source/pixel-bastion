extends Control
## Boot scene (M0): shows the game title and version. Later milestones add
## loading, version/content checks, then route to the lobby (spec section 14).

@onready var _version_label: Label = $Center/VBox/VersionLabel


func _ready() -> void:
	var version: String = ProjectSettings.get_setting("application/config/version", "0.0.0")
	_version_label.text = "v" + version
