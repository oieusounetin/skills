import bpy
for n in [o.name for o in bpy.data.objects if o.name.startswith('Nz_Haori')]:
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
for a in [a for a in bpy.data.armatures if a.users == 0]: bpy.data.armatures.remove(a)
for m in [m for m in bpy.data.meshes if m.users == 0]: bpy.data.meshes.remove(m)
im = bpy.data.images.get('Nz_Haori_Color')
if im: bpy.data.images.remove(im)
for a in [a for a in bpy.data.actions if 'Haori' in a.name or a.name.endswith('.001')]: bpy.data.actions.remove(a)
g = bpy.data.collections.get("Nezuko_Guardado")
if not g:
    g = bpy.data.collections.new("Nezuko_Guardado"); bpy.context.scene.collection.children.link(g)
nz = bpy.data.collections["Nezuko"]
for n in ("Nz_Perneira_Direita", "Nz_Perneira_Esquerda", "Nz_Sandalia_Direita", "Nz_Sandalia_Esquerda"):
    o = bpy.data.objects.get(n)
    if o and o.name in nz.objects: nz.objects.unlink(o); g.objects.link(o)
lc = bpy.context.view_layer.layer_collection.children.get("Nezuko_Guardado")
if lc: lc.exclude = True
print("Nezuko:", sorted(o.name for o in nz.all_objects)); print("guardado:", sorted(o.name for o in g.objects))
