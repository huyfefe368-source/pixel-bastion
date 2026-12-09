class_name InputMapper
extends RefCounted
## Translates device input into SimInput frames (spec 4): floating left
## joystick, right-half drag manual aim, WASD/arrows, mouse aim/fire,
## F toggles AUTO, Shift/Space dash. View-layer only; uses float freely.

var auto_enabled: bool = true
var joy_touch_id: int = -1
var joy_origin: Vector2 = Vector2.ZERO
var joy_current: Vector2 = Vector2.ZERO
var aim_touch_id: int = -1
var aim_current: Vector2 = Vector2.ZERO
var dash_touch_id: int = -1

const JOY_RADIUS: float = 64.0
const JOY_DEADZONE: float = 0.15
const DASH_CENTER := Vector2(592, 304)
const DASH_RADIUS: float = 30.0
const AUTO_RECT := Rect2(544, 6, 90, 42)


func handle_event(event: InputEvent, viewport_size: Vector2) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_F:
			auto_enabled = not auto_enabled
	if event is InputEventScreenTouch:
		var pos: Vector2 = event.position
		if event.pressed:
			if AUTO_RECT.has_point(pos):
				auto_enabled = not auto_enabled
			elif pos.distance_to(DASH_CENTER) <= DASH_RADIUS + 8.0:
				dash_touch_id = event.index
			elif pos.x < viewport_size.x * 0.5 and joy_touch_id == -1:
				joy_touch_id = event.index
				joy_origin = pos
				joy_current = pos
			elif aim_touch_id == -1:
				aim_touch_id = event.index
				aim_current = pos
		else:
			if event.index == joy_touch_id:
				joy_touch_id = -1
			if event.index == aim_touch_id:
				aim_touch_id = -1
			if event.index == dash_touch_id:
				dash_touch_id = -1
	if event is InputEventScreenDrag:
		if event.index == joy_touch_id:
			joy_current = event.position
		if event.index == aim_touch_id:
			aim_current = event.position


static func vector_to_aim(v: Vector2) -> int:
	if v.length_squared() < 0.001:
		return 0
	var a: int = int(round(atan2(v.y, v.x) * 4096.0 / TAU))
	return a & 4095


## Build one tick of input. player_screen is the player's screen position
## (for manual aim direction, spec 4.1).
func poll(player_screen: Vector2) -> SimInput:
	var move_vec := Vector2.ZERO
	if Input.is_physical_key_pressed(KEY_A) \
			or Input.is_physical_key_pressed(KEY_LEFT):
		move_vec.x -= 1.0
	if Input.is_physical_key_pressed(KEY_D) \
			or Input.is_physical_key_pressed(KEY_RIGHT):
		move_vec.x += 1.0
	if Input.is_physical_key_pressed(KEY_W) \
			or Input.is_physical_key_pressed(KEY_UP):
		move_vec.y -= 1.0
	if Input.is_physical_key_pressed(KEY_S) \
			or Input.is_physical_key_pressed(KEY_DOWN):
		move_vec.y += 1.0
	var mag: int = 0
	var move_aim: int = 0
	if move_vec != Vector2.ZERO:
		move_aim = vector_to_aim(move_vec.normalized())
		mag = 15
	elif joy_touch_id != -1:
		var delta: Vector2 = joy_current - joy_origin
		var frac: float = clampf(delta.length() / JOY_RADIUS, 0.0, 1.0)
		if frac > JOY_DEADZONE:
			move_aim = vector_to_aim(delta)
			mag = clampi(int(round(frac * 15.0)), 1, 15)
	var buttons: int = 0
	if auto_enabled:
		buttons |= SimInput.BTN_AUTO_AIM | SimInput.BTN_AUTO_FIRE
	var aim: int = 0
	# Manual aim: right-half touch drag, or hold right mouse (spec 4.2).
	if aim_touch_id != -1:
		aim = vector_to_aim(aim_current - player_screen)
		buttons |= SimInput.BTN_MANUAL_AIM | SimInput.BTN_FIRE
	elif Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		# Mouse position is injected by the view via aim_current.
		aim = vector_to_aim(aim_current - player_screen)
		buttons |= SimInput.BTN_MANUAL_AIM
	if Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		buttons |= SimInput.BTN_FIRE
	if Input.is_physical_key_pressed(KEY_SHIFT) \
			or Input.is_physical_key_pressed(KEY_SPACE) \
			or dash_touch_id != -1:
		buttons |= SimInput.BTN_DASH
	return SimInput.new(move_aim, mag, aim, buttons, 0)
