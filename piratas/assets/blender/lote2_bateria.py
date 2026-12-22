"""Marco do lote 2: a Bateria do Leste, a fortificação que alguém virou contra o Elevador do Cobrador."""
from lote2_base import *
from lote2_naufragio import bote

HIST = ("O Porto ergueu a Bateria do Leste para afundar os barcos dos cobradores. Funcionou uma vez: o casco furado ainda está no "
        "raso. Na segunda, um canhão estourou. Na terceira, alguém virou um canhão para o lado da ilha, mirou o Elevador do "
        "Cobrador e disparou. Ninguém sabe quem foi. A bateria foi abandonada no mesmo dia: a mesa do carteado ficou posta, o "
        "paiol foi trancado com a pólvora dentro e o diário do artilheiro está aberto na contagem dos tiros. Alguém, depois, "
        "abriu um buraco nos fundos do paiol e levou dois barris.")
GRES = (0.62, 0.58, 0.50)
VERMELHO = (0.62, 0.22, 0.18)
ZP = 13.0
MAR = 0.0
RX, RY = 34.0, 27.0   # plataforma


def contorno(x, y):
    return math.hypot(x / RX, y / RY)


def chao(x, y):
    """Promontório: alto e plano no meio, praia a oeste (-X), penhasco a leste."""
    c = contorno(x, y) + 0.05 * ruido(x * 0.07, y * 0.07)
    plano = ZP - 0.5
    praia = 1.6 + 0.4 * ruido(x * 0.07, y * 0.07) + 2.0 * suave(-70, -40, x) - 6.0 * suave(-58, -98, x)
    lado = suave(30, 62, abs(y))
    praia -= 7.5 * lado
    fora_ = praia if x < -10 else praia - 9.0 * suave(-10, 12, x)
    return plano + (fora_ - plano) * suave(1.0, 1.32, c)


def no_chao(x, y, dz=0.0):
    return Vector((x, y, chao(x, y) + dz))


def pedra_t(b, c, tam, giro=0.0, cor=GRES, m=None, jit=0.07):
    """Pedra lavrada (28 triângulos) com quina quebrada."""
    mm = (m if m is not None else Matrix()) @ T(c) @ R(giro, "Z")
    varrer(b, [(-tam[0] / 2, 0, 0), (tam[0] / 2, 0, 0)], (tam[1], tam[2]), tom(cor, rng.uniform(0.80, 1.06)), m=mm, jit=jit, perfil=[(1, 0.82), (0.88, 1), (-0.88, 1), (-1, 0.82), (-1, -0.82), (-0.88, -1), (0.88, -1), (1, -0.82)])


def bateria(p, brilho, luzes):
    # ============================================================ promontório: terreno, penhasco e pedras
    def cor(x, y, z, inc):
        areia = tom(AREIA, 0.97 + 0.12 * ruido(x * 0.12, y * 0.12))
        areia = mix(areia, AREIA_MOLHADA, suave(MAR + 1.2, MAR + 0.2, z))
        areia = mix(areia, (0.36, 0.50, 0.47), suave(MAR - 0.5, MAR - 7, z))
        grama = mix((0.50, 0.54, 0.30), (0.62, 0.58, 0.38), 0.5 + 0.5 * ruido(x * 0.09, y * 0.09))
        c = mix(areia, grama, suave(ZP - 4, ZP - 1.5, z))
        return mix(c, tom(ROCHA, 0.9), suave(0.7, 1.2, inc) * suave(MAR, 3, z))
    terreno(p["Terreno"], chao, cor, -110, 84, -84, 84, 76, 66)
    rk = p["Penhasco"]
    a = -2.2
    while a < 2.2:  # colunas de rocha do lado do mar
        for r_, h_, w in ((1.10, ZP - 1.6, 7.0), (1.36, ZP * 0.5, 6.0)):
            aa = a + rng.uniform(-0.05, 0.05)
            x, y = math.cos(aa) * RX * r_, math.sin(aa) * RY * r_
            topo = h_ * rng.uniform(0.8, 1.0) * (0.75 if abs(aa) > 1.7 else 1.0)
            alt = (topo + 9) / 1.72
            rochedo(rk if a < 0 else p["PenhascoNorte"], (x, y, topo - alt * 0.84), (w * rng.uniform(0.85, 1.15), w * rng.uniform(0.8, 1.1), alt), tom(ROCHA, rng.uniform(0.85, 1.05)), sub=2 if r_ > 1.2 else 3,
                    mare=MAR, musgo=(0.46, 0.52, 0.28), planos=11, estratos=6)
        a += 0.29
    for x, y, r_, z in ((58, -20, 6, 4), (64, 6, 7, 6), (56, 28, 5, 2.4), (44, 44, 6, 4), (40, -44, 6, 5), (72, -34, 5, 3), (-34, -44, 6, 5), (-26, 46, 6, 4.5), (-50, 40, 4, 3), (-54, -38, 5, 3.6)):
        alt = (z + 7) / 1.72
        rochedo(p["PenhascoNorte"], (x, y, z - alt * 0.84), (r_, r_ * rng.uniform(0.75, 1.0), alt), tom(ROCHA_ESC, rng.uniform(0.95, 1.2)), sub=2, mare=MAR, musgo=(0.46, 0.52, 0.28) if z > 4 else None, estratos=6)
    for g, r_, w in ((128, 1.22, 5.5), (140, 1.30, 4.0), (176, 1.24, 5.0), (190, 1.30, 6.2), (206, 1.22, 4.4), (221, 1.31, 5.6), (236, 1.24, 6.4), (249, 1.34, 4.6)):
        x, y = math.cos(math.radians(g)) * RX * r_, math.sin(math.radians(g)) * RY * r_  # afloramentos no pé da encosta
        h_ = w * rng.uniform(0.75, 1.1)
        rochedo(p["PenhascoNorte"], (x, y, chao(x, y) + h_ * 0.1), (w, w * rng.uniform(0.65, 0.9), h_), tom(ROCHA, rng.uniform(0.88, 1.08)), sub=2, musgo=(0.46, 0.52, 0.28), planos=10, estratos=5)
    # ============================================================ plataforma de lajes em leque
    b = p["Plataforma"]
    y = -RY
    while y < RY:
        h_ = rng.uniform(2.2, 2.9)
        x = -RX + rng.uniform(-1, 0)
        while x < RX:
            w = rng.uniform(2.4, 4.2)
            xc, yc = x + w / 2, y + h_ / 2
            if contorno(xc, yc) < 0.93:
                afunda = 0.16 * ruido(xc * 0.1, yc * 0.1)
                varrer(b, [(x + 0.06, yc, ZP - 0.25 + afunda), (x + w - 0.06, yc, ZP - 0.25 + afunda + rng.uniform(-0.05, 0.05))], (h_ - 0.12, 0.6), mix(tom(GRES, rng.uniform(0.80, 1.05)), FULIGEM, 0.85 * suave(9.5, 2.5, math.hypot(xc - 25.5, yc - 11.5) + 2.0 * ruido(xc * 0.4, yc * 0.4))), jit=0.05, perfil=[(1, 0.7), (0.93, 1), (-0.93, 1), (-1, 0.7), (-1, -1), (1, -1)])
                if rng.random() < 0.08:
                    capim(p["Mato"], (x + 0.05, yc, ZP), rng.uniform(0.7, 1.3), 4)
            x += w
        y += h_
    # ============================================================ muralha do lado do mar com 5 canhoneiras
    angs = [math.radians(g) for g in (-58, -29, 0, 29, 58)]
    b = p["Muralha"]
    R1 = 0.965

    def em_arco(a, dentro=0.0):
        p_ = Vector((math.cos(a) * RX * R1, math.sin(a) * RY * R1, 0))
        t_ = Vector((-math.sin(a) * RX, math.cos(a) * RY, 0)).normalized()
        n_ = Vector((t_.y, -t_.x, 0))
        return p_ - n_ * dentro, t_, n_
    # comprimento de arco amostrado para distribuir as pedras por igual
    am = [math.radians(-100 + 200 * i / 800) for i in range(801)]
    ac = [0.0]
    for a0, a1 in zip(am, am[1:]):
        ac.append(ac[-1] + (em_arco(a1)[0] - em_arco(a0)[0]).length)

    def ang_de(s):
        lo = min(range(len(ac)), key=lambda i: abs(ac[i] - s)) if s < ac[-1] else len(am) - 1
        return am[lo]
    total = ac[-1]
    s_can = [ac[min(range(801), key=lambda i: abs(am[i] - a))] for a in angs]
    FI = 1.42
    for f in range(5):
        s = (f % 2) * 1.4
        while s < total:
            w = rng.uniform(2.3, 3.3)
            sc = s + w / 2
            s += w
            vao = min(abs(sc - c) for c in s_can)
            if f >= 1 and vao < 1.9 + (0.5 if f > 2 else 0):
                continue  # a boca da canhoneira
            a = ang_de(sc)
            if f == 4 and (rng.random() < 0.12 or abs(a - angs[3]) < 0.16):
                continue  # pedra que caiu (o estouro levou um pedaço)
            q, t_, n_ = em_arco(a)
            c = GRES if rng.random() > 0.12 else gs.PEDRA_AZUL
            if abs(a - angs[3]) < 0.2:
                c = mix(c, FULIGEM, 0.5)
            pedra_t(b if a < 0.1 else p["MuralhaNorte"], (q.x, q.y, ZP + FI * (f + 0.5)), (w - 0.1, 3.4 - 0.16 * f, FI - 0.07), math.degrees(math.atan2(t_.y, t_.x)), c)
    for k, a in enumerate(angs):  # ombreiras chanfradas, soleira e lintel de madeira
        q, t_, n_ = em_arco(a)
        g = math.degrees(math.atan2(t_.y, t_.x))
        alvo = b if a < 0.1 else p["MuralhaNorte"]
        pedra_t(alvo, (q.x, q.y, ZP + FI * 1.0), (4.4, 3.8, 0.5), g, tom(GRES, 1.1))
        if k != 3:
            q2 = q + Z * (ZP + FI * 4 + 0.1)
            for d in (-0.9, 0.9):
                barra(alvo, q2 - t_ * 3.2 + n_ * d, q2 + t_ * 3.2 + n_ * d, 1.3, 0.7, tom(MAD_ESC, rng.uniform(0.95, 1.2)))
        for sgn in (-1, 1):
            aro(alvo, 0.36, 0.1, FERRO, T(q - n_ * 1.9 + t_ * sgn * 3.0 + Z * (ZP + 2.4)) @ R(g, "Z") @ R(90, "X"), n1=9)
    for k in range(int(total / 3.6)):  # capeamento e ameias gastas
        s = 1.8 + k * 3.6
        if min(abs(s - c) for c in s_can) < 2.6:
            continue
        a = ang_de(s)
        if abs(a - angs[3]) < 0.2:
            continue
        q, t_, n_ = em_arco(a)
        g = math.degrees(math.atan2(t_.y, t_.x))
        alvo = b if a < 0.1 else p["MuralhaNorte"]
        pedra_t(alvo, (q.x, q.y, ZP + FI * 5 + 0.22), (3.4, 3.2, 0.5), g, tom(GRES, 1.12))
        if rng.random() < 0.72:
            pedra_t(alvo, (q.x + n_.x * 0.5, q.y + n_.y * 0.5, ZP + FI * 5 + 1.15), (2.0, 1.7, 1.4), g + rng.uniform(-6, 6), GRES)
    for k in range(16):  # pedras do estouro espalhadas
        q, t_, n_ = em_arco(angs[3] + rng.uniform(-0.25, 0.25), rng.uniform(-6, 9))
        z = ZP + 0.4 if contorno(q.x, q.y) < 0.95 else max(MAR, chao(q.x, q.y)) + 0.4
        pedra_t(p["MuralhaNorte"], (q.x, q.y, z), (rng.uniform(0.8, 1.9), rng.uniform(0.8, 1.4), rng.uniform(0.6, 1.1)), rng.uniform(0, 180), mix(GRES, FULIGEM, rng.uniform(0.1, 0.6)), jit=0.14)
    # banqueta (degrau de tiro) entre os canhões
    for k in range(4):
        a = (angs[k] + angs[k + 1]) / 2
        q, t_, n_ = em_arco(a, 2.8)
        pedra_t(b, (q.x, q.y, ZP + 0.45), (5.0, 1.9, 0.9), math.degrees(math.atan2(t_.y, t_.x)), tom(GRES, 0.95))
    # ============================================================ canhões
    b = p["Canhoes"]
    est = p["CanhaoEstourado"]
    for k, a in enumerate(angs):
        q, t_, n_ = em_arco(a, 5.6)
        g = math.degrees(math.atan2(n_.y, n_.x))
        base = T((q.x, q.y, ZP))
        if k == 1:
            continue
        if k == 3:
            canhao(est, base @ R(g + 11, "Z") @ T((-1.2, 0.6, 0)) @ R(-5, "X"), estourado=True)
            for j in range(9):  # estilhaços de ferro, um cravado na porta do telheiro
                c = q + Vector((rng.uniform(-9, 8), rng.uniform(-8, 8), ZP + 0.25))
                varrer(est, [c, c + Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), 0.3)), c + Vector((rng.uniform(-1.6, 1.6), rng.uniform(-1.6, 1.6), 0.35))], [(0.8, 0.25), (0.7, 0.2), (0.1, 0.06)], (0.20, 0.19, 0.20), jit=0.08)
            continue
        mc = base @ R(g + rng.uniform(-2, 2), "Z")
        canhao(b, mc)
        for sgn in (-1, 1):  # bragueiro: a corda grossa que segura o coice
            corda(b, mc @ Vector((-2.4, sgn * 0.5, 2.6)), q + n_ * 3.7 + t_ * sgn * 3.0 + Z * (ZP + 2.4), queda=1.3, r=0.15, n=7)
            polia(b, mc @ Vector((1.6, sgn * 2.1, 1.4)), esc=0.8, giro=g)
        # soquete, lanada e colher apoiados na muralha; balde de água; pilha de balas; tina de estopim
        for j, (sg, cor_) in enumerate(((2.6, PANO), (3.1, MAD_ESC), (3.6, LATAO))):
            p0 = q + t_ * sg - n_ * 0.6 + Z * (ZP + 0.1)
            p1 = q + t_ * (sg + 0.2) + n_ * 3.4 + Z * (ZP + 6.2)
            cilindro(b, p0, p1, 0.1, 0.1, MAD_CL, 5)
            torno(b, [(0.12, 0), (0.36, 0.05), (0.36, 0.9), (0.2, 1.0)], 8, cor_, T(p1) @ eixo_z(p1 - p0) @ T((0, 0, -0.9)))
        w = q - t_ * 2.7 - n_ * 1.4
        torno(b, [(0.5, 0), (0.66, 1.2), (0.6, 1.2), (0.55, 0.9), (0.01, 0.9)], 10, [MAD_CL, MAD_CL, MAD_CL, (0.30, 0.44, 0.50)], T((w.x, w.y, ZP)))
        aro(b, 0.6, 0.05, FERRO, T((w.x, w.y, ZP + 1.3)) @ R(g + 90, "Z") @ R(60, "X"), n1=10)
        w = q + t_ * 4.9 - n_ * 1.0
        if k != 4:
            balas(b, (w.x, w.y, ZP), 4)
    # o canhão virado para a ilha: rastro das rodas, calço, alavancas e o cartaz de mira
    q, t_, n_ = em_arco(angs[1], 13.0)
    vg = Vector((q.x - 2, q.y - 1.5, ZP))
    mira = 158
    tr = p["CanhaoVirado"]
    mv = T(vg) @ R(mira, "Z") @ R(-9, "Y")
    canhao(tr, mv @ T((0, 0, 0.55)))
    for j in range(5):
        tabua(tr, (-3.4 + j * 1.45, -2.6, 0.25), (-3.4 + j * 1.45, 2.6, 0.25), 1.36, 0.35, tom(MAD_V, rng.uniform(0.85, 1.1)), m=T(vg) @ R(mira, "Z"), quebra=(0.4, 0.4), pregos=True)
    for sgn in (-1, 1):  # marcas de arrasto em arco, do lugar antigo até aqui
        q0 = em_arco(angs[1], 5.6)[0]
        for j in range(16):
            f0, f1 = j / 16, (j + 0.8) / 16
            c0 = q0.lerp(Vector((vg.x, vg.y, 0)), f0) + Vector((0, 2.6 * math.sin(f0 * math.pi) + sgn * 1.6, 0))
            c1 = q0.lerp(Vector((vg.x, vg.y, 0)), f1) + Vector((0, 2.6 * math.sin(f1 * math.pi) + sgn * 1.6, 0))
            barra(tr, (c0.x, c0.y, ZP + 0.14), (c1.x, c1.y, ZP + 0.14), 0.42, 0.04, tom(FULIGEM, 2.2), perfil=QUAD)
    dm_ = R(mira, "Z").to_3x3() @ Vector((1, 0, 0))
    for sgn in (-1, 1):  # sacos de areia em ferradura
        for j in range(5):
            for z in range(3 - (j > 3)):
                an = math.radians(mira) + sgn * (0.75 + j * 0.42) + (0.2 if z % 2 else 0)
                c = vg + Vector((math.cos(an) * 6.2, math.sin(an) * 6.2, 0.55 + z * 0.92))
                varrer(tr, [c - Vector((-math.sin(an), math.cos(an), 0)) * 1.25, c - Vector((-math.sin(an), math.cos(an), 0)) * 0.7, c + Vector((-math.sin(an), math.cos(an), 0)) * 0.7, c + Vector((-math.sin(an), math.cos(an), 0)) * 1.25],
                       [(0.6, 0.5), (1.35, 1.0), (1.35, 1.0), (0.6, 0.5)], tom((0.72, 0.62, 0.44), rng.uniform(0.82, 1.08)), perfil=redondo(8), jit=0.05)
    cilindro(tr, vg + Vector((3.8, 3.4, 0)), vg + Vector((3.3, 3.4, 5.6)), 0.16, 0.14, MAD_V, 6)
    pl = parede(vg + Vector((3.2, 3.4, 4.6)), (-0.5, -1, 0), giro=6)
    tabua(tr, (-2.3, 0, 0), (2.3, 0, 0), 1.9, 0.18, MAD_CL, m=pl, quebra=(0.3, 0.3))
    letreiro(tr, "ELE ESTÁ", 0.5, VERMELHO, pl @ T((0, 0.4, 0.1)), esp=0.04)
    letreiro(tr, "LÁ EM CIMA", 0.5, VERMELHO, pl @ T((0, -0.36, 0.1)), esp=0.04)
    # ============================================================ paiol abobadado
    b = p["Paiol"]
    bi = p["Interior"]
    PL, PW, HP = 17.0, 12.5, 6.6
    mp = T((-15.5, -9.5, ZP)) @ R(8, "Z")
    FJ = 1.32
    rng.seed(5)
    for f in range(5):  # paredes laterais com contraforte
        for lado in (-1, 1):
            x = -PL / 2 - (f % 2) * 1.2
            while x < PL / 2 - 0.05:
                w = min(rng.uniform(2.0, 3.0), PL / 2 - x)
                x0_ = max(x, -PL / 2)
                if x + w - x0_ > 0.5:
                    pedra_t(b, ((x0_ + x + w) / 2, lado * PW / 2, FJ * (f + 0.5)), (x + w - x0_ - 0.08, 1.7, FJ - 0.06), 0, tom(GRES, 0.95), mp)
                x += w
            if f < 4:
                for x in (-PL / 2 + 1.4, 0, PL / 2 - 1.4):
                    pedra_t(b, (x, lado * (PW / 2 + 1.35 - f * 0.16), FJ * (f + 0.5)), (1.9, 1.5 - f * 0.2, FJ - 0.06), 0, tom(GRES, 0.88), mp)
    ab = p["Abobada"]
    NA = 9
    for k in range(NA):  # abóbada de aduelas, com telha de pedra por cima
        a0, a1 = k / NA * math.pi, (k + 1) / NA * math.pi
        x = -PL / 2
        fil = 0
        while x < PL / 2 - 0.1:
            w = min(2.4 if fil or k % 2 else 1.3, PL / 2 - x)
            ri, re = PW / 2 - 0.9, PW / 2 + 0.75 + rng.uniform(-0.08, 0.08)
            vs = [(xx, r_ * math.cos(a), HP + r_ * 0.72 * math.sin(a)) for xx in (x + 0.04, x + w - 0.04) for r_, a in ((ri, a0 + 0.008), (re, a0 + 0.008), (re, a1 - 0.008), (ri, a1 - 0.008))]
            adicionar(ab, vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mix(tom(GRES, rng.uniform(0.78, 1.02)), (0.46, 0.52, 0.28), 0.55 if (k in (3, 4, 5) and rng.random() < 0.4) else 0), mp, var=0.04)
            x += w
            fil += 1
    for lado in (-1, 1):  # testadas: frente (-X) com porta; fundos (+X) com o rombo
        for f in range(9):
            y = -PW / 2 - (f % 2) * 0.9 + 0.6
            z = FJ * (f + 0.5)
            while y < PW / 2 - 0.6:
                w = rng.uniform(1.7, 2.6)
                y0_, y1_ = max(y, -PW / 2 + 0.6), min(y + w, PW / 2 - 0.6)
                y += w
                if y1_ - y0_ < 0.4:
                    continue
                yc = (y0_ + y1_) / 2
                arco_ = HP + (PW / 2 + 0.2) * 0.72 * math.sqrt(max(0, 1 - (yc / (PW / 2 + 0.2)) ** 2))
                if z + 0.3 > max(HP, arco_):
                    continue
                if lado < 0 and abs(yc) < 2.4 + (y1_ - y0_) / 2 - 0.4 and z < 7.7:
                    for s0, s1 in ((y0_, -2.4), (2.4, y1_)):
                        if s1 - s0 > 0.4:
                            pedra_t(b, (lado * PL / 2, (s0 + s1) / 2, z), (1.7, s1 - s0 - 0.08, FJ - 0.06), 0, tom(GRES, 0.95), mp)
                    continue
                if lado > 0 and abs(yc - 0.6) < 2.6 + (0.9 if f % 2 else 0.1) + (y1_ - y0_) / 2 - 0.9 and z < 7.8:
                    continue
                pedra_t(b, (lado * PL / 2, yc, z), (1.7, y1_ - y0_ - 0.08, FJ - 0.06), 0, tom(GRES, 0.95), mp)
    # porta: ombreiras, arco, folha de carvalho com cintas, corrente e cadeado, placa
    for s in (-1, 1):
        for f in range(5):
            pedra_t(b, (-PL / 2 - 0.35, s * 2.95, 0.76 + f * 1.5), (1.6, 1.0, 1.44), 0, tom(GRES, 1.14), mp)
    for k in range(7):
        a0, a1 = k / 7 * math.pi, (k + 1) / 7 * math.pi
        vs = [(xx, r_ * math.cos(a), 7.4 + r_ * 0.62 * math.sin(a)) for xx in (-PL / 2 - 1.15, -PL / 2 + 0.4) for r_, a in ((2.35, a0 + 0.02), (3.5, a0 + 0.02), (3.5, a1 - 0.02), (2.35, a1 - 0.02))]
        adicionar(b, vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tom(GRES, 1.2 if k == 3 else rng.uniform(1.0, 1.12)), mp)
    xd = -PL / 2 - 0.35
    for k in range(5):
        y = -1.95 + k * 0.98
        tabua(b, (xd, y, 0.1), (xd, y, 7.5 + 1.3 * math.sqrt(max(0, 1 - (y / 2.45) ** 2))), 0.94, 0.4, tom(MAD_ESC, rng.uniform(1.05, 1.35)), up=Vector((-1, 0, 0)), m=mp)
    for z in (1.4, 4.0, 6.6):
        varrer(b, [(xd - 0.26, 2.3, z), (xd - 0.26, 0, z), (xd - 0.26, -1.2, z), (xd - 0.26, -2.1, z + 0.02)], [(0.12, 0.5), (0.12, 0.5), (0.12, 0.42), (0.12, 0.1)], FERRO, m=mp, perfil=QUAD)
        for y in (-1.4, -0.5, 0.5, 1.4, 2.0):
            prego(b, (xd - 0.32, y, z), (-1, 0, 0), 0.15, FERRUGEM, mp)
    for s in (-1, 1):
        aro(b, 0.34, 0.09, FERRO, mp @ T((xd - 1.0, s * 2.7, 4.6)) @ R(90, "X"), n1=8)
    for z0, z1 in ((4.6, 3.2), (3.2, 4.6)):
        corrente(b, [mp @ Vector((xd - 1.05, -2.7, z0)), mp @ Vector((xd - 0.75, 0, 3.7)), mp @ Vector((xd - 1.05, 2.7, z1))], 0.3, FERRO)
    cad = mp @ parede((xd - 1.0, 0, 3.3), (-1, 0, 0))
    torno(b, [(0.62, -0.2), (0.66, 0), (0.62, 0.2)], 10, LATAO, cad @ E(1, 0.9, 1))
    varrer(b, [(-0.4, 0.3, 0), (-0.4, 0.9, 0), (0, 1.2, 0), (0.4, 0.9, 0), (0.4, 0.3, 0)], (0.16, 0.16), FERRO, up=Vector((0, 0, 1)), m=cad)
    torno(b, [(0.12, 0), (0.12, 0.05)], 6, FULIGEM, cad @ T((0, 0, 0.2)))
    pl = mp @ parede((xd - 1.0, 0, 10.0), (-1, 0, 0), giro=-3)
    tabua(b, (-3.2, 0, 0), (3.2, 0, 0), 2.0, 0.2, OSSO, m=pl, quebra=(0.2, 0.25))
    letreiro(b, "PERIGO", 0.72, VERMELHO, pl @ T((0, 0.38, 0.12)), esp=0.05)
    letreiro(b, "PÓLVORA", 0.52, (0.14, 0.11, 0.10), pl @ T((0, -0.48, 0.12)), esp=0.05)
    for s in (-1, 1):
        prego(b, (s * 2.8, 0.6, 0.1), (0, 0, 1), 0.13, m=pl)
    # respiradouros e chaminé de ventilação
    for x in (-3.5, 3.5):
        torno(ab, [(0.6, 0), (0.6, 1.6), (0.9, 1.7), (0.05, 2.3)], 8, tom(GRES, 0.85), mp @ T((x, 0, HP + PW / 2 * 0.72 + 0.3)))
    # entulho e picareta no rombo; rastro de pólvora saindo
    for k in range(18):
        q = mp @ Vector((PL / 2 + rng.uniform(-0.8, 4.6), 0.6 + rng.uniform(-3.4, 3.4), 0.35))
        pedra_t(b, q, (rng.uniform(0.7, 1.7), rng.uniform(0.7, 1.3), rng.uniform(0.5, 1.0)), rng.uniform(0, 180), GRES, jit=0.14)
    pi = mp @ T((PL / 2 + 3.2, -3.4, 0.3)) @ R(30, "Z") @ R(58, "Y")
    cilindro(b, (0, 0, 0), (0, 0, 5.0), 0.14, 0.12, MAD_CL, 6, pi)
    varrer(b, [(-1.6, 0, 4.4), (-0.7, 0, 4.85), (0, 0, 4.95), (0.7, 0, 4.85), (1.6, 0, 4.4)], [(0.08, 0.08), (0.3, 0.3), (0.45, 0.45), (0.3, 0.3), (0.12, 0.3)], FERRO, m=pi, up=Vector((0, 0, 1)))
    # ------------------------------------------------------------ dentro do paiol
    x = -PL / 2 + 0.8
    while x < PL / 2 - 0.7:  # estrado de madeira (sem prego de ferro: não pode dar faísca)
        tabua(bi, (x + 0.55, -PW / 2 + 0.9, 0.28), (x + 0.55, PW / 2 - 0.9, 0.28), 1.04, 0.25, tom(MAD_CL, rng.uniform(0.72, 0.95)), m=mp)
        x += 1.12
    ES = PW / 2 - 2.0
    for s in (-1, 1):  # prateleiras com barris deitados em berço
        for z in (0.5, 3.6):
            for dy in (-1.0, 1.0):
                barra(bi, (-PL / 2 + 1.6, s * ES + dy, z), (PL / 2 - 3.0, s * ES + dy, z), 0.4, 0.4, MAD_ESC, m=mp)
        for x in (-PL / 2 + 1.6, -1.8, PL / 2 - 3.0):
            for dy in (-1.1, 1.1):
                barra(bi, (x, s * ES + dy, 0.3), (x, s * ES + dy, 6.4), 0.45, 0.45, MAD_ESC, up=Vector((1, 0, 0)), m=mp)
        for z in (0.7, 3.8):
            for j in range(4):
                x = -PL / 2 + 3.0 + j * 2.75
                if s > 0 and z < 1 and j in (2, 3):
                    for d in (-0.7, 0.7):  # marca de poeira dos que levaram
                        barra(bi, (x + d, s * ES - 1.2, z + 0.03), (x + d, s * ES + 1.2, z + 0.03), 0.3, 0.04, FULIGEM, m=mp, perfil=QUAD)
                    continue
                bm_ = mp @ T((x, s * (ES + 1.2), z + 0.95)) @ R(90 * s, "X")
                barril(bi, bm_ @ T((0, 0, 0)), cor=(0.40, 0.26, 0.17), esc=0.66, aros=LATAO)
                letreiro(bi, "XXX", 0.36, (0.92, 0.84, 0.66), bm_ @ T((0, 0, 2.52)) @ R(180 if s < 0 else 0, "Z"), esp=0.03)
    # barril aberto derramando, rastro de pólvora até o rombo e o pavio
    bm_ = mp @ T((1.8, 0.2, 1.35)) @ R(20, "Z") @ R(96, "Y")
    barril(bi, bm_, cor=(0.40, 0.26, 0.17), esc=0.66, cheio=FULIGEM, aros=LATAO)
    torno(bi, [(1.4, 0), (0.7, 0.35), (0.01, 0.5)], 10, FULIGEM, mp @ T((4.6, 1.0, 0.42)) @ E(1.2, 0.9, 1))
    pts = [Vector((4.8, 1.0, 0.45)), Vector((6.4, 0.4, 0.45)), Vector((7.8, 0.9, 0.45)), Vector((9.6, 0.5, 0.12)), Vector((11.8, 1.2, 0.14)), Vector((14.0, 0.6, 0.14)), Vector((16.4, 1.6, 0.14))]
    varrer(bi, pts, [(0.8 - 0.07 * k, 0.12) for k in range(7)], FULIGEM, m=mp, jit=0.05)
    # carrinho de mão com cartuchos de pano, pá de cobre, lampião blindado atrás do vidro
    for k in range(9):
        c = Vector((-5.6 + (k % 3) * 0.75, -0.9 + (k // 3) * 0.78, 1.0))
        varrer(bi, [c - Z * 0.5, c, c + Z * 0.5, c + Z * 0.75], [(0.6, 0.6), (0.72, 0.72), (0.5, 0.5), (0.2, 0.2)], tom(PANO, rng.uniform(0.8, 1.0)), perfil=redondo(7), up=Vector((1, 0, 0)), m=mp)
    caixote(bi, mp @ T((-4.9, -0.2, 0.9)), 2.6, aberto=True, texto="CARGA", cor_txt=OSSO)
    cilindro(bi, (PL / 2 - 2.2, -PW / 2 + 1.2, 0.4), (PL / 2 - 2.8, -PW / 2 + 0.9, 5.6), 0.11, 0.1, MAD_CL, 6, mp)
    superficie(bi, lambda u, v: Vector((PL / 2 - 2.2 + (u - 0.5) * 1.1, -PW / 2 + 1.25 + 0.15 * math.sin(u * 3.1), 0.35 + v * 1.4)), 3, 2, (0.70, 0.42, 0.26), esp=0.07, m=mp)
    lampiao(bi, brilho, mp @ Vector((-2.0, 0, 7.4)), luzes=luzes)
    corrente(bi, [mp @ Vector((-2.0, 0, 9.7)), mp @ Vector((-2.0, 0, HP + 4.0))], 0.16, LATAO)
    lampiao(bi, brilho, mp @ Vector((PL / 2 - 1.8, 3.6, 0.45)), luzes=luzes)
    luzes[-1] = mp @ Vector((PL / 2 - 2.2, 2.4, 3.2))
    lt = mp @ parede((-PL / 2 + 0.95, 0.0, 5.4), (1, 0, 0))  # regra pintada por dentro da porta
    tabua(bi, (-1.9, 0, 0), (1.9, 0, 0), 2.2, 0.15, OSSO, m=lt)
    for k, tx in enumerate(("SEM FOGO", "SEM FERRO", "SEM O NILO")):
        letreiro(bi, tx, 0.36, (0.14, 0.11, 0.10), lt @ T((0, 0.65 - k * 0.62, 0.09)), esp=0.03)
    # ============================================================ telheiro dos artilheiros: mesa de carteado, beliche, diário
    b = p["Telheiro"]
    mt = T((-9.5, 13.5, ZP)) @ R(-6, "Z")
    LT, WT = 15.0, 9.0
    for sx in (-1, 0, 1):
        for sy, h_ in ((-1, 8.6), (1, 11.2)):
            varrer(b, [(sx * LT / 2, sy * WT / 2, -0.2), (sx * LT / 2, sy * WT / 2, h_)], (0.8, 0.8), MAD_ESC, up=Vector((1, 0, 0)), m=mt)
            for d in (-1, 1):
                if abs(sx + d) <= 1 and not (sy < 0 and sx == 0):
                    barra(b, (sx * LT / 2, sy * WT / 2, h_ - 2.4), (sx * LT / 2 + d * 2.2, sy * WT / 2, h_ - 0.3), 0.4, 0.4, MAD_ESC, m=mt)
        barra(b, (sx * LT / 2, -WT / 2 - 1.0, 8.45), (sx * LT / 2, WT / 2 + 0.8, 11.5), 0.5, 0.7, MAD_ESC, m=mt)
    for sy, h_ in ((-1, 8.6), (1, 11.2)):
        barra(b, (-LT / 2 - 0.8, sy * WT / 2, h_), (LT / 2 + 0.8, sy * WT / 2, h_), 0.6, 0.6, MAD_ESC, m=mt)
    x = -LT / 2 - 1.0
    k = 0
    while x < LT / 2 + 1.0:  # cobertura de tábuas com mata-junta; falta uma, uma está solta
        k += 1
        if k != 8:
            e = rng.uniform(-0.3, 0.2)
            tabua(b, (x + 0.6, -WT / 2 - 1.4 + e, 8.9), (x + 0.6, WT / 2 + 1.2, 12.15), 1.16, 0.25, tom(rng.choice([MAD_V, MAD, VERMELHO, MAD_V]), rng.uniform(0.82, 1.05)), m=mt, quebra=(0.5, 0.1), pregos=True)
        x += 1.2
    for k in range(9):  # parede dos fundos
        tabua(b, (-LT / 2, WT / 2 + 0.3, 0.6 + k * 1.12), (LT / 2, WT / 2 + 0.3, 0.6 + k * 1.12), 1.06, 0.3, tom(MAD_V, rng.uniform(0.8, 1.05)), up=Vector((0, 1, 0)), m=mt, quebra=(0.3, 0.3), pregos=True)
    # a contagem dos tiros riscada na parede
    pt_ = mt @ parede((-3.85, WT / 2 + 0.12, 6.6), (0, -1, 0))
    tabua(b, (-3.4, 0, 0), (3.4, 0, 0), 4.0, 0.12, (0.17, 0.21, 0.20), m=pt_, tiras=1)
    letreiro(b, "BARCOS DO COBRADOR", 0.38, (0.92, 0.90, 0.82), pt_ @ T((0, 1.45, 0.08)), esp=0.02)
    for k, (tx, n) in enumerate((("TIROS", 14), ("NO ALVO", 1), ("NOSSOS", 1))):
        letreiro(b, tx, 0.32, (0.92, 0.90, 0.82), pt_ @ T((-2.2, 0.7 - k * 0.85, 0.08)), esp=0.02)
        for j in range(n):
            if j % 5 == 4:
                cubo(b, (-0.62 + (j - 2) * 0.24, 0.7 - k * 0.85, 0.08), (0.05, 0.95, 0.03), (0.92, 0.90, 0.82), pt_, giro=62)
            else:
                cubo(b, (-0.62 + j * 0.24, 0.7 - k * 0.85, 0.08), (0.05, 0.5, 0.03), (0.92, 0.90, 0.82), pt_, giro=rng.uniform(-5, 5))
    # mesa redonda (tampo de carretel) com cartas, canecas, moedas, vela
    me = mt @ T((2.6, 0.2, 0.15))
    torno(b, [(0.9, 0), (0.7, 0.3), (0.65, 2.6), (0.9, 2.8)], 10, MAD, me)
    torno(b, [(2.5, 2.8), (2.55, 2.95), (2.5, 3.1)], 16, MAD_CL, me)
    for k in range(4):  # quatro mãos de cartas: quatro jogadores, três copos virados
        a = k / 4 * math.tau + 0.4
        for j in range(4):
            cubo(b, (math.cos(a + (j - 1.5) * 0.09) * 1.75, math.sin(a + (j - 1.5) * 0.09) * 1.75, 3.13 + j * 0.012), (0.62, 0.42, 0.02), OSSO if (k + j) % 5 else PANO_VERM, me, giro=math.degrees(a) + (j - 1.5) * 9)
        c = me @ T((math.cos(a + 0.55) * 1.7, math.sin(a + 0.55) * 1.7, 3.1))
        if k == 2:
            c = c @ T((0, 0, 0.24)) @ R(90, "X")
        torno(b, [(0.24, 0), (0.27, 0.6), (0.21, 0.6), (0.2, 0.1), (0.01, 0.1)], 8, ZINCO, c)
        # banco de cada um (um caído)
        sb = mt @ T((2.6 + math.cos(a) * 3.9, 0.2 + math.sin(a) * 3.4, 0.1))
        if k == 1:
            sb = sb @ T((0, 0, 0.75)) @ R(90, "X") @ T((0, 0, -1))
        torno(b, [(0.85, 1.7), (0.9, 1.82), (0.85, 1.95)], 10, MAD, sb)
        for j in range(3):
            an = j / 3 * math.tau
            barra(b, (math.cos(an) * 0.85, math.sin(an) * 0.85, 0), (math.cos(an) * 0.4, math.sin(an) * 0.4, 1.75), 0.18, 0.18, MAD_ESC, m=sb, up=Vector((1, 0.1, 0)), perfil=QUAD)
    for k in range(9):
        torno(b, [(0.17, 0), (0.17, 0.05)], 7, OURO, me @ T((rng.gauss(0, 0.45), rng.gauss(0, 0.45), 3.11 + 0.05 * (k % 3))))
    torno(b, [(0.26, 0), (0.28, 0.7), (0.1, 1.05), (0.1, 1.4)], 7, (0.24, 0.38, 0.28), me @ T((-0.7, 0.8, 3.1)))
    lampiao(b, brilho, mt @ Vector((2.6, 0.2, 6.6)), luzes=luzes)
    corda_pts(b, [mt @ Vector((2.6, 0.2, 8.9)), mt @ Vector((2.6, 0.2, 10.2))], 0.05)
    # escrivaninha com o diário aberto, pena, luneta; casacas vermelhas nos ganchos; mosquetes no cavalete
    ed = mt @ T((-5.2, 2.6, 0.1))
    for k in range(2):
        tabua(b, (-1.9, -0.5 + k * 1.0, 3.2), (1.9, -0.5 + k * 1.0, 3.2), 0.96, 0.22, MAD, m=ed, pregos=True)
    for sx in (-1.6, 1.6):
        for sy in (-0.7, 0.7):
            barra(b, (sx, sy, 0), (sx, sy, 3.1), 0.25, 0.25, MAD_ESC, up=Vector((1, 0, 0)), m=ed, perfil=QUAD)
    for s in (-1, 1):  # páginas curvas do diário
        superficie(b, lambda u, v: Vector((-0.2 + s * u * 0.9, -0.62 + v * 1.2, 3.42 + 0.14 * math.sin(u * 2.6))), 4, 1, PAPEL, esp=0.05, m=ed)
        for j in range(5):
            cubo(b, (-0.2 + s * 0.5, 0.36 - j * 0.18, 3.6), (0.62, 0.03, 0.02), (0.2, 0.17, 0.16), ed)
    cubo(b, (-0.2, -0.02, 3.35), (2.0, 1.34, 0.08), (0.40, 0.18, 0.13), ed)
    torno(b, [(0.2, 0), (0.22, 0.26), (0.08, 0.3)], 7, (0.12, 0.13, 0.2), ed @ T((1.3, 0.4, 3.3)))
    varrer(b, [(1.3, 0.4, 3.55), (1.45, 0.5, 4.2), (1.7, 0.6, 4.7)], [(0.04, 0.04), (0.24, 0.05), (0.03, 0.03)], (0.94, 0.93, 0.90), m=ed)
    torno(b, [(0.14, 0), (0.17, 0.05), (0.17, 1.0), (0.22, 1.05), (0.22, 1.9), (0.26, 1.95)], 8, LATAO, ed @ T((0.9, -0.5, 3.5)) @ R(80, "Z") @ R(90, "Y"))
    for k in range(3):
        g_ = mt @ parede((2.6 + k * 1.7, WT / 2 + 0.05, 7.6), (0, -1, 0))
        barra(b, (0, 0, 0), (0, 0.1, 0.5), 0.12, 0.12, FERRO, m=g_, up=Vector((0, 1, 0)))
        if k == 1:
            continue  # um gancho vazio: alguém foi embora de casaca
        superficie(b, lambda u, v: Vector(((u - 0.5) * (1.0 + 0.7 * v), -v * 3.6, 0.35 + 0.22 * math.sin(u * 9))), 6, 4, lambda u, v: LATAO if abs(u - 0.5) < 0.09 and int(v * 9) % 2 else VERMELHO, esp=0.12, m=g_)
        for s in (-1, 1):
            varrer(b, [(s * 0.45, -0.15, 0.35), (s * 0.95, -1.2, 0.35), (s * 1.0, -2.3, 0.35)], [(0.5, 0.4), (0.46, 0.36), (0.42, 0.34)], VERMELHO, up=Vector((0, 0, 1)), perfil=redondo(6), m=g_)
            cubo(b, (s * 1.0, -2.25, 0.35), (0.5, 0.3, 0.45), OSSO, g_)
    for k in range(4):
        mq = mt @ T((LT / 2 - 0.9, -2.4 + k * 0.75, 0.1)) @ R(9, "Y")
        varrer(b, [(0, 0, 0), (0, 0, 1.3), (0, 0, 1.9), (0, 0, 4.6)], [(0.2, 0.75), (0.2, 0.5), (0.22, 0.28), (0.2, 0.24)], MAD, up=Vector((1, 0, 0)), m=mq)
        cilindro(b, (0.14, 0, 1.7), (0.14, 0, 6.0), 0.09, 0.08, FERRO, 6, mq)
    for z in (1.0, 4.0):
        barra(b, (LT / 2 - 0.2, -3.0, z), (LT / 2 - 0.2, 0.5, z), 0.25, 0.4, MAD_ESC, m=mt)
    # beliche com manta e botas
    be = mt @ T((-LT / 2 + 1.4, -1.4, 0.1))
    for z in (1.4, 4.6):
        for s in (-1, 1):
            barra(b, (s * 1.1, -2.9, z), (s * 1.1, 2.9, z), 0.25, 0.45, MAD, m=be)
        superficie(b, lambda u, v: Vector(((u - 0.5) * 2.1, -2.8 + v * 5.6, z + 0.25 + 0.1 * math.sin(v * 14))), 3, 7, lambda u, v: tom(PANO_AZUL if z < 2 else tom(PANO, 0.75), 0.85 + 0.25 * (int(v * 7) % 2)), esp=0.4, m=be)
        varrer(b, [(-0.8, 2.3, z + 0.6), (0, 2.3, z + 0.72), (0.8, 2.3, z + 0.6)], [(0.7, 0.4), (0.95, 0.6), (0.7, 0.4)], PANO, perfil=redondo(7), m=be)
    for sx in (-1.1, 1.1):
        for sy in (-2.9, 2.9):
            barra(b, (sx, sy, 0), (sx, sy, 6.2), 0.3, 0.3, MAD_ESC, up=Vector((1, 0, 0)), m=be)
    # ============================================================ mastro, guindaste, sino, braseiro, escada
    b = p["Aderecos"]
    fm = Vector((3.0, 17.5, ZP))
    for k in range(3):
        torno(b, [(2.4 - k * 0.6, 0), (2.4 - k * 0.6, 0.7)], 8, tom(GRES, rng.uniform(0.85, 1.05)), T(fm + Z * 0.7 * k))
    cilindro(b, fm + Z * 2, fm + Z * 32, 0.55, 0.3, OSSO, 9)
    bola(b, fm + Z * 32.3, 0.6, LATAO)
    polia(b, fm + Vector((0.6, 0, 30.6)), esc=0.8)
    corda(b, fm + Vector((0.8, 0, 30.4)), fm + Vector((0.8, 0, 4.4)), queda=0, r=0.06, n=8)
    barra(b, fm + Vector((0.2, 0, 4.4)), fm + Vector((1.0, 0, 4.4)), 0.2, 0.2, MAD)
    nu, nv = 18, 11
    ras = {(i, j) for i in range(nu) for j in range(nv) if i >= nu - 2 - int(3.5 + 3.2 * math.sin(j * 1.9) + 1.6 * math.sin(j * 4.1))} | {(6, 7), (7, 7), (7, 8), (10, 3), (11, 3), (9, 9), (9, 10), (4, 10)}
    superficie(b, lambda u, v: fm + Vector((-0.5 - u * 15, 1.5 * math.sin(u * 6 + v) * u + 0.3 * math.sin(v * 9), 30.4 - v * 8.6 - 1.6 * u * u)), nu, nv,
               lambda u, v: OSSO if ((abs(u - 0.3) < 0.035 and 0.2 < v < 0.8) or (abs(v - 0.5) < 0.06 and 0.14 < u < 0.46) or (math.hypot((u - 0.3) * 1.7, v - 0.5) < 0.12)) else (VERMELHO if v < 0.5 else tom(VERMELHO, 0.78)), esp=0.12, furo=lambda i, j: (i, j) in ras)
    # guindaste de içar munição da praia, com rede de balas pendurada sobre a escada
    gu = p["Guindaste"]
    gb = Vector((-27.5, 3.0, ZP))
    for g in range(4):
        r_ = T(gb) @ R(45 + g * 90, "Z")
        barra(gu, (0, 0, 0.3), (4.2, 0, 0.3), 0.8, 0.7, MAD_ESC, m=r_)
        barra(gu, (3.6, 0, 0.5), (0.4, 0, 6.4), 0.5, 0.6, MAD, m=r_)
    varrer(gu, [gb, gb + Z * 15], [(1.4, 1.4), (1.1, 1.1)], MAD, up=Vector((1, 0, 0)), perfil=redondo(8))
    for z in (6.5, 14.6):
        torno(gu, [(0.72, -0.4), (0.95, -0.4), (0.95, 0.4), (0.72, 0.4)], 10, FERRO, T(gb + Z * z))
    ld = Vector((-0.86, 0.5, 0)).normalized()
    pj = gb + ld * 14.5 + Z * 17.5
    varrer(gu, [gb + Z * 7 + ld * 0.6, gb.lerp(pj, 0.55) + Z * 4.6, pj], [(1.0, 1.1), (0.95, 1.0), (0.6, 0.7)], MAD)
    corda(gu, gb + Z * 15.2, pj, queda=0.4, r=0.13)
    polia(gu, pj - Z * 0.7, esc=1.5, giro=math.degrees(math.atan2(ld.y, ld.x)))
    polia(gu, gb + Z * 14.4 + ld * 1.1, esc=1.2)
    gan = pj - Z * 13.5
    corda(gu, pj - Z * 0.8, gan + Z * 2.4, queda=0, r=0.12, n=8)
    varrer(gu, [gan + Z * 2.6, gan + Z * 1.6, gan + Vector((0.5, 0, 1.1)), gan + Vector((0.2, 0, 0.6)), gan + Vector((-0.4, 0, 0.9))], (0.28, 0.28), FERRO, up=Vector((0, 1, 0)), perfil=redondo(6))
    for k in range(17):
        a, r_ = k * 2.4, 1.1 * math.sqrt((k % 9) / 9)
        bala(gu, gan + Vector((math.cos(a) * r_, math.sin(a) * r_, -2.6 + 0.62 * (k // 6))), 0.42)
    for k in range(10):  # rede da carga
        a = k / 10 * math.tau
        d = Vector((math.cos(a), math.sin(a), 0))
        corda_pts(gu, [gan + Z * 0.7, gan + d * 1.2 - Z * 0.7, gan + d * 1.75 - Z * 2.2, gan + d * 1.0 - Z * 3.3, gan - Z * 3.5], 0.06)
    for z, r_ in ((-1.2, 1.45), (-2.2, 1.76), (-3.0, 1.35)):
        aro(gu, r_, 0.06, CORDA, T(gan + Z * z), n1=10, n2=3)
    sr = T(gb + Vector((1.6, -0.4, 3.2))) @ R(60, "Z")  # sarilho com manivela
    cilindro(gu, (0, -1.4, 0), (0, 1.4, 0), 0.55, 0.55, MAD_CL, 9, sr)
    amarra(gu, (0, 0, 0), Vector((0, 1, 0)), 0.56, 6, m=sr)
    for s in (-1, 1):
        varrer(gu, [(0, s * 1.4, 0), (0, s * 1.8, 0), (0.9, s * 1.8, 0), (0.9, s * 2.6, 0)], (0.18, 0.18), FERRO, up=Vector((0.1, 0, 1)), m=sr)
    # escadaria de pedra até a praia
    es = p["Escada"]
    n = 15
    e0, e1 = Vector((-31.5, 12.0, ZP)), Vector((-52, 17.5, chao(-52, 17.5) + 0.3))
    d = (e1 - e0)
    dh = Vector((d.x, d.y, 0)).normalized()
    ld_ = Vector((-dh.y, dh.x, 0))
    ge = math.degrees(math.atan2(ld_.y, ld_.x))
    for k in range(n + 1):
        c = e0.lerp(e1, k / n)
        for j in (-1, 0, 1):
            q = c + ld_ * j * 1.95
            pedra_t(es, (q.x, q.y, c.z - 0.6 + rng.uniform(-0.04, 0.04)), (1.9, 1.75, 1.2), ge, tom(GRES, 0.98))
        for s in (-1, 1):
            q = c + ld_ * s * 3.6
            pedra_t(es, (q.x, q.y, c.z - 0.2), (1.3, 1.7, 2.4), ge, tom(GRES, 0.84))
    for s in (-1, 1):
        ps = [e0.lerp(e1, f) + ld_ * s * 3.6 + Z * 1.0 for f in (0, 0.33, 0.66, 1.0)]
        for q in ps:
            varrer(es, [q, q + Z * 3.0], (0.42, 0.42), MAD_V, up=Vector((1, 0, 0)))
            bola(es, q + Z * 3.2, 0.3, MAD_ESC, lados=6)
        for a_, c_ in zip(ps, ps[1:]):
            corda(es, a_ + Z * 2.7, c_ + Z * 2.7, queda=0.8, r=0.1)
    for s in (-1, 1):  # pilares do portão com lampião
        q = e0 + ld_ * s * 4.0 + Vector((1.6, 0, 0))
        for f in range(5):
            pedra_t(es, (q.x, q.y, ZP + 0.8 + f * 1.4), (2.0, 2.0, 1.34), ge, GRES)
        pedra_t(es, (q.x, q.y, ZP + 7.4), (2.5, 2.5, 0.5), ge, tom(GRES, 1.15))
        lampiao(es, brilho, (q.x, q.y, ZP + 7.65), luzes=luzes, esc=1.2)
        luzes[-1] = Vector((q.x + 2.2, q.y, ZP + 8.6))
    # sino de alarme, braseiro apagado, barris, caixas
    sm = T((14.5, 0.5, ZP)) @ R(90, "Z")
    for s in (-1, 1):
        varrer(b, [(0, s * 1.8, 0), (0, s * 1.5, 7.0)], (0.55, 0.55), MAD_ESC, up=Vector((1, 0, 0)), m=sm)
        barra(b, (-1.4, s * 1.8, 0.2), (1.4, s * 1.8, 0.2), 0.5, 0.4, MAD_ESC, m=sm)
        barra(b, (1.2, s * 1.8, 0.4), (0, s * 1.7, 3.0), 0.35, 0.35, MAD_ESC, m=sm)
    barra(b, (0, -2.3, 7.0), (0, 2.3, 7.0), 0.6, 0.7, MAD_ESC, m=sm)
    torno(b, [(0.1, 1.5), (0.6, 1.4), (0.8, 0.7), (1.0, 0.1), (1.35, -0.4), (1.25, -0.4), (0.8, 0.2)], 14, LATAO, sm @ T((0, 0, 5.2)))
    bola(b, (0, 0, 4.7), 0.25, FERRO, sm, lados=6)
    corda_pts(b, [sm @ Vector((0, 0, 4.6)), sm @ Vector((0.1, 0.2, 3.4)), sm @ Vector((0, 0.1, 2.4))], 0.07)
    br = Vector((4.0, 6.5, ZP))
    for k in range(4):
        a = k / 4 * math.tau + 0.4
        varrer(b, [br + Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, 0)), br + Vector((math.cos(a) * 0.7, math.sin(a) * 0.7, 1.4)), br + Vector((math.cos(a) * 1.2, math.sin(a) * 1.2, 3.0))], (0.2, 0.2), FERRO, up=Vector((0.1, 0.1, 1)))
    torno(b, [(0.5, 0), (1.3, 0.6), (1.5, 1.3), (1.38, 1.3), (1.1, 0.7)], 12, FERRO, T(br + Z * 2.4))
    torno(b, [(1.25, 1.0), (0.6, 1.25), (0.01, 1.35)], 9, FULIGEM, T(br + Z * 2.4))
    for x, y, e, ch in ((8.6, -13.2, 0.9, (0.30, 0.44, 0.50)), (10.8, -14.4, 0.8, None), (19.4, -10.6, 0.8, None)):
        barril(b, T((x, y, ZP)), cor=rng.choice([MAD_CL, MAD_V]), esc=e, cheio=ch)
    caixote(b, T((6.4, -16.4, ZP + 1.2)) @ R(14, "Z"), 2.4, texto="BALAS")
    caixote(b, T((6.0, -16.2, ZP + 3.5)) @ R(-12, "Z"), 2.1, texto="PAVIO")
    rolo(b, (17.2, -6.2, ZP + 0.1), 1.0, 4)
    balas(b, (3.4, -5.6, ZP), 5)
    # chapéu tricorne e luneta esquecidos na muralha
    q, t_, n_ = em_arco(0.27)
    torno(b, [(1.0, 0), (1.05, 0.08), (0.5, 0.1), (0.46, 0.6), (0.02, 0.72)], 9, (0.16, 0.15, 0.17), T((q.x, q.y, ZP + FI * 5 + 0.5)) @ R(10, "X"))
    # ============================================================ praia: o barco do cobrador afundado, bote, mato, palmeiras
    b = p["BarcoAfundado"]
    nb = Nau(30, 9.5, 6.0, th=1.6, sobe_proa=0.35, popa=0.7)
    MB = T((55, -52, -3.2)) @ R(36, "Z") @ R(24, "X") @ R(9, "Y")
    K = 7
    for s in (-1, 1):
        for k in range(K):
            dth = 1.55 / K
            a = 0.05 + (k + 0.5) * dth
            trechos = [(0.0, 0.985)]
            if s < 0 and k in (3, 4, 5):  # o furo da bala
                trechos = [(0.0, 0.46 + rng.uniform(-0.03, 0.02)), (0.58 + rng.uniform(-0.02, 0.03), 0.985)]
            for t0, t1 in trechos:
                tt = [t0 + (t1 - t0) * i / 10 for i in range(11)]
                pts = [nb.pt(t, s * a) + nb.normal(t, s * a) * 0.15 for t in tt]
                larg = [max(0.1, (nb.pt(t, s * (a + dth / 2)) - nb.pt(t, s * (a - dth / 2))).length * 1.02) for t in tt]
                c = (0.15, 0.14, 0.16) if k != K - 1 else (0.72, 0.58, 0.26)
                varrer(b, pts, [(w, 0.3) for w in larg], lambda i, kk, q, c=c: mix(ALGA, tom(c, 1.2), suave(-0.5, 1.5, (MB @ q).z)), up=[nb.normal(t, s * a) for t in tt], m=MB, perfil=QUAD)
                if len(trechos) > 1:
                    e = -1 if t0 == 0 else 0
                    lascas(b, pts[e], pts[e] - pts[-2 if e else 1], larg[e], 0.3, MAD_CL, up=nb.normal(tt[e], s * a), m=MB, comp=1.4, nz=1)
    for i in range(9):
        t = 0.08 + i * 0.1
        aa = [1.5 * (j / 4 - 1) for j in range(9)]
        varrer(b, [nb.pt(t, a) - nb.normal(t, a) * 0.25 for a in aa], (0.4, 0.4), MAD_ESC, up=[-nb.normal(t, a) for a in aa], m=MB, perfil=QUAD)
    for t in (0.2, 0.42, 0.66):
        w = nb.meia(t, 4.2)
        tabua(b, ((t - 0.5) * 30, -w, 4.2), ((t - 0.5) * 30, w, 4.2), 1.6, 0.3, MAD_ESC, m=MB)
    cilindro(b, (1.0, 0, 0.5), (2.2, 0.4, 13), 0.42, 0.34, MAD_ESC, 8, MB)
    lascas(b, (2.2, 0.4, 13), (0.1, 0, 1), 0.7, 0.7, MAD_CL, up=Vector((1, 0, 0)), m=MB, comp=2)
    superficie(b, lambda u, v: Vector((1.9 + 0.3 * u - u * 5.5, 0.4 + 0.7 * math.sin(u * 5 + v), 12.2 - v * 7.4 * (1 - 0.5 * u) - u * 2.4)), 9, 8, lambda u, v: (0.72, 0.58, 0.26) if math.hypot((u - 0.35) * 1.3, v - 0.4) < 0.17 else (0.17, 0.16, 0.18), esp=0.08, m=MB, furo=rasgado(9, 8, 4, 0.5))
    bote(p["Bote"], T(no_chao(-72, 6, 0.0)) @ R(188, "Z") @ R(8, "X"), None, None, comp=16, larg=5.6, faixa=VERMELHO)
    b = p["Mato"]
    for k in range(90):
        a, r_ = rng.uniform(0, math.tau), rng.uniform(0.97, 1.28)
        x, y = math.cos(a) * RX * r_, math.sin(a) * RY * r_
        if x > 8 or math.hypot(x + 40, y - 14) < 7 or chao(x, y) < 4:
            continue
        capim(b, no_chao(x, y, -0.1), rng.uniform(1.3, 2.8), 7)
    for x, y, h_, inc, g in ((-80, 20, 24, 7, 2.6), (-84, 10, 19, 6, 3.4), (-56, 34, 26, 8, 2.2), (-66, 30, 20, 5, 3.6)):
        palmeira(b, no_chao(x, y, -0.4), h_, inc, g)
    for k in range(26):
        y = rng.uniform(-34, 40)
        x = -52.0
        while chao(x, y) > MAR + 0.7 and x > -108:
            x -= 1
        q = no_chao(x + rng.uniform(0, 3), y, 0.06)
        t_ = rng.random()
        if t_ < 0.45:
            alga(b, q, Vector((0.1, 1, 0)), rng.uniform(1.6, 3.4), 0.6, cai=0)
        elif t_ < 0.8:
            concha(b, q + Z * 0.1, rng.uniform(0.3, 0.5), rng.uniform(0, 360))
        else:
            estrela(b, q, rng.uniform(0.5, 0.8), giro=rng.uniform(0, 6))
    caranguejo(b, no_chao(-64, 14), 80, 1.2)
    q, t_, n_ = em_arco(-0.75)
    gaivota(b, Vector((q.x, q.y, ZP + FI * 5 + 0.5)), 30)
    gaivota(b, vg + Vector((-3.4, 1.6, 4.6)), 200)
    for q, g in ((Vector((30, 20, 34)), 40), (Vector((48, -14, 26)), 150), (Vector((-40, -10, 36)), 10)):
        gaivota(b, q, g, voando=True)
    mar(p, MAR)
    return dict(titulo="Bateria do Leste", historia=HIST,
                medidas="forte de 68 x 54 studs a 13 de altura; 5 canhões; paiol de 17 x 12,5; mastro de 32",
                porta="escadaria de 6 de largura; rombo nos fundos do paiol de 5 x 7,8 (a porta da frente está trancada)",
                interior="paiol: barris em berço, as marcas dos dois que levaram e o rastro de pólvora; telheiro com carteado, diário e placar",
                cam=dict(frente=((-80, -66, 47), (-3, 0, 13)), tras=((88, 66, 46), (0, 2, 12)), detalhe=((14.5, 19.5, 25.5), (24.2, 8.6, 14.0)),
                         virado=(tuple(vg + Vector((-13, -8, 8.5))), tuple(vg + Vector((0.6, 0.6, 2.6)))),
                         telheiro=(tuple(mt @ Vector((-4.4, -14.5, 7.4))), tuple(mt @ Vector((-0.6, 2, 4.5)))),
                         dentro=(tuple(mp @ Vector((PL / 2 + 0.4, 0.8, 5.6))), tuple(mp @ Vector((-2.0, 0.2, 3.2))))),
                lentes=dict(frente=30, tras=30, detalhe=26, dentro=16, telheiro=26, virado=30),
                nomes_vistas=dict(detalhe="o canhão que estourou", virado="o canhão virado para a ilha", telheiro="o telheiro dos artilheiros", dentro="o paiol, pelo rombo dos fundos"),
                corte=None, chao=None, boneco=(6, 0, ZP + 0.1))
