extends Camera3D
## Map inspection camera only (not a player controller).
## PC: WASD move, Q/E down/up, Shift fast, hold right mouse to look.
## Touch: drag left half to move, right half to look.

var _yaw := 0.0
var _pitch := 0.0
var _touch_move := Vector2.ZERO

func _ready() -> void:
	_yaw = rotation.y
	_pitch = rotation.x

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		_look(event.relative)
	elif event is InputEventScreenDrag:
		if event.position.x > get_viewport().get_visible_rect().size.x * 0.5:
			_look(event.relative)
		else:
			_touch_move = (_touch_move + event.relative / 60.0).limit_length(1.0)
	elif event is InputEventScreenTouch and not event.pressed:
		_touch_move = Vector2.ZERO

func _look(delta: Vector2) -> void:
	_yaw -= delta.x * 0.004
	_pitch = clampf(_pitch - delta.y * 0.004, -1.5, 1.5)
	rotation = Vector3(_pitch, _yaw, 0.0)

func _process(dt: float) -> void:
	var dir := Vector3(
		float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)) + _touch_move.x,
		0.0,
		float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W)) + _touch_move.y)
	var up := float(Input.is_physical_key_pressed(KEY_E)) - float(Input.is_physical_key_pressed(KEY_Q))
	var speed := 18.0 if Input.is_physical_key_pressed(KEY_SHIFT) else 6.0
	position += (basis * dir + Vector3.UP * up) * speed * dt
