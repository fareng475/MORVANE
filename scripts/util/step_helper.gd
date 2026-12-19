class_name StepHelper
extends RefCounted
## Lets a CharacterBody3D climb curbs and low steps that move_and_slide() would block on.

static func try_step_up(body: CharacterBody3D, horizontal_motion: Vector3, step_height: float = 0.45) -> bool:
	var flat := Vector3(horizontal_motion.x, 0.0, horizontal_motion.z)
	if flat.length_squared() < 0.00001:
		return false
	var probe := flat.normalized() * maxf(flat.length(), 0.12)
	var xf := body.global_transform
	if not body.test_move(xf, probe):
		return false
	var up := Vector3.UP * step_height
	if body.test_move(xf, up):
		return false
	if body.test_move(xf.translated(up), probe):
		return false
	body.global_position += up
	return true
