# Pecas entrando umas nas outras (na pose de descanso): vertices de uma peca dentro de outra, medidos por raio
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get()
obs = [o for o in bpy.data.collections["Nezuko"].all_objects if o.type == 'MESH']
def data(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); M = o.matrix_world
    V = [M @ v.co for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]; oe.to_mesh_clear(); return V, F
D = {o.name: data(o) for o in obs}; T = {n: BVHTree.FromPolygons(V, F) for n, (V, F) in D.items()}
def inside(t, p):
    n = 0; q = p.copy(); d = Vector((0.0123, 0.0071, 1.0)).normalized()
    for _ in range(40):
        h = t.ray_cast(q, d, 50.0)
        if h[0] is None: break
        n += 1; q = h[0] + d * 1e-4
    return n % 2 == 1
for a in obs:
    for b in obs:
        if a is b: continue
        Va = D[a.name][0]; cnt = 0; worst = 0.0
        for p in Va[::2]:
            if inside(T[b.name], p):
                cnt += 1; loc = T[b.name].find_nearest(p); worst = max(worst, loc[3] if loc[0] else 0)
        if cnt: print("ENTRA: %s dentro de %s: %d verts, fundo %.3f" % (a.name, b.name, cnt, worst))
print("clip ok")
