import bpy, os
OUT = bpy.app.driver_namespace["haori_dir"]
img = bpy.data.images["Haori_Color"]; p = os.path.join(OUT, "Haori_Color.png")
img.filepath_raw = p; img.file_format = 'PNG'; img.save()
for n in ("Haori_Torso", "Haori_Manga_Direita", "Haori_Manga_Esquerda"):
    m = bpy.data.objects[n].data; m.uv_layers.active = m.uv_layers["UVMap"]
for m in [m for m in bpy.data.materials if m.name in ("Haori_Preview", "TP_TestMat") and m.users == 0]: bpy.data.materials.remove(m)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Haori_R6.blend"))
try:
    bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()
except Exception as e:
    print("relative paths:", e)
import numpy as np
a = np.empty(1024 * 1024 * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(-1, 4)[:, :3]
print("SALVO %s (%d bytes) | blend salvo | acoes: %s | cor media sRGB %s" % (os.path.basename(p), os.path.getsize(p), [x.name for x in bpy.data.actions], tuple(int(v * 255) for v in a.mean(axis=0))))
