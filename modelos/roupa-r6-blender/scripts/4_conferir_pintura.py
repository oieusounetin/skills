# Confere a pintura: para cada texel do atlas sabe em que quadrado do tecido ele está (UV "Padrao") e diz se a cor está no lugar certo.
import bpy, math, numpy as np
ns = bpy.app.driver_namespace
R = 1024
def build():
    U = np.full((R, R), np.nan, np.float32); V = np.full((R, R), np.nan, np.float32); P = np.zeros((R, R), np.int8); Z = np.full((R, R), np.nan, np.float32)
    for pi, name in enumerate(("Haori_Torso", "Haori_Manga_Direita"), 1):
        ob = bpy.data.objects[name]; me = ob.data; uvA = me.uv_layers["UVMap"].data; uvP = me.uv_layers["Padrao"].data; fo = me.color_attributes["Forro"].data
        for p in me.polygons:
            li = list(p.loop_indices)
            if fo[li[0]].color[0] > 0.5: continue
            a = [(uvA[l].uv[0] * R, uvA[l].uv[1] * R) for l in li]; c = [tuple(uvP[l].uv) for l in li]; zz = [me.vertices[me.loops[l].vertex_index].co.z for l in li]
            for (i0, i1, i2) in ((0, 1, 2), (0, 2, 3)) if len(li) == 4 else ((0, 1, 2),):
                (x0, y0), (x1, y1), (x2, y2) = a[i0], a[i1], a[i2]
                d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
                if abs(d) < 1e-9: continue
                xa = max(0, int(math.floor(min(x0, x1, x2)))); xb = min(R - 1, int(math.ceil(max(x0, x1, x2))))
                ya = max(0, int(math.floor(min(y0, y1, y2)))); yb = min(R - 1, int(math.ceil(max(y0, y1, y2))))
                if xb < xa or yb < ya: continue
                gx, gy = np.meshgrid(np.arange(xa, xb + 1) + 0.5, np.arange(ya, yb + 1) + 0.5)
                w0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / d; w1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / d; w2 = 1 - w0 - w1
                m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
                for arr, vals in ((U, [c[i0][0], c[i1][0], c[i2][0]]), (V, [c[i0][1], c[i1][1], c[i2][1]]), (Z, [zz[i0], zz[i1], zz[i2]])):
                    sub = arr[ya:yb + 1, xa:xb + 1]; sub[m] = (w0 * vals[0] + w1 * vals[1] + w2 * vals[2])[m]
                sub = P[ya:yb + 1, xa:xb + 1]; sub[m] = pi
    ns["qa_map"] = (U, V, P, Z)
if ns.pop("qa_reset", False) or "qa_map" not in ns: build()
U, V, P, Z = ns["qa_map"]
img = bpy.data.images["Haori_Color"]; px = np.empty(R * R * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(R, R, 4)[:, :, :3]
luma = px @ np.array([0.2126, 0.7152, 0.0722], np.float32)
ok = P > 0; ci = np.floor(U + 0.5); cj = np.floor(V + 0.5); du = np.abs(U - ci); dv = np.abs(V - cj)
deep = ok & (np.maximum(du, dv) < 0.5 - ns.get("qa_margin", 0.13))
blk = deep & (((ci + cj) % 2) == 0); grn = deep & (((ci + cj) % 2) != 0)
dark = (px.max(axis=2) < 0.46) & (px[:, :, 1] < px[:, :, 2] * 1.25 + 0.03)      # escuro e nao esverdeado = quadrado preto (mesmo com luz azulada)
bad_g = grn & dark; bad_b = blk & ~dark
prev = ns.get("qa_prev", (0, 0)); ns["qa_prev"] = (int(bad_g.sum()), int(bad_b.sum()))
print("QA: verde-com-preto=%d (+%d)  preto-faltando=%d de %d (%.1f%%)" % (bad_g.sum(), bad_g.sum() - prev[0], bad_b.sum(), blk.sum(), 100.0 * bad_b.sum() / max(1, blk.sum())))
if ns.get("qa_detail", False):
    for nm, bad in (("verde-com-preto", bad_g), ("preto-faltando", bad_b)):
        ys, xs = np.nonzero(bad); cells = {}
        for y, x in zip(ys, xs):
            k = (int(P[y, x]), int(ci[y, x]), int(cj[y, x])); cells.setdefault(k, []).append((float(U[y, x]) - ci[y, x], float(V[y, x]) - cj[y, x], float(Z[y, x])))
        for k in sorted(cells, key=lambda k: -len(cells[k]))[:ns.get("qa_top", 12)]:
            a = np.array(cells[k]); print("  %s peca=%d quadrado=(%d,%d) n=%d du=%.2f..%.2f dv=%.2f..%.2f z=%.2f..%.2f" % (nm, k[0], k[1], k[2], len(a), a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max(), a[:, 2].min(), a[:, 2].max()))
    g = px[grn & ~dark]; b = px[blk & dark]
    def srgb(c): return tuple(int(round(255 * v)) for v in c)     # imagem de 8 bits: os pixels ja estao em sRGB
    if len(g): print("  verde medio sRGB", srgb(g.mean(axis=0)), " preto medio sRGB", srgb(b.mean(axis=0)) if len(b) else None)
