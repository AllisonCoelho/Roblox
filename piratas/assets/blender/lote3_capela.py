"""Marco do lote 3: a Capela dos Caídos. O sino toca antes de alguém cair; cada caído tem uma vela."""
from lote3_base import *

HIST = ("Ninguém puxa a corda, mas o sino toca sozinho na véspera de alguém cair. A veleira escuta e acende uma vela. Vela acesa é gente "
        "que caiu e ainda não apareceu. Quem se salva vem até aqui, acha a própria vela e sopra. A última do altar é nova, está acesa "
        "desde ontem e a etiqueta só tem um ponto de interrogação: é a sua. O vitral mostra os mares empilhados. Falta o vidro de cima, "
        "e ninguém lembra o que estava desenhado nele.")
V = Vector
MAR = -1.3
PED = (0.62, 0.62, 0.56)
PED_CL = (0.74, 0.72, 0.64)
NX, NY0, NY1 = 13.0, -24.0, 22.0       # meia largura da nave, fachada e fundo (eixos das paredes)
PZ = 0.9                               # piso da nave
SX0, SX1, SY0, SY1 = 14.4, 33.0, 0.0, 18.6   # sacristia por fora
FERR = (0.24, 0.25, 0.26)
TELHA = (0.52, 0.28, 0.20)


def chao(x, y):
    d = math.hypot((x - 2) / 47, (y + 4) / 45) + 0.10 * ruido(x * 0.05, y * 0.05)
    z = 0.75 - 4.4 * suave(0.72, 1.18, d) + 0.35 * ruido(x * 0.11, y * 0.11)
    for cx, cy, r in ((-31, -34, 6), (30, -22, 7), (-24, 30, 7)):   # poças da mata encharcada
        z -= 2.6 * math.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / r ** 2))
    dentro = max(abs(x) - NX, NY0 - y, y - NY1)
    return z + (0.55 - z) * suave(5.0, 1.0, dentro)


def no_chao(x, y, dz=0.0):
    return V((x, y, chao(x, y) + dz))


def capela(p, brilho, luzes):
    # ============================================================ chão da mata
    def cor(x, y, z, inc):
        c = mix((0.34, 0.40, 0.22), (0.44, 0.48, 0.27), 0.5 + 0.5 * ruido(x * 0.12, y * 0.12))
        c = mix(c, (0.38, 0.30, 0.20), suave(0.05, 0.45, ruido(x * 0.09 + 5, y * 0.09)) * 0.7)
        c = mix(c, (0.30, 0.25, 0.17), suave(-0.6, -1.4, z))
        return mix(c, (0.22, 0.32, 0.27), suave(-1.5, -3.4, z))
    terreno(p["Terreno"], chao, cor, -72, 74, -74, 68, 66, 64)
    nave(p, brilho, luzes)
    vitral(p, brilho, luzes)
    altar(p, brilho, luzes)
    sacristia(p, brilho, luzes)
    cemiterio(p, brilho, luzes)
    mata(p)
    mar(p, MAR)
    return dict(titulo="Capela dos Caídos", historia=HIST,
                medidas="nave de 28 x 48, fachada de 41 até a cruz do sino; com a sacristia e o quintal, 90 x 80",
                porta="portal da nave de 7 x 13 studs, sem folhas; porta da sacristia de 4,8 x 8",
                interior="nave a céu aberto com mais de 150 velas; na sacristia, a oficina da veleira: tacho de cera, velas penduradas, livro dos nomes e cama",
                cam=dict(frente=((-62, -98, 34), (3, -4, 14)), tras=((70, 88, 46), (3, 0, 11)), detalhe=((-19, -66, 13), (1.6, -22, 22)),
                         nave=((-2.2, -20.5, 8.6), (0.8, 20, 9.2)), altar=((4.0, 5.6, 6.6), (-0.5, 17.4, 5.0)), tumulos=((-44, -36, 8), (-25, -13, 2.6)),
                         dentro=((SX0 + 3.4, SY0 + 3.3, 7.6), (SX1 - 6.6, SY1 - 5.4, 4.6))),
                lentes=dict(frente=32, tras=30, detalhe=26, nave=19, altar=24, tumulos=28, dentro=14),
                nomes_vistas=dict(detalhe="o sino que toca sozinho", nave="a nave das velas", altar="a última vela é a sua", tumulos="para quem não chegou", dentro="a oficina da veleira"),
                corte=None, chao=None, boneco=tuple(no_chao(-6.5, -31)))


def nave(p, brilho, luzes):
    # ============================================================ piso
    b = p["Piso"]
    lajes(b, -NX + 1, NX - 1, NY0 - 0.6, NY1 - 1, lambda x, y: PZ - 0.42 + 0.22 * ruido(x * 0.2, y * 0.2), PED_CL, (2.8, 4.4), 3.3, dentro=lambda x, y: math.hypot(x + 6.5, y - 5.5) > 2.8, afunda=0.16, falta=0.05)
    lajes(b, -4.6, 5, -46, NY0 - 1.8, lambda x, y: chao(x, y) + 0.05, PED, (2.4, 4.0), 3.2, afunda=0.2, falta=0.16)
    for k in range(3):
        pedra_t(b, (0, NY0 - 2.2 - k * 1.5, 0.62 - k * 0.34), (12 + k * 1.6, 1.6, 0.7), 0, velho(PED_CL, V((0, -26, 0)), None, 0.5), jit=0.05)
    # ============================================================ paredes laterais em ruína, com janelas em ponta e contrafortes
    b = p["Paredes"]
    jan = [(6.5 + k * 11.0, 1.9, 6.4, 13.0, "ogiva") for k in range(4)]

    def topo_o(s):   # oeste: s cresce para o fundo; roída no meio
        return 20.5 - 9.5 * math.exp(-((s - 24) / 5.5) ** 2) + 1.4 * ruido(s * 0.35, 2) + (0 if s > 6 else (6 - s) * 0.5)

    def topo_l(s):
        return 20.5 - 7.0 * math.exp(-((s - 10) / 4.6) ** 2) + 1.3 * ruido(s * 0.35, 7)
    L = NY1 - NY0
    muro(b, (-NX, NY0, 0), (-NX, NY1, 0), 21.2, 2.0, PED, 1.62, (2.6, 4.2), jan, topo_o, z0=-0.6)
    muro(b, (NX, NY0, 0), (NX, NY1, 0), 21.2, 2.0, PED, 1.62, (2.6, 4.2), jan[:2] + [(26.6, 2.3, PZ - 0.2, 6.6, "ogiva"), jan[3]], topo_l, z0=-0.6)
    m2 = p["Molduras"]
    for lado, topo in ((-1, topo_o), (1, topo_l)):
        for k, (s, w, z0, z1, _) in enumerate(jan):
            y = NY0 + s
            if lado > 0 and k == 2:
                continue
            m = T((lado * NX, y, 0)) @ R(90, "Z")
            if topo(s) > z1 + 2.4:
                ogiva(m2, m @ T((0, 0, z1)), w, 0.8, 2.5, 5, PED_CL, falta=((1, 4),) if (k + lado) % 3 == 0 else ())
            for q in (-1, 1):
                n = 4
                for j in range(n):
                    zz = z0 + (z1 - z0) * (j + 0.5) / n
                    if zz < topo(s + q * w) - 0.4:
                        pedra_t(m2, (q * (w + 0.32), 0, zz), (0.8, 2.5, (z1 - z0) / n - 0.05), 0, velho(PED_CL, m @ V((q * w, 0, zz))), m, jit=0.03)
            pedra_t(m2, (0, 0, z0 - 0.3), (w * 2 + 1.8, 2.9, 0.65), 0, velho(PED_CL, m @ V((0, 0, z0)), None, 0.6), m, jit=0.03)
            if topo(s) > z1 + 2 and k != 1:   # caixilho de pedra e cacos de vidro verde
                barra(m2, (0, 0, z0), (0, 0, z1 + w * 1.2), 0.42, 0.5, PED_CL, up=Y_, m=m)
                for q in (-1, 1):
                    barra(m2, (q * w * 0.98, 0, z1 - 0.2), (0, 0, z1 + w * 0.7), 0.3, 0.4, PED_CL, up=Y_, m=m)
                for j in range(7):
                    q = V((rng.uniform(-w, w), 0.05, rng.uniform(z0 + 0.3, z1)))
                    t = rng.uniform(0.4, 0.8)
                    adicionar(m2, [q, q + V((t, 0, 0.2)), q + V((0.2, 0, t * 1.3))], [(0, 1, 2), (2, 1, 0)], rng.choice(((0.30, 0.52, 0.50), (0.64, 0.52, 0.24), (0.36, 0.44, 0.60))), m, fora=False)
            # velas nas soleiras
            for j in range(3):
                velinha(p["Velas"], brilho, (lado * (NX - 0.6), y - 1.1 + j * 1.0 + rng.uniform(-0.2, 0.2), z0 + 0.03), rng.uniform(0.5, 1.1), 0.14, acesa=rng.random() < 0.7)
        for k in range(5):   # contrafortes
            s = 1.0 + k * 11.0
            if lado > 0 and k in (2, 3):
                continue
            alt = min(16.5, topo(min(max(s, 1), L - 1)) - 1.5)
            x = lado * (NX + 1.7)
            z = -0.8
            while z < alt - 0.6:
                d = 2.8 if z < alt * 0.55 else 1.7
                pedra_t(b, (lado * (NX + 0.9 + d / 2), NY0 + s, z + 0.8), (d, 2.4, 1.56), 0, velho(PED, V((x, NY0 + s, z))), jit=0.06)
                z += 1.62
            for zz, d in ((alt * 0.55 + 1.0, 2.8), (alt + 0.4, 1.8)):
                varrer(b, [(lado * (NX + 0.9), NY0 + s, zz + 0.8), (lado * (NX + 1.1 + d), NY0 + s, zz - 0.6)], (2.7, 0.5), velho(PED_CL, V((x, NY0 + s, zz)), None, 0.8), up=Z, perfil=QUAD)
    # ============================================================ fachada: portal, rosácea e torre sineira
    f = p["Fachada"]

    def topo_f(s):
        x = s - NX - 1
        g = 31.5 - abs(x) * 0.98
        if x > 5.5:
            g = min(g, 21.5 - (x - 5.5) * 0.85 + 1.2 * ruido(s * 0.6, 4))
        return g
    muro(f, (-NX - 1, NY0, 0), (NX + 1, NY0, 0), 31.0, 2.6, PED, 1.62, (2.6, 4.2),
         [(NX + 1, 3.5, PZ - 0.6, 9.2, "ogiva"), (NX + 1, 3.9, 20.6 - 0.05, 20.6, True), (NX + 1, 3.9, 16.7, 20.6, False), (4.0, 1.0, 8, 12, "ogiva"), (24.0, 1.0, 8, 12, "ogiva")], topo_f, z0=-0.6)
    for ang in range(-38, 190, 1):
        pass
    mf = T((0, NY0, 0))
    for r_, w, e in ((0, 3.5, 3.4), (1, 4.45, 3.9), (2, 5.4, 4.4)):   # arquivoltas do portal
        ogiva(m2, mf @ T((0, -0.2 - r_ * 0.35, 9.2)), w, 0.9, e - r_ * 1.1, 7, tom(PED_CL, 1.0 - 0.05 * r_))
        for s in (-1, 1):
            for j in range(4):
                h = (9.2 - PZ + 0.4) / 4
                pedra_t(m2, (s * (w + 0.45), -0.2 - r_ * 0.35, PZ - 0.4 + h * (j + 0.5)), (0.88, e - r_ * 1.1, h - 0.05), 0, velho(PED_CL, mf @ V((s * w, 0, h * j))), mf, jit=0.03)
    # rosácea: anel de pedra, raios em pétala, vidros (uns faltam)
    rz = 20.6
    mr = mf @ T((0, 0, rz))
    aduelas(m2, mr @ T((0, -0.3, 0)), 3.85, 4.9, 3.4, 20, 0, 360, PED_CL, 1.0)
    aro(m2, 1.15, 0.24, PED_CL, mr @ R(90, "X"), n1=14)
    cores = [(0.24, 0.52, 0.58), (0.80, 0.60, 0.24), (0.60, 0.24, 0.22), (0.32, 0.40, 0.62)]
    for k in range(8):
        a = k / 8 * math.tau
        d = V((math.cos(a), 0, math.sin(a)))
        barra(m2, d * 1.1, d * 3.95, 0.34, 0.5, PED_CL, up=Y_, m=mr)
        a2 = a + math.pi / 8
        d2 = V((math.cos(a2), 0, math.sin(a2)))
        aro(m2, 0.95, 0.15, PED_CL, mr @ T(d2 * 2.85) @ R(90, "X"), n1=10)
        if k in (2, 5):
            continue
        l = V((-d2.z, 0, d2.x))
        q = [d2 * 1.35 - l * 0.35, d2 * 1.35 + l * 0.35, d2 * 2.7 + l * 0.95, d2 * 3.75 + l * 0.55, d2 * 3.75 - l * 0.55, d2 * 2.7 - l * 0.95]
        adicionar(brilho, q, [tuple(range(6)), tuple(reversed(range(6)))], cores[k % 4], mr, fora=False)
    adicionar(brilho, [(math.cos(k / 8 * math.tau) * 1.0, 0, math.sin(k / 8 * math.tau) * 1.0) for k in range(8)], [tuple(range(8)), tuple(reversed(range(8)))], (0.86, 0.66, 0.28), mr, fora=False)
    # cumeeira da empena e torre do sino
    for s in (-1, 1):
        for k in range(9):
            q0 = V((s * (14.6 - k * 1.55), NY0, 31.8 - (14.6 - k * 1.55) * 0.98))
            q1 = V((s * (14.6 - (k + 1) * 1.55), NY0, 31.8 - (14.6 - (k + 1) * 1.55) * 0.98))
            if s > 0 and q0.x > 5:
                continue
            varrer(f, [q0 - Z * 1.5, q1 - Z * 1.5], (2.5, 2.6), tom(velho(PED, q0), 0.9), up=Z, perfil=QUAD)
            varrer(f, [q0, q0.lerp(q1, 0.97)], (3.4, 0.8), velho(PED_CL, q0, None, 0.7), up=Z, perfil=QUINA, jit=0.04)
    t = p["Sino"]
    for s in (-1, 1):
        for k in range(5):
            c = V((s * 2.9, NY0, 29.4 + k * 1.6))
            pedra_t(t, c, (1.8, 2.8, 1.54), 0, velho(PED, c), jit=0.05)
    ogiva(t, T((0, NY0, 36.6)), 2.0, 1.5, 3.0, 5, PED_CL)
    pedra_t(t, (0, NY0, 29.1), (8.0, 3.4, 0.8), 0, PED_CL, jit=0.04)
    for s in (-1, 1):
        varrer(t, [(s * 4.3, NY0, 36.9), (0, NY0, 41.2)], (3.5, 0.6), velho(PED_CL, V((s, NY0, 39)), None, 0.8), up=Z, perfil=QUINA)
    # no topo, em vez de cruz, a âncora de cabeça para baixo (quem cai, cai com a âncora)
    ma = T((0, NY0, 41.2))
    barra(t, (0, 0, 0), (0, 0, 4.2), 0.3, 0.3, FERR, up=X_, m=ma)
    varrer(t, [(-1.5, 0, 2.7), (-1.2, 0, 3.7), (0, 0, 4.2), (1.2, 0, 3.7), (1.5, 0, 2.7)], [(0.12, 0.2), (0.3, 0.3), (0.36, 0.36), (0.3, 0.3), (0.12, 0.2)], FERR, up=Y_, m=ma)
    barra(t, (-0.9, 0, 1.2), (0.9, 0, 1.2), 0.2, 0.2, FERR, m=ma)
    aro(t, 0.34, 0.09, FERR, ma @ T((0, 0, 0.3)) @ R(90, "X"), n1=9)
    # sino de bronze, inclinado: está tocando
    barra(t, (-2.2, NY0, 36.2), (2.2, NY0, 36.2), 0.6, 0.6, MAD_ESC)
    ms = T((0, NY0, 36.0)) @ R(17, "X")
    torno(t, [(1.85, -4.6), (1.95, -4.45), (1.7, -4.0), (1.3, -2.8), (1.15, -1.6), (0.9, -0.9), (0.4, -0.6), (0.3, -0.2)], 16, lambda i, k, q: mix((0.70, 0.50, 0.22), COBRE_V, 0.55 if ruido(q.x, q.y, q.z) > 0.1 else 0.1), ms)
    for z, r_ in ((-3.9, 1.7), (-1.9, 1.24)):
        aro(t, r_, 0.09, (0.80, 0.60, 0.28), ms @ T((0, 0, z)), n1=16)
    bola(t, (0, -0.7, -4.9), 0.46, FERR, ms, lados=7)
    barra(t, (0, 0, -1.5), (0, -0.7, -4.7), 0.12, 0.12, FERR, up=X_, m=ms)
    corda_pts(t, [V((1.0, NY0 + 1.0, 35.0)), V((2.0, NY0 + 1.8, 28)), V((2.4, NY0 + 2.0, 18)), V((2.7, NY0 + 2.3, 8.2))], 0.1)
    for k in range(4):   # ponta da corda cortada, longe do alcance
        corda_pts(t, [V((2.7, NY0 + 2.3, 8.3)), V((2.7 + 0.3 * math.cos(k * 1.6), NY0 + 2.3 + 0.3 * math.sin(k * 1.6), 7.5))], 0.045, lados=3)
    placa_madeira(t, parede((6.6, NY0 - 1.75, 6.6), (0, -1, 0), giro=-3), [("NÃO HÁ CORDA.", 0.44, None), ("ELE TOCA SOZINHO.", 0.40, None)], 5.6, 1.9, passo=0.74)
    # vigas do telhado que sobraram e pedras caídas
    tv = p["Vigas"]
    for y in (-18, -7, 15.5):
        a, c = V((-NX + 0.4, y, 19.4)), V((0, y, 28.2))
        d = V((NX - 0.4, y, 19.4))
        if y == -7:
            barra(tv, d, d.lerp(c, 0.55), 0.8, 0.9, MAD_ESC)
            lascas(tv, d.lerp(c, 0.55), (c - d).normalized(), 0.8, 0.9, MAD_ESC)
            continue
        barra(tv, a, c, 0.8, 0.9, MAD_ESC)
        barra(tv, d, c, 0.8, 0.9, MAD_ESC)
        barra(tv, a.lerp(c, 0.35), d.lerp(c, 0.35), 0.7, 0.8, MAD_V)
    barra(tv, (0, -22.6, 28.4), (0, -15.4, 28.4), 0.7, 0.7, MAD_ESC)
    barra(tv, (5.4, -10.5, PZ + 0.4), (NX - 1.6, -5.8, 12.5), 0.8, 0.9, MAD_ESC)   # a viga que caiu, encostada
    for k in range(24):
        x, y = rng.choice((-1, 1)) * rng.uniform(NX + 3, NX + 8), rng.uniform(NY0, NY1)
        if x > 0 and y > -4:
            x = rng.uniform(7, 14)
            y = NY0 - rng.uniform(3, 9)
        q = no_chao(x, y, 0.3)
        t_ = rng.uniform(1.2, 2.6)
        pedra_t(b, (0, 0, 0), (t_ * 1.4, t_, t_ * 0.75), rng.uniform(0, 180), velho(PED, q, None, 0.9), T(q) @ R(rng.uniform(-22, 22), "X"), jit=0.1)
    # bancos: uns de pé, um tombado, um partido
    bc = p["Bancos"]
    for y in (-16.5, -11.8, -2.4, 2.3):
        for lado in (-1, 1):
            m = T((lado * 6.6, y, PZ)) @ R(180 + rng.uniform(-3, 3), "Z")
            if lado > 0 and y == -11.8:
                continue
            if lado < 0 and y == 2.3:
                continue
            if lado > 0 and y == 2.3:
                m = T((lado * 6.6, y, PZ + 0.9)) @ R(14, "Z") @ R(-88, "X")
            tabua(bc, (-4.2, 0, 1.75), (4.2, 0, 1.75), 1.7, 0.26, tom(MAD_CL, rng.uniform(0.7, 0.95)), m=m, pregos=True)
            tabua(bc, (-4.2, 0.95, 3.2), (4.2, 0.95, 3.2), 1.3, 0.2, tom(MAD_CL, rng.uniform(0.7, 0.95)), up=Y_, m=m)
            for x in (-3.8, 0, 3.8):
                tabua(bc, (x, 0.05, 0), (x, 0.05, 1.65), 1.6, 0.26, MAD_ESC, up=X_, m=m)
                barra(bc, (x, 0.75, 1.6), (x, 1.05, 3.9), 0.26, 0.3, MAD_ESC, up=X_, m=m)
            if y < 0:
                for j in range(2):
                    velinha(p["Velas"], brilho, m @ V((rng.uniform(-3.6, 3.6), rng.uniform(-0.4, 0.4), 1.9)), rng.uniform(0.4, 0.9), 0.14, acesa=rng.random() < 0.75)
    # velas no chão, em grupos junto às paredes e ao longo do corredor
    ve = p["Velas"]
    for cx, cy, n, r in ((-11, -19, 9, 1.4), (11, -19.5, 8, 1.3), (-11.2, -8, 10, 1.4), (11, 0.4, 9, 1.3), (-10.8, 13, 11, 1.7), (10.8, 13.5, 11, 1.6), (-3.2, 9.5, 6, 0.9), (3.4, 9.8, 6, 0.9)):
        for _ in range(n):
            a, d = rng.uniform(0, math.tau), r * math.sqrt(rng.random())
            velinha(ve, brilho, (cx + math.cos(a) * d, cy + math.sin(a) * d, PZ), rng.uniform(0.35, 1.5), rng.uniform(0.12, 0.2), acesa=rng.random() < 0.68)
        luzes.append(V((cx * 0.86, cy, PZ + 2.6)))
    # a árvore que nasceu dentro da nave
    ar = p["Arvore"]
    a0 = V((-6.5, 5.5, 0.2))
    cam = [a0, a0 + V((0.3, 0.1, 4)), a0 + V((-0.3, -0.5, 9)), a0 + V((0.8, -1.0, 14)), a0 + V((1.8, -0.6, 19)), a0 + V((2.0, 0.2, 24))]
    casca = lambda i, q, n: mix((0.36, 0.29, 0.21), LIMO, 0.45 if n.y > 0.3 or ruido(q.x * 0.5, q.y * 0.5, q.z * 0.2) > 0.25 else 0.0)
    tronco(ar, cam, [1.5, 1.05, 0.95, 0.85, 0.7, 0.4], casca, 10, torce=0.12)
    for k in range(7):
        a = k / 7 * math.tau + 0.3
        d = V((math.cos(a), math.sin(a), 0))
        tronco(ar, [a0 + d * 0.6 + Z * 1.4, a0 + d * 1.7 + Z * 0.8, a0 + d * 3.0 + Z * 0.72, a0 + d * 4.4 + Z * 0.4], [0.62, 0.45, 0.3, 0.12], casca, 6)
    for a, z, comp in ((0.4, 14, 5.5), (2.5, 16, 6), (4.2, 18, 5.4), (5.5, 20.5, 4.6)):
        d = V((math.cos(a), math.sin(a), 0))
        q = a0 + V((1.2, -0.7, z))
        e = q + d * comp + Z * 3.4
        tronco(ar, [q, q.lerp(e, 0.5) + Z * 0.5, e], [0.45, 0.32, 0.16], casca, 6)
        copa(p["Folhagem"], e + Z * 0.8, rng.uniform(3.6, 4.6), (0.36, 0.48, 0.24), 34)
    copa(p["Folhagem"], cam[-1] + Z * 1.5, 5.4, (0.40, 0.52, 0.26), 44)
    # hera pelas paredes
    v = p["Verde"]
    for k in range(9):
        y = NY0 + rng.uniform(2, L - 2)
        hera(v, ramo((-NX - 1.05, y, 0.4), rng.randint(5, 10), (0, 0, 1), (0, 1, 0), 1.6, 1.2), (-1, 0, 0), 2.2, 1.0)
    for x in (-12.6, -10.6, -7.6, 9.6, 12.4):
        hera(v, ramo((x, NY0 - 1.4, 0.4), rng.randint(6, 11) if x < 0 else 7, (0, 0, 1), (1, 0, 0), 1.6, 0.9), (0, -1, 0), 2.2, 1.0)
    for x in (-5.8, 4.4):   # caindo da empena
        hera(v, ramo((x, NY0 - 1.8, 24.6), 5, (0, 0, -1), (1, 0, 0), 1.4, 0.6), (0, -1, 0), 2.6, 1.0)
    for k in range(34):
        x, y = rng.uniform(-NX + 1.6, NX - 1.6), rng.uniform(NY0 + 2, NY1 - 8)
        capim(v, V((x, y, PZ - 0.1)), rng.uniform(0.6, 1.4), 5, (0.42, 0.54, 0.26))
    for k in range(12):
        s = rng.uniform(2, L - 2)
        capim(v, V((-NX, NY0 + s, topo_o(s) - 0.7)), rng.uniform(1.2, 2.2), 6, (0.42, 0.54, 0.26))


def vitral(p, brilho, luzes):
    """Parede do fundo com o vitral dos mares empilhados; o painel de cima caiu."""
    b = p["ParedeVitral"]
    W2, ZB, ZR = 5.6, 7.6, 17.4
    muro(b, (-NX - 1, NY1, 0), (NX + 1, NY1, 0), 31.0, 2.4, PED, 1.62, (2.6, 4.2), [(NX + 1, W2, ZB, ZR, "ogiva")], lambda s: 31.0 - abs(s - NX - 1) * 0.92 - (3.6 * suave(16, 22, s)), z0=-0.6)
    m = T((0, NY1, 0)) @ R(180, "Z")
    ogiva(b, m @ T((0, 0.15, ZR)), W2, 1.1, 3.2, 8, PED_CL)
    for s in (-1, 1):
        for j in range(5):
            h = (ZR - ZB) / 5
            pedra_t(b, (s * (W2 + 0.5), 0.15, ZB + h * (j + 0.5)), (1.05, 3.2, h - 0.05), 0, velho(PED_CL, V((s * 6, NY1, ZB + h * j))), m, jit=0.03)
    pedra_t(b, (0, 0.2, ZB - 0.4), (W2 * 2 + 3, 3.6, 0.8), 0, PED_CL, m, jit=0.03)

    def borda(z):   # meia largura do vão na altura z
        if z <= ZR:
            return W2
        return max(0.0, math.sqrt(max(0.0, 2.25 * W2 * W2 - (z - ZR) ** 2)) - 0.5 * W2)
    ch = p["Chumbo"]
    # de baixo para cima: o Fundo, os mares, e no alto o buraco onde estava a Nascente
    cam = [(7.6, 10.6, [(0.10, 0.22, 0.30), (0.13, 0.28, 0.34), (0.16, 0.24, 0.36)]),
           (10.6, 13.6, [(0.12, 0.42, 0.50), (0.16, 0.50, 0.55), (0.12, 0.36, 0.52)]),
           (13.6, 16.8, [(0.22, 0.60, 0.62), (0.30, 0.68, 0.66), (0.20, 0.52, 0.62)]),
           (16.8, 19.8, [(0.46, 0.74, 0.76), (0.56, 0.80, 0.80), (0.40, 0.66, 0.78)]),
           (19.8, 22.4, [(0.90, 0.72, 0.34), (0.94, 0.80, 0.46), (0.86, 0.60, 0.28)])]

    def onda(z, x):
        return z + 0.42 * math.sin(x * 1.15 + z * 2.1)
    for j, (z0, z1, cs) in enumerate(cam):
        n = 9 - j
        w0 = min(borda(z0), borda(z1 - 0.2))
        wm = borda((z0 + z1) / 2)
        for k in range(n):
            f0, f1 = k / n * 2 - 1, (k + 1) / n * 2 - 1
            if j == 4 and k in (1, 2):
                continue
            x0, x1 = f0 * borda(z0), f1 * borda(z0)
            u0, u1 = f0 * borda(z1), f1 * borda(z1)
            zm = [onda(z0, x0) if j else z0, onda(z0, x1) if j else z0, onda(z1, u1), onda(z1, u0)]
            q = [V((x0, 0, zm[0])), V((x1, 0, zm[1])), V((u1, 0, zm[2])), V((u0, 0, zm[3]))]
            meio = (q[0].lerp(q[3], 0.5), q[1].lerp(q[2], 0.5))
            for a in ((q[0], q[1], meio[1], meio[0]), (meio[0], meio[1], q[2], q[3])):
                adicionar(brilho, a, [(0, 1, 2, 3), (3, 2, 1, 0)], tom(rng.choice(cs), rng.uniform(0.85, 1.12)), m, fora=False)
            barra(ch, q[1], q[2], 0.13, 0.2, FULIGEM, up=Y_, m=m, perfil=QUAD)
            barra(ch, q[3], q[2], 0.17, 0.22, FULIGEM, up=Y_, m=m, perfil=QUAD)
            barra(ch, meio[0], meio[1], 0.09, 0.18, FULIGEM, up=Y_, m=m, perfil=QUAD)
    # figuras: barquinho em cada mar, cada vez mais fundo; no Fundo, a ilha
    for x, z, e in ((2.6, 20.0, 0.8), (-2.4, 17.2, 0.95), (2.3, 14.0, 1.05), (-2.6, 11.0, 1.15)):
        mm = m @ T((x, 0.12, z + 0.5)) @ R((1 if x > 0 else -1) * (8 + 7 * e), "Y") @ E(e)
        adicionar(ch, [(-1.1, 0, 0.3), (-0.7, 0, -0.35), (0.7, 0, -0.35), (1.1, 0, 0.3)], [(0, 1, 2, 3), (3, 2, 1, 0)], (0.30, 0.20, 0.14), mm, fora=False)
        adicionar(brilho, [(0.08, 0.02, 0.4), (0.9, 0.02, 0.5), (0.08, 0.02, 1.8)], [(0, 1, 2), (2, 1, 0)], (0.98, 0.94, 0.82), mm, fora=False)
        adicionar(brilho, [(-0.08, 0.02, 0.5), (-0.6, 0.02, 0.5), (-0.08, 0.02, 1.5)], [(0, 1, 2), (2, 1, 0)], (0.80, 0.30, 0.24), mm, fora=False)
        barra(ch, (0, 0.03, 0.3), (0, 0.03, 1.9), 0.09, 0.06, FULIGEM, up=Y_, m=mm, perfil=QUAD)
    adicionar(brilho, [(-2.6, 0.12, 7.8), (2.6, 0.12, 7.8), (1.5, 0.12, 8.6), (0.5, 0.12, 9.6), (-0.3, 0.12, 9.0), (-1.4, 0.12, 8.7)], [(0, 1, 2, 3, 4, 5), (5, 4, 3, 2, 1, 0)], (0.76, 0.62, 0.36), m, fora=False)
    # cacos do vidro que caiu, atrás do altar
    for k in range(12):
        q = V((rng.uniform(-4, 4), NY1 - rng.uniform(1.8, 4), PZ + 0.08))
        t = rng.uniform(0.3, 0.8)
        adicionar(ch, [q, q + V((t, 0.1, 0.05)), q + V((0.2, t, 0.02))], [(0, 1, 2)], rng.choice(((0.94, 0.90, 0.70), (0.90, 0.72, 0.34))), fora=False)
    luzes.append(V((0, NY1 - 4, 14)))
    luzes.append(V((0, NY1 - 7, 8)))


def etiqueta(b, m, texto, tam=0.26, larg=None):
    cubo(b, (0, 0, 0), (larg or (0.3 + tam * 0.72 * len(texto)), tam * 1.7, 0.05), PAPEL, m)
    letreiro(b, texto, tam, (0.2, 0.13, 0.1), m @ T((0, 0, 0.035)), esp=0.025)


def altar(p, brilho, luzes):
    b, ve = p["Altar"], p["Velas"]
    y0 = NY1 - 6.4
    for k, (w, d, h) in enumerate(((17, 9.6, 0.5), (15, 7.8, 1.0))):
        for j in range(5):
            pedra_t(b, (-w / 2 + w / 5 * (j + 0.5), y0 + 0.8 + k * 0.4, PZ + h - 0.25), (w / 5 - 0.06, d, 0.5), 0, velho(PED_CL, V((j, y0, 1))), jit=0.03)
    z = PZ + 1.0
    # altar: proa de um barco cortada, sobre dois tambores de coluna
    for s in (-1, 1):
        torno(b, [(1.0, 0), (1.06, 0.2), (1.0, 1.9), (1.1, 2.1)], 12, lambda i, k, q: velho(PED_CL, q + V((s * 3, 14, 1))), T((s * 3.0, y0, z)), estrela=0.08)
    for k in range(3):
        tabua(b, (-5.2, y0 - 1.1 + k * 1.1, z + 2.3), (5.2, y0 - 1.1 + k * 1.1, z + 2.3), 1.08, 0.4, tom(MAD, rng.uniform(0.85, 1.1)), pregos=True)
    ta = z + 2.5
    superficie(b, lambda u, v: V(((u - 0.5) * 3.4, y0 - 1.75 + (v * 3.4 if v < 0.99 else 3.4), ta + 0.05 - (1.5 * max(0, 0.14 - v) / 0.14 if v < 0.14 else 0))), 8, 14, lambda u, v: PANO_VERM if 0.12 < u < 0.88 else OURO, esp=0.06)
    # a última vela: grande, nova, com etiqueta "?"
    torno(b, [(0.9, 0), (0.95, 0.12), (0.5, 0.3), (0.42, 0.7), (0.8, 0.95), (0.85, 1.05), (0.01, 1.06)], 12, LATAO, T((0, y0 - 0.5, ta + 0.06)))
    vela(ve, brilho, (0, y0 - 0.5, ta + 1.1), 2.4, 0.36, luzes=luzes, escorre=True)
    etiqueta(b, T((0, y0 - 1.55, ta + 0.62)) @ R(68, "X"), "?", 0.8, 1.2)
    corda_pts(b, [V((0, y0 - 1.0, ta + 1.3)), V((0.1, y0 - 1.3, ta + 1.1))], 0.03, lados=3)
    # as outras, com nome: acesas (sumidos) e apagadas (gente que voltou para soprar)
    nomes = [("TIO ZÉ", 0), ("RUI", 0), ("NINA", 1), ("BIA", 1), ("OTO", 0), ("CAPITÃO?", 1), ("BENTO", 1), ("LUA", 1)]
    xs = [-4.75, -3.5, -2.3, 2.3, 3.5, 4.8]
    for i, x in enumerate(xs):
        nome, ac = nomes[i]
        vela(ve, brilho, (x, y0 + 0.1 * (i % 2), ta), rng.uniform(0.7, 1.7), 0.22, acesa=bool(ac), escorre=True)
        etiqueta(b, T((x, y0 - 1.2 - 0.42 * (i % 2), ta + 0.2)) @ R(52, "X"), nome, 0.22)
    # degraus de velas dos dois lados do altar
    for s in (-1, 1):
        for k in range(3):
            tabua(b, (s * 5.9, y0 + 0.2 + k * 0.9, z + 0.9 + k * 0.9), (s * 8.6, y0 + 0.2 + k * 0.9, z + 0.9 + k * 0.9), 0.9, 0.16, MAD_V)
            for j in range(6):
                velinha(ve, brilho, (s * (6.1 + j * 0.46), y0 + 0.2 + k * 0.9 + rng.uniform(-0.15, 0.15), z + 0.98 + k * 0.9), rng.uniform(0.4, 1.0), 0.13, acesa=rng.random() < 0.66)
        for x in (5.95, 8.5):
            barra(b, (s * x, y0 - 0.2, z), (s * x, y0 + 2.4, z + 2.9), 0.24, 0.3, MAD_ESC, up=X_)
        luzes.append(V((s * 7.2, y0 - 1.6, z + 3.4)))
    # placa da regra, escrita para quem chega
    placa_madeira(b, T((-4.9, y0 - 4.5, PZ)) @ parede((0, 0, 2.7), (0.18, -1, 0.1), giro=2), [("ACESA: AINDA NÃO VEIO", 0.33, None), ("SE É SUA, SOPRE", 0.40, None)], 5.6, 1.7, passo=0.66)
    barra(b, (-4.9, y0 - 4.35, PZ - 0.2), (-4.9, y0 - 4.3, PZ + 2.2), 0.3, 0.3, MAD_ESC, up=X_)
    # figura de proa ao lado do altar, com colares de conchas
    mp = T((10.2, y0 + 2.6, PZ + 0.3)) @ R(-150, "Z")
    pts = [(0, 0, 0), (0.1, 0, 1.6), (0.3, 0, 3.2), (0.5, 0, 4.4), (0.55, 0, 5.2)]
    varrer(b, pts, [(2.6, 2.2), (1.9, 1.7), (1.5, 1.2), (1.9, 1.3), (0.7, 0.6)], tom((0.52, 0.60, 0.58), 1.0), up=X_, m=mp, perfil=redondo(9))
    bola(b, (0.7, 0, 5.8), 0.72, (0.82, 0.64, 0.48), mp, lados=9, achata=1.2)
    for s in (-1, 1):
        varrer(b, [(0.5, s * 0.8, 4.5), (1.1, s * 0.9, 3.7), (1.6, s * 0.15, 4.0)], [(0.5, 0.5), (0.42, 0.42), (0.26, 0.26)], (0.82, 0.64, 0.48), up=X_, m=mp, perfil=redondo(6))
        varrer(b, [(0.5, s * 0.3, 6.5), (0.1, s * 0.8, 5.6), (-0.2, s * 0.7, 4.0)], [(0.7, 0.5), (0.6, 0.5), (0.2, 0.2)], (0.54, 0.30, 0.16), up=X_, m=mp, perfil=redondo(6))


def sacristia(p, brilho, luzes):
    """Oficina da veleira, colada na nave: a única parte com telhado."""
    b = p["Sacristia"]
    x0, x1, y0, y1 = SX0, SX1, SY0, SY1
    A = 10.8
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    porta = (6.0, 2.4, PZ - 0.2, PZ + 5.3, "ogiva")
    muro(b, (x0, y0 + 0.9, 0), (x1, y0 + 0.9, 0), A, 1.8, PED, 1.54, (2.4, 3.8), [porta, (13.4, 1.5, PZ + 3.0, PZ + 5.4, "ogiva")], z0=-0.4)
    muro(b, (x1 - 0.9, y0 + 1.8, 0), (x1 - 0.9, y1 - 1.8, 0), 18, 1.8, PED, 1.54, (2.4, 3.8), [(7.5, 1.5, PZ + 3.0, PZ + 5.4, "ogiva")], lambda s: 18.2 - abs(s - 7.5) * 0.98, z0=-0.4)
    muro(b, (x1, y1 - 0.9, 0), (x0, y1 - 0.9, 0), A, 1.8, PED, 1.54, (2.4, 3.8), [], z0=-0.4)
    m2 = p["Molduras"]
    m = T((x0, y0 + 0.8, 0))
    ogiva(m2, m @ T((6.0, 0, PZ + 5.3)), 2.4, 0.9, 2.3, 6, PED_CL)
    for s in (-1, 1):
        for j in range(3):
            pedra_t(m2, (6.0 + s * 2.85, 0, PZ + 0.85 + j * 1.76), (0.9, 2.3, 1.7), 0, velho(PED_CL, V((x0, y0, j))), m, jit=0.03)
    for mm, x, viz in ((m, 13.4, True), (T((x1 - 0.8, y0 + 1.8, 0)) @ R(90, "Z"), 7.5, True)):
        ogiva(m2, mm @ T((x, 0, PZ + 5.4)), 1.5, 0.7, 2.2, 5, PED_CL)
        pedra_t(m2, (x, -0.2, PZ + 2.7), (4.4, 2.6, 0.6), 0, PED_CL, mm, jit=0.03)
        for k in (-0.7, 0, 0.7):
            barra(m2, (x + k, 0, PZ + 3), (x + k, 0, PZ + 6.8 - abs(k)), 0.16, 0.16, MAD_ESC, up=Y_, m=mm, perfil=QUAD)
        barra(m2, (x - 1.5, 0, PZ + 4.6), (x + 1.5, 0, PZ + 4.6), 0.16, 0.16, MAD_ESC, m=mm, perfil=QUAD)
        cubo(brilho, (x, 0.1, PZ + 4.6), (2.9, 0.08, 3.2), VIDRO_ACESO, mm)
    # porta de tábuas aberta para fora
    mp = m @ T((3.7, -1.2, PZ)) @ R(-112, "Z")
    for k in range(4):
        x = 0.58 + k * 1.14
        tabua(m2, (x, 0, 0.1), (x, 0, 5.2 + 3.1 * (1 - abs(x - 2.3) / 2.4)), 1.08, 0.28, tom((0.46, 0.30, 0.20), rng.uniform(0.9, 1.1)), up=Y_, m=mp)
    for z in (1.3, 4.8):
        barra(m2, (0, -0.2, z), (4.2, -0.2, z), 0.46, 0.14, FERR, m=mp, perfil=QUAD)
        barra(m2, (0, 0.2, z), (4.2, 0.2, z), 0.46, 0.14, FERR, m=mp, perfil=QUAD)
    pedra_t(m2, (6.0, -1.9, PZ - 0.4), (6.4, 2.4, 0.6), 0, PED_CL, m, jit=0.05)
    placa_madeira(m2, m @ parede((6.0, -1.35, PZ + 10.4), (0, -1, 0), giro=-2), [("A VELEIRA", 0.66, None)], 5.6, 1.2, tabuas=1)
    # telhado de duas águas em telhas, cumeeira leste-oeste; um pedaço remendado com vela de barco
    t = p["TelhadoSacristia"]
    ZC, meia = 19.4, (y1 - y0) / 2 + 1.3
    for s in (-1, 1):
        d = V((0, -s * meia, ZC - A - 0.1))
        comp = d.length
        n = 9
        for i in range(n):
            f0, f1 = i / n, min(1.0, (i + 1.28) / n)
            nt = 12
            for k in range(nt):
                x = x0 - 0.2 + (k + 0.5) * (x1 - x0 + 1.4) / nt
                if s < 0 and 2 <= i <= 4 and 7 <= k <= 9:
                    continue
                if rng.random() < 0.03:
                    continue
                q0 = V((x, cy + s * meia, A - 0.3 + 0.1)) + d * f0
                q1 = V((x, cy + s * meia, A - 0.3 - 0.12)) + d * f1
                varrer(t, [q0, q1], ((x1 - x0 + 1.4) / nt - 0.06, 0.26), velho(TELHA, q0, None, 0.55), up=Z, perfil=QUAD, jit=0.05)
        adicionar(t, [(x0 - 0.2, cy + s * meia, A - 0.6), (x1 + 1.1, cy + s * meia, A - 0.6), (x1 + 1.1, cy, ZC - 0.7), (x0 - 0.2, cy, ZC - 0.7)], [(0, 1, 2, 3), (3, 2, 1, 0)], MAD_ESC, fora=False)
    superficie(t, lambda u, v: V((x0 + 11 + 5.4 * u, cy - meia, A - 0.1)) + V((0, meia, ZC - A)) * (0.18 + 0.42 * v) + V((0, -0.2, 0.32 + 0.12 * math.sin(u * 9 + v * 7))), 6, 6, PANO, esp=0.1)
    for u in (0, 1):
        for v in (0.02, 0.5, 0.98):
            prego(t, V((x0 + 11.2 + 5.0 * u, cy - meia, A + 0.3)) + V((0, meia, ZC - A)) * (0.18 + 0.42 * v), (0, -0.6, 0.8), 0.18)
    for k in range(9):
        c = V((x0 + 1 + k * (x1 - x0) / 8.4, cy, ZC + 0.1))
        varrer(t, [c - X_ * 1.05, c + X_ * 1.05], (1.1, 0.7), velho(TELHA, c, None, 0.6), up=Z, perfil=redondo(6), jit=0.04)
    for y in (cy - meia + 0.6, cy + meia - 0.6):
        barra(t, (x0, y, A - 0.5), (x1 + 0.9, y, A - 0.5), 0.6, 0.6, MAD_ESC)
    # chaminé
    ch = V((x1 - 4.2, y1 - 3.4, 0))
    for k in range(8):
        pedra_t(b, ch + Z * (12.6 + k * 1.2), (2.4, 2.4, 1.14), 0, velho(PED, ch), jit=0.08)
    pedra_t(b, ch + Z * 22.1, (3.0, 3.0, 0.6), 0, PED_CL, jit=0.05)
    for k in range(6):
        rochedo(p["PreviaFumaca"], ch + V((0.5 + k * 0.8 + k * k * 0.1, 0.3 * k, 23.4 + k * 1.9)), (0.6 + k * 0.26,) * 3, (0.86, 0.84, 0.80), sub=1, planos=4)
    # colmeias de palha e a horta de lavanda (a cera vem daqui)
    a = p["Aderecos"]
    for k, (x, y) in enumerate(((36.5, -4.5), (39.5, -1.5), (37.0, 1.6))):
        q = no_chao(x, y)
        for s in (-0.8, 0.8):
            barra(a, q + V((s, 0, -0.4)), q + V((s, 0, 1.6)), 0.3, 0.3, MAD_V, up=X_)
        tabua(a, q + V((-1.5, 0, 1.7)), q + V((1.5, 0, 1.7)), 2.4, 0.2, MAD_CL)
        for j in range(6):
            r = 1.15 * math.cos(j / 6.4 * math.pi / 2) ** 0.7
            aro(a, r * 0.86, 0.24, tom((0.78, 0.62, 0.34), 1.0 - 0.07 * (j % 2)), T(q + Z * (2.05 + j * 0.36)), n1=11, n2=4)
        torno(a, [(0.9, 1.8), (0.85, 2.8), (0.4, 3.8), (0.01, 4.2)], 9, (0.66, 0.50, 0.26), T(q))
        cubo(a, q + V((0, -1.2, 2.1)), (0.5, 0.2, 0.36), FULIGEM)
    for k in range(16):
        q = no_chao(33.5 + (k % 8) * 1.3, -11 + (k // 8) * 2.0, -0.05)
        capim(a, q, 1.5, 6, (0.44, 0.50, 0.34), abre=0.5)
        for _ in range(3):
            c = q + V((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), 1.4))
            torno(a, [(0.05, -0.3), (0.16, 0), (0.02, 0.6)], 5, (0.54, 0.40, 0.66), T(c))
    # caixas de velas prontas e lampião na porta
    caixote(a, T(no_chao(x0 + 11.6, y0 - 1.6, 0)) @ R(12, "Z"), 2.4, texto="VELAS")
    for j in range(5):
        cilindro(a, no_chao(x0 + 10.8 + j * 0.36, y0 - 2.2, 2.5), no_chao(x0 + 11.0 + j * 0.36, y0 - 1.0, 2.5 + 0.1 * (j % 2)), 0.15, 0.15, CERA, 6)
    barra(a, V((x0 + 9.4, y0 + 0.2, 8.4)), V((x0 + 9.4, y0 - 1.5, 8.4)), 0.2, 0.2, FERR, perfil=QUAD)
    lampiao(a, brilho, V((x0 + 9.4, y0 - 1.3, 6.2)), luzes=luzes)
    oficina(p, brilho, luzes)


def oficina(p, brilho, luzes):
    b = p["Interior"]
    x0, x1, y0, y1 = SX0 - 0.4, SX1 - 1.8, SY0 + 1.8, SY1 - 1.8
    k = y0
    while k < y1:
        w = min(1.4, y1 - k)
        tabua(b, (x0, k + w / 2, PZ - 0.14), (x1, k + w / 2, PZ - 0.14), w - 0.05, 0.28, tom(MAD_CL, rng.uniform(0.7, 0.95)), pregos=True)
        k += 1.4
    for x in (x0 + 3, x0 + 8.4, x0 + 13.8):   # tesouras do telhado
        barra(b, (x, y0, 10.6), (x, y1, 10.6), 0.6, 0.7, MAD_ESC)
        barra(b, (x, (y0 + y1) / 2, 10.6), (x, (y0 + y1) / 2, 18), 0.5, 0.5, MAD_ESC, up=X_)
    P = lambda x, y, z=0.0: V((x, y, PZ + z))
    # lareira com o tacho de cera, no canto do fundo
    fx, fy = SX1 - 4.2, y1 - 1.3
    for s in (-1, 1):
        for j in range(3):
            pedra_t(b, P(fx + s * 1.9, fy, 0.75 + j * 1.5), (1.1, 2.6, 1.46), 0, velho(PED, V((fx, fy, j)), None, 0.1), jit=0.06)
    pedra_t(b, P(fx, fy - 0.1, 4.9), (5.4, 3.0, 0.8), 0, MAD_ESC, jit=0.05)
    for j in range(4):
        pedra_t(b, P(fx, fy + 0.2, 5.9 + j * 1.3), (4.4 - j * 0.6, 2.2 - j * 0.1, 1.26), 0, velho(PED, V((fx, fy, j)), None, 0.1), jit=0.06)
    pedra_t(b, P(fx, fy + 1.1, 2.3), (3.2, 0.5, 4.6), 0, FULIGEM, jit=0.05)
    for j in range(3):
        cilindro(b, P(fx - 1.1, fy - 0.5 + j * 0.45, 0.35), P(fx + 1.1, fy - 0.3 + j * 0.3, 0.4), 0.24, 0.2, (0.24, 0.17, 0.12), 6)
    for j in range(5):
        torno(brilho, [(0.26, 0), (0.34, 0.4), (0.02, 1.3 + 0.4 * (j % 2))], 5, (1.0, 0.56, 0.18), T(P(fx - 0.8 + j * 0.4, fy - 0.3 + 0.2 * (j % 2), 0.5)), var=0)
    luzes.append(P(fx - 0.4, fy - 2.6, 2.4))
    torno(b, [(0.5, 1.9), (1.15, 2.2), (1.3, 3.0), (1.22, 3.4), (1.36, 3.5), (1.15, 3.45), (1.1, 3.2), (0.01, 3.2)], 12, [FERR, FERR, FERR, FERR, FERR, FERR, (0.94, 0.84, 0.58)], T(P(fx, fy - 0.5)))
    corrente(b, [P(fx, fy - 0.5, 3.6), P(fx, fy - 0.5, 4.7)], 0.24, FERR)
    # varais de velas: pares pendurados pelo pavio
    for i, (x, z) in enumerate(((x0 + 5.0, 8.2), (x0 + 7.6, 8.6), (x0 + 10.2, 8.2))):
        barra(b, P(x, y0 + 3.6, z), P(x, y1 - 1.2, z), 0.2, 0.2, MAD_CL)
        for s in (y0 + 3.8, y1 - 1.6):
            corda_pts(b, [P(x, s, z), V((x, s, 10.6))], 0.05, lados=3)
        for j in range(9):
            y = y0 + 4.4 + j * 1.05
            alt = 1.6 + 0.12 * (i + j) % 0.5
            corda_pts(b, [P(x - 0.22, y, z - 0.7), P(x, y, z + 0.12), P(x + 0.22, y, z - 0.7)], 0.03, lados=3)
            for s in (-0.22, 0.22):
                torno(b, [(0.17, -alt), (0.16, -0.2), (0.03, 0)], 6, tom(CERA, rng.uniform(0.92, 1.04)), T(P(x + s, y, z - 0.7)), var=0.02)
    # bancada: moldes, pavios, tesoura, rótulos
    mb = T(P(x0 + 6.2, y1 - 1.6))
    for k in range(2):
        tabua(b, (-4.6, -0.55 + k * 1.1, 2.8), (4.6, -0.55 + k * 1.1, 2.8), 1.06, 0.26, tom(MAD_CL, rng.uniform(0.85, 1.05)), m=mb, pregos=True)
    for x in (-4.2, 4.2):
        for y in (-0.8, 0.8):
            barra(b, (x, y, 0), (x, y, 2.7), 0.36, 0.36, MAD_ESC, up=X_, m=mb)
    cubo(b, (-2.8, 0, 3.15), (2.2, 1.2, 0.5), FERR, mb)
    for i in range(4):
        for j in range(2):
            torno(b, [(0.18, 3.4), (0.18, 3.46), (0.01, 3.44)], 6, CERA, mb @ T((-3.6 + i * 0.54, -0.28 + j * 0.56, 0)))
    rolo(b, mb @ V((-0.6, 0.1, 2.95)), 0.42, 4, OSSO)
    for k in range(5):
        etiqueta(b, mb @ T((0.7 + (k % 3) * 0.95, -0.55 + (k // 3) * 0.6, 2.96)) @ R(rng.uniform(-20, 20), "Z"), ["EVA", "LÉO", "?", "ANA", "?"][k], 0.26, 0.85)
    vela(b, brilho, (4.0, 0.3, 2.93), 1.0, 0.2, m=mb, luzes=luzes)
    # livro dos nomes no atril, perto da porta
    ml = T(P(x0 + 12.4, y0 + 3.0)) @ R(24, "Z")
    barra(b, (0, 0, 0), (0, 0, 3.4), 0.4, 0.4, MAD_ESC, up=X_, m=ml)
    for g in (0, 90):
        barra(b, tuple(R(g, "Z") @ V((-0.9, 0, 0.15))), tuple(R(g, "Z") @ V((0.9, 0, 0.15))), 0.36, 0.3, MAD_ESC, m=ml)
    mq = ml @ T((0, 0, 3.6)) @ R(30, "X")
    tabua(b, (-1.7, 0, 0), (1.7, 0, 0), 2.2, 0.16, MAD, m=mq)
    for s in (-1, 1):
        superficie(b, lambda u, v: V((s * u * 1.55, (v - 0.5) * 1.9, 0.14 + 0.2 * math.sin(min(u * 2.2, 1.57)) * (1 - u * 0.6))), 4, 2, PAPEL, esp=0.1, m=mq)
        for k in range(6):
            cubo(b, (s * 0.85, 0.65 - k * 0.24, 0.33 if k else 0.33), (1.0, 0.05, 0.03), (0.66, 0.2, 0.15) if (k + s) % 3 == 0 else (0.22, 0.17, 0.14), mq)
    # cama num nicho, com o travesseiro virado para o sino
    mc = T(P(x1 - 1.9, y0 + 4.6))
    for sx in (-1.6, 1.6):
        for sy in (-3.3, 3.3):
            barra(b, (sx, sy, 0), (sx, sy, 3.6 if sy < 0 else 2.6), 0.36, 0.36, MAD_ESC, up=X_, m=mc)
    for s in (-1.6, 1.6):
        barra(b, (s, -3.3, 1.5), (s, 3.3, 1.5), 0.26, 0.6, MAD, m=mc)
    tabua(b, (-1.6, -3.35, 2.8), (1.6, -3.35, 2.8), 1.3, 0.2, MAD, up=Y_, m=mc)
    superficie(b, lambda u, v: V(((u - 0.5) * 3.0, -3.1 + v * 6.2, 2.0 + 0.14 * math.sin(u * math.pi))), 5, 6, OSSO, esp=0.6, m=mc)
    superficie(b, lambda u, v: V(((u - 0.5) * 3.4, -1.2 + v * 4.4, 2.45 + 0.14 * math.sin(u * math.pi) + 0.06 * math.sin(v * 11 + u * 6) - 0.5 * (abs(u - 0.5) > 0.44))), 8, 8, lambda u, v: (0.50, 0.40, 0.58) if (int(u * 4) + int(v * 4)) % 2 else (0.80, 0.72, 0.56), esp=0.13, m=mc)
    bola(b, (0, -2.3, 2.65), 0.75, OSSO, mc, lados=8, achata=0.5)
    # prateleira de potes de mel, quadro com as badaladas
    for z in (4.6, 6.6):
        tabua(b, P(x0 + 1.6, y1 - 0.5, z), P(x0 + 8.2, y1 - 0.5, z), 1.0, 0.18, MAD_V)
        for k in range(7):
            m = T(P(x0 + 2.2 + k * 0.9, y1 - 0.55, z + 0.1))
            torno(b, [(0.3, 0), (0.34, 0.1), (0.34, 0.8), (0.24, 0.95), (0.26, 1.1), (0.01, 1.12)], 8, [(0.88, 0.60, 0.20)] * 3 + [PANO, PANO], m)
    mk = parede(P(x1 - 0.05, y0 + 10.6, 5.6), (-1, 0, 0))
    cubo(b, (0, 0, 0.05), (4.0, 3.0, 0.12), (0.17, 0.21, 0.20), mk)
    for sx, sy, a, c in ((0, 1.55, 4.3, 0.24), (0, -1.55, 4.3, 0.24), (2.05, 0, 0.24, 3.3), (-2.05, 0, 0.24, 3.3)):
        cubo(b, (sx, sy, 0.1), (a, c, 0.24), MAD, mk)
    letreiro(b, "ONTEM: 1 TOQUE", 0.36, (0.92, 0.90, 0.82), mk @ T((0, 0.8, 0.12)), esp=0.03)
    letreiro(b, "HOJE: CHEGA?", 0.36, (0.92, 0.90, 0.82), mk @ T((0, 0.05, 0.12)), esp=0.03)
    for k in range(9):
        barra(b, (-1.5 + k * 0.34, -1.1, 0.13), (-1.44 + k * 0.34, -0.55, 0.13), 0.06, 0.03, (0.92, 0.90, 0.82), up=Z, m=mk, perfil=QUAD)
    lampiao(b, brilho, P(x0 + 8.6, y0 + 3.0, 6.8), luzes=luzes)
    superficie(b, lambda u, v: P(x0 + 3 + 6.6 * u, y0 + 2.4 + 4.4 * v, 0.05 + 0.03 * math.sin(u * 20)), 9, 6, lambda u, v: (0.46, 0.36, 0.54) if min(u, v, 1 - u, 1 - v) > 0.16 else PANO, esp=0.05)


def cemiterio(p, brilho, luzes):
    """Quintal oeste: túmulos sem corpo, cada um com um objeto que o mar devolveu."""
    b = p["Tumulos"]
    pos = []
    for i in range(3):
        for j in range(4):
            pos.append((-20.5 - i * 6.2 + rng.uniform(-0.6, 0.6), -20 + j * 7.6 + rng.uniform(-0.7, 0.7)))
    from lote2_acampamento import bota
    for k, (x, y) in enumerate(pos):
        q = no_chao(x, y)
        g = rng.uniform(-6, 6)
        m = T(q) @ R(g, "Z")
        for j in range(9):   # contorno de pedras do mar e terra fofa
            a = j / 9 * math.tau
            bola(b, (1.45 * math.cos(a), 2.7 * math.sin(a), 0.12), rng.uniform(0.34, 0.52), tom(PED_CL, rng.uniform(0.8, 1.1)), m, lados=6, achata=0.7)
        torno(b, [(1.25, 0), (1.1, 0.35), (0.5, 0.55), (0.01, 0.6)], 9, (0.38, 0.29, 0.19), m @ E(1, 1.95, 1))
        t = k % 6
        if t == 0:    # remo fincado
            cilindro(b, (0, 2.5, -0.5), (0.2, 2.6, 5.6), 0.14, 0.14, MAD_CL, 6, m)
            varrer(b, [(0.2, 2.6, 5.4), (0.26, 2.62, 6.4), (0.3, 2.64, 7.6)], [(0.3, 0.14), (0.9, 0.14), (0.8, 0.1)], (0.72, 0.34, 0.24), up=Y_, m=m)
        elif t == 1:  # lápide de porta de cabine
            tabua(b, (-0.6, 2.6, -0.3), (-0.6, 2.6, 3.4), 1.15, 0.26, MAD_V, up=Y_, m=m, quebra=(0, 0.4))
            tabua(b, (0.6, 2.6, -0.3), (0.6, 2.6, 3.8), 1.15, 0.26, MAD, up=Y_, m=m, quebra=(0, 0.4))
            aro(b, 0.55, 0.12, LATAO, m @ T((0, 2.42, 2.5)) @ R(90, "X"), n1=12)
        elif t == 2:  # boia
            cilindro(b, (0, 2.6, -0.5), (0, 2.6, 3.4), 0.2, 0.18, MAD_V, 6, m)
            for j in range(4):
                a0 = j / 4 * math.tau
                pts = [V((1.0 * math.cos(a0 + i * 0.26), 2.4, 3.2 + 1.0 * math.sin(a0 + i * 0.26))) for i in range(7)]
                varrer(b, pts, (0.5, 0.5), OSSO if j % 2 else PANO_VERM, up=Y_, m=m, perfil=redondo(6), tampas=False)
        elif t == 3:  # pedra com chapéu
            adicionar(b, [(-1.0, 2.4, -0.2), (1.0, 2.4, -0.2), (1.0, 2.4, 2.2), (0.5, 2.4, 2.9), (-0.5, 2.4, 2.9), (-1.0, 2.4, 2.2), (-1.0, 3.0, -0.2), (1.0, 3.0, -0.2), (1.0, 3.0, 2.2), (0.5, 3.0, 2.9), (-0.5, 3.0, 2.9), (-1.0, 3.0, 2.2)],
                      [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6), (2, 1, 7, 8), (3, 2, 8, 9), (4, 3, 9, 10), (5, 4, 10, 11), (0, 5, 11, 6)], velho(PED_CL, q, None, 0.7), m)
            torno(b, [(1.0, 2.86), (1.05, 2.94), (0.55, 3.0), (0.5, 3.5), (0.3, 3.7), (0.01, 3.66)], 10, (0.80, 0.66, 0.38), m @ T((0, 2.7, 0)) @ R(8, "Y"))
            aro(b, 0.56, 0.08, PANO_VERM, m @ T((-0.4, 2.7, 3.1)) @ R(8, "Y"), n1=10)
        elif t == 4:  # âncora pequena
            ancora(b, m @ T((0, 2.6, 2.4)) @ R(14, "Y") @ E(0.42))
        else:         # botas e concertina
            for s in (-0.45, 0.45):
                bota(b, m @ T((s, 2.5, 0.3)) @ R(rng.uniform(-15, 15), "Z"))
            cilindro(b, (0, 3.0, -0.3), (0, 3.0, 2.6), 0.16, 0.14, MAD_V, 6, m)
            barra(b, (-0.8, 3.0, 1.9), (0.8, 3.0, 1.9), 0.2, 0.2, MAD_V, m=m)
        if k % 2 == 0:
            velinha(p["Velas"], brilho, m @ V((0.5, -2.0, 0.35)), 0.8, 0.15)
        if k % 3 == 0:
            for _ in range(5):
                c = m @ V((rng.uniform(-0.6, 0.6), rng.uniform(-1.4, 1.0), 0.6))
                barra(b, c - Z * 0.3, c + Z * 0.4, 0.05, 0.05, (0.36, 0.50, 0.24), up=X_, perfil=QUAD)
                bola(b, c + Z * 0.5, 0.2, rng.choice(((0.92, 0.84, 0.50), (0.80, 0.50, 0.58), (0.90, 0.90, 0.92))), lados=5)
    luzes.append(no_chao(-24, -16, 3.0))
    # portão com a placa, cerca de lanças e remos
    q = no_chao(-26.5, -27.5)
    for s in (-1, 1):
        cilindro(b, q + V((s * 3.6, 0, -1)), q + V((s * 3.6, 0, 7.2)), 0.42, 0.36, MAD_V, 8)
        vela(b, brilho, q + V((s * 3.6, 0, 7.2)), 0.7, 0.2)
    varrer(b, [q + V((-3.9, 0, 6.2)), q + V((0, 0, 7.4)), q + V((3.9, 0, 6.2))], (0.5, 0.5), MAD_ESC, perfil=redondo(6))
    placa_madeira(b, parede(q + V((0, -0.4, 5.3)), (0, -1, 0), giro=1), [("PARA QUEM", 0.52, None), ("NÃO CHEGOU", 0.52, None)], 5.4, 1.9, passo=0.8)
    for s in (-1.6, 1.6):
        corda_pts(b, [q + V((s, -0.3, 6.2)), q + V((s, -0.25, 7.0))], 0.06, lados=3)
    for k in range(26):
        if 10 <= k <= 12:
            continue
        if k < 17:
            x, y = -39.5 + k * 1.72, -27.5
            if abs(x + 26.5) < 3.8 or x > -15.5:
                continue
        else:
            x, y = -39.5, -27.5 + (k - 16) * 2.6
        q = no_chao(x, y)
        g = rng.uniform(-7, 7)
        cilindro(b, q - Z * 0.5, q + V((0.05 * g, 0, 3.6)), 0.13, 0.12, FERR, 5)
        torno(b, [(0.2, 0), (0.28, 0.2), (0.01, 0.8)], 5, FERR, T(q + V((0.05 * g, 0, 3.55))))
    for a, c in (((-39.5, -27.5), (-30.4, -27.5)), ((-22.6, -27.5), (-16, -27.5)), ((-39.5, -27.5), (-39.5, -2))):
        for z in (1.0, 2.9):
            n = 5
            for i in range(n):
                f0, f1 = i / n, (i + 1) / n
                q0, q1 = no_chao(a[0] + (c[0] - a[0]) * f0, a[1] + (c[1] - a[1]) * f0, z), no_chao(a[0] + (c[0] - a[0]) * f1, a[1] + (c[1] - a[1]) * f1, z)
                barra(b, q0, q1, 0.12, 0.16, FERR, perfil=QUAD)


def mata(p):
    v, f = p["Mata"], p["FolhagemMata"]
    casca = lambda i, q, n: mix((0.33, 0.27, 0.20), LIMO, 0.5 if ruido(q.x * 0.5, q.y * 0.5, q.z * 0.2) > 0.12 else 0.0)
    for x, y, alt in ((-31, 27, 30), (-15, 38, 36), (9, 40, 32), (29, 33, 34), (-42, 12, 27)):
        q = no_chao(x, y, -0.6)
        e = q + V((rng.uniform(-3, 3), rng.uniform(-2, 2), alt))
        cam = [q, q.lerp(e, 0.25) + V((rng.uniform(-1, 1), 0, 0)), q.lerp(e, 0.55) + V((rng.uniform(-1.4, 1.4), 0, 0)), e]
        tronco(v, cam, [1.9, 1.2, 1.0, 0.6], casca, 9, torce=0.1)
        for k in range(6):   # raízes de escora
            a = k / 6 * math.tau + rng.uniform(-0.2, 0.2)
            d = V((math.cos(a), math.sin(a), 0))
            tronco(v, [q + Z * 4.2 + d * 0.8, q + d * 2.6 + Z * 2.6, q + d * 3.9 - Z * 0.6], [0.5, 0.36, 0.26], casca, 5)
        for k in range(4):
            a = k / 4 * math.tau + rng.uniform(-0.4, 0.4)
            copa(f, e + V((math.cos(a) * 4.6, math.sin(a) * 4.6, rng.uniform(-3, 1))), rng.uniform(4.6, 6.0), tom((0.30, 0.42, 0.22), rng.uniform(0.85, 1.15)), 30)
        copa(f, e + Z * 2.4, 5.6, (0.34, 0.46, 0.24), 34)
        for k in range(4):   # cipós
            c = e + V((rng.uniform(-6, 6), rng.uniform(-6, 6), -3))
            corda_pts(v, [c, c - Z * 5 + X_ * 0.4, c - Z * rng.uniform(9, 15)], 0.1, (0.32, 0.36, 0.20), lados=3)
    for k in range(46):
        a, r = rng.uniform(0, math.tau), rng.uniform(26, 44)
        x, y = 2 + math.cos(a) * r * 1.05, -4 + math.sin(a) * r
        if chao(x, y) < MAR + 0.5 or (abs(x) < 7 and y < -22) or (x < -14 and -29 < y < 8) or (x > 12 and -14 < y < 20 and x < 46):
            continue
        q = no_chao(x, y, -0.1)
        if k % 3 == 0:
            samambaia(v, q, rng.uniform(2.0, 3.4))
        elif k % 3 == 1:
            capim(v, q, rng.uniform(1.4, 2.8), 8, (0.40, 0.52, 0.26))
        else:
            for _ in range(3):
                cogumelo(v, q + V((rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), 0)), rng.uniform(0.7, 1.4))
    for x, y in ((-31, -34), (30, -22), (-24, 30)):   # vitórias-régias nas poças
        for _ in range(6):
            q = V((x + rng.gauss(0, 2.4), y + rng.gauss(0, 2.4), MAR + 0.16))
            r = rng.uniform(0.7, 1.4)
            adicionar(v, [q] + [q + V((math.cos(a) * r, math.sin(a) * r, 0.04)) for a in [0.3 + i * 0.59 for i in range(11)]], [(0, i, i + 1) for i in range(1, 11)], tom((0.34, 0.52, 0.30), rng.uniform(0.85, 1.15)), fora=False)
    for x, y, r in ((-52, -20, 4), (50, 14, 4.4), (44, -34, 3.6), (-10, 54, 4), (20, -52, 3.4)):
        rochedo(p["Rochedos"], V((x, y, chao(x, y) + r * 0.35)), (r, r * 0.8, r * 1.1), ROCHA, sub=2, mare=MAR, musgo=MUSGO, estratos=4)
    gaivota(v, V((3.2, NY0, 41.0)), 210)
    gaivota(v, V((-NX, NY0 + 40, 20.2)), 160)
    for q, g in ((V((-30, -30, 44)), 40), (V((26, -10, 48)), 200)):
        gaivota(v, q, g, voando=True)
