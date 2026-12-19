extends Node3D
## Builds grass / flowers / debris as chunked MultiMeshes from data/scatter.json.

const DATA := "res://assets/city/data/scatter.json"
const CHUNK := 30.0
const DISTANCE := {"grass_tuft": 38.0, "flowers": 38.0, "debris": 34.0}

func _ready() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	for kind in data:
		var mesh := _find_mesh(load("res://assets/city/models/nature/%s.glb" % kind).instantiate())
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
