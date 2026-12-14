# Animacao de teste "vento" para TODAS as pecas da Nezuko (haori, mangas, saias, cabelo). So para ver mexendo no Blender.
# Tudo balanca so para FORA do corpo (nunca entra no corpo). A pose de descanso fica intacta.
import bpy, math
from mathutils import Quaternion, Vector
N = 48; scn = bpy.context.scene; rep = []
rigs = [o for o in bpy.data.collections["Nezuko"].all_objects if o.type == 'ARMATURE']
for ao in rigs:
    an = ao.name
    if ao.animation_data and ao.animation_data.action:
        old = ao.animation_data.action; ao.animation_data.action = None
        if old.users == 0: bpy.data.actions.remove(old)
    hair = "Cabelo" in an; sleeve = "Manga" in an; M = ao.matrix_world
    heads = [M @ b.head_local for b in ao.data.bones if b.name != "Base"]
    c = (sum(heads, Vector()) / len(heads)) if sleeve else Vector((0, 0, 0))   # corpo e cabeca: centro no eixo do boneco
    roots = [b for b in ao.data.bones if b.name != "Base" and (b.parent is None or b.parent.name == "Base")]
    for rb in sorted(roots, key=lambda b: b.name):
        chain = [rb]
        while chain[-1].children: chain.append(chain[-1].children[0])
        h = M @ rb.head_local; n = Vector((h.x - c.x, h.y - c.y, 0.0))
        n = n.normalized() if n.length > 1e-4 else Vector((0, 1, 0))
        toward_body = sleeve and n.dot(Vector((-1 if "Direita" in an else 1, 0, 0))) > 0.7
        out_ax = n.cross(Vector((0, 0, 1))); ph0 = math.atan2(n.y, n.x)
        for k, bone in enumerate(chain):
            pb = ao.pose.bones[bone.name]; pb.rotation_mode = 'QUATERNION'
            R = (M @ bone.matrix_local).to_3x3().inverted()
            if hair: amp = 1.8 + 1.3 * k
            elif sleeve: amp = 0.0 if toward_body else (1.6 + 1.5 * k) * 0.55
            elif "Saia" in an: amp = (1.4 + 1.2 * k) * 0.8
            else: amp = 1.6 + 1.5 * k
            for f in range(1, N + 2, 2):
                t = 2 * math.pi * (f - 1) / N
                a_out = math.radians(amp) * (0.5 + 0.5 * math.sin(t - ph0 - 0.55 * k))
                a_side = math.radians(amp * (0.6 if hair else 0.45)) * math.sin(2 * t - 1.7 * ph0 - 0.4 * k)
                q = Quaternion((R @ out_ax).normalized(), a_out) @ Quaternion((R @ n).normalized(), a_side)
                pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
    if ao.animation_data and ao.animation_data.action: ao.animation_data.action.name = "Vento_" + an.replace("_Rig", "")
    rep.append("%s: %d correntes, %d bones" % (an, len(roots), len(ao.data.bones)))
scn.frame_start = 1; scn.frame_end = N; scn.render.fps = 24
win = bpy.context.window_manager.windows[0]
if not win.screen.is_animation_playing:
    with bpy.context.temp_override(window=win): bpy.ops.screen.animation_play()
print("VENTO ok\n" + "\n".join(rep) + "\ntocando: %s" % bool(win.screen.is_animation_playing))
