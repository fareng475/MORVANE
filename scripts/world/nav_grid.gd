class_name NavGrid
extends RefCounted
## A* over the pre-baked walkable grid (data/nav_grid.txt, made by tools/gen_nav_grid.py).

var cell_size := 0.5
var cells := 0
var origin := -95.0
var astar := AStarGrid2D.new()
var _walk := PackedByteArray()

func load_from(path: String) -> bool:
	if not FileAccess.file_exists(path):
		push_warning("NavGrid: file not found: " + path)
		return false
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return false
	var head := f.get_line().split(" ")
	if head.size() < 3:
		return false
	cell_size = float(head[0])
	cells = int(head[1])
	origin = float(head[2])
	_walk.resize(cells * cells)
	for z in cells:
		var row := f.get_line().to_utf8_buffer()
		for x in cells:
			_walk[z * cells + x] = 1 if (x < row.size() and row[x] == 46) else 0   # 46 = '.'
	astar.size = Vector2i(cells, cells)
	astar.cell_size = Vector2(cell_size, cell_size)
	astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	astar.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	astar.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	astar.update()
	for z in cells:
		for x in cells:
			if _walk[z * cells + x] == 0:
				astar.set_point_solid(Vector2i(x, z), true)
	return true

func world_to_cell(p: Vector3) -> Vector2i:
	return Vector2i(floori((p.x - origin) / cell_size), floori((p.z - origin) / cell_size))

func cell_to_world(c: Vector2i) -> Vector3:
	return Vector3(origin + (c.x + 0.5) * cell_size, 0.0, origin + (c.y + 0.5) * cell_size)

func is_walkable(c: Vector2i) -> bool:
	return c.x >= 0 and c.y >= 0 and c.x < cells and c.y < cells and _walk[c.y * cells + c.x] == 1

func nearest_walkable(c: Vector2i, max_radius: int = 14) -> Vector2i:
	if is_walkable(c):
		return c
	for r in range(1, max_radius + 1):
		for dx in range(-r, r + 1):
			for dz in range(-r, r + 1):
				if maxi(absi(dx), absi(dz)) != r:
					continue
				var n := Vector2i(c.x + dx, c.y + dz)
				if is_walkable(n):
					return n
	return Vector2i(-1, -1)

## Returns smoothed world-space waypoints (empty if no route).
func find_path(from_w: Vector3, to_w: Vector3) -> PackedVector3Array:
	var out := PackedVector3Array()
	if cells == 0:
		return out
	var a := nearest_walkable(world_to_cell(from_w))
	var b := nearest_walkable(world_to_cell(to_w))
	if a.x < 0 or b.x < 0:
		return out
	var ids: Array[Vector2i] = astar.get_id_path(a, b)
	if ids.size() < 2:
		if ids.size() == 1:
			out.append(cell_to_world(ids[0]))
		return out
	var i := 0
	while i < ids.size() - 1:
		var j := mini(ids.size() - 1, i + 24)
		while j > i + 1 and not _line_clear(ids[i], ids[j]):
			j -= 1
		out.append(cell_to_world(ids[j]))
		i = j
	return out

func _line_clear(a: Vector2i, b: Vector2i) -> bool:
	var d := Vector2(b - a)
	var n := int(ceil(d.length() * 2.0))
	if n == 0:
		return true
	for k in range(n + 1):
		var p := Vector2(a) + d * (float(k) / float(n))
		if not is_walkable(Vector2i(roundi(p.x), roundi(p.y))):
			return false
	return true
