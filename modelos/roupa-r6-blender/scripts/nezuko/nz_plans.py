# Planos de pinceladas da Nezuko (um por atlas). Tudo no espaco do tecido (UV "Padrao"). Lido pelo nz_paint.py.
import math, random, json

def wob(rng, amp):
    p = [rng.uniform(0, 6.28) for _ in range(3)]; f = [rng.uniform(1.6, 2.6), rng.uniform(4.0, 6.5), rng.uniform(9, 13)]
    return lambda t: amp * (math.sin(f[0] * t + p[0]) + 0.5 * math.sin(f[1] * t + p[1]) + 0.25 * math.sin(f[2] * t + p[2])) / 1.75
def seg(a, b, step):
    n = max(1, int(math.ceil(math.dist(a, b) / step)))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
def mirror(pts): return [(-u, v) for (u, v) in pts]
def line(pts, seed, amp, step=0.06):
    """pincelada a mao: passa pelos pontos com um tremor leve (a mao nao e regua)"""
    rng = random.Random(seed); w = wob(rng, amp); out = []; t = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1.0
        for (x, y) in seg(a, b, step)[:-1]:
            out.append((x - dy / L * w(t), y + dx / L * w(t))); t += step
    out.append(pts[-1]); return out
def sym(pts, seed, amp):
    r = line(pts, seed, amp)
    if abs(pts[0][0]) < 1e-6: return [list(reversed(mirror(r)))[:-1] + r]
    return [r, mirror(r)]
def sm(t): return t * t * (3 - 2 * t)
def ramp(n, a, b):
    return [max(0.08, min(1.0, (i / max(1, n - 1) - a) / max(1e-6, b - a))) for i in range(n)]
def bump(n, lo=0.2):
    return [lo + (1 - lo) * math.sin(math.pi * i / max(1, n - 1)) ** 0.8 for i in range(n)]
def fill_rows(ua, ub, va, vb, r, seed, amp=0.004, along="u"):
    """demao: passadas de vai e vem bem sobrepostas cobrindo o retangulo"""
    out = []; d = 1.25 * r
    if along == "u":
        n = max(1, int(math.ceil((vb - va) / d)))
        for k in range(n + 1):
            v = va + (vb - va) * k / n; a, b = ((ua, v), (ub, v)) if k % 2 == 0 else ((ub, v), (ua, v))
            out.append(line([a, b], seed + k, amp))
    else:
        n = max(1, int(math.ceil((ub - ua) / d)))
        for k in range(n + 1):
            u = ua + (ub - ua) * k / n; a, b = ((u, va), (u, vb)) if k % 2 == 0 else ((u, vb), (u, va))
            out.append(line([a, b], seed + k, amp))
    return out
def clip(p, q, ua, ub, va, vb):
    (x0, y0), (x1, y1) = p, q; t0, t1 = 0.0, 1.0
    for dlt, lo, hi, c in ((x1 - x0, ua, ub, x0), (y1 - y0, va, vb, y0)):
        if abs(dlt) < 1e-12:
            if c < lo or c > hi: return None
            continue
        a, b = (lo - c) / dlt, (hi - c) / dlt
        if a > b: a, b = b, a
        t0, t1 = max(t0, a), min(t1, b)
    if t0 >= t1: return None
    return [(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)]

# ---------------------------------------------------------------- quimono rosa + obi
def plan_roupa(name, cl):
    """U = volta em studs (0 = meio da frente, cresce para +x, periodo PREF); V = 4 - z"""
    PREF = ns["nz_roupa_atlas"]["PREF"]; out = []; T = "Nz_Quimono_Torso"; SD = "Nz_Quimono_Saia_Direita"; SE = "Nz_Quimono_Saia_Esquerda"
    MD, ME = "Nz_Quimono_Manga_Direita", "Nz_Quimono_Manga_Esquerda"; MP = ns["nz_roupa_atlas"].get("MANGA_P", 3.965)
    def sleeves(strokes, r, s, taper=None):
        for m in (MD, ME): add(strokes, r, s, m, taper)
    def hem_v(u):                                   # onde a barra da manga fica nessa coluna (a barra sobe nas pontas)
        c = cl[MD]; v = 1.6
        while v < 2.4 and c.at(u, v + 0.01): v += 0.01
        return v
    def add(strokes, r, s, only=None, taper=None): out.extend((q, r, s, only, taper) for q in strokes)
    def skirt_line(v, sd, r, s, taper=None):
        add([line([(-0.1, v), (3.1, v)], sd, 0.02)], r, s, SD, taper); add([line([(2.9, v), (6.2, v)], sd + 50, 0.02)], r, s, SE, taper)
    if name == "rosa_luz":                          # luz quente no peito e no quadril, sumindo para baixo
        for k, s in enumerate((0.34, 0.28, 0.22, 0.16, 0.10, 0.06)):
            add([line([(-0.2, 0.15 + 0.16 * k), (PREF + 0.2, 0.15 + 0.16 * k)], 10 + k, 0.02)], 0.14, s, T)
        for k, s in enumerate((0.30, 0.22, 0.15, 0.09, 0.05)): skirt_line(2.02 + 0.13 * k, 20 + k, 0.13, s)
        for k, s in enumerate((0.36, 0.30)): add([line([(-0.2, -0.55 + 0.25 * k), (PREF + 0.2, -0.55 + 0.25 * k)], 30 + k, 0.02)], 0.15, s, T)
        add(fill_rows(18.9, 21.1, -0.6, 0.6, 0.14, 33, 0.01), 0.15, 0.30, T)            # luz no topo dos ombros
        sleeves(fill_rows(19.4, 20.6, -0.6, 0.6, 0.14, 36, 0.01), 0.15, 0.34)
        for k, s in enumerate((0.38, 0.32, 0.24, 0.16, 0.09, 0.05)):
            sleeves([line([(-0.2, -0.45 + 0.2 * k), (MP + 0.2, -0.45 + 0.2 * k)], 80 + k, 0.02)], 0.14, s)
    elif name == "rosa_sombra":                     # sombra fria descendo para a barra, debaixo da aba e debaixo do obi
        for k, s in enumerate((0.42, 0.34, 0.26, 0.19, 0.13, 0.08)): skirt_line(3.36 - 0.12 * k, 40 + k, 0.12, s)
        for k, s in enumerate((0.40, 0.25, 0.12)):
            add([line([(0.04 + 0.07 * k, 1.97), (0.05 + 0.07 * k, 3.37)], 60 + k, 0.006)], 0.07, s, SD)
        for k, s in enumerate((0.30, 0.20, 0.10)):
            add([line([(-0.2, 1.74 + 0.07 * k), (PREF + 0.2, 1.74 + 0.07 * k)], 70 + k, 0.01)], 0.07, s, T)
        us = [MP * k / 60 for k in range(61)]; hv = [hem_v(u) for u in us]
        for k, s in enumerate((0.40, 0.30, 0.21, 0.13, 0.07)):     # manga escurecendo para a barra, seguindo a curva da barra
            sleeves([line([(u, v - 0.03 - 0.13 * k) for u, v in zip(us, hv)], 90 + k, 0.01)], 0.12, s)
        for k, s in enumerate((0.34, 0.20, 0.10)):                 # lado de dentro da manga (encostado no corpo) mais fundo
            for m, uc in ((MD, MP * 0.75), (ME, MP * 0.25)):
                add([line([(uc + (k - 1) * 0.12, 0.25), (uc + (k - 1) * 0.12, 2.1)], 95 + k, 0.01)], 0.11, s, m)
    elif name == "asanoha":                         # folha de canhamo: rede de triangulos + estrela do meio de cada triangulo ate os cantos
        e0 = PREF / 17.0; RL, RS = 0.0125, 0.0105
        def region(ua, ub, va, vb, only, sd, e=e0):
            h = e * math.sqrt(3) / 2
            j0, j1 = int(math.floor(va / h)) - 1, int(math.ceil(vb / h)) + 1
            vx = lambda i, j: (i * e + (j % 2) * e / 2, j * h)
            for j in range(j0, j1 + 1):               # linhas retas de ponta a ponta: horizontais e as duas diagonais
                c = clip((ua - 1, j * h), (ub + 1, j * h), ua, ub, va, vb)
                if c: sd += 1; add([line(c, sd, 0.0025, 0.05)], RL, 0.95, only)
            span = (vb - va) / h * e / 2 + 2 * e
            for i in range(int(math.floor((ua - span) / e)) - 1, int(math.ceil((ub + span) / e)) + 2):
                for sg in (1, -1):
                    p = (i * e + sg * (va - 0.5) / h * e / 2, va - 0.5); q = (i * e + sg * (vb + 0.5) / h * e / 2, vb + 0.5)
                    c = clip(p, q, ua, ub, va, vb)
                    if c: sd += 1; add([line(c, sd, 0.0025, 0.05)], RL, 0.95, only)
            for j in range(j0, j1 + 1):               # estrelinhas
                for i in range(int(math.floor(ua / e)) - 2, int(math.ceil(ub / e)) + 2):
                    A = vx(i, j); B = (A[0] + e, A[1])
                    for dj in (1, -1):
                        C = (A[0] + e / 2, A[1] + dj * h); G = ((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3)
                        if not (ua - 0.02 < G[0] < ub + 0.02 and va - 0.02 < G[1] < vb + 0.02): continue
                        for (p0, p1) in ((A, G), (G, B), (G, C)):
                            c = clip(p0, p1, ua, ub, va, vb)
                            if c and math.dist(*c) > 0.03: sd += 1; add([line(c, sd, 0.0015, 0.04)], RS, 0.9, only)
        region(-0.15, PREF + 0.15, -0.80, 1.07, T, 1000); region(-0.15, PREF + 0.15, 1.68, 2.04, T, 2000)
        em = MP / 11.0                              # 11 desenhos certinhos na volta da manga: a emenda some
        for m, sd in ((MD, 8000), (ME, 9000)): region(-0.15, MP + 0.15, -0.70, 2.35, m, sd, em)
        region(18.9, 21.1, -0.6, 0.6, T, 3000)                                  # topo dos ombros (ilha plana)
        for m, sd in ((MD, 8600), (ME, 9600)): region(19.4, 20.6, -0.6, 0.6, m, sd, em)
        region(-0.02, 3.02, 1.96, 3.31, SD, 5000); region(2.98, 6.12, 1.96, 3.31, SE, 7000)
    elif name == "obi_base":
        add(fill_rows(-0.1, PREF + 0.1, 1.06, 1.70, 0.045, 100), 0.05, 1.0, T)
    elif name == "obi_xadrez":                      # xadrez creme so na frente (o resto fica debaixo do haori)
        q = PREF / 46.0; r = 0.022
        for jj in range(5):
            v0 = 1.06 + jj * q
            for ii in range(0, 46):
                if (ii + jj) % 2: continue
                ua, ub = ii * q, ii * q + q; sd = 200 + ii * 7 + jj
                sq = [line([(ua + r, v0 + r), (ub - r, v0 + r), (ub - r, v0 + q - r), (ua + r, v0 + q - r), (ua + r, v0 + r + 0.01)], sd, 0.002, 0.03)]
                sq += fill_rows(ua + r, ub - r, v0 + r, v0 + q - r, r, sd + 3000, 0.0015)
                add(sq, r, 1.0, T)
    elif name == "obiage_verde":
        add(fill_rows(-0.1, PREF + 0.1, 1.035, 1.095, 0.028, 400), 0.032, 1.0, T)
    elif name == "obijime":
        add(fill_rows(-0.1, PREF + 0.1, 1.405, 1.445, 0.02, 500), 0.024, 1.0, T)
        for (du, dv, rr) in ((0.0, 1.425, 0.05), (-0.075, 1.40, 0.032), (0.075, 1.40, 0.032)):
            add([line([(du - 0.02, dv), (du + 0.02, dv + 0.005)], 510, 0.002, 0.01)], rr, 1.0, T)
    elif name == "gola_branca":                     # gola branca de baixo aparecendo no V (aba esquerda dela por cima)
        for (a, b, sd) in (((-0.40, -0.10), (0.16, 1.06), 11), ((0.40, -0.10), (0.0, 0.60), 12)):
            for k, off in enumerate((0.0, 0.035, 0.07)):
                add([line([(a[0] + off, a[1]), (b[0] + off * 0.6, b[1])], sd * 10 + k, 0.002, 0.04)], 0.024, 1.0, T)
    elif name == "linha_gola":
        add([line([(-0.412, -0.10), (0.148, 1.06)], 21, 0.002, 0.04)], 0.012, 0.9, T)
    elif name == "barra_branca":                    # a roupa branca de baixo aparecendo na barra e na beirada da aba
        add(fill_rows(-0.1, 3.1, 3.315, 3.38, 0.025, 600), 0.028, 1.0, SD); add(fill_rows(2.9, 6.2, 3.315, 3.38, 0.025, 610), 0.028, 1.0, SE)
    elif name == "borda_aba":                       # sombrinha fina na beirada da aba de cima (esquerda dela por cima)
        add([line([(6.088, 1.97), (6.09, 3.29)], 620, 0.002)], 0.012, 0.8, SE)
        add([line([(0.11, 1.97), (0.115, 3.27)], 621, 0.002)], 0.03, 0.35, SD)
    return out

# ---------------------------------------------------------------- haori preto
def haori_geo(cl):
    g = ns.get("nz_hp_geo")
    if g: return g
    B = cl["Nz_Haori_Torso"]; S = cl["Nz_Haori_Manga_Direita"]
    vh = max(v * 0.005 for v in range(0, 1400) if B.at(1.0, v * 0.005) is not None)
    vc = max(v * 0.005 for v in range(0, 1100) if S.at(3.0, v * 0.005) is not None)
    uj = min(u * 0.01 for u in range(0, 520) if S.at(u * 0.01, vc - 0.05) is not None)
    edge = []
    for i in range(80):
        v = 1.25 + i * 0.1
        if v > vh - 0.03: break
        for k in range(280):
            u = 0.0 + k * 0.01
            if B.at(u, v) is not None: edge.append((u, v)); break
    g = dict(V_HEM=vh, V_CUFF=vc, U_JUNC=uj, edge=edge); ns["nz_hp_geo"] = g
    print("haori geo: V_HEM %.3f V_CUFF %.3f U_JUNC %.3f borda %d pontos" % (vh, vc, uj, len(edge)))
    return g
def plan_haori(name, cl):
    """o mesmo plano de luz/sombra/dobras do haori aprovado (sem os quadrados): U em quadrados, V = 0 no ombro, + frente, - costas"""
    g = haori_geo(cl); V_HEM, V_CUFF, U_JUNC, edge = g["V_HEM"], g["V_CUFF"], g["U_JUNC"], g["edge"]
    B = "Nz_Haori_Torso"; S = "Nz_Haori_Manga_Direita"; out = []
    def add(strokes, r, s, only=None, taper=None): out.extend((q, r, s, only, taper) for q in strokes)
    FB = {1: ((1.04, 2.5), (1.50, 3.4)), -1: ((0.0, 2.3), (0.76, 3.1), (1.44, 3.5))}; FS = ((2.66, 1.9), (3.46, 2.4))
    if name in ("dobras", "dobras_fundo", "dobras_luz", "brilho"):
        fl = []
        for sg in (1, -1):
            for u, v0 in FB[sg]: fl.append(([(u, sg * v0), (u + 0.05, sg * (v0 + 1.9)), (u, sg * (V_HEM - 0.03))], B, int(u * 1000) + sg * 7, u > 0))
            for u, v0 in FS: fl.append(([(u, sg * v0), (u + 0.05, sg * (v0 + 1.2)), (u - 0.02, sg * (V_CUFF - 0.03))], S, int(u * 1000) + sg * 5, True))
            fl.append(([(2.56, sg * 4.8), (2.52, sg * (V_HEM - 0.03))], B, 2550 + sg, True))
        for (pts, only, sd, mir) in fl:
            ax = line(pts, sd, 0.010, 0.08); n = len(ax); t = [i / (n - 1) for i in range(n)]; rr = [0.035 + 0.25 * sm(x) for x in t]
            if name == "dobras": P = ax; r = 0.285; pr = [x / 0.285 for x in rr]; s = 0.55
            elif name == "dobras_fundo": P = [(u + 0.74 * x, v) for (u, v), x in zip(ax, rr)]; r = 0.085; pr = [0.22 + 0.78 * sm(x) for x in t]; s = 0.70
            else:
                P = [(u + x + 0.085, v) for (u, v), x in zip(ax, rr)]; r = 0.075 if name == "dobras_luz" else 0.085
                pr = [0.25 + 0.75 * math.sin(math.pi * x) ** 0.7 for x in t]; s = 0.36 if name == "dobras_luz" else 0.22
            for q in ([P, mirror(P)] if mir else [P]): out.append((q, r, s, only, pr))
    if name == "luz": add([line([(-5.0, 0.0), (5.0, 0.0)], 499, 0.02, 0.08)], 0.62, 0.36)
    for sg in (1, -1):
        if name == "luz":
            for k, s in enumerate((0.32, 0.27, 0.22, 0.17, 0.13, 0.10, 0.07, 0.05, 0.03)):
                v = 0.35 * (k + 1); add(sym([(0.0, sg * v), (5.0, sg * v)], 500 + k * 10 + sg, 0.03), 0.62, s)
        elif name == "sombra":
            for k, s in enumerate((0.45, 0.38, 0.31, 0.25, 0.19, 0.14, 0.10, 0.07, 0.05, 0.03)):
                d = 0.3 * k; add(sym([(0.0, sg * (V_HEM - d)), (3.0, sg * (V_HEM - d))], 100 + k * 10 + sg, 0.03), 0.60, s, B)
            for k, (s, u0) in enumerate(((0.36, 1.45), (0.28, 1.35), (0.20, 1.25), (0.12, 1.15), (0.06, 1.05))):
                d = 0.3 * k; add(sym([(u0, sg * (V_CUFF - d)), (5.0, sg * (V_CUFF - d))], 200 + k * 10 + sg, 0.03), 0.50, s)
        elif name == "filete_luz":
            add(sym([(0.0, sg * (V_HEM - 0.05)), (3.0, sg * (V_HEM - 0.05))], 700 + sg, 0.004), 0.045, 0.60, B)
            add(sym([(U_JUNC + 0.02, sg * (V_CUFF - 0.05)), (5.0, sg * (V_CUFF - 0.05))], 710 + sg, 0.004), 0.045, 0.60, S)
            if sg > 0 and edge: add(sym([(u + 0.05, v) for (u, v) in edge], 720, 0.003), 0.045, 0.55, B)
        elif name == "brilho":
            for k, s in enumerate((0.40, 0.34, 0.28, 0.22, 0.17, 0.13, 0.09, 0.06, 0.04)):
                v = 0.35 * (k + 1); add(sym([(0.0, sg * v), (5.0, sg * v)], 900 + k * 10 + sg, 0.02), 0.60, s)
    if name == "brilho": add([line([(-5.0, 0.0), (5.0, 0.0)], 899, 0.015, 0.08)], 0.60, 0.44)
    return out

# ---------------------------------------------------------------- cabelo + laco
def plan_cabelo(name, cl):
    m = json.loads(ns["nz_cabelo_meta"]); META = m["META"]; H = "Nz_Cabelo"; LC = "Nz_Laco"; out = []
    def add(strokes, r, s, only=None, taper=None): out.extend((q, r, s, only, taper) for q in strokes)
    CAPU = 2 * math.pi * 0.66; PER = math.pi * 0.1
    def v_ring(u, z0):
        best = None
        for k in range(70):
            v = 0.15 + k * 0.015; a = cl[H].at(u, v)
            if a and (best is None or abs(a[0].z - z0) < best[0]): best = (abs(a[0].z - z0), v)
        return best[1] if best else 0.6
    if name in ("cabelo_luz", "cabelo_brilho"):
        us = [CAPU * k / 64 for k in range(65)]; vr = [v_ring(u, 4.985) for u in us]
        if name == "cabelo_luz":                     # faixa de luz azulada em volta da cabeca + reflexo comprido em cada mecha
            for dv, s in ((0.0, 0.40), (-0.05, 0.22), (0.05, 0.22)):
                add([line([(u, v + dv) for u, v in zip(us, vr)], 31, 0.01)], 0.075, s, H)
            for mt in META:
                u = mt["u0"] + 0.25 * mt["per"]; L = mt["L"]
                pts = line([(u, 0.10 * L), (u, 0.50 * L)], int(mt["u0"] * 10), 0.003); add([pts], max(0.02, 0.16 * mt["per"]), 0.34, H, bump(len(pts)))
        else:                                        # brilho de anime: grupinhos de 2 a 4 tracos, com espaco irregular entre eles (nada de pente repetido)
            rg = random.Random(77); u = rg.uniform(0.0, 0.3)
            while u < CAPU - 0.1:
                for _ in range(rg.choice((2, 3, 3, 4))):
                    v = v_ring(u, 4.985) + rg.uniform(-0.02, 0.02); ln = rg.uniform(0.06, 0.13); tl = rg.uniform(-0.018, 0.018)
                    pts = line([(u - tl, v - ln / 2), (u + tl, v + ln / 2)], int(u * 1000), 0.002, 0.015); add([pts], rg.uniform(0.014, 0.022), 0.7, H, bump(len(pts), 0.15))
                    u += rg.uniform(0.045, 0.075)
                u += rg.uniform(0.35, 0.7)
    elif name in ("pontas_vermelho", "pontas_laranja"):   # pontas pegando fogo: so o finalzinho de cada mecha (vermelho, depois laranja)
        red = name == "pontas_vermelho"; s = 0.55 if red else 0.62
        for ci, mt in enumerate(META):
            L = mt["L"]; per = mt["per"]; front = mt.get("chain", ci) < 4; rg = random.Random(300 + ci)
            zone = (0.55 if front else 0.85) if red else (0.25 if front else 0.40)
            zone = min(zone, 0.4 * L) + rg.uniform(-0.05, 0.05); v0 = L - zone
            for j in range(4):
                u = mt["u0"] + per * (j + 0.5) / 4
                pts = line([(u, v0), (u, 0.999 * L)], int(mt["u0"] * 100) + j, 0.002, 0.04)
                add([pts], max(0.03, 0.17 * per), s, H, ramp(len(pts), 0.0, 0.35))
    elif name == "laco_base":
        for u0, L in ((0.0, 0.29), (0.5, 0.29), (1.2, 0.247), (1.7, 0.204), (2.4, 0.06)):
            add(fill_rows(u0 + 0.005, u0 + PER - 0.005, 0.0, L, 0.026, int(u0 * 100) + 900, 0.001, along="v"), 0.03, 1.0, LC)
    elif name == "laco_sombra":                     # o rosa fica mais fundo perto do no
        for u0, ln, r in ((0.0, 0.075, 0.035), (0.5, 0.075, 0.035), (1.2, 0.05, 0.03), (1.7, 0.05, 0.03)):
            for j in range(6): add([line([(u0 + PER * (j + 0.5) / 6, 0.0), (u0 + PER * (j + 0.5) / 6, ln)], 950 + j, 0.002, 0.02)], r, 0.45, LC, [1.0, 0.75, 0.45, 0.2])
    elif name == "laco_luz":
        for u0 in (0.0, 0.5):
            u = u0 + 0.25 * PER; pts = line([(u, 0.10), (u, 0.24)], 970, 0.003, 0.02); add([pts], 0.035, 0.5, LC, bump(len(pts)))
        add([line([(2.4 + 0.25 * PER - 0.02, 0.03), (2.4 + 0.25 * PER + 0.02, 0.035)], 975, 0.001, 0.01)], 0.02, 0.6, LC)
    return out

# ---------------------------------------------------------------- perneiras, meias, sandalias, bambu, cordao
def best_u(c, v, umax, sign, n=60):
    best = None
    for k in range(n):
        u = umax * k / n; a = c.at(u, v)
        if a and (best is None or sign * a[1].z > best[0]): best = (sign * a[1].z, u)
    return best[1] if best else umax / 4
def plan_acess(name, cl):
    out = []; WR, WL = "Nz_Perneira_Direita", "Nz_Perneira_Esquerda"; SR, SL = "Nz_Sandalia_Direita", "Nz_Sandalia_Esquerda"; BA = "Nz_Bambu"; CO = "Nz_Cordao"
    def add(strokes, r, s, only=None, taper=None): out.extend((q, r, s, only, taper) for q in strokes)
    PW = 3.884
    def both(strokes, r, s, taper=None):
        for w in (WR, WL): add(strokes, r, s, w, taper)
    if name == "perneira_luz":                      # luz no alto de cada rolinho
        for z in (0.268, 0.505, 0.741):
            for dv, s in ((0.0, 0.38), (-0.03, 0.18)): both([line([(-0.05, 1 - z + dv), (PW + 0.14, 1 - z + dv)], int(z * 1000), 0.006)], 0.06, s)
    elif name == "perneira_sombra":                 # sombra nos vincos entre os rolinhos
        for z in (0.387, 0.623, 0.86, 0.16): both([line([(-0.05, 1 - z), (PW + 0.14, 1 - z)], int(z * 999), 0.004)], 0.04, 0.45)
    elif name == "meia":
        both(fill_rows(-0.05, PW + 0.05, 0.855, 0.995, 0.03, 40), 0.034, 1.0)
    elif name == "meia_sombra":
        both([line([(-0.05, 0.862), (PW + 0.14, 0.862)], 41, 0.003)], 0.035, 0.45); both([line([(-0.05, 0.985), (PW + 0.14, 0.985)], 42, 0.003)], 0.025, 0.35)
    elif name == "amarras":                         # cordinhas brancas nos vincos, com um lacinho do lado de fora
        for z in (0.387, 0.623):
            both([line([(-0.05, 1 - z), (PW + 0.14, 1 - z)], int(z * 777), 0.003, 0.04)], 0.016, 1.0)
            uk = 1.08
            for (a, b) in (((uk, 1 - z), (uk + 0.07, 1 - z - 0.035)), ((uk, 1 - z), (uk - 0.07, 1 - z - 0.035)), ((uk, 1 - z), (uk + 0.03, 1 - z + 0.06)), ((uk, 1 - z), (uk - 0.025, 1 - z + 0.065))):
                both([line([a, b], int(z * 555), 0.002, 0.02)], 0.014, 1.0)
    elif name in ("sola_topo", "sola_baixo", "sola_luz"):
        for (s_, x0, x1) in ((SR, 3.52, 4.48), (SL, 2.52, 3.48)):
            if name == "sola_topo": add(fill_rows(x0, x1, -0.57, 0.62, 0.035, 60, 0.002), 0.04, 1.0, s_)
            elif name == "sola_baixo": add(fill_rows(x0, x1, 0.93, 2.12, 0.05, 80, 0.002), 0.055, 1.0, s_)
            else:
                add([line([(x0 + 0.10, 0.36), ((x0 + x1) / 2, 0.44), (x1 - 0.10, 0.36)], 90, 0.01)], 0.15, 0.25, s_)
                add([line([(x0 + 0.08, -0.46), ((x0 + x1) / 2, -0.50), (x1 - 0.08, -0.46)], 91, 0.01)], 0.12, 0.22, s_)
    elif name == "sola_lado":
        for s_ in (SR, SL): add(fill_rows(-0.05, 3.7, 0.185, 0.28, 0.025, 70), 0.03, 1.0, s_)
    elif name == "tiras":
        for s_ in (SR, SL):
            add(fill_rows(5.98, 6.16, 5.98, 7.15, 0.02, 95, 0.001, along="v"), 0.024, 1.0, s_)
            add(fill_rows(6.98, 7.16, 5.98, 7.15, 0.02, 96, 0.001, along="v"), 0.024, 1.0, s_)
    elif name == "bambu_base":
        add(fill_rows(-0.02, 0.60, -0.02, 1.30, 0.03, 100, 0.002, along="v"), 0.034, 1.0, BA)
        for cu in (2.0, 4.0): add(fill_rows(cu - 0.62, cu + 0.62, -0.62, 0.62, 0.05, 110, 0.002), 0.055, 1.0, BA)
    elif name in ("bambu_luz", "bambu_sombra"):
        u = best_u(cl[BA], 0.64, 0.56, 1 if name == "bambu_luz" else -1); s = 0.42 if name == "bambu_luz" else 0.40
        for du, f in ((0.0, 1.0), (0.05, 0.5), (-0.05, 0.5)):
            add([line([(u + du, 0.02), (u + du, 1.26)], 120, 0.003)], 0.05, s * f, BA)
    elif name == "bambu_nos":
        for v in (0.28, 1.00): add(fill_rows(-0.02, 0.60, v - 0.012, v + 0.012, 0.012, 130), 0.014, 1.0, BA)
    elif name == "bambu_ponta":
        for cu in (2.0, 4.0):
            for rr in (0.43, 0.52, 0.58):
                pts = [(cu + rr * math.cos(2 * math.pi * k / 48), rr * math.sin(2 * math.pi * k / 48)) for k in range(49)]
                add([line(pts, 140, 0.002, 0.04)], 0.06, 1.0, BA)
    elif name == "bambu_oco":
        for cu in (2.0, 4.0): add(fill_rows(cu - 0.30, cu + 0.30, -0.30, 0.30, 0.05, 150, 0.002), 0.055, 1.0, BA)
    elif name == "cordao":
        add(fill_rows(-0.01, 0.16, -0.01, 3.33, 0.02, 160, 0.001, along="v"), 0.024, 1.0, CO)
    elif name == "cordao_luz":
        u = best_u(cl[CO], 1.6, 0.151, 1, 30); add([line([(u, 0.02), (u, 3.30)], 170, 0.002)], 0.018, 0.45, CO)
    return out

# ---------------------------------------------------------------- bambu fofinho (desenho de crianca) + cordao
def best_axis(c, v, umax, axis, n=72):
    best = None
    for k in range(n):
        u = umax * k / n; a = c.at(u, v)
        if a and (best is None or a[1][axis] > best[0]): best = (a[1][axis], u)
    return best[1] if best else umax / 4
def plan_bambu(name, cl):
    out = []; BA = "Nz_Bambu"; CO = "Nz_Cordao"; UM = 0.60
    def add(strokes, r, s, only=None, taper=None): out.extend((q, r, s, only, taper) for q in strokes)
    def kid(pts, seed, amp=0.010, step=0.03): return line(pts, seed, amp, step)       # mao de crianca: treme bem mais
    if name == "bambu_base":
        add(fill_rows(-0.03, UM + 0.03, -0.02, 1.30, 0.03, 100, 0.004, along="v"), 0.036, 1.0, BA)
        for cu in (2.0, 4.0): add(fill_rows(cu - 0.64, cu + 0.64, -0.64, 0.64, 0.05, 110, 0.003), 0.058, 1.0, BA)
    elif name == "bambu_rabisco":                   # giz de cera: zigue-zague claro por cima, com falhas
        rg = random.Random(3)
        for seg_ in ((0.04, 0.24), (0.33, 0.95), (1.05, 1.25)):
            v = seg_[0]; k = 0
            while v < seg_[1]:
                ua, ub = (rg.uniform(0.0, 0.08), UM - rg.uniform(0.0, 0.12)) if k % 2 == 0 else (UM - rg.uniform(0.0, 0.08), rg.uniform(0.0, 0.12))
                if rg.random() > 0.22:
                    add([kid([(ua, v), (ub, v + rg.uniform(0.07, 0.15))], 200 + k, 0.012, 0.025)], rg.uniform(0.012, 0.02), rg.uniform(0.22, 0.42), BA)
                v += rg.uniform(0.05, 0.10); k += 1
    elif name == "bambu_sombra":                    # sombra chapada de lapis embaixo, sem degrade
        u = best_axis(cl[BA], 0.64, UM, 2) + UM / 2
        for du in (-0.07, 0.0, 0.07): add([kid([(u + du, 0.02), (u + du, 1.26)], 300 + int(du * 100), 0.008)], 0.045, 0.75, BA)
    elif name == "bambu_nos":                       # nos com traco grosso e tremido, cada um meio torto
        for i, v in enumerate((0.28, 1.00)):
            for k in range(2): add([kid([(-0.04, v - 0.012 + 0.008 * k), (UM / 2, v + 0.01), (UM + 0.04, v - 0.006 * k)], 400 + i * 10 + k, 0.008)], 0.02, 1.0, BA)
            add([kid([(-0.04, v + 0.04), (UM + 0.04, v + 0.035)], 420 + i, 0.006)], 0.010, 0.7, BA)
    elif name == "bambu_brilho":                    # tracinhos brancos de giz e bolinhas
        u = best_axis(cl[BA], 0.64, UM, 2) + 0.03
        for (a, b) in ((0.06, 0.22), (0.36, 0.58), (0.66, 0.90), (1.07, 1.20)):
            add([kid([(u, a), (u + 0.01, b)], 500 + int(a * 100), 0.004)], 0.016, 1.0, BA)
        for (du, v) in ((0.07, 0.62), (0.08, 0.15), (0.06, 1.14)):
            add([[(u + du, v), (u + du + 0.002, v + 0.004)]], 0.012, 1.0, BA)
    elif name == "coracao":                         # coracaozinho rosa na frente do bambu
        u0 = best_axis(cl[BA], 0.64, UM, 1); a0 = cl[BA].at(u0, 0.64); a1 = cl[BA].at(u0 + 0.02, 0.64); u0 += 0.035 * (1 if (a1 and a0 and a1[0].z > a0[0].z) else -1); a0 = cl[BA].at(u0, 0.64); a1 = cl[BA].at(u0 + 0.02, 0.64)
        up = 1 if (a1 and a0 and a1[0].z > a0[0].z) else -1
        for sc in (1.0, 0.72, 0.46, 0.22):
            pts = []
            for k in range(41):
                t = 2 * math.pi * k / 40; x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
                pts.append((u0 + up * (y + 2) * 0.0036 * sc, 0.64 + x * 0.0036 * sc))
            add([kid(pts, 600 + int(sc * 10), 0.002, 0.012)], 0.012, 1.0, BA)
    elif name == "bambu_ponta":
        for cu in (2.0, 4.0):
            for rr in (0.43, 0.52, 0.58):
                pts = [(cu + rr * math.cos(2 * math.pi * k / 48), rr * math.sin(2 * math.pi * k / 48)) for k in range(49)]
                add([line(pts, 140, 0.004, 0.04)], 0.06, 1.0, BA)
    elif name == "ponta_contorno":                  # contorno tremido na beirada e no buraquinho
        for cu in (2.0, 4.0):
            for rr, w in ((0.60, 0.028), (0.36, 0.022)):
                pts = [(cu + rr * math.cos(2 * math.pi * k / 48), rr * math.sin(2 * math.pi * k / 48)) for k in range(50)]
                add([kid(pts, 700 + int(rr * 100), 0.012, 0.04)], w, 1.0, BA)
    elif name == "cordao":
        add(fill_rows(-0.01, 0.16, -0.01, 3.33, 0.02, 160, 0.001, along="v"), 0.024, 1.0, CO)
    elif name == "cordao_rabisco":
        u = best_u(cl[CO], 1.6, 0.151, 1, 30); rg = random.Random(9); v = 0.04
        while v < 3.28:
            n = rg.uniform(0.10, 0.22); add([kid([(u, v), (u + 0.01, v + n)], int(v * 100), 0.003)], 0.014, 0.8, CO); v += n + rg.uniform(0.06, 0.14)
    return out

# nome, mistura, cor sRGB, queda, macio, modo
JOBS = {
 "roupa": dict(pieces=("Nz_Quimono_Torso", "Nz_Quimono_Manga_Direita", "Nz_Quimono_Manga_Esquerda", "Nz_Quimono_Saia_Direita", "Nz_Quimono_Saia_Esquerda"), img="Nz_Roupa_Color", base=(246, 152, 170), unit=1.0,
               period={"Nz_Quimono_Torso": "PREF", "Nz_Quimono_Manga_Direita": "MANGA_P", "Nz_Quimono_Manga_Esquerda": "MANGA_P"}, plan=plan_roupa,
               layers=[("rosa_luz", 'MIX', (255, 198, 204), 'SMOOTH', True, None), ("rosa_sombra", 'MIX', (216, 106, 142), 'SMOOTH', True, None),
                       ("asanoha", 'MIX', (198, 78, 118), 'SMOOTH', False, "hard"),
                       ("obi_base", 'MIX', (122, 26, 44), 'CONSTANT', False, "hard"), ("obi_xadrez", 'MIX', (244, 232, 218), 'CONSTANT', False, "hard"),
                       ("obiage_verde", 'MIX', (150, 196, 110), 'CONSTANT', False, "hard"), ("obijime", 'MIX', (236, 146, 62), 'CONSTANT', False, "hard"),
                       ("gola_branca", 'MIX', (250, 246, 242), 'CONSTANT', False, "hard"), ("linha_gola", 'MIX', (198, 78, 118), 'SMOOTH', False, "hard"),
                       ("barra_branca", 'MIX', (250, 246, 242), 'CONSTANT', False, "hard"), ("borda_aba", 'MIX', (198, 78, 118), 'SMOOTH', False, "hard"), ("forro", 'MIX', (226, 128, 156), 'CONSTANT', False, None)]),
 "haori": dict(pieces=("Nz_Haori_Torso", "Nz_Haori_Manga_Direita", "Nz_Haori_Manga_Esquerda"), painted=("Nz_Haori_Torso", "Nz_Haori_Manga_Direita"),
               img="Nz_Haori_Color", base=(30, 28, 40), unit=0.5350, plan=plan_haori,
               layers=[("luz", 'MIX', (52, 54, 78), 'SMOOTH', True, None), ("sombra", 'MIX', (14, 12, 22), 'SMOOTH', True, None),
                       ("dobras", 'MIX', (16, 14, 26), 'SMOOTH', True, None), ("dobras_fundo", 'MIX', (8, 7, 14), 'SMOOTH', True, None),
                       ("dobras_luz", 'MIX', (44, 46, 68), 'SMOOTH', True, None), ("brilho", 'ADD', (9, 10, 17), 'SMOOTH', True, None),
                       ("filete_luz", 'ADD', (26, 28, 42), 'SMOOTH', True, None), ("forro", 'MIX', (22, 20, 32), 'CONSTANT', False, None)]),
 "cabelo": dict(pieces=("Nz_Cabelo", "Nz_Laco"), img="Nz_Cabelo_Color", base=(28, 26, 42), unit=1.0, plan=plan_cabelo,
               layers=[("cabelo_luz", 'MIX', (70, 80, 124), 'SMOOTH', True, None), ("cabelo_brilho", 'MIX', (124, 140, 196), 'SMOOTH', False, "hard"),
                       ("pontas_vermelho", 'MIX', (186, 44, 52), 'SMOOTH', True, None), ("pontas_laranja", 'MIX', (250, 132, 56), 'SMOOTH', True, None),
                       ("laco_base", 'MIX', (250, 166, 190), 'CONSTANT', False, "hard"), ("laco_sombra", 'MIX', (226, 110, 150), 'SMOOTH', True, None),
                       ("laco_luz", 'MIX', (255, 214, 226), 'SMOOTH', True, None)]),
 "acess": dict(pieces=("Nz_Perneira_Direita", "Nz_Perneira_Esquerda", "Nz_Sandalia_Direita", "Nz_Sandalia_Esquerda", "Nz_Bambu", "Nz_Cordao"),
               img="Nz_Acessorios_Color", base=(30, 28, 44), unit=1.0, plan=plan_acess, period={"Nz_Perneira_Direita": 3.884, "Nz_Perneira_Esquerda": 3.884},
               masks=dict(tiras=lambda u, v: u > 5.5 and v > 5.5, sola_topo=lambda u, v: 2.4 < u < 4.6 and -0.7 < v < 0.75, sola_luz=lambda u, v: 2.4 < u < 4.6 and -0.7 < v < 0.75,
                          sola_baixo=lambda u, v: 2.4 < u < 4.6 and 0.85 < v < 2.2, sola_lado=lambda u, v: u < 3.8 and 0.15 < v < 0.3,
                          bambu_ponta=lambda u, v: u > 1.2 and 0.36 < math.hypot(u - (2.0 if u < 3.0 else 4.0), v) < 0.65),
               layers=[("perneira_luz", 'MIX', (72, 78, 116), 'SMOOTH', True, None), ("perneira_sombra", 'MIX', (14, 12, 22), 'SMOOTH', True, None),
                       ("meia", 'MIX', (246, 244, 240), 'CONSTANT', False, "hard"), ("meia_sombra", 'MIX', (196, 200, 222), 'SMOOTH', True, None),
                       ("amarras", 'MIX', (246, 244, 240), 'CONSTANT', False, "hard"),
                       ("sola_topo", 'MIX', (236, 210, 160), 'CONSTANT', False, "hard"), ("sola_lado", 'MIX', (178, 120, 78), 'CONSTANT', False, "hard"),
                       ("sola_baixo", 'MIX', (122, 80, 54), 'CONSTANT', False, "hard"), ("sola_luz", 'MIX', (250, 236, 198), 'SMOOTH', True, None),
                       ("tiras", 'MIX', (216, 44, 60), 'CONSTANT', False, "hard"),
                       ("bambu_base", 'MIX', (128, 186, 86), 'CONSTANT', False, "hard"), ("bambu_luz", 'MIX', (200, 232, 134), 'SMOOTH', True, None),
                       ("bambu_sombra", 'MIX', (72, 128, 62), 'SMOOTH', True, None), ("bambu_nos", 'MIX', (84, 132, 58), 'SMOOTH', False, "hard"),
                       ("bambu_ponta", 'MIX', (220, 226, 156), 'CONSTANT', False, "hard"),
                       ("cordao", 'MIX', (208, 40, 54), 'CONSTANT', False, "hard"), ("cordao_luz", 'MIX', (255, 124, 116), 'SMOOTH', True, None)]),
 "bambu": dict(pieces=("Nz_Bambu", "Nz_Cordao"), img="Nz_Bambu_Color", base=(124, 204, 96), unit=1.0, plan=plan_bambu,
               masks=dict(bambu_ponta=lambda u, v: u > 1.2 and 0.36 < math.hypot(u - (2.0 if u < 3.0 else 4.0), v) < 0.66,
                          ponta_contorno=lambda u, v: u > 1.2, coracao=lambda u, v: u < 1.2, bambu_brilho=lambda u, v: u < 1.2,
                          bambu_rabisco=lambda u, v: u < 1.2, bambu_sombra=lambda u, v: u < 1.2, bambu_nos=lambda u, v: u < 1.2),
               layers=[("bambu_base", 'MIX', (124, 204, 96), 'CONSTANT', False, "hard"), ("bambu_rabisco", 'MIX', (170, 230, 122), 'CONSTANT', False, "hard"),
                       ("bambu_sombra", 'MIX', (86, 162, 80), 'CONSTANT', False, "hard"), ("bambu_nos", 'MIX', (52, 110, 54), 'CONSTANT', False, "hard"),
                       ("bambu_brilho", 'MIX', (255, 255, 244), 'CONSTANT', False, "hard"), ("coracao", 'MIX', (255, 138, 172), 'CONSTANT', False, "hard"),
                       ("bambu_ponta", 'MIX', (242, 228, 168), 'CONSTANT', False, "hard"), ("ponta_contorno", 'MIX', (70, 128, 60), 'CONSTANT', False, "hard"),
                       ("cordao", 'MIX', (228, 50, 66), 'CONSTANT', False, "hard"), ("cordao_rabisco", 'MIX', (255, 150, 140), 'CONSTANT', False, "hard")]),
}
