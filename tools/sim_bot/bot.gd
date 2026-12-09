extends SceneTree
## Bot playtest runner (spec 7.7): 3 minutes of sim time, headless.
## Run from repo root:
##   godot --headless --path game --script $PWD/tools/sim_bot/bot.gd
## Bot logic lives in game/tests/sim_bot.gd so CI tests share it.


func _init() -> void:
	var stats: Dictionary = SimBot.run_playtest(5400, 20261209)
	print("bot_playtest: ", JSON.stringify(stats))
	quit(0 if int(stats["kills"]) > 0 else 1)
