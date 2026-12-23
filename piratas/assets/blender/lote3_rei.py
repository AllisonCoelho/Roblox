"""Marco do lote 3: o Rei sem Cabeça, a estátua que mandava o mar parar, e a cabeça onde mora o arauto."""
from lote3_base import *
from lote2_naufragio import bote

HIST = ("O rei da cidade mandou erguer a própria estátua de mão levantada, dando uma ordem ao mar: pare. Na outra mão, o decreto. "
        "Na Grande Quebra o mar não obedeceu e a cidade caiu inteira, com o rei e tudo. Quem sobrou amarrou cordas no pescoço da "
        "estátua e puxou até a cabeça rolar. O antigo arauto, que passou a vida gritando as ordens do rei, ficou sem casa e sem "
        "patrão. Hoje mora dentro da cabeça e, toda noite, lê um decreto pela boca do rei, numa corneta. O mar continua não obedecendo.")
MAR = 0.0
SP = Vector((16, 10, 0))
AZ = 200.0
Z0 = 17.0                       # pés da estátua
BR = MARMORE
PC = Vector((-46, 8, 7.2))    # centro da cabeça caída

# (z a partir dos pés, frente, costas, meia largura, dobra)
CORPO = [(0, 11.4, 12.4, 14.8, 1.15), (3, 10.8, 11.8, 14.2, 1.1), (14, 9.2, 9.8, 12.4, 0.95), (28, 7.8, 7.8, 10.4, 0.6), (37, 6.9, 6.7, 8.8, 0.3),
         (41, 7.0, 6.7, 9.0, 0.2), (50, 8.3, 7.0, 10.8, 0.12), (58, 8.0, 6.8, 12.2, 0.1), (63.5, 6.6, 6.0, 11.6, 0.06), (67, 5.2, 5.0, 8.0, 0.0), (69.5, 4.6, 4.7, 5.2, 0.0), (74, 4.5, 4.6, 4.8, 0.0)]
# cabeça: (z, frente, costas, meia largura) — rosto em +X, topo em +Z
CAB = [(-13, 4.6, -7.0, 5.6), (-10.4, 4.6, -6.9, 5.5), (-8.8, 6.2, -6.9, 5.7), (-7.6, 8.7, -7.1, 6.3), (-5, 9.5, -7.8, 7.5), (-2, 9.3, -8.7, 8.2), (1, 8.9, -9.5, 8.6),
       (3.6, 9.4, -9.7, 8.6), (7, 8.5, -9.2, 8.0), (10, 5.8, -6.8, 5.8), (11.9, 1.6, -2.8, 2.0)]


def tabela(tab, z):
    for a, b in zip(tab, tab[1:]):
        if z <= b[0]:
            f = max(0.0, (z - a[0]) / (b[0] - a[0]))
            f = f * f * (3 - 2 * f) * 0.5 + f * 0.5
            return [a[i] + (b[i] - a[i]) * f for i in range(1, len(a))]
    return list(tab[-1][1:])


def manto(z, a, extra=0.0):
    """Superfície do manto: a = 0 na frente, + para a esquerda do rei. Dobras fundas embaixo, lisas no peito."""
    xf, xb, ry, amp = tabela(CORPO, z)
    c, s = math.cos(a), math.sin(a)
    rx = xf if c > 0 else xb
    k = 15
    fase = a * k + 0.9 * math.sin(z * 0.06 + a * 2) + 0.5 * math.sin(a * 5)
    dob = (abs(math.sin(fase / 2)) ** 0.7 - 0.6) * amp * 1.9
    r = math.hypot(rx * c, ry * s)
    f = 1 + (dob + extra) / r
    return Vector((rx * c * f, ry * s * f, Z0 + z))


def rosto(z, a):
    """Superfície de fora da cabeça, com órbitas, maçãs e têmporas."""
    xf, xb, ry = tabela(CAB, z)
    c, s = math.cos(a), math.sin(a)
    e = 0.86
    x = (xf if c > 0 else -xb) * math.copysign(abs(c) ** e, c)
    y = ry * math.copysign(abs(s) ** e, s)
    if c > 0:
        for lado in (-1, 1):
            g = math.exp(-((y - lado * 3.7) / 1.9) ** 2 - ((z - 1.5) / 1.35) ** 2)
            x -= 1.5 * g
            x += 0.7 * math.exp(-((y - lado * 4.7) / 1.6) ** 2 - ((z + 1.9) / 1.4) ** 2)
        x += 0.5 * math.exp(-(y / 3.5) ** 2 - ((z - 3.9) / 1.0) ** 2)
        x -= 0.5 * math.exp(-((abs(y) - 5.0) / 1.5) ** 2 - ((z + 4.6) / 1.6) ** 2)
    return Vector((x, y, z))


def cor_estatua(m, base=BR):
    """Mármore velho: escorridos de chuva na vertical, musgo e a faixa da maré."""
    def f(i, p, n):
        w = m @ p if m is not None else p
        c = tom(base, 1 + 0.07 * ruido(w.x * 0.2, w.y * 0.2, w.z * 0.1))
        esc = ruido(w.x * 0.55, w.y * 0.55, w.z * 0.03)
        if esc > 0.12:
            c = mix(c, (0.42, 0.44, 0.36), min(0.62, (esc - 0.12) * 1.8))
        if n.z > 0.55 and ruido(w.x * 0.3, w.y * 0.3, 3.0) > -0.1:
            c = mix(c, LIMO, 0.42)
        return c
    return f


def ouro_gasto(p):
    return mix(OURO, tom(BR, 0.85), suave(-0.1, 0.35, ruido(p.x * 0.5, p.y * 0.5, p.z * 0.5)))


def chao(x, y):
    """Banco de areia da cabeça, praça afundada da estátua e o fundo."""
    z = -7.5 + 1.2 * ruido(x * 0.03, y * 0.03)
    d = math.hypot((x - PC.x + 2) / 27, (y - PC.y - 7) / 36) + 0.10 * ruido(x * 0.06, y * 0.06)
    z = max(z, 1.9 - 9.5 * suave(0.45, 1.3, d) + 0.35 * ruido(x * 0.12, y * 0.12))
    e = math.hypot(x - SP.x, y - SP.y) / 40 + 0.08 * ruido(x * 0.05, y * 0.05 + 4)
    return max(z, -1.5 - 6 * suave(0.7, 1.25, e))


def rei(p, brilho, luzes):
    ms = T(SP) @ R(AZ, "Z")
    # ============================================================ chão: areia, fundo e a praça afundada
    def cor(x, y, z, inc):
        c = tom(AREIA, 0.98 + 0.12 * ruido(x * 0.1, y * 0.1))
        c = mix(c, AREIA_MOLHADA, suave(1.2, 0.2, z))
        return mix(c, (0.34, 0.47, 0.44), suave(-0.6, -5.5, z))
    terreno(p["Areia"], chao, cor, -100, 84, -84, 84, 74, 66)
    b = p["Praca"]
    lajes(b, SP.x - 36, SP.x + 34, SP.y - 34, SP.y + 34, lambda x, y: -1.15 + 0.5 * ruido(x * 0.06, y * 0.06), CALCARIO, (3.8, 6.2), 4.4,
          dentro=lambda x, y: 17 < math.hypot(x - SP.x, y - SP.y) < 33 + 4 * ruido(x * 0.1, y * 0.1), mare=MAR, afunda=0.5, falta=0.16)
    # ============================================================ pedestal com degraus, molduras e a inscrição riscada
    b = p["Pedestal"]
    for w, z0, z1 in ((38, -4, -0.6), (33, -0.6, 1.6), (28.5, 1.6, 3.6)):
        n = 9
        for lado in range(4):
            ml = ms @ R(90 * lado, "Z")
            for k in range(n):
                L = w / n
                cc = Vector((w / 2 - 2.0, -w / 2 + L * (k + 0.5), (z0 + z1) / 2))
                pedra_t(b, cc, (4.0, L - 0.08, z1 - z0 - 0.05), 0, velho(CALCARIO, ml @ cc, MAR, 0.4), ml)
        pedra_t(b, (0, 0, (z0 + z1) / 2 - 0.1), (w - 7, w - 7, z1 - z0), 0, velho(CALCARIO, SP, MAR), ms)
    PW, PZ0, PZ1 = 24.0, 3.6, 14.4
    for lado in range(4):
        ml = ms @ R(90 * lado, "Z")
        for f in range(5):
            z = PZ0 + (PZ1 - PZ0) * (f + 0.5) / 5
            n = 5 if f % 2 else 4
            for k in range(n):
                L = PW / n
                cc = Vector((PW / 2 - 1.2, -PW / 2 + L * (k + 0.5), z))
                pedra_t(b, cc, (2.4, L - 0.07, (PZ1 - PZ0) / 5 - 0.06), 0, velho(CALCARIO, ml @ cc, MAR, 0.4), ml)
        for z, s, h in ((PZ0 + 0.35, 1.0, 0.9), (PZ1 + 0.3, 0.9, 0.7), (PZ1 + 1.0, 1.7, 0.8)):
            pedra_t(b, (PW / 2 + s - 1.0, 0, z), (2.0, PW + s * 2, h), 0, velho(MARMORE, ml @ Vector((PW / 2, 0, z)), MAR, 0.3), ml)
    pedra_t(b, (0, 0, PZ1 + 0.7), (PW, PW, 1.6), 0, CALCARIO, ms)
    torno(b, [(15.5, PZ1 + 1.4), (15.8, PZ1 + 1.7), (15.8, PZ1 + 2.3), (15.2, Z0 + 0.05)], 36, cor_col(ms), ms)
    pl = ms @ parede((PW / 2 + 0.05, 0, 9.4), (1, 0, 0))
    varrer(b, [(-10.6, 0, 0.1), (10.6, 0, 0.1)], (8.0, 0.5), tom(MARMORE, 1.08), up=Z, m=pl, perfil=QUAD)
    for sx, sy, L, W_ in ((0, 4.1, 21.8, 0.6), (0, -4.1, 21.8, 0.6), (10.7, 0, 0.6, 8.6), (-10.7, 0, 0.6, 8.6)):
        cubo(b, (sx, sy, 0.3), (L, W_, 0.7), tom(MARMORE, 0.92), pl)
    letreiro(b, "EU SEGURO", 2.1, (0.24, 0.21, 0.17), pl @ T((0, 1.9, 0.36)), esp=0.2)
    letreiro(b, "O MAR", 2.1, (0.24, 0.21, 0.17), pl @ T((-3.2, -1.4, 0.36)), esp=0.2)
    letreiro(b, "NÃO SEGUROU", 1.25, (0.66, 0.16, 0.12), pl @ T((3.6, -2.7, 0.42)) @ R(7, "Z"), esp=0.12)
    for k in range(7):  # riscos em cima da frase
        x = rng.uniform(-8, 7)
        barra(b, pl @ Vector((x, 1.9 + rng.uniform(-1, 1), 0.5)), pl @ Vector((x + rng.uniform(2, 5), 1.9 + rng.uniform(-1, 1), 0.5)), 0.14, 0.08, (0.66, 0.16, 0.12), perfil=QUAD)
    for lado in range(4):
        ml = ms @ R(90 * lado, "Z")
        for k in range(7):
            q = ml @ Vector((PW / 2 + 0.1, rng.uniform(-11, 11), rng.uniform(3.8, 5.6)))
            cracas(b, q, ml.to_3x3() @ Vector((1, 0, 0)), 4, 1.0)
        for k in range(6):
            q = ml @ Vector((19.1, rng.uniform(-18, 18), -0.6))
            alga(b, q, ml.to_3x3() @ Vector((1, 0, 0)), rng.uniform(1.4, 2.8), 0.7)
        if lado in (1, 3, 2):
            hera(b, [ml @ q for q in ramo((PW / 2 + 0.1, rng.uniform(-8, 8), 3.8), 7, (0, 0, 1), (0, 1, 0), 1.6, 1.0)], ml.to_3x3() @ Vector((1, 0, 0)), 2.0, 1.0)
    # ============================================================ corpo: manto pregueado, túnica, barras douradas
    b = p["Manto"]
    zs = [0, 1.5, 4, 8, 13, 18, 23, 28, 32, 35, 37.5, 41, 45, 49, 53, 57, 60.5, 63.5, 65.5, 67, 68.5, 70, 72]
    N = 64
    aneis = [[manto(z, k / N * math.tau) for k in range(N)] for z in zs]
    ponta = [manto(74, k / N * math.tau) + Z * (1.4 * abs(math.sin(k * 0.9)) + rng.uniform(-0.6, 0.9)) for k in range(N)]
    secoes(b, aneis + [ponta], cor_estatua(ms), ms, tampas=(False, False), topo=0.2)
    adicionar(b, ponta + [Vector((0.4, -0.3, Z0 + 72.6))], [(k, (k + 1) % N, N) for k in range(N)], tom(BR, 1.18), ms, var=0.14)
    for lado in (-1, 1):  # barra do manto aberta na frente, com dourado gasto
        pts = [manto(z, lado * (0.34 - 0.10 * suave(0, 40, z) + 0.12 * suave(41, 62, z)), 0.5) for z in (0.3, 6, 12, 18, 24, 30, 36, 41, 47, 53, 58, 62)]
        nn = [Vector((1, lado * 0.3, 0))] * len(pts)
        varrer(b, pts, (1.5, 0.7), lambda i, k, q: ouro_gasto(q), up=nn, m=ms)
        for q in pts[1:-1]:
            bola(b, q + Vector((0.4, 0, 0)), 0.42, ouro_gasto(q), ms, lados=6)
    for k in range(-2, 3):  # pregas da túnica entre as barras
        pts = [manto(z, k * 0.085 * (1 - 0.25 * suave(0, 40, z)), 0.05 + 0.25 * (k % 2)) for z in (0.4, 9, 18, 27, 36)]
        varrer(b, pts, [(0.9, 0.9), (0.85, 0.9), (0.7, 0.8), (0.6, 0.7), (0.5, 0.5)], tom(BR, 0.94 + 0.05 * (k % 2)), up=[X_] * 5, m=ms, perfil=redondo(6))
    pts = [manto(38.6 - 1.2 * math.cos(a), a, 0.45) for a in [i / 40 * math.tau for i in range(41)]]
    varrer(b, pts, (0.9, 2.4), lambda i, k, q: tom(ouro_gasto(q), 0.92), up=Z, m=ms, tampas=False)
    mb = ms @ T(manto(37.6, 0, 1.0)) @ R(90, "Y")
    torno(b, [(2.5, 0), (2.7, 0.4), (2.3, 0.8), (1.9, 0.6), (0.01, 0.7)], 14, ouro_gasto(Vector((1, 1, 1))), mb)
    for k in range(3):  # emblema: três ondas
        varrer(b, [Vector((-0.9 + k * 0.9 + 0.4 * math.sin(i), -1.5 + i * 0.5, 0.95)) for i in range(7)], (0.3, 0.3), tom(OURO, 0.7), up=Z, m=mb, perfil=QUAD)
    # capa comprida, caindo por trás e pelos lados até o pedestal
    b = p["Capa"]

    def capa(u, v):
        a = math.radians(62 + 236 * u)
        z = 65.5 - 65.8 * v
        q = manto(max(z, 0), a)
        ab = 0.6 + 5.4 * v ** 1.6
        d = Vector((math.cos(a), math.sin(a), 0))
        ond = 1.15 * v * math.sin(u * 34 + 1.4 * math.sin(v * 3)) + 0.5 * v * math.sin(u * 71)
        q = q + d * (ab + ond)
        q.z = Z0 + z + 0.3 + (0.9 * v * v * math.sin(u * 23))
        return q
    superficie(b, capa, 56, 14, lambda u, v: mix(tom(BR, 0.90), (0.42, 0.44, 0.36), 0.55 * suave(0.05, 0.5, ruido(u * 26, v * 2.2))), esp=0.7, m=ms, var=0.05)
    varrer(b, [capa(i / 56, 1.0) + Z * 0.1 for i in range(57)], (0.9, 1.3), lambda i, k, q: ouro_gasto(q), up=Z, m=ms, perfil=QUAD)
    for lado, u0 in ((0, 0.0), (1, 1.0)):
        varrer(b, [capa(u0, j / 14) for j in range(15)], (1.2, 1.0), lambda i, k, q: ouro_gasto(q), up=X_, m=ms, perfil=QUAD)
    # gola de arminho, corrente e medalhão
    for k in range(34):
        a = k / 34 * math.tau
        for j, z in enumerate((61.8, 64.6)):
            q = manto(z, a + j * 0.09, 1.0)
            d = Vector((math.cos(a), math.sin(a), -0.75)).normalized()
            varrer(b, [q - d * 1.2, q + d * 0.3, q + d * 1.9], [(1.5, 1.0), (2.5, 1.7), (0.7, 0.5)], tom(BR, rng.uniform(1.02, 1.16)), up=Z, m=ms, perfil=redondo(6), jit=0.08)
            if k % 3 == j:
                varrer(b, [q + d * 0.2 + Vector((math.cos(a), math.sin(a), 0.4)) * 0.9, q + d * 1.4 + Vector((math.cos(a), math.sin(a), 0)) * 0.7], [(0.5, 0.3), (0.15, 0.15)], (0.26, 0.24, 0.21), up=Z, m=ms, perfil=QUAD)
    pts = [ms @ manto(62.5 - 13.5 * math.cos(a) ** 2 * (1 if abs(a) < 1.5 else 0), a, 1.5) for a in [math.radians(g) for g in range(-84, 85, 12)]]
    corrente(b, pts, 1.35, ouro_gasto(Vector((3, 0, 0))))
    mm_ = ms @ T(manto(46.6, 0, 1.4)) @ R(90, "Y")
    torno(b, [(2.6, 0), (2.8, 0.4), (2.4, 0.8), (0.01, 0.9)], 12, tom(OURO, 0.92), mm_)
    aro(b, 1.5, 0.22, tom(OURO, 0.7), mm_ @ T((0, 0, 0.9)), n1=14)
    # ============================================================ braços
    b = p["Bracos"]
    ce = cor_estatua(ms)

    def membro(pts, secs, perfil=12, corf=None, up=Z):
        """Varredura com a cor de pedra por face."""
        pts = [Vector(q) for q in pts]
        varrer(b, pts, secs, lambda i, k, q: (corf or ce)(0, q, Vector((0, 0, 1 if k in (2, 3) else 0))), perfil=redondo(perfil, 0.2), up=up, m=ms, var=0.05)
    zo = Z0 + 58.5
    # direito (-Y): estendido, manga larga caindo, palma aberta para o mar
    membro([(-0.5, -8.4, zo + 1), (3.5, -12.2, zo + 1.6), (9, -14.2, zo + 3.2), (15, -14.8, zo + 6.6), (19.5, -15, zo + 9.4)],
           [(9.4, 10.5), (10, 10.6), (9.4, 10.8), (9.6, 13.0), (10.6, 16.0)], 14)
    for k in range(7):  # dobras da manga
        f = k / 7
        q0 = Vector((-0.5, -8.4, zo + 1)).lerp(Vector((19.0, -15, zo + 9)), 0.25 + f * 0.7)
        rr = 4.6 + 3.2 * f
        aa = [math.radians(g) for g in range(200, 345, 24)]
        dx = Vector((0.86, -0.1, 0.5)).normalized()
        membro([q0 + Vector((dx.x * -1.6 * math.sin(a), math.cos(a) * (rr * 0.98), math.sin(a) * rr * 1.28)) for a in aa], [(0.4, 0.4)] + [(1.0, 0.9)] * (len(aa) - 2) + [(0.4, 0.4)], 6, up=X_)
    pts_b = [Vector((20.1, -15, zo + 9.8)) + Vector((0, 5.2 * math.cos(a), 7.9 * math.sin(a))) @ Matrix.Rotation(0, 3, "X") for a in [i / 18 * math.tau for i in range(19)]]
    varrer(b, [q + Vector((-0.5 * (q.z - zo - 9.8), 0, 0)) for q in pts_b], (1.0, 1.2), lambda i, k, q: ouro_gasto(q), up=X_, m=ms, tampas=False, perfil=QUAD)
    membro([(17, -15, zo + 8), (22, -15, zo + 11.4), (25.4, -15, zo + 14.6), (26.4, -15, zo + 17)], [(5.4, 5.4), (4.6, 4.8), (3.8, 4.4), (3.4, 5.0)], 10, up=X_)
    pb = Vector((26.6, -15, zo + 16.4))
    membro([pb, pb + Vector((0.1, 0, 2.2)), pb + Vector((0.2, 0, 5.0)), pb + Vector((0.0, 0, 8.0))], [(5.0, 3.0), (7.2, 3.2), (8.0, 3.0), (7.4, 2.4)], 10, up=X_)
    for j, (dy, comp, ab) in enumerate(((-2.9, 6.0, -0.10), (-0.95, 7.4, -0.03), (1.05, 7.0, 0.03), (2.9, 5.2, 0.12))):
        q = pb + Vector((0.1, dy, 7.6))
        dq = Vector((0.05, ab, 1)).normalized()
        membro([q, q + dq * comp * 0.36, q + dq * comp * 0.42, q + dq * comp * 0.70, q + dq * comp * 0.76, q + dq * comp], [(1.75, 1.8), (1.65, 1.7), (1.8, 1.8), (1.5, 1.55), (1.6, 1.6), (0.9, 0.9)], 7, up=X_)
    q = pb + Vector((0.5, 3.0, 2.6))  # polegar do lado de dentro
    membro([q, q + Vector((0.5, 2.0, 1.6)), q + Vector((0.6, 3.2, 3.6)), q + Vector((0.5, 3.6, 5.6))], [(2.6, 2.4), (2.1, 2.0), (1.8, 1.8), (0.9, 0.9)], 7, up=X_)
    for k in range(3):  # linhas da palma
        membro([pb + Vector((1.6, -2.6, 3.0 + k * 1.5)), pb + Vector((1.72, 0, 3.7 + k * 1.3)), pb + Vector((1.6, 2.4, 3.2 + k * 1.7))], (0.2, 0.2), 4, lambda i, q_, n: tom(BR, 0.55), up=X_)
    # esquerdo (+Y): dobrado, segurando o decreto de pedra
    membro([(-0.5, 8.4, zo + 1), (1.0, 12.8, zo - 3), (3.0, 15.4, zo - 10), (5.6, 16.2, zo - 15.4)], [(10.2, 10.2), (9.4, 9.6), (8.0, 8.8), (7.8, 8.8)], 12, up=X_)
    membro([(3.4, 16.2, zo - 15.6), (9.0, 16.0, zo - 16.6), (13.2, 15.6, zo - 15.2)], [(8.0, 8.4), (7.6, 9.4), (8.2, 11.8)], 12)
    membro([(12, 15.6, zo - 15.2), (16.6, 15.4, zo - 13.8)], [(4.2, 4.2), (3.6, 4.0)], 9)
    mao = Vector((18.6, 15.2, zo - 13.2))
    membro([mao + Vector((-2.0, 0, -0.3)), mao + Vector((0, 0, 0)), mao + Vector((1.6, 0, -0.2))], [(4.2, 4.4), (6.4, 4.8), (5.6, 3.6)], 9)
    for j in range(4):
        dy = -2.3 + j * 1.55
        membro([mao + Vector((0.8, dy, 2.0)), mao + Vector((2.8, dy, 1.4)), mao + Vector((3.0, dy, -0.8)), mao + Vector((1.2, dy, -1.8))], [(1.5, 1.4), (1.6, 1.6), (1.5, 1.5), (0.9, 0.9)], 6, up=Y_)
    cilindro(b, mao + Vector((1.4, -7.2, 0.2)), mao + Vector((1.4, 7.2, 0.2)), 0.85, 0.85, tom(BR, 0.95), 10, ms)
    for s in (-1, 1):
        torno(b, [(0.5, 0), (1.3, 0.3), (1.3, 0.8), (0.4, 1.5)], 10, ouro_gasto(Vector((s, 2, 0))), ms @ T(mao + Vector((1.4, s * 7.2, 0.2))) @ R(-90 * s, "X"))
    LP = 27.0

    def folha_(u, v):
        return mao + Vector((2.2 + 1.2 * math.sin(v * 5.2) * v + 0.25 * math.sin(u * 6), (u - 0.5) * 11.6, -0.2 - LP * v))
    superficie(b, folha_, 8, 18, lambda u, v: mix(tom(BR, 1.04), (0.46, 0.47, 0.38), 0.5 * suave(0.1, 0.5, ruido(u * 5, v * 9 + 3))), esp=0.6, m=ms)
    varrer(b, [folha_(0, 1.0) + Vector((0.3, -0.6, 0)), folha_(1, 1.0) + Vector((0.3, 0.6, 0))], (1.7, 1.7), tom(BR, 0.95), m=ms, perfil=redondo(9))
    for texto, t_, v in (("DECRETO", 1.55, 0.13), ("Nº 1", 1.3, 0.24), ("O MAR", 2.2, 0.40), ("FICA ONDE", 1.32, 0.55), ("ESTÁ", 2.2, 0.69)):
        c = folha_(0.5, v)
        dv = (folha_(0.5, v + 0.03) - folha_(0.5, v - 0.03)).normalized()
        nn = Y_.cross(-dv).normalized()
        letreiro(b, texto, t_, (0.26, 0.23, 0.18), ms @ parede(c + nn * 0.42, nn), esp=0.22)
    c = folha_(0.5, 0.87)
    torno(b, [(1.5, 0), (1.6, 0.3), (1.1, 0.5), (0.01, 0.45)], 11, (0.62, 0.2, 0.15), ms @ parede(c + X_ * 0.35, (1, 0, 0)))
    # rachaduras, árvore no ombro, ninhos e gaivotas
    b = p["Detalhes"]
    for a0, z0, n in ((0.55, 12, 7), (-0.7, 30, 6), (1.2, 46, 6), (-0.35, 50, 5)):
        pts, a, z = [], a0, z0
        for _ in range(n):
            pts.append(manto(z, a, 0.12))
            a += rng.uniform(-0.09, 0.09)
            z += rng.uniform(1.2, 2.4)
        varrer(b, pts, [(0.1, 0.1)] + [(0.34, 0.2)] * (n - 2) + [(0.08, 0.1)], (0.25, 0.23, 0.19), up=X_, m=ms, perfil=QUAD)
    om = ms @ Vector((-1, 10.6, Z0 + 65.0))
    tr = [om, om + Vector((0.4, 0.2, 2.6)), om + Vector((-0.5, 0.6, 5.0)), om + Vector((-1.4, 0.4, 7.6))]
    varrer(b, tr, [(1.1, 1.1), (0.8, 0.8), (0.6, 0.6), (0.2, 0.2)], (0.36, 0.28, 0.2), perfil=redondo(6), up=X_)
    for k in range(5):
        a = k * 1.3
        q = tr[2].lerp(tr[3], k / 5)
        e = q + Vector((math.cos(a) * 2.6, math.sin(a) * 2.6, 1.4))
        varrer(b, [q, e], [(0.35, 0.35), (0.08, 0.08)], (0.36, 0.28, 0.2), perfil=redondo(4), up=X_)
        for _ in range(22):
            folhinha(b, e + Vector((rng.gauss(0, 1.1), rng.gauss(0, 1.1), rng.gauss(0.3, 0.8))), (rng.gauss(0, 1), rng.gauss(0, 1), 1), rng.uniform(0.8, 1.3), (0.40, 0.50, 0.26), rng.uniform(0, 360))
    for k in range(3):  # raízes escorrendo
        q = ms @ Vector((2.0 - k * 2.2, 11.6, Z0 + 64.5))
        corda_pts(b, [q, q + Vector((-0.8, -0.8, -3)), q + Vector((-1.0, -1.2, -7 - k * 2)), q + Vector((-0.6, -1.0, -11 - k * 3))], 0.16, (0.40, 0.31, 0.22))
    nq = ms @ (Vector((0.2, 0, Z0 + 73.2)))
    aro(b, 1.7, 0.42, (0.52, 0.42, 0.26), T(nq), n1=12)
    aro(b, 1.5, 0.36, (0.58, 0.47, 0.30), T(nq + Z * 0.45) @ R(20, "Z"), n1=11)
    for k in range(3):
        bola(b, nq + Vector((0.5 * math.cos(k * 2.1), 0.5 * math.sin(k * 2.1), 0.5)), 0.42, OSSO, lados=6, achata=1.25)
    gaivota(b, nq + Vector((-0.6, 1.4, 0.8)), 220)
    gaivota(b, ms @ (pb + Vector((0.1, -0.95, 14.8))), 160)
    gaivota(b, ms @ (pb + Vector((0.1, 1.05, 14.4))), 250)
    gaivota(b, ms @ (mao + Vector((1.4, 5.6, 1.0))), 210)
    for q, g in ((Vector((-20, -40, 66)), 40), (Vector((-34, 30, 84)), 200), (Vector((46, -20, 74)), 130)):
        gaivota(b, q, g, voando=True)
    # ============================================================ as cordas que arrancaram a cabeça
    b = p["Cordas"]
    for k in range(4):
        aro(b, 5.2, 0.34, tom(CORDA, rng.uniform(0.85, 1.05)), ms @ T((0, 0, Z0 + 69.2 + k * 0.55)) @ R(rng.uniform(-4, 4), "X"), n1=22, n2=5)
    nk = ms @ Vector((5.2, -1.0, Z0 + 70))
    cab = Vector((-62, 34, chao(-62, 34)))
    corda(b, nk, cab + Vector((1.6, 0, 3.2)), queda=7.5, r=0.3, n=26, lados=5)
    est = Vector((-30, 40, chao(-30, 40)))
    corda(b, ms @ Vector((4.6, 2.2, Z0 + 69.8)), est + Z * 2.4, queda=16, r=0.28, n=26, lados=5)
    q = ms @ Vector((2.6, 4.4, Z0 + 69.5))  # a que arrebentou
    corda_pts(b, [q, q + Vector((-1.8, -2.6, -4)), q + Vector((-2.6, -4.0, -14)), q + Vector((-2.0, -4.4, -26)), q + Vector((-2.8, -4.2, -33))], 0.28, lados=5)
    for k in range(5):
        a = k * 1.26
        e = q + Vector((-2.8, -4.2, -33))
        corda_pts(b, [e, e + Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, -1.0)), e + Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, -1.8))], 0.07, lados=3)
    # cabrestante com as barras ainda no lugar
    torno(b, [(3.2, -1.5), (3.2, 0.5), (2.6, 0.7), (1.7, 1.2), (1.4, 2.4), (1.6, 3.8), (2.2, 4.4), (2.2, 5.4), (1.2, 5.8)], 12, lambda i, k, q_: tom(MAD_V if i > 1 else MAD_ESC, 0.9 + 0.12 * (k % 2)), T(cab))
    for z in (4.5, 5.3):
        aro(b, 2.22, 0.12, FERRO, T(cab + Z * z), n1=14)
    amarra(b, cab + Z * 2.6, Z, 1.5, 6, m=None, e=0.36)
    for k in range(6):
        a = k / 6 * math.tau + 0.3
        d = Vector((math.cos(a), math.sin(a), 0))
        if k == 2:
            cilindro(b, cab + d * 5 + Vector((1, 0, -0.9)), cab + d * 11 + Vector((3, 1.0, -1.2)), 0.26, 0.2, MAD_CL, 6)
            continue
        cilindro(b, cab + d * 1.6 + Z * 4.9, cab + d * 8.2 + Z * 4.9, 0.28, 0.2, MAD_CL, 6)
    for dx, dy in ((0, 0), (1.6, 1.2)):  # estacas
        cilindro(b, est + Vector((dx - 0.5, dy, -2)), est + Vector((dx, dy, 3.4)), 0.42, 0.36, MAD_V, 7)
    amarra(b, est + Z * 2.4, Z, 0.42, 4)
    # ============================================================ ruínas em volta da praça
    b = p["Ruinas"]
    for g, alt, q_ in ((20, 22, 2.4), (62, 0, 0), (104, 30, 0), (150, 13, 2.0), (262, 26, 0), (306, 17, 2.6), (342, 9, 1.8)):
        c = SP + Vector((math.cos(math.radians(g)) * 38, math.sin(math.radians(g)) * 38, 0))
        c.z = chao(c.x, c.y) - 0.4
        if alt:
            coluna(b, T(c) @ R(g, "Z") @ R(rng.uniform(-5, 5), "X"), alt, 2.3, quebra=q_, mare=MAR)
        else:
            tambores(b, c + Z * 1.7, 130, 2.2, 4, mare=MAR)
    tambores(b, Vector((-4, -36, -0.6)), 215, 2.2, 3, mare=MAR)
    for x, y, r_ in ((62, -30, 5), (56, 44, 6), (-82, 26, 5), (-10, 56, 4.4), (70, 8, 4), (-78, -44, 4), (6, -56, 4)):
        rochedo(b, (x, y, chao(x, y) + r_ * 0.5), (r_, r_ * 0.8, r_ * 1.3), ROCHA, sub=2, mare=MAR, musgo=MUSGO, estratos=5)
    cabeca(p, brilho, luzes)
    mar(p, MAR)
    mi = MATI
    return dict(titulo="O Rei sem Cabeça", historia=HIST,
                medidas="estátua de 104 studs do mar à ponta dos dedos; a cabeça tem 25 x 19 x 17 (26 com a coroa)",
                porta="pelo pescoço da cabeça: porta de 4,8 x 7,5 studs, na areia",
                interior="a casa do arauto: corneta na boca do rei, atril com os decretos, fogão com a chaminé saindo pelo ouvido, rede e as ordens do dia",
                cam=dict(frente=((-140, -122, 54), (-11, 3, 49)), tras=((104, 100, 60), (-10, 8, 47)), detalhe=(tuple(PC + _X * 40 + Vector((4, -9, 9))), tuple(PC + Vector((0, 1.5, 0.6)))),
                         decreto=((-58, -44, 76), (2, 2, 66)), porta=(tuple(PC + Vector((-7, -31, 7.0))), tuple(PC + Vector((-0.5, -2, 0.6)))),
                         dentro=(tuple(mi @ Vector((-11.8, -2.6, 6.6))), tuple(mi @ Vector((4, 1.0, 4.4))))),
                lentes=dict(frente=32, tras=30, detalhe=34, decreto=26, porta=30, dentro=15),
                nomes_vistas=dict(detalhe="a cabeça caída, com a corneta na boca", decreto="a ordem e o decreto", porta="a porta no pescoço", dentro="a casa do arauto"),
                corte=None, chao=None, boneco=tuple(PC + Vector((1, -21, 1.9 - PC.z))))


def cor_col(m):
    return lambda i, k, q: velho(MARMORE, m @ q, None, 0.25)


# matriz da cabeça: deitada sobre a bochecha direita, rosto para o oeste, topo para o norte
_g = math.radians(AZ + 6)
_X = Vector((math.cos(_g), math.sin(_g), 0))
_Z = _X.cross(Z)
MAT = T(PC) @ Matrix((_X, Z, _Z)).transposed().to_4x4()
PISO = -4.3
MATI = T(PC) @ Matrix((_Z, _X, Z)).transposed().to_4x4() @ T((0, 0, PISO))   # interior: x = do pescoço para a coroa, y = para o rosto


def cabeca(p, brilho, luzes):
    b = p["Cabeca"]
    MH = MAT
    NA, NZ = 46, 26
    zz = [-13 + 24.9 * i / NZ for i in range(NZ + 1)]

    def f(u, v):
        return rosto(-13 + 24.9 * v, math.pi + u * math.tau)

    def furo(i, j):
        q = f((i + 0.5) / NA, (j + 0.5) / NZ)
        if q.x < 3:
            return False
        for s in (-1, 1):
            if ((q.y - s * 3.7) / 1.95) ** 2 + ((q.z - 1.45) / 0.95) ** 2 < 1:
                return True
        return (q.y / 2.7) ** 2 + ((q.z + 4.5) / 1.75) ** 2 < 1
    ce = cor_estatua(MH)

    def cp(u, v):
        return ce(0, f(u, v), Vector((0, 0, 0)))
    superficie(b, f, NA, NZ, cp, esp=1.1, furo=furo, m=MH, var=0.05)
    # nariz (lascado na queda), sobrancelhas, pálpebras, lábios e dentes
    k_ = lambda i, k, q: ce(0, q, Vector((0, 0, 0)))
    varrer(b, [(9.2, 0, 4.0), (9.9, 0, 2.6), (10.6, 0, 1.0), (11.3, 0, -0.5), (11.6, 0, -1.4), (10.9, 0, -2.1), (9.0, 0, -2.4)], [(1.7, 1.2), (1.15, 1.9), (1.45, 2.6), (1.9, 3.0), (2.3, 2.7), (2.4, 1.7), (2.0, 1.0)], k_, up=X_, m=MH, perfil=redondo(8, 0.39))
    for s in (-1, 1):
        bola(b, (10.0, s * 1.3, -1.6), 0.85, tom(BR, 1.0), MH, lados=7)
        bola(b, (10.5, s * 0.75, -2.3), 0.34, (0.2, 0.18, 0.15), MH, lados=5)
        varrer(b, [(9.9, s * 0.9, 2.9), (10.2, s * 2.0, 3.3), (9.9, s * 3.4, 3.9), (9.2, s * 4.9, 4.2), (8.1, s * 6.2, 3.9), (6.9, s * 7.2, 3.1)], [(0.8, 0.9), (1.15, 1.3), (1.2, 1.4), (1.0, 1.2), (0.75, 0.9), (0.25, 0.3)], lambda i, k, q: tom(BR, 0.88), up=X_, m=MH, perfil=redondo(7))
        pts = [Vector((rosto(1.45 + 1.15 * math.sin(a), 0).x * 0 + 8.6 - 0.09 * (3.7 * s + 2.05 * math.cos(a)) ** 2 + 0.55, s * 3.7 + 2.05 * math.cos(a), 1.45 + 1.1 * math.sin(a))) for a in [i / 14 * math.tau for i in range(15)]]
        varrer(b, pts, (0.62, 0.8), lambda i, k, q: tom(BR, 1.05), up=X_, m=MH, tampas=False, perfil=redondo(6))
    pts = [Vector((9.7 - 0.06 * (2.85 * math.cos(a)) ** 2, 2.85 * math.cos(a), -4.5 + 1.85 * math.sin(a))) for a in [i / 18 * math.tau for i in range(19)]]
    varrer(b, pts, (0.8, 1.0), lambda i, k, q: mix(BR, (0.70, 0.52, 0.44), 0.4), up=X_, m=MH, tampas=False, perfil=redondo(6))
    for j in range(-3, 4):
        cubo(b, (8.9 - 0.05 * j * j, j * 0.68, -3.15 + 0.05 * abs(j)), (0.6, 0.6, 0.85), OSSO, MH)
    adicionar(b, [(12.98, -0.7, -0.9), (13.0, 0.7, -1.1), (12.7, 0.4, -0.1), (12.85, -0.5, -1.7)], [(0, 1, 2), (0, 3, 1)], tom(BR, 1.25), MH, fora=False)
    # orelhas
    for s in (-1, 1):
        mo = MH @ T((-0.6, s * 8.9, 0.6)) @ R(90 * s, "X") @ R(-12 * s, "Z")
        aro(b, 1.75, 0.5, tom(BR, 1.02), mo @ E(0.8, 1.25, 1), n1=14, n2=5)
        aro(b, 0.95, 0.34, tom(BR, 0.92), mo @ T((0.1, 0.35 * s, -0.2)) @ E(0.8, 1.2, 1), n1=10, n2=4)
        bola(b, (0.2, -2.3 * s, 0), 0.75, tom(BR, 1.0), mo, lados=6)
    # rachadura da queda
    pts, a, z = [], 0.75, 9.0
    for _ in range(9):
        q = rosto(z, a)
        pts.append(q * 1.02)
        z -= rng.uniform(1.2, 2.0)
        a += rng.uniform(-0.06, 0.16)
    varrer(b, pts, [(0.08, 0.1)] + [(0.4, 0.24)] * 7 + [(0.08, 0.1)], (0.24, 0.22, 0.18), up=X_, m=MH, perfil=QUAD)
    # ------------------------------------------------------------ barba, bigode e cabelo em mechas
    b = p["Barba"]
    for s in (-1, 1):
        for j in range(4):
            y0, dz = 0.35 + j * 0.45, -2.75 - j * 0.12
            varrer(b, [(10.3, s * y0, dz), (10.7 - j * 0.1, s * (y0 + 1.5), dz - 0.1 - j * 0.2), (10.0, s * (y0 + 3.0), dz - 1.1 - j * 0.35), (8.9, s * (y0 + 4.2), dz - 2.5 - j * 0.3), (8.4, s * (y0 + 5.0), dz - 2.7 - j * 0.3), (8.3, s * (y0 + 5.3), dz - 2.0 - j * 0.3)],
                   [(0.8, 0.8), (1.15, 1.15), (1.15, 1.1), (0.9, 0.9), (0.6, 0.6), (0.2, 0.2)], tom(BR, 0.80 + 0.07 * j), up=X_, m=MH, perfil=redondo(6))
    for camada in range(4):  # mechas que nascem no queixo e na mandíbula e descem juntas, enrolando na ponta
        nm = 19 - camada * 3
        for j in range(nm):
            fa = (j / (nm - 1) - 0.5) * 2
            a = fa * (1.38 - 0.16 * camada)
            d = Vector((math.cos(a), math.sin(a), 0))
            lat = Vector((-d.y, d.x, 0))
            z0 = -6.7 + 3.4 * abs(fa) ** 1.6 - camada * 0.7
            q = rosto(max(z0, -7.4), a) + d * (0.15 + 0.5 * (3 - camada))
            q.z = z0
            comp = (8.4 - 4.2 * abs(fa) ** 1.4) * (0.72 + 0.10 * camada) + rng.uniform(-0.4, 0.5)
            w = rng.uniform(1.35, 1.75)
            on = 1 if (j + camada) % 2 else -1
            junta = -0.10 * q.y  # as mechas se fecham para o meio do queixo
            pts = [q + Z * 0.7, q - Z * comp * 0.2 + d * 0.3 + lat * on * 0.35, q - Z * comp * 0.42 + d * 0.35 - lat * on * 0.3 + Y_ * junta * 0.5, q - Z * comp * 0.64 + d * 0.2 + lat * on * 0.35 + Y_ * junta,
                   q - Z * comp * 0.84 - lat * on * 0.1 + Y_ * junta * 1.6, q - Z * comp * 0.98 + lat * on * 0.5 + Y_ * junta * 2, q - Z * comp * 0.93 + d * 0.5 + lat * on * 1.1 + Y_ * junta * 2]
            varrer(b, pts, [(w * 0.9, 0.7), (w * 1.1, 1.1), (w * 1.05, 1.15), (w * 0.95, 1.05), (w * 0.75, 0.85), (w * 0.5, 0.6), (0.18, 0.2)],
                   lambda i, k, q_: tom(ce(0, q_, Vector((0, 0, 0))), 0.84 + 0.16 * ((j + camada) % 2)), up=[d] * 7, m=MH, perfil=redondo(6), jit=0.03)
    for j in range(20):
        a = math.radians(84 + j * 10)
        if abs(math.degrees(a) - 95) < 6 or abs(math.degrees(a) - 265) < 6:
            continue
        on = rng.choice((-1, 1))
        pts = []
        for i, z in enumerate((7.0, 4.0, 0.5, -3.0, -6.2, -8.8)):
            aa = a + on * 0.06 * math.sin(i * 1.6)
            q = rosto(z, aa)
            pts.append(q + Vector((math.cos(aa), math.sin(aa), 0)) * (0.55 + (0.9 if i == 5 else 0)))
        varrer(b, pts, [(1.5, 0.8), (1.9, 1.1), (2.0, 1.2), (1.9, 1.2), (1.5, 1.1), (0.4, 0.4)], lambda i, k, q_: tom(ce(0, q_, Vector((0, 0, 0))), 0.84 + 0.14 * (j % 2)), up=[Vector((q.x, q.y, 0)) for q in pts], m=MH, perfil=redondo(6), jit=0.06)
    # ------------------------------------------------------------ coroa em forma de ondas
    b = p["Coroa"]
    mc = MH @ T((-0.5, 0, 0)) @ E(9.8, 9.0, 1)
    torno(b, [(0.99, 5.4), (1.07, 5.4), (1.08, 6.0), (1.03, 6.2), (1.04, 7.9), (1.09, 8.1), (1.08, 8.7), (0.99, 8.7), (0.99, 5.4)], 32, lambda i, k, q: ouro_gasto(MH @ Vector((q.x * 9.8, q.y * 9, q.z))), mc, tampas=False)
    for k in range(10):
        a = k / 10 * math.tau + 0.31
        c = Vector((-0.5 + math.cos(a) * 9.8 * 1.03, math.sin(a) * 9.0 * 1.03, 8.4))
        d = Vector((math.cos(a), math.sin(a), 0))
        l = Vector((-d.y, d.x, 0))
        md = MH @ T((c.x, c.y, 7.05)) @ Matrix((l, Z, d)).transposed().to_4x4()
        aro(b, 0.62, 0.16, OURO, md @ T((0, 0, 0.35)), n1=10)
        torno(b, [(0.5, 0.2), (0.3, 0.62), (0.01, 0.7)], 6, (0.62, 0.14, 0.14) if k == 3 else (0.16, 0.13, 0.11), md)
        if k in (2, 6):
            lascas(b, c, Z, 2.2, 0.7, tom(OURO, 0.9), up=d, m=MH, comp=1.0, nx=3, nz=1)
            continue
        varrer(b, [c, c + Z * 1.8 + d * 0.3, c + Z * 3.6 + d * 0.6 + l * 0.3, c + Z * 5.0 + d * 0.7 + l * 1.3, c + Z * 5.2 + d * 0.7 + l * 2.5, c + Z * 4.3 + d * 0.7 + l * 2.7],
               [(3.4, 0.7), (2.7, 0.65), (1.9, 0.6), (1.25, 0.55), (0.85, 0.5), (0.35, 0.35)], lambda i, k_, q: ouro_gasto(MH @ q), up=[d] * 6, m=MH, perfil=RET)
    for x, y, g in ((-62, 20, 40), (-60, 25, 130)):  # as duas pontas que quebraram
        q = Vector((x, y, chao(x, y) + 0.3))
        mg = T(q) @ R(g, "Z") @ R(78, "X")
        varrer(b, [(0, 0, 0), (0, 0, 1.8), (0.3, 0, 3.6), (1.3, 0, 5.0), (2.5, 0, 5.2), (2.7, 0, 4.3)], [(3.2, 0.7), (2.7, 0.65), (1.9, 0.6), (1.25, 0.55), (0.85, 0.5), (0.35, 0.35)], OURO, up=[Y_] * 6, m=mg)
    # ------------------------------------------------------------ corneta de latão saindo pela boca
    b = p["Casa"]
    torno(b, [(0.35, 2.6), (0.42, 5.0), (0.62, 7.4), (0.95, 9.6), (1.25, 11.4), (1.75, 13.0), (2.45, 14.2), (2.6, 14.3), (2.3, 14.05), (1.2, 12.0), (0.7, 9.6)], 16, lambda i, k, q: tom((0.80, 0.60, 0.26), 1.08 if k % 2 else 0.9), MH @ T((0, 0, -4.4)) @ R(90, "Y") @ R(4, "X"))
    for x in (6.6, 9.0):
        torno(b, [(0.7 if x < 7 else 0.95, -0.12), (0.85 if x < 7 else 1.1, 0), (0.7 if x < 7 else 0.95, 0.12)], 14, tom(OURO, 0.8), MH @ T((x, 0, -4.4)) @ R(90, "Y"))
    # porta no pescoço: tapume de tábuas, batente, folha aberta para dentro, degraus
    X0 = -13.0

    def meia(yi):
        """Altura (de baixo e de cima) do vão do pescoço na posição lateral yi do interior."""
        r = (yi + 1.2) / 5.2
        h = 4.7 * math.sqrt(max(0.0, 1 - r * r))
        return h
    y = -6.0
    while y < 3.8:
        w = 1.2
        yc = y + w / 2
        h = meia(yc)
        if h > 0.6:
            t0, t1 = 4.3 - h - 0.2, 4.3 + h + 0.2
            if abs(yc + 1.2) < 2.6:
                t0 = 7.9
            if t1 - t0 > 0.5:
                tabua(b, (X0 + 0.3, yc, t0), (X0 + 0.3, yc, t1), w - 0.08, 0.3, tom(MAD_V, rng.uniform(0.85, 1.12)), up=-X_, m=MATI, quebra=(0.1, 0.1), pregos=t1 - t0 > 3)
        y += w
    for s in (-1, 1):
        barra(b, (X0, -1.2 + s * 2.7, -0.3), (X0, -1.2 + s * 2.7, 8.0), 0.6, 0.6, MAD_ESC, up=X_, m=MATI)
    barra(b, (X0, -4.4, 7.9), (X0, 2.0, 7.9), 0.7, 0.7, MAD_ESC, m=MATI)
    mf = MATI @ T((X0 + 0.3, 1.3, 0)) @ R(24, "Z")
    for k in range(4):
        tabua(b, (0.6 + k * 1.14, 0.1, 0.1), (0.6 + k * 1.14, 0.1, 7.4), 1.08, 0.26, tom((0.40, 0.52, 0.56), rng.uniform(0.88, 1.08)), up=-Y_, m=mf, quebra=(0.12, 0.08))
    for z in (1.4, 6.0):
        barra(b, (0.1, -0.1, z), (4.4, -0.1, z), 0.5, 0.16, MAD_ESC, m=mf, perfil=QUAD)
    aro(b, 0.3, 0.07, LATAO, mf @ T((4.2, -0.25, 3.7)) @ R(90, "X"), n1=8)
    placa_madeira(b, MATI @ parede((X0 - 0.35, -1.2, 9.3), (-1, 0, 0), giro=3), ["SILÊNCIO, NÃO!", ("BATA E GRITE", 0.42, None)], 5.6, 1.7, tam=0.5, passo=0.7)
    for k, (dx, h) in enumerate(((1.4, -0.5), (3.0, -1.4), (4.6, -2.2))):
        for j in range(2):
            tabua(b, (X0 - dx - 0.35 + j * 0.7, -4.2, h), (X0 - dx - 0.35 + j * 0.7, 1.8, h), 0.68, 0.24, tom(MAD_CL, rng.uniform(0.85, 1.05)), m=MATI, quebra=(0.3, 0.3))
        for s in (-3.6, 1.2):
            barra(b, (X0 - dx, s, h - 0.1), (X0 - dx, s, h - 2.6), 0.4, 0.4, MAD_ESC, up=X_, m=MATI)
    # chaminé saindo pelo ouvido de cima, com chapéu, e a fumaça da prévia
    ou = MATI @ Vector((0.6, -0.6, 12.2))
    cilindro(b, ou - Z * 1.6, ou + Z * 4.6, 0.62, 0.62, tom(FERRO, 1.3), 9)
    for z in (0.6, 3.0):
        torno(b, [(0.7, -0.12), (0.76, 0), (0.7, 0.12)], 9, FERRUGEM, T(ou + Z * z))
    torno(b, [(1.25, 5.2), (0.05, 6.2)], 9, FERRUGEM, T(ou))
    for k in range(3):
        a = k * 2.1
        barra(b, ou + Vector((math.cos(a) * 0.6, math.sin(a) * 0.6, 4.4)), ou + Vector((math.cos(a) * 0.8, math.sin(a) * 0.8, 5.4)), 0.1, 0.1, FERRO, up=X_, perfil=QUAD)
    for k in range(6):
        rochedo(p["PreviaFumaca"], ou + Vector((0.6 + k * 0.9 + k * k * 0.12, 0.3 * k, 7.4 + k * 2.0)), (0.6 + k * 0.28,) * 3, (0.86, 0.84, 0.80), sub=1, planos=4)
    # varal da coroa até um poste, com a roupa do arauto
    v0 = MH @ Vector((3.0, 8.0, 12.5))
    v1 = Vector((v0.x - 13, v0.y + 9, 0))
    v1.z = chao(v1.x, v1.y) + 9.4
    cilindro(b, v1 - Z * 11, v1 + Z * 0.6, 0.3, 0.24, MAD_V, 7)
    corda(b, v0, v1, queda=1.2, r=0.07, n=12)
    for f_, w, h, c in ((0.22, 2.6, 3.0, PANO_VERM), (0.42, 1.8, 3.6, PANO), (0.60, 2.2, 2.4, PANO_AZUL), (0.80, 1.5, 1.8, OURO)):
        q = v0.lerp(v1, f_) - Z * 1.2 * math.sin(f_ * math.pi)
        dd = (v1 - v0).normalized()
        nn = Vector((-dd.y, dd.x, 0))
        superficie(b, lambda u, v: q + dd * (u - 0.5) * w - Z * h * v + nn * 0.35 * v * math.sin(u * 5 + v * 3), 4, 4, c, esp=0.07)
        for s in (-0.4, 0.4):
            cubo(b, q + dd * s * w + Z * 0.08, (0.12, 0.12, 0.42), MAD_CL)
    # quintal: horta em caixote, banco, balde, peixe no espeto, caixa de correio, bote
    base = lambda x, y, dz=0.0: Vector((x, y, chao(x, y) + dz))
    q = base(PC.x + 9, PC.y - 13)
    for s in (-1, 1):
        tabua(b, q + Vector((-3, s * 1.5, 0.6)), q + Vector((3, s * 1.5, 0.6)), 1.2, 0.2, MAD_CL, up=Vector((0, s, 0)))
        tabua(b, q + Vector((s * 3, -1.5, 0.6)), q + Vector((s * 3, 1.5, 0.6)), 1.2, 0.2, MAD_CL, up=Vector((s, 0, 0)))
    cubo(b, q + Z * 0.8, (5.8, 2.8, 0.5), (0.28, 0.21, 0.15))
    for k in range(8):
        capim(b, q + Vector((-2.4 + (k % 4) * 1.6, -0.7 + (k // 4) * 1.4, 1.0)), rng.uniform(0.8, 1.2), 6, (0.40, 0.56, 0.26), abre=1.1)
    q = base(PC.x - 6, PC.y - 16)
    tabua(b, q + Vector((-2.4, 0, 1.5)), q + Vector((2.4, 0, 1.5)), 1.3, 0.24, MAD_CL)
    for s in (-1.8, 1.8):
        barra(b, q + Vector((s, 0, 1.4)), q + Vector((s, 0, -0.6)), 0.5, 1.0, MAD_V, up=X_)
    q = base(PC.x + 4.6, PC.y - 17)
    cilindro(b, q - Z * 1, q + Z * 4.2, 0.22, 0.2, MAD_V, 6)
    cubo(b, q + Z * 4.7, (1.3, 2.0, 1.2), PANO_VERM, giro=20)
    placa_madeira(b, T(q + Z * 4.7) @ R(20, "Z") @ parede((-0.72, 0, 0), (-1, 0, 0)), [("ARAUTO", 0.34, OSSO)], 1.8, 0.8, cor=tom(PANO_VERM, 0.8), pregos=False, tabuas=1)
    barril(b, T(base(PC.x + 15, PC.y - 6, -0.3)), cheio=(0.30, 0.44, 0.50))
    caixote(b, T(base(PC.x - 13, PC.y - 14, 1.1)) @ R(24, "Z"), 2.4, texto="VELAS")
    fogueira(b, brilho, base(PC.x - 15, PC.y - 5, 0.1), luzes, 1.3)
    qb = Vector((PC.x - 6, PC.y - 27, 0.1))
    bote(b, T(qb) @ R(14, "Z") @ R(-3, "X"), comp=13, faixa=(0.40, 0.52, 0.56))
    corda(b, qb + Vector((6, 1.4, 2)), base(PC.x + 8, PC.y - 19, 1.0), queda=0.6, r=0.1)
    cilindro(b, base(PC.x + 8, PC.y - 19, -1), base(PC.x + 8, PC.y - 19, 1.8), 0.3, 0.26, MAD_V, 7)
    for k in range(26):
        a = rng.uniform(0, math.tau)
        rr = rng.uniform(15, 24)
        x, y = PC.x - 3 + math.cos(a) * rr * 1.1, PC.y + math.sin(a) * rr * 0.85
        if chao(x, y) < 0.9:
            continue
        if k % 3 == 0:
            capim(b, base(x, y, -0.1), rng.uniform(1.4, 2.6), 7)
        elif k % 3 == 1:
            concha(b, base(x, y, 0.1), 0.4, rng.uniform(0, 360))
        else:
            estrela(b, base(x, y, 0.05), 0.6, giro=rng.uniform(0, 6))
    caranguejo(b, base(PC.x - 18, PC.y + 4), 220, 1.2)
    caranguejo(b, base(PC.x + 14, PC.y - 13), 100, 1.0)
    # ============================================================ por dentro
    b = p["Interior"]
    mi = MATI
    x = X0 + 0.7
    while x < 9.6:  # piso de tábuas cortadas na curva da cabeça
        zc = min(x + 0.55, 9.6)
        xf, xb, ry = tabela(CAB, zc)
        r_ = math.sqrt(max(0.05, 1 - (4.3 / (ry - 0.5)) ** 2)) if ry > 5.0 else 0.3
        ya, yb = (xb + 0.7) * r_ - 0.2, (xf - 0.7) * r_ + 0.2
        if yb - ya > 1:
            tabua(b, (zc, ya, -0.14), (zc, yb, -0.14), 1.06, 0.26, tom(MAD_CL, rng.uniform(0.74, 0.98)), m=mi, pregos=yb - ya > 6)
        x += 1.12
    # atril dos decretos, atrás do bocal da corneta
    q = mi @ Vector((-4.4, 1.2, 0))
    ma = mi @ T((-4.4, 0.6, 0))
    barra(b, (0, 0, 0), (0, 0, 3.6), 0.4, 0.4, MAD_ESC, up=X_, m=ma)
    for g in (0, 90):
        barra(b, tuple(R(g, "Z") @ Vector((-1, 0, 0.15))), tuple(R(g, "Z") @ Vector((1, 0, 0.15))), 0.4, 0.3, MAD_ESC, m=ma)
    ml = ma @ T((0, 0, 3.8)) @ R(-32, "X")
    tabua(b, (-1.3, 0, 0), (1.3, 0, 0), 1.9, 0.16, MAD, m=ml)
    cubo(b, (0, 0.05, 0.14), (1.9, 1.5, 0.06), PAPEL, ml)
    for k in range(5):
        cubo(b, (rng.uniform(-0.1, 0.1), 0.5 - k * 0.24, 0.19), (1.4, 0.05, 0.02), (0.2, 0.16, 0.12), ml)
    superficie(b, lambda u, v: Vector((-0.95 + u * 1.9, -0.75 - v * 1.6, 0.14 - 0.9 * v * v)), 2, 5, PAPEL, esp=0.04, m=ml)
    torno(b, [(0.7, -0.12), (0.8, 0.1), (0.5, 0.3)], 9, LATAO, mi @ T((-4.4, 2.6, 4.3)) @ R(-90, "X"))
    # prateleira de decretos enrolados na nuca
    for z in (2.6, 4.6, 6.6):
        yb = -6.9 + 0.35 * abs(z - 4.3)
        tabua(b, (-8.6, yb + 0.5, z), (0.0, yb + 0.5, z), 1.5, 0.2, MAD_V, m=mi)
        for k in range(15):
            x_ = -8.2 + k * 0.56
            if rng.random() < 0.12:
                continue
            cilindro(b, (x_, yb - 0.1, z + 0.36 + 0.42 * (k % 2)), (x_ + rng.uniform(-0.1, 0.1), yb + 1.3, z + 0.36 + 0.42 * (k % 2)), 0.23, 0.23, tom(PAPEL, rng.uniform(0.85, 1.05)), 7, mi)
            aro(b, 0.24, 0.05, PANO_VERM, mi @ T((x_, yb + 0.8, z + 0.36 + 0.42 * (k % 2))) @ R(90, "X"), n1=7)
    for x_ in (-8.4, -4.2, -0.2):
        barra(b, (x_, -6.2, 0), (x_, -5.7, 7.4), 0.3, 0.3, MAD_ESC, up=X_, m=mi)
    # fogão com a panela e o cano até o ouvido
    mfg = mi @ T((5.6, 3.6, 0)) @ R(-14, "Z")
    for sx in (-1, 1):
        for sy in (-1, 1):
            barra(b, (sx * 1.0, sy * 0.9, 0), (sx * 1.0, sy * 0.9, 0.8), 0.24, 0.24, FERRO, up=X_, m=mfg, perfil=QUAD)
    torno(b, [(1.45, 0.7), (1.55, 0.9), (1.5, 2.7), (1.7, 2.8), (1.7, 3.0), (0.01, 3.05)], 12, tom(FERRO, 1.15), mfg)
    cubo(b, (-1.45, 0, 1.7), (0.2, 1.3, 1.0), tom(FERRO, 0.8), mfg)
    for k in range(3):
        cubo(brilho, (-1.58, -0.36 + k * 0.36, 1.6), (0.06, 0.2, 0.6), (1.0, 0.5, 0.18), mfg)
    luzes.append(mfg @ Vector((-2.8, -0.6, 2.4)))
    torno(b, [(0.5, 3.05), (0.95, 3.2), (1.0, 4.0), (1.08, 4.1), (0.9, 4.05), (0.88, 3.8), (0.01, 3.75)], 11, [FERRO, FERRO, FERRO, FERRO, FERRO, (0.62, 0.40, 0.20)], mfg @ T((-0.2, 0.3, 0)))
    cilindro(b, mfg @ Vector((0.9, -0.6, 3.0)), mfg @ Vector((0.9, -0.6, 7.6)), 0.42, 0.42, tom(FERRO, 1.25), 8)
    cilindro(b, mfg @ Vector((0.9, -0.6, 7.5)), mi @ Vector((0.6, -0.6, 10.4)), 0.42, 0.42, tom(FERRO, 1.15), 8)
    cilindro(b, mi @ Vector((0.6, -0.6, 10.2)), mi @ Vector((0.6, -0.6, 12.4)), 0.42, 0.42, tom(FERRO, 1.25), 8)
    # quadro das ordens do dia na testa
    mq = mi @ parede((7.9, -0.2, 5.9), (-1, 0, 0))
    cubo(b, (0, 0, 0), (5.6, 4.8, 0.16), (0.17, 0.22, 0.20), mq)
    for sx, sy, L, W_ in ((0, 2.45, 5.9, 0.3), (0, -2.45, 5.9, 0.3), (2.85, 0, 0.3, 5.2), (-2.85, 0, 0.3, 5.2)):
        cubo(b, (sx, sy, 0.06), (L, W_, 0.26), MAD, mq)
    for i, (txt, t_) in enumerate((("ORDENS DE HOJE", 0.46), ("1 MAR: RECUE", 0.42), ("2 CHUVA: PARE", 0.42), ("3 SOPA: ESQUENTE", 0.38), ("(SÓ A 3 DEU CERTO)", 0.3))):
        letreiro(b, txt, t_, (0.92, 0.90, 0.82), mq @ T((0, 1.75 - i * 0.86, 0.1)), esp=0.04)
    # rede de dormir na nuca e tapete, mesa baixa junto ao olho de baixo
    r0, r1 = Vector((0.4, -6.0, 6.0)), Vector((8.0, -3.4, 6.2))
    superficie(b, lambda u, v: r0.lerp(r1, 0.12 + 0.76 * u) + Vector((0, (v - 0.5) * 2.6, -2.2 * math.sin((0.12 + 0.76 * u) * math.pi) + 1.6 * (v - 0.5) ** 2 * 2)), 9, 5, lambda u, v: PANO_VERM if int(v * 5) % 2 else PANO, esp=0.08, m=mi)
    for v in (-1.2, -0.4, 0.4, 1.2):
        for a_, b_ in ((r0, 0.12), (r1, 0.88)):
            q1 = r0.lerp(r1, b_) + Vector((0, v, -2.2 * math.sin(b_ * math.pi) + 0.5 * v * v * 0.5))
            corda_pts(b, [a_, q1], 0.05, lados=3, m=mi)
    superficie(b, lambda u, v: Vector((-3.0 + 6.2 * u, -1.6 + 3.6 * v, 0.05 + 0.03 * math.sin(u * 20))), 8, 5, lambda u, v: PANO_VERM if min(u, v, 1 - u, 1 - v) > 0.18 else OURO, esp=0.05, m=mi)
    mt = mi @ T((0.6, 4.4, 0))
    torno(b, [(1.7, 2.3), (1.75, 2.42), (1.7, 2.55), (0.01, 2.56)], 12, MAD_CL, mt)
    for k in range(3):
        a = k * 2.1 + 0.4
        barra(b, (math.cos(a) * 1.3, math.sin(a) * 1.3, 0), (math.cos(a) * 0.5, math.sin(a) * 0.5, 2.4), 0.26, 0.26, MAD_ESC, up=X_, m=mt)
    torno(b, [(0.5, 2.56), (0.62, 2.7), (0.6, 2.85), (0.5, 2.72), (0.01, 2.7)], 9, OSSO, mt @ T((0.5, -0.4, 0)))
    vela(b, brilho, (-0.6, 0.3, 2.56), 0.9, 0.18, m=mt, luzes=luzes)
    # a coroa de lata do próprio arauto pendurada, sino de mão e botas
    torno(b, [(0.55, 0), (0.6, 0.6), (0.58, 0.6), (0.53, 0.05)], 9, OURO, mi @ T((-9.0, 3.2, 0.2)) @ R(15, "X"), estrela=0.0)
    lampiao(b, brilho, (-2.6, -2.2, 7.6), m=mi, luzes=luzes, esc=1.0)
    corrente(b, [mi @ Vector((-2.6, -2.2, 10.0)), mi @ Vector((-2.6, -2.2, 11.6))], 0.2, FERRO)
    # janela do olho de cima: vidro aceso; olho de baixo: almofada
    for s in (-1, 1):
        cubo(brilho, (8.1, s * 3.7, 1.45), (0.1, 3.4, 1.6), (1.0, 0.78, 0.40), MH)
        for k in (-0.6, 0.6):
            barra(p["Cabeca"], MH @ Vector((8.3, s * 3.7 + k, 0.5)), MH @ Vector((8.3, s * 3.7 + k, 2.4)), 0.16, 0.16, MAD_ESC, up=_X, perfil=QUAD)
        barra(p["Cabeca"], MH @ Vector((8.3, s * 3.7 - 1.9, 1.45)), MH @ Vector((8.3, s * 3.7 + 1.9, 1.45)), 0.16, 0.16, MAD_ESC, up=_X, perfil=QUAD)
