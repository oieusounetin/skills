# Acabamento tecnico (nao e pintura): estica a cor da borda de cada ilha de UV para a area vazia em volta.
# Sem isso, de longe (mipmap) a cor de fundo do atlas vaza para a beirada das pecas e aparece uma linha na juncao manga/corpo.
import bpy, math, numpy as np
R = 1024; img = bpy.data.images["Haori_Color"]
mask = np.zeros((R, R), bool)
for name in ("Haori_Torso", "Haori_Manga_Direita", "Haori_Manga_Esquerda"):
    me = bpy.data.objects[name].data; uv = me.uv_layers["UVMap"].data
    for p in me.polygons:
        a = [(uv[l].uv[0] * R, uv[l].uv[1] * R) for l in p.loop_indices]
        for (i0, i1, i2) in ((0, 1, 2), (0, 2, 3)) if len(a) == 4 else ((0, 1, 2),):
            (x0, y0), (x1, y1), (x2, y2) = a[i0], a[i1], a[i2]
            d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(d) < 1e-9: continue
            xa = max(0, int(math.floor(min(x0, x1, x2)))); xb = min(R - 1, int(math.ceil(max(x0, x1, x2)))); ya = max(0, int(math.floor(min(y0, y1, y2)))); yb = min(R - 1, int(math.ceil(max(y0, y1, y2))))
            if xb < xa or yb < ya: continue
            gx, gy = np.meshgrid(np.arange(xa, xb + 1) + 0.5, np.arange(ya, yb + 1) + 0.5)
            w0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / d; w1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / d; w2 = 1 - w0 - w1
            mask[ya:yb + 1, xa:xb + 1] |= (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
px = np.empty(R * R * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(R, R, 4)
col = px[:, :, :3].copy(); filled = mask.copy(); N = bpy.app.driver_namespace.get("margin_px", 16)
for it in range(N):
    acc = np.zeros_like(col); cnt = np.zeros((R, R), np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0: continue
            f = np.roll(np.roll(filled, dy, 0), dx, 1); c = np.roll(np.roll(col, dy, 0), dx, 1)
            if dy == 1: f[0, :] = False
            if dy == -1: f[-1, :] = False
            if dx == 1: f[:, 0] = False
            if dx == -1: f[:, -1] = False
            acc += c * f[:, :, None]; cnt += f
    new = (~filled) & (cnt > 0)
    col[new] = acc[new] / cnt[new][:, None]; filled |= new
px[:, :, :3] = col; img.pixels.foreach_set(px.ravel()); img.update()
print("MARGEM ok: ilhas=%d texels (%.1f%% do atlas), esticados +%d px, novos=%d" % (mask.sum(), 100.0 * mask.mean(), N, (filled & ~mask).sum()))
