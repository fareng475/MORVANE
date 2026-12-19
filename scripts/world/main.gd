extends Node3D
## Entry scene: sets the horror mood on top of the untouched city scene, wires the game together.

@onready var _player: Player = $Player
@onready var _morgath: Morgath = $Morgath
@onready var _fade: ColorRect = $UI/Fade

var _ending := false

func _ready() -> void:
	_apply_atmosphere()
	_morgath.caught_player.connect(_on_caught)
	_fade.color = Color(0, 0, 0, 1)
	_fade.create_tween().tween_property(_fade, "color:a", 0.0, 2.5)

# Dim, cold, foggy night. The city scene itself is not modified: values are overridden at runtime.
func _apply_atmosphere() -> void:
	var we := get_node_or_null("City/WorldEnvironment") as WorldEnvironment
	if we and we.environment:
		var env: Environment = we.environment
		if env.sky and env.sky.sky_material is ProceduralSkyMaterial:
			var sky := env.sky.sky_material as ProceduralSkyMaterial
			sky.sky_top_color = Color(0.03, 0.04, 0.07)
			sky.sky_horizon_color = Color(0.13, 0.14, 0.17)
			sky.ground_horizon_color = Color(0.10, 0.10, 0.12)
			sky.ground_bottom_color = Color(0.04, 0.04, 0.05)
		env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		env.ambient_light_color = Color(0.36, 0.40, 0.52)
		env.ambient_light_energy = 0.55
		env.fog_enabled = true
		env.fog_light_color = Color(0.10, 0.11, 0.13)
		env.fog_density = 0.022
		env.fog_sky_affect = 0.8
		env.adjustment_enabled = true
		env.adjustment_saturation = 0.75
	var sun := get_node_or_null("City/Sun") as DirectionalLight3D
	if sun:
		sun.light_color = Color(0.60, 0.68, 0.92)
		sun.light_energy = 0.35
		sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
		sun.directional_shadow_max_distance = 40.0

func _on_caught() -> void:
	if _ending:
		return
	_ending = true
	_player.frozen = true
	var t := create_tween()
	t.tween_property(_fade, "color:a", 1.0, 1.2)
	t.tween_interval(2.0)
	t.tween_callback(func() -> void: get_tree().reload_current_scene())
