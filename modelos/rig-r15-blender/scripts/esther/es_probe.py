import bpy, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=r"<PASTA_SAIDA>/Esther_original.glb")
for o in sorted(bpy.data.objects, key=lambda o:o.name):
    if o.type=='MESH':
        ws=[o.matrix_world@mathutils.Vector(c) for c in o.bound_box]
        mn=[min(v[i] for v in ws) for i in range(3)]; mx=[max(v[i] for v in ws) for i in range(3)]
        mats=[m.name if m else None for m in o.data.materials]
        print(f"{o.name:28s} par={o.parent.name if o.parent else '-':24s} v={len(o.data.vertices):6d} min=({mn[0]:.2f},{mn[1]:.2f},{mn[2]:.2f}) max=({mx[0]:.2f},{mx[1]:.2f},{mx[2]:.2f}) hide={o.hide_get()} vis={o.visible_get()}")
    else:
        print(f"{o.name:28s} type={o.type} par={o.parent.name if o.parent else '-'} loc={tuple(round(x,2) for x in o.matrix_world.translation)}")
bpy.ops.wm.save_as_mainfile(filepath=r"<PASTA_SAIDA>/Esther_import.blend")
