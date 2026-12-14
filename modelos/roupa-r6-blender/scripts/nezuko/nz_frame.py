import bpy
win = bpy.context.window_manager.windows[0]
if win.screen.is_animation_playing:
    with bpy.context.temp_override(window=win): bpy.ops.screen.animation_cancel(restore_frame=False)
f = bpy.app.driver_namespace.get("nz_f", 13); bpy.context.scene.frame_set(f); bpy.context.view_layer.update(); print("quadro", f)
