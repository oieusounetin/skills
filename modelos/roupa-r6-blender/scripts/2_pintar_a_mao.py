# Pintura a mao do haori com o pincel do Texture Paint do Blender (bpy.ops.paint.image_paint), pincelada por pincelada.
# Nenhum pixel e escrito por codigo: toda marca e uma pincelada dada na vista 3D, em camadas, como numa pintura estilizada:
#   luz e sombra do verde -> dobras (corpo, vinco, crista) -> quadrados pretos por cima -> luz dos pretos -> brilhos -> filete de borda -> forro.
# As pinceladas sao planejadas no "espaco do tecido" (UV "Padrao", 1 unidade = 1 quadrado), a MESMA lista para todas as pecas,
# espelhada em U. Por isso o desenho e o tom continuam iguais ao passar do corpo para a manga (nada de remendo).
# Uso: ns["hp_cmd"] = "setup" | "paint <camada>" | "list".   Repetir "paint <camada>" refaz so aquela camada (volta ao retrato de antes dela).
import bpy, math, random, time, io, contextlib, traceback, numpy as np
from mathutils import Vector, Euler
from bpy_extras.view3d_utils import location_3d_to_region_2d
ns = bpy.app.driver_namespace
PIECES = ("Haori_Torso", "Haori_Manga_Direita", "Haori_Manga_Esquerda")
PAINTED = ("Haori_Torso", "Haori_Manga_Direita")        # a manga esquerda usa a mesma ilha de UV da direita (espelho exato)
def lin(c): return tuple(((v / 255) / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c)
# Paleta (sRGB). Nada de multiplicar/escurecer "sujo": luz e sombra sao outra COR pintada por cima com pincel macio (mistura normal),
# como numa textura pintada a mao estilizada: luz quente amarelada, sombra fria azul-esverdeada.
GREEN = (40, 198, 124); LG = (146, 238, 142); SG = (14, 150, 128); DG = (8, 108, 116)
NAVY = (20, 20, 32); NAVY_L = (58, 62, 104); LINING = (10, 104, 92)
RB = 0.085                                           # raio do pincel dos quadrados, em quadrados
V_HEM, V_CUFF, U_JUNC = 6.499, 4.4997, 1.918
#            nome              mistura cor sRGB          queda       macio
LAYERS = [("verde_luz",        'MIX', LG,               'SMOOTH',   True),      # luz de cima: ombros e peito mais claros e quentes
          ("verde_sombra",     'MIX', SG,               'SMOOTH',   True),      # sombra fria descendo para a barra e para os punhos
          ("dobras",           'MIX', SG,               'SMOOTH',   True),      # corpo de cada dobra: nasce fina e abre ate a barra
          ("dobras_fundo",     'MIX', DG,               'SMOOTH',   True),      # vinco escuro e fino de um lado da dobra
          ("dobras_luz",       'MIX', LG,               'SMOOTH',   True),      # crista clara do outro lado
          ("quadrados",        'MIX', NAVY,             'CONSTANT', False),     # quadrados pretos, opacos, por cima de tudo
          ("brilho",           'ADD', (22, 28, 46),     'SMOOTH',   True),      # luz azulada de cima (aparece nos pretos perto do ombro e some para baixo) + crista das dobras
          ("filete_luz",       'ADD', (60, 66, 54),     'SMOOTH',   True),      # fio de luz nas bordas (barra, punhos, abertura)
          ("forro",            'MIX', LINING,           'CONSTANT', False),
          # --- retoque do topo dos ombros (v7.1). Pintado por dentro de uma mascara (stencil) que so libera os quadrados |V| < 1.5,
          # entao nada fora do ombro muda. Ordem: base lisa -> luz da crista -> quadrados pretos de novo -> fio de luz da abertura.
          ("ombro_base",             'MIX', (92, 230, 158), 'CONSTANT', False),   # demão lisa da mesma cor do peito logo abaixo: apaga listras e a faixa escura da beirada
          ("ombro_luz",              'MIX', LG,             'SMOOTH',   True),    # luz quente so no meio do teto, sumindo antes da beirada
          ("ombro_quadrados_borda",  'MIX', (30, 33, 55),   'CONSTANT', False),   # pretos que dobram a beirada: mesma cor dos pretos logo abaixo
          ("ombro_quadrados_crista", 'MIX', (36, 40, 66),   'CONSTANT', False),   # pretos da crista: um tom acima, pegando a luz
          ("ombro_filete",           'ADD', (60, 66, 54),   'SMOOTH',   True)]    # refaz o fio de luz da abertura da frente onde a demão passou
OMODE = {"ombro_base": "hard", "ombro_luz": "top", "ombro_quadrados_borda": "hard", "ombro_quadrados_crista": "hard"}
V_MASK = 1.5
LNAMES = [l[0] for l in LAYERS]
win = bpy.context.window_manager.windows[0]
area = next(a for a in win.screen.areas if a.type == 'VIEW_3D'); region = next(r for r in area.regions if r.type == 'WINDOW')
sp = area.spaces[0]; rv = sp.region_3d
VIEWS = [("az%d" % az, Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), 0)), Euler((math.radians(90), 0, math.radians(az + 90)), 'XYZ'))
         for az in (90, 0, -90, 180, 45, -45, -135, 135)]
VIEWS.insert(4, ("top", Vector((0, 0, 1)), Euler((0, 0, math.radians(180)), 'XYZ')))
MAIN = (0, 1, 2, 3, 4)                                   # frente, lado, costas, lado, cima
_c = math.sqrt(0.5)
VIEWS_X = VIEWS + [("d%d" % az, Vector((_c * math.cos(math.radians(az)), _c * math.sin(math.radians(az)), _c)), Euler((math.radians(45), 0, math.radians(az + 90)), 'XYZ'))
                   for az in (90, 45, 0, -45, -90, -135, 180, 135)]          # olhando de cima a 45 graus: enxergam a beirada do teto de frente

def ov(): return bpy.context.temp_override(window=win, area=area, region=region)
def activate(ob):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob

# ------------------------------------------------------------------ espaco do tecido -> 3D
class Cloth:
    def __init__(self, ob):
        me = ob.data; uv = me.uv_layers["Padrao"].data; fo = me.color_attributes["Forro"].data; M = ob.matrix_world; N = M.to_3x3()
        self.buckets = {}; self.cells = set()
        for p in me.polygons:
            li = list(p.loop_indices)
            if fo[li[0]].color[0] > 0.5: continue
            pu = [Vector(uv[l].uv) for l in li]
            a2 = sum(pu[i].x * pu[(i + 1) % len(pu)].y - pu[(i + 1) % len(pu)].x * pu[i].y for i in range(len(pu)))
            if abs(a2) < 1e-9: continue
            pc = [M @ me.vertices[me.loops[l].vertex_index].co for l in li]; n = (N @ p.normal).normalized()
            for (i0, i1, i2) in ((0, 1, 2), (0, 2, 3)) if len(li) == 4 else ((0, 1, 2),):
                tri = (pu[i0], pu[i1], pu[i2], pc[i0], pc[i1], pc[i2], n)
                us = [pu[i0].x, pu[i1].x, pu[i2].x]; vs = [pu[i0].y, pu[i1].y, pu[i2].y]
                for bx in range(int(math.floor(min(us) * 4)), int(math.floor(max(us) * 4)) + 1):
                    for by in range(int(math.floor(min(vs) * 4)), int(math.floor(max(vs) * 4)) + 1):
                        self.buckets.setdefault((bx, by), []).append(tri)
            us = [q.x for q in pu]; vs = [q.y for q in pu]
            for i in range(int(round(min(us))), int(round(max(us))) + 1):
                for j in range(int(round(min(vs))), int(round(max(vs))) + 1):
                    self.cells.add((i, j))
    def at(self, u, v):
        for (a, b, c, pa, pb, pc, n) in self.buckets.get((int(math.floor(u * 4)), int(math.floor(v * 4))), ()):
            d = (b.y - c.y) * (a.x - c.x) + (c.x - b.x) * (a.y - c.y)
            if abs(d) < 1e-12: continue
            w0 = ((b.y - c.y) * (u - c.x) + (c.x - b.x) * (v - c.y)) / d; w1 = ((c.y - a.y) * (u - c.x) + (a.x - c.x) * (v - c.y)) / d; w2 = 1 - w0 - w1
            if w0 >= -1e-4 and w1 >= -1e-4 and w2 >= -1e-4:
                return (pa * w0 + pb * w1 + pc * w2, n)
        return None

# ------------------------------------------------------------------ a mao
def wob(rng, amp):
    p = [rng.uniform(0, 6.28) for _ in range(3)]; f = [rng.uniform(1.6, 2.6), rng.uniform(4.0, 6.5), rng.uniform(9, 13)]
    return lambda t: amp * (math.sin(f[0] * t + p[0]) + 0.5 * math.sin(f[1] * t + p[1]) + 0.25 * math.sin(f[2] * t + p[2])) / 1.75
def seg(a, b, step):
    n = max(1, int(math.ceil(math.dist(a, b) / step)))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
def mirror(pts): return [(-u, v) for (u, v) in pts]
def line(pts, seed, amp, step=0.08):
    rng = random.Random(seed); w = wob(rng, amp); out = []; t = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1.0
        for (x, y) in seg(a, b, step)[:-1]:
            out.append((x - dy / L * w(t), y + dx / L * w(t))); t += step
    out.append(pts[-1]); return out
def sym(pts, seed, amp):
    """a pincelada e a sua irma espelhada em U (se comeca em U=0 as duas viram uma so, sem emenda no meio)"""
    r = line(pts, seed, amp)
    if abs(pts[0][0]) < 1e-6: return [list(reversed(mirror(r)))[:-1] + r]
    return [r, mirror(r)]
def cell_local(ci, cj, f):
    """desenha em coordenadas locais do quadrado; quadrados de U negativo sao o espelho dos de U positivo"""
    rng = random.Random(abs(ci) * 7919 + cj * 104729 + 17); sx = -1 if ci < 0 else 1
    return [[(ci + sx * x, cj + y) for (x, y) in s] for s in f(rng)]
def square_strokes(ci, cj):
    """um quadrado preto: primeiro o contorno (uma volta, passando um pouco do inicio), depois o preenchimento em vai e vem"""
    def f(rng):
        h = 0.5 - RB; w1 = wob(rng, 0.006); w2 = wob(rng, 0.006)
        cs = [(-h, h), (h, h), (h, -h), (-h, -h)]; k0 = rng.randrange(4); out = []
        for k in range(5):
            a = cs[(k0 + k) % 4]; b = cs[(k0 + k + 1) % 4]
            if k == 4: b = (a[0] + (b[0] - a[0]) * 0.18, a[1] + (b[1] - a[1]) * 0.18)
            out += seg(a, b, 0.05)
        outline = []
        for n, (x, y) in enumerate(out):
            t = n * 0.05; r = math.hypot(x, y) or 1.0
            outline.append((x - (x / r) * abs(w1(t)), y - (y / r) * abs(w2(t))))       # o tremor so vai para dentro: a borda fica na linha
        rows = int(math.ceil((2 * h) / (1.15 * RB))) + 1; fill = []; w3 = wob(rng, 0.010); flip = rng.random() < 0.5; tilt = rng.uniform(-0.01, 0.01)
        for k in range(rows):
            y = -h + 2 * h * k / (rows - 1); hx = h - 0.014; xs = (-hx, hx) if (k % 2 == 0) != flip else (hx, -hx)     # o contorno e que faz a borda: o recheio fica um fio para dentro
            for n, (x, yy) in enumerate(seg((xs[0], y), (xs[1], y), 0.06)):
                fill.append((x, max(-h, min(h, yy + tilt * x * 2 + w3(k * 3.1 + n * 0.06)))))
        return [outline, fill]
    return cell_local(ci, cj, f)
def up(cj): return 0 if cj == 0 else (-1 if cj > 0 else 1)          # direcao "para cima" (para o ombro, V=0) dentro do quadrado

def cell_plan(layer, cells):
    """pinceladas que se repetem por quadrado (iguais em todas as pecas)"""
    out = []
    for (ci, cj) in sorted(cells):
        black = (ci + cj) % 2 == 0; s = up(cj)
        if (layer == "quadrados" and black) or (layer == "ombro_quadrados_borda" and black and abs(cj) == 1) or (layer == "ombro_quadrados_crista" and black and cj == 0):
            out += [(q, RB, 1.0) for q in square_strokes(ci, cj)]
        elif layer == "preto_luz" and black:
            lum = max(0.0, 1.0 - abs(cj) / 5.6)                       # quanto mais perto do ombro, mais luz
            if lum < 0.04: continue
            f = lambda rng: [line([(-0.24 + rng.uniform(-.03, .03), s * (0.27 + rng.uniform(-.02, .02))), (0.0, s * 0.22), (0.23 + rng.uniform(-.03, .03), s * (0.13 + rng.uniform(-.03, .03)))], rng.random(), 0.012)]
            out += [(q, 0.19, 0.10 + 0.46 * lum) for q in cell_local(ci, cj, f)]
    return out

FB = {1: ((1.04, 2.5), (1.50, 3.4)), -1: ((0.0, 2.3), (0.76, 3.1), (1.44, 3.5))}       # dobras do corpo: (U, V onde nasce) frente / costas
FS = ((2.66, 1.9), (3.46, 2.4))                                                       # dobras da manga
def folds():
    """cada dobra: (pontos do eixo, so_nesta_peca, semente, espelhar?)"""
    B = "Haori_Torso"; S = "Haori_Manga_Direita"; out = []
    for sg in (1, -1):
        for u, v0 in FB[sg]: out.append(([(u, sg * v0), (u + 0.05, sg * (v0 + 1.9)), (u + 0.0, sg * (V_HEM - 0.03))], B, int(u * 1000) + sg * 7, u > 0))
        for u, v0 in FS: out.append(([(u, sg * v0), (u + 0.05, sg * (v0 + 1.2)), (u - 0.02, sg * (V_CUFF - 0.03))], S, int(u * 1000) + sg * 5, True))
        out.append(([(2.56, sg * 4.8), (2.52, sg * (V_HEM - 0.03))], B, 2550 + sg, True))
    return out
def shift(pts, du): return [(u + du, v) for (u, v) in pts]
def sm(t): return t * t * (3 - 2 * t)
def fold_plan(layer):
    """dobra estilizada = cunha de sombra que nasce em ponta e abre ate a barra, com um vinco fino e escuro de um lado e uma crista clara logo depois"""
    out = []
    for (pts, only, sd, mir) in folds():
        ax = line(pts, sd, 0.010); n = len(ax); t = [i / (n - 1) for i in range(n)]
        rr = [0.035 + 0.25 * sm(x) for x in t]                               # raio da cunha ao longo da dobra (em quadrados)
        if layer == "dobras": P = ax; r = 0.285; pr = [x / 0.285 for x in rr]; s = 0.58
        elif layer == "dobras_fundo": P = [(u + 0.74 * x, v) for (u, v), x in zip(ax, rr)]; r = 0.085; pr = [0.22 + 0.78 * sm(x) for x in t]; s = 0.72
        elif layer in ("dobras_luz", "brilho"):
            P = [(u + x + 0.085, v) for (u, v), x in zip(ax, rr)]; r = 0.075 if layer == "dobras_luz" else 0.085
            pr = [0.25 + 0.75 * math.sin(math.pi * x) ** 0.7 for x in t]; s = 0.46 if layer == "dobras_luz" else 0.26
        else: return out
        for q in ([P, mirror(P)] if mir else [P]): out.append((q, r, s, only, pr))
    return out
def ombro_plan(layer, edge):
    out = []
    if layer == "ombro_filete": return global_plan("filete_luz", edge)
    if layer == "ombro_base":                    # demão: passadas retas e sobrepostas de ponta a ponta do ombro
        for v in (0.0, 0.25, -0.25, 0.5, -0.5, 0.75, -0.75, 1.0, -1.0, 1.22, -1.22, 1.42, -1.42):
            out.append((line([(-5.3, v), (5.3, v)], 1300 + int(v * 100), 0.0), 0.19, 1.0, None, None))
    elif layer == "ombro_luz":                   # luz da crista: 3 passadas largas e fracas, a mao tremendo um pouco; enfraquece na ponta da manga
        for v, r, s, sd in ((0.0, 0.46, 0.30, 1401), (0.24, 0.40, 0.20, 1402), (-0.24, 0.40, 0.20, 1403)):
            pts = line([(-5.0, v), (0.0, v + 0.02), (5.0, v)], sd, 0.018)
            prs = [1.0 if abs(u) < 4.2 else max(0.55, 1.0 - (abs(u) - 4.2) * 0.55) for (u, _) in pts]
            out.append((pts, r, s, None, prs))
    return out
def global_plan(layer, edge):
    """pinceladas grandes, no espaco do tecido inteiro. Cada item: (pontos, raio, forca, so_nesta_peca ou None, afinar)"""
    if layer.startswith("ombro"): return ombro_plan(layer, edge)
    out = fold_plan(layer); B = "Haori_Torso"; S = "Haori_Manga_Direita"
    def add(strokes, r, s, only=None, taper=None): out.extend((q, r, s, only, taper) for q in strokes)
    if layer == "verde_luz":
        add([line([(-5.0, 0.0), (5.0, 0.0)], 499, 0.02)], 0.62, 0.34)
    for sg in (1, -1):                                   # frente (V>0) e costas (V<0)
        if layer == "verde_luz":                         # muitas passadas largas e fracas, bem sobrepostas: degrade sem faixas
            for k, s in enumerate((0.30, 0.26, 0.22, 0.18, 0.14, 0.11, 0.08, 0.05, 0.03)):
                v = 0.35 * (k + 1); add(sym([(0.0, sg * v), (5.0, sg * v)], 500 + k * 10 + sg, 0.03), 0.62, s)
        elif layer == "verde_sombra":
            for k, s in enumerate((0.40, 0.34, 0.28, 0.23, 0.18, 0.14, 0.10, 0.07, 0.05, 0.03)):
                d = 0.3 * k; add(sym([(0.0, sg * (V_HEM - d)), (3.0, sg * (V_HEM - d))], 100 + k * 10 + sg, 0.03), 0.60, s, B)
            for k, (s, u0) in enumerate(((0.32, 1.45), (0.25, 1.35), (0.18, 1.25), (0.11, 1.15), (0.06, 1.05))):      # punho: entra um pouco no corpo (sombra da axila)
                d = 0.3 * k; add(sym([(u0, sg * (V_CUFF - d)), (5.0, sg * (V_CUFF - d))], 200 + k * 10 + sg, 0.03), 0.50, s)
        elif layer == "filete_luz":
            add(sym([(0.0, sg * (V_HEM - 0.05)), (3.0, sg * (V_HEM - 0.05))], 700 + sg, 0.004), 0.045, 0.60, B)
            add(sym([(U_JUNC + 0.02, sg * (V_CUFF - 0.05)), (5.0, sg * (V_CUFF - 0.05))], 710 + sg, 0.004), 0.045, 0.60, S)
            if sg > 0 and edge:
                add(sym([(u + 0.05, v) for (u, v) in edge], 720, 0.003), 0.045, 0.55, B)
        elif layer == "brilho":
            for k, s in enumerate((0.42, 0.36, 0.30, 0.24, 0.19, 0.14, 0.10, 0.07, 0.04)):
                v = 0.35 * (k + 1); add(sym([(0.0, sg * v), (5.0, sg * v)], 900 + k * 10 + sg, 0.02), 0.60, s)
    if layer == "brilho":
        add([line([(-5.0, 0.0), (5.0, 0.0)], 899, 0.015)], 0.60, 0.46)
    return out
def pressures(n, taper):
    if isinstance(taper, list): return list(taper)
    return [1.0] * n
def dense(mouse, prs, size):
    """cada ponto da lista vira um toque do pincel (o Blender nao preenche o meio): aproxima os pontos para a pincelada sair continua"""
    om = [mouse[0]]; op = [prs[0]]
    for (a, b, pa, pb) in zip(mouse[:-1], mouse[1:], prs[:-1], prs[1:]):
        n = max(1, int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / max(1.0, 0.2 * size * min(pa, pb)))))
        for i in range(1, n + 1):
            t = i / n; om.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)); op.append(pa + (pb - pa) * t)
    return om, op

def find_edge(cl):
    """borda da abertura da frente no espaco do tecido: menor U onde existe tecido, para cada altura"""
    e = []
    for i in range(54):
        v = 1.25 + i * 0.1
        if v > V_HEM - 0.03: break
        for k in range(200):
            u = 0.2 + k * 0.01
            if cl.at(u, v) is not None:
                e.append((u, v)); break
    return e

# ------------------------------------------------------------------ planejamento
def runs_for(cloth, pts, soft, prs, mode=None):
    """corta a pincelada por vista. Dura (MIX): cada trecho na vista que o enxerga melhor. Macia: 5 vistas que se sobrepoem; a queda por angulo do pincel faz a mistura.
    mode "top": so a vista de cima, so no teto. mode "hard": dura, escolhendo tambem entre as vistas diagonais (para a beirada do teto nao ficar sem tinta).
    Cada ponto de um trecho: (x, y, z, pressao)."""
    mp = [cloth.at(u, v) for (u, v) in pts]; res = {}
    if mode == "top":
        cur = []
        for m, pr in zip(mp + [None], prs + [1.0]):
            if m is not None and m[1].z > 0.5: cur.append(tuple(m[0]) + (pr,))
            else:
                if cur: res.setdefault(4, []).append(cur)
                cur = []
        return res
    if soft:
        for k in MAIN:
            cur = []
            for m, pr in zip(mp + [None], prs + [1.0]):
                if m is not None and m[1].dot(VIEWS[k][1]) > 0.45: cur.append(tuple(m[0]) + (pr,))
                else:
                    if cur: res.setdefault(k, []).append(cur)
                    cur = []
        return res
    VV = VIEWS_X if mode == "hard" else VIEWS
    best = [None if m is None else max(range(len(VV)), key=lambda k: m[1].dot(VV[k][1])) for m in mp]
    for k in range(len(VV)):
        ok = [False] * len(pts)
        for i, m in enumerate(mp):
            if m is None: continue
            if best[i] == k: ok[i] = True
            elif m[1].dot(VV[k][1]) > 0.55 and any(best[j] == k for j in range(max(0, i - 2), min(len(pts), i + 3))): ok[i] = True
        cur = []
        for i in range(len(pts) + 1):
            if i < len(pts) and ok[i]: cur.append(tuple(mp[i][0]) + (prs[i],))
            else:
                if cur: res.setdefault(k, []).append(cur)
                cur = []
    return res

def get_mask():
    """mascara do retoque (fita crepe, nao e pintura): branco = pode pintar = quadrados com |V| < V_MASK, no atlas UVMap"""
    im = bpy.data.images.get("Ombro_Mascara")
    if im is not None and ns.get("hp_mask_v") == V_MASK: return im
    R = 1024; V = np.full((R, R), np.nan, np.float32)
    for name in PAINTED:
        me = bpy.data.objects[name].data; uvA = me.uv_layers["UVMap"].data; uvP = me.uv_layers["Padrao"].data; fo = me.color_attributes["Forro"].data
        for p in me.polygons:
            li = list(p.loop_indices)
            if fo[li[0]].color[0] > 0.5: continue
            a = [(uvA[l].uv[0] * R, uvA[l].uv[1] * R) for l in li]; c = [uvP[l].uv[1] for l in li]
            for (i0, i1, i2) in ((0, 1, 2), (0, 2, 3)) if len(li) == 4 else ((0, 1, 2),):
                (x0, y0), (x1, y1), (x2, y2) = a[i0], a[i1], a[i2]
                d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
                if abs(d) < 1e-9: continue
                xa = max(0, int(math.floor(min(x0, x1, x2)))); xb = min(R - 1, int(math.ceil(max(x0, x1, x2)))); ya = max(0, int(math.floor(min(y0, y1, y2)))); yb = min(R - 1, int(math.ceil(max(y0, y1, y2))))
                if xb < xa or yb < ya: continue
                gx, gy = np.meshgrid(np.arange(xa, xb + 1) + 0.5, np.arange(ya, yb + 1) + 0.5)
                w0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / d; w1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / d; w2 = 1 - w0 - w1
                m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0); sub = V[ya:yb + 1, xa:xb + 1]; sub[m] = (w0 * c[i0] + w1 * c[i1] + w2 * c[i2])[m]
    for _ in range(6):                           # alarga as ilhas uns pixels para a mascara cobrir a sangria da costura
        e = np.isnan(V); acc = np.zeros_like(V); cnt = np.zeros_like(V)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            s = np.roll(np.roll(V, dy, 0), dx, 1); ok = ~np.isnan(s); acc[ok] += s[ok]; cnt += ok
        f = e & (cnt > 0); V[f] = acc[f] / cnt[f]
    allow = (~np.isnan(V)) & (np.abs(np.nan_to_num(V, nan=99.0)) < V_MASK)
    if im is None: im = bpy.data.images.new("Ombro_Mascara", R, R, alpha=False)
    px = np.zeros((R, R, 4), np.float32); px[:, :, 3] = 1; px[allow, :3] = 1.0
    im.pixels.foreach_set(px.ravel()); im.update(); ns["hp_mask_v"] = V_MASK
    print("MASCARA: %d texels liberados (%.1f%% do atlas)" % (allow.sum(), 100.0 * allow.mean()))
    return im
def set_stencil(ip, me, on):
    ip.use_stencil_layer = on
    if on:
        ip.stencil_image = get_mask(); ip.invert_stencil = True          # no Blender o branco do stencil PROTEGE; invertido, branco = libera
        me.uv_layer_stencil_index = me.uv_layers.find("UVMap")

def setup():
    with ov():
        o = bpy.context.view_layer.objects.active
        if o and o.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    for n in PIECES: bpy.data.objects[n].data.materials.clear()
    for m in [m for m in bpy.data.materials if m.name.startswith(("Haori_", "TP_Test"))]: bpy.data.materials.remove(m, do_unlink=True)
    for g in [g for g in bpy.data.node_groups if g.name.startswith((".yP", "Ucupaint Haori", "~yPL"))]: bpy.data.node_groups.remove(g, do_unlink=True)
    for im in [i for i in bpy.data.images if i.name.startswith(("Linho", "Sombra AO", "rough_linen", "Haori", "TP_Test"))]: bpy.data.images.remove(im, do_unlink=True)
    img = bpy.data.images.new("Haori_Color", 1024, 1024, alpha=False); img.generated_color = tuple(v / 255 for v in GREEN) + (1.0,)
    mat = bpy.data.materials.new("Haori_Mat"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    no = nt.nodes.new("ShaderNodeOutputMaterial"); nb = nt.nodes.new("ShaderNodeBsdfPrincipled"); ti = nt.nodes.new("ShaderNodeTexImage"); un = nt.nodes.new("ShaderNodeUVMap")
    un.uv_map = "UVMap"; ti.image = img; nb.inputs["Roughness"].default_value = 0.9
    for nm in ("Specular IOR Level", "Specular"):
        if nm in nb.inputs: nb.inputs[nm].default_value = 0.1
    nt.links.new(un.outputs["UV"], ti.inputs["Vector"]); nt.links.new(ti.outputs["Color"], nb.inputs["Base Color"]); nt.links.new(nb.outputs["BSDF"], no.inputs["Surface"]); nt.nodes.active = ti
    for n in PIECES:
        me = bpy.data.objects[n].data; me.materials.append(mat); me.uv_layers.active = me.uv_layers["UVMap"]; me.uv_layers["UVMap"].active_render = True
    ns["hp2"] = dict(img=img.name, snap={}, done=[]); ns.pop("hp_cloth", None)
    print("SETUP ok: tela verde nova, %d camadas a pintar: %s" % (len(LAYERS), ", ".join(LNAMES)))

def cloths():
    if "hp_cloth" not in ns:
        cl = {n: Cloth(bpy.data.objects[n]) for n in PAINTED}
        ns["hp_cloth"] = (cl, find_edge(cl["Haori_Torso"]))
    return ns["hp_cloth"]

# ------------------------------------------------------------------ pintura
def set_view(ob, k):
    cs = [ob.matrix_world @ Vector(c) for c in ob.bound_box]; c = sum(cs, Vector()) / 8
    rv.view_perspective = 'ORTHO'; rv.view_location = c; rv.view_rotation = VIEWS_X[k][2].to_quaternion(); rv.view_distance = 6.0; rv.update()
    ps = [location_3d_to_region_2d(region, rv, p) for p in cs]
    w = max(p.x for p in ps) - min(p.x for p in ps); h = max(p.y for p in ps) - min(p.y for p in ps)
    rv.view_distance = 6.0 * max(w / (region.width * 0.86), h / (region.height * 0.86)); rv.update()
    a = location_3d_to_region_2d(region, rv, c); b = location_3d_to_region_2d(region, rv, c + rv.view_rotation @ Vector((1, 0, 0)))
    return (b - a).length
def brush_cfg(ip, L):
    br = ip.brush; ups = ip.unified_paint_settings; ups.use_unified_size = True; ups.use_unified_color = True
    ns.setdefault("hp_brush0", (br.blend, br.strength, br.curve_distance_falloff_preset, br.spacing, br.use_pressure_size))
    br.use_pressure_size = False; br.use_pressure_strength = False
    br.blend = L[1]; c = lin(L[2]); ups.color = c; br.color = c; br.curve_distance_falloff_preset = L[3]; br.spacing = 8
    if hasattr(br, "use_paint_antialiasing"): br.use_paint_antialiasing = True
    if hasattr(br, "use_accumulate"): br.use_accumulate = False
    ip.use_occlude = True; ip.use_backface_culling = True; ip.seam_bleed = 6
    ip.use_normal_falloff = True; ip.normal_angle = 60 if (L[0] in OMODE or not L[4]) else 30      # sem isto a tinta escorre em faces vistas de raspao
    return br, ups
def do_stroke(br, ups, mouse, size, strength, prs=None):
    ups.size = max(2, int(round(size))); br.strength = strength
    st = [dict(name="", location=(0, 0, 0), mouse=m, mouse_event=m, pressure=1.0, size=max(1, int(round(size * (prs[i] if prs else 1.0)))), time=i * 0.012, is_start=(i == 0), x_tilt=0, y_tilt=0) for i, m in enumerate(mouse)]
    with ov(): bpy.ops.paint.image_paint(stroke=st)
def redraw():
    if not ns.get("hp_live", True): return
    try:
        with ov():
            with contextlib.redirect_stdout(io.StringIO()): bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=1)
        time.sleep(ns.get("hp_pause", 0.03))
    except Exception:
        ns["hp_live"] = False
def get_px(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(a); return a
def paint(name):
    st = ns["hp2"]; img = bpy.data.images[st["img"]]; li = LNAMES.index(name); L = LAYERS[li]
    if name in st["snap"]:
        img.pixels.foreach_set(st["snap"][name]); img.update()                 # refazendo: volta ao retrato de antes desta camada
    else:
        st["snap"][name] = get_px(img)
    for later in LNAMES[li + 1:]: st["snap"].pop(later, None)
    st["done"] = [d for d in st["done"] if d in LNAMES and LNAMES.index(d) < li] + [name]
    total = 0; rep = []
    if name == "forro":
        for pn in PIECES:
            ob = bpy.data.objects[pn]; activate(ob); n = 0
            cs = [ob.matrix_world @ Vector(c) for c in ob.bound_box]; c = sum(cs, Vector()) / 8
            old = (sp.clip_start, sp.lens); sp.clip_start = 0.01; sp.lens = 14
            with ov(): bpy.ops.object.mode_set(mode='TEXTURE_PAINT')
            ip = bpy.context.scene.tool_settings.image_paint; ip.mode = 'IMAGE'; ip.canvas = img; br, ups = brush_cfg(ip, L); ip.use_normal_falloff = False
            for e in ((90, 0, 0), (90, 0, 90), (90, 0, 180), (90, 0, 270), (35, 0, 45), (35, 0, 225), (145, 0, 135), (145, 0, 315), (0, 0, 0), (180, 0, 0)):
                for dz in (-0.6, 0.0, 0.6):
                    rv.view_perspective = 'PERSP'; rv.view_location = c + Vector((0, 0, dz)); rv.view_distance = 0.02
                    rv.view_rotation = Euler(tuple(math.radians(a) for a in e), 'XYZ').to_quaternion(); rv.update()
                    W_, H_ = region.width, region.height; mouse = []
                    for ri, y in enumerate(range(70, H_ - 30, 170)):
                        xs = range(60, W_ - 40, 90) if ri % 2 == 0 else range(W_ - 60, 40, -90)
                        mouse += [(float(x), float(y + 25 * math.sin(x * 0.02 + ri))) for x in xs]
                    do_stroke(br, ups, mouse, 130, 1.0); n += 1
                redraw()
            sp.clip_start, sp.lens = old
            with ov(): bpy.ops.object.mode_set(mode="OBJECT")
            total += n; rep.append("%s=%d" % (pn[6:], n))
    else:
        cl, edge = cloths(); gl = global_plan(name, edge)
        for pn in PAINTED:
            ob = bpy.data.objects[pn]; activate(ob); n = 0
            items = [(p, r, s, None) for (p, r, s) in cell_plan(name, cl[pn].cells)] + [(p, r, s, tp) for (p, r, s, only, tp) in gl if only in (None, pn)]
            groups = {}
            for (pts, r, s, tp) in items:
                for k, rs in runs_for(cl[pn], pts, L[4], pressures(len(pts), tp), OMODE.get(name)).items(): groups.setdefault(k, []).extend((q, r, s) for q in rs)
            for k in sorted(groups):
                ppu = set_view(ob, k)
                with ov(): bpy.ops.object.mode_set(mode='TEXTURE_PAINT')
                ip = bpy.context.scene.tool_settings.image_paint; ip.mode = 'IMAGE'; ip.canvas = img; br, ups = brush_cfg(ip, L)
                set_stencil(ip, ob.data, name.startswith("ombro"))
                for (run, rcell, strength) in groups[k]:
                    mouse = []; prs = []
                    for co in run:
                        p = location_3d_to_region_2d(region, rv, Vector(co[:3]))
                        if p is not None: mouse.append((p.x, p.y)); prs.append(co[3])
                    if not mouse: continue
                    size = rcell * 0.5267 * ppu; mouse, prs = dense(mouse, prs, size)
                    do_stroke(br, ups, mouse, size, strength, prs); n += 1; redraw()
                with ov(): bpy.ops.object.mode_set(mode="OBJECT")
            total += n; rep.append("%s=%d" % (pn[6:], n))
    bpy.context.scene.tool_settings.image_paint.use_stencil_layer = False
    br = bpy.context.scene.tool_settings.image_paint.brush; b0 = ns.pop("hp_brush0", None)
    if b0 and br: br.blend, br.strength, br.curve_distance_falloff_preset, br.spacing, br.use_pressure_size = b0
    print("CAMADA %s (%s): %d pinceladas [%s]. Feitas ate agora: %s" % (name, L[1], total, " ".join(rep), ", ".join(st["done"])))
try:
    cmd = ns.pop("hp_cmd", "list").split()
    if cmd[0] == "setup": setup()
    elif cmd[0] == "paint":
        for nm in cmd[1:]: paint(nm)
    else: print("camadas:", LNAMES, "feitas:", ns.get("hp2", {}).get("done"))
except Exception:
    print("ERROR " + traceback.format_exc()[-1800:])
