# Quimono rosa da Nezuko, versao sem haori: tronco com ombro fechado ate o pescoco, mangas proprias (sino suave) e saia em duas metades.
import bpy, math
ns = bpy.app.driver_namespace
exec(compile(open(ns["nz_lib"], encoding="utf-8").read(), "nz_lib", "exec"))
HW, HD, R = 1.020, 0.530, 0.05          # a quina reta do corpo do Roblox fica por dentro da quina redonda da roupa
Z_TOP, Z_SEAM, Z_HEM = 3.98, 1.96, 0.62
FL = 0.075
def f_of(z): return min(max((Z_SEAM - z) / (Z_SEAM - Z_HEM), 0.0), 1.0)
def ring_at(z, inset=0.0):
    f = f_of(z); hw = HW + 0.012 * sstep(2.35, 2.0, z) + FL * f - inset; hd = HD + 0.025 * sstep(2.35, 2.0, z) + FL * f - inset   # folguinha na cintura: a perna e mais funda que o tronco
    return RR(-hw, hw, -hd, hd, R + 0.04 * f)
def V(z): return 4.0 - z
NT = 68; ts = [k / NT for k in range(NT)]
import bmesh
def weld(ob):                                           # junta os vertices da emenda (a UV continua separada em ilhas)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(ob.data); bm.free()
PREF = RR(-HW, HW, -HD, HD, R).P
def arc_uv(P, u_of_t, v_start_row, v0, sign):
    """V por comprimento de arco, coluna por coluna, a partir da linha v_start_row (que tem V = v0)"""
    n = len(P); UV = [[None] * (len(ts) + 1) for _ in range(n)]
    for j in range(len(ts) + 1):
        jj = j % len(ts); acc = v0; UV[v_start_row][j] = (u_of_t(j), v0)
        for i in range(v_start_row - 1, -1, -1):
            acc += sign * math.dist(P[i][jj], P[i + 1][jj]); UV[i][j] = (u_of_t(j), acc)
    return UV
# ---------- tronco: ombro arredondado ate o pescoco + tubo
RHO = 0.045; ZC = 3.985; NECK = (0.40, 0.30, 0.28); ZN = 4.026
yoke = []                                               # de dentro (pescoco) para fora
for k in range(6):
    s = k / 5.0; d = RHO; hw = lerp(NECK[0], HW - d, s); hd = lerp(NECK[1], HD - d, s); r = lerp(NECK[2], max(0.03, R - d), s)
    yoke.append((RR(-hw, hw, -hd, hd, r), lerp(ZN, ZC + RHO, s ** 0.5)))
for k in range(1, 6):
    th = math.pi / 2 * (1 - k / 5.0); d = RHO * (1 - math.cos(th))
    yoke.append((RR(-(HW - d), HW - d, -(HD - d), HD - d, max(0.03, R - d)), ZC + RHO * math.sin(th)))
zs = [3.98, 3.75, 3.5, 3.25, 3.0, 2.75, 2.5, 2.25, 2.04, Z_SEAM]
flat = [[(rr.at(t)[0], rr.at(t)[1], z) for t in ts] for rr, z in yoke[:6]]
rows = [[(rr.at(t)[0], rr.at(t)[1], z) for t in ts] for rr, z in yoke[5:-1]]
rows += [[(ring_at(z, 0.008 if z <= Z_SEAM + 1e-6 else 0.0).at(t)[0], ring_at(z, 0.008 if z <= Z_SEAM + 1e-6 else 0.0).at(t)[1], z) for t in ts] for z in zs]
ny = len(yoke[5:-1])
UV = arc_uv(rows, lambda j: (ts[j] if j < len(ts) else 1.0) * PREF, ny, V(3.98), -1)
for i in range(ny, len(rows)):
    for j in range(len(ts) + 1): UV[i][j] = ((ts[j] if j < len(ts) else 1.0) * PREF, V(rows[i][0][2]))
B = Builder(); B.grid(rows, UV, True)
B.grid(flat, [[(20.0 + p[0], p[1]) for p in r_] + [(20.0 + r_[0][0], r_[0][1])] for r_ in flat], True)   # topo plano: estampa sem espremer
top = to_object(B, "Nz_Quimono_Torso"); weld(top)
# ---------- mangas: caixa arredondada no ombro que abre um pouco em sino ate o pulso
ZS, ZH, RS = 3.99, 2.15, 0.05
def sleeve(name, sg):
    def ring_s(s, inset=0.0):
        f = max(0.0, min(1.0, s)) ** 1.8
        xi, xo = 0.975 + inset, 2.025 + 0.14 * f - inset; hy = 0.525 + 0.29 * f - inset; r = 0.04 + 0.21 * f - inset
        x0, x1 = (xi, xo) if sg > 0 else (-xo, -xi)
        return RR(x0, x1, -hy, hy, max(0.02, r))
    HY = 0.815
    def hem_z(y): return ZH + 0.16 * (abs(y) / HY) ** 3.5          # barra em curva: as pontas da frente e de tras sobem (petala)
    def ring(z, inset=0.0): return ring_s((ZS - z) / (ZS - ZH), inset)
    cap = []
    for k in range(5):
        s = k / 4.0; a = ring_s(0.0); cx = 1.5 * sg
        hw = lerp(0.10, (a.x1 - a.x0) / 2 - RS, s); hd = lerp(0.08, 0.525 - RS, s)
        cap.append((RR(cx - hw, cx + hw, -hd, hd, max(0.02, lerp(0.07, 0.04 - RS, s))), ZS + RS))
    for k in range(1, 5):
        th = math.pi / 2 * (1 - k / 4.0); d = RS * (1 - math.cos(th)); cap.append((ring_s(0.0, d), ZS + RS * math.sin(th)))
    bot = ring_s(1.0); hz = [hem_z(bot.at(t)[1]) for t in ts]
    flat = [[(rr.at(t)[0], rr.at(t)[1], z) for t in ts] for rr, z in cap[:5]]
    rows = [[(rr.at(t)[0], rr.at(t)[1], z) for t in ts] for rr, z in cap[4:-1]]
    for k in range(10):
        s = k / 9; rr = ring_s(s); rows.append([(rr.at(t)[0], rr.at(t)[1], ZS - s * (ZS - hz[j])) for j, t in enumerate(ts)])
    P0 = ring_s(0.0).P; nc = len(cap[4:-1])
    UV = arc_uv(rows, lambda j: (ts[j] if j < len(ts) else 1.0) * P0, nc, 0.0, -1)
    for i in range(nc + 1, len(rows)):
        for j in range(len(ts) + 1):
            jj = j % len(ts); UV[i][j] = (UV[i - 1][j][0], UV[i - 1][j][1] + math.dist(rows[i][jj], rows[i - 1][jj]))
    B = Builder(); Vv = B.grid(rows, UV, True, ska=[ts[:] for _ in rows], skb=[[p[2] for p in r_] for r_ in rows])
    fu = [[(20.0 + p[0] - 1.5 * sg, p[1]) for p in r_] + [(20.0 + r_[0][0] - 1.5 * sg, r_[0][1])] for r_ in flat]
    Vf = B.grid(flat, fu, True, ska=[ts[:] for _ in flat], skb=[[9.0] * len(ts) for _ in flat])
    c = sum((Vector(p) for p in flat[0]), Vector()) / len(flat[0]); c.z += 0.0
    B.n_isl -= 1                                         # o miolo fica na mesma ilha do topo (sem borda de textura no meio do ombro)
    cv = B.fan(Vf[0], tuple(c), fu[0][:-1], (20.0 + c.x - 1.5 * sg, c.y), flip=True); cv[B.kb] = 9.0   # topo do ombro: fica no osso Base
    ob = to_object(B, name); weld(ob); return ob, ring
from mathutils import Vector
mr, ring_r = sleeve("Nz_Quimono_Manga_Direita", 1)
ml, ring_l = sleeve("Nz_Quimono_Manga_Esquerda", -1)
# ---------- saia (igual a aprovada antes)
OV = 0.10 / PREF
def skirt(name, t0, t1, n, lift):
    B = Builder(); tt = [lerp(t0, t1, k / n) for k in range(n + 1)]
    zz = [2.04, Z_SEAM, 1.75, 1.52, 1.29, 1.06, 0.84, Z_HEM]
    P = []; UVr = []; A = []; Bz = []
    for z in zz:
        rr = ring_at(z, 0.006 if z > Z_SEAM + 1e-6 else 0.0); row = []
        for t in tt:
            x, y, nx, ny_ = rr.at(t); o = lift(t); row.append((x + nx * o, y + ny_ * o, z))
        P.append(row); UVr.append([(t * PREF, V(z)) for t in tt]); A.append(tt[:]); Bz.append([z] * len(tt))
    B.grid(P, UVr, False, ska=A, skb=Bz)
    return to_object(B, name)
sk_r = skirt("Nz_Quimono_Saia_Direita", 0.0, 0.5, 34, lambda t: 0.0)
sk_l = skirt("Nz_Quimono_Saia_Esquerda", 0.5, 1.0 + OV, 36, lambda t: 0.018 * sstep(0.955, 0.99, t))
ALL = [top, mr, ml, sk_r, sk_l]
K, LIN = pack(ALL)
for ob, th in ((top, 0.008), (mr, 0.012), (ml, 0.012), (sk_r, 0.012), (sk_l, 0.012)): finish(ob, th, LIN)
attach(top, "Torso")
JZ = [lerp(1.90, Z_HEM, i / 4) for i in range(5)]
def mids(j): return [j[0] + 0.05] + [(j[i] + j[i + 1]) / 2 for i in range(len(j) - 1)]
def chains_skirt(cts):
    out = []
    for i, t in enumerate(cts):
        js = [(ring_at(z).at(t)[0], ring_at(z).at(t)[1], z) for z in JZ]; out.append(("Saia_%02d" % (i + 1), js, t, mids(JZ), False))
    return out
rig(sk_r, "Right Leg", chains_skirt([0.0, 0.1, 0.2, 0.3, 0.4, 0.5]), (0.5, 0, 1.95), "ring", 4)
rig(sk_l, "Left Leg", chains_skirt([0.5, 0.6, 0.7, 0.8, 0.9, 1.0 + OV]), (-0.5, 0, 1.95), "ring", 4)
MZ = [lerp(3.55, ZH, i / 4) for i in range(5)]
def chains_sleeve(ring):
    cts = [k / 8 for k in range(8)]
    return [("Manga_%02d" % (i + 1), [(ring(z).at(t)[0], ring(z).at(t)[1], z) for z in MZ], t, mids(MZ), True) for i, t in enumerate(cts)]
rig(mr, "Right Arm", chains_sleeve(ring_r), (1.5, 0, 3.7), "ring", 4)
rig(ml, "Left Arm", chains_sleeve(ring_l), (-1.5, 0, 3.7), "ring", 4)
for ob in ALL: clean_attrs(ob)
ns["nz_roupa_atlas"] = dict(K=K, LIN=LIN, PREF=PREF, MANGA_P=ring_r(ZS).P)
print("\n".join(report(o) for o in ALL))
print("atlas quimono: %.1f px/stud, forro em %s, volta do tronco %.3f, volta da manga %.3f" % (K, LIN, PREF, ring_r(ZS).P))
