# Onde o boneco aparece? Pontos na pele do Torso e das pernas; de cada um, raios para fora em varias direcoes.
# Se um raio escapa sem bater em nada (roupa ou outro membro), aquele ponto fica a mostra.
import bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ns = bpy.app.driver_namespace
dg = bpy.context.evaluated_depsgraph_get()
cloth = [o for o in bpy.data.collections["Nezuko"].all_objects if o.type == 'MESH']
body = [bpy.data.objects[n] for n in ("Head", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg")]
def bvh(o):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); M = o.matrix_world
    t = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); oe.to_mesh_clear(); return t
T = [(o.name, bvh(o)) for o in cloth + body]
dirs = []
for el in (0, 12, 25, 45, 70):
    n = max(1, int(round(16 * math.cos(math.radians(el)))))
    for k in range(n):
        a = 2 * math.pi * k / n; c = math.cos(math.radians(el))
        dirs.append(Vector((c * math.cos(a), c * math.sin(a), math.sin(math.radians(el)))))
dirs.append(Vector((0, 0, 1)))
def hit_any(p, d, skip):
    for n, t in T:
        if n == skip: continue
        if t.ray_cast(p, d, 50.0)[0] is not None: return True
    return False
LIM = ns.get("expo_lims", {"Torso": 1.0, "Left Arm": 2.30, "Right Arm": 2.30, "Left Leg": 0.75, "Right Leg": 0.75}); lims = list(LIM); STEP = ns.get("expo_step", 0.04)
out = {}
for ln in lims:
    o = bpy.data.objects[ln]; pts = [o.matrix_world @ v.co for v in o.data.vertices]
    mn = Vector([min(q[i] for q in pts) for i in range(3)]); mx = Vector([max(q[i] for q in pts) for i in range(3)])
    bad = []
    for ax in range(3):
        for sg in (-1, 1):
            nrm = Vector((0, 0, 0)); nrm[ax] = sg
            if ax == 2 and sg < 0: continue          # embaixo do pe / do tronco: so se ve deitado no chao
            a1, a2 = [i for i in range(3) if i != ax]
            n1 = int((mx[a1] - mn[a1]) / STEP); n2 = int((mx[a2] - mn[a2]) / STEP)
            for i in range(n1 + 1):
                for j in range(n2 + 1):
                    p = Vector((0, 0, 0)); p[ax] = (mx[ax] if sg > 0 else mn[ax]) + sg * 0.003
                    p[a1] = mn[a1] + (mx[a1] - mn[a1]) * (i / n1 if n1 else 0.5); p[a2] = mn[a2] + (mx[a2] - mn[a2]) * (j / n2 if n2 else 0.5)
                    if p.z < LIM[ln]: continue
                    for d in dirs:
                        if d.dot(nrm) < 0.08: continue
                        if not hit_any(p, d, ln):
                            bad.append((tuple(round(c, 3) for c in p), tuple(round(c, 2) for c in d))); break
    out[ln] = bad
    face = {}
    for p, d in bad:
        key = "x%+d" % (1 if p[0] > (mn.x + mx.x) / 2 else -1) if abs(p[0] - mn.x) < 0.01 or abs(p[0] - mx.x) < 0.01 else ("y%+d" % (1 if p[1] > 0 else -1) if abs(abs(p[1]) - max(abs(mn.y), abs(mx.y))) < 0.01 else "z+")
        face.setdefault(key, []).append(p)
    print("%s: %d pontos a mostra" % (ln, len(bad)))
    for k, v in face.items():
        xs = [q[0] for q in v]; ys = [q[1] for q in v]; zs = [q[2] for q in v]
        print("   face %s: %d pts  x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f" % (k, len(v), min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
ns["expo_out"] = out
