# So para as fotos: o boneco de teste fica cor de pele (debaixo da roupa e o corpo do jogador). Nao vai na exportacao.
import bpy
m = bpy.data.materials.get("Nz_Pele_Teste") or bpy.data.materials.new("Nz_Pele_Teste")
m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (1.0, 0.72, 0.56, 1); b.inputs["Roughness"].default_value = 0.8
m.diffuse_color = (1.0, 0.72, 0.56, 1)
for n in ("Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg"):
    o = bpy.data.objects[n]; o.data.materials.clear(); o.data.materials.append(m)
print("boneco cor de pele")
