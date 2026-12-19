class_name TouchControls
extends Control
## On-screen controls: floating move stick (left), look drag (right), jump and sprint buttons.

const STICK_RADIUS := 110.0
const DEADZONE := 0.12
const JUMP_RADIUS := 64.0
const SPRINT_RADIUS := 52.0
const LEFT_ZONE := 0.45

var move_vector := Vector2.ZERO     # x = right, y = forward
var sprint_on := false

var _look_accum := Vector2.ZERO
var _jump_queued := false
var _stick_id := -1
var _look_id := -1
var _stick_origin := Vector2.ZERO
var _stick_pos := Vector2.ZERO

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	if not (OS.has_feature("mobile") or DisplayServer.is_touchscreen_available()):
		visible = false
		set_process_input(false)

func consume_look() -> Vector2:
	var l := _look_accum
	_look_accum = Vector2.ZERO
	return l

func consume_jump() -> bool:
	var j := _jump_queued
	_jump_queued = false
	return j

func _jump_center() -> Vector2:
	return Vector2(size.x - 120.0, size.y - 130.0)

func _sprint_center() -> Vector2:
	return Vector2(size.x - 265.0, size.y - 90.0)

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed:
			_press(event.index, event.position)
		else:
			_release(event.index)
	elif event is InputEventScreenDrag:
		_drag(event.index, event.position, event.relative)

func _press(id: int, pos: Vector2) -> void:
	if pos.distance_to(_jump_center()) <= JUMP_RADIUS * 1.2:
		_jump_queued = true
	elif pos.distance_to(_sprint_center()) <= SPRINT_RADIUS * 1.2:
		sprint_on = not sprint_on
	elif pos.x < size.x * LEFT_ZONE and _stick_id == -1:
		_stick_id = id
		_stick_origin = pos
		_stick_pos = pos
	elif _look_id == -1 and pos.x >= size.x * LEFT_ZONE:
		_look_id = id
	queue_redraw()

func _drag(id: int, pos: Vector2, rel: Vector2) -> void:
	if id == _stick_id:
		var d := (pos - _stick_origin).limit_length(STICK_RADIUS)
		_stick_pos = _stick_origin + d
		var v := Vector2(d.x, -d.y) / STICK_RADIUS
		var mag := v.length()
		if mag < DEADZONE:
			move_vector = Vector2.ZERO
		else:
			move_vector = v.normalized() * ((mag - DEADZONE) / (1.0 - DEADZONE))
		queue_redraw()
	elif id == _look_id:
		_look_accum += rel

func _release(id: int) -> void:
	if id == _stick_id:
		_stick_id = -1
		move_vector = Vector2.ZERO
	elif id == _look_id:
		_look_id = -1
	queue_redraw()

func _process(_delta: float) -> void:
	if visible and sprint_on != _was_sprint:
		_was_sprint = sprint_on
		queue_redraw()

var _was_sprint := false

func _draw() -> void:
	var base := Vector2(170.0, size.y - 150.0)
	var origin := _stick_origin if _stick_id != -1 else base
	var knob := _stick_pos if _stick_id != -1 else base
	draw_circle(origin, STICK_RADIUS, Color(1, 1, 1, 0.07))
	draw_arc(origin, STICK_RADIUS, 0.0, TAU, 48, Color(1, 1, 1, 0.25), 2.0)
	draw_circle(knob, 42.0, Color(1, 1, 1, 0.22))

	var jc := _jump_center()
	draw_circle(jc, JUMP_RADIUS, Color(1, 1, 1, 0.10))
	draw_arc(jc, JUMP_RADIUS, 0.0, TAU, 40, Color(1, 1, 1, 0.30), 2.0)
	draw_polyline(PackedVector2Array([jc + Vector2(-20, 8), jc + Vector2(0, -12), jc + Vector2(20, 8)]), Color(1, 1, 1, 0.5), 4.0)

	var sc := _sprint_center()
	var on_col := Color(1, 0.85, 0.5, 0.55) if sprint_on else Color(1, 1, 1, 0.10)
	draw_circle(sc, SPRINT_RADIUS, on_col)
	draw_arc(sc, SPRINT_RADIUS, 0.0, TAU, 40, Color(1, 1, 1, 0.30), 2.0)
	draw_polyline(PackedVector2Array([sc + Vector2(-14, -16), sc + Vector2(6, 0), sc + Vector2(-14, 16)]), Color(1, 1, 1, 0.5), 4.0)
	draw_polyline(PackedVector2Array([sc + Vector2(2, -16), sc + Vector2(22, 0), sc + Vector2(2, 16)]), Color(1, 1, 1, 0.5), 4.0)
