import bpy, math, mathutils
# args injected by caller through bpy.app.driver_namespace
ns = bpy.app.driver_namespace
az = ns.get("v_az", -90.0); el = ns.get("v_el", 10.0); dist = ns.get("v_dist", 11.0)
tgt = ns.get("v_tgt", (0, 0, 2.6)); shade = ns.get("v_shade", "MATERIAL")
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas:
        if a.type == 'VIEW_3D':
            sp = a.spaces[0]
            r3d = sp.region_3d
            r3d.view_perspective = 'PERSP'
            r3d.view_location = tgt
            r3d.view_distance = dist
            # camera sits at azimuth az (deg, 0=+X, -90=-Y) looking at target
            e = mathutils.Euler((math.radians(90 - el), 0, math.radians(az + 90)), 'XYZ')
            r3d.view_rotation = e.to_quaternion()
            sp.shading.type = shade; sp.shading.show_backface_culling = ns.get('v_cull', False)
            if shade == 'SOLID':
                sp.shading.color_type = ns.get('v_ct', 'TEXTURE'); sp.shading.light = ns.get('v_light', 'FLAT'); sp.shading.show_object_outline = False; sp.shading.show_cavity = False
            sp.overlay.show_overlays = ns.get("v_overlay", False)
print("ok")
