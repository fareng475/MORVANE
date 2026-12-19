from core import *
import glob

def emit(INST,FIRES):
    write_tres()
    exts={}
    def ext(path,type_='PackedScene'):
        if path not in exts: exts[path]=(f'e{len(exts)}',type_)
        return exts[path][0]
    nodes=[]; counter={}
    for g in ['Ground','Buildings','Props','Nature','Effects']:
        nodes.append(f'[node name="{g}" type="Node3D" parent="."]\n')
    for f in sorted(glob.glob(f'{ROOT}/scenes/ground/*.tscn')):
        n=os.path.basename(f)[:-5]; i=ext(f'res://scenes/ground/{n}.tscn')
        nodes.append(f'[node name="{n}" parent="Ground" instance=ExtResource("{i}")]\n')
    for group,scene,sub,p,R,dist in INST:
        i=ext(f'res://scenes/{sub}/{scene}.tscn'); counter[scene]=counter.get(scene,0)+1
        if dist is None and group=='Props': dist=110 if scene.startswith(('car','van','fountain','market')) else 75
        s=f'[node name="{scene}_{counter[scene]}" parent="{group}" instance=ExtResource("{i}")]\ntransform = {T(R,p)}\n'
        if dist: s+=f'metadata/draw_distance = {float(dist)}\n'
        nodes.append(s)
    subs=['[sub_resource type="ProceduralSkyMaterial" id="sky_mat"]\nsky_top_color = Color(0.24, 0.3, 0.38, 1)\nsky_horizon_color = Color(0.66, 0.6, 0.54, 1)\nground_horizon_color = Color(0.55, 0.52, 0.48, 1)\nground_bottom_color = Color(0.18, 0.17, 0.16, 1)\nsun_angle_max = 12.0\n',
     '[sub_resource type="Sky" id="sky"]\nsky_material = SubResource("sky_mat")\nradiance_size = 2\n',
     '[sub_resource type="Environment" id="env"]\nbackground_mode = 2\nsky = SubResource("sky")\nambient_light_source = 3\nambient_light_energy = 0.9\ntonemap_mode = 2\nfog_enabled = true\nfog_light_color = Color(0.55, 0.55, 0.56, 1)\nfog_density = 0.0065\nfog_sky_affect = 0.25\nadjustment_enabled = true\nadjustment_saturation = 0.88\n']
    tex=ext('res://textures/smoke.png','Texture2D')
    subs.append(f'[sub_resource type="StandardMaterial3D" id="smoke_mat"]\ntransparency = 1\nshading_mode = 0\nvertex_color_use_as_albedo = true\nalbedo_texture = ExtResource("{tex}")\nbillboard_mode = 3\nparticles_anim_h_frames = 1\nparticles_anim_v_frames = 1\n')
    subs.append('[sub_resource type="QuadMesh" id="puff"]\nmaterial = SubResource("smoke_mat")\nsize = Vector2(1.6, 1.6)\n')
    subs.append('[sub_resource type="Gradient" id="grad"]\noffsets = PackedFloat32Array(0, 0.15, 1)\ncolors = PackedColorArray(0.2, 0.18, 0.17, 0, 0.14, 0.13, 0.13, 0.6, 0.42, 0.42, 0.43, 0)\n')
    subs.append('[sub_resource type="Curve" id="grow"]\n_data = [Vector2(0, 0.4), 0.0, 0.0, 0, 0, Vector2(1, 1), 0.0, 0.0, 0, 0]\npoint_count = 2\n')
    nodes.append('[node name="WorldEnvironment" type="WorldEnvironment" parent="."]\nenvironment = SubResource("env")\n')
    el,az=math.radians(-34),math.radians(38)
    nodes.append(f'[node name="Sun" type="DirectionalLight3D" parent="."]\ntransform = {T(rot_y(az)@rot_x(el),(0,30,0))}\nlight_color = Color(1, 0.86, 0.7, 1)\nlight_energy = 1.15\nshadow_enabled = true\ndirectional_shadow_mode = 1\ndirectional_shadow_max_distance = 60.0\n')
    for k,(x,z,y) in enumerate(FIRES):
        x+=1.4; z+=1.0
        nodes.append(f'[node name="FireLight{k}" type="OmniLight3D" parent="Effects"]\ntransform = {T(np.eye(3),(x,y+1.2,z))}\nlight_color = Color(1, 0.5, 0.18, 1)\nlight_energy = 2.2\nomni_range = 9.0\ndistance_fade_enabled = true\ndistance_fade_begin = 40.0\n')
        nodes.append(f'[node name="Smoke{k}" type="CPUParticles3D" parent="Effects"]\ntransform = {T(np.eye(3),(x,y+1.0,z))}\namount = 22\nlifetime = 7.0\npreprocess = 7.0\nmesh = SubResource("puff")\nemission_shape = 1\nemission_sphere_radius = 0.4\ndirection = Vector3(0.25, 1, 0.1)\nspread = 9.0\ngravity = Vector3(0.12, 0.05, 0)\ninitial_velocity_min = 0.9\ninitial_velocity_max = 1.5\nscale_amount_min = 1.0\nscale_amount_max = 2.2\nscale_amount_curve = SubResource("grow")\ncolor_ramp = SubResource("grad")\nvisibility_aabb = AABB(-6, -2, -6, 14, 18, 14)\n')
    sc=ext('res://scripts/scatter.gd','Script'); cs=ext('res://scripts/city.gd','Script')
    nodes.append(f'[node name="Scatter" type="Node3D" parent="."]\nscript = ExtResource("{sc}")\n')
    head=f'[gd_scene load_steps={len(exts)+len(subs)+1} format=3]\n\n'
    head+=''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for p,(i,t) in exts.items())
    open(f'{ROOT}/scenes/city.tscn','w').write(head+'\n'+'\n'.join(subs)+f'\n[node name="City" type="Node3D"]\nscript = ExtResource("{cs}")\n\n'+'\n'.join(nodes))

    open(f'{ROOT}/scripts/city.gd','w').write('''extends Node3D
## Shares one material resource per material name across all GLB models
## (fewer state changes on mobile) and applies per-object draw distances.

var _cache := {}

func _ready() -> void:
	_process_node(self, 0.0)

func _process_node(node: Node, draw_distance: float) -> void:
	if node.has_meta("draw_distance"):
		draw_distance = node.get_meta("draw_distance")
	if node is MeshInstance3D and node.mesh:
		for i in node.mesh.get_surface_count():
			var src: Material = node.mesh.surface_get_material(i)
			if src == null:
				continue
			var shared := _shared_material(src.resource_name)
			if shared:
				node.set_surface_override_material(i, shared)
		if draw_distance > 0.0:
			node.visibility_range_end = draw_distance
			node.visibility_range_end_margin = 6.0
	for child in node.get_children():
		_process_node(child, draw_distance)

func _shared_material(mat_name: String) -> Material:
	if not _cache.has(mat_name):
		var path := "res://materials/%s.tres" % mat_name
		_cache[mat_name] = load(path) if ResourceLoader.exists(path) else null
	return _cache[mat_name]
''')
    open(f'{ROOT}/scripts/scatter.gd','w').write('''extends Node3D
## Builds grass / flowers / debris as chunked MultiMeshes from data/scatter.json.

const DATA := "res://data/scatter.json"
const CHUNK := 30.0
const DISTANCE := {"grass_tuft": 38.0, "flowers": 38.0, "debris": 34.0}

func _ready() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	for kind in data:
		var mesh := _find_mesh(load("res://models/nature/%s.glb" % kind).instantiate())
		if mesh == null:
			continue
		var cells := {}
		for item in data[kind]:
			var key := Vector2i(floori(item[0] / CHUNK), floori(item[2] / CHUNK))
			if not cells.has(key):
				cells[key] = []
			cells[key].append(item)
		for key in cells:
			_add_chunk(kind, mesh, key, cells[key])

func _add_chunk(kind: String, mesh: Mesh, key: Vector2i, items: Array) -> void:
	var origin := Vector3((key.x + 0.5) * CHUNK, 0.0, (key.y + 0.5) * CHUNK)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = items.size()
	for i in items.size():
		var it: Array = items[i]
		var basis := Basis(Vector3.UP, it[3]).scaled(Vector3.ONE * it[4])
		mm.set_instance_transform(i, Transform3D(basis, Vector3(it[0], it[1], it[2]) - origin))
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	node.position = origin
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visibility_range_end = DISTANCE.get(kind, 40.0) + CHUNK * 0.5
	add_child(node)

func _find_mesh(root: Node) -> Mesh:
	var found: Mesh = null
	var stack: Array[Node] = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is MeshInstance3D:
			found = n.mesh
			break
		stack.append_array(n.get_children())
	root.free()
	return found
''')
    open(f'{ROOT}/scripts/inspect_camera.gd','w').write('''extends Camera3D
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
''')
    open(f'{ROOT}/scenes/preview.tscn','w').write(f'''[gd_scene load_steps=3 format=3]

[ext_resource type="PackedScene" path="res://scenes/city.tscn" id="c"]
[ext_resource type="Script" path="res://scripts/inspect_camera.gd" id="s"]

[node name="Preview" type="Node3D"]

[node name="City" parent="." instance=ExtResource("c")]

[node name="InspectCamera" type="Camera3D" parent="."]
transform = {T(rot_y(.25)@rot_x(-.05),(6,1.75,30))}
fov = 72.0
far = 450.0
current = true
script = ExtResource("s")
''')
    open(f'{ROOT}/project.godot','w').write('''config_version=5

[application]

config/name="Orc Siege City"
run/main_scene="res://scenes/preview.tscn"
config/features=PackedStringArray("4.3", "Mobile")

[display]

window/size/viewport_width=1280
window/size/viewport_height=720
window/stretch/mode="canvas_items"
window/stretch/aspect="expand"
window/handheld/orientation=4

[input_devices]

pointing/emulate_mouse_from_touch=false

[rendering]

renderer/rendering_method="mobile"
textures/vram_compression/import_etc2_astc=true
occlusion_culling/use_occlusion_culling=true
lights_and_shadows/directional_shadow/size=2048
lights_and_shadows/directional_shadow/soft_shadow_filter_quality=1
anti_aliasing/quality/msaa_3d=1
''')
