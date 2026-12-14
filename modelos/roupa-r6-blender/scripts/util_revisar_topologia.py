# Revisao de topologia (so le): quads tortos, faces finas, faixas estreitas, estiramento de UV
import bpy, bmesh, math, numpy as np
from mathutils import Vector
for name in ("Haori_Torso", "Haori_Manga_Direita"):
    ob = bpy.data.objects[name]; me = ob.data
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    fo = bm.loops.layers.float_color.get("Forro") or bm.loops.layers.color.get("Forro")
    uvA = bm.loops.layers.uv["UVMap"]; uvP = bm.loops.layers.uv["Padrao"]
    tw, sl, st = [], [], []
    for f in bm.faces:
        if fo and f.loops[0][fo][0] > 0.5: continue          # so a parte de fora
        v = [l.vert.co for l in f.loops]
        if len(v) == 4:
            n1 = (v[1] - v[0]).cross(v[2] - v[0]); n2 = (v[2] - v[0]).cross(v[3] - v[0])
            if n1.length > 1e-12 and n2.length > 1e-12: tw.append((math.degrees(n1.angle(n2)), f.index))
        e = [(v[i] - v[(i + 1) % len(v)]).length for i in range(len(v))]
        sl.append((min(e) / max(e), f.index, min(e)))
        a3 = f.calc_area(); pa = [l[uvP].uv for l in f.loops]
        a2 = 0.5 * abs(sum(pa[i].x * pa[(i + 1) % len(pa)].y - pa[(i + 1) % len(pa)].x * pa[i].y for i in range(len(pa))))
        if a3 > 1e-9: st.append((a2 * 0.5267 ** 2 / a3, f.index))
    tw.sort(reverse=True); sl.sort()
    tws = np.array([t for t, _ in tw])
    print("%s: faces de fora=%d | quads tortos >10 graus: %d  >25: %d  >45: %d | piores: %s" % (name, len(sl), (tws > 10).sum(), (tws > 25).sum(), (tws > 45).sum(), [(round(t, 1), i) for t, i in tw[:6]]))
    print("   faces finas (lado menor/maior < 0.15): %d | piores: %s" % (sum(1 for r, _, _ in sl if r < 0.15), [(round(r, 3), i, round(m, 4)) for r, i, m in sl[:6]]))
    sa = np.array([s for s, _ in st]); print("   estiramento do xadrez (area no Padrao / area 3D, 1 = perfeito): p1=%.2f p50=%.2f p99=%.2f" % tuple(np.percentile(sa, [1, 50, 99])))
    for t, i in tw[:3]:
        f = bm.faces[i]; c = f.calc_center_median()
        print("   torto %d: centro=(%.3f,%.3f,%.3f) padrao=%s" % (i, c.x, c.y, c.z, [tuple(round(x, 2) for x in l[uvP].uv) for l in f.loops]))
    bm.free()
