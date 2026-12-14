# Perneiras fofas pretas (com meia branca embaixo), sandalias (sola + tira), bambu e cordao vermelho.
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
# --- perneira + meia: um tubo so, de z 0.005 a 0.92 (a ponta de cima fica escondida na saia, a de baixo na sandalia)
NT = 32
def puff(z):
    if z < 0.15: return 0.012
    if z > 0.86: return 0.012 + 0.03 * (1 - sstep(0.86, 0.92, z))
    return 0.014 + 0.042 * abs(math.sin(math.pi * (z - 0.15) / 0.2367)) ** 0.75   # 3 rolinhos
def warmer(name, s):
    B = Builder(); zs = [0.92 - 0.04 * i for i in range(23)] + [0.005]
    ts = [k / NT for k in range(NT)]
    def p(z, t):
        g = puff(z); q = RR(-0.007, 0.996 + g, -(0.507 + g), 0.525 + g, 0.13 + 0.5 * g).at(t); return (s * q[0], q[1], z)
    P = [[p(z, t) for t in ts] for z in zs]; pr = RR(0.008, 1.01, -0.52, 0.54, 0.14).P
    UV = [[((k / NT) * pr, 1.0 - z) for k in range(NT + 1)] for z in zs]
    B.grid(P, UV, True); ob = to_object(B, name); orient(ob, [(s * 0.5, 0, -1), (s * 0.5, 0, 2)]); return ob
def sandal(name, s):
    B = Builder()
    rr = lambda k: RR(0.5 - 0.47 * k, 0.5 + 0.47 * k, 0.025 - 0.585 * k, 0.025 + 0.585 * k, 0.24 * k)
    N = 32; ts = [k / N for k in range(N)]
    def pt(k, t, z): q = rr(k).at(t); return (s * q[0], q[1], z)
    zs = [0.012, -0.015, -0.045, -0.075]
    P = [[pt(1.0, t, z) for t in ts] for z in zs]; per = rr(1.0).P
    side = B.grid(P, [[((k / N) * per, 0.2 - z) for k in range(N + 1)] for z in zs], True)
    for (z, row, top) in ((0.012, side[0], True), (-0.075, side[-1], False)):
        dv = 0.0 if top else 1.5
        rings = [row]; uvr = [[(3.5 + s * q[0], q[1] + dv) for q in P[0 if top else -1]]]
        for k in (0.7, 0.4):
            pts = [pt(k, t, z) for t in ts]; rings.append([B.bm.verts.new(q) for q in pts]); uvr.append([(3.5 + s * q[0], q[1] + dv) for q in pts])
        isl = B.n_isl; B.n_isl += 1
        for a in range(len(rings) - 1):
            for j in range(N):
                q = [(rings[a][j], uvr[a][j]), (rings[a][(j + 1) % N], uvr[a][(j + 1) % N]), (rings[a + 1][(j + 1) % N], uvr[a + 1][(j + 1) % N]), (rings[a + 1][j], uvr[a + 1][j])]
                f = B.bm.faces.new([v for v, _ in q]); f[B.isl] = isl
                for lp, (_, uv) in zip(f.loops, q): lp[B.pat].uv = uv
        B.fan(rings[-1], (s * 0.5, 0.025, z), uvr[-1], (3.5 + s * 0.5, 0.025 + dv))
    def strap(pts, uoff):
        path = [Vector((s * q[0], q[1], q[2])) for q in pts]
        P2, UV2, _ = sweep(path, lambda i, a: (0.024, 0.036), 6); isl = B.n_isl
        B.grid(P2, [[(u + uoff, v + 6.0) for (u, v) in r] for r in UV2], True)
        return (isl, path)
    straps = [strap([(0.5, 0.40, -0.005), (0.5, 0.50, 0.05), (0.5, 0.566, 0.12), (0.72, 0.566, 0.125), (0.92, 0.55, 0.10), (1.03, 0.42, 0.06), (1.035, 0.22, 0.02), (1.02, 0.10, -0.005)], 6.0),
              strap([(0.5, 0.566, 0.12), (0.30, 0.566, 0.115), (0.12, 0.562, 0.08), (0.05, 0.555, 0.035), (0.05, 0.52, -0.005)], 7.0)]
    ob = to_object(B, name); recalc(ob, straps); return ob
wr = warmer("Nz_Perneira_Direita", 1); wl = warmer("Nz_Perneira_Esquerda", -1)
sr = sandal("Nz_Sandalia_Direita", 1); sl = sandal("Nz_Sandalia_Esquerda", -1)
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
OBJS = [wr, wl, sr, sl, bam, cord]
K, LIN = pack(OBJS)
for ob in OBJS: finish(ob, 0.0, LIN)
for ob, limb in ((wr, "Right Leg"), (wl, "Left Leg"), (sr, "Right Leg"), (sl, "Left Leg"), (bam, "Head"), (cord, "Head")): attach(ob, limb); clean_attrs(ob)
ns["nz_acess_atlas"] = dict(K=K, LIN=LIN)
print("\n".join(report(o) for o in OBJS)); print("atlas acessorios %.1f px/stud forro %s" % (K, LIN))
