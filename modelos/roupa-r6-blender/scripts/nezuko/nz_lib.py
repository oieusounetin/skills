# Biblioteca das pecas da Nezuko: aneis, tubos ao longo de curvas, tampas, atlas, espessura, bones.
# UV "Padrao" = coordenada do tecido EM STUDS (o pintor planeja as pinceladas nela). UV "UVMap" = atlas para o Roblox.
import bpy, bmesh, math
from mathutils import Vector, kdtree
ns = bpy.app.driver_namespace
SUF = ("", "_A", "_B", "_C", "_D", "_E", "_F")
def lerp(a, b, t): return a + (b - a) * t
def sstep(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0); return t * t * (3 - 2 * t)
def col():
    c = bpy.data.collections.get("Nezuko")
    if not c: c = bpy.data.collections.new("Nezuko"); bpy.context.scene.collection.children.link(c)
    return c

class RR:
    """retangulo arredondado no plano xy, percorrido por comprimento: t=0 no meio da frente (+y), indo para +x"""
    def __init__(s, x0, x1, y0, y1, r):
        s.x0, s.x1, s.y0, s.y1 = x0, x1, y0, y1; r = min(r, (x1 - x0) / 2 - 1e-4, (y1 - y0) / 2 - 1e-4); s.r = max(r, 0.0)
        cx = (x0 + x1) / 2; a = (x1 - x0) / 2 - s.r; b = (y1 - y0) / 2 - s.r; q = math.pi / 2 * s.r
        s.cx, s.cy, s.a, s.b = cx, (y0 + y1) / 2, a, b
        s.segs = [a, q, 2 * b, q, 2 * a, q, 2 * b, q, a]; s.P = sum(s.segs)
    def at(s, t):
        d = (t % 1.0) * s.P; a, b, r, cx, cy = s.a, s.b, s.r, s.cx, s.cy
        for k, L in enumerate(s.segs):
            if d <= L + 1e-12 or k == 8:
                f = 0 if L < 1e-12 else min(d / L, 1.0); break
            d -= L
        if k == 0: return (cx + a * f, cy + b + r, 0.0, 1.0)
        if k in (1, 3, 5, 7):
            ang = {1: math.pi / 2, 3: 0.0, 5: -math.pi / 2, 7: math.pi}[k] - f * math.pi / 2
            ox, oy = {1: (a, b), 3: (a, -b), 5: (-a, -b), 7: (-a, b)}[k]
            return (cx + ox + r * math.cos(ang), cy + oy + r * math.sin(ang), math.cos(ang), math.sin(ang))
        if k == 2: return (cx + a + r, cy + b - 2 * b * f, 1.0, 0.0)
        if k == 4: return (cx + a - 2 * a * f, cy - b - r, 0.0, -1.0)
        if k == 6: return (cx - a - r, cy - b + 2 * b * f, -1.0, 0.0)
        return (cx - a + a * f, cy + b + r, 0.0, 1.0)

class Builder:
    """junta grades de quads num bmesh, com UV Padrao em studs, ilha por grade e atributos para os bones"""
    def __init__(s):
        s.bm = bmesh.new(); s.pat = s.bm.loops.layers.uv.new("Padrao"); s.uvl = s.bm.loops.layers.uv.new("UVMap")
        s.isl = s.bm.faces.layers.int.new("isl"); s.ka = s.bm.verts.layers.float.new("sk_a"); s.kb = s.bm.verts.layers.float.new("sk_b")
        s.kc = s.bm.verts.layers.int.new("sk_c"); s.n_isl = 0
    def grid(s, P, UV, closed, ska=None, skb=None, skc=0, flip=False):
        """P[i][j] = ponto 3D (linha i, coluna j); UV[i][j] = (u, v) em studs. closed: a coluna fecha (UV[i] tem uma coluna a mais)"""
        isl = s.n_isl; s.n_isl += 1
        V = [[s.bm.verts.new(p) for p in row] for row in P]
        for i, row in enumerate(V):
            for j, v in enumerate(row):
                v[s.ka] = ska[i][j] if ska else 0.0; v[s.kb] = skb[i][j] if skb else 0.0; v[s.kc] = skc
        nc = len(P[0]); ncol = nc if closed else nc - 1
        for i in range(len(P) - 1):
            for j in range(ncol):
                j2 = (j + 1) % nc
                q = [(i, j, j), (i, j2, j + 1), (i + 1, j2, j + 1), (i + 1, j, j)]
                if flip: q = q[::-1]
                f = s.bm.faces.new([V[a][b] for (a, b, _) in q]); f[s.isl] = isl
                for lp, (a, _, ju) in zip(f.loops, q): lp[s.pat].uv = UV[a][ju]
        return V
    def fan(s, ring, center, UVring, UVc, skc=0, flip=False):
        """tampa: anel (verts ja criados) ligado a um vertice central por triangulos"""
        isl = s.n_isl; s.n_isl += 1
        c = s.bm.verts.new(center); c[s.kc] = skc; n = len(ring)
        for j in range(n):
            q = [(ring[j], UVring[j]), (ring[(j + 1) % n], UVring[(j + 1) % n]), (c, UVc)]
            if flip: q = q[::-1]
            f = s.bm.faces.new([v for v, _ in q]); f[s.isl] = isl
            for lp, (_, uv) in zip(f.loops, q): lp[s.pat].uv = uv
        return c

def tube_rows(ring_fns, zs, ts, closed, u_scale, v_of_z):
    """linhas de aneis: ring_fns[i](t) -> (x,y); U = t*u_scale (studs), V = v_of_z(z)"""
    P = [[(ring_fns[i](t)[0], ring_fns[i](t)[1], z) for t in ts] for i, z in enumerate(zs)]
    tu = ts + ([ts[0] + 1.0] if closed else [])
    UV = [[(t * u_scale, v_of_z(z)) for t in tu] for z in zs]
    return P, UV

def frames(path):
    """referencial ao longo de uma curva (tangente, normal, binormal) sem torcer"""
    T = [(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized() for i in range(len(path))]
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = [(up - T[0] * up.dot(T[0])).normalized()]
    for i in range(1, len(path)):
        n = N[-1] - T[i] * N[-1].dot(T[i]); N.append(n.normalized())
    return T, N, [t.cross(n) for t, n in zip(T, N)]
def sweep(path, prof, nseg):
    """tubo ao longo da curva: prof(i, ang) -> (raio na normal, raio na binormal). Devolve P e UV (U ao redor, V ao longo, studs)"""
    T, N, B = frames(path); s = [0.0]
    for a, b in zip(path[:-1], path[1:]): s.append(s[-1] + (b - a).length)
    angs = [2 * math.pi * k / nseg for k in range(nseg)]
    P = []
    for i, p in enumerate(path):
        row = []
        for a in angs:
            rn, rb = prof(i, a); row.append(tuple(p + N[i] * (rn * math.cos(a)) + B[i] * (rb * math.sin(a))))
        P.append(row)
    UV = []
    for i, p in enumerate(path):
        rn, rb = prof(i, 0.0); per = math.pi * (rn + rb)
        UV.append([(per * k / nseg, s[i]) for k in range(nseg + 1)])
    return P, UV, s

def to_object(B, name, parent_limb=None):
    bm = B.bm; bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    old = bpy.data.objects.get(name)
    if old:
        om = old.data; bpy.data.objects.remove(old, do_unlink=True)
        if om and om.users == 0: bpy.data.meshes.remove(om)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col().objects.link(ob)
    return ob

def island_boxes(ob):
    me = ob.data; pat = me.uv_layers["Padrao"].data; isl = me.attributes["isl"].data; box = {}
    for p in me.polygons:
        k = (ob.name, isl[p.index].value)
        for li in p.loop_indices:
            u, v = pat[li].uv; b = box.setdefault(k, [u, v, u, v])
            b[0] = min(b[0], u); b[1] = min(b[1], v); b[2] = max(b[2], u); b[3] = max(b[3], v)
    return box
def pack(objs, res=1024, pad=10, lin=56):
    """todas as ilhas na mesma densidade (px por stud), em prateleiras; um retalho de forro no fim"""
    boxes = {}
    for ob in objs: boxes.update(island_boxes(ob))
    items = sorted(boxes.items(), key=lambda kv: -(kv[1][3] - kv[1][1]))
    def place(K):
        x = pad; y = pad; sh = 0; pos = {}
        for k, b in items + [("LIN", None)]:
            w = (b[2] - b[0]) * K if b else lin; h = (b[3] - b[1]) * K if b else lin
            if w + 2 * pad > res or h + 2 * pad > res: return None          # ilha maior que a textura: nao cabe (senao ela da a volta e cai em cima de outra)
            if x + w + pad > res: x = pad; y += sh + pad; sh = 0
            pos[k] = (x, y); x += w + pad; sh = max(sh, h)
        return pos if y + sh + pad <= res else None
    lo, hi = 5.0, 2000.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if place(mid): lo = mid
        else: hi = mid
    K = lo; pos = place(K)
    for ob in objs:
        me = ob.data; pat = me.uv_layers["Padrao"].data; uv = me.uv_layers["UVMap"].data; isl = me.attributes["isl"].data
        for p in me.polygons:
            k = (ob.name, isl[p.index].value); b = boxes[k]; o = pos[k]
            for li in p.loop_indices:
                u, v = pat[li].uv; uv[li].uv = ((o[0] + (u - b[0]) * K) / res, (o[1] + (v - b[1]) * K) / res)
    lp = pos["LIN"]
    return K, (int(lp[0]), int(lp[1]), lin, lin)

def finish(ob, thick, lin_px, res=1024, smooth_angle=60):
    """espessura para dentro (o Roblox nao desenha o verso), forro marcado e mapeado no retalho, borda copia a UV de fora"""
    me = ob.data
    n0 = len(me.vertices); kd = kdtree.KDTree(n0)
    for i, v in enumerate(me.vertices): kd.insert(v.co, i)
    kd.balance()
    vuv = {}
    for nm in ("UVMap", "Padrao"):
        lst = [None] * n0; d = me.uv_layers[nm].data
        for l in me.loops:
            if lst[l.vertex_index] is None: lst[l.vertex_index] = d[l.index].uv.copy()
        vuv[nm] = lst
    for _ in range(3): me.materials.append(None)
    if thick > 0:
        md = ob.modifiers.new("Solid", 'SOLIDIFY'); md.thickness = thick; md.offset = -1; md.use_rim = True; md.material_offset = 1; md.material_offset_rim = 2
        for o in bpy.context.view_layer.objects: o.select_set(False)
        bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier="Solid")
    me = ob.data; fo = me.color_attributes.new("Forro", 'BYTE_COLOR', 'CORNER')
    lx, ly, lw, lh = lin_px
    for p in me.polygons:
        inner = p.material_index == 1
        for li in p.loop_indices:
            fo.data[li].color = (1, 1, 1, 1) if inner else (0, 0, 0, 1)
            co = me.vertices[me.loops[li].vertex_index].co
            if inner:
                a = (math.atan2(co.y, co.x) / math.pi + 1) / 2; b = (co.z % 2.0) / 2.0
                me.uv_layers["UVMap"].data[li].uv = ((lx + 6 + (lw - 12) * a) / res, (ly + 6 + (lh - 12) * b) / res)
                me.uv_layers["Padrao"].data[li].uv = (-50.0, -50.0)
            elif p.material_index == 2:
                near = kd.find(co)[1]
                for nm in ("UVMap", "Padrao"): me.uv_layers[nm].data[li].uv = vuv[nm][near]
        p.material_index = 0; p.use_smooth = True
    while len(me.materials) > 0: me.materials.pop(index=len(me.materials) - 1)
    me.uv_layers.active = me.uv_layers["UVMap"]; me.uv_layers["UVMap"].active_render = True
    me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    wn = ob.modifiers.new("WN", 'WEIGHTED_NORMAL'); wn.keep_sharp = True; wn.weight = 60
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier="WN")

def attach(ob, limb_name):
    limb = bpy.data.objects[limb_name]; bpy.context.view_layer.update()
    ob.parent = limb; ob.matrix_parent_inverse = limb.matrix_world.inverted()

def rig(ob, limb_name, chains, base, mode, nb):
    """chains: lista de (nome, [pontos das juntas]) ; pesos:
       mode 'ring': sk_a = posicao em volta (0..1, igual ao 't' de cada corrente), sk_b = altura z; corrente[i] tem t = ct[i]
       mode 'strand': sk_c = indice da corrente, sk_b = distancia ao longo dela (as juntas em js[i])"""
    me = ob.data; A = me.attributes; ka = A["sk_a"].data; kb = A["sk_b"].data; kc = A["sk_c"].data
    names = ["Base"] + [c[0] + SUF[k] for c in chains for k in range(nb)]
    vg = {n: ob.vertex_groups.new(name=n) for n in names}
    for v in me.vertices:
        acc = {}
        if mode == "ring":
            t = ka[v.index].value; z = kb[v.index].value; cts = [c[2] for c in chains]; nodes = chains[0][3]
            if z >= nodes[0]: lv = [(0, 1.0)]
            elif z <= nodes[nb]: lv = [(nb, 1.0)]
            else:
                k = max(i for i in range(nb) if z <= nodes[i]); f = (nodes[k] - z) / (nodes[k] - nodes[k + 1]); lv = [(k, 1 - f), (k + 1, f)]
            closed = chains[0][4]
            if closed:
                N = len(cts); pos = (t % 1.0) * N; i = int(math.floor(pos)) % N; f = pos - math.floor(pos); la = [(i, 1 - f), ((i + 1) % N, f)]
            else:
                lo, hi = cts[0], cts[-1]; tt = min(max(t, lo), hi)
                i = max(k for k in range(len(cts) - 1) if cts[k] <= tt + 1e-9) if tt < hi else len(cts) - 2
                f = (tt - cts[i]) / (cts[i + 1] - cts[i]); la = [(i, 1 - f), (i + 1, f)]
            for (lev, wl) in lv:
                if lev == 0: acc["Base"] = acc.get("Base", 0) + wl
                else:
                    for (ci, wc) in la:
                        n = chains[ci][0] + SUF[lev - 1]; acc[n] = acc.get(n, 0) + wl * wc
        else:
            ci = kc[v.index].value; s_ = kb[v.index].value; nodes = chains[ci][3]
            if ci < 0 or s_ <= nodes[0]: acc["Base"] = 1.0
            elif s_ >= nodes[nb]: acc[chains[ci][0] + SUF[nb - 1]] = 1.0
            else:
                k = max(i for i in range(nb) if s_ >= nodes[i]); f = (s_ - nodes[k]) / (nodes[k + 1] - nodes[k])
                for lev, w in ((k, 1 - f), (k + 1, f)):
                    n = "Base" if lev == 0 else chains[ci][0] + SUF[lev - 1]; acc[n] = acc.get(n, 0) + w
        acc = {n: w for n, w in acc.items() if w > 0.01}; tot = sum(acc.values())
        for n, w in acc.items(): vg[n].add([v.index], w / tot, 'REPLACE')
    name = ob.name + "_Rig"; old = bpy.data.objects.get(name)
    if old:
        d = old.data; bpy.data.objects.remove(old, do_unlink=True)
        if d.users == 0: bpy.data.armatures.remove(d)
    arm = bpy.data.armatures.new(name); ao = bpy.data.objects.new(name, arm); col().objects.link(ao)
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ao; ao.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    b0 = arm.edit_bones.new("Base"); b0.head = Vector(base); b0.tail = Vector(base) + Vector((0, 0, 0.3))
    for c in chains:
        prev = b0; js = c[1]
        for k in range(nb):
            b = arm.edit_bones.new(c[0] + SUF[k]); b.head = Vector(js[k]); b.tail = Vector(js[k + 1]); b.parent = prev; b.use_connect = k > 0; prev = b
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.display_type = 'STICK'; ao.show_in_front = True
    attach(ao, limb_name); bpy.context.view_layer.update()
    ob.parent = ao; ob.matrix_parent_inverse = ao.matrix_world.inverted()
    am = ob.modifiers.new("Armature", 'ARMATURE'); am.object = ao
    return ao

def clean_attrs(ob):
    for n in ("sk_a", "sk_b", "sk_c", "isl"):
        if n in ob.data.attributes: ob.data.attributes.remove(ob.data.attributes[n])

def report(ob):
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me)
    ng = sum(1 for f in bm.faces if len(f.verts) > 4); op = sum(1 for e in bm.edges if e.is_boundary); bm.free()
    ao = ob.parent if ob.parent and ob.parent.type == 'ARMATURE' else None
    return "%s tris=%d ngons=%d bordas_abertas=%d dim=%s bones=%s max_infl=%s" % (ob.name, sum(len(p.vertices) - 2 for p in me.polygons), ng, op,
        tuple(round(v, 3) for v in ob.dimensions), len(ao.data.bones) if ao else 0, max((len(v.groups) for v in me.vertices), default=0) if ao else "-")

def _near_on_path(p, path):
    best = None
    for a, b in zip(path[:-1], path[1:]):
        ab = b - a; t = 0.0 if ab.length < 1e-12 else max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared)); q = a + ab * t
        d = (p - q).length
        if best is None or d < best[0]: best = (d, q)
    return best[1]
def orient(ob, path):
    """vira as normais para fora, medindo contra a linha central da peca (lista de pontos)"""
    me = ob.data; path = [Vector(p) for p in path]; sc = 0.0
    for p in me.polygons: sc += p.normal.dot(p.center - _near_on_path(p.center, path)) * p.area
    if sc < 0: me.flip_normals()
    me.update(); return sc
def head_r(z):
    """raio da cabeca do R6 (cilindro de 0,6 com bordas arredondadas), medido por raios"""
    T = [(3.91, 0.0), (3.92, 0.32), (3.96, 0.45), (4.0, 0.508), (4.04, 0.538), (4.08, 0.564), (4.12, 0.583), (4.16, 0.591), (4.2, 0.599), (4.24, 0.602),
         (4.8, 0.602), (4.84, 0.597), (4.88, 0.589), (4.92, 0.581), (4.96, 0.561), (5.0, 0.534), (5.04, 0.499), (5.08, 0.439), (5.118, 0.0)]
    if z <= T[0][0]: return 0.0
    for (z0, r0), (z1, r1) in zip(T[:-1], T[1:]):
        if z <= z1: return lerp(r0, r1, (z - z0) / (z1 - z0))
    return 0.0
