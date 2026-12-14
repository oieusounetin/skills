# Retoque: cobre com o pincel os texels que nenhuma pincelada pegou (face torta da quina da manga).
# Mascara aberta so nesses texels (+3 px); pincel olhando de frente para cada triangulo da face.
import bpy, numpy as np, math
from mathutils import Vector
from bpy_extras.view3d_utils import location_3d_to_region_2d
ns = bpy.app.driver_namespace; R = 1024
bad = ns["streak_bad"]
m = bad.copy()
for _ in range(3):
    m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
U, V, P, Z = ns["qa_map"]; ci = np.floor(U + 0.5); cj = np.floor(V + 0.5)
m &= (((ci + cj) % 2) != 0) & (P == 2)
mk = bpy.data.images.get("Retoque_Mascara") or bpy.data.images.new("Retoque_Mascara", R, R, alpha=False)
a = np.zeros((R, R, 4), np.float32); a[:, :, 3] = 1; a[m, :3] = 1; mk.pixels.foreach_set(a.ravel()); mk.update()
img = bpy.data.images["Haori_Color"]
ob = bpy.data.objects["Haori_Manga_Direita"]; me = ob.data; mw = ob.matrix_world
win = bpy.context.window_manager.windows[0]
area = next(x for x in win.screen.areas if x.type == 'VIEW_3D'); region = next(r for r in area.regions if r.type == 'WINDOW'); rv = area.spaces[0].region_3d
def ov(): return bpy.context.temp_override(window=win, area=area, region=region)
for o in bpy.context.view_layer.objects: o.select_set(False)
ob.select_set(True); bpy.context.view_layer.objects.active = ob
with ov(): bpy.ops.object.mode_set(mode='TEXTURE_PAINT')
ip = bpy.context.scene.tool_settings.image_paint; ip.mode = 'IMAGE'; ip.canvas = img
ip.use_stencil_layer = True; ip.stencil_image = mk; ip.invert_stencil = True; me.uv_layer_stencil_index = me.uv_layers.find("UVMap")
ip.use_occlude = True; ip.use_backface_culling = True; ip.use_normal_falloff = True; ip.normal_angle = 80
br = ip.brush; ups = ip.unified_paint_settings
old = (br.blend, br.strength, br.curve_distance_falloff_preset, tuple(br.color), ups.size)
lin = lambda c: tuple(((x / 255) / 12.92) if x / 255 <= 0.04045 else (((x / 255) + 0.055) / 1.055) ** 2.4 for x in c)
col = lin((92, 230, 158)); br.color = col; ups.color = col; br.blend = 'MIX'; br.strength = 1.0; br.curve_distance_falloff_preset = 'CONSTANT'
f = me.polygons[310]; vs = [mw @ me.vertices[i].co for i in f.vertices]
tris = [(vs[0], vs[1], vs[2]), (vs[0], vs[2], vs[3])]
# tambem as faces vizinhas da quina, para pegar qualquer pedaco do buraco que caia nelas
nb = [p for p in me.polygons if p.index != 310 and set(p.vertices) & set(f.vertices)]
for p in nb:
    w = [mw @ me.vertices[i].co for i in p.vertices]; tris.append(tuple(w[:3]))
n_strokes = 0
for t in tris:
    n = (t[1] - t[0]).cross(t[2] - t[0])
    if n.length < 1e-9: continue
    n.normalize(); c = (t[0] + t[1] + t[2]) / 3
    rv.view_perspective = 'ORTHO'; rv.view_location = c; rv.view_distance = 1.2
    rv.view_rotation = n.to_track_quat('Z', 'Y'); rv.update()
    with ov(): bpy.ops.wm.redraw_timer(type='DRAW_WIN', iterations=1)
    pts = []
    for k in range(25):
        a1, a2 = (k % 5) / 4, (k // 5) / 4
        q = t[0] + (t[1] - t[0]) * a1 * (1 - a2 * 0.5) + (t[2] - t[0]) * a2 * 0.5 * (1 if a1 else 1)
        s = location_3d_to_region_2d(region, rv, q)
        if s: pts.append((s.x, s.y))
    if not pts: continue
    ups.size = 40
    st = [dict(name="", location=(0, 0, 0), mouse=p, mouse_event=p, pressure=1.0, size=40, time=i * 0.01, is_start=(i == 0), x_tilt=0, y_tilt=0) for i, p in enumerate(pts)]
    with ov(): bpy.ops.paint.image_paint(stroke=st)
    n_strokes += 1
with ov(): bpy.ops.object.mode_set(mode='OBJECT')
ip.use_stencil_layer = False
br.blend, br.strength, br.curve_distance_falloff_preset = old[:3]; br.color = old[3]; ups.size = old[4]
px = np.empty(R * R * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(R, R, 4)[:, :, :3]
left = bad & (np.abs(px[:, :, 0] * 255 - 40) < 6) & (np.abs(px[:, :, 1] * 255 - 197) < 6)
out = (~m) & (P > 0)
print("RETOQUE: %d pinceladas | texels ainda sem tinta: %d de %d | mascara aberta: %d texels" % (n_strokes, left.sum(), bad.sum(), m.sum()))
