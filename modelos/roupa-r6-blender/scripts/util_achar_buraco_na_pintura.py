# Acha texels verdes bem mais escuros que a vizinhanca dentro do ombro (|V|<1.5): o risquinho
import bpy, numpy as np
ns = bpy.app.driver_namespace; U, V, P, Z = ns["qa_map"]; R = 1024
img = bpy.data.images["Haori_Color"]; px = np.empty(R * R * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(R, R, 4)[:, :, :3]
lum = px @ np.array([.2126, .7152, .0722], np.float32)
ci = np.floor(U + 0.5); cj = np.floor(V + 0.5)
grn = (P > 0) & (((ci + cj) % 2) != 0) & (np.abs(V) < 1.5) & (np.maximum(np.abs(U - ci), np.abs(V - cj)) < 0.42)
acc = np.zeros_like(lum); cnt = np.zeros_like(lum)
for dy in range(-6, 7, 2):
    for dx in range(-6, 7, 2):
        s = np.roll(np.roll(lum, dy, 0), dx, 1); g = np.roll(np.roll(grn, dy, 0), dx, 1); acc += s * g; cnt += g
loc = acc / np.maximum(cnt, 1)
bad = grn & (lum < loc - 0.06) & (px[:, :, 1] > px[:, :, 2])
ys, xs = np.nonzero(bad)
print("texels escuros no verde do ombro:", bad.sum())
if bad.any():
    for p in np.unique(P[bad]):
        m = bad & (P == p); yy, xx = np.nonzero(m)
        print(" peca", int(p), "n=%d atlas x %d..%d y %d..%d | U %.2f..%.2f V %.2f..%.2f | cor media %s" % (m.sum(), xx.min(), xx.max(), yy.min(), yy.max(), U[m].min(), U[m].max(), V[m].min(), V[m].max(), tuple(int(255 * c) for c in px[m].mean(0))))
ns["streak_bad"] = bad
