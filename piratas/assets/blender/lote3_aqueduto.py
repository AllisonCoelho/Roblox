"""Marco do lote 3: o Aqueduto da Nascente. A água cai do céu, corre pela pedra e ninguém sabe de onde vem."""
from lote3_base import *

HIST = ("O aqueduto da cidade afundada devia estar seco: a fonte dele ficou no mundo de cima. Mas um fio d'água doce cai do céu, sem nuvem "
        "nenhuma, bem na ponta quebrada. Quem mora aqui pôs um funil embaixo, remendou o arco que caiu com uma calha de madeira e abriu "
        "de novo a comporta. A medidora do mar guarda uma garrafa dessa água por ano e risca no pilar até onde o mar subiu. As marcas "
        "antigas já estão debaixo d'água. A última, lá em cima, diz: aqui eu me mudo.")
V = Vector
MAR = 0.0
PX = (-52, -26, 0, 26, 52)      # eixos dos pilares
PL, PF = 7.0, 7.4               # largura e fundo do pilar
RA = 9.5                        # raio dos arcos
NA = 21.5                       # nascença do arco
CAN = 34.4                      # piso do canal
BOR = 38.0                      # borda do canal
TX = -70.0                      # centro da casa da comporta
TL = 18.0                       # lado de fora da casa
PZ = 2.6                        # piso da casa
PEDRA = (0.72, 0.66, 0.55)
AGUA_C = (0.62, 0.84, 0.88)


def chao(x, y):
    z = -7.2 + 1.1 * ruido(x * 0.03, y * 0.03)
    d = math.hypot((x - TX + 1) / 27, (y + 5) / 26) + 0.11 * ruido(x * 0.06, y * 0.06)
    z = max(z, 2.3 - 9.4 * suave(0.52, 1.3, d) + 0.4 * ruido(x * 0.12, y * 0.12))
    e = math.hypot((x - 12) / 17, (y + 1) / 13)
    return max(z, -2.2 - 4 * suave(0.5, 1.3, e))


def noch(x, y, dz=0.0):
    return V((x, y, chao(x, y) + dz))


def pilar(b, x, topo, z0=-9.0, contraforte=True, sul=True):
    """Pilar de blocos com sapata, talha-mar e cornija na nascença do arco."""
    f, h = 0, 1.9
    z = z0
    while z < topo - 0.2:
        hh = min(h, topo - z)
        w = PL + (1.6 if z < -1 else 0.7 if z < 2.4 else 0.0)
        d = PF + (1.6 if z < -1 else 0.7 if z < 2.4 else 0.0)
        n = 2 if f % 2 else 3
        for lado in (-1, 1):
            for k in range(n):
                l = w / n
                c = V((x - w / 2 + l * (k + 0.5), lado * (d / 2 - 1.0), z + hh / 2))
                pedra_t(b, c, (l - 0.07, 2.0, hh - 0.06), 0, velho(PEDRA, c, MAR), jit=0.06)
            c = V((x + lado * (w / 2 - 0.9), 0, z + hh / 2))
            pedra_t(b, c, (1.8, d - 3.9, hh - 0.06), 0, velho(PEDRA, c, MAR), jit=0.05)
        z += hh
        f += 1
    if contraforte:
        for lado in ((-1, 1) if sul else (1,)):
            for k in range(5):
                c = V((x, lado * (PF / 2 + 1.2), -3.6 + k * 1.9))
                adicionar(b, [(x - 2.3, lado * PF / 2, c.z - 0.9), (x + 2.3, lado * PF / 2, c.z - 0.9), (x, lado * (PF / 2 + 2.7 - k * 0.22), c.z - 0.9),
                              (x - 2.3, lado * PF / 2, c.z + 0.9), (x + 2.3, lado * PF / 2, c.z + 0.9), (x, lado * (PF / 2 + 2.6 - k * 0.22), c.z + 0.9)],
                          [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], velho(PEDRA, c, MAR))
            varrer(b, [(x, lado * PF / 2, 5.0), (x, lado * (PF / 2 + 1.2), 4.9)], [(4.6, 2.4), (1.2, 0.3)], velho(PEDRA, V((x, lado * 4, 5)), None, 0.6), up=Z, perfil=QUAD)
    for s, h, zz in ((0.7, 0.8, NA - 0.9), (1.3, 0.7, NA - 0.2)):
        if zz < topo:
            pedra_t(b, (x, 0, zz), (PL + s, PF + s, h), 0, velho(tom(PEDRA, 1.06), V((x, 0, zz))), jit=0.04)


def vao(b, xc, x0=None, x1=None, falta=(), sem=None):
    """Arco + tímpanos + canal entre dois pilares. sem(x, z) -> True tira a pedra (ruína)."""
    aduelas(b, T((xc, 0, NA + 0.15)), RA, RA + 2.3, PF + 0.3, 17, cor=tom(PEDRA, 1.05), chave=1.14, falta=falta)
    timpano(b, xc - 13, xc + 13, xc, sem)


def timpano(b, a0, a1, xc, sem=None):
    h = 1.75
    f, z = 0, NA + 0.2
    while z < CAN - 0.3:
        hh = min(h, CAN - z)
        for lado in (-1, 1):
            x = a0
            pri = f % 2
            while x < a1 - 0.05:
                l = rng.uniform(2.8, 4.4) * (0.55 if pri else 1)
                pri = 0
                if a1 - x - l < 1.3:
                    l = a1 - x
                c = V((x + l / 2, lado * (PF / 2 - 0.9), z + hh / 2))
                x += l
                r = math.hypot(c.x - xc, c.z - NA)
                if r < RA + 1.7 or (sem and sem(c.x, c.z)):
                    continue
                pedra_t(b, c, (l - 0.07, 1.8, hh - 0.06), 0, velho(PEDRA, c), jit=0.06)
        z += hh
        f += 1


def canal(b, a0, a1, sem=None, piso=True):
    """Piso do canal, bordas de pedra e cornija."""
    x = a0
    while x < a1 - 0.05:
        l = min(rng.uniform(4.0, 5.4), a1 - x)
        if a1 - x - l < 1.5:
            l = a1 - x
        xm = x + l / 2
        x += l
        if sem and sem(xm, CAN + 1):
            continue
        if piso:
            pedra_t(b, (xm, 0, CAN - 0.45), (l - 0.05, PF - 0.4, 0.95), 0, velho(PEDRA, V((xm, 0, CAN))), jit=0.03)
        for s in (-1, 1):
            pedra_t(b, (xm, s * (PF / 2 + 0.35), CAN - 0.1), (l - 0.05, 1.3, 0.8), 0, velho(tom(PEDRA, 1.08), V((xm, s * 4, CAN))), jit=0.04)
            if rng.random() < 0.93:
                pedra_t(b, (xm, s * (PF / 2 - 0.75), CAN + 1.4), (l - 0.05, 1.5, 2.2), 0, velho(PEDRA, V((xm, s * 4, CAN + 1))), jit=0.05)
                pedra_t(b, (xm, s * (PF / 2 - 0.7), CAN + 2.85), (l - 0.05, 2.0, 0.75), 0, velho(tom(PEDRA, 1.1), V((xm, s * 4, CAN + 3)), None, 0.6), jit=0.05)
    for k in range(int((a1 - a0) / 2.1)):  # cachorros embaixo da cornija
        xx = a0 + 1.05 + k * 2.1
        if sem and sem(xx, CAN):
            continue
        for s in (-1, 1):
            pedra_t(b, (xx, s * (PF / 2 + 0.3), CAN - 0.85), (0.8, 1.0, 0.8), 0, tom(PEDRA, 0.92), jit=0.04)


def agua_canal(p, a0, a1, z=None, larg=3.6):
    b = p["PreviaAgua"]
    n = max(2, int((a1 - a0) / 1.6))
    superficie(b, lambda u, v: V((a0 + (a1 - a0) * u, (v - 0.5) * larg, (z or CAN + 1.5) + 0.10 * math.sin(u * n * 1.9 + v * 4))), n, 3,
               lambda u, v: mix(AGUA_C, (0.95, 0.98, 0.98), 0.7 if rng.random() < 0.16 else 0.0), esp=0.1)


def queda(b, topo, base, w0, w1, frente=(0, -1, 0), avanca=0.0, n=9, nl=7):
    """Lençol de água caindo, com fios brancos."""
    topo, base, fr = V(topo), V(base), V(frente)
    lat = Z.cross(fr).normalized()

    def f(u, v):
        return topo.lerp(base, v) + fr * avanca * (1 - (1 - v) ** 2) + lat * (u - 0.5) * (w0 + (w1 - w0) * v) + fr * 0.16 * math.sin(u * 13 + v * 5)
    listras = [rng.random() for _ in range(nl)]
    superficie(b, f, nl, n, lambda u, v: mix(AGUA_C, (0.97, 0.99, 0.99), 0.85 if listras[int(u * nl)] < 0.4 else 0.25 * v), esp=0.16)


def espuma(b, c, r, n=14):
    for k in range(n):
        a = rng.uniform(0, math.tau)
        rr = r * math.sqrt(rng.random())
        bola(b, V(c) + V((math.cos(a) * rr, math.sin(a) * rr, rng.uniform(0, 0.25))), rng.uniform(0.25, 0.6), (0.95, 0.98, 0.98), lados=6, achata=0.55)


def aqueduto(p, brilho, luzes):
    # ============================================================ fundo, ilhota da casa e a praça afundada
    def cor(x, y, z, inc):
        c = tom(AREIA, 0.96 + 0.12 * ruido(x * 0.1, y * 0.1))
        if z > 1.7:
            c = mix(c, (0.50, 0.56, 0.32), suave(1.7, 2.5, z + 0.7 * ruido(x * 0.15, y * 0.15)) * 0.75)
        c = mix(c, AREIA_MOLHADA, suave(1.0, 0.1, z))
        return mix(c, (0.34, 0.47, 0.44), suave(-0.6, -5.0, z))
    terreno(p["Areia"], chao, cor, -118, 96, -84, 70, 76, 56)
    b = p["Afogados"]
    lajes(b, -50, 62, -34, -12, lambda x, y: -3.4 + 0.5 * ruido(x * 0.06, y * 0.06), CALCARIO, (3.8, 6.2), 4.4, dentro=lambda x, y: x > -46 + 6 * ruido(y * 0.1, 3), afunda=0.6, falta=0.2)
    for i, (x, alt, q_) in enumerate(((-38, 15, 2.2), (-24, 6.5, 1.6), (-10, 21, 0), (4, 21, 0), (18, 10, 2.2), (32, 0, 0), (46, 21, 0), (60, 13, 2.2))):  # colunata
        c = V((x, -30, -4.2))
        if alt:
            coluna(b, T(c) @ R(rng.uniform(-4, 4), "X") @ R(rng.uniform(-4, 4), "Y"), alt, 1.9, quebra=q_, mare=MAR, tambor=4.4)
        else:
            tambores(b, V((x - 6, -31, -0.7)), 12, 1.9, 4, mare=MAR)
    c0, c1 = V((-10, -30, 17.6)), V((4, -30, 17.6))   # um pedaço de entablamento que ainda se segura
    for k in range(3):
        c = c0.lerp(c1, (k + 0.5) / 3)
        pedra_t(b, c, (5.4, 3.6, 2.0), 0, velho(MARMORE, c), jit=0.05)
        pedra_t(b, c + Z * 1.4, (5.6, 4.6, 0.8), 0, velho(tom(MARMORE, 1.05), c), jit=0.05)
    for k in range(6):  # tambores de pé fora d'água: o caminho até o pilar das marcas
        x, y = -52 + k * 4.3, -13.5 - 1.6 * math.sin(k * 1.2)
        torno(b, [(1.8, -6), (1.85, 0.3), (1.8, 0.75 + 0.25 * (k % 2))], 14, lambda i, k_, q: velho(MARMORE, V((x, y, 0.8 if i else 0)) + q * 0, MAR if i == 0 else None), T((x, y, 0)) @ R(rng.uniform(-4, 4), "X"), estrela=0.08)
    # ============================================================ pilares e arcos
    for x in PX:
        pilar(p["Pilares" if x < -1 else "PilaresLeste"], x, CAN - 1.0, sul=x != -26)
    b = p["Arcos"]
    vao(b, -39)
    vao(b, -13)
    vao(b, 39)
    # arco que caiu entre 0 e 26: ficam os tocos dos dois lados
    aduelas(b, T((13, 0, NA + 0.15)), RA, RA + 2.3, PF + 0.3, 17, cor=tom(PEDRA, 1.05), falta=tuple(range(3, 13)))

    def buraco(x, z):
        return 3.2 + (z - NA) * 0.26 + 1.2 * ruido(z * 0.6, 1) < x < 22.6 - (z - NA) * 0.12 + 1.2 * ruido(z * 0.6, 9)
    timpano(b, 0, 26, 13, buraco)
    # ponta leste: meio arco no ar, quebrado
    aduelas(b, T((65, 0, NA + 0.15)), RA, RA + 2.3, PF + 0.3, 17, cor=tom(PEDRA, 1.05), falta=tuple(range(0, 11)))

    def ponta(x, z):
        return x > 57.0 + (z - NA) * 0.33 + 1.3 * ruido(z * 0.7, 5)
    timpano(b, 52, 66, 65, ponta)
    b = p["Canal"]
    canal(b, TX + TL / 2 - 0.4, 0 + 3.6)
    canal(b, 3.6, 8.2, sem=lambda x, z: x > 6.4)
    canal(b, 21.4, 52)
    canal(b, 52, 62.6, sem=lambda x, z: x > 61.4)
    # chafariz de pedra: rostos nos pilares (por onde vazava água)
    for x in (-26, 0, 26, 52):
        mk = parede((x, -PF / 2 - 0.05, 27.5), (0, -1, 0))
        torno(b, [(2.0, 0), (2.15, 0.35), (1.8, 0.6), (0.01, 0.65)], 16, velho(tom(PEDRA, 1.08), V((x, -4, 27))), mk)
        for k in range(8):  # rosa dos ventos
            a = k / 8 * math.tau + math.pi / 2
            varrer(b, [(math.cos(a) * 0.2, math.sin(a) * 0.2, 0.7), (math.cos(a) * (1.6 if k % 2 == 0 else 1.05), math.sin(a) * (1.6 if k % 2 == 0 else 1.05), 0.66)], [(0.5, 0.2), (0.05, 0.08)], COBRE_V if k % 2 == 0 else tom(PEDRA, 0.8), up=Z, m=mk, perfil=QUAD)
    # ============================================================ o fio que cai do céu, o funil e a água que corre
    pa = p["PreviaAgua"]
    fx = 56.6
    pts = [V((fx + 0.25 * math.sin(k * 0.8), 0.2 * math.cos(k * 0.7), 43.4 + k * 9.5)) for k in range(17)]
    varrer(pa, pts, [(0.95 - 0.045 * k, 0.95 - 0.045 * k) for k in range(17)], lambda i, k, q: mix(AGUA_C, (0.98, 1, 1), 0.75 if k % 2 else 0.2), perfil=redondo(7), up=X_)
    pts = [V((fx + 0.9, 0.5, 44.0 + k * 11)) + V((0.5 * math.sin(k), 0.3 * math.cos(k * 1.7), 0)) for k in range(7)]
    varrer(pa, pts, [(0.26 - 0.03 * k,) * 2 for k in range(7)], (0.95, 0.99, 0.99), perfil=redondo(5), up=X_)
    agua_canal(p, 25.6, 56.7)
    agua_canal(p, TX + 2, 3.8)
    bf = p["Funil"]
    mf = T((fx, 0, 0))
    torno(bf, [(1.0, 38.4), (1.15, 39.4), (3.6, 42.6), (3.9, 43.0), (3.75, 43.2), (3.4, 42.7), (1.0, 39.5), (0.85, 38.4), (1.0, 38.4)], 16, lambda i, k, q: mix(COBRE_V, (0.62, 0.38, 0.24), 0.75 if (k + i) % 3 == 0 else 0.1), mf, tampas=False)
    aro(bf, 3.85, 0.16, (0.62, 0.40, 0.24), mf @ T((0, 0, 43.05)), n1=20)
    torno(pa, [(3.3, 42.5), (0.01, 42.55)], 14, AGUA_C, mf)
    espuma(pa, (fx, 0, 42.6), 1.6, 9)
    queda(pa, (fx, 0, 38.5), (fx, 0, CAN + 1.4), 1.4, 1.8, n=4, nl=4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            barra(bf, (fx + sx * 3.4, sy * 2.9, CAN + 3.1), (fx + sx * 2.2, sy * 2.0, 42.0), 0.42, 0.42, MAD_V, up=X_)
        barra(bf, (fx + sx * 3.0, -2.9, 39.6), (fx + sx * 3.0, 2.9, 39.6), 0.32, 0.4, MAD_ESC)
        barra(bf, (fx - 3.2, sx * 2.6, 40.6), (fx + 3.2, sx * 2.6, 39.4), 0.32, 0.3, MAD_ESC)
    # a placa de quem achou
    placa_madeira(bf, parede((49.6, -PF / 2 - 0.2, 41.0), (0, -1, 0), giro=-2), [("ÁGUA DOCE", 0.62, None), ("DE ONDE? NÃO SEI", 0.44, None)], 6.0, 2.2, passo=0.9)
    for x in (47.2, 52.0):
        barra(bf, (x, -PF / 2 + 0.2, CAN + 3), (x, -PF / 2 + 0.2, 42.6), 0.36, 0.36, MAD_ESC, up=X_)
    # ============================================================ remendo: cavaletes, calha furada e ponte de corda
    b = p["Remendo"]
    for x, base in ((9.6, -3.4), (17.0, -3.2)):
        topo = CAN - 0.5
        for sy in (-1, 1):
            barra(b, (x - 0.6, sy * 4.6, base - 1), (x, sy * 2.0, topo), 0.8, 0.8, MAD_V, up=X_)
            amarra(b, V((x - 0.3, sy * 3.2, (base + topo) / 2 + 1)), Z, 0.62, 4)
        for z in (2.6, 11.6, 20.6, 29.4):
            f = (z - base) / (topo - base)
            w = 4.6 - 2.6 * f
            barra(b, (x - 0.1, -w - 0.8, z), (x - 0.1, w + 0.8, z), 0.5, 0.6, MAD_ESC)
        for z0, z1 in ((2.6, 11.6), (11.6, 20.6), (20.6, 29.4)):
            w0, w1 = (4.6 - 2.6 * (z - base) / (topo - base) for z in (z0, z1))
            barra(b, (x + 0.35, -w0, z0), (x + 0.35, w1, z1), 0.42, 0.42, MAD)
            barra(b, (x - 0.5, w0, z0), (x - 0.5, -w1, z1), 0.42, 0.42, MAD_CL)
        barra(b, (x, -3.6, topo + 0.2), (x, 5.8, topo + 0.2), 0.8, 0.8, MAD_ESC)
    for z in (11.6, 20.6):
        barra(b, (9.6, -4.0 + z * 0.06, z + 0.6), (17.0, -4.0 + z * 0.06, z + 0.6), 0.5, 0.5, MAD_V)
        barra(b, (9.6, 4.0 - z * 0.06, z + 0.6), (17.0, 4.0 - z * 0.06, z + 0.6), 0.5, 0.5, MAD_V)
    cz = lambda x: CAN + 1.55 - (25.6 - x) * 0.028   # caimento da calha
    for s, d in ((-1, 0), (1, 0), (0, 0)):
        for x0, x1 in ((2.2, 10.6), (9.6, 18.6), (17.2, 26.4)):
            if s:
                tabua(b, (x0, s * 1.35, cz(x0) - 0.1), (x1, s * 1.35, cz(x1) - 0.1), 1.7, 0.22, tom(MAD_CL, rng.uniform(0.85, 1.08)), up=V((0, s, 0)), quebra=(0.3, 0.3), pregos=True)
            else:
                tabua(b, (x0, 0, cz(x0) - 0.95), (x1, 0, cz(x1) - 0.95), 2.8, 0.24, tom(MAD_V, rng.uniform(0.85, 1.08)), pregos=True)
    for k in range(7):
        x = 3.4 + k * 3.6
        for s in (-1, 1):
            barra(b, (x, s * 1.6, cz(x) - 1.5), (x, s * 1.6, cz(x) + 1.0), 0.3, 0.3, MAD_ESC, up=X_)
        barra(b, (x, -1.9, cz(x) - 1.35), (x, 1.9, cz(x) - 1.35), 0.34, 0.34, MAD_ESC)
        barra(b, (x, -1.8, cz(x) + 0.95), (x, 1.8, cz(x) + 0.95), 0.22, 0.22, MAD_ESC)
    n = 14
    superficie(pa, lambda u, v: V((2.6 + 23.4 * u, (v - 0.5) * 2.3, cz(2.6 + 23.4 * u) + 0.2 + 0.07 * math.sin(u * 40))), n, 2, lambda u, v: mix(AGUA_C, (1, 1, 1), 0.7 if rng.random() < 0.2 else 0), esp=0.1)
    for x, y, larg in ((6.3, -1.7, 0.7), (13.8, -1.7, 1.0), (20.5, 1.7, 0.6)):  # furos: três fios de água
        queda(pa, (x, y, cz(x) - 0.7), (x + 0.2, y * 1.5, 0.2), larg * 0.5, larg, n=12, nl=3)
        espuma(pa, (x + 0.2, y * 1.5, 0.05), 1.0, 7)
    tabua(b, (12.6, -1.52, cz(13) - 0.2), (15.2, -1.52, cz(13) + 0.2), 1.0, 0.16, MAD, up=V((0, -1, 0)), pregos=True)   # remendo no remendo
    # passarela com corrimão de corda ao lado da calha
    for k in range(22):
        x = 3.0 + k * 1.05
        if k in (8, 15):
            continue
        tabua(b, (x, 1.9, cz(x) - 1.0 - 0.7 * math.sin((x - 3) / 22 * math.pi)), (x, 5.6, cz(x) - 1.0 - 0.7 * math.sin((x - 3) / 22 * math.pi) + rng.uniform(-0.1, 0.1)), 0.9, 0.2, tom(MAD_V, rng.uniform(0.8, 1.15)), quebra=(0.2, 0.3))
    corda(b, V((2.4, 5.5, CAN + 3.4)), V((26.4, 5.5, CAN + 3.4)), queda=1.4, r=0.13, n=16)
    for k in range(9):
        x = 4.0 + k * 2.5
        q = CAN + 3.4 - 1.4 * math.sin((x - 2.4) / 24 * math.pi)
        corda_pts(b, [V((x, 5.5, q)), V((x, 5.45, cz(x) - 1.6))], 0.07, lados=3)
    for x in (2.2, 26.6):
        cilindro(b, V((x, 5.5, CAN - 1.6)), V((x, 5.5, CAN + 4.0)), 0.3, 0.26, MAD_ESC, 7)
    # entulho do arco caído
    b = p["Entulho"]
    mt = T((12.6, -3.2, -0.6)) @ R(24, "Z") @ R(64, "X")
    aduelas(b, mt, RA, RA + 2.3, 5.4, 17, cor=PEDRA, falta=tuple(range(0, 5)) + tuple(range(11, 17)), mare=MAR)
    for k in range(30):
        x, y = rng.gauss(13, 5.4), rng.gauss(-3, 5)
        q = noch(x, y, rng.uniform(0, 0.8) + (1.0 if k % 5 == 0 else 0))
        t = rng.uniform(1.4, 3.2)
        pedra_t(b, (0, 0, 0), (t * 1.4, t, t * 0.8), rng.uniform(0, 180), velho(PEDRA, q, MAR), T(q) @ R(rng.uniform(-25, 25), "X"), jit=0.1)
    for k in range(9):
        q = noch(66 + rng.gauss(0, 3), rng.gauss(0, 3.6), rng.uniform(0, 2.2))
        pedra_t(b, (0, 0, 0), (3.4, 2.4, 1.9), rng.uniform(0, 180), velho(PEDRA, q, MAR), T(q) @ R(rng.uniform(-25, 25), "X"), jit=0.1)
    marcas(p)
    casa(p, brilho, luzes, pa)
    # ============================================================ cracas, algas, hera, bichos
    b = p["Verde"]
    for x in PX:
        for k in range(5):
            cracas(b, V((x + rng.uniform(-3.4, 3.4), -PF / 2 - 0.45, rng.uniform(0.5, 2.0))), (0, -1, 0), 4, 0.9)
            alga(b, V((x + rng.uniform(-3.4, 3.4), -PF / 2 - 0.5, rng.uniform(0.2, 1.0))), (0, -1, 0), rng.uniform(1.4, 2.6), 0.6)
        for s in (-1, 1):
            if rng.random() < 0.9 and not (x == -26 and s < 0):
                hera(b, ramo((x + rng.uniform(-2, 2), s * (PF / 2 + 0.05), 6), rng.randint(5, 13), (0, 0, 1), (1, 0, 0), 1.9, 1.0), (0, s, 0), 1.9, 1.15)
    for k in range(15):  # hera caindo do canal
        x = rng.choice((rng.uniform(-60, 2), rng.uniform(27, 60)))
        s = -1 if k % 3 and abs(x + 26) > 5 else 1
        hera(b, ramo((x, s * (PF / 2 + 1.05), CAN + 0.2), rng.randint(3, 8), (0, 0, -1), (1, 0, 0), 1.7, 0.7), (0, s, 0), 2.6, 1.2)
    for k in range(16):
        x = rng.choice((rng.uniform(-60, 1), rng.uniform(28, 60)))
        capim(b, V((x, rng.choice((-1, 1)) * (PF / 2 - 0.7), CAN + 3.2)), rng.uniform(1.2, 2.4), 7)
    for k in range(34):
        x, y = TX + rng.gauss(0, 15), rng.gauss(-8, 12)
        if chao(x, y) > 1.2 and not (abs(x - TX) < TL / 2 + 0.6 and abs(y) < TL / 2 + 0.6) and not (abs(x - TX - 1) < 4 and y < -8):
            capim(b, noch(x, y, -0.1), rng.uniform(1.4, 2.8), 8)
    for q, g in ((V((39, 3.0, CAN + 3.3)), 200), (V((42, 2.8, CAN + 3.3)), 160), (V((4, -30, 20.6)), 240), (V((62, -1.6, 44)), 210)):
        gaivota(b, q, g)
    for q, g in ((V((-20, -36, 52)), 30), (V((30, 30, 58)), 200), (V((-62, 20, 60)), 120)):
        gaivota(b, q, g, voando=True)
    for x, y, r_ in ((78, -22, 5), (-100, 22, 5), (30, 34, 6), (-22, 36, 5), (-104, -34, 4.5), (72, 22, 5)):
        rochedo(p["Rochedos"], V((x, y, chao(x, y) + r_ * 0.55)), (r_, r_ * 0.8, r_ * 1.35), ROCHA, sub=2, mare=MAR, musgo=MUSGO, estratos=5)
    mar(p, MAR)
    return dict(titulo="Aqueduto da Nascente", historia=HIST,
                medidas="142 de comprimento, 43 de altura; arcos de 19 de vão por 31 de altura; canal de 4,4 de largura (dá para andar)",
                porta="casa da comporta: 5 x 8 studs, em arco, na ilhota",
                interior="a casa da medidora do mar: 25 garrafas (uma por ano), o gráfico da subida na parede, comporta de volante, cama e escada para o canal",
                cam=dict(frente=((-112, -112, 40), (-14, -2, 19)), tras=((104, 96, 58), (0, 2, 20)), detalhe=((-36, -25, 9.5), (-24.6, -3, 11)),
                         remendo=((-2, -38, 36), (17, 0, 29)), ceu=((37, -27, 42), (54.4, 0, 46.5)), casa=((-57, -44, 11), (TX, -5, 12.5)),
                         dentro=((TX - 2.4, -6.1, PZ + 6.4), (TX + 1.2, 4, PZ + 4.3))),
                lentes=dict(frente=30, tras=28, detalhe=26, remendo=26, ceu=26, casa=25, dentro=14),
                nomes_vistas=dict(detalhe="as marcas do mar no pilar", remendo="a calha que remendou o arco", ceu="o fio d'água que cai do céu", casa="a casa da comporta", dentro="as garrafas, uma por ano"),
                corte=None, chao=None, boneco=tuple(noch(TX + 7.6, -13.6)))


def marcas(p):
    """Riscos de até onde o mar subiu, no pilar x = -26: os velhos estão debaixo d'água, os próximos esperam."""
    b = p["Marcas"]
    y = -PF / 2 - 0.12
    x0 = -26
    # tábua de nível graduada
    for k in range(5):
        tabua(b, (x0 - 2.7, y - 0.1, 3.0 + k * 3.7), (x0 - 2.7, y - 0.1, 6.66 + k * 3.7), 0.9, 0.16, OSSO, up=V((0, -1, 0)))
        for j in range(6):
            cubo(b, (x0 - 2.7 + 0.18 * (j % 2 == 0), y - 0.21, 3.3 + k * 3.7 + j * 0.6), (0.9 if j % 2 == 0 else 0.5, 0.05, 0.12), (0.70, 0.18, 0.13) if k % 2 else FULIGEM)
    for z, txt, c, t in ((2.15, "ANO 25: HOJE", (0.94, 0.92, 0.84), 0.62), (4.9, "ANO 30", (0.94, 0.92, 0.84), 0.72), (7.9, "ANO 35", (0.94, 0.92, 0.84), 0.72), (11.0, "ANO 40", (0.94, 0.92, 0.84), 0.72), (14.2, "ANO 45", (0.94, 0.92, 0.84), 0.72)):
        yy = y - (0.42 if z < 2.4 else 0.02)
        superficie(b, lambda u, v: V((x0 - 1.9 + 5.2 * u, yy, z - 0.62 + 0.18 * v + 0.05 * math.sin(u * 17 + z))), 9, 1, c, esp=0.06)
        letreiro(b, txt, t, c, parede((x0 + 0.75, yy, z), (0, -1, 0)), esp=0.05)
    superficie(b, lambda u, v: V((x0 - 1.9 + 5.2 * u, y, 17.0 + 0.3 * v + 0.05 * math.sin(u * 17))), 9, 1, (0.72, 0.18, 0.13), esp=0.06)
    letreiro(b, "AQUI EU", 0.8, (0.72, 0.18, 0.13), parede((x0 + 0.6, y, 18.9), (0, -1, 0), giro=-3), esp=0.05)
    letreiro(b, "ME MUDO", 0.8, (0.72, 0.18, 0.13), parede((x0 + 0.6, y, 17.8), (0, -1, 0), giro=-3), esp=0.05)
    # o balde de tinta pendurado e a tábua de andaime de quem risca
    for s in (-1, 1):
        corda_pts(b, [V((x0 + s * 2.6, -PF / 2 - 1.3, CAN + 0.4)), V((x0 + s * 2.6, -PF / 2 - 1.5, 10.9))], 0.1)
        corda_pts(b, [V((x0 + s * 2.6, -PF / 2 - 1.5, 10.9)), V((x0 + s * 2.6, -PF / 2 - 0.7, 9.45))], 0.08)
        corda_pts(b, [V((x0 + s * 2.6, -PF / 2 - 1.5, 10.9)), V((x0 + s * 2.6, -PF / 2 - 2.4, 9.45))], 0.08)
    for k in range(2):
        tabua(b, (x0 - 3.4, -PF / 2 - 1.05 - k * 0.95, 9.3), (x0 + 3.4, -PF / 2 - 1.05 - k * 0.95, 9.3), 0.9, 0.22, MAD_CL, quebra=(0.2, 0.2))
    torno(b, [(0.42, 0), (0.55, 0.8), (0.5, 0.8), (0.4, 0.3), (0.01, 0.3)], 9, [FERRO, FERRO, OSSO, OSSO], T((x0 + 2.5, -PF / 2 - 1.9, 9.45)))
    barra(b, (x0 + 2.5, -PF / 2 - 1.9, 9.8), (x0 + 2.8, -PF / 2 - 2.1, 11.0), 0.1, 0.1, MAD_CL, up=X_)


def casa(p, brilho, luzes, pa):
    """Casa da Comporta: torre onde o canal termina. O quarto da medidora embaixo, a roda d'água do lado."""
    b = p["Torre"]
    L, ALT = TL, 43.0
    h2 = L / 2
    cc = PEDRA
    porta = (h2 + 1.0, 2.5, PZ, PZ + 5.5, True)
    TT = T((TX, 0, 0))
    q = [V((-h2, -h2 + 1.1, 0)), V((h2, -h2 + 1.1, 0)), V((h2 - 1.1, -h2, 0)), V((h2 - 1.1, h2, 0)), V((h2, h2 - 1.1, 0)), V((-h2, h2 - 1.1, 0)), V((-h2 + 1.1, h2, 0)), V((-h2 + 1.1, -h2, 0))]
    jan = (4.4, 1.3, PZ + 3.2, PZ + 6.0, True)
    alto = [(h2, 1.5, 21.0, 25.0, True)]
    muro(b, q[0], q[1], ALT - 3, 2.2, cc, 1.9, (2.8, 4.4), [porta, (h2 + 6.0, 0.9, PZ + 3.4, PZ + 5.6, True)] + alto, m=TT, z0=-1)
    muro(b, q[2] + Y_ * 2.2, q[3] - Y_ * 2.2, ALT - 3, 2.2, cc, 1.9, (2.8, 4.4), [(h2 - 2.2, 2.1, CAN, CAN + 3.4, True)] + [], m=TT, z0=-1)
    muro(b, q[4], q[5], ALT - 3, 2.2, cc, 1.9, (2.8, 4.4), [(h2, 1.6, PZ + 3.4, PZ + 6.0, True)] + alto, m=TT, z0=-1)
    muro(b, q[6] - Y_ * 2.2, q[7] + Y_ * 2.2, ALT - 3, 2.2, cc, 1.9, (2.8, 4.4), [(h2 - 2.2 - 3.2, 1.3, PZ + 3.4, PZ + 6.0, True)] + [(h2 - 2.2, 1.5, 21, 25, True)], m=TT, z0=-1)
    for z, s in ((-0.4, 1.6), (15.4, 1.0), (30.6, 1.0), (ALT - 3.6, 1.6)):
        for lado in range(4):
            ml = TT @ R(90 * lado, "Z")
            for k in range(4):
                l = (L + s) / 4
                c = V((-(L + s) / 2 + l * (k + 0.5), -h2 - s / 4 + 0.3, z))
                if z < 2 and lado == 0 and k in (2,):
                    continue
                pedra_t(b, c, (l - 0.05, s / 2 + 1.0, 1.0 if z > 2 else 4.4), 0, velho(tom(cc, 1.08), ml @ c, None, 0.4), ml, jit=0.04)
    for z in (13.6,):   # laje do teto do quarto e laje do canal
        pedra_t(b, (0, 0, z), (L - 4, L - 4, 0.8), 0, tom(cc, 0.8), TT)
    aduelas(p["Molduras"], TT @ T((1.0, -h2 + 1.0, PZ + 5.5)), 2.5, 4.0, 3.0, 9, cor=tom(MARMORE, 0.98), chave=1.16)
    m2 = p["Molduras"]
    for s in (-1, 1):
        for k in range(3):
            pedra_t(m2, (1.0 + s * 3.2, -h2 + 1.0, PZ + 0.92 + k * 1.84), (1.4, 3.0, 1.78), 0, velho(MARMORE, V((TX, -9, 5))), TT, jit=0.03)
    for lado, x, z, w, h in ((0, 0, 21, 1.5, 4), (2, 0, 21, 1.5, 4), (3, 0, 21, 1.5, 4), (0, 6.0, PZ + 3.4, 0.9, 2.2), (2, 0, PZ + 3.4, 1.6, 2.6), (3, 3.2, PZ + 3.4, 1.3, 2.6)):
        ml = TT @ R(-90 * lado if lado != 3 else -90, "Z")
        ml = TT @ R({0: 0, 2: 180, 3: -90}[lado], "Z")
        aduelas(m2, ml @ T((x, -h2 + 0.9, z + h)), w, w + 0.8, 2.8, 7, cor=MARMORE)
        pedra_t(m2, (x, -h2 + 0.7, z - 0.3), (w * 2 + 2, 3.2, 0.6), 0, MARMORE, ml, jit=0.03)
        for k in (-1, 0, 1):
            barra(m2, (x + k * w * 0.5, -h2 + 1.2, z), (x + k * w * 0.5, -h2 + 1.2, z + h + w * 0.8), 0.18, 0.18, MAD_ESC, up=Y_, m=ml, perfil=QUAD)
        barra(m2, (x - w, -h2 + 1.2, z + h * 0.6), (x + w, -h2 + 1.2, z + h * 0.6), 0.18, 0.18, MAD_ESC, m=ml, perfil=QUAD)
        if z < 15 or lado == 0:
            cubo(brilho, (x, -h2 + 1.5, z + h * 0.55), (w * 1.9, 0.08, h * 1.05), VIDRO_ACESO, ml)
    # folha da porta aberta para fora, soleira e degraus
    mp = TT @ T((-1.5, -h2 - 0.3, PZ)) @ R(-128, "Z")
    for k in range(4):
        x = 0.6 + k * 1.2
        tabua(m2, (x, 0, 0.1), (x, 0, 5.5 + 2.4 * math.sqrt(max(0.02, 1 - ((x - 2.5) / 2.5) ** 2))), 1.14, 0.3, tom((0.30, 0.46, 0.48), rng.uniform(0.88, 1.1)), up=Y_, m=mp)
    for z in (1.4, 5.0):
        barra(m2, (0, -0.22, z), (4.4, -0.22, z), 0.5, 0.14, FERRO, m=mp, perfil=QUAD)
        barra(m2, (0, 0.22, z), (4.4, 0.22, z), 0.5, 0.14, FERRO, m=mp, perfil=QUAD)
    for k in range(2):
        pedra_t(m2, (1.0, -h2 - 1.0 - k * 1.5, PZ - 0.35 - k * 0.6), (8 + k, 1.6, 0.7), 0, velho(CALCARIO, V((TX, -10, 2))), TT, jit=0.05)
    placa_madeira(m2, TT @ parede((1.0, -h2 - 0.35, PZ + 11.0), (0, -1, 0), giro=2), [("CASA DA COMPORTA", 0.62, None), ("ÁGUA DE GRAÇA. TRAGA A GARRAFA.", 0.36, None)], 9.4, 2.4, passo=1.0)
    # telhado de madeira e telha de cobre, chaminé
    tl = p["Telhado"]
    n = 20
    for lado in range(4):
        ml = TT @ R(90 * lado, "Z")
        for i in range(8):
            f0, f1 = i / 8, (i + 1.35) / 8
            w0 = (h2 + 1.7) * (1 - f0) + 0.4
            nn_ = max(1, int(w0 * 2 / 2.1))
            for k in range(nn_):
                x = -w0 + (k + 0.5) * 2 * w0 / nn_
                y0, y1 = -(h2 + 1.7) * (1 - f0) - 0.2, -(h2 + 1.7) * (1 - min(f1, 1))
                za, zb = ALT - 2.8 + 12 * f0, ALT - 2.8 + 12 * min(f1, 1)
                if rng.random() < 0.05:
                    continue
                varrer(tl, [(x, y0, za), (x * (1 - 0.5 * (f1 - f0)), y1, zb - 0.15)], (2 * w0 / nn_ - 0.1, 0.24), mix(COBRE_V, (0.40, 0.30, 0.22), rng.uniform(0, 0.5)), up=Z, m=ml, perfil=QUAD, jit=0.05)
    adicionar(tl, [(-h2 - 1, -h2 - 1, ALT - 3.0), (h2 + 1, -h2 - 1, ALT - 3.0), (h2 + 1, h2 + 1, ALT - 3.0), (-h2 - 1, h2 + 1, ALT - 3.0), (0, 0, ALT + 8.8)], [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], MAD_ESC, TT)
    torno(tl, [(0.8, ALT + 8.4), (0.9, ALT + 9.2), (0.3, ALT + 9.8), (0.16, ALT + 14)], 8, COBRE_V, TT)
    mg = TT @ T((0, 0, ALT + 13.2)) @ R(28, "Z")     # cata-vento em forma de gota
    barra(tl, (-2.4, 0, 0), (2.0, 0, 0), 0.16, 0.16, FERRO, m=mg, perfil=QUAD)
    adicionar(tl, [(2.0, 0, 0.6), (2.0, 0, -0.6), (3.2, 0, 0)], [(0, 1, 2), (2, 1, 0)], FERRO, mg, fora=False)
    adicionar(tl, [(-3.6, 0, 0)] + [(-2.4 + 0.75 * math.cos(math.radians(a)), 0, 0.75 * math.sin(math.radians(a))) for a in range(-130, 131, 26)], [tuple(range(12)), tuple(reversed(range(12)))], (0.42, 0.66, 0.72), mg, fora=False)
    # bica: a água sai da torre, cai na roda e no tanque
    ro = p["Roda"]
    bx = -6.0
    for s in (-1, 1):
        tabua(ro, (TX + bx + s * 1.0, -h2 + 1, 30.0), (TX + bx + s * 1.0, -h2 - 4.6, 29.4), 1.3, 0.24, MAD_V, up=V((s, 0, 0)))
    tabua(ro, (TX + bx, -h2 + 1, 29.4), (TX + bx, -h2 - 4.8, 28.8), 2.0, 0.26, MAD_V)
    barra(ro, (TX + bx, -h2 + 0.2, 25.4), (TX + bx, -h2 - 3.6, 28.6), 0.5, 0.5, MAD_ESC)
    agua_y = -h2 - 4.8
    superficie(pa, lambda u, v: V((TX + bx + (v - 0.5) * 1.6, -h2 + 0.8 - 5.6 * u, 29.95 - 0.6 * u)), 6, 2, AGUA_C, esp=0.12)
    RR = 6.4
    cy, cz_ = agua_y - 0.2, 8.6
    queda(pa, (TX + bx, agua_y, 29.4), (TX + bx, agua_y - 1.0, cz_ + RR - 0.3), 1.5, 1.8, avanca=0.4, n=10, nl=5)
    queda(pa, (TX + bx, cy - 3.8, cz_ + 3.8), (TX + bx, cy - 4.6, 2.4), 1.7, 2.3, n=6, nl=5)
    mr = T((TX + bx, cy, cz_)) @ R(90, "Y")
    for s in (-1, 1):
        aro(ro, RR, 0.34, MAD_ESC, mr @ T((0, 0, s * 1.3)), n1=24)
        aro(ro, RR * 0.56, 0.24, MAD_ESC, mr @ T((0, 0, s * 1.3)), n1=16)
    for k in range(16):
        a = k / 16 * math.tau
        d = V((math.cos(a), math.sin(a), 0))
        if k % 2 == 0:
            for s in (-1, 1):
                barra(ro, tuple(d * 0.4 + Z * s * 1.3), tuple(d * RR + Z * s * 1.3), 0.4, 0.3, MAD_V, up=Z, m=mr)
        varrer(ro, [d * (RR - 1.4) - Z * 1.3, d * (RR - 1.4) + Z * 1.3], (0.2, 2.6), tom(MAD_CL, rng.uniform(0.8, 1.05)), up=d, m=mr, perfil=QUAD)
    cilindro(ro, (0, 0, -3.0), (0, 0, 3.4), 0.5, 0.5, FERRO, 9, mr)
    for x in (TX + bx - 2.8, TX + bx + 3.0):
        for s in (-1, 1):
            barra(ro, (x, cy + s * 2.6, 0.6), (x, cy, cz_ - 0.2), 0.7, 0.7, MAD_ESC, up=X_)
    pt = V((TX + bx, cy - 1.4, 0))   # tanque
    for g in range(0, 360, 30):
        a = math.radians(g)
        c = pt + V((math.cos(a) * 5.4, math.sin(a) * 6.6, 2.4))
        if c.y > -h2 - 0.6:
            continue
        pedra_t(ro, c, (3.2, 1.2, 2.6), g + 90, velho(CALCARIO, c), jit=0.07)
    torno(pa, [(5.0, 2.7), (0.01, 2.74)], 16, AGUA_C, T((pt.x, pt.y, 0)) @ E(1, 1.2, 1))
    espuma(pa, (TX + bx, cy - 4.6, 2.75), 1.7, 14)
    # quintal da medidora: horta, garrafões cheios, carrinho, vara de medir, bote
    ad = p["Aderecos"]
    for k in range(3):
        q = noch(TX + 11.5, -12.5 - k * 3.4, 0.35)
        for s in (-1, 1):
            barra(ad, q + V((-3, s * 1.0, 0)), q + V((3, s * 1.0, 0)), 0.5, 0.5, MAD_V)
        cubo(ad, q, (5.8, 1.7, 0.5), (0.30, 0.22, 0.15))
        for j in range(5):
            capim(ad, q + V((-2.4 + j * 1.2, 0, 0.2)), 1.1 + 0.4 * (k == 1), 6, (0.38, 0.56, 0.26) if k != 1 else (0.50, 0.60, 0.28), abre=1.2)
            if k == 1:
                bola(ad, q + V((-2.4 + j * 1.2, -0.4, 0.45)), 0.36, (0.84, 0.44, 0.18), lados=6)
    for k in range(6):
        garrafao(ad, brilho, noch(TX + 6.0 + (k % 3) * 1.5, -11.2 - (k // 3) * 1.5, 0.1), 1.0)
    q = noch(TX + 11.5, -23)
    cilindro(ad, q - Z, q + Z * 7.4, 0.2, 0.2, MAD_CL, 6)
    for j in range(7):
        aro(ad, 0.24, 0.06, PANO_VERM if j % 2 else OSSO, T(q + Z * (1 + j)), n1=6)
    placa_madeira(ad, T(q + V((0, -0.3, 5.6))) @ parede((0, 0, 0), (-0.3, -1, 0), giro=-4), [("NÃO BEBA O MAR", 0.42, None), ("ELE NOTA", 0.42, None)], 4.8, 1.9, passo=0.72)
    from lote2_naufragio import bote
    bote(ad, T((TX - 4, -29.5, 0.1)) @ R(158, "Z") @ R(3, "X"), comp=12, faixa=(0.38, 0.56, 0.60))
    barril(ad, T(noch(TX + 12.5, -8.4, -0.1)), cheio=(0.50, 0.74, 0.78))
    fogueira(ad, brilho, noch(TX - 15, -12, 0.1), luzes, 1.3)
    lampiao(ad, brilho, V((TX + 5.2, -h2 - 1.0, PZ + 5.8)), luzes=luzes, esc=1.1)
    barra(ad, (TX + 5.2, -h2 + 0.2, PZ + 8.0), (TX + 5.2, -h2 - 1.3, PZ + 8.0), 0.24, 0.24, FERRO, perfil=QUAD)
    por_dentro(p, brilho, luzes, pa)


def garrafao(b, brilho, c, esc=1.0, nivel=0.7, cor=(0.52, 0.70, 0.66)):
    """Garrafão de vidro com água e rolha."""
    m = T(c) @ E(esc)
    torno(b, [(0.55, 0), (0.62, 0.15), (0.62, 1.15), (0.5, 1.5), (0.2, 1.75), (0.18, 2.1), (0.24, 2.15)], 9, [tom(cor, 0.8), tom(cor, 0.85), cor, tom(cor, 1.12), tom(cor, 1.15), cor], m)
    cilindro(b, (0, 0, 2.1), (0, 0, 2.4), 0.14, 0.17, (0.62, 0.46, 0.28), 6, m)


def por_dentro(p, brilho, luzes, pa):
    b = p["Interior"]
    L = TL / 2 - 2.2       # meio lado livre: 6,8
    mi = T((TX, 0, PZ))
    k, x = 0, -L
    while x < L:
        w = min(1.36, L - x)
        tabua(b, (x + w / 2, -L - 2.0, -0.14), (x + w / 2, L, -0.14), w - 0.05, 0.28, tom(MAD_CL, rng.uniform(0.70, 0.95)), m=mi, pregos=True)
        x += w
    for y in (-4.4, 0, 4.4):  # vigas do teto
        barra(b, (-L, y, 10.2), (L, y, 10.2), 0.8, 0.8, MAD_ESC, m=mi)
    # estante das garrafas: uma por ano, da mais turva para a mais clara (parede do fundo, x < 3)
    sx0, sx1 = -6.4, 2.6
    for i, z in enumerate((1.0, 3.5, 6.0, 8.5)):
        if i < 3:
            tabua(b, (sx0, L - 0.9, z), (sx1, L - 0.9, z), 1.7, 0.22, MAD_V, m=mi)
    for x in (sx0, (sx0 + sx1) / 2, sx1):
        barra(b, (x, L - 0.9, 0), (x, L - 0.9, 8.6), 1.7, 0.26, MAD_ESC, up=X_, m=mi)
    ano = 1
    for z in (6.1, 3.6, 1.1):
        for k in range(9):
            if ano > 25:
                break
            x = sx0 + 0.62 + k * 0.97 + (0.12 if k >= 5 else 0)
            f = ano / 25
            c = mix((0.40, 0.42, 0.26), (0.46, 0.84, 0.92), f)
            mg = mi @ T((x, L - 1.0, z)) @ E(0.62)
            torno(b, [(0.5, 0), (0.6, 0.12), (0.6, 1.5), (0.44, 1.9), (0.2, 2.2), (0.18, 2.7), (0.26, 2.75)], 8, [c, c, c, tom((0.72, 0.82, 0.78), 1.0), tom((0.72, 0.82, 0.78), 1.05), (0.72, 0.82, 0.78)], mg)
            cilindro(b, (0, 0, 2.7), (0, 0, 3.05), 0.15, 0.18, (0.60, 0.44, 0.28), 6, mg)
            cubo(b, (0, -0.62, 0.8), (0.62, 0.05, 0.56), PAPEL, mg)
            letreiro(b, str(ano), 0.44, (0.2, 0.14, 0.1), mg @ parede((0, -0.66, 0.8), (0, -1, 0)), esp=0.02)
            if ano == 25:
                torno(brilho, [(0.4, 0.2), (0.44, 1.3), (0.01, 1.5)], 7, (0.60, 0.95, 1.0), mi @ T((x, L - 1.0, z)) @ E(0.75))
            ano += 1
    luzes.append(mi @ V((-1.6, L - 3.0, 4.4)))
    # comporta de volante: cano que desce do canal
    mc = mi @ T((5.0, L - 1.6, 0))
    cilindro(b, (0, 0, 0), (0, 0, 11), 0.8, 0.8, mix(COBRE_V, FERRUGEM, 0.3), 11, mc)
    for z in (0.3, 3.0, 6.4, 9.6):
        torno(b, [(1.0, -0.2), (1.12, 0), (1.0, 0.2)], 11, FERRUGEM, mc @ T((0, 0, z)))
    cilindro(b, (0, -0.6, 4.6), (0, -1.9, 4.6), 0.3, 0.24, FERRO, 8, mc)
    mv = mc @ T((0, -1.9, 4.6)) @ R(90, "X")
    aro(b, 1.35, 0.15, PANO_VERM, mv, n1=18)
    for k in range(5):
        a = k / 5 * math.tau
        barra(b, (0, 0, 0), (math.cos(a) * 1.35, math.sin(a) * 1.35, 0), 0.14, 0.14, PANO_VERM, up=Z, m=mv, perfil=QUAD)
    varrer(b, [(0, -0.5, 1.8), (0, -1.3, 1.8), (0, -1.5, 1.3)], (0.36, 0.36), LATAO, up=X_, m=mc, perfil=redondo(7))
    torno(b, [(0.6, 0), (0.75, 1.0), (0.68, 1.0), (0.55, 0.7), (0.01, 0.7)], 10, [MAD, MAD, AGUA_C, AGUA_C], mc @ T((0, -1.55, 0)))
    placa_madeira(b, mc @ parede((0, -1.15, 7.7), (0, -1, 0)), [("ABRIR DEVAGAR", 0.28, None)], 2.8, 0.7, tabuas=1, pregos=False)
    # gráfico na parede leste: o mar subindo, ano a ano
    mg = mi @ parede((L - 0.05, -1.4, 5.2), (-1, 0, 0))
    cubo(b, (0, 0, 0.05), (7.4, 4.8, 0.1), PAPEL, mg)
    for sx, sy, a, c in ((0, 2.45, 7.8, 0.26), (0, -2.45, 7.8, 0.26), (3.8, 0, 0.26, 5.1), (-3.8, 0, 0.26, 5.1)):
        cubo(b, (sx, sy, 0.1), (a, c, 0.24), MAD, mg)
    letreiro(b, "O MAR, ANO A ANO", 0.42, (0.2, 0.14, 0.1), mg @ T((-0.4, 1.95, 0.11)), esp=0.03)
    for k in range(6):
        cubo(b, (-0.1, -1.6 + k * 0.6, 0.11), (6.4, 0.03, 0.02), (0.6, 0.5, 0.4), mg)
    barra(b, (-3.3, -1.8, 0.12), (3.3, -1.8, 0.12), 0.07, 0.04, FULIGEM, m=mg, perfil=QUAD)
    barra(b, (-3.3, -1.8, 0.12), (-3.3, 1.6, 0.12), 0.07, 0.04, FULIGEM, up=Z, m=mg, perfil=QUAD)
    pts = [V((-3.2 + k * 0.2, -1.7 + 0.0042 * k * k + 0.03 * math.sin(k), 0.14)) for k in range(26)]
    varrer(b, pts, (0.1, 0.04), (0.16, 0.36, 0.52), up=Z, m=mg, perfil=QUAD)
    pts = [V((-3.2 + k * 0.2, -1.7 + 0.0042 * k * k, 0.14)) for k in range(26, 29)]
    for q in pts:
        cubo(b, q, (0.1, 0.1, 0.04), (0.72, 0.18, 0.13), mg)
    letreiro(b, "CASA", 0.26, (0.72, 0.18, 0.13), mg @ T((2.7, 1.15, 0.12)), esp=0.03)
    barra(b, (-3.2, 1.55 - 0.7, 0.13), (3.2, 1.55 - 0.7, 0.13), 0.06, 0.03, (0.72, 0.18, 0.13), m=mg, perfil=QUAD)
    # escrivaninha embaixo do gráfico: diário, prumo, luneta, vela
    md = mi @ T((L - 1.5, -1.6, 0))
    for k in range(3):
        tabua(b, (-1.1 + k * 0.95, -2.9, 2.6), (-1.1 + k * 0.95, 2.9, 2.6), 0.92, 0.22, MAD_CL, m=md)
    for sx in (-1.2, 1.0):
        for sy in (-2.6, 2.6):
            barra(b, (sx, sy, 0), (sx, sy, 2.5), 0.3, 0.3, MAD_ESC, up=X_, m=md)
    for s in (-1, 1):
        cubo(b, (-0.4, s * 0.66, 2.8), (1.6, 1.25, 0.12), PAPEL, md @ T((0, 0, 0)) @ R(s * 4, "X") if False else md)
    for k in range(6):
        cubo(b, (-0.95 + k * 0.22, -0.66, 2.88), (0.04, 1.0, 0.02), (0.2, 0.14, 0.1), md)
    torno(b, [(0.02, 0), (0.26, 0.5), (0.2, 0.8), (0.05, 0.95)], 8, LATAO, md @ T((0.4, 2.0, 2.72)))
    rolo(b, mi @ V((L - 1.6, -3.4, 2.75)), 0.4, 3)
    vela(b, brilho, (0.5, -1.9, 2.72), 0.9, 0.17, m=md, luzes=luzes)
    torno(b, [(0.85, 1.6), (0.9, 1.72), (0.85, 1.84)], 10, MAD_CL, md @ T((-2.6, 0.2, 0)))
    for k in range(3):
        a = k * 2.1
        barra(b, (math.cos(a) * 0.7, math.sin(a) * 0.7, 0), (math.cos(a) * 0.4, math.sin(a) * 0.4, 1.6), 0.2, 0.2, MAD_ESC, up=X_, m=md @ T((-2.6, 0.2, 0)))
    # cama alta na parede oeste, com caixas embaixo (ela dorme alto por precaução)
    mb = mi @ T((-L + 1.7, 0.6, 0))
    for sx in (-1.4, 1.4):
        for sy in (-3.4, 3.4):
            barra(b, (sx, sy, 0), (sx, sy, 5.4 if sy > 0 else 4.6), 0.4, 0.4, MAD_ESC, up=X_, m=mb)
    for s in (-1.4, 1.4):
        barra(b, (s, -3.4, 3.4), (s, 3.4, 3.4), 0.3, 0.7, MAD, m=mb)
    for k in range(6):
        tabua(b, (-1.4, -3 + k * 1.2, 3.5), (1.4, -3 + k * 1.2, 3.5), 1.0, 0.16, MAD_CL, m=mb)
    superficie(b, lambda u, v: V(((u - 0.5) * 2.7, -3.2 + v * 6.4, 4.1 + 0.16 * math.sin(u * math.pi) + 0.05 * math.sin(v * 14))), 5, 7, OSSO, esp=0.7, m=mb)
    superficie(b, lambda u, v: V(((u - 0.5) * 3.1, -3.3 + v * 4.6, 4.62 + 0.16 * math.sin(u * math.pi) + 0.07 * math.sin(v * 11 + u * 6) - 0.9 * max(0, abs(u - 0.5) * 2 - 0.8) * 5 * 0.4)), 8, 8, lambda u, v: (0.30, 0.48, 0.54) if int(v * 8) % 2 else (0.86, 0.80, 0.66), esp=0.14, m=mb)
    bola(b, (0, 2.5, 4.75), 0.75, OSSO, mb, lados=8, achata=0.5)
    caixote(b, mb @ T((0, 1.6, 0)), 2.2, texto="26")
    placa_madeira(b, mi @ parede((-L + 0.1, 0.4, 7.9), (1, 0, 0)), [("DURMA ALTO", 0.4, None)], 3.8, 0.9, tabuas=1)
    # escada para o alçapão do canal
    e0, e1 = V((4.0, -L + 1.1, 0)), V((5.9, -L + 1.1, 10.6))
    for s in (-0.8, 0.8):
        barra(b, e0 + V((0, s, 0)), e1 + V((0, s, 0)), 0.28, 0.28, MAD, up=Y_, m=mi)
    for k in range(9):
        q = e0.lerp(e1, (k + 0.7) / 9.4)
        barra(b, q - Y_ * 1.0, q + Y_ * 1.0, 0.22, 0.22, MAD_CL, m=mi)
    lampiao(b, brilho, (0.6, 0.4, 7.6), m=mi, luzes=luzes, esc=1.0)
    superficie(b, lambda u, v: V((-2.4 + 5 * u, -2.6 + 3.8 * v, 0.05 + 0.03 * math.sin(u * 20))), 8, 5, lambda u, v: (0.30, 0.48, 0.54) if min(u, v, 1 - u, 1 - v) > 0.16 else PANO, esp=0.05, m=mi)
