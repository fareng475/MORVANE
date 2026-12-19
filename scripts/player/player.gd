class_name Player
extends CharacterBody3D
## First-person controller: move, look, jump, sprint. Touch UI on phones, WASD + mouse on desktop.

const WALK_SPEED := 2.7
const RUN_SPEED := 5.0
const JUMP_VELOCITY := 5.0
const GRAVITY := 15.0
const GROUND_ACCEL := 14.0
const AIR_ACCEL := 2.5
const EYE_HEIGHT := 1.62
const STEP_HEIGHT := 0.45
const MOUSE_SENS := 0.0023
const TOUCH_SENS := 0.0042
const PITCH_MIN := -80.0
const PITCH_MAX := 70.0

@onready var camera: Camera3D = $Camera
@onready var body_model: Node3D = $BodyModel
@onready var step_player: AudioStreamPlayer = $Footsteps

var frozen := false
var noise_radius := 0.0      # how far Morgath can hear the player
var _pitch := 0.0
var _step_dist := 0.0
var _bob_t := 0.0
var _touch: TouchControls
var _step_sounds: Array[AudioStream] = []
var _last_step := -1
var _is_touch := false

func _ready() -> void:
	_is_touch = OS.has_feature("mobile") or DisplayServer.is_touchscreen_available()
	floor_snap_length = 0.6
	for i in range(1, 5):
		var s := load("res://assets/audio/player/step_concrete_%02d.ogg" % i) as AudioStream
		if s:
			_step_sounds.append(s)
	for m in body_model.find_children("*", "MeshInstance3D", true, false):
		(m as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_raise_hands()
	_apply_look(0.0, 0.0)

func get_head_position() -> Vector3:
	return camera.global_position

func _unhandled_input(event: InputEvent) -> void:
	if _is_touch:
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_apply_look(-event.relative.x * MOUSE_SENS, -event.relative.y * MOUSE_SENS)
	elif event is InputEventMouseButton and event.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _physics_process(delta: float) -> void:
	if _touch == null:
		_touch = get_tree().get_first_node_in_group("touch_controls") as TouchControls
	var input_vec := Vector2.ZERO   # x = right, y = forward
	var jump := false
	var sprint := false
	if not frozen:
		if _is_touch and _touch:
			var look := _touch.consume_look()
			if look != Vector2.ZERO:
				_apply_look(-look.x * TOUCH_SENS, -look.y * TOUCH_SENS)
			input_vec = _touch.move_vector
			jump = _touch.consume_jump()
			sprint = _touch.sprint_on
			if input_vec == Vector2.ZERO:
				_touch.sprint_on = false
		else:
			input_vec.x = _key_axis(KEY_A, KEY_D)
			input_vec.y = _key_axis(KEY_S, KEY_W)
			input_vec = input_vec.limit_length(1.0)
			jump = Input.is_physical_key_pressed(KEY_SPACE)
			sprint = Input.is_physical_key_pressed(KEY_SHIFT)

	var dir := (global_transform.basis.x * input_vec.x - global_transform.basis.z * input_vec.y)
	dir.y = 0.0
	var speed := WALK_SPEED
	if sprint and input_vec.y > 0.2:
		speed = RUN_SPEED
	var target := dir * speed
	var accel := GROUND_ACCEL if is_on_floor() else AIR_ACCEL
	velocity.x = move_toward(velocity.x, target.x, accel * delta * maxf(speed, 1.0))
	velocity.z = move_toward(velocity.z, target.z, accel * delta * maxf(speed, 1.0))

	if is_on_floor():
		velocity.y = 0.0
		if jump:
			velocity.y = JUMP_VELOCITY
		else:
			StepHelper.try_step_up(self, Vector3(velocity.x, 0.0, velocity.z) * delta, STEP_HEIGHT)
	else:
		velocity.y -= GRAVITY * delta
	move_and_slide()

	var hspeed := Vector2(velocity.x, velocity.z).length()
	_update_noise(hspeed)
	_update_footsteps(hspeed, delta)
	_update_bob(hspeed, delta)

func _key_axis(neg: Key, pos: Key) -> float:
	return float(Input.is_physical_key_pressed(pos)) - float(Input.is_physical_key_pressed(neg))

func _apply_look(yaw_delta: float, pitch_delta: float) -> void:
	rotate_y(yaw_delta)
	_pitch = clampf(_pitch + pitch_delta, deg_to_rad(PITCH_MIN), deg_to_rad(PITCH_MAX))
	camera.rotation.x = _pitch
	# The head leans forward when looking down so the chest does not hide the legs.
	var p := rad_to_deg(_pitch)
	var fwd := lerpf(0.09, 0.115, smoothstep(10.0, 45.0, -p))
	fwd = lerpf(fwd, 0.33, smoothstep(55.0, 75.0, -p))
	camera.position.z = -fwd
	body_model.visible = p < -8.0

func _update_noise(hspeed: float) -> void:
	if not is_on_floor():
		return
	if hspeed > 3.5:
		noise_radius = 22.0
	elif hspeed > 0.6:
		noise_radius = 9.0
	else:
		noise_radius = 2.0

func _update_footsteps(hspeed: float, delta: float) -> void:
	if not is_on_floor() or hspeed < 0.6 or _step_sounds.is_empty():
		return
	_step_dist += hspeed * delta
	var stride := 1.5 if hspeed < 3.5 else 2.0
	if _step_dist >= stride:
		_step_dist = 0.0
		var idx := randi() % _step_sounds.size()
		if idx == _last_step:
			idx = (idx + 1) % _step_sounds.size()
		_last_step = idx
		step_player.stream = _step_sounds[idx]
		step_player.pitch_scale = randf_range(0.92, 1.08)
		step_player.volume_db = -9.0 if hspeed < 3.5 else -3.0
		step_player.play()

func _update_bob(hspeed: float, delta: float) -> void:
	if is_on_floor() and hspeed > 0.6:
		_bob_t += hspeed * delta * 2.2
		camera.position.y = EYE_HEIGHT + sin(_bob_t) * 0.03 * clampf(hspeed / RUN_SPEED + 0.4, 0.0, 1.0)
	else:
		camera.position.y = lerpf(camera.position.y, EYE_HEIGHT, 1.0 - exp(-10.0 * delta))

# --- first-person arms: same raised-hands pose used in the character test scene ---
func _raise_hands() -> void:
	var found := body_model.find_children("*", "Skeleton3D", true, false)
	if found.is_empty():
		return
	var sk := found[0] as Skeleton3D
	sk.reset_bone_poses()
	for side in ["Left", "Right"]:
		var s := 1.0 if side == "Left" else -1.0
		_turn(sk, side + "UpperArm", Vector3.RIGHT, -22.0)
		_turn(sk, side + "LowerArm", Vector3.RIGHT, -68.0)
		_turn(sk, side + "LowerArm", Vector3.UP, -14.0 * s)

# Rotates a bone around an axis given in skeleton space (+Z = character forward).
func _turn(sk: Skeleton3D, bone: String, axis: Vector3, deg: float) -> void:
	var i := sk.find_bone(bone)
	if i < 0:
		return
	var pose := sk.get_bone_global_pose(i)
	pose.basis = Basis(axis, deg_to_rad(deg)) * pose.basis
	var parent := sk.get_bone_global_pose(sk.get_bone_parent(i))
	sk.set_bone_pose_rotation(i, (parent.basis.inverse() * pose.basis).get_rotation_quaternion())
	sk.force_update_all_bone_transforms()
