import bpy, math
W=r"<PASTA_SAIDA>"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=W+"/Esther_Rig.fbx")
arms=[o for o in bpy.data.objects if o.type=='ARMATURE']; ms=[o for o in bpy.data.objects if o.type=='MESH']
a=arms[0]; print("armaduras",len(arms),"ossos",len(a.data.bones),"malhas",len(ms))
print("hierarquia:", [(b.name, b.parent.name if b.parent else None) for b in a.data.bones][:6])
semmod=[o.name for o in ms if not any(m.type=='ARMATURE' for m in o.modifiers)]; print("malhas sem rig:",semmod)
tris=0; big=[]
for o in ms:
    t=sum(len(p.vertices)-2 for p in o.data.polygons); tris+=t
    if t>20000: big.append((o.name,t))
print("tris total",tris,"acima de 20 mil:",big)
import mathutils
pts=[o.matrix_world@v.co for o in ms for v in o.data.vertices]
print("altura", round(max(p.z for p in pts)-min(p.z for p in pts),3), "escala obj", tuple(round(x,3) for x in a.scale))
pb=a.pose.bones["LeftUpperArm"]; pb.rotation_mode='XYZ'; pb.rotation_euler=(0,0,math.radians(80)); bpy.context.view_layer.update()
o=[m for m in ms if m.name.startswith("LeftHand")][0]; dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg)
mx=max((e.matrix_world@v.co).z for v in e.data.vertices); print("mão esquerda sobe ate z=",round(mx,2))
