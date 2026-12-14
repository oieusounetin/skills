import bpy, math, sys
from mathutils import Vector as V
a=sys.argv[sys.argv.index('--')+1:]
blend,out,pose=a[0],a[1],a[2]; az,el,cx,cy,cz,sc_=map(float,a[3:9])
exec(open(a[9]).read().split("VIEWS=")[0].split("POSES=",1)[0])  # nada
src=open(a[9]).read(); ns={}; exec("POSES="+src.split("POSES=",1)[1].split("VIEWS=")[0],ns)
bpy.ops.wm.open_mainfile(filepath=blend)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='VERTEX'; sh.show_cavity=True
sc.render.resolution_x=800; sc.render.resolution_y=800
rig=bpy.data.objects["Esther_Rig"]; rig.hide_render=True
for b,(x,y,z) in ns["POSES"][pose].items():
    pb=rig.pose.bones[b]; pb.rotation_mode='XYZ'; pb.rotation_euler=(math.radians(x),math.radians(y),math.radians(z))
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=sc_
ctr=V((cx,cy,cz)); A=math.radians(az); E=math.radians(el)
cam.location=ctr+V((20*math.sin(A)*math.cos(E),-20*math.cos(A)*math.cos(E),20*math.sin(E)))
cam.rotation_euler=(ctr-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
