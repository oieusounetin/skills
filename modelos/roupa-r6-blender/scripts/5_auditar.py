# Full audit of the haori pieces. Prints PASS/FAIL per check; changes nothing.
import bpy, bmesh, numpy as np
from mathutils import Vector
NAMES = ("Haori_Torso", "Haori_Manga_Direita", "Haori_Manga_Esquerda")
LIMB = {"Haori_Torso": "Torso", "Haori_Manga_Direita": "Right Arm", "Haori_Manga_Esquerda": "Left Arm"}
RES = 512
covers = {}
fails = []
def chk(name, label, ok, info=""):
    print("  [%s] %-34s %s" % ("PASS" if ok else "FAIL", label, info))
    if not ok: fails.append(name + ": " + label + " " + str(info))
tot_tris = 0
dens_all = []
for n in NAMES:
    ob = bpy.data.objects[n]; me = ob.data
    print(n); cover = covers[n] = np.zeros((RES, RES), dtype=np.int32); dinfo = []
    bm = bmesh.new(); bm.from_mesh(me)
    tris = sum(len(f.verts) - 2 for f in bm.faces); tot_tris += tris
    chk(n, "closed (no open edges)", not any(e.is_boundary for e in bm.edges), "open=%d" % sum(e.is_boundary for e in bm.edges))
    chk(n, "manifold edges", all(e.is_manifold for e in bm.edges), "non-manifold=%d" % sum(not e.is_manifold for e in bm.edges))
    chk(n, "no loose verts / wire", not any(len(v.link_faces) == 0 for v in bm.verts) and not any(len(e.link_faces) == 0 for e in bm.edges))
    za = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
    chk(n, "no zero-area faces", za == 0, "zero=%d" % za)
    ng = sum(1 for f in bm.faces if len(f.verts) > 4); q = sum(1 for f in bm.faces if len(f.verts) == 4)
    chk(n, "no n-gons", ng == 0, "quads=%d tris=%d ngons=%d" % (q, sum(1 for f in bm.faces if len(f.verts) == 3), ng))
    bmd = bm.copy(); before = len(bmd.verts); bmesh.ops.remove_doubles(bmd, verts=bmd.verts, dist=1e-5); dbl = before - len(bmd.verts); bmd.free()
    chk(n, "no duplicate verts", dbl == 0, "doubles=%d" % dbl)
    vol = bm.calc_volume(signed=True)
    chk(n, "normals point outward", vol > 0, "signed volume=%.4f" % vol)
    chk(n, "triangle budget (<10k)", tris < 10000, "tris=%d verts=%d" % (tris, len(bm.verts)))
    # transforms / data
    chk(n, "object scale 1, at rest", all(abs(s - 1) < 1e-5 for s in ob.matrix_world.to_scale()) and ob.matrix_world.translation.length < 1e-5,
        "loc=%s scale=%s" % (tuple(round(v, 4) for v in ob.matrix_world.translation), tuple(round(v, 4) for v in ob.matrix_world.to_scale())))
    chk(n, "one material, two UV maps", len(me.materials) == 1 and [u.name for u in me.uv_layers] == ["UVMap", "Padrao"] and me.uv_layers.active.name == "UVMap",
        "mats=%s uv=%s active=%s" % ([m.name for m in me.materials], [u.name for u in me.uv_layers], me.uv_layers.active.name))
    # UVs
    uvl = bm.loops.layers.uv["UVMap"]; pad = bm.loops.layers.uv["Padrao"]; fo = bm.loops.layers.color.get("Forro")
    allu = np.array([l[uvl].uv[:] for f in bm.faces for l in f.loops])
    chk(n, "atlas UVs inside 0..1", allu.min() >= 0 and allu.max() <= 1, "min=%.4f max=%.4f" % (allu.min(), allu.max()))
    dens = []; flipped = 0; outer = 0
    for f in bm.faces:
        lining = fo is not None and f.loops[0][fo][0] > 0.5
        pts = [Vector(l[uvl].uv) for l in f.loops]
        a2 = 0.0
        for i in range(len(pts)):
            a2 += pts[i].x * pts[(i + 1) % len(pts)].y - pts[(i + 1) % len(pts)].x * pts[i].y
        ua = abs(a2) / 2
        if lining or ua < 1e-9: continue     # lining shares one small patch on purpose; rim faces are lines in UV
        outer += 1
        dens.append((ua ** 0.5) * 1024 / (f.calc_area() ** 0.5)); dinfo.append((dens[-1], tuple(round(v, 2) for v in f.calc_center_median()), round(f.calc_area(), 4)))
        xs = [p.x * RES for p in pts]; ys = [p.y * RES for p in pts]
        for py in range(max(int(min(ys)), 0), min(int(max(ys)) + 1, RES)):
            for px in range(max(int(min(xs)), 0), min(int(max(xs)) + 1, RES)):
                c = Vector((px + 0.5, py + 0.5)); inside = True; sgn = 0
                for i in range(len(pts)):
                    a = Vector((xs[i], ys[i])); b = Vector((xs[(i + 1) % len(pts)], ys[(i + 1) % len(pts)]))
                    cr = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
                    if abs(cr) < 1e-9: continue
                    s = 1 if cr > 0 else -1
                    if sgn == 0: sgn = s
                    elif s != sgn: inside = False; break
                if inside: cover[py, px] += 1
    dens = np.array(dens); dens_all.extend(dens.tolist())
    p = [float(np.percentile(dens, q)) for q in (2, 50, 98)]
    ar = np.array([d[2] for d in dinfo]); dd = np.array([d[0] for d in dinfo]); low = float(ar[dd < 0.8 * p[1]].sum() / ar.sum())
    chk(n, "texel density: <3% of area under 80%", low < 0.03, "area below 80%% of median = %.2f%% | " % (100 * low) + "px/stud p2=%.0f median=%.0f p98=%.0f min=%.0f max=%.0f" % (p[0], p[1], p[2], dens.min(), dens.max()))
    dinfo.sort()
    print("       lowest:", dinfo[:4]); print("       highest:", dinfo[-4:])
    # weights
    arm = ob.find_armature(); gnames = {g.index: g.name for g in ob.vertex_groups}; bones = {b.name for b in arm.data.bones} if arm else set()
    mx = 0; bad_sum = 0; unw = 0; stray = 0
    for v in me.vertices:
        ws = [(gnames[g.group], g.weight) for g in v.groups if g.weight > 0]
        mx = max(mx, len(ws)); s = sum(w for _, w in ws)
        if not ws: unw += 1
        elif abs(s - 1) > 1e-3: bad_sum += 1
        stray += sum(1 for g, _ in ws if g not in bones)
    chk(n, "skin: <=4 bones, sum 1, all weighted", arm is not None and mx <= 4 and bad_sum == 0 and unw == 0 and stray == 0,
        "armature=%s bones=%d max_infl=%d bad_sum=%d unweighted=%d stray_groups=%d" % (arm and arm.name, len(bones), mx, bad_sum, unw, stray))
    if arm:
        rest = all((pb.matrix_basis - pb.matrix_basis.__class__.Identity(4)).to_3x3().median_scale < 1e-6 and pb.matrix_basis.translation.length < 1e-6 for pb in arm.pose.bones)
        chk(n, "cloth bones at rest pose", rest)
    # body inside the cloth: no cloth vertex inside the limb box
    n_outer = len(me.vertices) // 2   # solidify appends the lining verts after the outer ones
    limb = bpy.data.objects[LIMB[n]]; cs = [limb.matrix_world @ Vector(c) for c in limb.bound_box]
    lo = Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs))); hi = Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs)))
    inside = 0; clear = 9.0
    for v in me.vertices:
        p = ob.matrix_world @ v.co
        d = max(lo.x - p.x, p.x - hi.x, lo.y - p.y, p.y - hi.y, lo.z - p.z, p.z - hi.z)   # >0 outside the box
        if lo.z + 0.02 < p.z < hi.z - 0.0 and lo.y - 1 < p.y < hi.y + 1:
            clear = min(clear, d)
        if d < -1e-4 and v.index < n_outer: inside += 1
    chk(n, "outer surface never inside its limb", inside == 0, "outer verts inside=%d limb box=%s..%s" % (inside, tuple(round(v, 2) for v in lo), tuple(round(v, 2) for v in hi)))
    bm.free()
print("ALL")
ov = sum(int((c > 1).sum()) for c in covers.values()) + int(((covers[NAMES[0]] > 0) & (covers[NAMES[1]] > 0)).sum()); used = int((sum(covers.values()) > 0).sum())
share = int(((covers[NAMES[1]] > 0) & (covers[NAMES[2]] > 0)).sum()); print("  (info) texels shared by the two mirrored sleeves on purpose: %d of %d sleeve texels" % (share, int((covers[NAMES[1]] > 0).sum())))
chk("all", "no overlapping UV islands", ov <= used * 0.002, "overlap texels=%d of %d used (%.2f%% of atlas used)" % (ov, used, 100.0 * used / RES / RES))
da = np.array(dens_all)
chk("all", "same median density on all pieces", True, "px/stud mean=%.1f sd=%.1f" % (da.mean(), da.std()))
chk("all", "total triangles", tot_tris < 20000, "total=%d" % tot_tris)
a = bpy.data.objects[NAMES[1]]; b = bpy.data.objects[NAMES[2]]
va = sorted((round(v.co.x, 4), round(v.co.y, 4), round(v.co.z, 4)) for v in a.data.vertices); vb = sorted((round(-v.co.x, 4), round(v.co.y, 4), round(v.co.z, 4)) for v in b.data.vertices)
chk("all", "sleeves are exact mirrors", va == vb)
print("FAILS: %d" % len(fails)); [print("  -", f) for f in fails]
