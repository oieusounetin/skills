import bpy, os, json
from mathutils import Vector
OUT = bpy.app.driver_namespace["haori_dir"]
os.makedirs(OUT, exist_ok=True)
bpy.context.view_layer.update()
limb = {"Haori_Torso": "Torso", "Haori_Manga_Direita": "Right Arm", "Haori_Manga_Esquerda": "Left Arm"}
info = {}
def bbox(o):
    pts = [o.matrix_world @ v.co for v in o.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    return mn, mx
def rbx(v):
    return [round(v.x, 4), round(v.z, 4), round(-v.y, 4)]
objs = []
for n in limb:   # exporters and Roblox must get the atlas UV, never the cloth UV
    m = bpy.data.objects[n].data; m.uv_layers.active = m.uv_layers["UVMap"]; m.uv_layers["UVMap"].active_render = True
for name, lname in limb.items():
    o = bpy.data.objects[name]; ao = bpy.data.objects[name + "_Rig"]
    # refuse to export a posed cloth rig
    for pb in ao.pose.bones:
        assert abs(pb.rotation_quaternion.w - 1) < 1e-6 and pb.location.length < 1e-6, "pose not at rest: %s %s" % (ao.name, pb.name)
    me = o.data
    mn, mx = bbox(o); c = (mn + mx) / 2; size = mx - mn
    lmn, lmx = bbox(bpy.data.objects[lname]); lc = (lmn + lmx) / 2
    info[name] = {"limb": lname, "tris": sum(len(p.vertices) - 2 for p in me.polygons),
                  "size_studs": [round(size.x, 3), round(size.z, 3), round(size.y, 3)],
                  "offset_from_limb": rbx(c - lc),
                  "max_influences": max(len(v.groups) for v in me.vertices),
                  "bones": [b.name for b in ao.data.bones]}
    objs.append(o)
def sel(lst):
    bpy.ops.object.select_all(action='DESELECT')
    for o in lst:
        o.select_set(True)
    bpy.context.view_layer.objects.active = lst[0]
kw = dict(export_selected_objects=True, forward_axis='NEGATIVE_Z', up_axis='Y', export_materials=False,
          export_triangulated_mesh=True, export_normals=True, export_uv=True, apply_modifiers=True)
for o in objs:
    sel([o]); bpy.ops.wm.obj_export(filepath=os.path.join(OUT, o.name + ".obj"), **kw)
sel(objs); bpy.ops.wm.obj_export(filepath=os.path.join(OUT, "Haori_Completo.obj"), **kw)
fk = dict(use_selection=True, global_scale=0.01, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Z', axis_up='Y',
          mesh_smooth_type='FACE', bake_anim=False, path_mode='AUTO', embed_textures=False)
sel(objs)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Haori_Completo.fbx"), object_types={'MESH'}, **fk)
for o in objs:      # skinned version: mesh + its cloth bones
    sel([o, bpy.data.objects[o.name + "_Rig"]])
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, o.name + "_Bones.fbx"), object_types={'ARMATURE', 'MESH'},
                             add_leaf_bones=False, use_armature_deform_only=True, **fk)
bpy.ops.object.select_all(action='DESELECT')
with open(os.path.join(OUT, "haori_info.json"), "w") as f:
    json.dump(info, f, indent=1)
ns = bpy.app.driver_namespace
info["_textura"] = {"cor": "Haori_Color.png", "tamanho": 1024, "uv_atlas": "UVMap", "uv_tecido": "Padrao",
                    "fonte": "pintada a mao no Texture Paint do Blender, pincelada por pincelada (scripts/2_pintar_a_mao.py)"}
with open(os.path.join(OUT, "haori_info.json"), "w") as f:
    json.dump(info, f, indent=1)
# check what was written: the OBJ must carry the atlas UVs (all inside 0..1), not the cloth UVs (which go to +-6)
for n in limb:
    vt = [tuple(map(float, l.split()[1:3])) for l in open(os.path.join(OUT, n + ".obj")) if l.startswith("vt ")]
    fc = sum(1 for l in open(os.path.join(OUT, n + ".obj")) if l.startswith("f "))
    print("OBJ %s: faces=%d vt=%d range u=%.3f..%.3f v=%.3f..%.3f %s" % (n, fc, len(vt), min(a for a, _ in vt), max(a for a, _ in vt), min(b for _, b in vt), max(b for _, b in vt), "OK atlas" if 0 <= min(min(a, b) for a, b in vt) and max(max(a, b) for a, b in vt) <= 1 else "WRONG UV SET"))
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "bones"} for k, v in info.items()}, indent=1))
