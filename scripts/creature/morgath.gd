class_name Morgath
extends CharacterBody3D
## Morgath: patrols the city, hunts the player by sight and by sound.
## The walk / run animation is procedural (bone poses), so Creature.glb stays untouched.
## Model faces +Z, left side is +X (glTF convention).

signal caught_player

enum State { PATROL, CHASE, SEARCH }

const WALK_SPEED := 1.8
const SEARCH_SPEED := 2.8
const CHASE_SPEED := 4.4
const TURN_RATE := 4.5
const GRAVITY := 20.0
const STEP_HEIGHT := 0.5
const SIGHT_RANGE := 42.0
const SIGHT_COS := 0.42          # about 65 degrees to each side
const NOTICE_NEAR := 5.0         # always notices the player this close if there is line of sight
const CATCH_DISTANCE := 1.35
const LOSE_TIME := 7.0
const REPATH_INTERVAL := 0.4
const WAYPOINT_REACHED := 0.8
const DIRECT_CHASE_RANGE := 12.0

const BONES: Array[String] = [
	"Hips", "Spine", "Chest", "UpperChest", "Neck", "Neck2", "Head", "Jaw",
	"LeftUpperArm", "LeftLowerArm", "RightUpperArm", "RightLowerArm",
	"LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot",
]

@export var player_path: NodePath
@export var patrol_points_path: NodePath
@export var nav_grid_path := "res://data/nav_grid.txt"
@export var active := true

@onready var _steps: AudioStreamPlayer3D = $Steps
@onready var _voice: AudioStreamPlayer3D = $Voice
@onready var _breath: AudioStreamPlayer3D = $Breath

var state: State = State.PATROL

var _player: Player
var _nav := NavGrid.new()
var _nav_ok := false
var _points: Array[Vector3] = []
var _path := PackedVector3Array()
var _path_i := 0
var _target := Vector3.ZERO
var _last_known := Vector3.ZERO
var _idle_timer := 0.0
var _search_waiting := false
var _lose_timer := 0.0
var _repath_timer := 0.0
var _no_direct := 0.0
var _stuck_timer := 0.0
var _stuck_ref := Vector3.ZERO
var _sees := false
var _caught := false
var _growl_timer := 6.0
var _breath_timer := 2.0
var _rng := RandomNumberGenerator.new()

var _step_stream: AudioStream
var _growl_stream: AudioStream
var _breath_streams: Array[AudioStream] = []

# animation state
var _skel: Skeleton3D
var _bone := {}
var _rest_q := {}
var _rest_p := {}
var _phase := 0.0
var _clock := 0.0
var _spd_s := 0.0
var _last_c_pos := true
var _voice_open := 0.0
var _jaw := 0.0
var _look_blend := 0.0

func _ready() -> void:
	_rng.randomize()
	_player = get_node_or_null(player_path) as Player
	var root := get_node_or_null(patrol_points_path)
	if root:
		for c in root.get_children():
			if c is Node3D:
				_points.append((c as Node3D).global_position)
	_nav_ok = _nav.load_from(nav_grid_path)
	if not _nav_ok:
		push_warning("Morgath: navigation grid missing, pathfinding disabled")
	_step_stream = load("res://assets/audio/creature/creature_step_heavy.ogg") as AudioStream
	_growl_stream = load("res://assets/audio/creature/creature_growl_low.ogg") as AudioStream
	for n in ["breath_slow_01", "breath_slow_02"]:
		var s := load("res://assets/audio/creature/%s.ogg" % n) as AudioStream
		if s:
			_breath_streams.append(s)
	_setup_skeleton()
	_idle_timer = 1.0
	_stuck_ref = global_position

func stop_hunting() -> void:
	_caught = true
	velocity = Vector3.ZERO

# ---------------------------------------------------------------- AI
func _physics_process(delta: float) -> void:
	if _player == null or _caught or not active:
		_stop(delta)
		_gravity_and_move(delta)
		return
	_sense(delta)
	match state:
		State.PATROL:
			_update_patrol(delta)
		State.CHASE:
			_update_chase(delta)
		State.SEARCH:
			_update_search(delta)
	_gravity_and_move(delta)
	_check_stuck(delta)
	_check_catch()

func _gravity_and_move(delta: float) -> void:
	if is_on_floor():
		velocity.y = 0.0
		StepHelper.try_step_up(self, Vector3(velocity.x, 0.0, velocity.z) * delta, STEP_HEIGHT)
	else:
		velocity.y -= GRAVITY * delta
	move_and_slide()

func _sense(delta: float) -> void:
	_no_direct = maxf(_no_direct - delta, 0.0)
	var head := _player.get_head_position()
	_sees = _can_see(head)
	var planar := Vector2(head.x - global_position.x, head.z - global_position.z).length()
	var heard := planar < _player.noise_radius
	match state:
		State.PATROL, State.SEARCH:
			if _sees:
				_enter_chase()
			elif heard and (state == State.PATROL or _last_known.distance_to(_player.global_position) > 6.0):
				_enter_search(_player.global_position)
		State.CHASE:
			if _sees or heard:
				_last_known = _player.global_position
				_lose_timer = 0.0
			else:
				_lose_timer += delta

func _can_see(target: Vector3) -> bool:
	var fwd := global_transform.basis.z
	var eye := global_position + Vector3(0.0, 2.0, 0.0) + fwd * 0.5
	var to := target - eye
	var dist := to.length()
	if dist > SIGHT_RANGE:
		return false
	if dist > NOTICE_NEAR and fwd.dot(to.normalized()) < SIGHT_COS:
		return false
	var q := PhysicsRayQueryParameters3D.create(eye, target, 1)
	return get_world_3d().direct_space_state.intersect_ray(q).is_empty()

func _update_patrol(delta: float) -> void:
	if _idle_timer > 0.0:
		_idle_timer -= delta
		_stop(delta)
		if _idle_timer <= 0.0:
			_choose_patrol_target()
		return
	if _path_i >= _path.size():
		_idle_timer = _rng.randf_range(2.5, 5.0)
		return
	_follow_path(WALK_SPEED, delta)

func _update_chase(delta: float) -> void:
	_growl_timer -= delta
	if _growl_timer <= 0.0:
		_play_growl()
		_growl_timer = _rng.randf_range(6.0, 10.0)
	var to := _player.global_position - global_position
	to.y = 0.0
	if _sees and to.length() < DIRECT_CHASE_RANGE and _no_direct <= 0.0:
		_move_dir(to.normalized(), CHASE_SPEED, delta)
		return
	_repath_timer -= delta
	if _repath_timer <= 0.0:
		_repath_timer = REPATH_INTERVAL
		_set_path_to(_last_known)
	if _path_i < _path.size():
		_follow_path(CHASE_SPEED, delta)
	elif not _sees:
		_enter_search(_last_known)
		return
	if _lose_timer > LOSE_TIME:
		_enter_search(_last_known)

func _update_search(delta: float) -> void:
	if _path_i < _path.size():
		_follow_path(SEARCH_SPEED, delta)
		return
	_stop(delta)
	if not _search_waiting:
		_search_waiting = true
		_idle_timer = 4.0
	_idle_timer -= delta
	if _idle_timer <= 0.0:
		state = State.PATROL
		_choose_patrol_target()

func _enter_chase() -> void:
	state = State.CHASE
	_lose_timer = 0.0
	_repath_timer = 0.0
	_last_known = _player.global_position
	_growl_timer = _rng.randf_range(6.0, 10.0)
	_play_growl()

func _enter_search(pos: Vector3) -> void:
	state = State.SEARCH
	_search_waiting = false
	_last_known = pos
	if not _set_path_to(pos):
		_path = PackedVector3Array()
		_path_i = 0

func _choose_patrol_target() -> void:
	if _points.is_empty():
		_idle_timer = 3.0
		return
	for attempt in 6:
		var p := _points[_rng.randi() % _points.size()]
		if p.distance_to(global_position) > 20.0 and _set_path_to(p):
			return
	_idle_timer = 2.0

func _set_path_to(pos: Vector3) -> bool:
	_target = pos
	if not _nav_ok:
		_path = PackedVector3Array([pos])
		_path_i = 0
		return true
	var p := _nav.find_path(global_position, pos)
	if p.is_empty():
		return false
	_path = p
	_path_i = 0
	return true

func _follow_path(speed: float, delta: float) -> void:
	var wp := _path[_path_i]
	var to := wp - global_position
	to.y = 0.0
	if to.length() < WAYPOINT_REACHED:
		_path_i += 1
		if _path_i >= _path.size():
			_stop(delta)
			return
		wp = _path[_path_i]
		to = wp - global_position
		to.y = 0.0
	_move_dir(to.normalized(), speed, delta)

func _move_dir(dir: Vector3, speed: float, delta: float) -> void:
	var want_yaw := atan2(dir.x, dir.z)
	rotation.y = lerp_angle(rotation.y, want_yaw, clampf(TURN_RATE * delta, 0.0, 1.0))
	var fwd := global_transform.basis.z
	fwd.y = 0.0
	var align := clampf(fwd.normalized().dot(dir), 0.0, 1.0)
	var s := speed * lerpf(0.25, 1.0, align)
	velocity.x = move_toward(velocity.x, dir.x * s, 20.0 * delta)
	velocity.z = move_toward(velocity.z, dir.z * s, 20.0 * delta)

func _stop(delta: float) -> void:
	velocity.x = move_toward(velocity.x, 0.0, 12.0 * delta)
	velocity.z = move_toward(velocity.z, 0.0, 12.0 * delta)

func _check_stuck(delta: float) -> void:
	_stuck_timer += delta
	if _stuck_timer < 1.2:
		return
	_stuck_timer = 0.0
	var moved := Vector2(global_position.x - _stuck_ref.x, global_position.z - _stuck_ref.z).length()
	_stuck_ref = global_position
	var wants_move := (state == State.CHASE) or (_path_i < _path.size())
	if wants_move and moved < 0.3:
		_no_direct = 1.5
		if not _set_path_to(_target):
			_choose_patrol_target()

func _check_catch() -> void:
	var d := _player.global_position - global_position
	if Vector2(d.x, d.z).length() < CATCH_DISTANCE and absf(d.y) < 2.0:
		_caught = true
		velocity = Vector3.ZERO
		caught_player.emit()

# ---------------------------------------------------------------- audio
func _play_growl() -> void:
	if _growl_stream == null:
		return
	_voice.stream = _growl_stream
	_voice.pitch_scale = _rng.randf_range(0.92, 1.05)
	_voice.play()
	_voice_open = 1.4

func _play_step() -> void:
	if _step_stream == null:
		return
	_steps.stream = _step_stream
	_steps.pitch_scale = _rng.randf_range(0.9, 1.1)
	_steps.volume_db = lerpf(-6.0, 2.0, clampf(_spd_s / CHASE_SPEED, 0.0, 1.0))
	_steps.play()

func _update_breath(delta: float) -> void:
	_breath_timer -= delta
	if _breath_timer > 0.0 or _breath_streams.is_empty() or _breath.playing:
		return
	_breath.stream = _breath_streams[_rng.randi() % _breath_streams.size()]
	_breath.volume_db = -2.0 if state == State.CHASE else -8.0
	_breath.pitch_scale = 1.1 if state == State.CHASE else 1.0
	_breath.play()
	_breath_timer = _rng.randf_range(1.5, 3.0) if state == State.CHASE else _rng.randf_range(3.0, 6.0)

# ---------------------------------------------------------------- procedural animation
func _setup_skeleton() -> void:
	var found := $Model.find_children("*", "Skeleton3D", true, false)
	if found.is_empty():
		push_warning("Morgath: Skeleton3D not found in Creature.glb")
		return
	_skel = found[0] as Skeleton3D
	for n in BONES:
		var i := _skel.find_bone(n)
		if i >= 0:
			var rest := _skel.get_bone_rest(i)
			_bone[n] = i
			_rest_q[n] = rest.basis.get_rotation_quaternion()
			_rest_p[n] = rest.origin

func _rot(bone_name: String, euler: Vector3) -> void:
	if not _bone.has(bone_name):
		return
	var rq: Quaternion = _rest_q[bone_name]
	_skel.set_bone_pose_rotation(_bone[bone_name], rq * Quaternion.from_euler(euler))

func _process(delta: float) -> void:
	_update_breath(delta)
	_animate(delta)

func _animate(delta: float) -> void:
	if _skel == null:
		return
	_clock += delta
	var spd := Vector2(velocity.x, velocity.z).length()
	_spd_s = lerpf(_spd_s, spd, 1.0 - exp(-8.0 * delta))
	var moving := clampf(_spd_s / 0.8, 0.0, 1.0)
	var run := clampf((_spd_s - WALK_SPEED) / (CHASE_SPEED - WALK_SPEED), 0.0, 1.0)
	var stride := 1.2 + 0.45 * _spd_s
	_phase = fposmod(_phase + TAU * _spd_s / stride * delta, TAU)
	var s := sin(_phase)
	var c := cos(_phase)

	# foot plants happen when the legs are at their extremes (cos crosses zero)
	var c_pos := c >= 0.0
	if c_pos != _last_c_pos:
		_last_c_pos = c_pos
		if moving > 0.5:
			_play_step()

	# legs
	var hip := lerpf(0.36, 0.60, run) * moving
	var knee_amp := lerpf(0.55, 0.95, run) * moving
	var crouch := 0.10 * moving
	var hip_l := -hip * s - crouch * 0.5
	var hip_r := hip * s - crouch * 0.5
	var knee_l := crouch + knee_amp * maxf(0.0, c)
	var knee_r := crouch + knee_amp * maxf(0.0, -c)
	_rot("LeftUpperLeg", Vector3(hip_l, 0.0, 0.0))
	_rot("LeftLowerLeg", Vector3(knee_l, 0.0, 0.0))
	_rot("LeftFoot", Vector3(-(hip_l + knee_l) * 0.6, 0.0, 0.0))
	_rot("RightUpperLeg", Vector3(hip_r, 0.0, 0.0))
	_rot("RightLowerLeg", Vector3(knee_r, 0.0, 0.0))
	_rot("RightFoot", Vector3(-(hip_r + knee_r) * 0.6, 0.0, 0.0))

	# hips and spine
	if _bone.has("Hips"):
		var bob := (absf(c) - 0.5) * 0.05 * moving * (1.0 + run) - 0.05 * moving
		_skel.set_bone_pose_position(_bone["Hips"], (_rest_p["Hips"] as Vector3) + Vector3(0.02 * s * moving, bob, 0.0))
	_rot("Hips", Vector3(0.0, -0.10 * s * moving, 0.04 * s * moving))
	var breath := sin(_clock * 1.7) * 0.02
	var lean := 0.08 + 0.30 * run
	var twist := 0.12 * s * moving * (1.0 + run)
	_rot("Spine", Vector3(lean * 0.5 + breath, twist * 0.8, 0.04 * c * moving))
	_rot("Chest", Vector3(lean * 0.3 + breath * 0.8, twist, 0.0))
	_rot("UpperChest", Vector3(lean * 0.2, 0.0, 0.0))

	# head: looks around while idle or searching
	var look_target := 1.0 if (moving < 0.3 or (state == State.SEARCH and _search_waiting)) else 0.0
	_look_blend = lerpf(_look_blend, look_target, 1.0 - exp(-3.0 * delta))
	var head_yaw := sin(_clock * 0.8) * 0.6 * _look_blend + sin(_clock * 0.33) * 0.15
	_rot("Neck", Vector3(-lean * 0.35, head_yaw * 0.4, 0.0))
	_rot("Neck2", Vector3(-lean * 0.25, head_yaw * 0.2, 0.0))
	_rot("Head", Vector3(-lean * 0.15 + 0.04 * sin(_clock * 0.9), head_yaw * 0.4, 0.03 * sin(_clock * 0.7)))

	# arms
	var arm := lerpf(0.30, 0.45, run) * moving
	var reach := 0.55 * run
	var elbow := 0.28 + 0.35 * run
	var sway := 0.02 * sin(_clock * 1.3)
	_rot("LeftUpperArm", Vector3(arm * s - reach + sway, 0.0, 0.0))
	_rot("RightUpperArm", Vector3(-arm * s - reach - sway, 0.0, 0.0))
	_rot("LeftLowerArm", Vector3(-elbow - 0.1 * maxf(0.0, -s) * moving, 0.0, 0.0))
	_rot("RightLowerArm", Vector3(-elbow - 0.1 * maxf(0.0, s) * moving, 0.0, 0.0))

	# jaw
	_voice_open = maxf(_voice_open - delta, 0.0)
	var jaw_target := 0.05 + 0.04 * sin(_clock * 1.7)
	if _voice_open > 0.0:
		jaw_target = 0.55 + 0.12 * sin(_clock * 22.0)
	elif state == State.CHASE:
		jaw_target = 0.25 + 0.08 * sin(_clock * 9.0)
	_jaw = lerpf(_jaw, jaw_target, 1.0 - exp(-10.0 * delta))
	_rot("Jaw", Vector3(_jaw, 0.0, 0.0))
