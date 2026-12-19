"""Bakes a walkable grid for Morgath's A* pathfinding from the city's box colliders.
Usage: python3 tools/gen_nav_grid.py   (needs numpy + scipy). Output: data/nav_grid.txt
Line 1: "<cell_size> <cells> <origin>", then one line per z-row, '.' = walkable, '#' = blocked."""
import re, os, numpy as np
from scipy import ndimage
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CITY = os.path.join(ROOT, "assets", "city")
S, HALF = 0.5, 95.0
N = int(2 * HALF / S)

def boxes_of(path):
    t = open(path).read()
    shapes = {m.group(1): [float(x) for x in m.group(2).split(",")]
              for m in re.finditer(r'\[sub_resource type="BoxShape3D" id="(\w+)"\]\nsize = Vector3\(([^)]*)\)', t)}
    out = []
    for m in re.finditer(r'\[node name="\w+" type="CollisionShape3D" parent="[^"]*"\]\n(?:transform = Transform3D\(([^)]*)\)\n)?shape = SubResource\("(\w+)"\)', t):
        tr = [float(x) for x in m.group(1).split(",")] if m.group(1) else [1,0,0,0,1,0,0,0,1,0,0,0]
        if m.group(2) in shapes:
            out.append((tr, shapes[m.group(2)]))
    return out

def mat(tr):
    A = np.eye(4); A[:3, :3] = np.array(tr[:9]).reshape(3, 3); A[:3, 3] = tr[9:]; return A

city = open(os.path.join(CITY, "scenes", "city.tscn")).read()
ext = {i: p for p, i in re.findall(r'\[ext_resource type="PackedScene" path="res://assets/city/([^"]+)" id="(\w+)"\]', city)[:0]}
ext = {m.group(2): m.group(1) for m in re.finditer(r'\[ext_resource type="PackedScene" path="res://assets/city/([^"]+)" id="(\w+)"\]', city)}
occ = np.zeros((N, N), bool); gnd = np.zeros((N, N), bool)   # [x, z]
for m in re.finditer(r'\[node name="\w+" parent="(\w+)" instance=ExtResource\("(\w+)"\)\]\n(?:transform = Transform3D\(([^)]*)\)\n)?', city):
    par, eid, tr = m.groups()
    tr = [float(x) for x in tr.split(",")] if tr else [1,0,0,0,1,0,0,0,1,0,0,0]
    for ctr, sz in boxes_of(os.path.join(CITY, ext[eid])):
        W = mat(tr) @ mat(ctr); hs = np.array(sz) / 2
        cs = [(W @ np.array([sx*hs[0], 0, sz_*hs[2], 1]))[:3] for sx in (-1, 1) for sz_ in (-1, 1)]
        xs = [c[0] for c in cs]; zs = [c[2] for c in cs]
        i0 = max(int((min(xs)+HALF)/S), 0); i1 = min(int((max(xs)+HALF)/S), N-1)
        j0 = max(int((min(zs)+HALF)/S), 0); j1 = min(int((max(zs)+HALF)/S), N-1)
        top = W[1, 3] + hs[1]*abs(W[1, 1]); bot = W[1, 3] - hs[1]*abs(W[1, 1])
        if par == "Ground":
            gnd[i0:i1+1, j0:j1+1] = True
        elif bot < 1.6 and top > 0.5:
            occ[i0:i1+1, j0:j1+1] = True
free = gnd & ~occ
er = ndimage.binary_erosion(free, iterations=2)            # ~1 m clearance for the creature
lab, n = ndimage.label(er)
walk = lab == (np.argmax(ndimage.sum(er, lab, range(1, n+1))) + 1)   # largest connected area only
with open(os.path.join(ROOT, "data", "nav_grid.txt"), "w") as f:
    f.write(f"{S} {N} {-HALF}\n")
    for j in range(N):
        f.write("".join("." if walk[i, j] else "#" for i in range(N)) + "\n")
np.save("/tmp/walk.npy", walk)
print("walkable cells:", int(walk.sum()), "of", N*N)
