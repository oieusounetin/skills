import bpy
W=r"<PASTA_SAIDA>"
bpy.ops.wm.open_mainfile(filepath=W+"/Esther_Rig.blend")
arm=bpy.data.objects["Esther_Rig"].data
for n in ("Corpo","Saia"):
    if n not in arm.collections: arm.collections.new(n)
for b in arm.bones:
    arm.collections["Saia" if b.name.startswith("Saia") else "Corpo"].assign(b)
for pb in bpy.data.objects["Esther_Rig"].pose.bones:
    pb.rotation_mode='XYZ'; pb.rotation_euler=(0,0,0); pb.location=(0,0,0); pb.scale=(1,1,1)
bpy.ops.wm.save_as_mainfile(filepath=W+"/Esther_Rig.blend")
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects: o.select_set(o.type in ('MESH','ARMATURE'))
bpy.ops.export_scene.fbx(filepath=W+"/Esther_Rig.fbx", use_selection=True, object_types={'ARMATURE','MESH'},
    apply_scale_options='FBX_SCALE_UNITS', add_leaf_bones=False, bake_anim=False, use_custom_props=True,
    path_mode='COPY', embed_textures=True, mesh_smooth_type='FACE', use_armature_deform_only=False)
print("exportado")
