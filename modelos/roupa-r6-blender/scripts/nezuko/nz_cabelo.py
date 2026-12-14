# Cabelo da Nezuko: touca na cabeca + franja repartida + mechas da frente + mechas longas das costas (pontas em chama) + laco rosa.
import bpy, bmesh, math, json
from mathutils import Vector
ns = bpy.app.driver_namespace
exec(compile(open(ns["nz_lib"], encoding="utf-8").read(), "nz_lib", "exec"))
D2R = math.pi / 180
def crom(cp, n):
    """curva suave passando pelos pontos de controle (Catmull-Rom), n pontos"""
    cp = [Vector(p) for p in cp]; P = [cp[0]] + cp + [cp[-1]]; L = [0.0]
    for a, b in zip(cp[:-1], cp[1:]): L.append(L[-1] + (b - a).length)
    out = []
    for k in range(n):
        d = L[-1] * k / (n - 1); i = max(j for j in range(len(L) - 1) if L[j] <= d + 1e-9) if d < L[-1] else len(L) - 2
        t = 0 if L[i + 1] == L[i] else (d - L[i]) / (L[i + 1] - L[i]); p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out
def hpt(th, r, z): return (r * math.cos(th * D2R), r * math.sin(th * D2R), z)
B = Builder(); META = []
# --- touca: superficie de revolucao da cabeca afastada OFF, borda encostando na cabeca
prof = []
for z in [4.0 + 0.04 * i for i in range(28)] + [5.118]:
    prof.append((head_r(min(z, 5.117)) if z < 5.118 else 0.0, z))
S = [0.0]
for a, b in zip(prof[:-1], prof[1:]): S.append(S[-1] + math.dist(a, b))
def prof_at(s):
    s = min(max(s, 0.0), S[-1]); i = max(j for j in range(len(S) - 1) if S[j] <= s + 1e-12) if s < S[-1] else len(S) - 2
    f = (s - S[i]) / (S[i + 1] - S[i]); (r0, z0), (r1, z1) = prof[i], prof[i + 1]; dr, dz = r1 - r0, z1 - z0; L = math.hypot(dr, dz)
    return (r0 + dr * f, z0 + dz * f, dz / L, -dr / L)
def s_of_z(z):
    for i in range(len(prof) - 1):
        if prof[i][1] <= z <= prof[i + 1][1]: return S[i] + (z - prof[i][1]) / (prof[i + 1][1] - prof[i][1]) * (S[i + 1] - S[i])
    return 0.0
def fringe(phi):
    """altura da borda da franja: pontinhas em ziguezague, repartida no meio, mais compridas nos lados"""
    P = 17.0; q = (phi - 6.0) / P; fr = q - math.floor(q); tip = (1 - abs(2 * fr - 1)) ** 0.55   # tufos largos com vaozinho estreito
    side = sstep(10, 70, phi)
    valley = lerp(4.82, 4.74, side); deep = lerp(4.66, 4.58, side)
    z = lerp(valley, deep, tip)
    z = lerp(4.90, z, sstep(1.0, 6.0, phi))          # risca do meio
    return z
def z_border(th):
    phi = abs(((th - 90) + 180) % 360 - 180)
    zf = fringe(min(phi, 75.0)); zs = 4.40 - 0.24 * sstep(66, 92, phi) - 0.03 * sstep(95, 130, phi)
    return lerp(zf, zs, sstep(62, 80, phi))
def hem_off(th):
    phi = abs(((th - 90) + 180) % 360 - 180); return 0.014 * (1 - sstep(70, 95, phi))
OFF = 0.055; NTH = 104; NR = 14
Pc = []; UVc = []
for i in range(NR):
    row = []; uvr = []; e = (i / (NR - 1)) ** 1.5           # fileiras mais juntas perto da borda (pontas firmes)
    for k in range(NTH + 1):
        th = 90.0 + 360.0 * k / NTH; s0 = s_of_z(z_border(th)); s = lerp(s0, S[-1] - 0.05, e)
        r, z, nr, nz = prof_at(s)
        phi = abs(((th - 90) + 180) % 360 - 180)
        puffy = 0.025 * math.exp(-((z - 4.97) / 0.09) ** 2) * (1 - sstep(60, 110, phi))   # volume na testa
        o = lerp(hem_off(th), OFF + puffy, sstep(0.0, 0.16, s - s0))
        p = ((r + nr * o) * math.cos(th * D2R), (r + nr * o) * math.sin(th * D2R), z + nz * o)
        if k < NTH: row.append(p)
        uvr.append((2 * math.pi * 0.66 * k / NTH, S[-1] - s))
    Pc.append(row); UVc.append(uvr)
cap = B.grid(Pc, UVc, True, skc=-1)
B.fan(cap[-1], (0, 0, 5.118 + OFF), UVc[-1][:-1], (2.0, 0.0), skc=-1)
# --- mechas: tubo achatado ao longo da curva; largura deitada na superficie (cabeca ou costas), ponta fina
def strand(cp, n, wfun, tfun, outfun, u0, chain=-1, seg=6):
    path = crom(cp, n); T = [(path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized() for i in range(n)]
    s = [0.0]
    for a, b in zip(path[:-1], path[1:]): s.append(s[-1] + (b - a).length)
    P = []; widest = 0.0
    for i, p in enumerate(path):
        f = s[i] / s[-1]; o = outfun(p, f); Wd = T[i].cross(o).normalized(); O = Wd.cross(T[i]).normalized()
        w = wfun(f); t = tfun(f); widest = max(widest, w)
        P.append([tuple(p + Wd * (w * math.cos(2 * math.pi * k / seg)) + O * (t * math.sin(2 * math.pi * k / seg))) for k in range(seg)])
    per = math.pi * widest * 1.15
    UV = [[(u0 + per * k / seg, s[i]) for k in range(seg + 1)] for i in range(n)]
    SB = [[s[i]] * seg for i in range(n)]
    V = B.grid(P[:-1], UV[:-1], True, skb=SB[:-1], skc=chain)
    tip = B.fan(V[-1], tuple(path[-1]), UV[-2][:-1], (u0 + per / 2, s[-1]), skc=chain); tip[B.kb] = s[-1]
    META.append(dict(u0=u0, per=per, L=s[-1], chain=chain))
    return path, s
def radial(p, f): v = Vector((p.x, p.y, 0)); return v.normalized() if v.length > 1e-6 else Vector((0, 0, 1))
chains = []
U = 8.0
# mechas da frente: descem pelo lado do rosto e caem na frente do ombro ate o peito
LOCKS = [(40, 0.50, 0.70, 3.05), (22, 0.70, 0.665, 3.20)]
ci = 0
for sg in (1, -1):
    for (th, xe, ye, zt) in LOCKS:
        t2 = 90 - sg * (90 - th) if sg > 0 else 90 + (90 - th)
        thh = th if sg > 0 else 180 - th
        cp = [hpt(thh, 0.58, 4.95), hpt(thh, 0.69, 4.62), hpt(thh, 0.73, 4.30), (sg * xe, ye + 0.07, 4.09), (sg * xe, ye + 0.055, 3.85), (sg * xe, ye + 0.055, 3.45), (sg * xe, ye + 0.055, zt)]
        def lock_out(p, f):
            return radial(p, f).lerp(Vector((0, 1, 0)), sstep(4.25, 3.95, p.z) if p.z < 4.25 else 0.0).normalized()
        path, s = strand(cp, 18, lambda f: 0.12 * (0.75 + 0.35 * math.sin(math.pi * min(f * 1.3, 1.0))) * (1 - f ** 4) + 0.012, lambda f: 0.042 * (1 - 0.7 * f ** 3), lock_out, U, chain=ci)
        s0 = next(s[i] for i, p in enumerate(path) if p.z < 4.10); js = [lerp(s0, s[-1], j / 3) for j in range(4)]
        chains.append(("Mecha_Frente_%s%d" % ("D" if sg > 0 else "E", LOCKS.index((th, xe, ye, zt)) + 1), path, s, js)); ci += 1; U += 1.5
# mechas das costas: duas camadas, ate o quadril, pontas de comprimentos diferentes (chama)
BACK = []
for j in range(7): BACK.append((lerp(-0.80, 0.80, j / 6), -0.735, 0.165, [2.05, 1.80, 1.95, 1.72, 1.92, 1.78, 2.08][j]))
for j in range(6): BACK.append((lerp(-0.67, 0.67, j / 5), -0.815, 0.17, [1.92, 2.10, 1.85, 1.88, 2.12, 1.95][j]))
for (xh, yh, w, zt) in BACK:
    th = 270 + (xh / 0.95) * 62
    sway = 0.035 * math.sin(xh * 9.0 + 1.3)
    yb = yh - 0.035; cp = [hpt(th, 0.55, 4.62), hpt(th, 0.67, 4.30), (xh * 0.98, yb, 4.0), (xh, yb, 3.6), (xh, yb, 3.0), (xh, yb, 2.5), (xh, yb, zt)]          # cai reto, sem curva
    def back_out(p, f): return radial(p, f).lerp(Vector((0, -1, 0)), sstep(4.25, 3.95, p.z)).normalized()
    path, s = strand(cp, 22, lambda f: w * (0.55 + 0.45 * sstep(0.0, 0.25, f)) * (1 - 0.92 * sstep(0.72, 1.0, f)) + 0.008, lambda f: 0.048 * (1 - 0.8 * sstep(0.75, 1.0, f)) + 0.004, back_out, U, chain=ci)
    s0 = next(s[i] for i, p in enumerate(path) if p.z < 3.95); js = [lerp(s0, s[-1], j / 5) for j in range(6)]
    chains.append(("Mecha_Costas_%02d" % (len(chains) - 3), path, s, js)); ci += 1; U += 1.5
hair = to_object(B, "Nz_Cabelo")
me = hair.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
# --- laco rosa: do lado esquerdo dela (-x), em cima da touca. Duas orelhas fofinhas, duas pontas e o no
B = Builder()
BS = 1.45; th = 188; c = Vector(hpt(th, 0.665, 4.90)); out = radial(c, 0); up = Vector((0, 0, 1)); tg = up.cross(out).normalized()
def lobe(dirv, L, wf, tf, u0, seg=8, n=12):
    dirv = dirv.normalized(); Wd = out.cross(dirv).normalized(); P = []; s = [0.0]
    pts = [c + dirv * (L * k / (n - 1)) + out * (0.012 * math.sin(math.pi * k / (n - 1))) for k in range(n)]
    for a, b in zip(pts[:-1], pts[1:]): s.append(s[-1] + (b - a).length)
    for k, p in enumerate(pts[:-1]):
        f = k / (n - 1); w = wf(f); t = tf(f)
        P.append([tuple(p + Wd * (w * math.cos(2 * math.pi * j / seg)) + out * (t * math.sin(2 * math.pi * j / seg))) for j in range(seg)])
    per = math.pi * 0.1
    UV = [[(u0 + per * j / seg, s[k]) for j in range(seg + 1)] for k in range(n - 1)]
    V = B.grid(P, UV, True); B.fan(V[-1], tuple(pts[-1]), UV[-1][:-1], (u0 + per / 2, s[-1]))
for k, dv in enumerate(((up * 0.5 + tg * 0.9), (up * 0.5 - tg * 0.9))):
    lobe(dv + out * 0.3, 0.20 * BS, lambda f: BS * (0.022 + 0.075 * sstep(0.0, 0.7, f)) * (math.sqrt(max(0.0, 1 - ((f - 0.7) / 0.3) ** 2)) if f > 0.7 else 1.0), lambda f: BS * (0.016 + 0.010 * math.sin(math.pi * f)), 0.5 * k)
for k, dv in enumerate(((-up * 0.9 + tg * 0.45), (-up * 0.9 - tg * 0.30))):
    lobe(dv, BS * (0.17 - 0.03 * k), lambda f: BS * (0.020 + 0.016 * f), lambda f: 0.012, 1.2 + 0.5 * k)
lobe(out, 0.04, lambda f: BS * 0.042, lambda f: BS * 0.032, 2.4)
bow = to_object(B, "Nz_Laco")
me = bow.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
K, LIN = pack([hair, bow])
for ob in (hair, bow): finish(ob, 0.0, LIN)
attach(bow, "Head")
rch = []
for (nm, path, s, js) in chains:
    def at_s(q):
        for i in range(len(s) - 1):
            if s[i] <= q <= s[i + 1] + 1e-9: return tuple(path[i].lerp(path[i + 1], (q - s[i]) / max(s[i + 1] - s[i], 1e-9)))
        return tuple(path[-1])
    rch.append((nm, [at_s(q) for q in js], 0.0, js, False))
# correntes de tamanhos diferentes: frente 3 ossos, costas 5. A biblioteca usa um numero so; frente ganha juntas repetidas
nb = 5
rch = [(n, j if len(j) == 6 else [j[0], j[1], j[2], j[3]] + [j[3]] * 0, 0.0, js, False) for (n, j, _, js, _) in rch]
fix = []
for (n, j, t, js, cl) in rch:
    if len(js) == 4:
        js2 = [js[0], lerp(js[0], js[1], 0.5), js[1], lerp(js[1], js[2], 0.5), js[2], js[3]]
        path, s = next((p, ss) for (nn, p, ss, _) in chains if nn == n)
        def at_s(q, path=path, s=s):
            for i in range(len(s) - 1):
                if s[i] <= q <= s[i + 1] + 1e-9: return tuple(path[i].lerp(path[i + 1], (q - s[i]) / max(s[i + 1] - s[i], 1e-9)))
            return tuple(path[-1])
        fix.append((n, [at_s(q) for q in js2], t, js2, cl))
    else: fix.append((n, j, t, js, cl))
rig(hair, "Head", fix, (0, -0.3, 4.6), "strand", nb)
for ob in (hair, bow): clean_attrs(ob)
ns["nz_cabelo_meta"] = json.dumps(dict(META=META, K=K, LIN=LIN, chains=[c[0] for c in fix]))
print(report(hair)); print(report(bow)); print("atlas cabelo %.1f px/stud forro %s | mechas: %d" % (K, LIN, len(META)))
