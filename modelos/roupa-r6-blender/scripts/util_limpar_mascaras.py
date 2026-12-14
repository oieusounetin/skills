import bpy
gone = []
for n in ("Ombro_Mascara", "Retoque_Mascara", "dbg", "crop", "TP_T", "TP_M"):
    im = bpy.data.images.get(n)
    if im: bpy.data.images.remove(im); gone.append(n)
ip = bpy.context.scene.tool_settings.image_paint; ip.use_stencil_layer = False; ip.stencil_image = None
bpy.app.driver_namespace.pop("hp_mask_v", None)
print("imagens temporarias removidas:", gone, "| imagens que ficam:", [i.name for i in bpy.data.images])
