# Acabamento da Nezuko: desliga o vento, pose de descanso, margem do atlas, auditoria, exporta e salva.
import bpy, os, json, math, numpy as np
from mathutils import Vector, Quaternion
ns = bpy.app.driver_namespace
OUT = "<PASTA_SAIDA>"
os.makedirs(OUT, exist_ok=True)
col = bpy.data.collections["Nezuko"]
win = bpy.context.window_manager.windows[0]
if bpy.context.screen and bpy.context.screen.is_animation_playing:
    with bpy.context.temp_override(window=win): bpy.ops.screen.animation_cancel(restore_frame=False)
rigs = [o for o in col.all_objects if o.type == 'ARMATURE']
for ao in rigs:
    ao.data.pose_position = 'POSE'
    if ao.animation_data and ao.animation_data.action:
        ao.animation_data.action.use_fake_user = True; ao.animation_data.action = None
    for pb in ao.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = Quaternion((1, 0, 0, 0)); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
meshes = sorted([o for o in col.all_objects if o.type == 'MESH'], key=lambda o: o.name)
def img_of(o):
    for n in o.active_material.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image: return n.image
by_img = {}
for o in meshes: by_img.setdefault(img_of(o).name, []).append(o)
# ---- margem: estica a cor da borda de cada ilha para o vazio (sem isso o fundo vaza na beirada de longe)
R = 1024; rep_m = {}
for iname, obs in by_img.items():
    img = bpy.data.images[iname]; mask = np.zeros((R, R), bool)
    for o in obs:
        me = o.data; uv = me.uv_layers["UVMap"].data
        for p in me.polygons:
            a = [(uv[l].uv[0] * R, uv[l].uv[1] * R) for l in p.loop_indices]
            for t in range(1, len(a) - 1):
                (x0, y0), (x1, y1), (x2, y2) = a[0], a[t], a[t + 1]
                d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
                if abs(d) < 1e-9: continue
                xa = max(0, int(math.floor(min(x0, x1, x2)))); xb = min(R - 1, int(math.ceil(max(x0, x1, x2)))); ya = max(0, int(math.floor(min(y0, y1, y2)))); yb = min(R - 1, int(math.ceil(max(y0, y1, y2))))
                if xb < xa or yb < ya: continue
                gx, gy = np.meshgrid(np.arange(xa, xb + 1) + 0.5, np.arange(ya, yb + 1) + 0.5)
                w0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / d; w1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / d; w2 = 1 - w0 - w1
                mask[ya:yb + 1, xa:xb + 1] |= (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
    px = np.empty(R * R * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(R, R, 4)
    c = px[:, :, :3].copy(); filled = mask.copy()
    for it in range(12):
        acc = np.zeros_like(c); cnt = np.zeros((R, R), np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0: continue
                f = np.roll(np.roll(filled, dy, 0), dx, 1); cc = np.roll(np.roll(c, dy, 0), dx, 1)
                if dy == 1: f[0, :] = False
                if dy == -1: f[-1, :] = False
                if dx == 1: f[:, 0] = False
                if dx == -1: f[:, -1] = False
                acc += cc * f[:, :, None]; cnt += f
        new = (~filled) & (cnt > 0); c[new] = acc[new] / cnt[new][:, None]; filled |= new
    px[:, :, :3] = c; px[:, :, 3] = 1.0; img.pixels.foreach_set(px.ravel()); img.update()
    rep_m[iname] = round(100.0 * mask.mean(), 1)
    p = os.path.join(OUT, iname.replace("Nz_", "Nezuko_") + ".png"); img.filepath_raw = p; img.file_format = 'PNG'; img.save()
print("MARGEM + PNG:", rep_m)
# ---- auditoria
def limb_of(o):
    p = o.parent
    return p.parent.name if p and p.type == 'ARMATURE' else p.name
def bbox(o):
    pts = [o.matrix_world @ v.co for v in o.data.vertices]
    return Vector([min(q[i] for q in pts) for i in range(3)]), Vector([max(q[i] for q in pts) for i in range(3)])
def rbx(v): return [round(v.x, 4), round(v.z, 4), round(-v.y, 4)]
info = {}; total = 0; bad = []
for o in meshes:
    me = o.data; me.uv_layers.active = me.uv_layers["UVMap"]; me.uv_layers["UVMap"].active_render = True
    tris = sum(len(p.vertices) - 2 for p in me.polygons); total += tris
    uvd = me.uv_layers["UVMap"].data; us = [d.uv[0] for d in uvd]; vs = [d.uv[1] for d in uvd]
    uv_ok = min(us) >= 0 and max(us) <= 1 and min(vs) >= 0 and max(vs) <= 1
    rig = o.parent if o.parent and o.parent.type == 'ARMATURE' else None
    mi = 0; unw = 0
    if rig:
        bn = set(b.name for b in rig.data.bones); gi = {g.index for g in o.vertex_groups if g.name in bn}
        for v in me.vertices:
            gs = [g for g in v.groups if g.group in gi and g.weight > 1e-4]; mi = max(mi, len(gs))
            if not gs: unw += 1
    mn, mx = bbox(o); lo = bpy.data.objects[limb_of(o)]; lmn, lmx = bbox(lo)
    info[o.name] = {"limb": lo.name, "tris": tris, "textura": img_of(o).name.replace("Nz_", "Nezuko_") + ".png",
                    "size_studs": [round((mx - mn).x, 3), round((mx - mn).z, 3), round((mx - mn).y, 3)],
                    "offset_from_limb": rbx((mn + mx) / 2 - (lmn + lmx) / 2), "uv_0_1": uv_ok,
                    "bones": len(rig.data.bones) if rig else 0, "max_influences": mi, "sem_peso": unw}
    if not uv_ok or mi > 4 or unw: bad.append(o.name)
print("AUDITORIA total tris=%d | problemas: %s" % (total, bad or "nenhum"))
for k, v in info.items(): print("  %-26s %-10s tris=%5d bones=%3d infl=%d sem_peso=%d uv_ok=%s" % (k, v["limb"], v["tris"], v["bones"], v["max_influences"], v["sem_peso"], v["uv_0_1"]))
assert not bad, bad
# ---- exportar
def sel(lst):
    bpy.ops.object.select_all(action='DESELECT')
    for o in lst: o.select_set(True)
    bpy.context.view_layer.objects.active = lst[0]
kw = dict(export_selected_objects=True, forward_axis='NEGATIVE_Z', up_axis='Y', export_materials=False,
          export_triangulated_mesh=True, export_normals=True, export_uv=True, apply_modifiers=False)
for o in meshes:
    sel([o]); bpy.ops.wm.obj_export(filepath=os.path.join(OUT, o.name.replace("Nz_", "Nezuko_") + ".obj"), **kw)
sel(meshes); bpy.ops.wm.obj_export(filepath=os.path.join(OUT, "Nezuko_Completo.obj"), **kw)
fk = dict(use_selection=True, global_scale=0.01, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Z', axis_up='Y',
          mesh_smooth_type='FACE', bake_anim=False, path_mode='AUTO', embed_textures=False)
sel(meshes); bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Nezuko_Completo.fbx"), object_types={'MESH'}, **fk)
for o in meshes:
    rig = o.parent if o.parent and o.parent.type == 'ARMATURE' else None
    if not rig: continue
    sel([o, rig]); bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, o.name.replace("Nz_", "Nezuko_") + "_Bones.fbx"),
                                           object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, use_armature_deform_only=True, **fk)
bpy.ops.object.select_all(action='DESELECT')
info["_textura"] = {"tamanho": 1024, "uv_atlas": "UVMap", "uv_tecido": "Padrao", "total_tris": total,
                    "fonte": "pintada a mao no Texture Paint do Blender, pincelada por pincelada"}
with open(os.path.join(OUT, "nezuko_info.json"), "w") as f: json.dump(info, f, indent=1)
for o in meshes:
    n = o.name.replace("Nz_", "Nezuko_"); vt = [tuple(map(float, l.split()[1:3])) for l in open(os.path.join(OUT, n + ".obj")) if l.startswith("vt ")]
    assert 0 <= min(min(a, b) for a, b in vt) and max(max(a, b) for a, b in vt) <= 1, n
print("EXPORT ok:", sorted(os.listdir(OUT)))
# ---- salvar
for m in [m for m in bpy.data.materials if m.users == 0]: bpy.data.materials.remove(m)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Nezuko_R6.blend"))
print("SALVO blend | acoes:", [a.name for a in bpy.data.actions])
