import bpy
# Caminho do R6IK.blend original: defina antes de rodar, ex.: bpy.app.driver_namespace["r6_rig_path"] = r"D:\\pasta\\R6IK.blend"
p = bpy.app.driver_namespace["r6_rig_path"]
with bpy.data.libraries.load(p, link=False) as (src, dst):
    dst.objects = ["__Rig", "Armature"]
out = []
for tmp in dst.objects:
    base = tmp.name.split(".")[0]
    mine = bpy.data.objects[base]
    n = 0
    for pb in tmp.pose.bones:
        mb = mine.pose.bones.get(pb.name)
        if not mb:
            continue
        diff = (pb.rotation_mode != mb.rotation_mode) or (pb.rotation_quaternion - mb.rotation_quaternion).magnitude > 1e-5
        mb.rotation_mode = pb.rotation_mode
        mb.rotation_quaternion = pb.rotation_quaternion
        mb.rotation_euler = pb.rotation_euler
        mb.rotation_axis_angle = pb.rotation_axis_angle
        mb.location = pb.location
        mb.scale = pb.scale
        if diff:
            n += 1; out.append("%s:%s mode=%s q=%s e=%s" % (base, pb.name, pb.rotation_mode, tuple(round(v, 3) for v in pb.rotation_quaternion), tuple(round(v, 3) for v in pb.rotation_euler)))
    data = tmp.data
    bpy.data.objects.remove(tmp, do_unlink=True)
    if data.users == 0:
        bpy.data.armatures.remove(data)
bpy.context.view_layer.update()
print("\n".join(out) or "no differences")
