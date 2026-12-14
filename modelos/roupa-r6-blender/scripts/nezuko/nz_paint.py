# Pintura a mao da Nezuko com o pincel do Texture Paint (bpy.ops.paint.image_paint), pincelada por pincelada na vista 3D.
# Mesmo metodo do haori aprovado: as pinceladas sao planejadas no "espaco do tecido" (UV "Padrao") e dadas na vista que enxerga melhor.
# Uso: ns["np_cmd"] = "setup <job>" | "paint <job> <camada> [<camada> ...]" | "list <job>"
import bpy, math, random, time, io, contextlib, traceback, json, numpy as np
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree
from bpy_extras.view3d_utils import location_3d_to_region_2d
ns = bpy.app.driver_namespace
exec(compile(open(ns["nz_plans"], encoding="utf-8").read(), "nz_plans", "exec"))
def lin(c): return tuple(((v / 255) / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c)
win = bpy.context.window_manager.windows[0]
area = next(a for a in win.screen.areas if a.type == 'VIEW_3D'); region = next(r for r in area.regions if r.type == 'WINDOW')
sp = area.spaces[0]; rv = sp.region_3d
VIEWS = [("az%d" % az, Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), 0)), Euler((math.radians(90), 0, math.radians(az + 90)), 'XYZ'))
         for az in (90, 0, -90, 180, 45, -45, -135, 135)]
VIEWS.insert(4, ("top", Vector((0, 0, 1)), Euler((0, 0, math.radians(180)), 'XYZ')))
MAIN = (0, 1, 2, 3, 4)
_c = math.sqrt(0.5)
VIEWS_X = VIEWS + [("d%d" % az, Vector((_c * math.cos(math.radians(az)), _c * math.sin(math.radians(az)), _c)), Euler((math.radians(45), 0, math.radians(az + 90)), 'XYZ'))
                   for az in (90, 45, 0, -45, -90, -135, 180, 135)]
VIEWS_X += [("bot", Vector((0, 0, -1)), Euler((math.radians(180), 0, 0), 'XYZ'))]
VIEWS_X += [("u%d" % az, Vector((_c * math.cos(math.radians(az)), _c * math.sin(math.radians(az)), -_c)), Euler((math.radians(135), 0, math.radians(az + 90)), 'XYZ'))
            for az in (90, 0, -90, 180)]
def ov(): return bpy.context.temp_override(window=win, area=area, region=region)
def activate(ob):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob

class Cloth:
    def __init__(self, ob, period=None):
        me = ob.data; uv = me.uv_layers["Padrao"].data; fo = me.color_attributes["Forro"].data; M = ob.matrix_world; N = M.to_3x3()
        self.buckets = {}; self.period = period
        self.bvh = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        for p in me.polygons:
            li = list(p.loop_indices)
            if fo[li[0]].color[0] > 0.5: continue
            pu = [Vector(uv[l].uv) for l in li]
            a2 = sum(pu[i].x * pu[(i + 1) % len(pu)].y - pu[(i + 1) % len(pu)].x * pu[i].y for i in range(len(pu)))
            if abs(a2) < 1e-9: continue
            pc = [M @ me.vertices[me.loops[l].vertex_index].co for l in li]; n = (N @ p.normal).normalized()
            for (i0, i1, i2) in ((0, 1, 2), (0, 2, 3)) if len(li) == 4 else ((0, 1, 2),):
                tri = (pu[i0], pu[i1], pu[i2], pc[i0], pc[i1], pc[i2], n)
                us = [pu[i0].x, pu[i1].x, pu[i2].x]; vs = [pu[i0].y, pu[i1].y, pu[i2].y]
                for bx in range(int(math.floor(min(us) * 4)), int(math.floor(max(us) * 4)) + 1):
                    for by in range(int(math.floor(min(vs) * 4)), int(math.floor(max(vs) * 4)) + 1):
                        self.buckets.setdefault((bx, by), []).append(tri)
    def _at(self, u, v):
        for (a, b, c, pa, pb, pc, n) in self.buckets.get((int(math.floor(u * 4)), int(math.floor(v * 4))), ()):
            d = (b.y - c.y) * (a.x - c.x) + (c.x - b.x) * (a.y - c.y)
            if abs(d) < 1e-12: continue
            w0 = ((b.y - c.y) * (u - c.x) + (c.x - b.x) * (v - c.y)) / d; w1 = ((c.y - a.y) * (u - c.x) + (a.x - c.x) * (v - c.y)) / d; w2 = 1 - w0 - w1
            if w0 >= -1e-4 and w1 >= -1e-4 and w2 >= -1e-4: return (pa * w0 + pb * w1 + pc * w2, n)
        return None
    def vis(self, p, d):
        """o ponto aparece nesta vista? (nenhum outro pedaco da mesma peca na frente dele)"""
        return self.bvh.ray_cast(p + d * 0.004, d, 20.0)[0] is None
    def at(self, u, v):
        r = self._at(u, v)
        if r is None and self.period:
            r = self._at(u - self.period, v) or self._at(u + self.period, v)
        return r

# ------------------------------------------------------------------ motor (o mesmo do haori aprovado)
def pressures(n, taper):
    if isinstance(taper, list):
        if len(taper) == n: return list(taper)
        return [taper[min(len(taper) - 1, int(i * len(taper) / max(1, n)))] for i in range(n)]
    return [1.0] * n
def dense(mouse, prs, size):
    om = [mouse[0]]; op = [prs[0]]
    for (a, b, pa, pb) in zip(mouse[:-1], mouse[1:], prs[:-1], prs[1:]):
        n = max(1, int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / max(1.0, 0.2 * size * min(pa, pb)))))
        for i in range(1, n + 1):
            t = i / n; om.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)); op.append(pa + (pb - pa) * t)
    return om, op
def runs_for(cloth, pts, soft, prs, mode=None):
    mp = [cloth.at(u, v) for (u, v) in pts]; res = {}
    if soft:
        for k in MAIN:
            cur = []
            for m, pr in zip(mp + [None], prs + [1.0]):
                if m is not None and m[1].dot(VIEWS[k][1]) > 0.45 and cloth.vis(m[0], VIEWS[k][1]): cur.append(tuple(m[0]) + (pr,))
                else:
                    if cur: res.setdefault(k, []).append(cur)
                    cur = []
        return res
    VV = VIEWS_X if mode == "hard" else VIEWS
    def pick(m):
        for k in sorted(range(len(VV)), key=lambda k: -m[1].dot(VV[k][1])):
            if m[1].dot(VV[k][1]) < 0.15: return None
            if cloth.vis(m[0], VV[k][1]): return k
        return None
    best = [None if m is None else pick(m) for m in mp]
    for k in range(len(VV)):
        ok = [False] * len(pts)
        for i, m in enumerate(mp):
            if m is None: continue
            if best[i] == k: ok[i] = True
            elif m[1].dot(VV[k][1]) > 0.55 and cloth.vis(m[0], VV[k][1]) and any(best[j] == k for j in range(max(0, i - 2), min(len(pts), i + 3))): ok[i] = True
        for i in range(1, len(pts) - 1):           # tapa buraquinhos de 1-2 pontos (o raio raspou na dobra vizinha)
            if not ok[i] and mp[i] is not None and mp[i][1].dot(VV[k][1]) > 0.3:
                if ok[i - 1] and (ok[i + 1] or (i + 2 < len(pts) and ok[i + 2])): ok[i] = True
        cur = []
        for i in range(len(pts) + 1):
            if i < len(pts) and ok[i]: cur.append(tuple(mp[i][0]) + (prs[i],))
            else:
                if cur: res.setdefault(k, []).append(cur)
                cur = []
    return res
def rest_pose(on):
    for o in bpy.data.collections["Nezuko"].all_objects:
        if o.type == 'ARMATURE': o.data.pose_position = 'REST' if on else 'POSE'
    if on and win.screen.is_animation_playing:
        with ov(): bpy.ops.screen.animation_cancel(restore_frame=False)
    bpy.context.view_layer.update()
def setup(jn):
    J = JOBS[jn]
    with ov():
        o = bpy.context.view_layer.objects.active
        if o and o.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    old = bpy.data.images.get(J["img"])
    if old: bpy.data.images.remove(old, do_unlink=True)
    img = bpy.data.images.new(J["img"], 1024, 1024, alpha=False); img.generated_color = tuple(v / 255 for v in J["base"]) + (1.0,)
    mn = J["img"].replace("_Color", "_Mat"); m0 = bpy.data.materials.get(mn)
    if m0: bpy.data.materials.remove(m0, do_unlink=True)
    mat = bpy.data.materials.new(mn); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    no = nt.nodes.new("ShaderNodeOutputMaterial"); nb = nt.nodes.new("ShaderNodeBsdfPrincipled"); ti = nt.nodes.new("ShaderNodeTexImage"); un = nt.nodes.new("ShaderNodeUVMap")
    un.uv_map = "UVMap"; ti.image = img; nb.inputs["Roughness"].default_value = 0.9
    for nm in ("Specular IOR Level", "Specular"):
        if nm in nb.inputs: nb.inputs[nm].default_value = 0.1
    nt.links.new(un.outputs["UV"], ti.inputs["Vector"]); nt.links.new(ti.outputs["Color"], nb.inputs["Base Color"]); nt.links.new(nb.outputs["BSDF"], no.inputs["Surface"]); nt.nodes.active = ti
    for n in J["pieces"]:
        me = bpy.data.objects[n].data; me.materials.clear(); me.materials.append(mat); me.uv_layers.active = me.uv_layers["UVMap"]; me.uv_layers["UVMap"].active_render = True
    ns.setdefault("np", {})[jn] = dict(img=img.name, snap={}, done=[]); ns.pop("np_cloth_" + jn, None)
    print("SETUP %s ok: tela nova %s, camadas: %s" % (jn, J["img"], ", ".join(l[0] for l in J["layers"])))
def cloths(jn):
    J = JOBS[jn]; key = "np_cloth_" + jn
    if key not in ns:
        per = {}
        for k, v in J.get("period", {}).items(): per[k] = ns["nz_roupa_atlas"][v] if isinstance(v, str) else v
        ns[key] = {n: Cloth(bpy.data.objects[n], per.get(n)) for n in J.get("painted", J["pieces"])}
    return ns[key]
def set_view(ob, k):
    cs = [ob.matrix_world @ Vector(c) for c in ob.bound_box]; c = sum(cs, Vector()) / 8
    rv.view_perspective = 'ORTHO'; rv.view_location = c; rv.view_rotation = VIEWS_X[k][2].to_quaternion(); rv.view_distance = 6.0; rv.update()
    ps = [location_3d_to_region_2d(region, rv, p) for p in cs]
    w = max(p.x for p in ps) - min(p.x for p in ps); h = max(p.y for p in ps) - min(p.y for p in ps)
    rv.view_distance = 6.0 * max(w / (region.width * 0.86), h / (region.height * 0.86)); rv.update()
    a = location_3d_to_region_2d(region, rv, c); b = location_3d_to_region_2d(region, rv, c + rv.view_rotation @ Vector((1, 0, 0)))
    return (b - a).length
def brush_cfg(ip, L):
    br = ip.brush; ups = ip.unified_paint_settings; ups.use_unified_size = True; ups.use_unified_color = True
    ns.setdefault("np_brush0", (br.blend, br.strength, br.curve_distance_falloff_preset, br.spacing, br.use_pressure_size))
    br.use_pressure_size = False; br.use_pressure_strength = False
    br.blend = L[1]; c = lin(L[2]); ups.color = c; br.color = c; br.curve_distance_falloff_preset = L[3]; br.spacing = 8
    if hasattr(br, "use_paint_antialiasing"): br.use_paint_antialiasing = True
    if hasattr(br, "use_accumulate"): br.use_accumulate = False
    ip.use_occlude = True; ip.use_backface_culling = True; ip.seam_bleed = 6
    ip.use_normal_falloff = True; ip.normal_angle = 60 if not L[4] else 30
    return br, ups
def do_stroke(br, ups, mouse, size, strength, prs=None):
    ups.size = max(2, int(round(size))); br.strength = strength
    st = [dict(name="", location=(0, 0, 0), mouse=m, mouse_event=m, pressure=1.0, size=max(1, int(round(size * (prs[i] if prs else 1.0)))), time=i * 0.012, is_start=(i == 0), x_tilt=0, y_tilt=0) for i, m in enumerate(mouse)]
    with ov(): bpy.ops.paint.image_paint(stroke=st)
_rc = [0]
def redraw(force=False):
    _rc[0] += 1
    if not force and _rc[0] % 12: return
    try:
        with ov():
            with contextlib.redirect_stdout(io.StringIO()): bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=1)
    except Exception: pass
def get_px(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(a); return a
def paint(jn, name):
    J = JOBS[jn]; st = ns["np"][jn]; img = bpy.data.images[st["img"]]; LN = [l[0] for l in J["layers"]]; li = LN.index(name); L = J["layers"][li]
    if name in st["snap"]: img.pixels.foreach_set(st["snap"][name]); img.update()
    else: st["snap"][name] = get_px(img)
    for later in LN[li + 1:]: st["snap"].pop(later, None)
    st["done"] = [d for d in st["done"] if d in LN and LN.index(d) < li] + [name]
    total = 0; rep = []; t0 = time.time()
    if name == "forro":
        for pn in J["pieces"]:
            ob = bpy.data.objects[pn]; fo = ob.data.color_attributes["Forro"].data
            if not any(c.color[0] > 0.5 for c in fo): continue
            activate(ob); n = 0
            cs = [ob.matrix_world @ Vector(c) for c in ob.bound_box]; c = sum(cs, Vector()) / 8
            old = (sp.clip_start, sp.lens); sp.clip_start = 0.01; sp.lens = 14
            with ov(): bpy.ops.object.mode_set(mode='TEXTURE_PAINT')
            ip = bpy.context.scene.tool_settings.image_paint; ip.mode = 'IMAGE'; ip.canvas = img; br, ups = brush_cfg(ip, L); ip.use_normal_falloff = False
            for e in ((90, 0, 0), (90, 0, 90), (90, 0, 180), (90, 0, 270), (35, 0, 45), (35, 0, 225), (145, 0, 135), (145, 0, 315), (0, 0, 0), (180, 0, 0)):
                for dz in (-0.6, 0.0, 0.6):
                    rv.view_perspective = 'PERSP'; rv.view_location = c + Vector((0, 0, dz)); rv.view_distance = 0.02
                    rv.view_rotation = Euler(tuple(math.radians(a) for a in e), 'XYZ').to_quaternion(); rv.update()
                    W_, H_ = region.width, region.height; mouse = []
                    for ri, y in enumerate(range(70, H_ - 30, 170)):
                        xs = range(60, W_ - 40, 90) if ri % 2 == 0 else range(W_ - 60, 40, -90)
                        mouse += [(float(x), float(y + 25 * math.sin(x * 0.02 + ri))) for x in xs]
                    do_stroke(br, ups, mouse, 130, 1.0); n += 1
                redraw(True)
            sp.clip_start, sp.lens = old
            with ov(): bpy.ops.object.mode_set(mode="OBJECT")
            total += n; rep.append("%s=%d" % (pn[3:], n))
    else:
        cl = cloths(jn); items = J["plan"](name, cl)
        for pn in J.get("painted", J["pieces"]):
            ob = bpy.data.objects[pn]; mine = [(p, r, s, tp) for (p, r, s, only, tp) in items if only in (None, pn)]
            if not mine: continue
            activate(ob); n = 0; groups = {}
            msk = (J.get("masks") or {}).get(name); me = ob.data
            if msk:                                   # fita crepe: so as faces desta parte aceitam tinta
                pu = me.uv_layers["Padrao"].data; fo = me.color_attributes["Forro"].data
                for p in me.polygons:
                    li = list(p.loop_indices); cu = sum(pu[l].uv[0] for l in li) / len(li); cv = sum(pu[l].uv[1] for l in li) / len(li)
                    p.select = fo[li[0]].color[0] < 0.5 and msk(cu, cv)
                me.use_paint_mask = True
            for (pts, r, s, tp) in mine:
                for k, rs in runs_for(cl[pn], pts, L[4], pressures(len(pts), tp), L[5]).items(): groups.setdefault(k, []).extend((q, r, s) for q in rs)
            for k in sorted(groups):
                ppu = set_view(ob, k)
                with ov(): bpy.ops.object.mode_set(mode='TEXTURE_PAINT')
                ip = bpy.context.scene.tool_settings.image_paint; ip.mode = 'IMAGE'; ip.canvas = img; br, ups = brush_cfg(ip, L); ip.use_stencil_layer = False
                for (run, r, strength) in groups[k]:
                    mouse = []; prs = []
                    for co in run:
                        p = location_3d_to_region_2d(region, rv, Vector(co[:3]))
                        if p is not None: mouse.append((p.x, p.y)); prs.append(co[3])
                    if not mouse: continue
                    size = r * J["unit"] * ppu; mouse, prs = dense(mouse, prs, size)
                    do_stroke(br, ups, mouse, size, strength, prs); n += 1; redraw()
                with ov(): bpy.ops.object.mode_set(mode="OBJECT")
            if msk: me.use_paint_mask = False
            total += n; rep.append("%s=%d" % (pn[3:], n))
    br = bpy.context.scene.tool_settings.image_paint.brush; b0 = ns.pop("np_brush0", None)
    if b0 and br: br.blend, br.strength, br.curve_distance_falloff_preset, br.spacing, br.use_pressure_size = b0
    redraw(True)
    print("CAMADA %s/%s (%s): %d pinceladas [%s] %.0fs. Feitas: %s" % (jn, name, L[1], total, " ".join(rep), time.time() - t0, ", ".join(st["done"])))
try:
    cmd = ns.pop("np_cmd", "list roupa").split()
    if cmd[0] == "setup": rest_pose(True); setup(cmd[1])
    elif cmd[0] == "paint":
        rest_pose(True)
        for nm in cmd[2:]: paint(cmd[1], nm)
    elif cmd[0] == "pose": rest_pose(False); print("pose de volta")
    else: print("camadas:", [l[0] for l in JOBS[cmd[1]]["layers"]], "feitas:", ns.get("np", {}).get(cmd[1], {}).get("done"))
except Exception:
    print("ERROR " + traceback.format_exc()[-1800:])
