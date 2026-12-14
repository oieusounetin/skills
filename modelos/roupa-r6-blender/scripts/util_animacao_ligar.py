import bpy
m = {"Haori_Torso_Rig": "Vento_Torso", "Haori_Manga_Direita_Rig": "Vento_Manga_Direita", "Haori_Manga_Esquerda_Rig": "Vento_Manga_Esquerda"}
for an, act in m.items():
    ao = bpy.data.objects[an]
    if not ao.animation_data: ao.animation_data_create()
    ao.animation_data.action = bpy.data.actions[act]
    if hasattr(ao.animation_data, "action_slot") and ao.animation_data.action_slot is None and len(bpy.data.actions[act].slots):
        ao.animation_data.action_slot = bpy.data.actions[act].slots[0]
bpy.context.view_layer.update()
win = bpy.context.window_manager.windows[0]
if not win.screen.is_animation_playing:
    with bpy.context.temp_override(window=win): bpy.ops.screen.animation_play()
print("acoes:", [(a, bpy.data.objects[a].animation_data.action.name) for a in m], "| tocando:", bool(win.screen.is_animation_playing))
