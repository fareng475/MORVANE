extends Node3D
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
		var path := "res://assets/city/materials/%s.tres" % mat_name
		_cache[mat_name] = load(path) if ResourceLoader.exists(path) else null
	return _cache[mat_name]
