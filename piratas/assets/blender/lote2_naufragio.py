"""Marco do lote 2: o naufrágio da Rainha das Marés, partido em dois."""
from lote2_base import *

HIST = ("A Rainha das Marés era um galeão mercante que tentou passar pelo Pé da Cascata sem pagar o pedágio do Cobrador. Fugiu de "
        "noite, bateu nos rochedos e partiu em dois. A proa ficou presa nas pedras e a popa afundou até a metade. O mastro grande "
        "caiu por cima das duas e virou ponte. Na cabine do capitão, torta, o recibo do pedágio continua pregado na parede: NÃO "
        "PAGO. As caixas de chá e a louça ainda boiam na enseada, e alguém deixou um bote amarrado na popa, com o lampião aceso.")
VERDE = (0.20, 0.36, 0.33)
OCRE = (0.80, 0.60, 0.26)
LOUCA = (0.90, 0.92, 0.94)
L, W, H = 84.0, 25.0, 17.5
MARE = 0.0


def rainha(bm, m):
    """Carranca: rainha coroada com tridente; o vestido escorre pela roda de proa. +X é a frente."""
    PELE, CAB = (0.86, 0.70, 0.54), (0.50, 0.26, 0.14)
    ts = [(-4.6, 0, -8.5), (-3.2, 0, -5.6), (-1.6, 0, -3.0), (-0.5, 0, -1.2), (0, 0, 0)]
    varrer(bm, ts, [(1.4, 1.2), (3.4, 2.4), (3.6, 2.6), (2.4, 2.0), (1.5, 1.2)], lambda i, k, p: tom(VERDE, 1.15 if k % 2 else 0.8), perfil=redondo(12), up=Vector((1, 0, 0.4)), m=m)
    for k in range(5):  # pregas do vestido em latão
        y = (k - 2) * 0.62
        varrer(bm, [(-3.0 + abs(y) * -0.35, y * 1.2, -7.2), (-1.6 - abs(y) * 0.4, y * 1.35, -4.6), (-0.1 - abs(y) * 0.4, y * 1.1, -2.2), (0.75 - abs(y) * 0.5, y * 0.55, -0.6)], (0.2, 0.2), LATAO, up=Vector((1, 0, 0)), m=m, perfil=QUAD)
    varrer(bm, [(0, 0, -0.2), (0.25, 0, 0.9), (0.3, 0, 1.9), (0.2, 0, 2.7), (0.25, 0, 3.1)], [(1.5, 1.1), (1.25, 0.95), (1.9, 1.25), (2.1, 1.0), (0.7, 0.6)],
           lambda i, k, p: VERDE if i < 2 else PELE, perfil=redondo(10), up=Vector((1, 0, 0)), m=m)
    aro(bm, 0.72, 0.13, LATAO, m @ T((0.12, 0, 0.0)), n1=12)
    varrer(bm, [(0.25, 0, 3.0), (0.35, 0, 3.5), (0.5, 0, 4.2), (0.42, 0, 4.9)], [(0.55, 0.55), (0.9, 0.95), (1.05, 1.15), (0.6, 0.7)], PELE, perfil=redondo(10), up=Vector((1, 0, 0)), m=m)
    varrer(bm, [(1.0, 0, 4.25), (1.22, 0, 4.02)], [(0.12, 0.2), (0.2, 0.1)], PELE, m=m, perfil=QUAD)
    for s in (-1, 1):
        cubo(bm, (0.98, s * 0.24, 4.38), (0.08, 0.2, 0.09), (0.1, 0.09, 0.12), m)
        varrer(bm, [(0.1, s * 0.5, 4.9), (-0.25, s * 0.85, 3.8), (-0.5, s * 1.15, 2.4), (-0.9, s * 1.3, 0.8), (-1.5, s * 1.1, -0.6)], [(0.6, 0.8), (0.75, 0.95), (0.75, 0.9), (0.6, 0.7), (0.15, 0.2)],
               lambda i, k, p: tom(CAB, 1.15 if k % 2 else 0.8), perfil=redondo(7), up=Vector((1, 0, 0)), m=m)
    varrer(bm, [(-0.1, 0, 5.1), (-0.5, 0, 4.4), (-0.7, 0, 3.0), (-1.0, 0, 1.0)], [(1.0, 0.7), (1.4, 0.8), (1.5, 0.7), (0.9, 0.4)], CAB, perfil=redondo(8), up=Vector((1, 0, 0)), m=m)
    torno(bm, [(0.72, 0), (0.78, 0.1), (0.74, 0.42), (0.68, 0.42)], 14, LATAO, m @ T((0.2, 0, 4.85)) @ R(8, "Y"))
    for k in range(7):
        a = k / 7 * math.tau
        torno(bm, [(0.17, 0), (0.02, 0.75 if k % 2 == 0 else 0.5)], 4, LATAO, m @ T((0.24 + math.cos(a) * 0.68, math.sin(a) * 0.68, 5.2)))
        bola(bm, (0.26 + math.cos(a) * 0.68, math.sin(a) * 0.68, 5.95 if k % 2 == 0 else 5.72), 0.12, (0.62, 0.20, 0.22), m, lados=5)
    # braços: um segura o tridente à frente, o outro sobre o peito
    varrer(bm, [(0.2, -0.95, 2.6), (1.0, -1.35, 1.7), (2.0, -1.1, 2.1)], [(0.5, 0.5), (0.45, 0.45), (0.34, 0.34)], PELE, perfil=redondo(6), m=m)
    varrer(bm, [(0.2, 0.95, 2.6), (0.7, 1.3, 1.5), (1.05, 0.5, 1.75)], [(0.5, 0.5), (0.45, 0.45), (0.34, 0.34)], PELE, perfil=redondo(6), m=m)
    cilindro(bm, (1.7, -1.1, -1.6), (2.7, -1.1, 6.6), 0.12, 0.12, LATAO, 6, m)
    tm = m @ T((2.7, -1.1, 6.6)) @ R(7, "Y")
    barra(bm, (0, -0.75, 0), (0, 0.75, 0), 0.2, 0.2, LATAO, m=tm)
    for y in (-0.75, 0, 0.75):
        torno(bm, [(0.1, 0), (0.1, 1.1), (0.24, 1.1), (0.01, 1.8)], 5, LATAO, tm @ T((0, y, 0)))


def cor_casco(M, base, k):
    """Tinta do costado: preto alcatroado embaixo, verde no meio, ocre em cima; limo abaixo da linha d'água."""
    def f(i, kk, q):
        z = (M @ q).z
        c = tom(base, rng.uniform(0.9, 1.08))
        if z < MARE + 0.4:
            return mix(tom(c, 0.55), ALGA, 0.55)
        if z < MARE + 1.6:
            return mix(ALGA, tom(c, 0.75), suave(0.4, 1.6, z - MARE))
        return c
    return f


def metade(ex, de, inte, nau, M, ta, tb, q, K=13, roda=None):
    """Metade do casco. q = +1 se a quebra está em tb (popa), -1 se em ta (proa)."""
    th0 = 0.05
    dth = (nau.th - th0) / K
    PORTAS = [t for t in (0.17, 0.27, 0.37, 0.60, 0.70, 0.80) if ta + 0.03 < t < tb - 0.03]
    KP = 8  # fiada das portinholas
    quebra = {}
    for s in (-1, 1):
        for k in range(K):
            quebra[s, k] = rng.uniform(-0.055, 0.045) - (0.03 if k > 9 else 0)
    for s in (-1, 1):
        for k in range(K):
            a = th0 + (k + 0.5) * dth
            t0, t1 = (ta, tb + quebra[s, k]) if q > 0 else (ta - quebra[s, k], tb)
            base = MAD_ESC if k < 5 else (tom(MAD, 1.0) if k < 8 else (VERDE if k in (8,) else (OCRE if k == 10 else tom(MAD, 1.1))))
            grossa = k in (7, 9)
            if grossa:
                base = tom(MAD_ESC, 1.1)
            cortes = [t0]
            if k == KP:
                for tp in PORTAS:
                    if t0 + 0.02 < tp < t1 - 0.02:
                        cortes += [tp - 0.0145, tp + 0.0145]
            cortes.append(t1)
            for c0, c1 in zip(cortes[::2], cortes[1::2]):
                juntas = [c0] + ([c0 + (c1 - c0) * rng.uniform(0.35, 0.65)] if c1 - c0 > 0.2 else []) + [c1]
                for j0, j1 in zip(juntas, juntas[1:]):
                    n = max(1, int((j1 - j0) / 0.032))
                    tt = [j0 + 0.0012 + (j1 - j0 - 0.0024) * i / n for i in range(n + 1)]
                    larg = [(nau.pt(t, s * (a + dth / 2)) - nau.pt(t, s * (a - dth / 2))).length * 0.97 for t in tt]
                    esp = 0.95 if grossa else 0.55
                    pts = [nau.pt(t, s * a) + nau.normal(t, s * a) * esp / 2 for t in tt]
                    ups = [nau.normal(t, s * a) for t in tt]
                    if roda and abs(j1 - tb) < 1e-6:  # a tábua morre na roda de proa
                        z_ = pts[-1].z
                        pts.append(Vector((roda(z_), s * 0.62, z_)))
                        ups.append(ups[-1])
                        larg.append(larg[-1] * 0.96)
                    varrer(ex, pts, [(max(w, 0.12), esp) for w in larg], cor_casco(M, tom(base, rng.uniform(0.88, 1.08)), k), up=ups, m=M, perfil=QUAD, var=0.08)
                    fim = (q > 0 and abs(j1 - t1) < 1e-6) or (q < 0 and abs(j0 - t0) < 1e-6)
                    if fim:
                        e = -1 if q > 0 else 0
                        d = pts[-1] - pts[-2] if q > 0 else pts[0] - pts[1]
                        lascas(ex, pts[e], d, larg[e], esp, tom(MAD_CL, rng.uniform(0.85, 1.1)), up=ups[e], m=M, comp=2.8, nx=3, nz=1)
                    if k > 3:
                        for t in (tt[0] + 0.006, tt[-1] - 0.006):
                            if (M @ nau.pt(t, s * a)).z > 0.6:
                                prego(ex, nau.pt(t, s * a) + nau.normal(t, s * a) * esp, nau.normal(t, s * a), 0.12, m=M)
        # portinholas: moldura, tampa erguida com dobradiça e corda, canhão saindo
        a = th0 + (KP + 0.5) * dth
        for tp in PORTAS:
            if abs(tp - (tb if q > 0 else ta)) < 0.07:
                continue
            p_, n_ = nau.pt(tp, s * a), nau.normal(tp, s * a)
            mm = M @ parede(p_ + n_ * 0.6, n_)
            for y in (-1.15, 1.15):
                barra(ex, (-1.35, y, 0), (1.35, y, 0), 0.3, 0.4, LATAO if (tp * 10) % 2 < 1 else PANO_VERM, m=mm, perfil=QUAD)
                barra(ex, (y * 1.1, -1.2, 0), (y * 1.1, 1.2, 0), 0.4, 0.3, PANO_VERM, m=mm, up=Vector((1, 0, 0)), perfil=QUAD)
            tm = mm @ T((0, 1.35, 0.15)) @ R(rng.choice([-68, -60, -20]), "X")
            for k in range(3):
                tabua(ex, (-1.2, -0.4 - k * 0.76, 0.1), (1.2, -0.4 - k * 0.76, 0.1), 0.74, 0.22, tom(VERDE, rng.uniform(0.9, 1.1)), m=tm, tiras=2)
            for x in (-0.7, 0.7):
                cubo(ex, (x, -1.1, 0.24), (0.2, 2.1, 0.08), FERRO, tm)
            torno(ex, [(0.62, -1.6), (0.56, 1.3), (0.7, 1.35), (0.7, 1.7), (0.4, 1.72), (0.34, 1.2)], 10, (0.25, 0.26, 0.28), mm @ T((0, -0.1, 0)) @ R(-4, "X"))
        # alcatrate (borda) e cabeços
        tt = [ta + (tb - ta) * i / 18 for i in range(19)]
        fimt = (tb - 0.05) if q > 0 else (ta + 0.05)
        tt = [t for t in tt if (t <= fimt if q > 0 else t >= fimt)]
        pts = [nau.pt(t, s * nau.th) + Vector((0, -s * 0.05, 0.25)) for t in tt]
        if roda:
            pts.append(Vector((roda(pts[-1].z), s * 0.7, pts[-1].z)))
        varrer(ex, pts, (1.35, 0.8 if roda else 0.5), lambda i, k, p_: tom(MAD_ESC, rng.uniform(0.95, 1.15)), m=M)
    # cavernas por dentro (aparecem no rombo) e as duas pontas soltas
    t = ta + 0.03
    while t < tb - 0.005:
        perto = abs(t - (tb if q > 0 else ta)) < 0.22
        if perto:
            for s in (-1, 1):
                aa = [0.0 + nau.th * 0.98 * i / 12 for i in range(13)]
                varrer(inte, [nau.pt(t, s * a) - nau.normal(t, s * a) * 0.55 for a in aa], (0.8, 1.0), lambda i, k, p_: tom(MAD_ESC, rng.uniform(1.0, 1.3)), up=[nau.normal(t, s * max(a, 0.03)) for a in aa], m=M)
        t += 0.032
    te = tb if q > 0 else ta
    for dt_, fim in ((0.015, 1.5), (0.05, 1.15), (0.085, 0.8)):
        for s in (-1, 1):
            f = fim + rng.uniform(-0.25, 0.3)
            aa = [f * i / 9 for i in range(10)]
            tt_ = te + q * dt_
            pts = [nau.pt(tt_, s * a) - nau.normal(tt_, s * a) * 0.4 for a in aa]
            varrer(ex, pts, (0.85, 1.05), cor_casco(M, tom(MAD_ESC, 1.3), 0), up=[nau.normal(tt_, s * max(a, 0.03)) for a in aa], m=M, jit=0.04)
            lascas(ex, pts[-1], pts[-1] - pts[-2], 0.85, 1.05, MAD_CL, up=nau.normal(tt_, s * f), m=M, comp=1.8)
    # quilha partida
    tt = [ta + (tb - ta) * i / 12 for i in range(13)]
    if q > 0:
        tt.append(tb + 0.1)
    else:
        tt.insert(0, ta - 0.1)
    varrer(ex, [nau.pt(t, 0) - Z * 0.5 for t in tt], (1.5, 1.7), cor_casco(M, MAD_ESC, 0), m=M)
    e = nau.pt(tt[-1 if q > 0 else 0], 0) - Z * 0.5
    lascas(ex, e, Vector((q, 0, 0)), 1.5, 1.7, MAD_CL, m=M, comp=3.2)
    # conveses: o de cima e o de carga, com a ponta das tábuas quebrada na altura do rombo
    for zd, alvo, cor, dy in ((nau.H - 3.2, de, MAD_CL, 1.0), (nau.H * 0.40, inte, tom(MAD_CL, 0.78), 1.1)):
        sobe = lambda t: zd + (nau.borda(t) - nau.H) * (1.0 if zd > 8 else 0.5)
        ymax = nau.W / 2
        y = -ymax
        while y < ymax:
            lg = rng.uniform(1.0, 1.35)
            yc = y + lg / 2
            ts_ = [ta + (tb - ta) * i / 60 for i in range(61)]
            ok = [t for t in ts_ if nau.meia(t, sobe(t)) - 0.55 > abs(yc) + lg / 2 - 0.2]
            if len(ok) > 3:
                t0, t1 = ok[0], ok[-1]
                recuo = rng.uniform(-0.01, 0.075) + 0.03 * math.sin(yc)
                if q > 0:
                    t1 = min(t1, tb - recuo)
                else:
                    t0 = max(t0, ta + recuo)
                if t1 - t0 > 0.03:
                    n = max(1, int((t1 - t0) / 0.09))
                    pts = [Vector(((t - 0.5) * nau.L, yc, sobe(t))) for t in [t0 + (t1 - t0) * i / n for i in range(n + 1)]]
                    c = tom(cor, rng.uniform(0.82, 1.06))
                    varrer(alvo, pts, (lg - 0.09, 0.35), c, m=M, perfil=QUAD, var=0.05)
                    lascas(alvo, pts[-1] if q > 0 else pts[0], Vector((q, 0, 0)), lg - 0.09, 0.35, tom(MAD_CL, 1.12), m=M, comp=1.8, nz=1)
                    if zd > 8:
                        for t in (0.15, 0.5, 0.85):
                            x = pts[0].x + (pts[-1].x - pts[0].x) * t
                            for o in (-0.3, 0.3):
                                prego(alvo, (x, yc + o, sobe(x / nau.L + 0.5) + 0.17), Z, 0.08, m=M)
            y += lg
        t = ta + 0.03 if q > 0 else ta + 0.012
        while t < tb - 0.01:  # vaus
            w = nau.meia(t, sobe(t)) - 0.4
            if w > 1:
                barra(alvo, ((t - 0.5) * nau.L, -w, sobe(t) - 0.6), ((t - 0.5) * nau.L, w, sobe(t) - 0.6), 0.7, 0.8, tom(MAD_ESC, 1.2), m=M, perfil=QUAD)
            t += 0.055


def guarda(b, m, pts, alt=2.6, passo=1.3, cor=MAD_ESC):
    """Balaustrada torneada entre pontos."""
    for a, c in zip(pts, pts[1:]):
        a, c = Vector(a), Vector(c)
        n = max(1, int((c - a).length / passo))
        for i in range(n + 1):
            q = a.lerp(c, i / n)
            torno(b, [(0.17, 0), (0.12, 0.3), (0.22, alt * 0.45), (0.11, alt * 0.8), (0.16, alt)], 6, tom(OCRE, 0.85), m @ T(q))
        barra(b, a + Z * alt, c + Z * alt, 0.5, 0.35, cor, m=m)
        barra(b, a + Z * 0.05, c + Z * 0.05, 0.45, 0.25, cor, m=m)
        for q in (a, c):
            barra(b, q, q + Z * (alt + 0.5), 0.5, 0.5, cor, up=Vector((1, 0, 0)), m=m)
            bola(b, q + Z * (alt + 0.75), 0.32, LATAO, m, lados=7)


def naufragio(p, brilho, luzes):
    nau = Nau(L, W, H, th=1.92, sobe_proa=0.16, sobe_popa=0.18, popa=0.70)
    MP = T((22, 7, 3.0)) @ R(13, "Z") @ R(-15, "Y") @ R(10, "X")   # proa em cima das pedras
    MS = T((-18, -7, -8.0)) @ R(-9, "Z") @ R(8, "Y") @ R(-11, "X")  # popa afundada
    # ============================================================ PROA
    b = p["ProaConves"]
    zc = lambda t: H - 3.2 + (nau.borda(t) - H)
    X = lambda t: (t - 0.5) * L
    # roda de proa, talhamar com volutas e a rainha
    pr = nau.pt(0.985, 0)
    HT = nau.borda(1.0) + 5.0
    cur = [Vector((pr.x + 0.4 + 6.4 * math.sin(f * 1.35), 0, pr.z - 0.8 + (HT - pr.z) * f ** 0.92)) for f in [i / 11 for i in range(12)]]
    q_ = p["Proa"]

    def roda(z):
        for c0, c1 in zip(cur, cur[1:]):
            if z <= c1.z:
                return c0.x + (c1.x - c0.x) * max(0.0, (z - c0.z) / (c1.z - c0.z)) - 0.5
        return cur[-1].x - 0.5
    metade(q_, b, p["Porao"], nau, MP, 0.52, 0.985, -1, roda=roda)
    varrer(q_, cur, [(1.5, 2.6 - 0.06 * i) for i in range(12)], cor_casco(MP, tom(MAD_ESC, 1.2), 0), up=Vector((0, 1, 0)), m=MP)
    orn = p["Ornamentos"]
    rainha(orn, MP @ T(cur[6] + Vector((3.7, 0, 0.6))) @ R(20, "Y"))
    for s in (-1, 1):  # curvas do beque ligando o casco à carranca; a do meio termina em voluta de latão
        for dz in (0, 2.4, 4.6):
            q0 = nau.pt(0.90 - dz * 0.004, s * nau.ang(0.90, H * 0.55 + dz)) + Vector((0, s * 0.6, 0))
            q1 = cur[6] + Vector((1.5 + dz * 0.42, s * 0.95, -6.6 + dz * 1.05))
            pts = [q0.lerp(q1, f) + Vector((0, s * 1.0 * math.sin(f * math.pi), -1.2 * math.sin(f * math.pi))) for f in [i / 7 for i in range(8)]]
            if dz == 2.4:
                c_ = q1 + Z * 1.2
                for i in range(1, 11):
                    a, r_ = -math.pi / 2 + i * 0.55, 1.2 - i * 0.09
                    pts.append(c_ + Vector((r_ * math.cos(a), 0, r_ * math.sin(a))))
            varrer(orn, pts, [(0.5, 0.7 - (0.03 * max(0, i - 7))) for i in range(len(pts))], LATAO if dz == 2.4 else tom(MAD_ESC, 1.2), up=Vector((0, s, 0)) if dz == 2.4 else Z, m=MP)
    # gurupés quebrado, com trinca de corda, rede e a vela de estai rasgada
    g0, g1 = Vector((X(0.86), 0, H + 1.6)), Vector((X(1.0) + 15, 0, H + 13.5))
    cilindro(b, g0, g1, 1.0, 0.72, tom(MAD, 1.1), 10, MP)
    gd = (g1 - g0).normalized()
    lascas(b, g1, gd, 1.2, 1.2, MAD_CL, m=MP, comp=3.6, nx=3, nz=3)
    for f in (0.42, 0.5, 0.72):
        amarra(b, g0.lerp(g1, f), gd, 0.92, 4, m=MP)
    vl = p["Velame"]
    for s in (-1, 1):
        a_, c_ = g0.lerp(g1, 0.9), nau.pt(0.93, s * nau.th) + Z * 0.6
        corda(vl, MP @ a_, MP @ c_, queda=1.0, r=0.12)
        for k in range(1, 7):
            f = k / 7
            corda(vl, MP @ g0.lerp(g1, 0.4 + 0.5 * f), MP @ (cur[-1].lerp(c_, 1 - f) + Z * 0.4), queda=0.5, r=0.06, n=4)
    t0_, t1_ = MP @ g0.lerp(g1, 0.95), MP @ Vector((X(0.72), 0, H + 19))
    superficie(vl, lambda u, v: t0_.lerp(t1_, u) + (MP.to_3x3() @ Vector((-2.2 - 5 * (1 - u), 0, -9.5 * (1 - u * 0.55)))) * v + Vector((0, 1.6 * math.sin(v * 2.6) * math.sin(u * 3) + 0.3 * math.sin(u * 20), 0)), 14, 9,
               lambda u, v: tom(gs.VELA, 0.98 - 0.12 * v - (0.1 if int(u * 14) % 4 == 0 else 0)), esp=0.1, furo=rasgado(14, 9, 5, 0.75))
    # castelo de proa: antepara com porta e janelas, convés em cima, sino, guarda
    xa, xb = X(0.74), X(0.955)
    za = zc(0.74)
    zt = za + 7.4
    w0 = nau.meia(0.74, H) - 0.5
    y = -w0
    while y < w0 - 0.2:
        lg = min(rng.uniform(1.1, 1.4), w0 - y)
        yc = y + lg / 2
        z0_ = za + 6.9 if abs(yc) < 2.3 else za
        if not (4.2 < abs(yc) < 6.6):
            tabua(b, (xa, yc, z0_), (xa, yc, zt), lg - 0.06, 0.45, tom(VERDE, rng.uniform(0.85, 1.1)), up=Vector((-1, 0, 0)), m=MP, pregos=True)
        else:
            tabua(b, (xa, yc, za), (xa, yc, za + 3), lg - 0.06, 0.45, tom(VERDE, 0.95), up=Vector((-1, 0, 0)), m=MP)
            tabua(b, (xa, yc, za + 5.4), (xa, yc, zt), lg - 0.06, 0.45, tom(VERDE, 1.05), up=Vector((-1, 0, 0)), m=MP)
        y += lg
    for s in (-1, 1):
        barra(b, (xa - 0.3, s * 2.4, za), (xa - 0.3, s * 2.4, za + 7.0), 0.6, 0.5, OCRE, up=Vector((-1, 0, 0)), m=MP)
        barra(b, (xa - 0.3, s * 5.4 - 1.3, za + 4.2), (xa - 0.3, s * 5.4 + 1.3, za + 4.2), 0.2, 0.2, OCRE, m=MP, perfil=QUAD)
        barra(b, (xa - 0.3, s * 5.4, za + 3), (xa - 0.3, s * 5.4, za + 5.4), 0.2, 0.2, OCRE, up=Vector((-1, 0, 0)), m=MP, perfil=QUAD)
    barra(b, (xa - 0.3, -2.8, za + 7.1), (xa - 0.3, 2.8, za + 7.1), 0.6, 0.6, OCRE, m=MP)
    dob = MP @ T((xa - 0.4, 2.1, za + 0.2)) @ R(64, "Z")  # porta pendurada por uma dobradiça
    for k in range(3):
        tabua(b, (0, -0.7 - k * 1.38, 0), (0, -0.7 - k * 1.38, 6.6), 1.34, 0.25, tom(OCRE, rng.uniform(0.75, 0.9)), up=Vector((-1, 0, 0)), m=dob @ R(5, "X"))
    for z in (1.2, 5.4):
        cubo(b, (-0.2, -2.0, z), (0.12, 3.9, 0.4), FERRO, dob @ R(5, "X"))
    n = 9
    y = -w0
    while y < w0:
        lg = 1.25
        yc = y + lg / 2
        ok = [t for t in [0.735 + 0.225 * i / 40 for i in range(41)] if nau.meia(t, min(nau.borda(t), H + 1.0)) - 0.2 > abs(yc) + 0.4]
        if len(ok) > 2:
            tabua(b, (X(ok[0]) - 0.6, yc, zt + 0.2), (X(ok[-1]), yc, zt + 0.2 + (ok[-1] - 0.74) * 6), lg - 0.08, 0.35, tom(MAD_CL, rng.uniform(0.85, 1.05)), m=MP, pregos=True)
        y += lg
    for s in (-1, 1):  # costado do castelo: fecha o vão entre a borda e o convés de cima, até a roda de proa
        tt = [0.735 + 0.25 * i / 9 for i in range(10)]
        zd_ = lambda t: zt + 0.15 + (t - 0.74) * 6
        for k in range(4):
            f = (k + 0.5) / 4
            pts = [Vector((X(t), s * (nau.meia(t, nau.borda(t)) + 0.1), nau.borda(t) + 0.4 + (zd_(t) - nau.borda(t) - 0.4) * f)) for t in tt]
            pts.append(Vector((roda(pts[-1].z), s * 0.6, pts[-1].z)))
            larg = [(zd_(min(t, 0.985)) - nau.borda(min(t, 0.985)) - 0.4) / 4 * 0.97 for t in tt + [0.985]]
            varrer(b, pts, [(w, 0.5) for w in larg], tom(VERDE if k < 3 else OCRE, rng.uniform(0.88, 1.08)), up=[nau.normal(t, s * 1.5) for t in tt + [0.985]], m=MP, perfil=QUAD, var=0.06)
        pts = [Vector((X(t), s * (nau.meia(t, nau.borda(t)) + 0.05), zd_(t) + 0.4)) for t in tt]
        pts.append(Vector((roda(pts[-1].z), s * 0.6, pts[-1].z)))
        varrer(b, pts, (1.2, 0.5), lambda i, k, p_: tom(MAD_ESC, rng.uniform(0.95, 1.15)), m=MP)
    gp = [(X(t), s_ * (nau.meia(t, H) - 1.0), zt + 0.4 + (t - 0.74) * 6) for s_, t in ((-1, 0.92), (-1, 0.83), (-1, 0.74))]
    guarda(b, MP, gp)
    guarda(b, MP, [gp[-1], (gp[-1][0], -2.4, gp[-1][2])])
    guarda(b, MP, [(gp[-1][0], 2.4, gp[-1][2]), (gp[-1][0], -gp[-1][1], gp[-1][2]), (gp[-2][0], -gp[-2][1], gp[-2][2])])
    for k in range(6):  # escada para o castelo de proa
        barra(b, (xa - 1.0 - k * 0.85, 7.6, zt - 0.3 - k * 1.22), (xa - 1.0 - k * 0.85, 10.0, zt - 0.3 - k * 1.22), 0.95, 0.25, MAD_CL, m=MP, perfil=QUAD)
    for y in (7.5, 10.1):
        barra(b, (xa - 0.4, y, zt), (xa - 5.6, y, za), 0.3, 0.8, MAD_ESC, m=MP)
    # sino do navio no arco
    sm = MP @ T((xa + 1.2, 0, zt + 0.4))
    for s in (-1, 1):
        barra(b, (0, s * 1.3, 0), (0, s * 1.3, 3.6), 0.4, 0.4, MAD_ESC, up=Vector((1, 0, 0)), m=sm)
    varrer(b, [(0, 1.5 * math.cos(a), 3.6 + 1.0 * math.sin(a)) for a in [i / 6 * math.pi for i in range(7)]], (0.5, 0.45), OCRE, up=Vector((1, 0, 0)), m=sm)
    torno(b, [(0.05, 0.9), (0.38, 0.82), (0.5, 0.4), (0.62, 0.05), (0.85, -0.25), (0.78, -0.25), (0.5, 0.1)], 12, LATAO, sm @ T((0, 0, 3.3)) @ R(-8, "X"))
    bola(b, (0, 0.1, 2.95), 0.17, FERRO, sm, lados=6)
    corda_pts(b, [Vector((0, 0.1, 2.9)), Vector((0.1, 0.2, 2.0)), Vector((-0.1, 0.1, 1.2))], 0.06, m=sm)
    # cabrestante com barras, rolos, balde, turco e âncora
    cm = MP @ T((X(0.665), 0, zc(0.665) + 0.15))
    torno(b, [(1.7, 0), (1.7, 0.35), (1.1, 0.5), (0.85, 1.6), (1.05, 2.4), (1.5, 2.6), (1.5, 3.3), (0.9, 3.5)], 12, [MAD_ESC, MAD_ESC, MAD, MAD, MAD, MAD_ESC, MAD_ESC], cm)
    for k in range(6):
        a = k / 6 * math.tau
        if k != 2:
            barra(b, (math.cos(a) * 1.3, math.sin(a) * 1.3, 2.95), (math.cos(a) * 4.6, math.sin(a) * 4.6, 2.95), 0.3, 0.3, MAD_CL, m=cm)
        barra(b, (math.cos(a) * 0.9, math.sin(a) * 0.9, 0.5), (math.cos(a) * 1.0, math.sin(a) * 1.0, 2.3), 0.2, 0.5, MAD_ESC, up=Vector((math.cos(a), math.sin(a), 0)), m=cm, perfil=QUAD)
    amarra(b, (0, 0, 1.4), Z, 0.95, 5, m=cm)
    rolo(b, (X(0.62), 6.6, zc(0.62) + 0.15), 1.3, 4, m=MP)
    rolo(b, (X(0.70), -7.8, zc(0.70) + 0.15), 1.0, 3, m=MP)
    an = p["Aderecos"]
    for s in (-1,):
        t = 0.885
        q0 = nau.pt(t, s * nau.th)
        barra(b, q0 + Vector((-1.5, -s * 3, 0.9)), q0 + Vector((0.8, s * 4.2, 1.9)), 0.9, 0.9, MAD_ESC, m=MP)
        pt_ = MP @ (q0 + Vector((0.8, s * 3.8, 1.3)))
        corrente(an, [pt_, pt_ - Z * 4], 0.42, FERRO)
        ancora(an, T(pt_ - Z * 14.8) @ R(70, "Z") @ R(5, "X"), 0.95)
    # canhão que correu até a quebra e ficou pendurado pela corda
    cp = MP @ T((X(0.553), -5.8, zc(0.55) + 0.15)) @ R(166, "Z") @ R(17, "Y")
    canhao(b, cp)
    corda(b, cp @ Vector((-2.4, 0, 1.6)), MP @ Vector((X(0.64), -9.2, H - 1.0)), queda=0.5, r=0.14)
    # toco do traquete com a enxárcia
    fm = MP @ T((X(0.72) - 2.4, 0, zc(0.7)))
    torno(b, [(1.35, 0), (1.45, 0.4), (1.25, 0.8), (1.1, 12), (1.0, 22)], 12, tom(MAD, 1.05), fm)
    lascas(b, (0, 0, 22), Z, 1.8, 1.8, MAD_CL, up=Vector((1, 0, 0)), m=fm, comp=4.5, nx=3, nz=3)
    for z in (5, 13, 19):
        torno(b, [(1.05, -0.3), (1.32, -0.3), (1.3, 0.3), (1.03, 0.3)], 12, FERRO, fm @ T((0, 0, z)))
    for s in (-1, 1):
        pe = [nau.pt(t, s * nau.th) + Vector((0, s * 0.7, 0.3)) for t in (0.655, 0.685, 0.715)]
        tp = [Vector((X(0.72) - 2.4, s * 1.0, zc(0.7) + 19))] * 3
        for a_, c_ in zip(pe, tp):
            torno(b, [(0.4, -0.18), (0.48, 0), (0.4, 0.18)], 8, MAD_ESC, MP @ T(a_ + Z * 0.7) @ R(90, "X"))
            corda(vl, MP @ (a_ + Z * 1.1), MP @ c_, queda=0.3, r=0.11, n=6)
        for k in range(2, 17):
            f = k / 18
            if s < 0 and k in (6, 7, 13):
                continue
            corda_pts(vl, [MP @ (a_ + Z * 1.1).lerp(c_, f) for a_, c_ in zip(pe, tp)], 0.06, lados=3)
    # porão à mostra: caixas de chá, louça, barris, redes de marinheiro
    po = p["Porao"]
    zp = H * 0.40 + 0.2
    for k, (t, y, z) in enumerate(((0.575, -5.6, 0), (0.575, -2.6, 0), (0.60, -4.0, 2.7), (0.615, -5.8, 0), (0.61, -2.8, 0), (0.60, 4.6, 0))):
        caixote(po, MP @ T((X(t), y, zp + 1.4 + z)) @ R(rng.uniform(-14, 14), "Z"), 2.7, texto="CHÁ" if k % 2 == 0 else None, faixa=PANO_VERM if k % 2 == 0 else None, cor_txt=(0.96, 0.90, 0.72))
    for t, y in ((0.565, 2.2), (0.585, 7.2), (0.64, 3.4), (0.64, 6.0)):
        barril(po, MP @ T((X(t), y, zp)), cor=rng.choice([MAD_CL, MAD_V]), esc=0.8)
    for t, y in ((0.60, 1.0), (0.66, -1.6)):
        a_, c_ = Vector((X(t), y, H - 4.4)), Vector((X(t) + 5.4, y + 0.4, H - 4.4))
        superficie(po, lambda u, v: a_.lerp(c_, u) - Z * (0.5 + 1.7 * math.sin(u * math.pi)) + Vector((0, (v - 0.5) * 2.0 * math.sin(max(0.12, u) * math.pi) ** 0.5, 0.5 * (abs(v - 0.5) * 2) ** 2)), 8, 3, tom(PANO, 0.85), m=MP)
    caixote(po, MP @ T((X(0.55), -8.9, zp + 0.9)) @ R(20, "Z") @ R(18, "X"), 2.2, texto="LOUÇA", aberto=True, cor_txt=OSSO)
    for k in range(16):
        torno(po, [(0.2, 0), (0.45, 0.12), (0.5, 0.16)], 8, LOUCA if k % 3 else (0.34, 0.48, 0.66), MP @ T((X(0.545) + rng.uniform(-1.4, 3), -6.6 + rng.uniform(-1.5, 3), zp + 0.05)) @ R(rng.uniform(-25, 25), "X"))
    lampiao(po, brilho, MP @ Vector((X(0.60), 0.0, H - 6.6)), luzes=luzes)

    # ============================================================ POPA
    b = p["PopaConves"]
    metade(p["Popa"], b, p["Porao"], nau, MS, 0.004, 0.46, +1)
    x0 = X(0.0)
    zd = zc(0.12)
    cs = p["Castelo"]
    CX0, CX1, CA = x0 + 0.6, X(0.215), 8.6   # cabine
    CW = nau.meia(0.05, H) - 1.4
    zt = zd + CA
    # espelho de popa embaixo: tábuas horizontais acompanhando a curva do casco
    pop = p["Popa"]
    z = nau.fundo(0) + 0.6
    while z < zd:
        w = nau.meia(0.0, z) + 0.4
        tabua(pop, (x0 - 0.25, -w, z), (x0 - 0.25, w, z), 0.98, 0.5, cor_casco(MS, tom(MAD, rng.uniform(0.85, 1.05)), 0)(0, 0, Vector((x0, 0, z))), up=Vector((-1, 0, 0)), m=MS, pregos=z > 6)
        z += 1.02
    # leme com ferragens
    varrer(pop, [(x0 - 1.0, 0, 1.0), (x0 - 1.0, 0, 9), (x0 - 1.0, 0, H + 0.5)], [(0.8, 1.2), (0.8, 1.2), (0.7, 0.9)], cor_casco(MS, MAD_ESC, 0), up=Vector((-1, 0, 0)), m=MS)
    for k in range(4):
        tabua(pop, (x0 - 1.9 - k * 0.95, 0, 0.9 + k * 0.2), (x0 - 1.9 - k * 0.95, 0, 12.5 - k * 1.6), 0.92, 0.7, cor_casco(MS, MAD, 0)(0, 0, Vector((x0, 0, 8))), up=Vector((0, 1, 0)), m=MS)
    for z in (4, 7.5, 11):
        for s in (-1, 1):
            cubo(pop, (x0 - 2.6, s * 0.42, z), (4.0, 0.12, 0.45), FERRUGEM, MS)
    # galeria: painel ocre com quatro janelas de arco, pilastras, placa do nome, coroa e lampiões
    xe = x0 - 0.5
    WG = nau.meia(0.0, zd) + 0.6
    for z in [zd + 0.5 + k * 1.0 for k in range(12)]:
        w = WG - 0.10 * (z - zd)
        jan = zd + 2.2 < z < zd + 6.2
        seg = [(-w, w)] if not jan else [(-w, -8.05), (-5.55, -4.85), (-2.35, -1.6 + 0.0), (1.6, 2.35), (4.85, 5.55), (8.05, w)]
        if jan:
            seg = [(-w, -7.0), (-4.4, -3.75), (-0.9 - 0.25, 1.15), (3.75, 4.4), (7.0, w)]
        for a_, c_ in seg:
            if c_ - a_ > 0.1:
                tabua(cs, (xe, a_, z), (xe, c_, z), 0.98, 0.45, tom(OCRE if z > zd + 8 or z < zd + 2 else VERDE, rng.uniform(0.82, 1.05)), up=Vector((-1, 0, 0)), m=MS, pregos=not jan)
    for yc in (-5.7, -2.45, 2.45, 5.7):
        j = MS @ parede((xe - 0.1, yc, zd + 4.1), (-1, 0, 0))
        hw, hh = 1.32, 1.5
        # vidro
        vs = [(-hw, -hh - 0.3, 0), (hw, -hh - 0.3, 0), (hw, hh * 0.6, 0)] + [(hw * math.cos(a), hh * 0.6 + 1.1 * math.sin(a), 0) for a in [i / 6 * math.pi for i in range(1, 6)]] + [(-hw, hh * 0.6, 0)]
        apagada = yc == 5.7
        adicionar(cs if apagada else brilho, vs, [tuple(range(len(vs)))], (0.22, 0.30, 0.34) if apagada else VIDRO_ACESO, j, fora=False, topo=0)
        arco_ = [Vector((hw * 1.1 * math.cos(a), hh * 0.6 + 1.25 * math.sin(a), 0.2)) for a in [i / 8 * math.pi for i in range(9)]]
        arco_ = [Vector((hw * 1.1, -hh - 0.3, 0.2))] + arco_ + [Vector((-hw * 1.1, -hh - 0.3, 0.2))]
        varrer(cs, arco_, (0.34, 0.4), LATAO, up=Vector((0, 0, 1)), m=j)
        barra(cs, (-hw * 1.35, -hh - 0.45, 0.3), (hw * 1.35, -hh - 0.45, 0.3), 0.5, 0.7, LATAO, m=j)
        for x in (-0.44, 0.44):
            barra(cs, (x, -hh - 0.3, 0.12), (x, hh * 1.2, 0.12), 0.12, 0.14, OCRE, m=j, perfil=QUAD, up=Vector((0, 0, 1)))
        for y in (-0.9, 0.0, 0.9):
            barra(cs, (-hw, y, 0.12), (hw, y, 0.12), 0.12, 0.14, OCRE, m=j, perfil=QUAD, up=Vector((0, 0, 1)))
    for y in (-8.0, -4.08, 0.0, 4.08, 8.0):  # pilastras com capitel
        varrer(cs, [(xe - 0.5, y, zd + 0.6), (xe - 0.5, y, zd + 1.4), (xe - 0.5, y, zd + 6.6), (xe - 0.5, y, zd + 7.4)], [(0.9, 0.7), (0.6, 0.5), (0.6, 0.5), (1.0, 0.8)], tom(LATAO, 0.95), up=Vector((-1, 0, 0)), m=MS)
    for z, w, h_, c_ in ((zd + 0.4, WG + 0.5, 0.8, MAD_ESC), (zd + 7.8, WG + 0.1, 0.7, MAD_ESC), (zd + 10.7, WG - 0.5, 0.6, LATAO)):
        varrer(cs, [(xe - 0.3, -w, z), (xe - 0.9, -w * 0.5, z), (xe - 1.0, 0, z), (xe - 0.9, w * 0.5, z), (xe - 0.3, w, z)], (1.1, h_), c_, m=MS)
    pl = MS @ parede((xe - 0.75, 0, zd + 9.25), (-1, 0, 0))
    tabua(cs, (-8.0, 0, 0), (8.0, 0, 0), 1.9, 0.35, tom(PANO_VERM, 0.8), m=pl, tiras=3)
    letreiro(cs, "RAINHA DAS MARÉS", 1.15, (0.95, 0.80, 0.40), pl @ T((0, 0, 0.19)), esp=0.14)
    gr = [(xe - 0.6, -WG + 0.9 + (2 * WG - 1.8) * i / 18, zd + 11.0 + 2.6 * math.sin(i / 18 * math.pi) ** 1.5) for i in range(19)]
    varrer(cs, gr, (0.9, 0.9), LATAO, up=Vector((-1, 0, 0)), m=MS)
    for i in range(1, 18):
        if gr[i][2] - (zd + 11) > 0.4:
            tabua(cs, (xe - 0.4, gr[i][1], zd + 10.9), (xe - 0.4, gr[i][1], gr[i][2]), 1.12, 0.35, tom(VERDE, rng.uniform(0.85, 1.05)), up=Vector((-1, 0, 0)), m=MS, tiras=2)
    co = MS @ parede((xe - 0.95, 0, zd + 12.0), (-1, 0, 0))  # coroa entalhada
    varrer(cs, [(-1.5, -0.6, 0), (0, -0.75, 0.1), (1.5, -0.6, 0)], (0.4, 0.5), LATAO, up=Vector((0, 0, 1)), m=co)
    for k in range(5):
        x = (k - 2) * 0.68
        torno(cs, [(0.24, 0), (0.05, 1.35 if k % 2 == 0 else 0.95)], 5, LATAO, co @ T((x, -0.5, 0.05)) @ R(-90, "X") @ R(-(k - 2) * 7, "Y"))
        bola(cs, (x * 1.1, 0.95 if k % 2 == 0 else 0.55, 0.05), 0.2, PANO_VERM, co, lados=6)
    for s in (-1, 1):  # golfinhos em voluta dos lados
        vol = [(xe - 0.7, s * (WG + 0.35 - 0.1 * i + 0.9 * math.sin(i * 0.5)), zd + 1.0 + i * 0.9) for i in range(9)]
        varrer(cs, vol, [(0.4 + 0.5 * math.sin(i / 8 * math.pi), 0.8) for i in range(9)], LATAO, up=Vector((-1, 0, 0)), m=MS)
    for y, ac, inc in ((-6.4, True, 0), (0, True, 4), (6.4, False, -34)):  # os três faróis de popa
        m_ = MS @ T((xe - 1.2, y, zd + (13.9 if y == 0 else 12.0))) @ R(inc, "X")
        varrer(cs, [(0.6, 0, -1.4), (-0.2, 0, -0.9), (-0.3, 0, 0)], (0.3, 0.3), FERRO, up=Vector((0, 1, 0)), m=m_)
        lampiao(cs, brilho, (-0.3, 0, 0), m=m_, esc=1.35, acesa=ac, gancho=False)
        if ac and y != 0:
            luzes.append(m_ @ Vector((-2.4, 0, 0.6)))
    # laterais da cabine em tábuas corridas, com janela
    for s in (-1, 1):
        for k in range(9):
            z = zd + 0.5 + k * 0.98
            seg = [(CX0, CX1)] if not (3 <= k <= 5) else [(CX0, CX0 + 5.2), (CX0 + 8.4, CX1)]
            for a_, c_ in seg:
                tabua(cs, (a_, s * CW, z), (c_, s * CW, z), 0.95, 0.4, tom(VERDE if k > 1 else MAD, rng.uniform(0.82, 1.06)), up=Vector((0, s, 0)), m=MS, pregos=True)
        j = MS @ parede((CX0 + 6.8, s * (CW + 0.1), zd + 4.4), (0, s, 0))
        adicionar(brilho, [(-1.6, -1.45, 0), (1.6, -1.45, 0), (1.6, 1.45, 0), (-1.6, 1.45, 0)], [(0, 1, 2, 3)], VIDRO_ACESO, j, fora=False, topo=0)
        for y in (-1.5, 1.5):
            barra(cs, (-1.8, y, 0.2), (1.8, y, 0.2), 0.3, 0.4, OCRE, m=j, perfil=QUAD, up=Vector((0, 0, 1)))
        for x in (-1.7, 0, 1.7):
            barra(cs, (x, -1.5, 0.2), (x, 1.5, 0.2), 0.3 if x else 0.14, 0.3, OCRE, m=j, perfil=QUAD, up=Vector((0, 0, 1)))
        barra(cs, (-1.6, 0, 0.15), (1.6, 0, 0.15), 0.14, 0.2, OCRE, m=j, perfil=QUAD, up=Vector((0, 0, 1)))
    # frente da cabine: porta dupla (passagem 4,8 x 7,4), uma folha aberta e a outra caída
    y = -CW
    while y < CW - 0.1:
        lg = min(rng.uniform(1.05, 1.35), CW - y)
        yc = y + lg / 2
        if abs(yc) < 2.4 + lg / 2 - 0.1:
            tabua(cs, (CX1, yc, zd + 7.5), (CX1, yc, zt), lg - 0.06, 0.45, VERDE, up=Vector((1, 0, 0)), m=MS)
        else:
            tabua(cs, (CX1, yc, zd), (CX1, yc, zt), lg - 0.06, 0.45, tom(VERDE, rng.uniform(0.82, 1.08)), up=Vector((1, 0, 0)), m=MS, pregos=True)
        y += lg
    for s in (-1, 1):
        varrer(cs, [(CX1 + 0.35, s * 2.65, zd), (CX1 + 0.35, s * 2.65, zd + 7.2)], (0.6, 0.6), OCRE, up=Vector((1, 0, 0)), m=MS)
    varrer(cs, [(CX1 + 0.4, -3.2, zd + 7.4), (CX1 + 0.5, 0, zd + 8.3), (CX1 + 0.4, 3.2, zd + 7.4)], (0.7, 0.6), OCRE, m=MS)
    dob = MS @ T((CX1 + 0.4, 2.4, zd + 0.1)) @ R(112, "Z")
    for k in range(2):
        tabua(cs, (0, -0.6 - k * 1.15, 0), (0, -0.6 - k * 1.15, 7.0), 1.12, 0.25, tom(OCRE, 0.85), up=Vector((-1, 0, 0)), m=dob)
    fol = MS @ T((CX1 + 4.2, -3.2, zd + 0.42)) @ R(24, "Z")
    for k in range(2):
        tabua(cs, (0, -0.6 + k * 1.15, 0), (7.0, -0.6 + k * 1.15, 0.1), 1.12, 0.25, tom(OCRE, 0.8), m=fol)
    # tombadilho: convés da cabine com guarda, roda do leme, bitácula e escada
    y = -CW - 0.5
    while y < CW + 0.5:
        lg = 1.2
        tabua(cs, (CX0 - 0.6, y + lg / 2, zt + 0.25), (CX1 + 1.0, y + lg / 2, zt + 0.25), lg - 0.07, 0.4, tom(MAD_CL, rng.uniform(0.82, 1.05)), m=MS, pregos=True)
        y += lg
    zq = zt + 0.45
    for x in (CX0 + 2, CX0 + 7, CX0 + 12, CX1 - 1):
        barra(cs, (x, -CW + 0.2, zt - 0.3), (x, CW - 0.2, zt - 0.3), 0.6, 0.6, MAD_ESC, m=MS, perfil=QUAD)
    guarda(cs, MS, [(CX0 + 0.4, -CW, zq), (CX0 + 8, -CW, zq), (CX1 + 0.6, -CW, zq), (CX1 + 0.6, 2.8, zq)])
    guarda(cs, MS, [(CX1 + 0.6, CW, zq), (CX0 + 10, CW, zq)])
    lascas(cs, (CX0 + 10, CW, zq + 2.6), Vector((-1, 0.1, -0.2)), 0.5, 0.4, MAD_CL, m=MS, comp=2.0)
    tm = MS @ T((CX0 + 9.6, 0, zq))
    for s in (-1, 1):
        varrer(cs, [(s * 0.7, 0, 0), (s * 0.5, 0, 2.2)], [(1.6, 0.4), (0.9, 0.35)], MAD_ESC, up=Vector((1, 0, 0)), m=tm)
    ro = tm @ T((-0.95, 0, 2.5)) @ R(90, "Y") @ R(20, "Z")
    aro(cs, 1.75, 0.2, MAD, ro, n1=20, n2=5)
    aro(cs, 1.2, 0.1, LATAO, ro, n1=16)
    torno(cs, [(0.42, -0.3), (0.46, 0), (0.42, 1.9)], 8, LATAO, ro)
    for k in range(8):
        a = k / 8 * math.tau
        if k == 3:
            continue  # um raio quebrado
        d = Vector((math.cos(a), math.sin(a), 0))
        torno(cs, [(0.1, 0.3), (0.14, 1.0), (0.1, 1.7), (0.1, 1.95), (0.17, 2.3), (0.1, 2.65)], 6, MAD_CL, ro @ eixo_z(d))
    bt = MS @ T((CX0 + 6.8, 0, zq))
    torno(cs, [(0.7, 0), (0.55, 0.3), (0.5, 2.2), (0.75, 2.5), (0.75, 2.8)], 8, MAD_ESC, bt)
    torno(cs, [(0.7, 2.8), (0.6, 3.2), (0.05, 3.5)], 8, LATAO, bt)
    for k in range(7):  # escada do tombadilho
        barra(cs, (CX1 + 1.2 + k * 0.85, 4.4, zt - 0.7 - k * 1.2), (CX1 + 1.2 + k * 0.85, 7.4, zt - 0.7 - k * 1.2), 1.0, 0.25, MAD_CL, m=MS, perfil=QUAD)
    for y in (4.2, 7.6):
        barra(cs, (CX1 + 0.5, y, zt), (CX1 + 7.0, y, zd), 0.3, 0.9, MAD_ESC, m=MS)
        corda(cs, MS @ Vector((CX1 + 0.6, y, zq + 2.4)), MS @ Vector((CX1 + 7.4, y, zd + 2.8)), queda=0.6)
        barra(cs, (CX1 + 7.4, y, zd), (CX1 + 7.4, y, zd + 3.0), 0.3, 0.3, MAD, up=Vector((1, 0, 0)), m=MS)
    # mezena de pé, com a carangueja e a vela latina rasgada
    mz = MS @ T((CX0 + 13.2, 0, zq))
    HMz = 33.0
    torno(b, [(1.2, 0), (1.3, 0.4), (1.05, 0.8), (0.95, 14), (0.7, HMz)], 12, tom(MAD, 1.0), mz)
    for z in (4, 11, 18, 25):
        torno(b, [(0.95 - z * 0.008, -0.25), (1.2 - z * 0.008, -0.25), (1.2 - z * 0.008, 0.25), (0.95 - z * 0.008, 0.25)], 12, FERRO, mz @ T((0, 0, z)))
    torno(b, [(0.7, 0), (2.4, 0.3), (2.5, 0.6), (0.7, 0.6)], 12, MAD_ESC, mz @ T((0, 0, 24)))
    bola(b, (0, 0, HMz + 0.3), 0.7, LATAO, mz)
    v0, v1 = Vector((7.5, 1.0, 5)), Vector((-13, 1.0, 29))
    varrer(b, [v0, v0.lerp(v1, 0.5), v1], [(0.7, 0.7), (0.95, 0.95), (0.4, 0.4)], MAD_ESC, perfil=redondo(8), m=mz)
    superficie(vl, lambda u, v: mz @ (v0.lerp(v1, 0.06 + 0.88 * u) + Vector((-3.0 * v * (1 - u), 2.6 * math.sin(v * 2.4) * math.sin(u * 3.1) + 0.3 * math.sin(u * 24), -0.5 - v * (3 + 21 * u)))), 18, 13,
               lambda u, v: tom(gs.VELA, 0.97 - 0.14 * v - (0.09 if int(u * 18) % 4 == 0 else 0)), esp=0.1, furo=rasgado(18, 13, 9, 0.7))
    for k in range(9):
        amarra(vl, v0.lerp(v1, 0.08 + k * 0.105), v1 - v0, 0.5, 2, m=mz, e=0.18)
    for s in (-1, 1):
        for t in (0.11, 0.15, 0.19):
            corda(vl, MS @ (nau.pt(t, s * nau.th) + Vector((0, s * 0.6, 1.0))), mz @ Vector((0, s * 0.7, 23.6)), queda=0.3, r=0.1)
        for k in range(1, 15):
            f = k / 16
            corda_pts(vl, [(MS @ (nau.pt(t, s * nau.th) + Vector((0, s * 0.6, 1.0)))).lerp(mz @ Vector((0, s * 0.7, 23.6)), f) for t in (0.11, 0.15, 0.19)], 0.055, lados=3)
    superficie(vl, lambda u, v: mz @ Vector((-0.4 - u * 6.5, 0.6 * math.sin(u * 7), HMz - 0.6 - v * 3.8 - 0.8 * u)), 9, 4, lambda u, v: OCRE if 0.4 < v < 0.6 else PANO_VERM, esp=0.1, furo=lambda i, j: i > 5 + (j * 5 % 4))
    # convés principal da popa: escotilha gradeada, barris, canhão solto, balde, rolos
    zz = zc(0.3) + 0.2
    eg = MS @ T((X(0.335), 0, zz))
    for s in (-1, 1):
        barra(b, (-3.2, s * 2.6, 0.35), (3.2, s * 2.6, 0.35), 0.5, 0.9, MAD_ESC, m=eg)
        barra(b, (s * 3.2, -2.6, 0.35), (s * 3.2, 2.6, 0.35), 0.5, 0.9, MAD_ESC, m=eg)
    cubo(b, (0, 0, 0.1), (6, 5, 0.1), FULIGEM, eg)
    for k in range(7):
        barra(b, (-3, -2.1 + k * 0.7, 0.65), (3, -2.1 + k * 0.7, 0.65), 0.22, 0.25, MAD, m=eg, perfil=QUAD)
        if k < 6:
            barra(b, (-2.5 + k, -2.4, 0.75), (-2.5 + k, 2.4, 0.75), 0.22, 0.2, MAD, m=eg, perfil=QUAD)
    canhao(b, MS @ T((X(0.30), -8.0, zz)) @ R(-94, "Z"))
    for x, y, e in ((X(0.40), -7.4, 0.9), (X(0.415), -5.0, 0.75)):
        barril(b, MS @ T((x, y, zz)), cor=MAD_CL, esc=e)
    barril(b, MS @ T((X(0.40), 3.4, zz + 1.2)) @ R(70, "Z") @ R(90, "Y"), cor=MAD_V, esc=0.8)
    rolo(b, (X(0.26), 8.2, zz), 1.1, 4, m=MS)
    balas(b, MS @ Vector((X(0.36), -10.0, zz)), 3)
    # ------------------------------------------------------------ dentro da cabine do capitão
    bi = p["Interior"]
    zf = zd + 0.2
    y = -CW + 0.3
    while y < CW - 0.3:
        tabua(bi, (CX0, y + 0.55, zf), (CX1, y + 0.55, zf), 1.05, 0.25, tom(MAD_CL, rng.uniform(0.75, 1.0)), m=MS, pregos=True)
        y += 1.1
    # tapete desbotado
    superficie(bi, lambda u, v: Vector((CX0 + 3.2 + u * 9, -3.4 + v * 6.8, zf + 0.2)), 9, 7, lambda u, v: (LATAO if (0.08 < u < 0.16 or 0.84 < u < 0.92 or 0.08 < v < 0.2 or 0.8 < v < 0.92) else mix(PANO_VERM, (0.42, 0.34, 0.30), 0.42 + 0.10 * ((int(u * 9) + int(v * 7)) % 2))), esp=0.08, m=MS)
    # mesa torneada com mapa, compasso, sextante, tinteiro, castiçal, prato quebrado
    me = MS @ T((CX0 + 5.2, -0.4, zf + 0.15))
    for k in range(4):
        tabua(bi, (-2.3, -2.4 + k * 1.6, 2.95), (2.3, -2.4 + k * 1.6, 2.95), 1.56, 0.3, tom(MAD, rng.uniform(1.0, 1.2)), m=me, tiras=3)
    for sx in (-1.8, 1.8):
        for sy in (-2.6, 2.6):
            torno(bi, [(0.32, 0), (0.18, 0.35), (0.34, 0.9), (0.2, 1.5), (0.34, 2.2), (0.3, 2.8)], 7, MAD_ESC, me @ T((sx, sy, 0)))
    superficie(bi, lambda u, v: Vector((-1.6 + u * 3.2, -1.9 + v * 3.6, 3.14 + 0.35 * max(0, u - 0.86) / 0.14 * (u - 0.8))), 9, 5, lambda u, v: mix(PAPEL, (0.52, 0.62, 0.60), 0.6) if (math.hypot(u - 0.35, v - 0.4) < 0.24 or math.hypot(u - 0.72, v - 0.7) < 0.16) else PAPEL, esp=0.03, m=me)
    for k in range(7):
        cubo(bi, (-1.1 + k * 0.32, -1.3 + 0.38 * k + 0.2 * math.sin(k * 1.7), 3.2), (0.2, 0.07, 0.03), PANO_VERM, me, giro=48)
    letreiro(bi, "X", 0.42, PANO_VERM, me @ T((1.0, 1.2, 3.2)) @ R(90, "Z"), esp=0.03)
    aro(bi, 0.34, 0.05, LATAO, me @ T((-1.5, 1.9, 3.18)), n1=12)
    torno(bi, [(0.3, 0), (0.3, 0.06)], 12, OSSO, me @ T((-1.5, 1.9, 3.13)))
    cubo(bi, (-1.5, 1.9, 3.24), (0.42, 0.05, 0.03), PANO_VERM, me, giro=30)
    for g in (-13, 13):
        barra(bi, (0.2, -1.4, 4.1), (0.2 + g * 0.04, -1.4 + g * 0.01, 3.18), 0.06, 0.06, LATAO, m=me, perfil=QUAD, up=Vector((0, 1, 0)))
    torno(bi, [(0.24, 0), (0.26, 0.3), (0.1, 0.36), (0.1, 0.3)], 8, (0.12, 0.13, 0.2), me @ T((1.8, -1.8, 3.1)))
    varrer(bi, [(1.8, -1.8, 3.4), (1.6, -1.6, 4.1), (1.3, -1.3, 4.7)], [(0.04, 0.04), (0.26, 0.05), (0.03, 0.03)], (0.94, 0.93, 0.90), m=me)
    torno(bi, [(0.42, 0), (0.42, 0.08), (0.1, 0.14), (0.1, 0.5), (0.24, 0.55), (0.16, 0.6), (0.15, 1.3), (0.02, 1.32)], 8, [LATAO] * 5 + [OSSO] * 2, me @ T((1.6, 2.4, 3.1)))
    bola(brilho, me @ Vector((1.6, 2.4, 4.56)), 0.12, (1.0, 0.78, 0.34), lados=5, achata=1.7)
    luzes.append(me @ Vector((1.6, 2.4, 5.4)))
    # cadeira de espaldar caída
    ca = MS @ T((CX0 + 9.4, 3.0, zf + 0.75)) @ R(-24, "Z") @ R(90, "X")
    tabua(bi, (-0.95, 0, 1.6), (0.95, 0, 1.6), 1.9, 0.25, PANO_VERM, m=ca)
    for sx in (-0.8, 0.8):
        for sy in (-0.8, 0.8):
            torno(bi, [(0.13, 0), (0.17, 0.8), (0.12, 1.5)], 6, MAD_ESC, ca @ T((sx, sy, 0)))
        barra(bi, (sx, 0.85, 1.6), (sx * 0.9, 1.05, 4.4), 0.24, 0.24, MAD_ESC, m=ca, up=Vector((1, 0, 0)))
    tabua(bi, (-0.7, 0.98, 3.4), (0.7, 0.98, 3.4), 1.8, 0.16, PANO_VERM, up=Vector((0, 1, 0)), m=ca)
    # beliche embutido com cortina, travesseiro e gavetões
    be = MS @ T((CX0 + 0.4, CW - 0.4, zf + 0.15))
    for k in range(2):
        tabua(bi, (0.1, -3.0, 0.55 + k * 1.05), (6.0, -3.0, 0.55 + k * 1.05), 1.0, 0.3, tom(MAD, 1.1), up=Vector((0, -1, 0)), m=be)
        for x in (1.6, 4.5):
            aro(bi, 0.2, 0.05, LATAO, be @ T((x, -3.25, 0.5 + k * 1.05)) @ R(90, "X"), n1=8)
    superficie(bi, lambda u, v: Vector((0.1 + u * 5.8, -2.9 + v * 2.8, 2.5 + 0.12 * math.sin(u * 15) + 0.25 * math.sin(u * math.pi))), 8, 4, lambda u, v: tom(PANO_AZUL, 0.85 + 0.25 * (int(u * 8) % 2)), esp=0.6, m=be)
    varrer(bi, [(5.3, -2.6, 3.0), (5.3, -1.5, 3.15), (5.3, -0.4, 3.0)], [(1.0, 0.5), (1.4, 0.8), (1.0, 0.5)], PANO, perfil=redondo(8), m=be)
    superficie(bi, lambda u, v: Vector((0.1 + u * 1.9, -3.1 + 0.22 * math.sin(u * 22), 7.6 - v * 5.0)), 12, 4, tom(PANO_VERM, 0.8), esp=0.1, m=be, furo=lambda i, j: j == 3 and i in (3, 4, 9))
    barra(bi, (0, -3.1, 7.7), (6.2, -3.1, 7.7), 0.16, 0.16, LATAO, m=be)
    # baú aberto e moedas que escorreram para o lado mais baixo
    bau(bi, MS @ T((CX1 - 3.4, -CW + 1.7, zf + 0.15)) @ R(180, "Z"), aberto=75)
    for k in range(26):
        q = Vector((CX1 - 3.4 + rng.gauss(0, 1.8), -CW + 3.4 + abs(rng.gauss(0, 0.9)), zf + 0.2))
        torno(bi, [(0.2, 0), (0.2, 0.06)], 7, OURO, MS @ T(q) @ R(rng.uniform(-12, 12), "X"))
    # o recibo: NÃO PAGO
    rc = MS @ parede((CX0 + 11.2, CW - 0.32, zf + 4.9), (0, -1, 0), giro=-5)
    superficie(bi, lambda u, v: Vector(((u - 0.5) * 2.3, (0.5 - v) * 3.0, 0.03 + 0.2 * max(0, v - 0.8) * 3)), 3, 5, PAPEL, esp=0.03, m=rc)
    letreiro(bi, "PEDÁGIO", 0.36, (0.16, 0.12, 0.10), rc @ T((0, 1.05, 0.06)), esp=0.02)
    letreiro(bi, "1 NAVIO", 0.24, (0.16, 0.12, 0.10), rc @ T((0, 0.6, 0.06)), esp=0.02)
    letreiro(bi, "30 ALMAS", 0.24, (0.16, 0.12, 0.10), rc @ T((0, 0.25, 0.06)), esp=0.02)
    letreiro(bi, "NÃO PAGO", 0.40, (0.72, 0.12, 0.10), rc @ T((0, -0.55, 0.09)) @ R(14, "Z"), esp=0.03)
    for y in (-0.25, 0.25):
        barra(bi, (-1.0, -0.55 + y * 1.3 - 0.25, 0.09), (1.0, -0.55 + y * 1.3 + 0.25, 0.09), 0.05, 0.03, (0.72, 0.12, 0.10), m=rc, perfil=QUAD, up=Vector((0, 0, 1)))
    torno(bi, [(0.16, 0), (0.12, 0.12), (0.03, 0.9)], 6, FERRO, rc @ T((0, 1.35, 0.05)))  # punhal que prega o recibo
    barra(bi, (-0.35, 1.35, 0.75), (0.35, 1.35, 0.75), 0.12, 0.12, LATAO, m=rc)
    cilindro(bi, (0, 1.35, 0.75), (0, 1.35, 1.5), 0.12, 0.14, MAD_ESC, 6, rc)
    # estante de livros e garrafas, retrato do capitão torto, espada, globo
    es = MS @ T((CX1 - 1.6, CW - 1.0, zf + 0.15))
    for z in (0.3, 2.5, 4.7, 6.7):
        tabua(bi, (-2.6, 0, z), (1.0, 0, z), 1.3, 0.2, MAD, m=es, tiras=2)
    for x in (-2.6, 1.0):
        tabua(bi, (x, 0, 0), (x, 0, 6.8), 1.3, 0.2, MAD, up=Vector((1, 0, 0)), m=es, tiras=2)
    for z in (0.4, 2.6, 4.8):
        x = -2.3
        while x < 0.7:
            lg = rng.uniform(0.2, 0.4)
            h_ = rng.uniform(1.1, 1.6)
            if rng.random() < 0.82:
                cubo(bi, (x + lg / 2, 0, z + h_ / 2), (lg * 0.9, 0.9, h_), rng.choice([PANO_VERM, PANO_AZUL, VERDE, OCRE, MAD_CL, (0.40, 0.30, 0.38)]), es)
            x += lg
    gb = es @ T((-4.6, 0.0, 0))
    torno(bi, [(0.7, 0), (0.2, 0.3), (0.14, 1.6), (0.3, 1.8)], 8, MAD_ESC, gb)
    bola(bi, (0, 0, 2.8), 0.9, lambda i, k, q: (0.50, 0.62, 0.62) if (i * 3 + k * 5) % 7 > 2 else (0.72, 0.62, 0.38), gb, lados=10)
    aro(bi, 1.05, 0.06, LATAO, gb @ T((0, 0, 2.8)) @ R(70, "X"), n1=14)
    rt = MS @ parede((CX1 - 0.3, -5.2, zf + 5.2), (-1, 0, 0), giro=9)
    tabua(bi, (-1.3, 0, 0), (1.3, 0, 0), 3.2, 0.1, (0.28, 0.26, 0.24), m=rt)
    for s in (-1, 1):
        barra(bi, (-1.5, s * 1.65, 0.1), (1.5, s * 1.65, 0.1), 0.3, 0.3, LATAO, m=rt, up=Vector((0, 0, 1)))
        barra(bi, (s * 1.4, -1.6, 0.1), (s * 1.4, 1.6, 0.1), 0.3, 0.3, LATAO, m=rt, up=Vector((0, 0, 1)))
    adicionar(bi, [(-0.9, -1.4, 0.08), (0.9, -1.4, 0.08), (0.6, -0.3, 0.08), (-0.6, -0.3, 0.08)], [(0, 1, 2, 3)], PANO_AZUL, rt, fora=False)
    torno(bi, [(0.42, 0), (0.42, 0.03)], 9, (0.84, 0.68, 0.52), rt @ T((0, 0.2, 0.07)))
    adicionar(bi, [(-0.8, 0.5, 0.12), (0.8, 0.5, 0.12), (0.35, 0.95, 0.12), (-0.35, 0.95, 0.12)], [(0, 1, 2, 3)], (0.12, 0.11, 0.13), rt, fora=False)
    adicionar(bi, [(-0.4, 0.1, 0.12), (0.4, 0.1, 0.12), (0.0, -0.55, 0.12)], [(0, 1, 2)], (0.50, 0.32, 0.18), rt, fora=False)
    lm = MS @ Vector((CX0 + 8.0, 0.5, zt - 3.2))  # lampião de teto: continua na vertical com o casco torto
    corrente(bi, [lm + Z * 2.3, MS @ Vector((CX0 + 8.0, 0.5, zt - 0.2))], 0.16, LATAO)
    lampiao(bi, brilho, lm, luzes=luzes)
    for k in range(9):  # papéis e garrafas no chão, no canto mais baixo
        q = Vector((CX0 + rng.uniform(3, 13), -CW + rng.uniform(1.0, 3.6), zf + 0.18))
        if k % 3:
            superficie(bi, lambda u, v: q + Vector(((u - 0.5) * 1.1, (v - 0.5) * 0.8, 0.1 * math.sin(u * 5))), 2, 1, PAPEL, esp=0.02, m=MS)
        else:
            torno(bi, [(0.22, 0), (0.24, 0.7), (0.09, 1.0), (0.09, 1.3)], 7, (0.26, 0.42, 0.32), MS @ T(q + Z * 0.15) @ R(rng.uniform(0, 180), "Z") @ R(90, "Y"))

    # ============================================================ o mastro grande que virou ponte
    b = p["MastroPonte"]
    pa, pb = MS @ Vector((X(0.30), 3.2, zc(0.3) + 1.6)), MP @ Vector((X(0.60), 0.6, zc(0.6) + 1.7))
    d = (pb - pa).normalized()
    pa2, pb2 = pa - d * 5, pb + d * 13
    comp = (pb2 - pa2).length
    bz = T(pa2) @ d.to_track_quat("X", "Z").to_matrix().to_4x4()
    varrer(b, [(comp * i / 14, 0, 0) for i in range(15)], [(3.3 - 1.0 * i / 14,) * 2 for i in range(15)], lambda i, k, q: tom(MAD, rng.uniform(0.92, 1.12)), perfil=redondo(12), m=bz)
    lascas(b, (0, 0, 0), Vector((-1, 0, 0)), 2.8, 2.8, MAD_CL, m=bz, comp=5.0, nx=4, nz=4)
    lascas(b, (comp, 0, 0), Vector((1, 0, 0)), 1.9, 1.9, MAD_CL, m=bz, comp=3.5, nx=3, nz=3)
    for f in (0.12, 0.3, 0.52, 0.72, 0.9):
        r_ = 1.65 - 0.5 * f
        torno(b, [(r_ - 0.02, -0.4), (r_ + 0.2, -0.4), (r_ + 0.2, 0.4), (r_ - 0.02, 0.4)], 12, FERRUGEM, bz @ T((comp * f, 0, 0)) @ R(90, "Y"))
    for f in (0.2, 0.42, 0.62, 0.8):
        amarra(b, (comp * f, 0, 0), Vector((1, 0, 0)), 1.62 - 0.5 * f, 5, m=bz, e=0.3)
    # tábuas pregadas por cima e corrimão de corda: já serve de ponte
    x = 6.0
    while x < comp - 12:
        r_ = 1.65 - 0.5 * x / comp
        if rng.random() > 0.08:
            tabua(b, (x, -1.9 - rng.uniform(0, 0.3), r_ + 0.2), (x, 1.9 + rng.uniform(0, 0.3), r_ + 0.2), 1.0, 0.25, rng.choice([MAD_CL, tom(MAD_CL, 0.85), MAD_V, MAD_NOVA]), m=bz @ T((0, 0, 0)), quebra=(0.2, 0.2), tiras=2, pregos=True)
        x += 1.25
    for s in (-1, 1):
        ps = [Vector((6 + k * 7.5, s * 1.9, 1.5)) for k in range(int((comp - 18) / 7.5) + 1)]
        for q in ps:
            barra(b, q, q + Z * 3.4, 0.35, 0.35, MAD_V, up=Vector((1, 0, 0)), m=bz)
        for a_, c_ in zip(ps, ps[1:]):
            corda(b, bz @ (a_ + Z * 3.2), bz @ (c_ + Z * 3.2), queda=0.7, r=0.1)
    # gávea arrancada, verga atravessada e a vela dentro d'água
    f = 0.36
    vq = bz @ Vector((comp * f, 0, -1.6))
    v0, v1 = vq + Vector((2, -13, -1.5)), vq + Vector((-3, 20, -4.0))
    varrer(b, [v0, v0.lerp(v1, 0.5), v1], [(0.6, 0.6), (1.1, 1.1), (0.7, 0.7)], MAD_ESC, perfil=redondo(8))
    lascas(b, v1, v1 - v0, 0.7, 0.7, MAD_CL, comp=2.4)
    superficie(vl, lambda u, v: (lambda q: Vector((q.x, q.y, max(q.z, MARE + 0.15 + 0.1 * math.sin(q.x + q.y)))))(v0.lerp(v1, 0.46 + 0.5 * u) + Vector((5.5 * v ** 1.6 + 1.2 * math.sin(u * 5) * v, 1.0 * v, -13.0 * min(v, 0.72) + 0.8 * math.sin(u * 16) * v))), 16, 12,
               lambda u, v: tom(gs.VELA, 0.96 - 0.2 * v), esp=0.1, furo=rasgado(16, 12, 6, 0.35))
    for k in range(8):
        q = bz @ Vector((comp * rng.uniform(0.25, 0.9), rng.choice((-1, 1)) * 1.4, -0.4))
        l_ = rng.uniform(3, max(3.5, q.z - 0.5))
        corda_pts(vl, [q, q + Vector((rng.uniform(-0.6, 0.6), rng.uniform(-1, 1), -l_ * 0.5)), q + Vector((rng.uniform(-1, 1), rng.uniform(-1.5, 1.5), -l_))], 0.09)
    gaivota(b, bz @ Vector((comp * 0.36, 1.9, 4.9)), 60)
    gaivota(b, bz @ Vector((comp * 0.56, -1.9, 4.9)), 200)
    gaivota(b, MP @ (g1 + Vector((-2, 0, 0.7))), 20)

    # ============================================================ rochedos, fundo, carga boiando, bote
    rk = p["Rochedos"]
    rng.seed(9)
    for t, y, r_, h_ in ((0.55, -9, 8, 6.5), (0.60, 8, 9, 7), (0.66, -10, 9, 8.5), (0.70, 3, 10, 7), (0.76, -8, 9, 9.5), (0.80, 9, 10, 9.5), (0.86, -3, 9, 10), (0.92, 6, 8, 9), (0.95, -7, 8, 8)):
        q = MP @ Vector((X(t), y, 0))
        base = MP @ nau.pt(min(t, 0.97), math.copysign(0.75, y))
        topo_ = min(base.z + 0.8, h_)
        alt = (topo_ + 9) / 1.7
        rochedo(rk, (q.x, q.y, topo_ - alt * 0.82), (r_, r_ * rng.uniform(0.75, 1.0), alt), tom(ROCHA_ESC, rng.uniform(0.95, 1.2)), sub=3, mare=MARE, musgo=MUSGO, planos=11, estratos=5)
    r2 = p["RochedosFora"]
    for x, y, r_, z in ((52, 26, 9, 9), (60, 12, 6, 4), (44, -24, 7, 5), (6, 36, 8, 7), (-8, 30, 5, 2.4), (-56, 24, 7, 5.5), (-62, -28, 6, 3.5), (18, -36, 6, 3), (70, -16, 8, 8), (34, 40, 6, 4), (-34, 34, 4, 1.4), (-6, -34, 4.5, 1.8)):
        alt = (z + 8) / 1.7
        rochedo(r2, (x, y, z - alt * 0.85), (r_, r_ * rng.uniform(0.7, 1.0), alt), tom(ROCHA_ESC, rng.uniform(0.95, 1.2)), sub=3, mare=MARE, musgo=MUSGO if z > 4 else None, planos=10, estratos=5)

    def fundo(x, y):
        z = -8.4 + 1.1 * ruido(x * 0.05, y * 0.05) + 0.5 * ruido(x * 0.16, y * 0.16) + 0.14 * math.sin(x * 0.8 + 2 * ruido(x * 0.06, y * 0.06))
        z += 4.2 * suave(34, 4, math.hypot(x - 40, y - 10)) + 7.4 * suave(24, 5, math.hypot((x - 52) * 0.8, y - 34))
        z -= 1.5 * suave(20, 6, math.hypot((x + 40) * 0.5, y + 12))
        return z - 5.5 * suave(78, 112, math.hypot(x, y * 1.25))
    terreno(p["Fundo"], fundo, lambda x, y, z, inc: mix(mix(AREIA_MOLHADA, (0.34, 0.50, 0.46), suave(-1, -11, z)), AREIA, suave(-0.6, 1.0, z)), -115, 115, -92, 92, 64, 52)
    ad = p["Aderecos"]
    for k in range(60):  # algas e corais no fundo
        x, y = rng.uniform(-70, 74), rng.uniform(-52, 52)
        z = fundo(x, y)
        if z > -2.5:
            continue
        if k % 4:
            for _ in range(3):
                alga(ad, (x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8), z), Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0.01)), -rng.uniform(2.0, 4.6), 0.6, cor=(0.26, 0.46, 0.26))
        else:
            for j in range(5):
                a = j / 5 * math.tau
                varrer(ad, [(x, y, z), (x + math.cos(a) * 0.7, y + math.sin(a) * 0.7, z + 1.0), (x + math.cos(a) * 0.9, y + math.sin(a) * 0.9, z + 1.9)], [(0.5, 0.5), (0.36, 0.36), (0.2, 0.2)], (0.80, 0.40, 0.34), perfil=redondo(5), up=Vector((0.3, 1, 0)))
    # carga à deriva: chá, barris, louça, tábuas, cadeira
    for k, (x, y, g) in enumerate(((4, -20, 20), (12, -26, 60), (-4, -22, 35), (24, -22, 10), (-2, 18, 70), (8, 24, 40), (-46, 10, 15), (36, -30, 50))):
        m_ = T((x, y, 0.35)) @ R(g, "Z") @ R(rng.uniform(-22, 22), "X") @ R(rng.uniform(-14, 14), "Y")
        if k % 4 == 3:
            barril(ad, m_ @ R(90, "Y") @ T((0, 0, -1.6)), cor=MAD_CL, esc=0.85)
        else:
            caixote(ad, m_, 2.7, texto="CHÁ", faixa=PANO_VERM, cor_txt=(0.96, 0.90, 0.72))
    for k in range(20):
        q = Vector((rng.uniform(-30, 34), rng.choice((-1, 1)) * rng.uniform(15, 34), 0.12))
        a = rng.uniform(0, math.tau)
        tabua(ad, q, q + Vector((math.cos(a), math.sin(a), 0.03)) * rng.uniform(4, 9), 1.1, 0.35, tom(rng.choice([MAD, MAD_CL, VERDE]), 0.9), quebra=(1.2, 1.4))
    for k in range(9):
        torno(ad, [(0.3, 0), (0.7, 0.2), (0.76, 0.26)], 9, LOUCA, T((rng.uniform(-4, 14), rng.uniform(-24, -14), 0.05)) @ R(rng.uniform(-8, 8), "X"))
    canhao(ad, T((2, -13, fundo(2, -13) + 0.6)) @ R(40, "Z") @ R(18, "X"), sola=False)
    for k in range(9):  # cardume
        a = k * 0.7
        peixe(ad, T((-2 + 6 * math.cos(a) * (1 + 0.1 * k), 4 + 5 * math.sin(a), -3.6 + 0.4 * math.sin(k))) @ R(math.degrees(a) + 90, "Z"), 1.2, (0.86, 0.60, 0.30) if k % 3 else (0.62, 0.70, 0.76))
    # escada de corda da popa até a água e o bote de quem chegou há pouco
    e0 = MS @ (nau.pt(0.28, -nau.th) + Vector((0, -0.8, 0.4)))
    for dx in (-1.1, 1.1):
        corda_pts(ad, [e0 + Vector((dx, 0, 0)), e0 + Vector((dx, -1.4, -4)), Vector((e0.x + dx, e0.y - 1.6, 0.1))], 0.1)
    for k in range(1, 9):
        z = e0.z * (1 - k / 9)
        barra(ad, (e0.x - 1.3, e0.y - 1.5, z), (e0.x + 1.3, e0.y - 1.5, z), 0.3, 0.16, MAD_CL)
    bo = T((e0.x - 2, e0.y - 6.5, -0.5)) @ R(8, "Z")
    bote(p["Bote"], bo, brilho, luzes)
    corda(ad, bo @ Vector((7.4, 0, 2.2)), e0 + Vector((1.1, -1.3, -4.5)), queda=0.6)
    mar(p, MARE)
    cab = MS @ Vector((CX1 - 1.0, -2.6, zf + 5.4))
    return dict(titulo="Naufrágio da Rainha das Marés", historia=HIST,
                medidas="galeão de 84 x 25 studs partido em dois; proa sobre os rochedos, popa meio afundada; mezena de 33",
                porta="cabine do capitão 4,8 x 7,4 studs; escada de corda pelo bote; o mastro caído liga as duas metades",
                interior="cabine do capitão, torta: mapa, beliche, baú aberto, estante, retrato e o recibo do pedágio NÃO PAGO; porão à mostra na proa",
                cam=dict(frente=((-72, -112, 46), (-1, 0, 11)), tras=((94, 92, 42), (3, 2, 10)),
                         detalhe=(tuple(MP @ Vector((X(0.52) - 19, -12, 11))), tuple(MP @ Vector((X(0.60), 0, 9.5)))),
                         popa=(tuple(MS @ Vector((x0 - 33, -15, H + 9))), tuple(MS @ Vector((x0, 0, H + 2.6)))),
                         carranca=(tuple(MP @ Vector((X(1.0) + 24, -19, H + 3))), tuple(MP @ Vector((X(1.0) + 2, 0, H + 0.5)))),
                         dentro=(tuple(cab), tuple(MS @ Vector((CX0 + 4.0, 2.4, zf + 3.2))))),
                lentes=dict(frente=30, tras=30, detalhe=26, dentro=17, popa=32, carranca=34),
                nomes_vistas=dict(detalhe="o rombo: os dois conveses à mostra", popa="a galeria da popa", carranca="a rainha na proa", dentro="a cabine do capitão"),
                corte=None, chao=None, boneco=tuple(MP @ Vector((X(0.60), 4.6, zc(0.6) + 0.2))))


def bote(bm, m, brilho=None, luzes=None, comp=15.0, larg=5.4, cor=MAD_CL, remos=True, faixa=PANO_VERM):
    """Bote de tábuas trincadas com cavernas, bancos, remos nas forquetas e lampião."""
    n = Nau(comp, larg, 2.7, th=1.45, sobe_proa=0.45, sobe_popa=0.12, popa=0.72)
    K = 6
    dth = (n.th - 0.05) / K
    for s in (-1, 1):
        for k in range(K):
            a = 0.05 + (k + 0.5) * dth
            tt = [0.985 * i / 10 for i in range(11)]
            larg_ = [max(0.08, (n.pt(t, s * (a + dth / 2)) - n.pt(t, s * (a - dth / 2))).length * 1.12) for t in tt]
            c = faixa if k == K - 1 else tom(cor, rng.uniform(0.85, 1.05))
            varrer(bm, [n.pt(t, s * a) + n.normal(t, s * a) * (0.08 + 0.05 * (k % 2)) for t in tt], [(w, 0.18) for w in larg_], c, up=[n.normal(t, s * a) for t in tt], m=m, perfil=QUAD)
        tt = [0.985 * i / 10 for i in range(11)]
        varrer(bm, [n.pt(t, s * n.th) + Z * 0.1 for t in tt], (0.4, 0.25), MAD_ESC, m=m)
    for i in range(1, 8):
        t = i * 0.115
        aa = [n.th * 0.96 * (j / 4 - 1) for j in range(9)]
        varrer(bm, [n.pt(t, a) - n.normal(t, a) * 0.12 for a in aa], (0.28, 0.2), MAD_ESC, up=[-n.normal(t, a) for a in aa], m=m, perfil=QUAD)
    for k in range(3):
        z = 0.6 + k * 0.75
        w = n.meia(0.0, z + n.fundo(0))
        tabua(bm, (-comp / 2, -w, z + 0.2), (-comp / 2, w, z + 0.2), 0.76, 0.25, tom(cor, 0.9), up=Vector((-1, 0, 0)), m=m, tiras=2)
    varrer(bm, [n.pt(0.985, 0), n.pt(0.99, 0) + Vector((0.6, 0, 1.6)), n.pt(0.99, 0) + Vector((0.8, 0, 3.4))], (0.4, 0.5), MAD_ESC, up=Vector((0, 1, 0)), m=m)
    varrer(bm, [n.pt(t, 0) - Z * 0.12 for t in [i / 8 * 0.985 for i in range(9)]], (0.35, 0.4), MAD_ESC, m=m)
    for t in (0.16, 0.42, 0.66):
        w = n.meia(t, 1.7) - 0.1
        tabua(bm, ((t - 0.5) * comp, -w, 1.7), ((t - 0.5) * comp, w, 1.7), 1.1, 0.2, MAD_CL, m=m, tiras=2, pregos=True)
    if remos:
        for s in (-1, 1):
            q0, q1 = Vector((-2.4, s * 0.5, 2.0)), Vector((3.4, s * 3.6, 2.7))
            cilindro(bm, q0, q1, 0.12, 0.1, MAD_CL, 6, m)
            d = (q1 - q0).normalized()
            varrer(bm, [q1, q1 + d * 0.5, q1 + d * 2.0], [(0.2, 0.12), (0.75, 0.1), (0.8, 0.06)], MAD_CL, m=m)
            aro(bm, 0.2, 0.05, FERRO, m @ T(q0.lerp(q1, 0.62)) @ R(90, "X"), n1=8)
    rolo(bm, (4.3, 0, 1.2), 0.7, 3, m=m)
    if brilho is not None:
        barra(bm, (-5.6, 0, 1.6), (-5.6, 0, 5.4), 0.2, 0.2, MAD, up=Vector((1, 0, 0)), m=m)
        barra(bm, (-5.8, 0, 5.3), (-4.4, 0, 5.3), 0.16, 0.16, MAD, m=m)
        lampiao(bm, brilho, (-4.6, 0, 3.0), m=m, luzes=luzes, esc=0.95)
