# Bambu + cordao da Nezuko em atlas proprio (perneiras e sandalias ficaram de fora a pedido do Netin)
import bpy, bmesh, math
from mathutils import Vector
ns = bpy.app.driver_namespace
exec(compile(open(ns["nz_lib"], encoding="utf-8").read(), "nz_lib", "exec"))
def recalc(ob, paths=()):
    """normais para fora: a parte fechada pelo Blender; tubos abertos (tiras) medindo contra a sua linha central"""
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me); il = bm.faces.layers.int["isl"]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for (isl, path) in paths:
        fs = [f for f in bm.faces if f[il] == isl]
        sc = sum(f.normal.dot(f.calc_center_median() - _near_on_path(f.calc_center_median(), path)) * f.calc_area() for f in fs)
        if sc < 0:
            for f in fs: f.normal_flip()
    bm.to_mesh(me); bm.free(); me.update()
# --- bambu: tubo ao longo de x na frente da boca, com nos; pontas ocas
ZB_, YB, RB_ = 4.40, 0.692, 0.088
def rb(x): return RB_ + sum(0.011 * math.exp(-((x - xn) / 0.022) ** 2) for xn in (-0.36, 0.36))
xs = sorted(set([round(lerp(-0.64, 0.64, i / 16), 4) for i in range(17)] + [round(xn + d, 4) for xn in (-0.36, 0.36) for d in (-0.05, -0.025, 0.0, 0.025, 0.05)]))
path = [Vector((x, YB, ZB_)) for x in xs]
B = Builder(); P, UV, _ = sweep(path, lambda i, a: (rb(xs[i]), rb(xs[i])), 12); side = B.grid(P, UV, True)
for (row, x, sg) in ((side[0], xs[0], -1), (side[-1], xs[-1], 1)):
    inner = [B.bm.verts.new((x, YB + 0.62 * (v.co.y - YB), ZB_ + 0.62 * (v.co.z - ZB_))) for v in row]
    isl = B.n_isl; B.n_isl += 1; n = len(row); cu = 2.0 + (2 if sg > 0 else 0)
    uvo = [(cu + 0.6 * math.cos(2 * math.pi * k / n), 0.6 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    uvi = [(cu + 0.38 * math.cos(2 * math.pi * k / n), 0.38 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for j in range(n):
        q = [(row[j], uvo[j]), (row[(j + 1) % n], uvo[(j + 1) % n]), (inner[(j + 1) % n], uvi[(j + 1) % n]), (inner[j], uvi[j])]
        f = B.bm.faces.new([v for v, _ in q]); f[B.isl] = isl
        for lp, (_, uv) in zip(f.loops, q): lp[B.pat].uv = uv
    B.fan(inner, (x - sg * 0.03, YB, ZB_), uvi, (cu, 0.0))
bam = to_object(B, "Nz_Bambu"); recalc(bam)
# --- cordao: fita vermelha das pontas do bambu, contornando a cabeca por tras
RC = 0.622
def tang(px, py):
    d = math.hypot(px, py); phi = math.atan2(py, px); return phi - math.acos(RC / d), phi + math.acos(RC / d)
a_r = tang(0.60, YB)[0]; a_l = tang(-0.60, YB)[1]
p0 = Vector((0.60, YB - 0.01, ZB_)); pr = Vector((RC * math.cos(a_r), RC * math.sin(a_r), ZB_)); pts = [p0.lerp(pr, i / 3) for i in range(3)]
a1 = a_l - 2 * math.pi
for i in range(0, 37):
    a = lerp(a_r, a1, i / 36); pts.append(Vector((RC * math.cos(a), RC * math.sin(a), ZB_ + 0.01 * math.sin(math.pi * i / 36))))
end = Vector((-0.60, YB - 0.01, ZB_)); pl = pts[-1]; pts += [pl.lerp(end, i / 3) for i in range(1, 4)]
B = Builder(); P, UV, _ = sweep(pts, lambda i, a: (0.032, 0.016), 6); B.grid(P, UV, True)
cord = to_object(B, "Nz_Cordao"); orient(cord, [tuple(p) for p in pts])
OBJS = [bam, cord]
K, LIN = pack(OBJS)
for ob in OBJS: finish(ob, 0.0, LIN)
for ob in OBJS: attach(ob, "Head"); clean_attrs(ob)
ns["nz_bambu_atlas"] = dict(K=K, LIN=LIN)
print("\n".join(report(o) for o in OBJS)); print("atlas bambu %.1f px/stud forro %s" % (K, LIN))
