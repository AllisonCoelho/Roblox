"""Marco do lote 2: Costelas do Gigante (o baleeiro Baleia-Mãe) e o mastro cravado na areia."""
from lote2_base import *

HIST = ("A Baleia-Mãe era um baleeiro tão grande que a tripulação morava dentro dele. Caiu do mar de cima na Grande Quebra e "
        "encalhou nesta praia. O Porto dos Caídos foi feito com as tábuas dela: quase toda casa do Porto tem uma. Sobraram as "
        "costelas, a carranca de baleia e o mastro grande, cravado na areia como uma lança. Quem chega à ilha dorme entre as "
        "costelas e risca os dias numa delas. Quem sobrevive e vai embora prega o nome no pé do mastro.")
LAVADA = (0.74, 0.67, 0.55)
AZUL_VELHO = (0.34, 0.46, 0.54)


def baleia(bm, m):
    """Carranca: cachalote entalhado em madeira, tinta azul descascada, boca aberta e jato em voluta."""
    def pele(i, k, p):
        if k in (6, 7, 8) and i < 8:
            return tom(OSSO, rng.uniform(0.85, 0.98))
        return tom(LAVADA, 0.9) if rng.random() < 0.14 else tom(AZUL_VELHO, rng.uniform(0.85, 1.1))
    esp = [(8.6, 0, 0.3), (8.2, 0, 0.35), (6.0, 0, 0.4), (3.6, 0, 0.3), (1.0, 0, 0), (-2.0, 0, -0.3), (-4.6, 0, -0.1), (-6.8, 0, 0.9), (-8.4, 0, 2.6), (-9.2, 0, 4.2)]
    sec = [(2.4, 3.0), (3.4, 4.2), (4.1, 5.0), (4.4, 5.1), (4.6, 5.0), (4.0, 4.4), (3.0, 3.3), (2.0, 2.2), (1.3, 1.2), (1.1, 0.7)]
    varrer(bm, esp, sec, pele, perfil=redondo(12), m=m)
    # queixo aberto com dentes
    varrer(bm, [(6.6, 0, -3.9), (4.4, 0, -3.3), (2.0, 0, -2.4), (0.4, 0, -1.8)], [(0.7, 0.5), (1.3, 0.8), (1.9, 1.0), (2.4, 0.9)], lambda i, k, p: tom(OSSO, 0.9), perfil=redondo(8), m=m)
    for k in range(6):
        for s in (-1, 1):
            f = k / 5
            torno(bm, [(0.16, 0), (0.02, 0.55)], 5, (0.96, 0.94, 0.86), m @ T((6.3 - f * 3.8, s * (0.24 + f * 0.42), -3.62 + f * 0.98)))
    # olho de latão, sulcos entalhados, nadadeiras
    for s in (-1, 1):
        q = Vector((2.6, s * 2.12, -0.9))
        aro(bm, 0.42, 0.13, LATAO, m @ T(q) @ R(90, "X"), n1=10)
        bola(bm, q, 0.32, (0.07, 0.07, 0.09), m, achata=0.9)
        for k in range(4):
            pts = [Vector((1.2 - k * 1.0 - f * 1.2, s * (2.3 - 0.12 * k - abs(f - 0.5) * 0.5), 1.2 - f * 2.6)) for f in [i / 5 for i in range(6)]]
            varrer(bm, pts, (0.16, 0.16), tom(LAVADA, 1.05), perfil=QUAD, m=m)
        varrer(bm, [(1.4, s * 1.9, -1.4), (0.4, s * 3.4, -2.6), (-1.0, s * 4.6, -3.2), (-2.2, s * 5.2, -3.2)], [(2.0, 0.6), (2.1, 0.45), (1.5, 0.3), (0.3, 0.15)],
               lambda i, k, p: tom(AZUL_VELHO, rng.uniform(0.8, 1.05)), m=m, up=Vector((0, 0, 1)))
        varrer(bm, [(-8.9, 0, 3.7), (-9.9, s * 1.8, 5.0), (-10.8, s * 3.6, 5.7), (-10.6, s * 5.2, 5.3)], [(1.4, 0.6), (2.3, 0.5), (1.9, 0.35), (0.3, 0.12)],
               lambda i, k, p: tom(AZUL_VELHO, rng.uniform(0.8, 1.05)), m=m, up=Vector((-0.6, 0, 0.8)))
    # jato: duas volutas de madeira saindo do respiradouro
    for s in (-1, 1):
        pts = [Vector((5.6, s * 0.2, 2.7)), Vector((5.6, s * 0.35, 4.2))]
        for i in range(9):
            a = i / 8 * math.pi * 1.7
            r = 1.1 - i * 0.09
            pts.append(Vector((5.6, s * (0.4 + 1.1 - r * math.cos(a)), 4.6 + r * math.sin(a))))
        varrer(bm, pts, [(0.55 - 0.03 * i,) * 2 for i in range(len(pts))], lambda i, k, p: tom(OSSO, rng.uniform(0.9, 1.05)), up=Vector((1, 0, 0)), m=m)


def costelas(p, brilho, luzes):
    L, W, H, AF = 112.0, 44.0, 37.0, 9.0
    nau = Nau(L, W, H, th=2.28, sobe_proa=0.18, sobe_popa=0.10)
    M = T((-6, 0, -AF)) @ R(-3, "X")
    MASTRO = Vector((62, 30, 0))
    ANC = Vector((86, -16, 0))

    def chao(x, y):
        z = 0.55 * ruido(x * 0.045, y * 0.045) + 0.25 * ruido(x * 0.13, y * 0.13)
        z += 0.16 * math.sin(x * 0.75 + y * 0.35 + 2.2 * ruido(x * 0.05, y * 0.05))  # ondulação do vento
        mx = suave(66, 44, abs(x + 6))
        z += 5.2 * math.exp(-((y - 26) / 7.5) ** 2) * mx * (0.75 + 0.5 * ruido(x * 0.06, 3))  # duna encostada no lado do vento
        z += 2.6 * math.exp(-((y + 27) / 5.5) ** 2) * suave(66, 44, abs(x + 20)) * (0.6 + 0.6 * ruido(x * 0.08, 9))
        r = math.hypot(x - MASTRO.x, y - MASTRO.y)
        z += 3.0 * math.exp(-((r - 9.5) / 3.2) ** 2) - 2.2 * math.exp(-(r / 5.5) ** 2)  # cratera da queda
        r = math.hypot(x - 1, y)
        z *= suave(6, 13, r)  # acampamento plano
        d = math.hypot(x / 116, y / 82) + 0.09 * ruido(x * 0.02, y * 0.02)
        return z * suave(1.02, 0.85, d) - 11 * suave(0.82, 1.25, d)
    MAR = -2.0

    def cor_areia(x, y, z, inc):
        c = tom(AREIA, 0.98 + 0.09 * ruido(x * 0.05, y * 0.05) + 0.10 * ruido(x * 0.3, y * 0.3))
        c = mix(c, (0.99, 0.95, 0.80), suave(2.0, 5.0, z) * 0.6)
        c = mix(c, tom(AREIA, 0.80), suave(0.25, 0.6, inc) * 0.7)
        c = mix(c, AREIA_MOLHADA, suave(MAR + 1.3, MAR + 0.2, z))
        return mix(c, (0.40, 0.52, 0.48), suave(MAR - 0.5, MAR - 7, z))
    terreno(p["Areia"], chao, cor_areia, -145, 145, -108, 108, 96, 72)

    def no_chao(x, y, dz=0.0):
        return Vector((x, y, chao(x, y) + dz))

    def cor_costela(i, k, q):
        z = (M @ q).z
        c = tom(LAVADA, 0.84 + 0.26 * suave(3, 24, z) + rng.uniform(-0.05, 0.05))
        return mix(mix(tom(LAVADA, 0.55), ALGA, 0.45), c, suave(0.6, 4.0, z))

    # ------------------------------------------------------------ cavername: três peças encavaladas por lado, com cavilhas
    ts = [0.045 + i * 0.0635 for i in range(15)]
    topo = {}
    for i, t in enumerate(ts):
        for s in (-1, 1):
            quebra = {(2, 1): 1.75, (4, -1): 1.45, (7, 1): 1.95, (8, -1): 1.9, (10, 1): 1.35, (12, -1): 1.7, (13, 1): 2.0}.get((i, s), 0)
            fim = quebra or nau.th * rng.uniform(0.96, 1.0)
            topo[i, s] = fim
            alvo = p["Costelas"] if i < 8 else p["CostelasProa"]
            partes = [(0.62, 1.22, -0.55), (1.08, 1.78, 0.55), (1.62, nau.th, -0.55)]
            for a0, a1, dx in partes:
                if a0 > fim - 0.12:
                    continue
                a1r = min(a1, fim)
                n = max(3, int((a1r - a0) / 0.10))
                aa = [a0 + (a1r - a0) * j / n for j in range(n + 1)]
                pts = [nau.pt(t, s * a) - nau.normal(t, s * a) * 0.9 + Vector((dx, 0, 0)) for a in aa]
                sec = [(1.35 - 0.35 * suave(0.6, 2.3, a), 2.3 - 0.95 * suave(0.6, 2.3, a)) for a in aa]
                varrer(alvo, pts, sec, cor_costela, up=[nau.normal(t, s * a) for a in aa], m=M, jit=0.05, var=0.08)
                if a1r == fim:
                    d = pts[-1] - pts[-2]
                    lascas(alvo, pts[-1], d, sec[-1][0], sec[-1][1], tom(LAVADA, 1.08), up=nau.normal(t, s * fim), m=M, comp=3.4 if quebra else 1.0)
                for a in (a0 + 0.06, a1r - 0.06):  # cavilhas de ferro
                    q = nau.pt(t, s * a) + nau.normal(t, s * a) * (0.23 - 0.475 * suave(0.6, 2.3, a)) + Vector((dx, 0, 0))
                    if (M @ q).z > 0.5:
                        prego(alvo, q, nau.normal(t, s * a), 0.24, FERRUGEM, M)
    # ------------------------------------------------------------ longarinas, vaus com joelhos e o convés que sobrou na popa
    b = p["Casco"]
    for th, falta in ((1.05, 0.15), (1.42, 0.3), (1.82, 0.45)):
        for s in (-1, 1):
            i = 0
            while i < len(ts) - 1:
                n = rng.randint(1, 3)
                if rng.random() > falta and all(topo.get((k, s), 0) > th + 0.05 for k in range(i, min(i + n, len(ts) - 1) + 1)):
                    t0, t1 = ts[i] - 0.012, ts[min(i + n, len(ts) - 1)] + 0.012
                    tt = [t0 + (t1 - t0) * k / (2 * n) for k in range(2 * n + 1)]
                    pts = [nau.pt(t, s * th) - nau.normal(t, s * th) * 2.2 for t in tt]
                    varrer(b, pts, (1.3, 0.6), lambda i_, k_, q: tom(LAVADA, 0.72), up=[nau.normal(t, s * th) for t in tt], m=M)
                    for e, d in ((0, pts[0] - pts[1]), (-1, pts[-1] - pts[-2])):
                        lascas(b, pts[e], d, 1.3, 0.6, tom(LAVADA, 0.85), up=nau.normal(tt[e], s * th), m=M, comp=1.2, nz=1)
                i += n
    # tábuas do costado: a popa a bombordo ainda tem parede, a boreste quase tudo foi levado
    K, dth = 15, 0.1
    trechos = []
    for k in range(K):
        th = 0.78 + k * dth
        trechos.append((1, th, rng.uniform(0.0, 0.03), max(0.06, 0.36 - 0.018 * k + rng.uniform(-0.05, 0.05))))
        if k < 6:
            trechos.append((-1, th, rng.uniform(0.0, 0.05), 0.30 - 0.035 * k + rng.uniform(-0.05, 0.05)))
            trechos.append((-1, th, 0.55 + rng.uniform(-0.05, 0.05), 0.80 - 0.03 * k + rng.uniform(-0.05, 0.05)))
        if k in (0, 1, 2, 3, 5, 6):
            trechos.append((1, th, 0.60 + rng.uniform(-0.04, 0.06), 0.88 - 0.02 * k + rng.uniform(-0.05, 0.05)))
        if k in (0, 1, 2, 4, 5, 8, 11, 12):  # as pontas que ainda abraçam a roda de proa
            for s_ in (-1, 1):
                if rng.random() < 0.8:
                    trechos.append((s_, th, rng.uniform(0.80, 0.9), 0.985))
        if k in (4, 8, 9):
            a = rng.uniform(0.38, 0.5)
            trechos.append((1, th, a, a + 0.11))
    for s, th, t0, t1 in trechos:
        if t1 - t0 < 0.05:
            continue
        n = max(2, int((t1 - t0) / 0.028))
        tt = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
        tm = [t for t in tt]
        larg = [(nau.pt(t, s * (th + dth)) - nau.pt(t, s * th)).length * 0.95 for t in tm]
        cor = tom(LAVADA, 0.62) if rng.random() < 0.6 else tom(MAD_V, 0.95)
        if 1.72 < th + dth / 2 < 1.95:
            cor = mix(cor, AZUL_VELHO, 0.75)  # a faixa pintada com o nome
        pts = [nau.pt(t, s * (th + dth / 2)) + nau.normal(t, s * (th + dth / 2)) * 0.42 for t in tm]
        ups = [nau.normal(t, s * (th + dth / 2)) for t in tm]

        def cc(i, k_, q, cor=cor):
            z = (M @ q).z
            return mix(mix(tom(cor, 0.6), ALGA, 0.5), cor, suave(0.3, 3.0, z))
        varrer(b, pts, [(w, 0.5) for w in larg], cc, up=ups, m=M, perfil=QUAD, var=0.1)
        lascas(b, pts[-1], pts[-1] - pts[-2], larg[-1], 0.5, tom(cor, 1.25), up=ups[-1], m=M, comp=3.2, nx=4, nz=1)
        if t0 > 0.04:
            lascas(b, pts[0], pts[0] - pts[1], larg[0], 0.5, tom(cor, 1.25), up=ups[0], m=M, comp=2.6, nx=4, nz=1)
        for i, t in enumerate(ts):
            if t0 + 0.01 < t < t1 - 0.01:
                for dd in (-0.3, 0.3):
                    q = nau.pt(t, s * (th + dth / 2 + dd * dth)) + nau.normal(t, s * th) * 0.67
                    if (M @ q).z > 0.4:
                        prego(b, q, nau.normal(t, s * th), 0.15, FERRUGEM, M)
    # vaus (vigas de um lado ao outro) nas costelas da popa e um no meio, quebrado
    b = p["Conves"]
    ZD = 21.0
    for i in (0, 1, 2, 3):
        w = nau.meia(ts[i], ZD) - 1.6
        x = (ts[i] - 0.5) * L
        varrer(b, [(x, -w, ZD - 1), (x, 0, ZD - 0.6), (x, w, ZD - 1)], (1.4, 1.4), tom(LAVADA, 0.75), m=M)
        for s in (-1, 1):  # joelhos (curva de madeira que segura o vau)
            varrer(b, [(x, s * (w - 0.4), ZD - 6), (x, s * (w - 1.0), ZD - 3.6), (x, s * (w - 2.6), ZD - 2.2), (x, s * (w - 5), ZD - 1.6)],
                   [(0.9, 1.2), (0.95, 1.5), (0.95, 1.4), (0.8, 0.7)], tom(LAVADA, 0.68), up=Vector((1, 0, 0)), m=M)
    i = 6
    w = nau.meia(ts[i], ZD) - 1.6
    x = (ts[i] - 0.5) * L
    varrer(b, [(x, w, ZD - 1), (x, w * 0.5, ZD - 1.0), (x, 1.0, ZD - 2.4)], (1.4, 1.4), tom(LAVADA, 0.75), m=M)
    lascas(b, (x, 1.0, ZD - 2.4), Vector((0, -1, -0.35)), 1.4, 1.4, tom(LAVADA, 1.05), m=M, comp=3.5)
    # o pedaço de convés da popa: dormitório de quem chegou primeiro
    y = -15.0
    while y < 15:
        lg = rng.uniform(1.0, 1.35)
        x0, x1 = (ts[0] - 0.5) * L - 1.5, (ts[3] - 0.5) * L + rng.uniform(-3.5, 2.5)
        if abs(y + lg / 2) < nau.meia(ts[0], ZD) - 1.4 and not (3 < y < 6):
            tabua(b, (x0, y + lg / 2, ZD + 0.15), (x1, y + lg / 2, ZD + 0.15), lg - 0.08, 0.35, rng.choice([tom(MAD_V, 1.1), tom(LAVADA, 0.8), MAD_V]), m=M, quebra=(0.2, 1.6), pregos=True)
        elif 3 < y < 6:
            tabua(b, (x0, y + lg / 2, ZD + 0.15), (x0 + 8, y + lg / 2, ZD + 0.15), lg - 0.08, 0.35, MAD_V, m=M, quebra=(0.2, 1.8), pregos=True)
        y += lg
    # quilha, roda de proa e cadaste
    b = p["Casco"]
    tq = [0.80 + 0.2 * i / 8 for i in range(9)]
    varrer(b, [nau.pt(t, 0) - Z * 0.6 for t in tq], (2.4, 2.4), tom(LAVADA, 0.6), m=M)
    pr = nau.pt(1.0, 0)
    HP = H * 1.18 + 9 - pr.z
    curva = [pr + Vector((8.5 * math.sin(f * 1.35), 0, HP * f ** 0.9 - 0.5)) for f in [i / 14 for i in range(15)]]
    varrer(b, curva, [(2.3, 3.4 - 0.07 * i) for i in range(15)], cor_costela, up=Vector((0, 1, 0)), m=M, jit=0.05)
    for i in range(3, 13, 2):
        for s in (-1, 1):
            prego(b, curva[i] + Vector((0, s * 1.72 - s * 0.03 * i, 0)), (0, s, 0), 0.26, FERRUGEM, M)
    # caneluras e voluta no topo da roda de proa
    vol = [curva[-1] + Vector((1.6 - 1.6 * math.cos(a) * (1 - a / 9), 0, 1.6 * math.sin(a) * (1 - a / 9) + 0.4)) for a in [i * 0.55 for i in range(9)]]
    varrer(b, vol, [(1.9 - 0.14 * i, 1.6 - 0.13 * i) for i in range(9)], tom(LAVADA, 1.0), up=Vector((0, 1, 0)), m=M)
    baleia(p["Carranca"], M @ T(curva[9] + Vector((10.2, 0, 1.6))) @ R(-16, "Y") @ E(1.22))
    for k in range(3):  # suportes de ferro da carranca
        for s in (-1, 1):
            barra(p["Carranca"], curva[6 + k] + Vector((0.8, s * 1.0, 0)), curva[9] + Vector((4.0 + k * 2, s * 1.7, 0.2)), 0.35, 0.35, FERRUGEM, m=M)
    # popa: cadaste, painel de janelas vazias e a placa com o nome pendurada por um prego
    xp = nau.pt(0, 0).x
    varrer(b, [(xp - 0.4, 0, 1), (xp - 1.2, 0, 11), (xp - 1.8, 0, 20)], [(2.2, 2.6), (2.0, 2.2), (1.9, 2.0)], cor_costela, up=Vector((-1, 0, 0)), m=M)
    pop = p["Popa"]
    for z, w in ((12.5, nau.meia(0, 12.5)), (20.4, nau.meia(0, 20.4)), (28.5, nau.meia(0, 28.5))):
        xx = xp - 1.6 - (z - 20) * 0.11
        varrer(pop, [(xx + 0.8, -w, z), (xx, 0, z + 0.5), (xx + 0.8, w, z)], (1.2, 1.5), tom(LAVADA, 0.8), m=M, up=Z)
    # grinalda entalhada por cima das janelas: metade caiu
    gr = [(xp - 3.0, -11.5 + 23 * i / 16, 29.2 + 5.6 * math.sin(i / 16 * math.pi) ** 1.4) for i in range(12)]
    varrer(pop, gr, (1.1, 1.3), tom(LAVADA, 0.95), m=M, up=Vector((-1, 0, 0)), jit=0.04)
    lascas(pop, gr[-1], Vector(gr[-1]) - Vector(gr[-2]), 1.1, 1.3, tom(LAVADA, 1.1), up=Vector((-1, 0, 0)), m=M, comp=2.6)
    for i in range(1, 11):
        a, c_ = Vector(gr[i]), Vector((gr[i][0] + 0.3, gr[i][1], 29.0))
        if a.z - c_.z > 1.0:
            tabua(pop, c_, a, 1.28, 0.35, rng.choice([AZUL_VELHO, tom(LAVADA, 0.8), tom(AZUL_VELHO, 0.85)]), up=Vector((-1, 0, 0)), m=M)
    for i in range(7):  # estrela-guia em latão no meio da grinalda
        a = i / 7 * math.tau
        torno(pop, [(0.28, 0), (0.02, 1.35)], 4, LATAO, M @ T((xp - 3.35, -1.2, 32.0)) @ R(math.degrees(a), "X"))
    bola(pop, (xp - 3.4, -1.2, 32.0), 0.6, LATAO, M)
    for k in range(5):
        y = (k - 2) * 4.6
        varrer(pop, [(xp - 1.7, y, 20.8), (xp - 2.6, y * 0.97, 28.9)], (1.0, 1.0), tom(LAVADA, 0.86), up=Vector((-1, 0, 0)), m=M)
        if k < 4:  # arco de cada janela e cacos do caixilho
            yc = y + 2.3
            pts = [(xp - 2.35, yc + 1.95 * math.cos(a), 26.2 + 1.7 * math.sin(a)) for a in [i / 7 * math.pi for i in range(8)]]
            varrer(pop, pts, (0.7, 0.55), LATAO if k == 1 else tom(LAVADA, 0.95), up=Vector((-1, 0, 0)), m=M)
            if k != 2:
                barra(pop, (xp - 1.95, yc, 21.2), (xp - 2.4, yc, 25.0 + rng.uniform(-1.6, 2.6)), 0.25, 0.25, tom(LAVADA, 0.9), up=Vector((1, 0, 0)), m=M, perfil=QUAD)
                barra(pop, (xp - 2.2, yc - 1.8, 23.6), (xp - 2.2, yc + rng.uniform(-0.6, 1.8), 23.6), 0.25, 0.25, tom(LAVADA, 0.9), m=M, perfil=QUAD)
    for z in range(13):  # tábuas do espelho de popa abaixo das janelas
        zz = 7.6 + z * 1.02
        w = nau.meia(0, zz) - 0.3
        a, c_ = -w, w
        if z in (3, 4, 5, 6):
            tabua(pop, (xp - 0.9 - zz * 0.055, -w, zz), (xp - 0.9 - zz * 0.055, -2.8 + rng.uniform(-1, 1), zz), 0.98, 0.45, tom(LAVADA, rng.uniform(0.6, 0.8)), up=Vector((-1, 0, 0)), m=M, quebra=(0, 1.8), pregos=True)
            tabua(pop, (xp - 0.9 - zz * 0.055, 4.2 + rng.uniform(-1, 1), zz), (xp - 0.9 - zz * 0.055, w, zz), 0.98, 0.45, tom(LAVADA, rng.uniform(0.6, 0.8)), up=Vector((-1, 0, 0)), m=M, quebra=(1.8, 0), pregos=True)
        else:
            tabua(pop, (xp - 0.9 - zz * 0.055, a, zz), (xp - 0.9 - zz * 0.055, c_, zz), 0.98, 0.45, tom(LAVADA, rng.uniform(0.6, 0.8)), up=Vector((-1, 0, 0)), m=M, pregos=True)
    placa = M @ parede((xp - 4.0, 1.0, 17.6), (-1, 0, 0.05), giro=-11)
    tabua(pop, (-8.2, 0, 0), (8.2, 0, 0), 3.0, 0.45, AZUL_VELHO, m=placa, quebra=(0.5, 0.9), tiras=4)
    for y in (-1.6, 1.6):
        barra(pop, (-7.9, y, 0.1), (7.9, y, 0.1), 0.3, 0.6, LATAO, m=placa, perfil=QUAD)
    letreiro(pop, "BALEIA-MÃE", 1.75, (0.93, 0.80, 0.46), placa @ T((0, 0, 0.24)), esp=0.14)
    prego(pop, (-7.2, 0.9, 0.24), (0, 0, 1), 0.34, FERRO, placa)
    corda(pop, placa @ Vector((-7.0, 1.4, 0.3)), M @ Vector((xp - 3.0, 8.0, 28.4)), queda=0.3, r=0.13)
    # cracas e algas onde a maré chega
    for i, t in enumerate(ts):
        for s in (-1, 1):
            for a in (0.82, 0.92, 1.0):
                q = nau.pt(t, s * a) + nau.normal(t, s * a) * 0.2
                if 0.3 < (M @ q).z < 4.5 and rng.random() < 0.75:
                    cracas(p["Aderecos"], q, nau.normal(t, s * a), rng.randint(3, 5), 0.7, M)
            if rng.random() < 0.7:
                q = nau.pt(t, s * 1.1) + nau.normal(t, s * 1.1) * 0.3
                for _ in range(2):
                    alga(p["Aderecos"], M @ (q + Vector((rng.uniform(-0.8, 0.8), 0, 0))), nau.normal(t, s * 1.1), rng.uniform(2, 4), 0.5)

    # ------------------------------------------------------------ acampamento dos náufragos
    b = p["Acampamento"]
    P = Vector((1, 0, 0))

    def costela(i, s, th, dentro=2.2):
        return M @ (nau.pt(ts[i], s * th) - nau.normal(ts[i], s * th) * dentro)
    # lona grande (vela remendada) amarrada em quatro costelas
    A, B_, C_, D_ = costela(6, 1, 1.36), costela(9, 1, 1.34), costela(9, -1, 1.28), costela(6, -1, 1.36)
    q0 = [Vector((-9, 9, 9.6)), Vector((9.5, 9, 9.0)), Vector((9.5, -8.5, 7.8)), Vector((-9, -8.5, 8.8))]
    for a, c_ in ((A, q0[0]), (B_, q0[1]), (C_, q0[2]), (D_, q0[3])):
        corda(b, a, c_, queda=0.25, r=0.13)
        amarra(b, a, Vector((0.2, 0.3, 1)), 0.9, 3)
    remendo = {(2, 3): PANO_VERM, (6, 1): PANO_AZUL, (7, 5): tom(PANO, 0.7), (4, 6): AZUL_VELHO}

    def lona(u, v):
        x, y = u, v
        q = q0[0].lerp(q0[1], x).lerp(q0[3].lerp(q0[2], x), y)
        return q - Z * (2.0 * math.sin(x * math.pi) * math.sin(y * math.pi)) + Z * (2.6 * math.exp(-((x - 0.5) / 0.05) ** 2 * 0.2) * math.sin(y * math.pi) * 0.9) + Z * 0.15 * math.sin(x * 19 + y * 7)
    superficie(b, lona, 10, 8, lambda u, v: remendo.get((int(u * 10), int(v * 8)), tom(PANO, 0.92 + 0.1 * math.sin(u * 30))), esp=0.12,
               furo=lambda i, j: (i, j) in ((3, 1), (8, 6), (8, 7)))
    cilindro(b, (0.2, 0, 0), (0.2, 0, 9.9), 0.32, 0.26, MAD_V, 7)  # pau de centro
    amarra(b, (0.2, 0, 9.3), Z, 0.3, 3)
    # fogueira, tripé com caldeirão, peixe no espeto
    fg = Vector((8.0, -11.5, chao(8, -11.5)))
    fogueira(b, brilho, fg, luzes)
    for k in range(3):
        a = k / 3 * math.tau + 0.4
        cilindro(b, fg + Vector((math.cos(a) * 2.5, math.sin(a) * 2.5, 0)), fg + Z * 5.4 - Vector((math.cos(a), math.sin(a), 0)) * 0.25, 0.14, 0.11, MAD_V, 6)
    amarra(b, fg + Z * 5.1, Z, 0.24, 3)
    corrente(b, [fg + Z * 5.0, fg + Z * 3.4], 0.2, FERRO)
    torno(b, [(0.3, 0), (0.85, 0.25), (1.05, 0.8), (0.9, 1.35), (1.02, 1.45), (0.86, 1.45), (0.8, 1.2)], 12, FERRO, T(fg + Z * 2.0))
    torno(b, [(0.82, 1.18), (0.01, 1.2)], 10, (0.52, 0.32, 0.18), T(fg + Z * 2.0))
    aro(b, 0.8, 0.06, FERRO, T(fg + Z * 3.3) @ R(90, "X"), n1=10)
    # bancos: tronco, caixote e uma cadeira de bordo sem um pé
    for (dx, dy, g) in ((-4.6, 1.2, 80), (0.5, -4.6, 5)):
        q = fg + Vector((dx, dy, 0))
        d = Vector((math.cos(math.radians(g)), math.sin(math.radians(g)), 0)) * 2.4
        varrer(b, [q - d + Z * 0.6, q + Z * 0.65, q + d + Z * 0.6], [(1.4, 1.3), (1.5, 1.4), (1.3, 1.25)], lambda i, k, r_: tom(LAVADA, rng.uniform(0.65, 0.85)), perfil=redondo(8), jit=0.05)
    caixote(b, T(fg + Vector((4.6, 1.0, 1.1))) @ R(24, "Z"), 2.2, faixa=PANO_VERM)
    # mesa de tábua do costado com mapa, faca, caneca e vela
    mt = T((-3.2, 2.6, 0)) @ R(12, "Z")
    for k in range(3):
        tabua(b, (-2.6, -1.0 + k * 1.0, 2.9), (2.6, -1.0 + k * 1.0, 2.9), 0.96, 0.25, rng.choice([AZUL_VELHO, tom(LAVADA, 0.8), MAD_V]), m=mt, quebra=(0.5, 0.6), pregos=True)
    for sx in (-1.8, 1.8):
        barril(b, mt @ T((sx, 0, 0)), cor=MAD_V, esc=0.76)
    superficie(b, lambda u, v: Vector((-1.3 + u * 2.4, -0.9 + v * 1.7, 3.06 + 0.12 * (abs(u - 0.5) * 2) ** 3)), 4, 2, PAPEL, esp=0.03, m=mt @ R(-8, "Z"))
    for k in range(5):
        cubo(b, (-0.8 + k * 0.34, -0.3 + 0.35 * math.sin(k), 3.12), (0.2, 0.06, 0.03), PANO_VERM, mt, giro=30)
    letreiro(b, "X", 0.35, PANO_VERM, mt @ T((0.85, 0.35, 3.12)), esp=0.03)
    torno(b, [(0.24, 0), (0.26, 0.55), (0.2, 0.55), (0.2, 0.1)], 8, ZINCO, mt @ T((1.7, -0.6, 3.03)))
    aro(b, 0.17, 0.04, ZINCO, mt @ T((1.98, -0.6, 3.3)) @ R(90, "X"), n1=8)
    torno(b, [(0.36, 0), (0.36, 0.06), (0.16, 0.08), (0.15, 0.7), (0.03, 0.74)], 8, OSSO, mt @ T((-1.9, 0.5, 3.03)))
    bola(brilho, mt @ Vector((-1.9, 0.5, 3.92)), 0.12, (1.0, 0.75, 0.3), lados=5, achata=1.6)
    luzes.append(mt @ Vector((-1.9, 0.5, 4.6)))
    # duas redes de dormir penduradas nas costelas, uma com manta
    for i, s, cor in ((5, 1, PANO_AZUL), (7, 1, PANO)):
        a, c_ = costela(i, s, 1.02, 2.6), costela(i + 1, s, 1.02, 2.6)
        a, c_ = a + Z * 1.2, c_ + Z * 1.2
        lado = Vector((0, 1, 0))
        for e, f in ((a, 0.14), (c_, 0.86)):
            for w in (-1.2, 0, 1.2):
                corda_pts(b, [e, a.lerp(c_, f) - Z * 1.1 + lado * w], 0.06)
        superficie(b, lambda u, v, a=a, c_=c_: a.lerp(c_, 0.14 + 0.72 * u) - Z * (1.1 + 1.3 * math.sin(u * math.pi)) + lado * ((v - 0.5) * 2.6) + Z * 0.8 * (abs(v - 0.5) * 2) ** 2,
                   8, 4, lambda u, v, cor=cor: tom(cor, 1.1 if int(v * 4) % 2 else 0.85), esp=0.1)
    # colchões, trouxa, livros
    for x, y, g, cor in ((-10.5, 6.0, 8, PANO_VERM), (-11, 0.5, -6, tom(PANO, 0.8))):
        mm = T((x, y, chao(x, y))) @ R(g, "Z")
        superficie(b, lambda u, v: Vector((-2.8 + u * 5.6, -1.2 + v * 2.4, 0.42 + 0.1 * math.sin(u * 17) * math.sin(v * 3))), 8, 3, lambda u, v, cor=cor: tom(cor, 0.85 + 0.25 * (int(u * 8) % 2)), esp=0.5, m=mm)
        varrer(b, [(-2.4, -0.9, 0.85), (-2.4, 0, 0.95), (-2.4, 0.9, 0.85)], [(0.7, 0.4), (0.95, 0.6), (0.7, 0.4)], PANO, m=mm, perfil=redondo(7))
    # baú desenterrado pela metade, monte de areia, pá cravada
    bz = Vector((-15.5, -8.5, 0))
    bau(b, T((bz.x, bz.y, chao(bz.x, bz.y) - 0.55)) @ R(150, "Z") @ R(12, "Y"), aberto=80, esc=1.15)
    for k in range(9):
        a = k / 9 * math.tau
        q = bz + Vector((math.cos(a) * 3.2, math.sin(a) * 2.6, 0))
        rochedo(b, no_chao(q.x, q.y, -0.2), (1.5, 1.2, 0.75), tom(AREIA, 0.94), sub=1, planos=3)
    pm = T((bz.x + 3.8, bz.y - 1.2, chao(bz.x + 3.8, bz.y - 1.2) - 0.4)) @ R(16, "Y") @ R(20, "Z")
    cilindro(b, (0, 0, 1.2), (0, 0, 5.4), 0.13, 0.12, MAD_CL, 6, pm)
    barra(b, (0, -0.55, 5.45), (0, 0.55, 5.45), 0.22, 0.22, MAD_CL, m=pm)
    superficie(b, lambda u, v: Vector((0.18 * math.sin(u * 3.14), (u - 0.5) * 1.3 * (1 - 0.35 * max(0, 0.5 - v)), v * 1.6)), 4, 2, FERRO, esp=0.08, m=pm)
    # barris de água com torneira, caixotes, garrafas, rolo de corda
    for x, y, e in ((11.5, 7.5, 1.0), (13.6, 5.4, 0.85), (12.6, 9.6, 0.8)):
        barril(b, T(no_chao(x, y)), cor=rng.choice([MAD_CL, MAD_V]), esc=e, cheio=(0.30, 0.44, 0.50) if e == 1.0 else None)
    caixote(b, T(no_chao(15.5, 9.4, 1.2)) @ R(18, "Z"), 2.5, texto="ÓLEO")
    caixote(b, T(no_chao(15.2, 9.0, 3.45)) @ R(-9, "Z"), 2.0)
    for k in range(5):
        q = no_chao(-5.6 + k * 0.7, 5.6 + 0.5 * math.sin(k * 2))
        torno(b, [(0.26, 0), (0.28, 0.75), (0.1, 1.05), (0.1, 1.4), (0.13, 1.42)], 7, rng.choice([(0.28, 0.46, 0.34), (0.46, 0.34, 0.20), (0.36, 0.50, 0.54)]), T(q))
    rolo(b, no_chao(6.5, 5.5), 1.0, 4)
    # varal de roupa entre duas costelas do outro lado
    a, c_ = costela(8, -1, 1.12), costela(10, -1, 1.12)
    corda(b, a, c_, queda=0.7, r=0.08, n=8)
    for k, (cor, w, h) in enumerate(((PANO_VERM, 1.8, 2.4), (PANO, 1.4, 2.0), (AZUL_VELHO, 2.2, 1.7), (tom(PANO, 0.75), 1.2, 2.6))):
        f = 0.2 + k * 0.19
        q = a.lerp(c_, f) - Z * math.sin(f * math.pi) * 0.7
        d = (c_ - a).normalized()
        superficie(b, lambda u, v, q=q, w=w, h=h: q + d * (u - 0.5) * w - Z * v * h + Vector((0, 0.3 * math.sin(v * 3 + u * 2 + k), 0)), 3, 4, cor, esp=0.08,
                   furo=lambda i, j, k=k: k in (1, 3) and j == 3 and i == k % 3)
    # os dias riscados na costela do meio: 47, e a frase
    i, s = 7, -1
    for g in range(9):
        cx, cz = (g % 3 - 1) * 0.62, 4.1 + (g // 3) * 1.05
        for lado_ in (1,):
            q = M @ Vector(((ts[i] - 0.5) * L - 0.55, 0, 0))
            y = None
            for a in [0.6 + j * 0.01 for j in range(140)]:
                r_ = M @ (nau.pt(ts[i], s * a))
                if r_.z >= cz:
                    y = a
                    break
            n_ = -(M.to_3x3() @ nau.normal(ts[i], s * y)).normalized()
            q = M @ (nau.pt(ts[i], s * y) - nau.normal(ts[i], s * y) * 2.02 + Vector((-0.55 + cx * 0.72, 0, 0)))
            mm = parede(q, n_)
            for k in range(4):
                cubo(b, (-0.15 + k * 0.1, 0, 0), (0.045, 0.62, 0.05), (0.14, 0.10, 0.08), mm, giro=rng.uniform(-6, 6))
            if g < 8:
                cubo(b, (0, 0, 0.01), (0.05, 0.62, 0.05), (0.14, 0.10, 0.08), mm, giro=-58)
    # móbile de ossos e conchas e o lampião pendurados na lona e no vau
    lampiao(b, brilho, (0.9, 0.2, 5.4), luzes=luzes)
    corda_pts(b, [Vector((0.9, 0.2, 7.7)), Vector((0.7, 0.1, 9.2))], 0.06)
    q = M @ Vector(((ts[6] - 0.5) * L, 6.0, ZD - 1.7))
    aro(b, 1.0, 0.1, MAD_V, T(q - Z * 2.4), n1=10)
    for k in range(6):
        a = k / 6 * math.tau
        r_ = q - Z * 2.4 + Vector((math.cos(a), math.sin(a), 0))
        corda_pts(b, [q, r_], 0.04)
        c1 = rng.uniform(1.0, 2.8)
        corda_pts(b, [r_, r_ - Z * c1], 0.035)
        if k % 2:
            varrer(b, [r_ - Z * c1, r_ - Z * (c1 + 0.9)], (0.16, 0.12), OSSO, up=Vector((1, 0, 0)))
        else:
            concha(b, r_ - Z * (c1 + 0.3), 0.3, a * 57)
    # escada de corda até o convés da popa e o que há lá em cima
    sub = p["Conves"]
    xe = (ts[3] - 0.5) * L + 1.6
    e0, e1 = M @ Vector((xe, -4.6, ZD + 0.3)), M @ Vector((xe, -2.2, ZD + 0.3))
    p0, p1 = no_chao((M @ Vector((xe + 2.4, 0, 0))).x, -4.9), no_chao((M @ Vector((xe + 2.4, 0, 0))).x, -2.1)
    corda(sub, e0, p0, queda=-0.1, r=0.12)
    corda(sub, e1, p1, queda=-0.1, r=0.12)
    for k in range(1, 12):
        f = k / 12
        barra(sub, e0.lerp(p0, f) - Vector((0, 0.25, 0)), e1.lerp(p1, f) + Vector((0, 0.25, 0)), 0.32, 0.18, tom(LAVADA, 0.9))
    zz = ZD + 0.35
    xd = (ts[1] - 0.5) * L
    barril(sub, M @ T((xd - 3, -8, zz)), cor=MAD_V, esc=0.9)
    caixote(sub, M @ T((xd + 1, -9.2, zz + 1.1)) @ R(10, "Z"), 2.2)
    lampiao(sub, brilho, M @ Vector((xd + 1, -9.2, zz + 2.2)), luzes=luzes, esc=0.9)
    luzes[-1] = luzes[-1] + Vector((0.4, 1.6, 2.6))
    superficie(sub, lambda u, v: Vector((xd - 4 + u * 5.6, 7.5 + v * 2.6, zz + 0.3 + 0.08 * math.sin(u * 17))), 7, 3, lambda u, v: tom(PANO_VERM, 0.8 + 0.3 * (int(u * 7) % 2)), esp=0.5, m=M)
    mm = M @ T((xd + 6.5, 0.5, zz))  # luneta no tripé
    for k in range(3):
        a = k / 3 * math.tau
        barra(sub, (math.cos(a) * 1.1, math.sin(a) * 1.1, 0), (0, 0, 3.6), 0.16, 0.16, MAD, up=Vector((1, 0.1, 0)), m=mm, perfil=QUAD)
    torno(sub, [(0.2, -1.6), (0.24, -1.5), (0.24, 0), (0.32, 0.05), (0.32, 1.4), (0.4, 1.5), (0.4, 1.75)], 9, LATAO, mm @ T((0, 0, 3.8)) @ R(-84, "Y") @ R(180, "X"))
    # corrente da âncora, com a âncora cravada na beira d'água
    b = p["Ancora"]
    ca = M @ (curva[6] + Vector((1.6, -1.2, 0)))
    am = T((ANC.x, ANC.y, chao(ANC.x, ANC.y) - 1.6)) @ R(28, "Z") @ R(30, "Y") @ R(14, "X")
    fim = am @ Vector((0, 0, 11.9 * 1.15))
    pts = []
    for i in range(25):
        f = i / 24
        q = ca.lerp(fim, f) - Z * math.sin(f * math.pi) * 9
        pts.append(Vector((q.x, q.y, max(q.z, chao(q.x, q.y) + 0.12))))
    corrente(b, pts, 0.85)
    ancora(b, am, 1.15)
    for k in range(6):
        a = k / 6 * math.tau
        rochedo(b, no_chao(ANC.x + math.cos(a) * 3, ANC.y + math.sin(a) * 3, -0.5), (2.2, 1.8, 0.9), tom(AREIA, 0.92), sub=1, planos=3)

    # ------------------------------------------------------------ o mastro cravado
    b, v_ = p["Mastro"], p["Velame"]
    HM = 104.0
    MB = T((MASTRO.x, MASTRO.y, -6)) @ R(-11, "Y") @ R(7, "X")

    def rm(z):
        return 3.1 - 1.5 * z / HM
    pr = [(rm(z), z) for z in [HM * i / 26 for i in range(27)]]
    ton = [rng.uniform(0.82, 1.1) for _ in range(12)]
    torno(b, pr, 12, lambda i, k, q: tom(MAD if q.z > 12 else mix(MAD, LAVADA, 0.4), ton[k] * rng.uniform(0.95, 1.05)), MB)
    for z in (12, 24, 37, 50, 63, 88):  # cintas de ferro com parafuso
        r = rm(z)
        torno(b, [(r - 0.05, -0.55), (r + 0.2, -0.55), (r + 0.2, 0.55), (r - 0.05, 0.55)], 12, FERRUGEM, MB @ T((0, 0, z)))
        for k in range(4):
            a = k / 4 * math.tau + 0.13
            prego(b, (math.cos(a) * (r + 0.18), math.sin(a) * (r + 0.18), z), (math.cos(a), math.sin(a), 0), 0.24, FERRO, MB)
    for z in (17.5, 30.5, 43.5, 57):  # voltas de corda
        amarra(b, (0, 0, z), Z, rm(z), 6, m=MB, e=0.36)
    # rachadura e lascas no pé
    for k in range(7):
        a = k / 7 * math.tau + rng.uniform(-0.2, 0.2)
        d = Vector((math.cos(a), math.sin(a), 0))
        q = MB @ (d * rm(6) + Z * rng.uniform(5, 7))
        varrer(b, [q, q + (MB.to_3x3() @ (d * 1.2 + Z * 2.4)), q + (MB.to_3x3() @ (d * 3.0 + Z * 3.6))], [(1.2, 0.5), (0.8, 0.35), (0.08, 0.06)], tom(MAD_CL, 1.05), up=d, jit=0.05)
    # os nomes de quem sobreviveu e foi embora
    nomes = ["DORA", "TONHO", "IRMÃOS PAZ", "BENTO", "ZÉ DO ALTO", "LUA", "MARÉ", "VÓ CIÇA", "NENO", "RUI 41 DIAS", "CAPITÃ INÊS"]
    for k, nome in enumerate(nomes):
        a = math.radians(213 + (-36 if k % 2 else 36) + rng.uniform(-6, 6) + (20 if k // 2 % 2 else -8))
        z = 9.6 + (k // 2) * 1.32 + (k % 2) * 0.35
        d = Vector((math.cos(a), math.sin(a), 0))
        mm = MB @ parede(d * (rm(z) + 0.3) + Z * z, d, giro=rng.uniform(-6, 6))
        w = 0.42 * len(nome) + 0.7
        w = min(w, 3.7)
        cp = [tom(OSSO, 0.95), MAD_CL, AZUL_VELHO, tom(LAVADA, 1.1), PANO_VERM][k % 5]
        tabua(b, (-w / 2, 0, 0), (w / 2, 0, 0), 1.05, 0.16, cp, m=mm, quebra=(0.12, 0.15), tiras=2)
        letreiro(b, nome, min(0.62, (w - 0.4) / len(nome) / 0.72), OSSO if k % 5 in (2, 4) else (0.10, 0.07, 0.06), mm @ T((0, 0, 0.09)), esp=0.05)
        prego(b, (-w / 2 + 0.16, 0.3, 0.08), (0, 0, 1), 0.08, m=mm)
        prego(b, (w / 2 - 0.16, 0.3, 0.08), (0, 0, 1), 0.08, m=mm)
    # cesto da gávea em tábuas, com mísulas, corrimão, luneta e balde
    zc = 76.0
    r0, R1 = rm(zc), 6.4
    for k in range(24):
        a0, a1 = k / 24 * math.tau + 0.01, (k + 1) / 24 * math.tau - 0.01
        if k in (18, 19):
            continue  # vão de subida
        re = R1 * rng.uniform(0.97, 1.02)
        vs = [(r * math.cos(a), r * math.sin(a), z) for z in (0, 0.4) for r, a in ((r0, a0), (re, a0), (re, a1), (r0, a1))]
        adicionar(b, vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], rng.choice([MAD_CL, tom(MAD_CL, 0.85), tom(LAVADA, 0.9)]), MB @ T((0, 0, zc)), var=0.05)
    for k in range(8):
        a = k / 8 * math.tau + 0.2
        d = Vector((math.cos(a), math.sin(a), 0))
        varrer(b, [d * (rm(zc - 5) + 0.1) + Z * (zc - 5), d * (r0 + 1.4) + Z * (zc - 2.6), d * (R1 - 0.6) + Z * (zc - 0.2)], [(0.7, 1.1), (0.7, 1.0), (0.6, 0.6)], MAD_ESC, up=d, m=MB)
        p0 = d * (R1 - 0.35) + Z * zc
        torno(b, [(0.2, 0.4), (0.26, 1.0), (0.14, 1.5), (0.26, 2.2), (0.16, 2.8), (0.22, 3.5)], 6, MAD, MB @ T(p0))
    aro(b, R1 - 0.35, 0.24, MAD_ESC, MB @ T((0, 0, zc + 3.6)), n1=24, n2=5)
    aro(b, R1 - 0.05, 0.2, FERRO, MB @ T((0, 0, zc + 0.2)), n1=24)
    barril(b, MB @ T((3.6, 1.6, zc + 0.4)), cor=MAD_V, esc=0.62)
    lampiao(b, brilho, MB @ Vector((-3.8, 2.2, zc + 0.4)), luzes=luzes)
    luzes[-1] = MB @ Vector((-3.0, 1.4, zc + 3.4))
    rolo(b, (3.2, -2.8, zc + 0.4), 0.8, 3, m=MB)
    # verga com amarração, moitões e a vela grande rasgada
    zv = 62.0
    varrer(b, [(2.6, y, zv + 0.02 * y) for y in (-25, -12, 0, 12, 25)], [(0.8, 0.8), (1.3, 1.3), (1.7, 1.7), (1.3, 1.3), (0.8, 0.8)], MAD_ESC, perfil=redondo(8), m=MB)
    for y in (-1.2, 1.2):
        amarra(b, (1.4, y, zv), Vector((1, 0, 0.0)), 1.1, 3, m=MB)
    for y in (-22, -11, 11, 22):
        polia(b, (2.6, y, zv - 1.2), MB)
        corda(b, MB @ Vector((2.6, y, zv + 0.4)), MB @ Vector((0, y * 0.05, zv + 13.0 + abs(y) * 0.2)), queda=0.6, r=0.11)
    nu, nv = 26, 18
    comp = [20 + 9 * math.sin(i * 0.9) + 6 * math.sin(i * 2.3 + 1) - 13 * math.exp(-((i - 9.5) / 1.6) ** 2) + rng.uniform(-2, 2) for i in range(nu)]
    buracos = {(4, 7), (4, 8), (5, 8), (5, 9), (6, 8), (14, 4), (15, 4), (15, 5), (16, 5), (21, 9), (21, 10), (22, 10), (22, 11), (12, 10), (2, 12), (18, 12)}
    superficie(v_, lambda u, v: Vector((3.3 + 5.2 * math.sin(v * 2.2) * (0.6 + 0.4 * math.sin(u * math.pi)) + 0.5 * math.sin(u * 22 + v * 6), (u - 0.5) * 43 * (1 + 0.05 * v), zv - 0.6 - v * 33)),
               nu, nv, lambda u, v: tom(gs.VELA, (0.86 if int(u * nu) % 5 == 0 else 0.98) - 0.12 * v), esp=0.12,
               furo=lambda i, j: (j + 0.5) / nv * 33 > comp[i] or (i, j) in buracos, m=MB)
    for k in range(13):  # ilhoses amarrando a vela na verga
        amarra(v_, (2.7, -20.5 + k * 3.4, zv - 0.1), Vector((0, 1, 0)), 0.72, 2, m=MB, e=0.18)
    for k in range(6):  # cabos soltos ao vento
        y = rng.uniform(-20, 20)
        q = MB @ Vector((3.0, y, zv - 1))
        corda_pts(v_, [q, q + Vector((2, 0.5, -6)), q + Vector((5, 1.2, -13)), q + Vector((9, 1.0, -18))], 0.1)
    # enxárcias dos dois lados com enfrechates (dá para subir)
    for s in (-1, 1):
        pe = [MB @ Vector((x, s * 15, 0)) for x in (-4.2, 0, 4.2)]
        pe = [Vector((q.x, q.y, chao(q.x, q.y) + 0.4)) for q in pe]
        tp = [MB @ Vector((x * 0.42, s * (r0 + 0.5), zc - 0.8)) for x in (-4.2, 0, 4.2)]
        for a, c_ in zip(pe, tp):
            corda(v_, a, c_, queda=0.5, r=0.16, n=10)
            polia(v_, a + (c_ - a).normalized() * 1.6, giro=90)
            cubo(v_, a, (0.5, 0.5, 2.4), MAD_V)
        for k in range(2, 38):
            f = k / 38
            pts = [a.lerp(c_, f) - Z * math.sin(f * math.pi) * 0.5 for a, c_ in zip(pe, tp)]
            if s > 0 and k in (11, 12, 23):
                pts = pts[:2]
            corda_pts(v_, pts, 0.075, lados=3)
    # estais cravados na areia e bandeira dos Caídos rasgada
    for ang in (150, 60, -40):
        q = MASTRO + Vector((math.cos(math.radians(ang)) * 34, math.sin(math.radians(ang)) * 30, 0))
        q = no_chao(q.x, q.y, 0.5)
        corda(v_, q, MB @ Vector((0, 0, 86)), queda=1.4, r=0.13, n=10)
        cubo(v_, q, (0.6, 0.6, 2.6), MAD_V)
    torno(b, [(1.6, 0), (1.9, 0.3), (1.9, 0.7), (1.2, 1.0), (0.5, 1.3)], 10, LATAO, MB @ T((0, 0, HM)))
    cilindro(b, MB @ Vector((0, 0, HM + 1)), MB @ Vector((0, 0, HM + 11)), 0.24, 0.16, MAD_ESC, 6)
    superficie(v_, lambda u, v: MB @ Vector((0.3 + u * 11, 0.7 * math.sin(u * 7 + v), HM + 10.6 - v * 5.4 - 0.7 * u)), 9, 5,
               lambda u, v: OSSO if (abs(u - 0.32) < 0.13 and abs(v - 0.5) < 0.24) else tom(AZUL_VELHO, 0.8 if int(v * 5) % 2 else 0.92), esp=0.12,
               furo=lambda i, j: i >= 9 - (j * 7 % 4) or (i, j) == (5, 1))

    # ------------------------------------------------------------ a praia em volta
    b = p["Praia"]
    for x, y, h_, inc, g in ((-78, 48, 27, 8, 0.6), (-86, 38, 21, 7, 2.6), (-70, 58, 18, 5, 1.6), (34, 60, 23, 7, 1.2)):
        palmeira(b, no_chao(x, y, -0.4), h_, inc, g)
    for k in range(46):
        x, y = rng.uniform(-70, 60), rng.uniform(22, 50) * (1 if rng.random() < 0.7 else -0.85)
        if chao(x, y) > 0.6:
            capim(b, no_chao(x, y, -0.1), rng.uniform(1.6, 3.0), 7)
    ang = 0.0
    while ang < math.tau:  # linha da maré: algas, conchas, estrelas, madeira
        ang += rng.uniform(0.03, 0.09)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        r = 60
        while r < 150 and chao(d.x * r, d.y * r) > MAR + 0.7:
            r += 1.0
        q = d * (r - rng.uniform(0, 3))
        q = no_chao(q.x, q.y, 0.05)
        tp = rng.random()
        if tp < 0.4:
            alga(b, q + Z * 0.05, Vector((-d.y, d.x, 0)), rng.uniform(2, 4), 0.6, cai=0)
        elif tp < 0.6:
            concha(b, q + Z * 0.1, rng.uniform(0.3, 0.5), rng.uniform(0, 360))
        elif tp < 0.75:
            estrela(b, q, rng.uniform(0.5, 0.8), giro=rng.uniform(0, 6))
        elif tp < 0.85:
            tabua(b, q, q + Vector((rng.uniform(-6, 6), rng.uniform(-6, 6), 0.15)), rng.uniform(0.9, 1.3), 0.3, tom(LAVADA, rng.uniform(0.7, 1.0)), quebra=(1.0, 1.2))
    for k in range(9):  # tábuas do navio meio enterradas
        x, y = rng.uniform(-60, 50), rng.choice((-1, 1)) * rng.uniform(30, 46)
        q = no_chao(x, y, -0.6)
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.1, 0.35))).normalized() * rng.uniform(6, 12)
        tabua(b, q, q + d, 1.3, 0.4, tom(LAVADA, rng.uniform(0.7, 0.95)), quebra=(0.5, 1.8), pregos=True)
    for k in range(6):
        rochedo(b, no_chao(rng.uniform(-95, 95), rng.choice((-1, 1)) * rng.uniform(58, 72), -0.8), (rng.uniform(3, 6), rng.uniform(3, 5), rng.uniform(2, 4)), ROCHA_ESC, mare=MAR)
    for x, y, g in ((22, -30, 40), (-30, -34, 200), (70, -8, 110), (12, -22, 300)):
        caranguejo(b, no_chao(x, y, 0.0), g, rng.uniform(1.0, 1.5))
    # pegadas da beira d'água até o acampamento
    for k in range(46):
        f = k / 46
        x, y = 30 - 22 * f + 3 * math.sin(f * 7), -66 + 48 * f
        s = 1 if k % 2 else -1
        torno(b, [(0.34, 0), (0.01, 0.02)], 6, tom(AREIA, 0.62), T(no_chao(x + s * 0.55, y, 0.07)) @ R(24, "Z") @ E(0.7, 1.5, 1), var=0.02)
    # gaivotas pousadas nas costelas e voando
    for i, s, g in ((3, 1, 30), (5, -1, 200), (9, -1, 120), (11, 1, 300)):
        q = M @ nau.pt(ts[i], s * topo[i, s])
        gaivota(b, q + Vector((0, 0, 0.5)), g)
    for q, g in ((Vector((20, -20, 62)), 40), (Vector((-24, 16, 44)), 70), (Vector((36, 4, 82)), 10)):
        gaivota(b, q, g, voando=True)
    mar(p, MAR)
    cesto = MB @ Vector((-4.6, -1.4, zc + 7.6))
    return dict(titulo="Costelas do Gigante", historia=HIST,
                medidas="112 x 44 studs, costelas até 28 de altura; mastro de 98 studs com cesto a 70",
                porta="aberto: entra-se entre as costelas; escada de corda até o convés da popa e enxárcias até o cesto da gávea",
                interior="acampamento (lona, redes, fogueira, mesa com mapa, baú desenterrado, dias riscados) e o dormitório no convés da popa",
                cam=dict(frente=((-112, -112, 50), (6, 2, 27)), tras=((128, 104, 46), (6, 4, 26)), detalhe=((25, -4, 8.6), (-6, -1.2, 3.9)),
                         popa=((-106, -46, 20), (-52, 2, 17)), proa=((92, -52, 24), (50, 2, 20)), nomes=(tuple(MB @ Vector((-13.5, -9, 17.5))), tuple(MB @ Vector((0, 0, 12.6)))),
                         dentro=(tuple(cesto), (-30, -6, 4))),
                lentes=dict(frente=30, tras=26, detalhe=22, dentro=20, popa=30, proa=32, nomes=34),
                nomes_vistas=dict(detalhe="o acampamento entre as costelas", popa="a popa e a placa com o nome", proa="a carranca e a âncora",
                                  nomes="os nomes de quem sobreviveu", dentro="do cesto da gávea"),
                corte=None, chao=None, boneco=tuple(no_chao(14, -17)))
