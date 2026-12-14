import bpy
for k in [k for k in bpy.app.driver_namespace.keys() if str(k).startswith('np_cloth_')]: bpy.app.driver_namespace.pop(k)
print('cache limpo')

