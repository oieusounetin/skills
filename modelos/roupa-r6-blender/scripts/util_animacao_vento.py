# Animacao de teste "vento" nos bones do tecido, so para VER o haori mexendo no Blender (aperte Espaco).
# Nao vai para o Roblox: la quem mexe os bones e o SmartBone. A pose de descanso continua intacta (o script 6 desliga a animacao antes de exportar).
import bpy, math
from mathutils import Quaternion, Vector
RIGS = ("Haori_Torso_Rig", "Haori_Manga_Direita_Rig", "Haori_Manga_Esquerda_Rig")
N = 48; scn = bpy.context.scene; rep = []
for an in RIGS:
    ao = bpy.data.objects[an]
    if ao.animation_data and ao.animation_data.action:
        old = ao.animation_data.action; ao.animation_data.action = None
        if old.users == 0: bpy.data.actions.remove(old)
    body = "Torso" in an; M = ao.matrix_world
    heads = [M @ b.head_local for b in ao.data.bones if b.name != "Base"]
    c = sum(heads, Vector()) / len(heads)
    roots = [b for b in ao.data.bones if b.name != "Base" and (b.parent is None or b.parent.name == "Base")]
    for ri, rb in enumerate(sorted(roots, key=lambda b: b.name)):
        chain = [rb]
        while chain[-1].children: chain.append(chain[-1].children[0])
        h = M @ rb.head_local; n = Vector((h.x - c.x, h.y - c.y, 0.0))
        n = n.normalized() if n.length > 1e-4 else Vector((0, 1, 0))
        toward_body = (not body) and n.dot(Vector((-1 if "Direita" in an else 1, 0, 0))) > 0.7     # lado da manga colado no corpo: nao mexe
        out_ax = n.cross(Vector((0, 0, 1)))                # girar + neste eixo joga a barra para FORA (nunca para dentro do corpo)
        ph0 = math.atan2(n.y, n.x)                         # a onda corre em volta da peca
        for k, bone in enumerate(chain):
            pb = ao.pose.bones[bone.name]; pb.rotation_mode = 'QUATERNION'
            R = (M @ bone.matrix_local).to_3x3().inverted()
            amp = (0.0 if toward_body else (1.6 + 1.5 * k) * (1.0 if body else 0.55))          # graus por bone; soma ao descer a corrente
            for f in range(1, N + 2, 2):
                t = 2 * math.pi * (f - 1) / N
                a_out = math.radians(amp) * (0.5 + 0.5 * math.sin(t - ph0 - 0.55 * k))          # so para fora
                a_side = math.radians(amp * 0.45) * math.sin(2 * t - 1.7 * ph0 - 0.4 * k)       # balanco de lado
                q = Quaternion((R @ out_ax).normalized(), a_out) @ Quaternion((R @ n).normalized(), a_side)
                pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
    if ao.animation_data and ao.animation_data.action: ao.animation_data.action.name = "Vento_" + an[6:-4]
    rep.append("%s: %d correntes" % (an, len(roots)))
scn.frame_start = 1; scn.frame_end = N; scn.render.fps = 24; scn.frame_set(ns_f := bpy.app.driver_namespace.get("anim_frame", 13))
bpy.context.view_layer.update()
print("ANIM ok | " + " | ".join(rep) + " | quadro %d" % ns_f)
