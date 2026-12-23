"""Marco do lote 3: a Árvore Torta. Nasceu de uma semente da Nascente; quem come a fruta deixa aqui o que não usa mais."""
from lote3_base import *

HIST = ("Uma semente caiu junto com o mundo e brotou torta, procurando a luz do mar de cima. Dá uma fruta por ano. Quem come ganha um "
        "poder, e nunca mais boia: o mar não aceita de volta. Por isso, antes de ir embora, cada um pendura nos galhos o que não vai "
        "mais usar: o remo, a boia, o colete, as botas de mergulho. No oco do tronco ficam os caroços, um pote por nome. O último "
        "gancho está vazio, e a fruta deste ano já acendeu.")
V = Vector
MAR = -1.2
CASCA = (0.36, 0.28, 0.24)
CASCA_CL = (0.52, 0.42, 0.36)
ROXO = (0.60, 0.38, 0.62)
ROSA = (0.86, 0.54, 0.68)
SEIVA = (0.36, 0.80, 0.82)
RI = 8.6                                     # raio de dentro do oco
PZ = 1.4
ESPINHA = [V(q) for q in ((0, 0, -1), (0.2, 0, 6), (1.4, 0.4, 13), (4.6, 0.6, 20), (8.6, -0.6, 27), (10.4, -2.2, 34), (7.8, -2.6, 41), (2.4, -1.0, 47), (-2.6, 0.6, 53), (-4.6, 0.8, 59))]
RAIO = [11.5, 10.6, 8.6, 6.4, 5.2, 4.6, 4.0, 3.4, 2.6, 1.6]


def chao(x, y):
    d = math.hypot((x - 1) / 34, (y + 3) / 32) + 0.13 * ruido(x * 0.05, y * 0.05)
    z = 1.2 - 5.0 * suave(0.62, 1.2, d) + 0.4 * ruido(x * 0.12, y * 0.12)
    for cx, cy, r in ((-24, -19, 7.5),):       # poça embaixo da fruta
        z -= 3.4 * math.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / r ** 2))
    return z + (1.0 - z) * suave(15, 10, math.hypot(x, y))


def no_chao(x, y, dz=0.0):
    return V((x, y, chao(x, y) + dz))


def eixo(t):
    """Ponto e raio do tronco em t (0 a 1), suavizado."""
    f = t * (len(ESPINHA) - 1)
    i = min(int(f), len(ESPINHA) - 2)
    u = f - i
    p0, p1, p2, p3 = (ESPINHA[min(max(k, 0), len(ESPINHA) - 1)] for k in (i - 1, i, i + 1, i + 2))
    q = ((p1 * 2) + (p2 - p0) * u + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * u * u + (p1 * 3 - p0 - p2 * 3 + p3) * u ** 3) * 0.5
    return q, RAIO[i] + (RAIO[i + 1] - RAIO[i]) * u


def casca(i, q, n):
    c = mix(CASCA, CASCA_CL, 0.5 + 0.5 * ruido(q.x * 0.5, q.y * 0.5, q.z * 0.12))
    if n.z > 0.35:
        c = mix(c, (0.40, 0.46, 0.30), 0.55)
    elif ruido(q.x * 0.22, q.y * 0.22, q.z * 0.16) > 0.3:
        c = mix(c, (0.40, 0.46, 0.34), 0.5)
    return c


def raio_casco(z):
    v = min(1.0, max(0.0, (z + 0.6) / 15.4))
    return RI + 1.5 - 3.4 * v ** 1.6, v


def corda_torcida(b, fase, voltas, t0, t1, esp0, esp1, fora=0.66, seg=30, lados=8, sobra=1.5):
    """Um dos cabos de madeira que se enrolam formando o tronco. Embaixo corre por fora do casco oco, em cima vira o próprio tronco."""
    pts, rs, saida = [], [], []
    for k in range(seg + 1):
        u_ = k / seg
        t = t0 + (t1 - t0) * u_
        c, r = eixo(t)
        a = fase + voltas * t * math.tau
        c2, _ = eixo(min(1, t + 0.01))
        d = (c2 - c).normalized() if (c2 - c).length > 1e-6 else Z
        u = (X_ - d * X_.dot(d)).normalized()
        w = d.cross(u)
        dr = u * math.cos(a) + w * math.sin(a)
        rc, v = raio_casco(c.z)
        f = suave(14.5, 21.0, c.z)
        cc = V((c.x * v ** 1.5, c.y * v, c.z)).lerp(c, suave(13, 16, c.z))
        raio = (rc + sobra) * (1 - f) + r * fora * f
        pts.append(cc + dr * raio)
        saida.append(dr)
        e = (esp0 + (esp1 - esp0) * t) * r
        e = min(e, 2.7) if c.z < 18 else e
        rs.append(e * (0.35 + 0.65 * suave(0, 0.12, u_)))
    tronco(b, pts, rs, casca, lados, nos=0.10, torce=0.08)
    return [q + d * (e * 0.98) for q, d, e in zip(pts, saida, rs)]


def fruta(b, brilho, m, esc=1.0):
    """Fruta original: gota em andares, como os mares empilhados, com um colar de sépalas."""
    mm = m @ E(esc)
    andares = [(0.55, -2.0, (0.07, 0.16, 0.34)), (1.05, -1.45, (0.08, 0.26, 0.46)), (1.38, -0.8, (0.10, 0.42, 0.56)), (1.45, -0.1, (0.20, 0.60, 0.62)), (1.22, 0.55, (0.46, 0.78, 0.74)), (0.8, 1.1, (0.94, 0.76, 0.36))]
    for r, z, c in andares:   # cada andar é um mar: gomo cheio, com a crista de espuma acesa na borda
        torno(b, [(r * 0.62, z - 0.34), (r, z - 0.12), (r * 1.04, z + 0.08), (r * 0.72, z + 0.36)], 14, c, mm, var=0.05)
        pts = [V((r * 1.05 * math.cos(a), r * 1.05 * math.sin(a), z + 0.02 + 0.07 * math.sin(a * 5 + z * 3))) for a in [i / 20 * math.tau for i in range(21)]]
        varrer(brilho, pts, (0.10, 0.09), mix(c, (0.75, 1.0, 1.0), 0.55), up=Z, m=mm, perfil=QUAD, tampas=False)
    torno(b, [(0.02, -2.75), (0.3, -2.3), (0.02, -2.0)], 7, (0.06, 0.12, 0.28), mm)
    torno(brilho, [(0.02, -3.3), (0.13, -3.05), (0.02, -2.75)], 6, (0.70, 0.98, 1.0), mm)
    for k in range(7):
        a = k / 7 * math.tau
        d = V((math.cos(a), math.sin(a), 0))
        varrer(b, [d * 0.2 + Z * 1.42, d * 0.8 + Z * 1.62, d * 1.35 + Z * 1.3, d * 1.6 + Z * 0.8], [(0.5, 0.14), (0.62, 0.14), (0.4, 0.1), (0.04, 0.05)], tom(ROSA, 0.95 + 0.1 * (k % 2)), up=Z, m=mm, perfil=QUAD)
    varrer(b, [(0, 0, 1.3), (0.1, 0, 2.1), (-0.05, 0, 3.0)], [(0.36, 0.36), (0.24, 0.24), (0.3, 0.3)], CASCA_CL, up=X_, m=mm, perfil=redondo(6))


def arvore(p, brilho, luzes):
    # ============================================================ chão encharcado
    def cor(x, y, z, inc):
        c = mix((0.36, 0.40, 0.24), (0.46, 0.46, 0.30), 0.5 + 0.5 * ruido(x * 0.12, y * 0.12))
        if ruido(x * 0.14 + 3, y * 0.14) > 0.12:   # pétalas caídas
            c = mix(c, (0.62, 0.40, 0.54), 0.42)
        c = mix(c, (0.30, 0.24, 0.18), suave(-0.4, -1.3, z))
        return mix(c, (0.20, 0.30, 0.28), suave(-1.4, -3.4, z))
    terreno(p["Terreno"], chao, cor, -62, 66, -64, 60, 62, 60)
    # ============================================================ tronco: casco oco na base e cabos torcidos até o alto
    b = p["Tronco"]
    AP = math.radians(-104)   # rumo da porta: sul, um pouco a oeste
    NU, NV = 34, 9

    def casco(u, v):
        a = AP + u * math.tau
        z = -0.6 + 15.4 * v
        t = (z + 1) / 60 * 0.98
        c, r = eixo(min(1, max(0, z + 1) / 62))
        r = RI + 1.5 - 3.4 * v ** 1.6 + 0.55 * math.sin(a * 7 + z * 0.35) + 0.3 * math.sin(a * 13 - z * 0.5)
        return V((c.x * (v ** 1.5), c.y * v, z)) + V((math.cos(a) * r, math.sin(a) * r, 0))
    larg = 2.75

    def furo(i, j):
        for du in (0, 1):
            u = ((i + 0.5) / NU + 0.5) % 1 - 0.5
        q = casco((i + 0.5) / NU, (j + 0.5) / NV)
        return abs(u) * math.tau * (RI + 1.2) < larg and q.z < PZ + 7.8
    superficie(b, casco, NU, NV, lambda u, v: casca(0, casco(u, v), V((0, 0, 0))), esp=1.5, furo=furo, var=0.09)
    t2 = p["Cabos"]
    fendas = []
    for k in range(5):
        fendas.append(corda_torcida(t2, k / 5 * math.tau + 0.5, 1.35, 0.185, 1.0, 0.46, 0.60))
    for k in range(3):   # cabos finos por cima
        corda_torcida(t2, k / 3 * math.tau + 1.1, 1.9, 0.20, 0.92, 0.12, 0.16, fora=1.06, seg=34, lados=5, sobra=2.6)
    for k, (a, c) in enumerate(((4, 13), (9, 20), (6, 17), (13, 24), (3, 11))):   # veios de seiva acesa correndo pelos cabos
        q = fendas[k][a:c]
        varrer(brilho, q, [(0.05, 0.05)] + [(0.24 + 0.1 * (i % 2), 0.16) for i in range(len(q) - 2)] + [(0.05, 0.05)], SEIVA, up=Z, perfil=redondo(4))
    # raízes: saem do casco, sobem e mergulham na água
    r_ = p["Raizes"]
    n = 13
    for k in range(n):
        a = AP + (k + 0.5) / n * math.tau
        da = ((a - AP + math.pi) % math.tau) - math.pi
        if abs(da) < 0.33:
            a += 0.2 * (1 if da > 0 else -1)
        d = V((math.cos(a), math.sin(a), 0))
        l = V((-d.y, d.x, 0)) * rng.uniform(-3, 3)
        comp = rng.uniform(8, 19)
        r0 = RI + 0.6
        p0 = d * (r0 - 1.0) + Z * rng.uniform(7, 11)
        pts = [p0, d * (r0 + 1.0) + Z * 4.4, d * (r0 + 3.2) + Z * 2.2 + l * 0.2, d * (r0 + comp * 0.5) + l * 0.6 + Z * (chao(*(d * (r0 + comp * 0.5) + l * 0.6).xy) + 1.0 + 1.6 * (k % 2)),
               d * (r0 + comp * 0.8) + l + Z * (chao(*(d * (r0 + comp * 0.8) + l).xy) + 0.4), d * (r0 + comp) + l * 1.2 + Z * (chao(*(d * (r0 + comp) + l * 1.2).xy) - 1.2)]
        e = rng.uniform(1.1, 1.7)
        tronco(r_, pts, [e * 0.7, e * 1.15, e, e * 0.72, e * 0.5, e * 0.25], casca, 8, torce=0.2)
        if k % 2 == 0:
            q = pts[3]
            m2 = q + V((d.x * 3 + rng.uniform(-3, 3), d.y * 3 + rng.uniform(-3, 3), 0))
            tronco(r_, [pts[2], q.lerp(m2, 0.4) + Z * 0.6, V((m2.x, m2.y, chao(m2.x, m2.y) - 0.6))], [e * 0.55, e * 0.42, e * 0.2], casca, 6)
    # moldura viva da porta: duas raízes que se abraçam em cima
    mp = R(math.degrees(AP) + 90, "Z")
    yb = -(RI + 1.7)
    for s in (-1, 1):
        tronco(r_, [mp @ V((s * 3.6, yb - 0.9, -0.4)), mp @ V((s * 3.15, yb - 0.4, 3.4)), mp @ V((s * 3.0, yb + 0.1, 6.6)), mp @ V((s * 1.7, yb + 0.6, 9.2)), mp @ V((-s * 0.8, yb + 0.9, 10.6)), mp @ V((-s * 2.8, yb + 1.0, 12.4))],
               [1.0, 0.85, 0.8, 0.75, 0.6, 0.3], casca, 8, torce=0.25)
    # ============================================================ galhos e copa
    g = p["Galhos"]
    copas, linhas = [], {}
    galhos = [(0.52, 200, 23, 1.5, 2.1), (0.60, 20, 17, 7, 1.7), (0.66, 290, 17, 6, 1.6), (0.72, 110, 18, 7, 1.6), (0.80, 330, 15, 7, 1.3), (0.84, 215, 16, 8, 1.3), (0.92, 60, 13, 8, 1.1), (0.97, 160, 12, 7, 1.0), (1.0, 270, 9, 9, 0.9)]
    for i, (t, az, comp, sobe, e) in enumerate(galhos):
        c, r = eixo(t)
        a = math.radians(az)
        d = V((math.cos(a), math.sin(a), 0))
        l = V((-d.y, d.x, 0)) * rng.choice((-1, 1)) * comp * 0.16
        pts = [c, c + d * comp * 0.28 + Z * sobe * 0.1 + l * 0.6, c + d * comp * 0.55 + Z * sobe * 0.35 + l, c + d * comp * 0.8 + Z * sobe * 0.75 + l * 0.4, c + d * comp + Z * sobe]
        tronco(g, pts, [e * 1.25, e, e * 0.78, e * 0.55, e * 0.3], casca, 7, torce=0.3)
        linhas[i] = pts
        if i == 0:
            copas.append((pts[-1] + Z * 1.2, 5.0))
            copas.append((pts[-1] + V((3.5, 3.0, 2.2)), 4.0))
            continue
        copas.append((pts[-1] + Z * 1.6, rng.uniform(7.0, 8.6)))
        copas.append((pts[3] + V((rng.uniform(-3, 3), rng.uniform(-3, 3), 3.0)), rng.uniform(5.2, 6.6)))
        q = pts[2]
        e2 = q + (d * 0.5 + V((-d.y, d.x, 0)) * rng.choice((-1, 1))) * comp * 0.42 + Z * sobe * 0.7
        tronco(g, [q, q.lerp(e2, 0.5) + Z * 0.6, e2], [e * 0.6, e * 0.42, e * 0.2], casca, 6)
        copas.append((e2 + Z * 1.2, rng.uniform(5.2, 6.6)))
        for s_ in (-1, 1):   # a copa se espalha dos dois lados da ponta do galho
            copas.append((pts[-1] + V((-d.y, d.x, 0)) * s_ * rng.uniform(5.5, 7.5) - d * 2.0 + Z * rng.uniform(-0.6, 2.4), rng.uniform(5.0, 6.8)))
    copas.append((ESPINHA[-1] + Z * 4.0, 9.0))
    for k in range(6):
        a = k / 6 * math.tau + 0.4
        copas.append((ESPINHA[-1] + V((math.cos(a) * 8.6, math.sin(a) * 8.6, 0.6 + 1.2 * (k % 2))), rng.uniform(5.6, 7.0)))
    fo = [p["Copa"], p["CopaMeio"], p["CopaAlta"]]
    copas.sort(key=lambda q: q[0].z)
    for i, (c, r) in enumerate(copas):
        cr = mix(ROXO, ROSA, min(1, max(0, (c.z - 36) / 30 + rng.uniform(-0.18, 0.18))))
        copa(fo[min(2, i * 3 // len(copas))], c, r, cr, 44, 0.62, 2.3)
    # cachos pendentes de flor
    for k in range(60):
        c, r = rng.choice(copas)
        a, f = rng.uniform(0, math.tau), rng.uniform(0.3, 0.9)
        q = c + V((math.cos(a) * r * f, math.sin(a) * r * f, -r * 0.62 * math.sqrt(1 - f * f) * 0.95))
        comp = rng.uniform(2.5, 6.5)
        corda_pts(fo[k % 3], [q + Z * 0.5, q - Z * comp], 0.06, (0.40, 0.34, 0.30), lados=3)
        for j in range(int(comp / 0.9)):
            folhinha(fo[k % 3], q - Z * (0.6 + j * 0.9), (rng.gauss(0, 1), rng.gauss(0, 1), 0.2), 0.95 * (1 - 0.09 * j), mix(ROSA, (0.92, 0.72, 0.80), rng.random()), rng.uniform(0, 360))
    # ============================================================ a fruta deste ano, no galho baixo, sobre a poça
    ps = p["Fruta"]
    c, r = eixo(0.52)
    d = V((math.cos(math.radians(200)), math.sin(math.radians(200)), 0))
    gx = V((-13.4, -9.4, 27.4))
    # o galho da oferenda: comprido e curvado para baixo com o peso
    b0, _ = eixo(0.36)
    pf = [b0, V((-3, -5.5, 26.0)), V((-10, -11, 26.6)), V((-17.5, -15.5, 24.0)), V((-22.5, -18.2, 20.2)), V((-24.2, -19.0, 17.6))]
    tronco(g, pf, [1.9, 1.5, 1.15, 0.8, 0.5, 0.26], casca, 8, torce=0.25)
    for q, dd in ((pf[3], V((-3.5, 2.5, 2.4))), (pf[4], V((-3.2, -2.4, 2.0))), (pf[2], V((-2, -5, 3.4)))):
        tronco(g, [q, q + dd * 0.5 + Z * 0.4, q + dd], [0.45, 0.32, 0.12], casca, 5)
        copa(fo[0], q + dd + Z * 0.8, rng.uniform(2.6, 3.4), ROSA, 26, 0.66, 1.5)
    fz = 13.0
    varrer(g, [pf[-1] + V((0.4, 0.2, 1.0)), pf[-1], V((-24.2, -19.0, fz + 4.2))], [(0.5, 0.5), (0.4, 0.4), (0.42, 0.42)], CASCA_CL, up=X_, perfil=redondo(6))
    fruta(ps, brilho, T((-24.2, -19.0, fz)), 1.5)
    luzes.append(V((-24.2, -19.0, fz - 7.5)))
    # luz da fruta na poça: anel de pedras com velas e vitórias-régias
    for k in range(13):
        a = k / 13 * math.tau
        q = V((-24 + 8.2 * math.cos(a), -19 + 7.6 * math.sin(a), 0))
        q.z = chao(q.x, q.y) + 0.2
        rochedo(ps, q, (rng.uniform(0.9, 1.5),) * 3, ROCHA, sub=1, musgo=MUSGO)
        if k % 3 == 0:
            velinha(ps, brilho, q + Z * 0.95, 0.8, 0.16)
    for k in range(7):
        q = V((-24 + rng.gauss(0, 3), -19 + rng.gauss(0, 2.8), MAR + 0.16))
        rr = rng.uniform(0.7, 1.3)
        adicionar(ps, [q] + [q + V((math.cos(a) * rr, math.sin(a) * rr, 0.04)) for a in [0.3 + i * 0.59 for i in range(11)]], [(0, i, i + 1) for i in range(1, 11)], tom((0.34, 0.52, 0.34), rng.uniform(0.85, 1.15)), fora=False)
    pendurados(p, brilho, luzes, (pf[1:5], linhas[1], linhas[2]))
    oco(p, brilho, luzes, mp, yb)
    volta(p, brilho, luzes, mp, yb)
    mar(p, MAR)
    return dict(titulo="Árvore Torta", historia=HIST,
                medidas="69 de altura, copa de 60 de largura, tronco de 22 na base; o galho da fruta fica a 12 do chão",
                porta="abertura viva no tronco: 5,4 x 8,5 studs, sem folha",
                interior="o oco, com 17 de diâmetro: 24 potes com os caroços e os nomes, o gancho vazio, bancos de raiz e a seiva acesa nas paredes",
                cam=dict(frente=((-78, -96, 27), (1, -4, 35.5)), tras=((90, 80, 42), (3, -2, 36)), detalhe=((-29, -57, 8.5), (-15.5, -14, 13.5)),
                         pendurados=((14, -48, 15), (5.5, -9, 19)), porta=(tuple(mp @ V((-6, yb - 21, 8.4))), tuple(mp @ V((-0.4, yb, 6.6)))),
                         dentro=(tuple(mp @ V((1.4, -RI + 0.6, PZ + 5.6))), tuple(mp @ V((-0.6, 5, PZ + 4.3))))),
                lentes=dict(frente=29, tras=29, detalhe=30, pendurados=26, porta=26, dentro=14),
                nomes_vistas=dict(detalhe="a fruta deste ano", pendurados="o que ninguém vai usar mais", porta="o aviso e as respostas", dentro="os caroços, um pote por nome"),
                corte=None, chao=None, boneco=tuple(no_chao(*(mp @ V((5.4, yb - 6.5, 0))).xy)))


def pendurados(p, brilho, luzes, linhas):
    """Remos, boias, coletes, nadadeiras e máscaras pendurados por quem não pode mais nadar."""
    b = p["Pendurados"]
    from lote2_acampamento import bota
    pontos = []
    for pts, f0, f1, n in ((linhas[0], 0.10, 0.92, 7), (linhas[1], 0.42, 0.98, 6), (linhas[2], 0.40, 0.98, 6)):
        for k in range(n):   # pontos do próprio galho
            f = (f0 + (f1 - f0) * k / (n - 1)) * (len(pts) - 1)
            i = min(int(f), len(pts) - 2)
            pontos.append(pts[i].lerp(pts[i + 1], f - i))
    for k, q in enumerate(pontos):
        comp = rng.uniform(4.0, 8.5) if q.z < 28 else rng.uniform(7, 16)
        e = q - Z * comp
        e.z = max(e.z, 9.4)
        aro(b, 0.95 if q.z > 28 else 1.0, 0.1, CORDA, T(q) @ R(rng.uniform(0, 180), "Z") @ R(90, "X"), n1=9)
        corda_pts(b, [q - Z * 0.6, (q + e) / 2 + V((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 0)), e], 0.09, lados=4)
        m = T(e) @ R(rng.uniform(0, 360), "Z")
        t = k % 7
        if t == 0:      # remo
            m = m @ R(rng.uniform(-10, 10), "X")
            cilindro(b, (0, 0, 0.3), (0, 0, -5.4), 0.13, 0.13, MAD_CL, 6, m)
            varrer(b, [(0, 0, -5.2), (0, 0, -6.2), (0, 0, -7.6), (0, 0, -8.0)], [(0.3, 0.12), (0.95, 0.12), (0.9, 0.1), (0.5, 0.08)], rng.choice((PANO_VERM, (0.30, 0.50, 0.56), OURO)), up=Y_, m=m)
        elif t in (1, 5):    # boia salva-vidas
            for j in range(6):
                a0 = j / 6 * math.tau
                pts = [V((1.25 * math.cos(a0 + i * 0.21), 0, -1.4 + 1.25 * math.sin(a0 + i * 0.21))) for i in range(6)]
                varrer(b, pts, (0.62, 0.62), OSSO if j % 2 else (PANO_VERM if t == 1 else (0.28, 0.46, 0.54)), up=Y_, m=m, perfil=redondo(7), tampas=False)
        elif t == 2:    # par de nadadeiras de couro
            for s in (-0.4, 0.4):
                varrer(b, [(s, 0, 0), (s, 0.05, -0.8), (s * 1.5, 0.25, -2.0), (s * 1.8, 0.4, -2.8)], [(0.5, 0.42), (0.6, 0.4), (1.15, 0.14), (1.3, 0.08)], (0.26, 0.42, 0.36), up=Y_, m=m)
        elif t == 3:    # colete de cortiça
            for s in (-1, 1):
                for j in range(3):
                    cubo(b, (s * 0.62, 0.22, -0.8 - j * 0.72), (1.0, 0.34, 0.62), tom((0.74, 0.54, 0.34), rng.uniform(0.9, 1.1)), m)
                    cubo(b, (s * 0.62, -0.22, -0.8 - j * 0.72), (1.0, 0.34, 0.62), tom((0.74, 0.54, 0.34), rng.uniform(0.9, 1.1)), m)
                varrer(b, [(s * 0.62, 0.3, -0.5), (s * 0.4, 0, 0.1), (s * 0.62, -0.3, -0.5)], (0.26, 0.08), OSSO, up=X_, m=m, perfil=QUAD)
            for z in (-1.15, -1.9):
                aro(b, 1.0, 0.07, OSSO, m @ T((0, 0, z)) @ E(1.15, 0.46, 1), n1=10)
        elif t == 4:    # boia de vidro na rede
            bola(b, (0, 0, -1.0), 0.85, (0.36, 0.60, 0.56), m, lados=9)
            for g in (0, 60, 120):
                aro(b, 0.89, 0.05, CORDA, m @ T((0, 0, -1.0)) @ R(g, "Z") @ R(90, "X"), n1=12)
        else:           # botas de mergulho amarradas pelo cadarço
            for s in (-0.36, 0.36):
                bota(b, m @ T((s, 0, -2.4 - 0.5 * (s > 0))) @ R(24 * s, "Y"))
                corda_pts(b, [m @ V((0, 0, 0)), m @ V((s, 0, -0.9 - 0.5 * (s > 0)))], 0.05, lados=3)
        if k % 3 == 0:  # etiqueta com nome
            cubo(b, m @ V((0.3, 0.2, -0.2)), (0.7, 0.05, 0.4), PAPEL)


def oco(p, brilho, luzes, mp, yb):
    b = p["Interior"]
    # chão de terra batida e tábuas em leque
    torno(b, [(RI + 0.9, PZ - 1.2), (RI + 0.9, PZ - 0.1), (0.01, PZ)], 26, (0.40, 0.31, 0.22))
    for k in range(5):
        y = -RI - 1.2 + k * 1.3
        tabua(b, (-2.4, y, PZ + 0.08), (2.4, y, PZ + 0.08), 1.2, 0.2, tom(MAD_V, rng.uniform(0.85, 1.1)), m=mp, quebra=(0.3, 0.3), pregos=True)
    superficie(b, lambda u, v: mp @ V(((u - 0.5) * 2 * 3.6 * math.sin(math.pi * min(max(v, 0.03), 0.97)) ** 0.5, -1.8 + 7.2 * v, PZ + 0.12 + 0.03 * math.sin(u * 14))), 7, 9, lambda u, v: ROXO if min(u, 1 - u) > 0.2 and 0.12 < v < 0.88 else OURO, esp=0.05)
    # prateleiras em anel, encaixadas na parede: um pote por nome
    nomes = ["IVO", "MARA", "ZECA", "LIA", "TITO", "RUTH", "NEI", "ALBA", "CAIO", "DUDA", "ELI", "FLOR", "GIL", "HUGO", "INÊS", "JUCA", "KIKO", "LEDA", "MEL", "NOÉ", "OTTO", "PAZ", "RITA", "SOL"]
    i = 0
    for z in (3.0, 5.6):
        for k in range(12):
            a = math.radians(90 + (k - 5.5) * 17.5)
            d = V((math.cos(a), math.sin(a), 0))
            l = V((-d.y, d.x, 0))
            c = d * (RI - 1.15) + Z * (PZ + z)
            m = mp @ T(c) @ Matrix((-l, d, Z)).transposed().to_4x4()     # x ao longo da parede, y para fora
            tabua(b, (-1.2, 0.1, 0), (1.2, 0.1, 0), 1.7, 0.2, tom(MAD_CL, rng.uniform(0.8, 1.05)), m=m)
            if k % 3 == 0:
                barra(b, (0, 0.75, -0.9), (0, -0.4, -0.08), 0.2, 0.2, MAD_ESC, up=X_, m=m)
            torno(b, [(0.44, 0.1), (0.5, 0.2), (0.5, 1.15), (0.34, 1.35), (0.38, 1.5), (0.01, 1.52)], 9, [(0.60, 0.74, 0.72)] * 3 + [(0.62, 0.46, 0.28)] * 2, m)
            cc = rng.choice((SEIVA, (0.92, 0.74, 0.36), (0.80, 0.42, 0.60), (0.50, 0.66, 0.92)))
            torno(brilho, [(0.02, 1.62), (0.22, 1.86), (0.26, 2.06), (0.02, 2.4)], 6, cc, m)
            cubo(b, (0, -0.52, 0.66), (0.96, 0.05, 0.42), PAPEL, m)
            letreiro(b, nomes[i], 0.27, (0.2, 0.13, 0.1), m @ parede((0, -0.56, 0.66), (0, -1, 0)), esp=0.02)
            i += 1
    # altar de raiz no fundo, com o gancho vazio e o pote sem nome
    for s in (-1, 1):
        tronco(b, [mp @ V((s * 2.4, RI - 2.4, PZ - 0.4)), mp @ V((s * 1.7, RI - 2.9, PZ + 1.2)), mp @ V((s * 0.5, RI - 2.9, PZ + 2.0)), mp @ V((-s * 1.2, RI - 2.6, PZ + 2.2))], [0.7, 0.55, 0.5, 0.3], casca, 7, torce=0.3)
    torno(b, [(1.3, PZ + 2.2), (1.6, PZ + 2.4), (1.55, PZ + 2.6), (0.01, PZ + 2.6)], 12, CASCA_CL, mp @ T((0, RI - 3.0, 0)))
    torno(b, [(0.5, 0), (0.58, 0.12), (0.58, 1.2), (0.4, 1.45)], 10, (0.66, 0.80, 0.78), mp @ T((0, RI - 3.0, PZ + 2.6)))
    cubo(b, (0, RI - 3.62, PZ + 3.2), (0.9, 0.05, 0.62), PAPEL, mp)
    letreiro(b, "?", 0.5, (0.72, 0.18, 0.13), mp @ parede((0, RI - 3.66, PZ + 3.2), (0, -1, 0)), esp=0.03)
    corda_pts(b, [mp @ V((0, RI - 3.4, PZ + 12)), mp @ V((0.05, RI - 3.4, PZ + 7.8))], 0.1)
    varrer(b, [(0, RI - 3.4, PZ + 7.9), (0, RI - 3.4, PZ + 7.2), (0.42, RI - 3.4, PZ + 6.7), (0.8, RI - 3.4, PZ + 7.0), (0.82, RI - 3.4, PZ + 7.4)], [(0.2, 0.2), (0.22, 0.22), (0.24, 0.24), (0.18, 0.18), (0.04, 0.04)], LATAO, up=Y_, m=mp, perfil=redondo(6))
    placa_madeira(b, mp @ parede((0, RI - 2.3, PZ + 9.3), (0, -1, -0.12), giro=-2), [("A PRÓXIMA", 0.5, None)], 4.2, 1.1, tabuas=1)
    for s in (-1, 1):
        vela(b, brilho, (s * 1.05, RI - 3.3, PZ + 2.6), 0.9, 0.18, m=mp, luzes=luzes if s > 0 else None)
    # banco de raiz e livro de visitas de um lado; moringa e tigela do outro
    for s in (-1, 1):
        mb = mp @ R(s * 62, "Z") @ T((0, RI - 3.9, 0)) if False else mp @ T((s * 5.6, -2.0, 0))
        tronco(b, [mb @ V((-0.4 * s, -2.6, PZ + 0.8)), mb @ V((0.3 * s, 0, PZ + 1.1)), mb @ V((-0.3 * s, 2.6, PZ + 0.8))], [0.8, 1.0, 0.75], casca, 8, nos=0.06)
    mt = mp @ T((-3.7, -0.4, PZ))
    torno(b, [(0.9, 0), (0.75, 0.3), (0.7, 1.7), (1.0, 2.0), (0.01, 2.05)], 9, CASCA_CL, mt)
    for s in (-1, 1):
        superficie(b, lambda u, v: V((s * u * 0.8, (v - 0.5) * 1.1, 2.12 + 0.12 * math.sin(min(u * 2.2, 1.57)) * (1 - u * 0.6))), 3, 2, PAPEL, esp=0.08, m=mt)
    torno(b, [(0.5, 0), (0.85, 0.5), (0.8, 1.3), (0.3, 1.7), (0.34, 2.0), (0.2, 2.0)], 9, (0.66, 0.38, 0.26), mp @ T((4.2, 1.6, PZ)))
    # luz: a própria seiva escorrendo por dentro e o lampião
    for k in range(5):
        a = math.radians(90 + (k - 2) * 46 + 12)
        pts = []
        for j in range(6):
            z = PZ + 7.4 + j * 1.25
            r = RI - 0.5 - 2.9 * ((z + 0.6) / 15.4) ** 1.6
            aa = a + 0.10 * math.sin(j * 1.4 + k)
            pts.append(mp @ V((math.cos(aa) * r, math.sin(aa) * r, z)))
        varrer(brilho, pts, [(0.06, 0.06), (0.22, 0.16), (0.26, 0.2), (0.24, 0.18), (0.18, 0.14), (0.04, 0.04)], SEIVA, up=X_, perfil=redondo(4))
    lampiao(b, brilho, (-2.8, -3.6, PZ + 7.0), m=mp, luzes=luzes)
    corda_pts(b, [mp @ V((-2.8, -3.6, PZ + 9.2)), mp @ V((-2.6, -3.4, PZ + 12))], 0.07, lados=3)
    luzes.append(mp @ V((0, 0.5, PZ + 6.4)))
    # riscos no tronco: altura de quem voltou? contagem dos anos
    for k in range(24):
        x = 4.0 + (k % 6) * 0.3
        a = math.radians(-38 + (k // 6) * 3)
    # teto do oco: fecha com raízes cruzadas
    torno(b, [(RI - 1.6, PZ + 12.4), (3.4, PZ + 14.2), (0.01, PZ + 14.6)], 16, tom(CASCA, 0.7), T((0.9, 0.3, 0)))


def volta(p, brilho, luzes, mp, yb):
    """Aviso com respostas, botas em fila, trapiche, cogumelos, mata em volta."""
    b = p["Aderecos"]
    from lote2_acampamento import bota
    from lote2_naufragio import bote
    # o aviso oficial e as respostas de quem comeu
    q = mp @ V((-9.0, yb - 5.0, 0))
    q.z = chao(q.x, q.y)
    ma = T(q) @ mp @ R(-8, "Z")
    for s in (-1, 1):
        barra(b, (s * 2.4, 0, -1), (s * 2.4, 0, 6.6), 0.5, 0.5, MAD_ESC, up=X_, m=ma)
    placa_madeira(b, ma @ parede((0, -0.35, 5.2), (0, -1, 0)), [("QUEM COMER", 0.66, None), ("NÃO NADA MAIS", 0.58, None)], 7.2, 2.4, passo=1.0)
    placa_madeira(b, ma @ parede((-0.5, -0.4, 3.2), (0, -1, 0), giro=-3), [("VALEU A PENA", 0.40, (0.24, 0.42, 0.24))], 4.4, 0.9, cor=MAD_V, tabuas=1)
    placa_madeira(b, ma @ parede((0.4, -0.45, 2.15), (0, -1, 0), giro=2), [("NÃO VALEU", 0.40, (0.60, 0.16, 0.12))], 3.8, 0.9, cor=MAD_V, tabuas=1)
    placa_madeira(b, ma @ parede((-0.3, -0.4, 1.1), (0, -1, 0), giro=-1), [("ALGUÉM VIU MEU BOTE?", 0.27, None)], 4.6, 0.8, cor=MAD, tabuas=1)
    # botas em fila dos dois lados do caminho: quem entrou com elas saiu sem
    for k in range(9):
        for s in (-1, 1):
            if (k * 3 + s) % 5 == 0:
                continue
            c = mp @ V((s * (3.7 + 0.12 * k), yb - 2.6 - k * 1.75, 0))
            c.z = chao(c.x, c.y)
            for j in (-0.36, 0.36):
                bota(b, T(c) @ mp @ R(180 + rng.uniform(-20, 20), "Z") @ T((j, 0, 0.05)))
    # caminho de rodelas de tronco
    for k in range(9):
        c = mp @ V((rng.uniform(-0.5, 0.5), yb - 1.4 - k * 2.15, 0))
        c.z = chao(c.x, c.y)
        torno(b, [(1.2, -0.3), (1.25, 0.16), (1.1, 0.24), (0.01, 0.26)], 10, [CASCA, CASCA, CASCA_CL], T(c) @ R(rng.uniform(0, 90), "Z"))
    # trapiche com o bote de quem não pode mais remar
    e0 = mp @ V((0.4, yb - 20.5, 0))
    d = (mp.to_3x3() @ V((0, -1, 0))).normalized()
    l = V((-d.y, d.x, 0))
    for k in range(9):
        c = e0 + d * (k * 1.25) + Z * 0.7
        tabua(b, c - l * 2.2, c + l * 2.2, 1.15, 0.24, tom(MAD_V, rng.uniform(0.82, 1.12)), quebra=(0.3, 0.4), pregos=True)
    for k in range(3):
        for s in (-1.9, 1.9):
            c = e0 + d * (0.6 + k * 4.6) + l * s
            cilindro(b, V((c.x, c.y, -5)), V((c.x, c.y, 2.0 + 0.8 * (k == 2))), 0.36, 0.32, MAD_ESC, 7)
    qb = e0 + d * 8 + l * 5.4
    bote(b, T((qb.x, qb.y, MAR + 0.1)) @ R(math.degrees(math.atan2(d.y, d.x)) + 6, "Z") @ R(3, "X"), comp=12, faixa=ROXO)
    corda(b, e0 + d * 9.8 + l * 1.9 + Z * 1.9, V((qb.x, qb.y, 0)) + d * 5.2 + Z * 0.8, queda=0.6, r=0.1)
    lampiao(b, brilho, e0 + d * 9.8 - l * 1.9 + Z * 2.9, luzes=luzes)
    # flores caídas, cogumelos que brilham, samambaias, mata
    v = p["Verde"]
    for k in range(150):
        a, r = rng.uniform(0, math.tau), rng.uniform(12, 31)
        x, y = math.cos(a) * r, math.sin(a) * r
        z = chao(x, y)
        folhinha(v, V((x, y, max(z, MAR) + 0.14)), (0, 0, 1), rng.uniform(0.6, 1.1), mix(ROSA, (0.90, 0.68, 0.78), rng.random()), rng.uniform(0, 360))
    for k in range(52):
        a, r = rng.uniform(0, math.tau), rng.uniform(13, 32)
        x, y = math.cos(a) * r, math.sin(a) * r
        lo = mp.inverted() @ V((x, y, 0))
        if chao(x, y) < MAR + 0.4 or (abs(lo.x) < 5.5 and lo.y < 0) or (abs(lo.x + 9) < 5 and yb - 12 < lo.y < yb) or math.hypot(x + 24, y + 19) < 10:
            continue
        q = no_chao(x, y, -0.1)
        if k % 3 == 0:
            samambaia(v, q, rng.uniform(2.0, 3.6), cor=(0.30, 0.44, 0.28))
        elif k % 3 == 1:
            capim(v, q, rng.uniform(1.4, 2.8), 8, (0.44, 0.50, 0.30))
        else:
            for j in range(3):
                c = q + V((rng.uniform(-1, 1), rng.uniform(-1, 1), 0))
                e = rng.uniform(0.7, 1.7)
                torno(v, [(0.16 * e, 0), (0.12 * e, 0.6 * e)], 6, OSSO, T(c))
                torno(brilho, [(0.16 * e, 0.5 * e), (0.55 * e, 0.56 * e), (0.4 * e, 0.86 * e), (0.01, 1.02 * e)], 8, tom(SEIVA, 0.8), T(c))
    for k in range(9):  # orelhas-de-pau no tronco
        a = rng.uniform(0, math.tau)
        z = rng.uniform(3, 12)
        q = V((math.cos(a), math.sin(a), 0))
        if abs(((a - math.radians(-104) + math.pi) % math.tau) - math.pi) < 0.5:
            continue
        torno(v, [(0.4, -0.1), (1.3, 0), (1.1, 0.24), (0.01, 0.34)], 9, (0.78, 0.58, 0.42), T(q * (RI + 1.6 - 0.2 * z * 0.6) + Z * z))
    for k in range(9):
        a = rng.uniform(0, math.tau)
        hera(v, [V((math.cos(a + 0.05 * i) * (RI + 2.0 - 0.05 * i * i), math.sin(a + 0.05 * i) * (RI + 2.0 - 0.05 * i * i), 1.5 + i * 1.6)) for i in range(6)], (math.cos(a), math.sin(a), 0.1), 2.0, 1.0, (0.36, 0.46, 0.28)) if abs(((a - math.radians(-104) + math.pi) % math.tau) - math.pi) > 0.6 else None
    for x, y, r in ((-46, 14, 4), (44, -26, 4.4), (40, 34, 4), (-20, 44, 3.6), (28, -46, 3.4)):
        rochedo(p["Rochedos"], V((x, y, chao(x, y) + r * 0.35)), (r, r * 0.8, r * 1.1), ROCHA, sub=2, mare=MAR, musgo=MUSGO, estratos=4)
    for q, g in ((V((-13, -12.6, 27.4)), 210), (V((-38, -20, 40)), 40), (V((36, -28, 52)), 190)):
        gaivota(v, q, g, voando=q.x != -13)
