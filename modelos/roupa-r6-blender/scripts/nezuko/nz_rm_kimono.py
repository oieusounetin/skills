import bpy
for n in [o.name for o in bpy.data.objects if o.name.startswith('Nz_Quimono')]:
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
for a in [a for a in bpy.data.armatures if a.users == 0]: bpy.data.armatures.remove(a)
for m in [m for m in bpy.data.meshes if m.users == 0]: bpy.data.meshes.remove(m)
for a in [a for a in bpy.data.actions if 'Quimono' in a.name]: bpy.data.actions.remove(a)
print("quimono limpo")
