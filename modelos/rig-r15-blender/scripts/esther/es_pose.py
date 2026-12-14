import bpy, math, sys, mathutils
from mathutils import Vector as V, Euler
argv=sys.argv[sys.argv.index('--')+1:]
blend,outdir=argv[0],argv[1]
POSES={
 "andar":{"LeftUpperLeg":(35,0,0),"LeftLowerLeg":(-30,0,0),"RightUpperLeg":(-30,0,0),"LeftUpperArm":(-30,0,0),"RightUpperArm":(30,0,0),"RightLowerArm":(25,0,0),"UpperTorso":(0,0,8),"Head":(0,0,-8)},
 "bracos":{"LeftUpperArm":(0,0,80),"RightUpperArm":(0,0,-80),"LeftLowerArm":(45,0,0),"RightLowerArm":(45,0,0),"Head":(15,0,20),"UpperTorso":(0,0,-15)},
 "sentar":{"LeftUpperLeg":(85,0,0),"RightUpperLeg":(80,0,0),"LeftLowerLeg":(-85,0,0),"RightLowerLeg":(-80,0,0),"UpperTorso":(-10,0,0),"LeftUpperArm":(40,0,0),"RightUpperArm":(40,0,0)},
 "sentar2":{"LeftUpperLeg":(85,0,0),"RightUpperLeg":(80,0,0),"LeftLowerLeg":(-85,0,0),"RightLowerLeg":(-80,0,0),"UpperTorso":(-10,0,0),"LeftUpperArm":(40,0,0),"RightUpperArm":(40,0,0),"SaiaFrente":(75,0,0),"SaiaEsquerda":(35,0,0),"SaiaDireita":(35,0,0)},
 "chute":{"RightUpperLeg":(70,0,-15),"LeftUpperLeg":(-20,0,0),"UpperTorso":(-15,20,0),"LowerTorso":(0,-10,0),"Head":(-10,0,0),"LeftUpperArm":(0,0,55)},
}
VIEWS={"frente":(0,5),"lado":(90,5),"diag":(35,15),"costas":(200,10)}
bpy.ops.wm.open_mainfile(filepath=blend)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='VERTEX'; sh.show_cavity=True
sc.render.resolution_x=560; sc.render.resolution_y=720
rig=bpy.data.objects["Esther_Rig"]; rig.hide_render=True
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=6.6
ctr=V((0,0,2.75))
which=argv[2].split(',') if len(argv)>2 else list(POSES)
for pn in which:
    for pb in rig.pose.bones: pb.rotation_mode='XYZ'; pb.rotation_euler=(0,0,0)
    for b,(x,y,z) in POSES[pn].items(): rig.pose.bones[b].rotation_euler=(math.radians(x),math.radians(y),math.radians(z))
    bpy.context.view_layer.update()
    for vn,(az,el) in VIEWS.items():
        a=math.radians(az); e=math.radians(el); d=20
        cam.location=ctr+V((d*math.sin(a)*math.cos(e),-d*math.cos(a)*math.cos(e),d*math.sin(e)))
        cam.rotation_euler=(ctr-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f"{outdir}/EP_{pn}_{vn}.png"; bpy.ops.render.render(write_still=True)
