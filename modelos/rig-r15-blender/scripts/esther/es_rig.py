import bpy, mathutils, math
from mathutils import Vector as V
W=r"<PASTA_SAIDA>"
bpy.ops.wm.open_mainfile(filepath=W+"/Esther_import.blend")
# 1) nomes claros
REN={"Startercharacter 12":"UpperTorso_Geo","Startercharacter 11":"LowerTorso_Geo","Startercharacter 8":"Head_Geo",
"Neck":"Pescoco_Geo","RightEar":"Brincos_Geo","Startercharacter":"LeftUpperArm_Geo","Startercharacter 2":"LeftLowerArm_Geo",
"Startercharacter 4":"LeftHand_Geo","Startercharacter 1":"RightUpperArm_Geo","Startercharacter 3":"RightLowerArm_Geo",
"Startercharacter 5":"RightHand_Geo","Startercharacter 7":"LeftUpperLeg_Geo","Startercharacter 14":"LeftLowerLeg_Geo",
"Startercharacter 13":"RightUpperLeg_Geo","Startercharacter 9":"RightLowerLeg_Geo","Mesh 1":"LeftFoot_Geo","Mesh 1.001":"RightFoot_Geo",
"Startercharacter 15":"Vestido_Geo","Tubo":"Cinto_Geo","samor_1125_11":"Cabelo_Geo"}
for o in list(bpy.data.objects):
    if o.type!='MESH': bpy.data.objects.remove(o)
for k,v in REN.items(): bpy.data.objects[k].name=v
meshes=[o for o in bpy.data.objects if o.type=='MESH']
assert len(meshes)==20, len(meshes)
# 2) congelar transformações (tudo no espaço do mundo, sem pais)
for o in meshes:
    mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
for o in meshes:
    if o.data.users>1: o.data=o.data.copy()
    o.data.transform(o.matrix_world); o.matrix_world=mathutils.Matrix.Identity(4)
# 3) centralizar (só move, não muda tamanho): centro em x/y no zero, pés no chão
pts=[v.co for o in meshes for v in o.data.vertices]
cx=(min(p.x for p in pts)+max(p.x for p in pts))/2; cy=(min(p.y for p in pts)+max(p.y for p in pts))/2; mz=min(p.z for p in pts)
off=V((-cx,-cy,-mz))
for o in meshes: o.data.transform(mathutils.Matrix.Translation(off))
print("deslocado", tuple(round(x,3) for x in off))
G=lambda n: bpy.data.objects[n+"_Geo"]
def bb(o):
    c=[v.co for v in o.data.vertices]; return V([min(p[i] for p in c) for i in range(3)]),V([max(p[i] for p in c) for i in range(3)])
def centroid_band(o,z0,z1):
    c=[v.co for v in o.data.vertices if z0<=v.co.z<=z1]
    if not c: c=[v.co for v in o.data.vertices]
    return sum(c,V())/len(c)
def joint(parent,child):
    pmn,pmx=bb(parent); cmn,cmx=bb(child)
    z=(pmn.z+cmx.z)/2  # meio da sobreposição
    c=centroid_band(child,z-0.08,z+0.08); return V((c.x,c.y,z))
J={}
for s in ("Left","Right"):
    ua,la,h=G(s+"UpperArm"),G(s+"LowerArm"),G(s+"Hand")
    mn,mx=bb(ua); w=mx.x-mn.x
    c=centroid_band(ua,mx.z-w*0.6,mx.z-w*0.4); J[s+"Shoulder"]=V((c.x,c.y,mx.z-w*0.5))
    J[s+"Elbow"]=joint(ua,la); J[s+"Wrist"]=joint(la,h)
    hm,hx=bb(h); c=centroid_band(h,hm.z,hm.z+0.1); J[s+"HandTip"]=V((c.x,c.y,hm.z+0.05))
    ul,ll,f=G(s+"UpperLeg"),G(s+"LowerLeg"),G(s+"Foot")
    mn,mx=bb(ul); c=centroid_band(ul,mx.z-0.25,mx.z); J[s+"Hip"]=V((c.x,c.y,mx.z-0.2))
    J[s+"Knee"]=joint(ul,ll); J[s+"Ankle"]=joint(ll,f)
    fm,fx=bb(f); J[s+"Toe"]=V((J[s+"Ankle"].x,fm.y+0.05,0.06))
ltm,ltx=bb(G("LowerTorso")); utm,utx=bb(G("UpperTorso")); hm,hx=bb(G("Head"))
cL=centroid_band(G("LowerTorso"),ltm.z,ltx.z)
J["Root"]=V((0,cL.y,0)); J["Hips"]=V((0,cL.y,(J["LeftHip"].z+J["RightHip"].z)/2+0.05))
J["Waist"]=V((0,cL.y,(utm.z+ltx.z)/2))
cn=centroid_band(G("Pescoco"),utx.z-0.1,utx.z+0.05); J["Neck"]=V((0,cn.y,utx.z-0.02))
J["HeadTop"]=V((0,cn.y,hx.z))
J["Chest"]=V((0,J["Waist"].y,J["Neck"].z))
for k in sorted(J): print(f"{k:14s}", tuple(round(x,3) for x in J[k]))
# 4) esqueleto com os nomes do R15 do Roblox
arm=bpy.data.armatures.new("Esther_Rig"); ao=bpy.data.objects.new("Esther_Rig",arm)
bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao
ao.show_in_front=True; arm.display_type='OCTAHEDRAL'
bpy.ops.object.mode_set(mode='EDIT'); eb=arm.edit_bones
def bone(n,h,t,par=None,conn=False):
    b=eb.new(n); b.head=h; b.tail=t; b.roll=0
    if par: b.parent=eb[par]; b.use_connect=conn
    return b
bone("Root",J["Root"],J["Root"]+V((0,0.6,0)))
bone("HumanoidRootNode",J["Hips"],J["Hips"]+V((0,0.5,0)),"Root")
bone("LowerTorso",J["Hips"],J["Waist"],"HumanoidRootNode")
bone("UpperTorso",J["Waist"],J["Neck"],"LowerTorso",True)
bone("Head",J["Neck"],J["HeadTop"],"UpperTorso",True)
for s in ("Left","Right"):
    bone(s+"UpperArm",J[s+"Shoulder"],J[s+"Elbow"],"UpperTorso")
    bone(s+"LowerArm",J[s+"Elbow"],J[s+"Wrist"],s+"UpperArm",True)
    bone(s+"Hand",J[s+"Wrist"],J[s+"HandTip"],s+"LowerArm",True)
    bone(s+"UpperLeg",J[s+"Hip"],J[s+"Knee"],"LowerTorso")
    bone(s+"LowerLeg",J[s+"Knee"],J[s+"Ankle"],s+"UpperLeg",True)
    bone(s+"Foot",J[s+"Ankle"],J[s+"Toe"],s+"LowerLeg",True)
vm,vx=bb(G("Vestido")); zt=J["Hips"].z+0.08; zb=vm.z+0.05
SK={"SaiaFrente":(0,-1),"SaiaTras":(0,1),"SaiaEsquerda":(1,0),"SaiaDireita":(-1,0)}
for n,(dx,dy) in SK.items():
    def ext(z0,z1):
        c=[v.co for v in G("Vestido").data.vertices if z0<=v.co.z<=z1]
        return max((p.x*dx+p.y*dy) for p in c)
    rt=ext(zt-0.1,zt+0.1)*0.7; rb=ext(zb,zb+0.15)
    bone(n,V((dx*rt,J["Hips"].y+dy*rt,zt)),V((dx*rb,J["Hips"].y+dy*rb,zb)),"LowerTorso")
for b in eb:
    if b.name not in ("Root","HumanoidRootNode") and not b.name.startswith("Right"):
        b.align_roll(V((0,-1,0)) if abs((b.tail-b.head).normalized().y)<0.9 else V((0,0,1)))
for b in eb:
    if b.name.startswith("Right"):
        L=eb["Left"+b.name[5:]]
        b.head=V((-L.head.x,L.head.y,L.head.z)); b.tail=V((-L.tail.x,L.tail.y,L.tail.z)); b.roll=-L.roll
for n,(dx,dy) in SK.items(): eb[n].align_roll(V((0,0,1)))
bpy.ops.object.mode_set(mode='OBJECT')
# 5) pesos
def ss(a,b,x):
    t=max(0.0,min(1.0,(x-a)/(b-a))); return t*t*(3-2*t)
RIGID={"UpperTorso":"UpperTorso","LowerTorso":"LowerTorso","Head":"Head","Brincos":"Head","Cabelo":"Head"}
for s in ("Left","Right"):
    for p in ("UpperArm","LowerArm","Hand","UpperLeg","LowerLeg","Foot"): RIGID[s+p]=s+p
zW=J["Waist"].z; zH=J["Hips"].z; zN=J["Neck"].z
def roupa(co):
    w={}
    up=ss(zW-0.12,zW+0.12,co.z)        # cintura: mistura tronco de cima / de baixo
    w["UpperTorso"]=up; low=1-up
    s=ss(zH+0.15,zH-0.20,co.z)*0.95     # saia: logo abaixo do quadril já segue a coxa (dobra fica no quadril)
    side=ss(-0.12,0.12,co.x)            # +x = lado esquerdo da personagem
    w["LeftUpperLeg"]=low*s*side; w["RightUpperLeg"]=low*s*(1-side)
    k=ss(zH+0.15,zH-0.15,co.z)          # abaixo do quadril: o resto vai para os ossos da saia
    rest=low*(1-s); w["LowerTorso"]=rest*(1-k)
    th=math.atan2(co.x,-(co.y-J["Hips"].y))   # 0=frente, +90=esquerda
    ang={"SaiaFrente":0,"SaiaEsquerda":math.pi/2,"SaiaTras":math.pi,"SaiaDireita":-math.pi/2}
    for n,a in ang.items():
        d=abs((th-a+math.pi)%(2*math.pi)-math.pi)
        if d<math.pi/2: w[n]=rest*k*math.cos(d)**2
    return w
def pescoco(co):
    h=ss(zN-0.2,zN+0.12,co.z); return {"Head":h,"UpperTorso":1-h}
def coxa(side):
    def f(co):
        zh=zH; l=ss(zh+0.15,zh-0.20,co.z)   # topo da coxa fica preso no quadril
        return {side+"UpperLeg":l,"LowerTorso":1-l}
    return f
def corpo(co):
    up=ss(zW-0.12,zW+0.12,co.z); return {"UpperTorso":up,"LowerTorso":1-up}
def quadril(co):   # bumbum por baixo do vestido dobra igual ao vestido
    w=roupa(co); r=sum(x for k,x in w.items() if k.startswith("Saia"))
    w={k:x for k,x in w.items() if not k.startswith("Saia")}; w["LowerTorso"]=w.get("LowerTorso",0)+r; return w
FIELD={"UpperTorso":corpo,"LowerTorso":quadril,"Vestido":roupa,"Cinto":roupa,"Pescoco":pescoco,"LeftUpperLeg":coxa("Left"),"RightUpperLeg":coxa("Right")}
for k in ("LeftUpperLeg","RightUpperLeg","UpperTorso","LowerTorso"): RIGID.pop(k)
for o in meshes:
    key=o.name[:-4]
    for g in list(o.vertex_groups): o.vertex_groups.remove(g)
    groups={}
    def grp(n):
        if n not in groups: groups[n]=o.vertex_groups.new(name=n)
        return groups[n]
    if key in RIGID:
        grp(RIGID[key]).add([v.index for v in o.data.vertices],1.0,'REPLACE')
    else:
        f=FIELD[key]
        for v in o.data.vertices:
            ws={k:x for k,x in f(v.co).items() if x>1e-4}; tot=sum(ws.values())
            for k,x in sorted(ws.items(),key=lambda kv:-kv[1])[:4]: grp(k).add([v.index],x/tot,'REPLACE')
    md=o.modifiers.new("Armature",'ARMATURE'); md.object=ao
    o.parent=ao
# 6) checagem
bad=0; unw=0
for o in meshes:
    for v in o.data.vertices:
        n=len([g for g in v.groups if g.weight>1e-4])
        if n>4: bad+=1
        if n==0: unw+=1
print("mais de 4 ossos:",bad,"sem peso:",unw)
bpy.ops.wm.save_as_mainfile(filepath=W+"/Esther_Rig.blend")
print("salvo")
