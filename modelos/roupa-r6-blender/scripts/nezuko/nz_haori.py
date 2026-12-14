# Haori R6 v7: cloth panels with clean quad topology, two UV maps, cloth bones.
#   UV "UVMap"  = unique atlas (bake target, the one Roblox uses)
#   UV "Padrao" = cloth coordinates in checker cells (tiling), continuous over shoulders and corners
import bpy, bmesh, math, os
from mathutils import Vector, kdtree

ns = bpy.app.driver_namespace
W = 1.035; X0 = 0.99; D = 0.57          # mesmo haori do Tanjiro; so um fio mais largo dos lados para o quimono caber
S = (W + D) / 3.0                      # checker cell: half perimeter of the body = 6 cells -> no seam at the sides
ZB = 4.005; H = 0.09; NA = 2.6; NH = 7 # wall top (just above the arm top) and the low shoulder arch
X1 = 2.06; RO = 0.17; RF = 0.17; GT = 0.30
THICK = 0.04
NFB = 5; NFS = 6
L_BODY, A_BODY = 7, 0.0          # hem ripple off (v7: straight bottom)
L_SLV, A_SLV = 5, 0.0
RES = 1024; PAD = 12

def lerp(a, b, t): return a + (b - a) * t
def sstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
def cumlen(pts, closed):
    d = [0.0]
    for i in range(1, len(pts)):
        d.append(d[-1] + math.dist(pts[i], pts[i - 1]))
    return d, d[-1] + (math.dist(pts[0], pts[-1]) if closed else 0.0)
def out_normals(pts, closed):
    n = len(pts); res = []
    for i in range(n):
        a = pts[i - 1] if (i > 0 or closed) else pts[i]
        b = pts[(i + 1) % n] if (i < n - 1 or closed) else pts[i]
        t = Vector((b[0] - a[0], b[1] - a[1]))
        t = t.normalized() if t.length > 1e-9 else Vector((0, 0))
        res.append((-t.y, t.x))
    return res

# ---- shoulder arch, sampled the same way everywhere so the body and the sleeves are the same surface
YN = [math.sin(math.pi / 2 * k / NH) ** (2 / NA) for k in range(NH + 1)]
_M = 2100
_dp = [(D * math.sin(math.pi / 2 * i / _M) ** (2 / NA), H * max(math.cos(math.pi / 2 * i / _M), 0.0) ** (2 / NA)) for i in range(_M + 1)]
_dc, _ = cumlen(_dp, False)
ARCK = [_dc[k * _M // NH] for k in range(NH + 1)]
ARC = ARCK[-1]
NJ = 2 * NH
YSN = [YN[NH - j] if j <= NH else -YN[j - NH] for j in range(NJ + 1)]          # +1 (front) .. -1 (back)
ARCJ = [ARCK[NH - j] if j <= NH else ARCK[j - NH] for j in range(NJ + 1)]      # arc from the ridge
Z_CUFF = ZB - (4.5 * S - ARC)          # igual ao aprovado
Z_HEM = ZB - (6.5 * S - ARC)

def slope(ax):
    return lerp(1.4, 1.0, sstep(0.40, 0.85, ax)) if ax < 0.85 else lerp(1.0, 0.6, sstep(1.20, 2.0, ax))
def zroof(x, y):
    ax = abs(x); v = min(abs(y) / D, 1.0); u = min(max((ax - (X1 - RF)) / RF, 0.0), 1.0)
    return ZB + H * slope(ax) * max(1.0 - (v ** NA + u ** NA), 0.0) ** (1.0 / NA)
def rnd(y, half, r):
    dy = abs(y) - (half - r)
    return 0.0 if (dy <= 0 or r <= 0) else r - math.sqrt(max(r * r - dy * dy, 0.0))

# v7: straight walls (no curl, no ripple) that open a little, in a straight line, so the cloth has room to swing.
def _rows(z0, z1, n): return [lerp(z0, z1, i / n) for i in range(1, n + 1)]
FLARE_D = 0.085; FLARE_W = 0.085; FLARE_X = 0.045; SLV_BAG = 0.0
def d_at(z): return D + FLARE_D * min(max((3.30 - z) / (3.30 - Z_HEM), 0.0), 1.0)            # front/back: same line on body and sleeves
def w_at(z): return W + FLARE_W * min(max((Z_CUFF - z) / (Z_CUFF - Z_HEM), 0.0), 1.0)        # sides: only below the sleeves
#          z      W     D          G     r
BODY = [(ZB, W, D, GT, 0.0), (3.60, W, D, 0.39, 0.0), (3.30, W, D, 0.42, 0.0)]
for _z in _rows(3.30, Z_HEM, 8):
    BODY.append((_z, w_at(_z), d_at(_z), 0.42, 0.0 if _z > Z_CUFF - 0.01 else min(0.10, (Z_CUFF - _z) * 0.4)))   # sharp where the sleeve sits
#           z      x1          b           ro         xin        ri
SLEEVE = [(ZB, X1, D, RO, X0, 0.0), (3.60, X1, D, RO, X0, 0.0), (3.30, X1, D, RO, X0, 0.0)]
for _i, _z in enumerate(_rows(3.30, Z_CUFF, 4)):
    SLEEVE.append((_z, X1 + FLARE_X * (_i + 1) / 4, d_at(_z) + SLV_BAG * (_i + 1) / 4, RO, X0, 0.0))   # manga de quimono: mais funda embaixo

def back_xs(Wd, G, r):
    return ([lerp(Wd - r, G, i / NFB) for i in range(NFB + 1)] + [lerp(G, -G, i / 4) for i in range(1, 4)]
            + [lerp(-G, -(Wd - r), i / NFB) for i in range(NFB + 1)])
def body_ring(row):
    z, Wd, Dd, G, r = row
    pts = [(lerp(G, Wd - r, i / NFB), Dd) for i in range(NFB + 1)]                              # 0..5   front right
    pts += [(Wd - rnd(YSN[j] * Dd, Dd, r), YSN[j] * Dd) for j in range(1, NJ)]                   # 6..18  right side
    pts += [(x, -Dd) for x in back_xs(Wd, G, r)]                                                # 19..33 back
    pts += [(-(Wd - rnd(YSN[j] * Dd, Dd, r)), YSN[j] * Dd) for j in range(NJ - 1, 0, -1)]        # 34..46 left side
    pts += [(-lerp(G, Wd - r, i / NFB), Dd) for i in range(NFB, -1, -1)]                         # 47..52 front left
    return pts
BN = 53
def body_U(row):
    """cloth coordinate around the body, in cells: x/S on front and back, folded around the corners on the sides"""
    G = row[3] if row[0] >= 2.3 else 0.42
    side = [(W + D * (1 - abs(YSN[j]))) / S for j in range(1, NJ)]
    u = [lerp(G, W, i / NFB) / S for i in range(NFB + 1)] + side + [x / S for x in back_xs(W, G, 0.0)]
    u += [-v for v in reversed(side)] + [-lerp(G, W, i / NFB) / S for i in range(NFB, -1, -1)]
    return u

def sleeve_ring(row):
    z, x1, b, ro, xin, ri = row
    pts = [(xin + rnd(YSN[j] * b, b, ri), YSN[j] * b) for j in range(NH, 0, -1)]                 # 0..6   inner, front half
    pts += [(lerp(xin + ri, x1 - ro, i / NFS), b) for i in range(NFS + 1)]                       # 7..13  front
    pts += [(x1 - rnd(YSN[j] * b, b, ro), YSN[j] * b) for j in range(1, NJ)]                     # 14..26 outer
    pts += [(lerp(xin + ri, x1 - ro, i / NFS), -b) for i in range(NFS, -1, -1)]                  # 27..33 back
    pts += [(xin + rnd(YSN[j] * b, b, ri), YSN[j] * b) for j in range(NJ - 1, NH, -1)]           # 34..39 inner, back half
    return pts
SN = 40
_ro = [(X1 - rnd(YSN[j] * D, D, RO), YSN[j] * D) for j in range(NJ + 1)]
_roc, _ = cumlen(_ro, False)
S_SLV = ((X1 - RO - W) + _roc[NH]) / (5.0 - W / S)       # sleeve cells a few % narrower so the outer wall centres a cell
def ufun(x): return W / S + (x - W) / S_SLV
UO = [ufun(X1 - RO) + _roc[min(j, NJ - j)] / S_SLV for j in range(NJ + 1)]
def sleeve_U():
    inner = lambda j: ufun(X0) - D * (1 - abs(YSN[j])) / S_SLV
    front = [ufun(lerp(X0, X1 - RO, i / NFS)) for i in range(NFS + 1)]
    return ([inner(j) for j in range(NH, 0, -1)] + front + [UO[j] for j in range(1, NJ)] + front[::-1]
            + [inner(j) for j in range(NJ - 1, NH, -1)])
SLV_U = sleeve_U(); SLV_U.append(SLV_U[0])
def vrow(z): return (ARC + ZB - z) / S
def sgn_list(pts, closed):
    n = len(pts)
    return [1.0 if (pts[i][1] + pts[(i + 1) % n][1]) > 1e-6 else -1.0 for i in range(n if closed else n - 1)]
SGN_B = sgn_list(body_ring(BODY[0]), False)
SGN_S = sgn_list(sleeve_ring(SLEEVE[0]), True)
XS_TOP = back_xs(W, GT, 0.0)

# ---- atlas: every panel unrolled flat, same texel density, hem at the bottom
def wall_len(tab):
    d = [0.0]
    for a in range(1, len(tab)):
        d.append(d[-1] + math.dist((tab[a][2], tab[a][0]), (tab[a - 1][2], tab[a - 1][0])))
    return d
def widest(tab, fn, closed):
    """atlas positions around the ring: every segment gets its LONGEST length over all rows, so no row is squeezed
    (v6 first used the positions of the single longest row = the hem, which squeezed the front panels to 60-100 px/stud)"""
    seg = None
    for row in tab:
        pts = fn(row); n = len(pts)
        ln = [math.dist(pts[i], pts[(i + 1) % n]) for i in range(n if closed else n - 1)]
        seg = ln if seg is None else [max(a, b) for a, b in zip(seg, ln)]
    cl = [0.0]
    for s in seg:
        cl.append(cl[-1] + s)
    return cl, cl[-1]
AXB, BWID = widest(BODY, body_ring, False); BVC = wall_len(BODY); BWALL = BVC[-1]; BH = BWALL + ARC
AXS, SWID = widest(SLEEVE, sleeve_ring, True); SVC = wall_len(SLEEVE); SWALL = SVC[-1]; SH = SWALL + ARC
KP = min((RES - 2 * PAD) / BWID, (RES - 3 * PAD) / (BH + SH))
OB = (PAD, PAD); OS = (PAD, PAD + BH * KP + PAD)
LIN_PX = (int(PAD + SWID * KP + 2 * PAD), int(OS[1]), 64, 64)
assert LIN_PX[0] + LIN_PX[2] + PAD <= RES and OS[1] + SH * KP + PAD <= RES + 0.5
LIN_UV = ((LIN_PX[0] + 32) / RES, (LIN_PX[1] + 32) / RES)
def at(o, x, y): return ((o[0] + x * KP) / RES, (o[1] + y * KP) / RES)

# ---- geometry
def new_bm():
    bm = bmesh.new()
    return bm, bm.loops.layers.uv.new("UVMap"), bm.loops.layers.uv.new("Padrao"), bm.verts.layers.float.new("sk_t"), bm.verts.layers.float.new("sk_z")
def mk(bm, cache, co, lt, lz, t, z):
    key = (round(co[0], 5), round(co[1], 5), round(co[2], 5))
    v = cache.get(key)
    if v is None:
        v = bm.verts.new(co); v[lt] = t; v[lz] = z; cache[key] = v
    return v

def build_body():
    bm, uvl, pat, lt, lz = new_bm(); cache = {}; rv = []
    for a, row in enumerate(BODY):
        pts = body_ring(row); cl, tot = cumlen(pts, False); nr = out_normals(pts, False)
        z = row[0]; fz = 1 - sstep(1.25, 2.05, z); vr = []
        for i, (x, y) in enumerate(pts):
            t = cl[i] / tot
            d = A_BODY * fz * sstep(0.0, 0.05, min(t, 1 - t)) * math.sin(2 * math.pi * L_BODY * t)
            x += nr[i][0] * d; y += nr[i][1] * d
            vr.append(mk(bm, cache, (x, y, zroof(x, y) if a == 0 else z), lt, lz, t, z))
        rv.append(vr)
    U = [body_U(r) for r in BODY]; VB = [vrow(r[0]) for r in BODY]
    for a in range(len(BODY) - 1):
        for i in range(BN - 1):
            f = bm.faces.new((rv[a][i], rv[a][i + 1], rv[a + 1][i + 1], rv[a + 1][i]))
            for lp, (aa, ii) in zip(f.loops, ((a, i), (a, i + 1), (a + 1, i + 1), (a + 1, i))):
                lp[uvl].uv = at(OB, AXB[ii], BWALL - BVC[aa]); lp[pat].uv = (U[aa][ii], SGN_B[i] * VB[aa])
    def rvert(k, j):
        x = XS_TOP[k]; y = YSN[j] * D
        return mk(bm, cache, (x, y, zroof(x, y)), lt, lz, 0.5, ZB + 1.0)
    for k in range(len(XS_TOP) - 1):
        for j in range(NJ):
            if 5 <= k <= 8 and j < NH:
                continue                                  # neck opening (inside the head)
            f = bm.faces.new((rvert(k, j), rvert(k + 1, j), rvert(k + 1, j + 1), rvert(k, j + 1)))
            front = j < NH
            for lp, (kk, jj) in zip(f.loops, ((k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1))):
                idx = ((5 - kk) if kk <= 5 else (61 - kk)) if front else 19 + kk
                lp[uvl].uv = at(OB, AXB[idx], BWALL + ARC - ARCJ[jj])
                lp[pat].uv = (XS_TOP[kk] / S, (1.0 if front else -1.0) * ARCJ[jj] / S)
    return bm

def build_sleeve(sign):
    bm, uvl, pat, lt, lz = new_bm(); cache = {}; rv = []
    for a, row in enumerate(SLEEVE):
        pts = sleeve_ring(row); cl, tot = cumlen(pts, True); nr = out_normals(pts, True)
        z = row[0]; fz = 1 - sstep(2.3, 3.1, z); vr = []
        for i, (x, y) in enumerate(pts):
            t = cl[i] / tot
            d = A_SLV * fz * math.sin(2 * math.pi * L_SLV * t)
            x += nr[i][0] * d; y += nr[i][1] * d
            vr.append(mk(bm, cache, (sign * x, y, zroof(x, y) if a == 0 else z), lt, lz, t, z))
        rv.append(vr)
    VS = [vrow(r[0]) for r in SLEEVE]
    for a in range(len(SLEEVE) - 1):
        for i in range(SN):
            j = (i + 1) % SN
            f = bm.faces.new((rv[a][i], rv[a][j], rv[a + 1][j], rv[a + 1][i]))
            for lp, (aa, ii) in zip(f.loops, ((a, i), (a, i + 1), (a + 1, i + 1), (a + 1, i))):
                lp[uvl].uv = at(OS, AXS[ii], SWALL - SVC[aa]); lp[pat].uv = (SLV_U[ii], SGN_S[i] * VS[aa])
    span = X1 - RO - X0
    def rx(i, j): return X0 + (lerp(X0, X1 - RO, i / NFS) - X0) * (_ro[j][0] - X0) / span
    def rvert(i, j):
        x = rx(i, j); y = YSN[j] * D
        return mk(bm, cache, (sign * x, y, zroof(x, y)), lt, lz, 0.25, ZB + 1.0)
    for i in range(NFS):
        for j in range(NJ):
            f = bm.faces.new((rvert(i, j), rvert(i + 1, j), rvert(i + 1, j + 1), rvert(i, j + 1)))
            front = j < NH
            for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                sc = (_ro[jj][0] - X0) / span
                ax = (AXS[7] + (AXS[7 + ii] - AXS[7]) * sc) if front else (AXS[33] + (AXS[33 - ii] - AXS[33]) * sc)
                lp[uvl].uv = at(OS, ax, SWALL + ARC - ARCJ[jj])
                lp[pat].uv = (ufun(rx(ii, jj)), (1.0 if front else -1.0) * ARCJ[jj] / S)
    return bm

def haori_col():
    col = bpy.data.collections.get("Nezuko")
    if not col:
        col = bpy.data.collections.new("Nezuko"); bpy.context.scene.collection.children.link(col)
    return col
def to_object(bm, name, hint):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    old = bpy.data.objects.get(name)
    if old:
        om = old.data; bpy.data.objects.remove(old, do_unlink=True)
        if om.users == 0:
            bpy.data.meshes.remove(om)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); haori_col().objects.link(ob)
    c = Vector(hint); score = 0.0
    for p in me.polygons:
        d = p.center - c; d.z = 0; score += p.normal.dot(d) * p.area
    if score < 0:
        me.flip_normals()
    me.update()
    return ob

# ---- cloth bones (for SmartBone later)
SUF = ("", "_A", "_B", "_C", "_D", "_E")
def poly_at(pts, closed, t):
    cl, tot = cumlen(pts, closed)
    s = (t % 1.0 if closed else min(max(t, 0.0), 1.0)) * tot
    n = len(pts)
    for i in range(n if closed else n - 1):
        a = pts[i]; b = pts[(i + 1) % n]; l0 = cl[i]; l1 = cl[i + 1] if i + 1 < n else tot
        if s <= l1 + 1e-9:
            f = 0 if l1 - l0 < 1e-12 else (s - l0) / (l1 - l0)
            return (lerp(a[0], b[0], f), lerp(a[1], b[1], f))
    return pts[-1]
def surf_pt(tab, fn, closed, t, z):
    for a in range(len(tab) - 1):
        if tab[a][0] >= z >= tab[a + 1][0]:
            p0 = poly_at(fn(tab[a]), closed, t); p1 = poly_at(fn(tab[a + 1]), closed, t)
            f = (tab[a][0] - z) / (tab[a][0] - tab[a + 1][0])
            return Vector((lerp(p0[0], p1[0], f), lerp(p0[1], p1[1], f), z))
    p = poly_at(fn(tab[-1]), closed, t); return Vector((p[0], p[1], z))
def mids(j): return tuple([j[0] + 0.05] + [(j[i] + j[i + 1]) / 2 for i in range(len(j) - 1)])
# v7: long chains hanging from under the chest, so the whole lower cloth can swing like a real haori
JB = tuple(lerp(3.30, Z_HEM, i / 5) for i in range(6)); JS = tuple(lerp(3.30, Z_CUFF, i / 4) for i in range(5))
RIGS = {
    "Nz_Haori_Torso": dict(tab=BODY, fn=body_ring, closed=False, sign=1, base=(0, 0, 3.0),
                        chains=[("Hem_%02d" % (i + 1), i / 10) for i in range(11)], joints=JB, nodes=mids(JB)),
    "Nz_Haori_Manga_Direita": dict(tab=SLEEVE, fn=sleeve_ring, closed=True, sign=1, base=(1.5, 0, 3.4),
                                chains=[("Slv_In", 0.0), ("Slv_Front", 0.25), ("Slv_Out", 0.5), ("Slv_Back", 0.75)],
                                joints=JS, nodes=mids(JS)),
}
RIGS["Nz_Haori_Manga_Esquerda"] = dict(RIGS["Nz_Haori_Manga_Direita"], sign=-1, base=(-1.5, 0, 3.4))

def skin(ob, cfg):
    me = ob.data; ta = me.attributes["sk_t"].data; za = me.attributes["sk_z"].data
    NB = len(cfg["joints"]) - 1
    names = ["Base"] + [c + s for (c, _) in cfg["chains"] for s in SUF[:NB]]
    vg = {n: ob.vertex_groups.new(name=n) for n in names}
    N = len(cfg["chains"]); nodes = cfg["nodes"]
    for v in me.vertices:
        t = ta[v.index].value; z = za[v.index].value
        if z >= nodes[0]:
            lv = [(0, 1.0)]
        elif z <= nodes[NB]:
            lv = [(NB, 1.0)]
        else:
            k = max(i for i in range(NB) if z <= nodes[i]); f = (nodes[k] - z) / (nodes[k] - nodes[k + 1]); lv = [(k, 1 - f), (k + 1, f)]
        if cfg["closed"]:
            pos = (t % 1.0) * N; i = int(math.floor(pos)) % N; f = pos - math.floor(pos); la = [(i, 1 - f), ((i + 1) % N, f)]
        else:
            pos = min(max(t, 0.0), 1.0) * (N - 1); i = min(int(math.floor(pos)), N - 2); f = pos - i; la = [(i, 1 - f), (i + 1, f)]
        acc = {}
        for (lev, wl) in lv:
            if lev == 0:
                acc["Base"] = acc.get("Base", 0) + wl
            else:
                for (ci, wc) in la:
                    n = cfg["chains"][ci][0] + SUF[lev - 1]; acc[n] = acc.get(n, 0) + wl * wc
        acc = {n: w for n, w in acc.items() if w > 0.01}; tot = sum(acc.values())
        for n, w in acc.items():
            vg[n].add([v.index], w / tot, 'REPLACE')
    me.attributes.remove(me.attributes["sk_t"]); me.attributes.remove(me.attributes["sk_z"])

def make_rig(ob, cfg):
    name = ob.name + "_Rig"
    old = bpy.data.objects.get(name)
    if old:
        d = old.data; bpy.data.objects.remove(old, do_unlink=True)
        if d.users == 0:
            bpy.data.armatures.remove(d)
    arm = bpy.data.armatures.new(name); ao = bpy.data.objects.new(name, arm); haori_col().objects.link(ao)
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = ao; ao.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    base = arm.edit_bones.new("Base"); base.head = Vector(cfg["base"]); base.tail = Vector(cfg["base"]) + Vector((0, 0, 0.4))
    for (cname, t) in cfg["chains"]:
        prev = base
        js = [surf_pt(cfg["tab"], cfg["fn"], cfg["closed"], t, z) for z in cfg["joints"]]
        for k in range(len(cfg["joints"]) - 1):
            b = arm.edit_bones.new(cname + SUF[k])
            b.head = Vector((cfg["sign"] * js[k].x, js[k].y, js[k].z)); b.tail = Vector((cfg["sign"] * js[k + 1].x, js[k + 1].y, js[k + 1].z))
            b.parent = prev; b.use_connect = (k > 0); prev = b
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.display_type = 'STICK'; ao.show_in_front = True
    return ao

# ---- run
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
body = to_object(build_body(), "Nz_Haori_Torso", (0, 0, 0))
sl_r = to_object(build_sleeve(1), "Nz_Haori_Manga_Direita", (1.5, 0, 0))
sl_l = to_object(build_sleeve(-1), "Nz_Haori_Manga_Esquerda", (-1.5, 0, 0))

# preview material: plain checker read from the cloth UV (the real texture is painted later in Ucupaint)
mat = bpy.data.materials.get("Nz_Haori_Preview") or bpy.data.materials.new("Nz_Haori_Preview")
mat.use_nodes = True
nt = mat.node_tree; nt.nodes.clear()
no = nt.nodes.new("ShaderNodeOutputMaterial"); nb = nt.nodes.new("ShaderNodeBsdfPrincipled")
uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "Padrao"
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (0.5, 0.5, 0.0)
ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 1.0
ck.inputs["Color1"].default_value = (0.076, 0.479, 0.209, 1); ck.inputs["Color2"].default_value = (0.018, 0.02, 0.028, 1)
nb.inputs["Roughness"].default_value = 0.9
nt.links.new(uvn.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
nt.links.new(ck.outputs["Color"], nb.inputs["Base Color"]); nt.links.new(nb.outputs["BSDF"], no.inputs["Surface"])

def lin_uv(co):   # lining: a small island with real area inside the 64 px patch, so a bake can paint it
    a = min(max((co.x + 0.37 * co.y + 2.6) / 5.2, 0.0), 1.0); b = min(max((co.z - 1.0) / 3.2, 0.0), 1.0)
    return ((LIN_PX[0] + 8 + 48 * a) / RES, (LIN_PX[1] + 8 + 48 * b) / RES)

LIMB = {"Nz_Haori_Torso": "Torso", "Nz_Haori_Manga_Direita": "Right Arm", "Nz_Haori_Manga_Esquerda": "Left Arm"}
report = []
for ob in (body, sl_r, sl_l):
    me = ob.data
    bmc = bmesh.new(); bmc.from_mesh(me)
    n_open = sum(1 for e in bmc.edges if e.is_boundary); n_quads = sum(1 for f in bmc.faces if len(f.verts) == 4); n_faces = len(bmc.faces)
    bmc.free()
    skin(ob, RIGS[ob.name])
    n_orig = len(me.vertices)
    kd = kdtree.KDTree(n_orig)
    for i, v in enumerate(me.vertices):
        kd.insert(v.co, i)
    kd.balance()
    vuv = {}
    for nm in ("UVMap", "Padrao"):
        lst = [None] * n_orig; data = me.uv_layers[nm].data
        for l in me.loops:
            if lst[l.vertex_index] is None:
                lst[l.vertex_index] = data[l.index].uv.copy()
        vuv[nm] = lst
    for _ in range(3):
        me.materials.append(mat)
    md = ob.modifiers.new("Solid", 'SOLIDIFY')
    md.thickness = THICK; md.offset = -1; md.use_rim = True; md.material_offset = 1; md.material_offset_rim = 2
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier="Solid")
    me = ob.data
    forro = me.color_attributes.new("Forro", 'BYTE_COLOR', 'CORNER')
    for p in me.polygons:
        lin = p.material_index == 1
        for li in p.loop_indices:
            forro.data[li].color = (1, 1, 1, 1) if lin else (0, 0, 0, 1)
            if lin:
                me.uv_layers["UVMap"].data[li].uv = lin_uv(me.vertices[me.loops[li].vertex_index].co); me.uv_layers["Padrao"].data[li].uv = (0.25, 0.25)
            elif p.material_index == 2:
                near = kd.find(me.vertices[me.loops[li].vertex_index].co)[1]
                for nm in ("UVMap", "Padrao"):
                    me.uv_layers[nm].data[li].uv = vuv[nm][near]
        p.material_index = 0; p.use_smooth = True
    while len(me.materials) > 1:
        me.materials.pop(index=len(me.materials) - 1)
    me.uv_layers.active = me.uv_layers["UVMap"]; me.uv_layers["UVMap"].active_render = True
    me.set_sharp_from_angle(angle=math.radians(60))
    wn = ob.modifiers.new("WN", 'WEIGHTED_NORMAL'); wn.keep_sharp = True; wn.weight = 60
    bpy.ops.object.modifier_apply(modifier="WN")
    ao = make_rig(ob, RIGS[ob.name])
    limb = bpy.data.objects[LIMB[ob.name]]
    bpy.context.view_layer.update()
    ao.parent = limb; ao.matrix_parent_inverse = limb.matrix_world.inverted()
    bpy.context.view_layer.update()
    ob.parent = ao; ob.matrix_parent_inverse = ao.matrix_world.inverted()
    am = ob.modifiers.new("Armature", 'ARMATURE'); am.object = ao
    me = ob.data
    report.append("%s outer_faces=%d quads=%d open_edges=%d | final tris=%d dim=%s bones=%d max_infl=%d unweighted=%d" % (
        ob.name, n_faces, n_quads, n_open, sum(len(p.vertices) - 2 for p in me.polygons),
        tuple(round(v, 3) for v in ob.dimensions), len(ao.data.bones),
        max(len(v.groups) for v in me.vertices), sum(1 for v in me.vertices if len(v.groups) == 0)))
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.update()
ns["nz_haori_lin_px"] = LIN_PX
print("\n".join(report))
print("cell=%.4f sleeve_cell=%.4f arc=%.3f cuff=%.3f hem=%.3f px/stud=%.1f lining_px=%s" % (S, S_SLV, ARC, Z_CUFF, Z_HEM, KP, LIN_PX))
