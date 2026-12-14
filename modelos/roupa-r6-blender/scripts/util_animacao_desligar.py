import bpy
from mathutils import Quaternion
ns = bpy.app.driver_namespace; keep = {}
win = bpy.context.window_manager.windows[0]
if bpy.context.screen and bpy.context.screen.is_animation_playing:
    with bpy.context.temp_override(window=win): bpy.ops.screen.animation_cancel(restore_frame=False)
for an in ("Haori_Torso_Rig", "Haori_Manga_Direita_Rig", "Haori_Manga_Esquerda_Rig"):
    ao = bpy.data.objects[an]
    if ao.animation_data and ao.animation_data.action:
        keep[an] = ao.animation_data.action.name; ao.animation_data.action.use_fake_user = True; ao.animation_data.action = None
    for pb in ao.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = Quaternion((1, 0, 0, 0)); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
ns["anim_keep"] = keep; bpy.context.view_layer.update(); print("ANIM off", keep)
