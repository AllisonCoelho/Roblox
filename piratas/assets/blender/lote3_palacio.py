"""Marco do lote 3: o Palácio Caído. Caiu inteiro, de lado; o mordomo continua servindo o jantar na parede que virou chão."""
from lote3_base import *

HIST = ("Na noite da Grande Quebra havia um baile no palácio. Ele caiu do mar de cima inteiro, de lado, com a orquestra tocando, "
        "e ficou deitado na água rasa. O mordomo sobreviveu e ninguém o avisou de que acabou. Pregou o tapete na parede que virou "
        "chão, desvirou a mesa e, toda noite, às oito, serve o jantar para um rei que está atrasado há vinte e cinco anos. O trono "
        "ainda está no piso de mármore, que agora é uma parede. Um retrato só, dos doze, foi pendurado no sentido certo: o dele.")
MAR = 0.0
CREME = (0.80, 0.74, 0.62)
CREME_CL = (0.88, 0.83, 0.72)
TELHA = COBRE_V
OCRE = (0.72, 0.52, 0.30)
VINHO = (0.52, 0.16, 0.20)
W, D, H = 46.0, 36.0, 62.0      # largura, fundo e altura do palácio em pé
ESP = 2.2
SOBE = 0.6                       # parte da parede que ficou acima do chão da ilha
INC = -2.5
# matriz do palácio: (direita, para dentro, para cima) do prédio em pé -> (para cima, para o fundo, para o oeste) do mundo
CAIDO = T((30, -D / 2, W / 2 + 1.0)) @ R(INC, "Y") @ Matrix(((0, 0, -1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
V = Vector


def w(x, y, z):
    """Ponto do prédio em pé (x: direita, y: para dentro da fachada, z: altura) no mundo."""
    return CAIDO @ V((x, y, z))


def chao(x, y):
    """Banco raso: seco na frente da janela e na cúpula, água atrás e na base."""
    z = -4.2 + 0.8 * ruido(x * 0.04, y * 0.04)
    d = math.hypot((x + 22) / 46, (y + 24) / 26) + 0.10 * ruido(x * 0.06, y * 0.06)
    z = max(z, 1.5 - 5.5 * suave(0.55, 1.25, d) + 0.35 * ruido(x * 0.13, y * 0.13))
    e = math.hypot((x - 34) / 24, y / 30)
    return max(z, 0.4 - 4 * suave(0.6, 1.2, e))


def no_chao(x, y, dz=0.0):
    return V((x, y, chao(x, y) + dz))


# janelas da fachada: (centro x, z de baixo, meia largura, altura reta) em arco; as da esquerda (x negativo) ficaram junto ao chão
JAN = [(-15.4, 20.5, 3.7, 9.5), (15.4, 20.5, 3.7, 9.5)]
JAN_C = [(-7.6, 20.5, 2.4, 10.5), (0, 20.5, 2.4, 10.5), (7.6, 20.5, 2.4, 10.5)]
JAN_T = [(-16, 4.5, 2.2, 5.0), (-9.4, 4.5, 1.6, 5.0), (9.4, 4.5, 1.6, 5.0), (16, 4.5, 2.2, 5.0)]
JAN_A = [(x, 46.0, 1.8, 3.6) for x in (-16, 16)]


def parede_predio(b, eixo, larg, fora_, vaos, cor=CREME, fiada=2.0, comp=(3.6, 5.2), z1=H, mm=None):
    """Uma parede do prédio em pé: `mm` leva (s, 0, z) para o lugar dela."""
    n = int(round(z1 / fiada))
    for f in range(n):
        z = (f + 0.5) * fiada
        livres = [(-larg / 2, larg / 2)]
        for c, m_, a, h in vaos:
            if a - 0.05 <= z <= a + h:
                q = m_
            elif a + h < z < a + h + m_:
                q = math.sqrt(m_ ** 2 - (z - a - h) ** 2)
            else:
                continue
            novo = []
            for s0, s1 in livres:
                if c + q <= s0 or c - q >= s1:
                    novo.append((s0, s1))
                    continue
                if c - q - s0 > 0.3:
                    novo.append((s0, c - q))
                if s1 - c - q > 0.3:
                    novo.append((c + q, s1))
            livres = novo
        base = z < 14
        for s0, s1 in livres:
            s, pri = s0, f % 2
            while s < s1 - 0.05:
                l = rng.uniform(*comp) * (0.55 if pri else 1)
                pri = 0
                if s1 - s - l < comp[0] * 0.45:
                    l = s1 - s
                c = V((s + l / 2, 0, z))
                s += l
                if s > s1 - 0.06:
                    cubo(b, ((s0 + s1) / 2, 0, z), (s1 - s0 - 0.3, ESP * 0.7, fiada + 0.1), tom(cor, 0.5), mm)
                p_ = mm @ c
                cc = tom(CALCARIO, 1.0) if base else cor
                pedra_t(b, c, (l - (0.16 if base else 0.07), ESP + (0.35 if base else 0), fiada - (0.16 if base else 0.05)), 0, velho(cc, p_, MAR, 0.3), mm, jit=0.05, var=0.09)


def janela(b, brilho, m, x, z, mw, h, larg=0.8, vidro="caco", balcao=False, folha=True):
    """Moldura em arco com caixilho; m = matriz da fachada (X direita, Y para dentro, Z para cima)."""
    cc = CREME_CL
    for s in (-1, 1):
        n = 4
        for k in range(n):
            pedra_t(b, (x + s * (mw + larg / 2 - 0.1), -0.7, z + h * (k + 0.5) / n), (larg, ESP + 0.7, h / n - 0.05), 0, cc, m, jit=0.03)
    aduelas(b, m @ T((x, -0.7, z + h)), mw - 0.05, mw + larg, ESP + 0.7, 9, cor=cc, chave=1.16)
    pedra_t(b, (x, -0.9, z - 0.4), (mw * 2 + 2.6, ESP + 1.4, 0.8), 0, cc, m, jit=0.03)
    for s in (-1, 1):
        pedra_t(b, (x + s * mw, -1.5, z - 1.4), (0.8, 1.2, 1.5), 0, tom(cc, 0.9), m, jit=0.03)
    if vidro:
        cx = (0.34, 0.24, 0.17)
        for k in range(-1, 2):
            topo = h + math.sqrt(max(0, mw ** 2 - (k * mw / 2) ** 2)) - 0.1
            if vidro == "caco" and k == 0 and rng.random() < 0.4:
                continue
            barra(b, (x + k * mw / 2, 0.1, z), (x + k * mw / 2, 0.1, z + topo), 0.22, 0.22, cx, up=Y_, m=m, perfil=QUAD)
        for zz in (z + h * 0.33, z + h * 0.66, z + h):
            barra(b, (x - mw, 0.1, zz), (x + mw, 0.1, zz), 0.22, 0.22, cx, m=m, perfil=QUAD)
        for i in range(4):
            for j in range(3):
                t = rng.random()
                q = V((x - mw + (i + 0.5) * mw / 2, 0.12, z + (j + 0.5) * h / 3))
                if vidro == "aceso":
                    cubo(brilho, q, (mw / 2 - 0.24, 0.08, h / 3 - 0.24), VIDRO_ACESO, m)
                elif t < 0.45:  # caco preso no canto do caixilho
                    a, c = mw / 4 - 0.1, h / 6 - 0.1
                    sx, sz = rng.choice((-1, 1)), rng.choice((-1, 1))
                    adicionar(b, [q + V((sx * a, 0, sz * c)), q + V((-sx * a * rng.uniform(0, 0.9), 0, sz * c)), q + V((sx * a, 0, -sz * c * rng.uniform(0.1, 0.9)))], [(0, 1, 2), (2, 1, 0)], (0.56, 0.68, 0.70), m, fora=False)
    if balcao:
        pedra_t(b, (x, -2.7, z - 0.9), (mw * 2 + 3.4, 3.8, 0.8), 0, cc, m, jit=0.03)
        for k in range(7):
            xx = x - mw - 1.2 + k * (mw * 2 + 2.4) / 6
            if rng.random() < 0.15:
                continue
            torno(b, [(0.34, 0), (0.2, 0.25), (0.42, 0.9), (0.18, 1.6), (0.32, 2.0)], 7, tom(cc, rng.uniform(0.9, 1.04)), m @ T((xx, -4.2, z - 0.5)))
        barra(b, (x - mw - 1.6, -4.2, z + 1.7), (x + mw + 1.6, -4.2, z + 1.7), 0.8, 0.45, cc, m=m)


def pano_caido(b, a, c, comp, cor, m=None, ond=0.4, furos=2, barra_=None, n=9):
    """Cortina ou estandarte preso de a até c (mundo) e caindo na vertical do mundo."""
    a, c = V(a), V(c)
    d = (c - a)
    nn = V((-d.y, d.x, 0))
    nn = nn.normalized() if nn.length > 1e-3 else V((0, 1, 0))
    fase = rng.uniform(0, 6)
    superficie(b, lambda u, v: a + d * u - Z * comp * v + nn * ond * (0.3 + v) * math.sin(u * 9 + fase + v * 2), 7, n,
               lambda u, v: (barra_ if barra_ and (v > 0.88) else tom(cor, 0.9 + 0.16 * math.sin(u * 9 + fase))), esp=0.1, furo=rasgado(7, n, furos, 0.3), m=m)


def palacio(p, brilho, luzes):
    # ============================================================ chão
    def cor(x, y, z, inc):
        c = tom(AREIA, 0.95 + 0.12 * ruido(x * 0.1, y * 0.1))
        c = mix(c, AREIA_MOLHADA, suave(1.0, 0.1, z))
        return mix(c, (0.34, 0.47, 0.44), suave(-0.6, -3.6, z))
    terreno(p["Areia"], chao, cor, -104, 86, -84, 76, 74, 62)
    # ============================================================ fachada (olha para o sul)
    m = CAIDO
    fa = p["Fachada"]
    porta = (0.0, 4.0, -0.1, 9.0)
    parede_predio(fa, 0, W, True, [porta] + [(x, mw, z, h) for x, z, mw, h in JAN + JAN_C + JAN_T + JAN_A], mm=m @ T((0, ESP / 2, 0)))
    b = p["Molduras"]
    for x, z, mw, h in JAN:
        janela(b, brilho, m, x, z, mw, h, 1.0, vidro=None if x < 0 else "caco", balcao=x > 0)
    for x, z, mw, h in JAN_C:
        janela(b, brilho, m, x, z, mw, h, 0.7, vidro="aceso" if x == 0 else "caco")
    for x, z, mw, h in JAN_T:
        janela(b, brilho, m, x, z, mw, h, 0.7)
    for x, z, mw, h in JAN_A:
        janela(b, brilho, m, x, z, mw, h, 0.6)
    # frisos e cornijas de fora a fora
    for z, s, h in ((14.6, 0.9, 1.2), (41.4, 0.8, 1.0), (43.0, 1.5, 1.0), (57.0, 0.9, 0.8), (58.4, 1.8, 1.2)):
        n = 9
        for k in range(n):
            L = (W + s * 2) / n
            c = V((-W / 2 - s + L * (k + 0.5), -s / 2 + 0.3, z))
            pedra_t(b, c, (L - 0.05, s + 1.0, h), 0, velho(CREME_CL, m @ c, MAR, 0.25), m, jit=0.03)
    for k in range(30):  # dentículos
        x = -W / 2 + 0.8 + k * (W - 1.6) / 29
        cubo(b, (x, -0.7, 57.0 - 0.9), (0.8, 1.0, 0.8), tom(CREME_CL, rng.uniform(0.85, 1.0)), m)
    # pórtico: 4 colunas gigantes, arquitrave, frontão com o sol e as ondas
    po = p["Portico"]
    for x in (-12.0, -4.0, 4.0, 12.0):
        mc = m @ T((x * 0.98, -3.6, 15.2))
        if x == 4.0:  # esta partiu: metade ficou, o resto está na areia
            coluna(po, mc, 11.5, 1.55, CREME_CL, quebra=2.4, mare=MAR)
            continue
        coluna(po, mc, 25.6, 1.55, CREME_CL, mare=MAR)
    for x0, x1 in ((-14.5, -5.0), (-5.0, 5.0), (5.0, 14.5)):
        for z, h, e in ((41.7, 1.8, 4.6), (43.4, 1.2, 5.4)):
            c = V(((x0 + x1) / 2, -3.2, z))
            pedra_t(po, c, (x1 - x0 - 0.08, e, h), 0, velho(CREME_CL, m @ c, MAR, 0.3), m, jit=0.04)
    fx, fz, fh = 14.8, 44.2, 9.0
    adicionar(po, [(-fx + 1, -5.0, fz), (fx - 1, -5.0, fz), (0, -5.0, fz + fh - 0.8), (-fx + 1, -1.0, fz), (fx - 1, -1.0, fz), (0, -1.0, fz + fh - 0.8)],
              [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], tom(CREME, 0.95), m)
    for s in (-1, 1):
        for k in range(5):
            f0, f1 = k / 5, (k + 0.985) / 5
            p0, p1 = V((s * fx, -3.4, fz + 0.2)), V((0, -3.4, fz + fh + 0.3))
            varrer(po, [p0.lerp(p1, f0), p0.lerp(p1, f1)], (5.6, 1.2), velho(CREME_CL, m @ p0.lerp(p1, f0), MAR, 0.3), up=Z, m=m, perfil=QUINA)
    ms = m @ parede((0, -5.05, fz + 3.4), (0, -1, 0))
    torno(po, [(2.0, 0), (2.1, 0.3), (1.7, 0.6), (0.01, 0.9)], 14, OURO, ms)
    for k in range(12):
        a = k / 12 * math.tau
        d = V((math.cos(a), math.sin(a), 0))
        varrer(po, [d * 2.3 + Z * 0.2, d * (3.6 if k % 2 else 3.0) + Z * 0.15], [(0.6, 0.35), (0.08, 0.1)], tom(OURO, 0.9), m=ms)
    for s in (-1, 1):
        for j in range(3):
            pts = [V((s * (3.4 + i * 0.75 + j * 0.3), -2.3 + j * 0.7 + 0.35 * math.sin(i * 1.7), 0.2)) for i in range(8 - j * 2)]
            varrer(po, pts, (0.4, 0.3), tom(CREME_CL, 1.05), up=Z, m=ms, perfil=QUAD)
    # portão: batente, folhas de carvalho abertas pela gravidade
    pm = p["Molduras"]
    for s in (-1, 1):
        for k in range(5):
            pedra_t(pm, (s * 4.7, -0.7, 0.9 + k * 1.8), (1.4, ESP + 1.0, 1.72), 0, CREME_CL, m, jit=0.03)
    aduelas(pm, m @ T((0, -0.7, 9.0)), 4.0, 5.5, ESP + 1.0, 11, cor=CREME_CL, chave=1.2)
    for s, g in ((-1, -96), (1, -38)):  # a de baixo pendurada, a de cima despencada para fora
        mf = m @ T((s * 3.9, -1.2, 0)) @ R(g if s < 0 else -g, "Z") if s < 0 else m @ T((3.9, -1.2, 0)) @ R(180 + 62, "Z")
        for k in range(4):
            x0 = 0.5 + k * 0.96
            tabua(pm, (x0, 0, 0.2), (x0, 0, 9 + 3.6 * math.sqrt(max(0.05, 1 - ((3.9 - x0) / 3.9) ** 2))), 0.92, 0.4, tom((0.34, 0.20, 0.14), rng.uniform(0.9, 1.15)), up=Y_, m=mf)
        for z in (1.6, 5.4, 9.2):
            barra(pm, (0, -0.25, z), (3.8, -0.25, z), 0.6, 0.16, FERRO, m=mf, perfil=QUAD)
            barra(pm, (0, 0.25, z), (3.8, 0.25, z), 0.6, 0.16, FERRO, m=mf, perfil=QUAD)
        aro(pm, 0.6, 0.13, OURO, mf @ T((3.1, -0.6, 5.0)) @ R(90, "X"), n1=10)
    # ============================================================ outras paredes
    lat = p["ParedeCima"]   # x = +W/2: virou o telhado
    parede_predio(lat, 1, D, True, [(-9, 2.6, 20.5, 8.5), (0, 2.6, 20.5, 8.5), (9, 2.6, 20.5, 8.5), (-8, 1.8, 46, 3.6), (8, 1.8, 46, 3.6), (0, 1.8, 4.5, 5)], comp=(4.6, 6.4), mm=m @ T((W / 2 - ESP / 2, D / 2, 0)) @ R(90, "Z"))
    fu = p["Fundos"]
    parede_predio(fu, 2, W, True, [(-14, 2.6, 20.5, 8.5), (0, 2.6, 20.5, 8.5), (14, 2.6, 20.5, 8.5), (-14, 1.8, 46, 3.6), (0, 1.8, 46, 3.6), (14, 1.8, 46, 3.6)], comp=(4.8, 6.6), mm=m @ T((0, D - ESP / 2, 0)) @ R(180, "Z"))
    for mm, vaos in ((m @ T((W / 2, D / 2, 0)) @ R(90, "Z"), [(-9, 20.5, 2.6, 8.5), (0, 20.5, 2.6, 8.5), (9, 20.5, 2.6, 8.5)]), (m @ T((0, D, 0)) @ R(180, "Z"), [(-14, 20.5, 2.6, 8.5), (0, 20.5, 2.6, 8.5), (14, 20.5, 2.6, 8.5)])):
        for x, z, mw, h in vaos:
            janela(lat if mm.translation.z > 20 else fu, brilho, mm, x, z, mw, h, 0.7)
    for mm, L, alvo in ((m @ T((W / 2, D / 2, 0)) @ R(90, "Z"), D, lat), (m @ T((0, D, 0)) @ R(180, "Z"), W, fu)):
        for z, s, h in ((14.6, 0.9, 1.2), (43.0, 1.5, 1.0), (58.4, 1.8, 1.2)):
            for k in range(6):
                l = (L + s * 2) / 6
                c = V((-L / 2 - s + l * (k + 0.5), -s / 2 + 0.3, z))
                pedra_t(alvo, c, (l - 0.05, s + 1.0, h), 0, velho(CREME_CL, mm @ c, MAR, 0.4), mm, jit=0.03)
    ba = p["ParedeBaixo"]   # x = -W/2: a parede que virou chão (por fora quase toda enterrada)
    parede_predio(ba, 3, D, True, [], comp=(6.5, 9), fiada=3.1, mm=m @ T((-W / 2 + ESP / 2, D / 2, 0)) @ R(-90, "Z"))
    # ============================================================ telhado (plano z = H, agora virado para o oeste), balaústres e cúpula
    b = p["Telhado"]
    for i in range(6):
        for j in range(5):
            c = V((-W / 2 + W * (i + 0.5) / 6, D * (j + 0.5) / 5, H + 0.4))
            if math.hypot(c.x, c.y - D / 2) < 9:
                continue
            pedra_t(b, c, (W / 6 - 0.1, D / 5 - 0.1, 1.0), 0, velho(tom(CREME, 0.9), m @ c, MAR, 0.5), m, jit=0.05)
    pedra_t(b, (0, D / 2, H - 0.2), (W - 1, D - 1, 0.6), 0, tom(CREME, 0.7), m)
    for (x0, y0), (x1, y1) in (((-W / 2, 0), (W / 2, 0)), ((W / 2, 0), (W / 2, D)), ((W / 2, D), (-W / 2, D)), ((-W / 2, D), (-W / 2, 0))):
        a_, c_ = V((x0, y0, H + 1.0)), V((x1, y1, H + 1.0))
        n = int((c_ - a_).length / 1.9)
        g = math.degrees(math.atan2(y1 - y0, x1 - x0))
        falta = {rng.randrange(n) for _ in range(5)}
        for k in range(n + 1):
            q = a_.lerp(c_, k / n)
            if k % 6 == 0:
                pedra_t(b, q + Z * 1.6, (1.5, 1.5, 3.4), g, CREME_CL, m, jit=0.04)
            elif k not in falta:
                torno(b, [(0.4, 0), (0.22, 0.3), (0.5, 1.0), (0.2, 1.9), (0.38, 2.4)], 6, tom(CREME_CL, rng.uniform(0.9, 1.02)), m @ T(q))
        for k in range(0, n, 6):
            q0, q1 = a_.lerp(c_, k / n), a_.lerp(c_, min(1, (k + 6) / n))
            if (k // 6) % 4 == 2:
                continue
            varrer(b, [q0 + Z * 2.7, q1 + Z * 2.7], (1.2, 0.6), CREME_CL, up=Z, m=m, perfil=QUINA)
    # cúpula: tambor com janelas, gomos de cobre, lanterna
    b = p["Cupula"]
    mc = m @ T((0, D / 2, H))
    RC = 13.0

    def cc(i, k, q):
        c = velho(CREME, mc @ q, MAR, 0.3)
        return tom(c, 0.92 if k % 4 == 0 else 1.0)
    torno(b, [(RC + 1.4, 0.2), (RC + 1.4, 1.4), (RC + 0.4, 1.8), (RC, 2.2), (RC, 8.6), (RC + 0.6, 9.0), (RC + 1.3, 9.6), (RC + 1.3, 10.4), (RC + 0.2, 10.8)], 32, cc, mc)
    for k in range(12):
        a = k / 12 * math.tau + math.pi / 12
        mj = mc @ R(math.degrees(a), "Z") @ T((RC, 0, 0)) @ R(90, "Z")
        cubo(b, (0, 0.05, 5.0), (2.2, 0.3, 4.2), (0.16, 0.18, 0.18), mj)
        aduelas(b, mj @ T((0, 0, 6.4)), 1.05, 1.6, 0.9, 5, cor=CREME_CL)
        for s in (-1, 1):
            pedra_t(b, (s * 1.35, 0, 4.7), (0.55, 0.9, 3.6), 0, CREME_CL, mj, jit=0.02)
        a2 = k / 12 * math.tau
        mj = mc @ R(math.degrees(a2), "Z") @ T((RC + 0.4, 0, 0))
        torno(b, [(0.75, 2.2), (0.6, 2.8), (0.55, 7.6), (0.8, 8.6)], 8, CREME_CL, mj)
    perf = [(RC * math.cos(t) ** 0.92, 10.8 + 15.5 * math.sin(t)) for t in [i / 11 * math.radians(80) for i in range(12)]]
    NG = 48
    vs, fs, cs = [], [], []
    for i, (r_, z) in enumerate(perf):
        for k in range(NG):
            a = k / NG * math.tau
            rr = r_ * (1.045 if k % 4 == 0 else (1.0 - 0.012 * (k % 4 == 2)))
            vs.append((rr * math.cos(a), rr * math.sin(a), z))
    for i in range(len(perf) - 1):
        for k in range(NG):
            k2 = (k + 1) % NG
            q = V(vs[i * NG + k])
            pw = mc @ q
            if (i in (4, 5, 6) and k in (30, 31, 32, 33)) or (i == 7 and k in (31, 32)):
                continue  # rombo da cúpula
            fs.append((i * NG + k, i * NG + k2, (i + 1) * NG + k2, (i + 1) * NG + k))
            c = mix(TELHA, (0.34, 0.26, 0.20), suave(0.05, 0.5, ruido(pw.x * 0.2, pw.y * 0.2, pw.z * 0.2)) * 0.7)
            c = tom(c, (0.86 if k % 4 in (0, 3) else 1.0) * (0.94 if i % 2 else 1.04))
            if pw.z < MAR + 1.6:
                c = mix(c, ALGA, 0.6)
            cs.append(c)
    adicionar(b, vs, fs, cs, mc, var=0.07, fora=False)
    adicionar(b, [V(v) * 0.965 + Z * 0.25 for v in vs], [tuple(reversed(f)) for f in fs], (0.24, 0.20, 0.17), mc, fora=False)
    for k, i0 in ((29.6, 4), (34.4, 5)):  # ripas quebradas saindo do rombo
        a = k / NG * math.tau
        for j in range(3):
            r_, z = perf[i0 + j]
            d = V((math.cos(a), math.sin(a), 0))
            q = d * r_ * 0.97 + Z * z
            barra(b, q, q + V((-d.y, d.x, 0)) * (2.2 if k < 32 else -2.0) + Z * rng.uniform(-0.6, 0.6), 0.5, 0.35, MAD_ESC, m=mc)
    zt = perf[-1][1]
    torno(b, [(3.0, zt - 0.4), (3.2, zt + 0.4), (2.5, zt + 0.8), (2.4, zt + 1.0)], 12, OURO, mc)
    for k in range(8):
        a = k / 8 * math.tau
        torno(b, [(0.32, zt + 0.8), (0.26, zt + 4.2)], 6, CREME_CL, mc @ T((2.0 * math.cos(a), 2.0 * math.sin(a), 0)))
    torno(b, [(2.7, zt + 4.1), (2.8, zt + 4.6), (2.0, zt + 5.6), (0.8, zt + 6.8), (0.3, zt + 7.6), (0.34, zt + 8.4), (0.02, zt + 11.6)], 12, [CREME_CL, TELHA, TELHA, TELHA, OURO, OURO], mc)
    # ============================================================ base arrancada: alicerce, terra, raízes e canos
    b = p["Alicerce"]
    for k in range(15):
        x, y = rng.uniform(-W / 2 + 3, W / 2 - 3), rng.uniform(3, D - 3)
        r_ = rng.uniform(6.5, 9.5)
        rochedo(b, m @ V((x, y, -1.6 - 2.5 * (1 - (abs(x) / 23) ** 2))), (r_ * 0.8, r_, r_), mix((0.42, 0.32, 0.23), ROCHA, rng.uniform(0, 0.5)), sub=2, mare=MAR, estratos=0, planos=8)
    for k in range(12):
        x, y = -W / 2 + W * (k % 6 + 0.5) / 6, 0.6 + (k // 6) * (D - 1.2)
        pedra_t(b, (x, y, -1.2), (W / 6 - 0.2, 3.0, rng.uniform(2.2, 4.0)), 0, velho(CALCARIO, m @ V((x, y, 0)), MAR), m, jit=0.12)
    for k in range(16):  # raízes penduradas
        q = m @ V((rng.uniform(-19, 22), rng.uniform(2, D - 2), rng.uniform(-8, -5)))
        pts = [q]
        for _ in range(5):
            pts.append(pts[-1] + V((rng.uniform(-0.2, 0.9), rng.uniform(-0.7, 0.7), -rng.uniform(1.0, 2.4))))
        varrer(b, pts, [(0.5 - i * 0.075,) * 2 for i in range(6)], (0.40, 0.30, 0.20), up=X_, perfil=redondo(5))
    for y, x in ((9, 6), (24, -4)):  # canos de chumbo
        q = V((x, y, -6))
        cilindro(b, m @ q, m @ (q + V((0, 0, -6))), 0.7, 0.7, (0.42, 0.45, 0.47), 9)
        torno(b, [(0.95, -0.3), (0.95, 0.3)], 9, FERRUGEM, T(m @ (q + V((0, 0, -2.4)))) @ R(90, "Y"))
    # o jardim da frente veio junto: um naco de gramado, a escadaria e as topiarias, tudo de lado
    j = p["Jardim"]
    for k in range(9):
        x, y = -19 + k * 4.8, rng.uniform(-6.5, -4.0)
        c = V((x, y, -2.6))
        rochedo(j, m @ c, (rng.uniform(3.4, 4.6), rng.uniform(3.2, 4.4), rng.uniform(3.2, 4.2)), mix((0.40, 0.30, 0.21), ROCHA, rng.uniform(0, 0.4)), sub=2, mare=MAR, estratos=0, planos=7)
    for k in range(10):
        for i in range(2):
            x, y = -21.4 + k * 4.75, -2.2 - i * 3.3
            if abs(x) < 6:
                continue
            pedra_t(j, (x, y, -0.2 + rng.uniform(-0.2, 0.2)), (4.7, 3.3 + rng.uniform(-0.4, 0.5), 1.0), 0, (0.40, 0.52, 0.27), m, jit=0.14)
            for _ in range(5):
                q = V((x + rng.uniform(-2, 2), y + rng.uniform(-1.3, 1.3), 0.2))
                folhinha(j, m @ q, m.to_3x3() @ Z, rng.uniform(0.8, 1.5), (0.44, 0.58, 0.28), rng.uniform(0, 360))
    for k in range(3):
        pedra_t(j, (0, -2.6 - k * 1.7, -0.5 - k * 0.7), (10.5, 1.8, 0.8), 0, velho(CREME_CL, m @ V((0, -3, 0)), MAR, 0.3), m, jit=0.04)
    for x, tipo in ((-18.5, 0), (-10.5, 1), (10.5, 1), (18.5, 0)):  # topiarias em vaso: cone e bolas
        mt = m @ T((x, -4.2, 0.3))
        torno(j, [(0.9, 0), (1.3, 0.4), (1.5, 1.6), (1.7, 1.7), (1.7, 2.0), (1.3, 2.0)], 10, lambda i, k_, q: velho(CREME_CL, mt @ q, MAR), mt)
        verde = (0.28, 0.42, 0.22)
        if tipo:
            for z, r_ in ((3.4, 1.7), (5.7, 1.25), (7.3, 0.85)):
                bola(j, (0, 0, z), r_, verde, mt, lados=9, var=0.16)
        else:
            torno(j, [(0.4, 2.0), (1.7, 2.5), (1.5, 4.0), (1.0, 6.2), (0.4, 8.2), (0.02, 9.0)], 10, verde, mt, var=0.16)
        for _ in range(26):
            z = rng.uniform(2.6, 7.4)
            a_ = rng.uniform(0, math.tau)
            d = V((math.cos(a_), math.sin(a_), 0.2))
            folhinha(j, mt @ (d * (1.55 if z < 4.5 else 1.05) + Z * z), mt.to_3x3() @ d, rng.uniform(0.5, 0.9), tom(verde, 1.25), rng.uniform(0, 360))
    # em cima (a parede que virou telhado): o mirante do mordomo, à espera do rei
    mm_ = p["Mirante"]
    MT = m @ Matrix(((0, 0, 1, W / 2), (0, 1, 0, 0), (-1, 0, 0, 38), (0, 0, 0, 1)))   # origem em cima do palácio, x para leste, z para cima
    for k in range(7):
        tabua(mm_, (-4.4, 11 + k * 1.3, 0.75), (4.6, 11 + k * 1.3, 0.75), 1.22, 0.26, tom(MAD_V, rng.uniform(0.85, 1.1)), m=MT, quebra=(0.4, 0.4), pregos=True)
    for x in (-3.6, 3.8):
        barra(mm_, (x, 10.4, 0.45), (x, 19.4, 0.45), 0.5, 0.4, MAD_ESC, m=MT)
    pa = MT @ T((-1.6, 13.4, 0.9))
    cilindro(mm_, (0, 0, 0), (0, 0, 7.6), 0.18, 0.14, MAD_CL, 7, pa)
    for k in range(8):  # guarda-sol listrado
        a0, a1 = k / 8 * math.tau, (k + 1) / 8 * math.tau
        c0, c1 = V((math.cos(a0) * 3.6, math.sin(a0) * 3.6, 6.2)), V((math.cos(a1) * 3.6, math.sin(a1) * 3.6, 6.2))
        adicionar(mm_, [(0, 0, 7.7), c0, c1, c0 - Z * 0.6, c1 - Z * 0.6, (0, 0, 7.55)], [(0, 1, 2), (1, 3, 4, 2), (5, 2, 1), (2, 4, 3, 1)], PANO_VERM if k % 2 else PANO, pa, fora=False)
    cadeira(mm_, MT @ T((0.6, 13.2, 0.9)) @ R(180, "Z"))
    torno(mm_, [(0.9, 2.3), (0.95, 2.45), (0.01, 2.46)], 10, MAD_CL, MT @ T((-1.9, 15.6, 0.9)))
    barra(mm_, (-1.9, 15.6, 0.9), (-1.9, 15.6, 3.2), 0.24, 0.24, MAD_ESC, up=X_, m=MT)
    torno(mm_, [(0.3, 3.35), (0.36, 3.6), (0.28, 3.9), (0.1, 4.0)], 8, CREME_CL, MT @ T((-1.9, 15.6, 0.9)))
    lu = MT @ T((-3.6, 17.4, 0.9))   # luneta no tripé, virada para o mar
    for k in range(3):
        a = k * 2.1
        barra(mm_, (math.cos(a) * 1.1, math.sin(a) * 1.1, 0), (0, 0, 3.6), 0.16, 0.16, MAD_ESC, up=X_, m=lu, perfil=QUAD)
    for r0, x0, x1 in ((0.24, 1.2, -0.4), (0.32, -0.4, -1.6), (0.4, -1.6, -2.8)):
        cilindro(mm_, (x0, 0, 3.7 - x0 * 0.12), (x1, 0, 3.7 - x1 * 0.12), r0, r0, LATAO if r0 != 0.32 else MAD, 9, lu)
    # escada de corda descendo pelos fundos
    for s in (-1, 1):
        corda_pts(mm_, [MT @ V((s * 0.9, 19.4, 0.9)), MT @ V((s * 0.9, D + 1.6, 0.6)), MT @ V((s * 0.9, D + 2.2, -1.5)), MT @ V((s * 0.9, D + 1.9, -W + 1.0))], 0.12, m=None)
    for k in range(24):
        z = -1.8 - k * 1.8
        if z < -W + 1.6:
            break
        barra(mm_, (-1.1, D + 2.15 - 0.3 * k / 24, z), (1.1, D + 2.15 - 0.3 * k / 24, z), 0.22, 0.2, MAD_CL, m=MT)
    salao(p, brilho, luzes, m)
    fora(p, brilho, luzes, m)
    mar(p, MAR)
    return dict(titulo="Palácio Caído", historia=HIST,
                medidas="deitado: 96 de comprimento (com a cúpula), 47 de altura e 43 de fundo; caiu de lado, a 3 graus",
                porta="pela janela que ficou no chão: vão de 12 x 7,4 studs, com rampa de tábuas; escada até o trono, na parede",
                interior="salão de baile deitado: 27 x 31 e 41 de pé-direito; mesa posta, lustre caído e aceso, piso xadrez e trono na parede",
                cam=dict(frente=((-92, -98, 44), (-7, -4, 17)), tras=((98, 86, 48), (2, 4, 18)), detalhe=((-8, -62, 15), (3, -18, 15)),
                         cupula=((-94, -34, 17), (-46, 2, 18)), dentro=(tuple(w(-W / 2 + ESP + 6.6, 3.4, 41.0)), tuple(w(-W / 2 + ESP + 9.4, D - 9, 26))),
                         trono=(tuple(w(-W / 2 + ESP + 8.0, 26, 40.0)), tuple(w(-W / 2 + ESP + 13.5, 14, 17)))),
                lentes=dict(frente=32, tras=30, detalhe=26, cupula=26, dentro=15, trono=17),
                nomes_vistas=dict(detalhe="a janela que virou porta", cupula="a cúpula deitada", dentro="o jantar servido na parede", trono="o trono, no piso que virou parede"),
                corte=None, chao=None, boneco=tuple(no_chao(-8, -27)))


ZS0, ZS1 = 16.4, 42.4     # piso e teto do salão (do prédio em pé)


def salao(p, brilho, luzes, m):
    """O salão visto por quem anda na parede esquerda. No mundo: piso novo = parede x = -W/2 + ESP."""
    XP = -W / 2 + ESP
    b = p["Salao"]
    # piso original xadrez (parede leste) e teto pintado (parede oeste)
    n1, n2 = 13, 10
    for i in range(n1):
        for j in range(n2):
            x = XP + (W - 2 * ESP) * (i + 0.5) / n1
            y = ESP + (D - 2 * ESP) * (j + 0.5) / n2
            c = (0.24, 0.27, 0.29) if (i + j) % 2 else (0.86, 0.83, 0.75)
            if rng.random() < 0.05:
                c = tom(CALCARIO, 0.6)
            cubo(b, (x, y, ZS0 - 0.3 + rng.uniform(-0.05, 0.05)), ((W - 2 * ESP) / n1 - 0.06, (D - 2 * ESP) / n2 - 0.06, 0.6), c, m, var=0.06)
    pedra_t(b, (0, D / 2, ZS0 - 1.0), (W - 3, D - 3, 0.8), 0, tom(CREME, 0.6), m)
    pedra_t(b, (0, D / 2, ZS1 + 0.6), (W - 3, D - 3, 0.8), 0, (0.46, 0.60, 0.62), m)
    for i in range(1, 5):  # caixotões
        x = XP + (W - 2 * ESP) * i / 5
        barra(b, (x, ESP, ZS1), (x, D - ESP, ZS1), 0.9, 0.8, CREME_CL, m=m)
    for j in range(1, 4):
        y = ESP + (D - 2 * ESP) * j / 4
        barra(b, (XP, y, ZS1 + 0.05), (-XP, y, ZS1 + 0.05), 0.9, 0.8, CREME_CL, m=m)
    for i in range(5):
        for j in range(4):
            c = V((XP + (W - 2 * ESP) * (i + 0.5) / 5, ESP + (D - 2 * ESP) * (j + 0.5) / 4, ZS1 + 0.12))
            for k in range(5):
                a = k / 5 * math.tau
                adicionar(b, [c, c + V((math.cos(a) * 1.5, math.sin(a) * 1.5, 0)), c + V((math.cos(a + 0.63) * 0.6, math.sin(a + 0.63) * 0.6, 0)), c + V((math.cos(a - 0.63) * 0.6, math.sin(a - 0.63) * 0.6, 0))], [(0, 2, 1), (0, 1, 3), (0, 1, 2), (0, 3, 1)], OURO, m, fora=False)
    # lambris e pilastras nas paredes compridas (agora de lado)
    for y, s in ((ESP + 0.12, 1), (D - ESP - 0.12, -1)):
        for x in (-10.8, -3.8, 3.8, 10.8, 19.5):
            barra(b, (x, y, ZS0), (x, y, ZS1), 0.9, 0.5, OURO if abs(x) == 3.8 else CREME_CL, up=Y_ * s, m=m)
        barra(b, (XP, y, ZS0 + 3.6), (-XP, y, ZS0 + 3.6), 0.3, 0.6, OCRE, up=Z, m=m)
    # ------------------------------------------------------------ piso novo: a parede coberta de tábuas e tapete
    bi = p["Interior"]
    # sistema do salão deitado: x = para oeste->leste invertido (altura do prédio), y = fundo, z = para cima
    MS = m @ Matrix(((0, 0, 1, XP), (0, 1, 0, 0), (-1, 0, 0, ZS1), (0, 0, 0, 1)))   # (0,0,0) no encontro teto/parede; x cresce para o piso xadrez
    CX = ZS1 - ZS0
    y = ESP + 0.6
    k = 0
    while y < D - ESP - 0.3:
        x0 = 0.4
        while x0 < CX - 0.8:
            L = min(rng.uniform(7, 11), CX - 0.6 - x0)
            tabua(bi, (x0, y, 0.14), (x0 + L - 0.06, y, 0.14), 1.16, 0.24, tom(MAD_CL, rng.uniform(0.68, 0.92)), m=MS, pregos=(k % 2 == 0))
            x0 += L
        y += 1.22
        k += 1
    # tapete comprido pregado, da janela até a mesa
    def tap(u, v):
        return V((6.8 + 4.6 * u + 0.12 * math.sin(v * 21), 2.4 + 15 * v, 0.34 + 0.05 * math.sin(v * 40 + u * 5)))
    superficie(bi, tap, 6, 18, lambda u, v: OURO if (u < 0.17 or u > 0.83) else (VINHO if int(v * 18) % 3 else tom(VINHO, 0.78)), esp=0.08, m=MS)
    for v in (0.02, 0.35, 0.68, 0.98):
        for u in (0.03, 0.97):
            prego(bi, tap(u, v) + Z * 0.05, Z, 0.16, LATAO, MS)
    # mesa do jantar
    mt = MS @ T((11.0, 22.4, 0.3))
    ML, MW = 17.0, 4.6
    for k in range(4):
        tabua(bi, (-ML / 2, -MW / 2 + (k + 0.5) * MW / 4, 3.0), (ML / 2, -MW / 2 + (k + 0.5) * MW / 4, 3.0), MW / 4 - 0.03, 0.3, tom((0.40, 0.24, 0.15), rng.uniform(0.92, 1.08)), m=mt, tiras=2)
    for x in (-ML / 2 + 1.2, 0, ML / 2 - 1.2):
        for s in (-1, 1):
            torno(bi, [(0.42, 0), (0.24, 0.3), (0.5, 1.0), (0.22, 1.7), (0.4, 2.4), (0.34, 2.9)], 8, (0.38, 0.23, 0.14), mt @ T((x, s * 1.6, 0)))
    superficie(bi, lambda u, v: V(((u - 0.5) * (ML + 0.5), (v - 0.5) * (MW + 0.4), 3.2 - (1.1 + 0.18 * math.sin(u * 60)) * max(0, abs(v - 0.5) * 2 - 0.86) / 0.14 * (1 if abs(v - 0.5) > 0.43 else 0))), 34, 14, lambda u, v: tom(PANO, 1.12) if 0.12 < v < 0.88 else PANO, esp=0.05, m=mt, var=0.02)
    lugares = [(-ML / 2 + 2.4 + k * 3.05, s) for k in range(5) for s in (-1, 1)]
    for i, (x, s) in enumerate(lugares):
        q = V((x, s * 1.5, 3.25))
        torno(bi, [(0.35, 0), (0.72, 0.08), (0.78, 0.14), (0.4, 0.06), (0.01, 0.06)], 11, CREME_CL, mt @ T(q))
        torno(bi, [(0.22, 0), (0.05, 0.06), (0.05, 0.4), (0.24, 0.55), (0.27, 0.95), (0.2, 0.6)], 7, (0.72, 0.78, 0.74), mt @ T(q + V((0.75, -s * 0.55, 0))))
        for d in (-0.98, 0.98):
            cubo(bi, q + V((d, s * 0.05, 0.03)), (0.09, 0.9, 0.05), (0.72, 0.72, 0.70), mt)
        cubo(bi, q + V((0, -s * 0.95, 0.18)), (0.7, 0.05, 0.36), PAPEL, mt)
        cadeira(bi, mt @ T((x, s * (MW / 2 + 1.0), 0)) @ R(90 if s < 0 else -90, "Z") @ R(rng.uniform(-6, 6), "Z"))
    # cabeceira do rei: a cadeira grande, o prato de ouro e o cartão
    cadeira(bi, mt @ T((-ML / 2 - 1.5, 0, 0)), alto=6.4, cor=(0.44, 0.27, 0.16), estofo=VINHO, coroa=True)
    q = V((-ML / 2 + 0.9, 0, 3.25))
    torno(bi, [(0.45, 0), (0.92, 0.1), (0.98, 0.18), (0.5, 0.08), (0.01, 0.08)], 12, OURO, mt @ T(q))
    cubo(bi, q + V((1.2, 0, 0.3)), (0.06, 1.7, 0.6), PAPEL, mt)
    letreiro(bi, "O REI", 0.36, (0.3, 0.1, 0.1), mt @ parede(q + V((1.16, 0, 0.3)), (-1, 0, 0)), esp=0.03)
    letreiro(bi, "O REI", 0.36, (0.3, 0.1, 0.1), mt @ parede(q + V((1.24, 0, 0.3)), (1, 0, 0)), esp=0.03)
    for x, h_ in ((-3.4, 3), (3.6, 3)):  # candelabros
        torno(bi, [(0.55, 3.25), (0.5, 3.4), (0.12, 3.6), (0.16, 4.4), (0.1, 5.3)], 9, OURO, mt @ T((x, 0, 0)))
        for k in range(3):
            a = k / 3 * math.tau
            d = V((math.cos(a), math.sin(a), 0))
            varrer(bi, [V((x, 0, 4.6)), V((x, 0, 4.4)) + d * 0.6, V((x, 0, 4.8)) + d * 0.95], (0.13, 0.13), OURO, up=Z, m=mt, perfil=QUAD)
            vela(bi, brilho, V((x, 0, 4.85)) + d * 0.95, 0.8, 0.13, m=mt, luzes=luzes if k == 0 else None)
        vela(bi, brilho, (x, 0, 5.3), 0.9, 0.14, m=mt)
    # o assado (peixe na travessa), sopeira, pão
    torno(bi, [(1.0, 3.25), (1.5, 3.4), (1.55, 3.48), (0.9, 3.36), (0.01, 3.36)], 14, (0.76, 0.76, 0.74), mt @ E(1.25, 0.8, 1))
    peixe(bi, mt @ T((0, 0, 3.75)), 1.25, (0.62, 0.42, 0.26), (0.76, 0.58, 0.38))
    torno(bi, [(0.5, 3.25), (0.8, 3.6), (0.85, 4.1), (0.6, 4.4), (0.12, 4.55), (0.16, 4.8), (0.01, 4.9)], 10, CREME_CL, mt @ T((6.4, 0.2, 0)))
    # carrinho do mordomo com a cloche e o aviso do jantar
    mk = MS @ T((19.4, 7.0, 0.3)) @ R(24, "Z")
    for z in (1.2, 3.0):
        tabua(bi, (-1.7, 0, z), (1.7, 0, z), 2.2, 0.18, MAD, m=mk)
    for sx in (-1.5, 1.5):
        for sy in (-0.95, 0.95):
            barra(bi, (sx, sy, 0.5), (sx, sy, 3.6), 0.16, 0.16, LATAO, up=X_, m=mk, perfil=QUAD)
            torno(bi, [(0.42, -0.1), (0.42, 0.1)], 9, MAD_ESC, mk @ T((sx, sy, 0.42)) @ R(90, "X"))
    torno(bi, [(1.05, 3.1), (1.0, 3.5), (0.7, 3.95), (0.12, 4.15), (0.2, 4.4), (0.01, 4.5)], 12, (0.78, 0.78, 0.76), mk @ T((-0.4, 0, 0)))
    for k in range(4):
        torno(bi, [(0.3, 1.3 + k * 0.12), (0.6, 1.36 + k * 0.12), (0.62, 1.4 + k * 0.12)], 9, CREME_CL, mk @ T((0.6, 0, 0)))
    ca = MS @ T((3.6, 12.0, 0.3)) @ R(-16, "Z")
    for s in (-1, 1):
        barra(bi, (s * 1.3, 0.2, 0), (s * 0.5, 0, 6.6), 0.26, 0.26, MAD_ESC, up=Y_, m=ca)
    barra(bi, (0, 1.9, 0), (0, 0.1, 6.4), 0.26, 0.26, MAD_ESC, up=X_, m=ca)
    qd = ca @ parede((0, -0.05, 3.7), (0, -1, 0.06))
    cubo(bi, (0, 0, 0), (4.4, 4.0, 0.14), (0.17, 0.21, 0.20), qd)
    for sx, sy, L, W_ in ((0, 2.05, 4.7, 0.26), (0, -2.05, 4.7, 0.26), (2.25, 0, 0.26, 4.3), (-2.25, 0, 0.26, 4.3)):
        cubo(bi, (sx, sy, 0.05), (L, W_, 0.24), OURO, qd)
    for i, (t, h_) in enumerate((("JANTAR ÀS 8", 0.52), ("Nº 9.131", 0.56), ("O REI ESTÁ", 0.42), ("ATRASADO", 0.46))):
        letreiro(bi, t, h_, (0.92, 0.90, 0.82), qd @ T((0, 1.3 - i * 0.86, 0.08)), esp=0.04)
    # ------------------------------------------------------------ lustre: preso no teto (oeste), caído pela corrente até perto do chão
    bl = p["Lustre"]
    q0 = MS @ V((0.2, 17.0, W / 2 - ESP))
    q1 = MS @ V((6.0, 17.6, 11.4))
    meio = q0.lerp(q1, 0.4) + V((-1.5, 0, -4))
    corrente(bl, [q0, q0.lerp(meio, 0.5) + V((-0.6, 0, -0.8)), meio, meio.lerp(q1, 0.55), q1 + Z * 1.9], 0.62, OURO)
    torno(bl, [(1.6, 0), (1.9, 0.3), (1.0, 0.7), (0.4, 0.8)], 12, OURO, T(q0) @ R(90 + INC, "Y"))
    ml = T(q1) @ R(9, "X") @ R(-6, "Y")
    torno(bl, [(0.1, -2.6), (0.6, -2.0), (0.35, -1.4), (0.8, -0.6), (0.4, 0.2), (0.3, 1.4), (0.5, 1.8)], 10, OURO, ml)
    for r_, z, nv in ((4.4, -0.8, 12), (2.7, 0.7, 7)):
        aro(bl, r_, 0.17, OURO, ml @ T((0, 0, z)), n1=26)
        for k in range(nv):
            a = k / nv * math.tau
            d = V((math.cos(a), math.sin(a), 0))
            if k % 2 == 0:
                varrer(bl, [d * 0.4 + Z * (z - 0.6), d * r_ * 0.5 + Z * (z - 1.0), d * r_ + Z * z], (0.17, 0.17), OURO, up=Z, m=ml, perfil=QUAD)
            torno(bl, [(0.12, 0), (0.36, 0.2), (0.3, 0.26)], 7, OURO, ml @ T(d * r_ + Z * (z + 0.1)))
            vela(bl, brilho, d * r_ + Z * (z + 0.3), 0.7, 0.13, acesa=(k * 5 + int(r_)) % 7 != 3, m=ml, escorre=False)
            torno(bl, [(0.01, -0.95), (0.14, -0.55), (0.02, -0.1)], 5, (0.78, 0.86, 0.86), ml @ T(d * r_ + Z * (z - 0.1)))
    luzes.append(q1 + V((0, 0, -3.6)))
    luzes.append(q1 + V((0, 0, 4.2)))
    for x_, y_, z_ in ((16, 8, 7), (20, 20, 20), (7, 27, 9), (13, 12, 26)):
        luzes.append(MS @ V((x_, y_, z_)))
    # ------------------------------------------------------------ trono: ainda no piso xadrez, saindo da parede
    bt = p["Trono"]
    xt = -2.0      # posição (altura no mundo) do estrado no prédio em pé
    yt = D / 2 + 2
    for k, (l, h_) in enumerate(((10.5, 0.7), (8.6, 1.4), (6.8, 2.1))):
        pedra_t(bt, (xt, yt, ZS0 + h_ - 0.35), (l, l * 0.9, 0.7), 0, (CREME_CL, OCRE, CREME_CL)[k], m, jit=0.03)
    mk = m @ T((xt, yt, ZS0 + 2.1)) @ R(180, "Z")
    cubo(bt, (0, 0, 1.5), (3.6, 3.4, 0.7), OURO, mk)
    cubo(bt, (0, 0.1, 2.05), (3.0, 2.8, 0.6), VINHO, mk)
    for sx in (-1, 1):
        for sy in (-1, 1):
            torno(bt, [(0.42, 0), (0.24, 0.4), (0.36, 1.2)], 7, OURO, mk @ T((sx * 1.5, sy * 1.4, 0)))
        barra(bt, (sx * 1.75, -1.4, 3.4), (sx * 1.75, 1.5, 3.4), 0.5, 0.45, OURO, m=mk)
        barra(bt, (sx * 1.75, -1.3, 1.8), (sx * 1.75, -1.3, 3.4), 0.4, 0.4, OURO, up=X_, m=mk)
        bola(bt, (sx * 1.75, -1.5, 3.5), 0.42, OURO, mk, lados=7)
    superficie(bt, lambda u, v: V(((u - 0.5) * 3.7, 1.6 + 0.3 * v, 1.8 + v * (5.4 + 1.3 * math.sin(u * math.pi)))), 6, 5, lambda u, v: VINHO if 0.15 < u < 0.85 and 0.1 < v < 0.85 else OURO, esp=0.5, m=mk)
    for k in range(5):
        a = math.radians(20 + k * 35)
        varrer(bt, [(math.cos(a) * 1.7, 1.9, 7.2 + math.sin(a) * 1.0), (math.cos(a) * 2.3, 1.9, 7.6 + math.sin(a) * 1.9)], [(0.5, 0.4), (0.06, 0.06)], OURO, up=Y_, m=mk)
    bola(bt, (0, 1.9, 8.3), 0.5, (0.62, 0.14, 0.14), mk, lados=7)
    # tapete do trono, solto e caindo
    q = m @ V((xt - 4.6, yt, ZS0 + 0.3))
    pano_caido(bt, q + V((-0.4, -2.2, 0)), q + V((-0.4, 2.2, 0)), 7.5, VINHO, ond=0.3, furos=1, barra_=OURO)
    # escada de mão até o trono e plataforma com o baú do rei
    e0, e1 = MS @ V((CX - 7.0, yt - 6.6, 0.3)), MS @ V((CX - 1.1, yt - 6.6, 16.4))
    for s in (-1, 1):
        barra(bt, e0 + Y_ * s * 1.5, e1 + Y_ * s * 1.5 + Z * 1.6, 0.34, 0.34, MAD, up=X_)
    for k in range(13):
        q = e0.lerp(e1, (k + 0.6) / 13)
        barra(bt, q - Y_ * 1.8, q + Y_ * 1.8, 0.26, 0.26, MAD_CL, up=X_)
    for k in range(5):
        x = CX - 0.7 - k * 1.1
        tabua(bt, (x, yt - 8.2, 16.2), (x, yt - 3.4, 16.2), 1.04, 0.3, tom(MAD_V, rng.uniform(0.85, 1.1)), m=MS, quebra=(0.4, 0.4), pregos=True)
    for yy in (yt - 7.8, yt - 3.8):
        barra(bt, (CX - 0.4, yy, 12.4), (CX - 4.8, yy, 16.0), 0.4, 0.4, MAD_ESC, m=MS)
        barra(bt, (CX - 0.3, yy, 16.0), (CX - 5.4, yy, 16.0), 0.4, 0.4, MAD_ESC, m=MS)
    bau(bt, MS @ T((CX - 2.0, yt - 5.0, 16.4)) @ R(-90, "Z"), esc=0.8)
    # ------------------------------------------------------------ retratos: todos de lado, menos o do mordomo
    br = p["Retratos"]
    lista = [(D - ESP - 0.35, -1, x, z) for x, z in ((-13.5, 38), (-14, 23.5), (-7, 30), (-6.6, 38.2), (-0.4, 24), (7.5, 36), (8, 25), (15, 31))]
    lista += [(ESP + 0.35, 1, x, z) for x, z in ((-1.5, 36.0), (11.5, 27), (4.2, 18.8))]
    cores = [(0.36, 0.44, 0.52), (0.44, 0.34, 0.28), (0.34, 0.42, 0.32), (0.50, 0.36, 0.30), (0.30, 0.34, 0.42)]
    for i, (y, s, x, z) in enumerate(lista):
        mq = m @ parede((x, y, z), (0, s, 0), giro=rng.uniform(-5, 5))
        retrato(br, mq, cores[i % 5], i)
    mq = parede(m @ V((-15.4, D - ESP - 0.4, 31.0)), (0, -1, 0))   # em pé no mundo: o do mordomo
    retrato(br, mq, (0.24, 0.26, 0.30), 99)
    placa = mq @ T((0, -2.75, 0.2))
    cubo(br, (0, 0, 0), (2.4, 0.5, 0.1), OURO, placa)
    letreiro(br, "O MORDOMO", 0.24, (0.2, 0.14, 0.1), placa @ T((0, 0, 0.06)), esp=0.03)
    # relógio parado na hora da queda, de lado
    mr = m @ parede((3.6, D - ESP - 0.4, 31.4), (0, -1, 0))
    torno(br, [(1.9, 0), (2.0, 0.3), (1.7, 0.45), (1.6, 0.35), (0.01, 0.35)], 18, [OURO, OURO, OURO, CREME_CL, CREME_CL], mr)
    for k in range(12):
        a = k / 12 * math.tau
        cubo(br, (math.cos(a) * 1.35, math.sin(a) * 1.35, 0.38), (0.12, 0.12, 0.06), FULIGEM, mr)
    for a, l in ((math.radians(210), 0.8), (math.radians(65), 1.25)):
        barra(br, (0, 0, 0.42), (math.cos(a) * l, math.sin(a) * l, 0.42), 0.12, 0.05, FULIGEM, m=mr, perfil=QUAD)
    # cadeiras que o mordomo ainda não desvirou, instrumentos da orquestra
    for k in range(7):
        c = MS @ T((22.4 + rng.uniform(-1.6, 1.6), 28.5 + rng.uniform(-3, 3), 1.2 + k * 0.55)) @ R(rng.uniform(0, 360), "Z") @ R(rng.uniform(60, 150), "X") @ T((0, 0, -1.6))
        cadeira(br, c)
    mv = MS @ T((3.0, 30.6, 0.5)) @ R(30, "Z") @ R(-66, "X")   # violoncelo
    for z, r_ in ((1.2, 1.3), (3.6, 1.0)):
        torno(br, [(r_ * 0.9, -0.35), (r_, 0), (r_ * 0.9, 0.35)], 12, (0.56, 0.30, 0.16), mv @ T((0, 0, z)) @ R(90, "X"))
    cubo(br, (0, 0, 2.4), (1.3, 0.7, 1.6), (0.52, 0.28, 0.15), mv)
    barra(br, (0, -0.42, 2.4), (0, -0.3, 7.2), 0.3, 0.2, FULIGEM, up=Y_, m=mv, perfil=QUAD)
    aro(br, 0.3, 0.12, (0.4, 0.2, 0.1), mv @ T((0, -0.3, 7.4)) @ R(90, "X"), n1=8)
    for s in (-0.12, 0, 0.12):
        barra(br, (s, -0.5, 1.0), (s, -0.5, 7.0), 0.03, 0.03, OSSO, up=Y_, m=mv, perfil=QUAD)


def cadeira(b, m, alto=4.4, cor=(0.46, 0.30, 0.18), estofo=(0.42, 0.50, 0.52), coroa=False):
    """Cadeira de baile; encosto em -X, assento a 1,7."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            barra(b, (sx * 0.8, sy * 0.75, 0), (sx * 0.72, sy * 0.7, 1.6), 0.2, 0.2, cor, up=X_, m=m, perfil=QUAD)
    cubo(b, (0, 0, 1.68), (1.8, 1.7, 0.2), cor, m)
    cubo(b, (0.05, 0, 1.86), (1.5, 1.4, 0.18), estofo, m)
    for sy in (-1, 1):
        barra(b, (-0.8, sy * 0.72, 1.7), (-1.05, sy * 0.72, alto), 0.2, 0.2, cor, up=X_, m=m, perfil=QUAD)
    for z in (2.6, alto - 0.3):
        barra(b, (-0.88 - 0.05 * (z - 2), -0.75, z), (-0.88 - 0.05 * (z - 2), 0.75, z), 0.16, 0.4, cor, m=m, perfil=QUAD)
    cubo(b, (-0.94, 0, (2.6 + alto) / 2 - 0.1), (0.14, 0.95, alto - 3.3), estofo, m)
    if coroa:
        for k in (-1, 0, 1):
            varrer(b, [(-1.05, k * 0.5, alto), (-1.1, k * 0.62, alto + 0.9 - 0.25 * abs(k))], [(0.4, 0.2), (0.06, 0.06)], OURO, up=X_, m=m)


def retrato(b, m, fundo, i):
    """Quadro com moldura dourada e um busto simples; m = parede, com a cabeça para +Y."""
    L, A = 3.6, 4.6
    cubo(b, (0, 0, 0), (L, A, 0.12), fundo, m)
    for sx, sy, a, c in ((0, A / 2, L + 0.7, 0.5), (0, -A / 2, L + 0.7, 0.5), (L / 2, 0, 0.5, A + 0.7), (-L / 2, 0, 0.5, A + 0.7)):
        cubo(b, (sx, sy, 0.1), (a, c, 0.36), OURO, m)
    pele = [(0.86, 0.66, 0.50), (0.60, 0.42, 0.30), (0.90, 0.74, 0.60)][i % 3]
    roupa = [VINHO, (0.24, 0.34, 0.44), (0.36, 0.42, 0.26), (0.20, 0.18, 0.18)][i % 4]
    if i == 99:
        roupa = (0.13, 0.13, 0.14)
    adicionar(b, [(-1.3, -2.0, 0.1), (1.3, -2.0, 0.1), (0.9, -0.6, 0.16), (0.35, -0.2, 0.18), (-0.35, -0.2, 0.18), (-0.9, -0.6, 0.16)], [(0, 1, 2, 3, 4, 5)], roupa, m, fora=False)
    torno(b, [(0.72, 0), (0.68, 0.14), (0.01, 0.2)], 9, pele, m @ T((0, 0.55, 0.06)) @ E(0.86, 1.1, 1))
    adicionar(b, [(-0.68, 0.75, 0.24), (0.68, 0.75, 0.24), (0.5, 1.4, 0.24), (-0.5, 1.4, 0.24)], [(0, 1, 2, 3)], [(0.25, 0.18, 0.12), (0.72, 0.70, 0.66), (0.5, 0.3, 0.15)][i % 3], m, fora=False)
    for s in (-0.26, 0.26):
        cubo(b, (s, 0.52, 0.27), (0.11, 0.09, 0.03), FULIGEM, m)
    if i == 99:  # bigode e gravata do mordomo
        for s in (-1, 1):
            varrer(b, [(0, 0.22, 0.28), (s * 0.4, 0.14, 0.28), (s * 0.62, 0.32, 0.28)], [(0.16, 0.05), (0.16, 0.05), (0.03, 0.03)], (0.8, 0.78, 0.74), up=Z, m=m, perfil=QUAD)
            adicionar(b, [(0, -0.42, 0.24), (s * 0.42, -0.22, 0.24), (s * 0.42, -0.62, 0.24)], [(0, 1, 2), (2, 1, 0)], OSSO, m, fora=False)
    else:
        adicionar(b, [(-0.3, -0.25, 0.22), (0.3, -0.25, 0.22), (0, -1.0, 0.22)], [(0, 2, 1)], OSSO, m, fora=False)


def fora(p, brilho, luzes, m):
    """Rampa da janela, cacos, coluna e urnas na areia, cortinas, estandartes, hera e bichos."""
    b = p["Aderecos"]
    xj, zj, mwj, hj = JAN[0]
    # cortinas e estandartes caem na vertical do mundo
    for x, z, mw, h in (JAN_C[0], JAN_C[2], JAN_T[2]):
        a, c = m @ V((x + mw * 0.7, -0.6, z + 0.6)), m @ V((x + mw * 0.7, -0.6, z + h * 0.62))
        pano_caido(b, a, c, rng.uniform(6, 8.5), VINHO, ond=0.45, furos=2)
    for x in (-19.8, 19.8):
        q = m @ V((x, -0.5, 50.5))
        e = m @ V((x, -7.5, 52.5))
        cilindro(b, q, e, 0.24, 0.18, OURO, 7)
        bola(b, e, 0.42, OURO, lados=6)
        if x > 0:
            pano_caido(b, q.lerp(e, 0.2), q.lerp(e, 0.95), 15, (0.26, 0.42, 0.48), ond=0.6, furos=3, barra_=OURO, n=13)
    # soleira e rampa de tábuas até a janela do chão
    a, c = m @ V((xj - mwj, -0.6, zj + 1.5)), m @ V((xj - mwj, -0.6, zj + 9.5))
    for k in range(7):
        t = a.lerp(c, (k + 0.5) / 7)
        q = no_chao(t.x + rng.uniform(-0.2, 0.2), t.y - 8.2, 0.15)
        tabua(b, t + V((0, 2.4, 0.25)), q, 1.1, 0.26, tom(MAD_V, rng.uniform(0.85, 1.12)), quebra=(0.2, 0.5), pregos=True)
    for f in (0.12, 0.88):
        t = a.lerp(c, f)
        cilindro(b, no_chao(t.x, t.y - 7.0, -1), no_chao(t.x, t.y - 7.0, 4.4), 0.24, 0.2, MAD_ESC, 7)
        lampiao(b, brilho, no_chao(t.x + (0.9 if f > 0.5 else -0.9), t.y - 7.0, 2.2), luzes=luzes if f > 0.5 else None, esc=0.85)
        barra(b, no_chao(t.x, t.y - 7.0, 4.3), no_chao(t.x + (1.0 if f > 0.5 else -1.0), t.y - 7.0, 4.3), 0.16, 0.16, MAD_ESC)
    # capacho e cardápio na entrada
    qe = no_chao(a.x - 3.4, a.y - 7.4)
    for s in (-1, 1):
        barra(b, qe + V((s * 1.1, 0.4, 0)), qe + V((s * 0.4, 0, 4.6)), 0.24, 0.24, MAD_ESC, up=Y_)
    barra(b, qe + V((0, 1.6, 0)), qe + V((0, 0.1, 4.4)), 0.24, 0.24, MAD_ESC, up=X_)
    placa_madeira(b, parede(qe + V((0, -0.1, 3.0)), (-0.25, -1, 0.05)), [("TRAJE DE GALA", 0.36, None), ("(OU SECO)", 0.34, None)], 4.0, 1.9, cor=(0.22, 0.27, 0.26), tinta=OSSO, passo=0.62, pregos=False)
    # pedaço da coluna do pórtico, capitel, urnas que caíram do telhado, balaústres
    tambores(b, no_chao(12, -33, 1.0), 200, 1.5, 3, CREME_CL, MAR)
    mc = T(no_chao(20, -30, 1.4)) @ R(40, "Z") @ R(104, "X")
    torno(b, [(1.3, -1.4), (1.36, 0), (1.5, 0.3), (1.36, 0.6), (1.5, 1.2), (2.0, 1.9)], 16, lambda i, k, q: velho(CREME_CL, mc @ q, MAR), mc)
    pedra_t(b, (0, 0, 2.2), (4.2, 4.2, 0.7), 0, CREME_CL, mc)
    for x, y, g in ((-38, -30, 20), (-30, -36, 140), (-50, -22, 80)):
        mu = T(no_chao(x, y, 0.9)) @ R(g, "Z") @ R(82, "X")
        torno(b, [(0.9, -1.8), (0.95, -1.5), (0.4, -1.1), (0.5, -0.8), (1.5, 0.4), (1.6, 1.0), (1.3, 1.5), (1.7, 1.7), (1.4, 1.75), (1.1, 1.2)], 12, lambda i, k, q: velho(CREME_CL, mu @ q, MAR), mu)
    for k in range(34):
        x, y = rng.uniform(-56, 34), rng.uniform(-40, -20)
        q = no_chao(x, y, 0.2)
        if k % 3 == 0:
            torno(b, [(0.36, -1.1), (0.2, -0.8), (0.46, -0.1), (0.2, 0.7), (0.34, 1.1)], 6, tom(CREME_CL, 0.9), T(q + Z * 0.2) @ R(rng.uniform(0, 360), "Z") @ R(rng.uniform(70, 100), "X"))
        else:
            pedra_t(b, q, (rng.uniform(0.9, 2.6), rng.uniform(0.8, 1.8), rng.uniform(0.6, 1.3)), rng.uniform(0, 180), velho(CREME, q, MAR), jit=0.14)
    # hera na parede de baixo e na base, algas na linha d'água, capim
    v_ = p["Verde"]
    for k in range(9):
        x = rng.uniform(-34, 26)
        q = V((x, -D / 2 - 0.4, max(chao(x, -D / 2 - 1), 0) + 0.4))
        hera(v_, ramo(q, rng.randint(5, 11), (0, 0, 1), (1, 0, 0), 1.7, 1.3), (0, -1, 0), 2.4, 1.15)
    for k in range(7):  # cascata de hera do alto
        x = rng.uniform(-30, 26)
        q = m @ V((W / 2 - 1.0, -0.5, 30 - x))
        hera(v_, ramo(q, rng.randint(4, 8), (0, 0, -1), (1, 0, 0), 1.7, 0.9), (0, -1, 0), 2.6, 1.2)
    for k in range(12):  # fundos: hera subindo do mar
        x = rng.uniform(-32, 26)
        hera(v_, ramo((x, D / 2 + 0.5, 1.6), rng.randint(5, 13), (0, 0, 1), (1, 0, 0), 1.9, 1.4), (0, 1, 0), 2.0, 1.25)
    for k in range(10):
        x, y = rng.uniform(-30, 26), rng.uniform(-14, 14)
        capim(v_, m @ V((W / 2 - 0.1, y + D / 2, 30 - x)), rng.uniform(1.6, 3), 8)
    for k in range(40):
        x, y = rng.uniform(-70, 30), rng.uniform(-50, -19)
        if chao(x, y) > 0.7:
            capim(v_, no_chao(x, y, -0.1), rng.uniform(1.3, 2.8), 7)
    for k in range(22):
        x = rng.uniform(-30, 34)
        alga(v_, V((x, D / 2 + 1.3, rng.uniform(0.6, 1.6))), Y_, rng.uniform(1.4, 3), 0.7)
    # um bote com o músico que faltou? não: a caixa do correio do palácio, sino do jantar e gaivotas
    qs = no_chao(a.x + 12.5, a.y - 6.5)
    for s in (-1, 1):
        barra(b, qs + V((s * 1.2, 0, -0.5)), qs + V((s * 1.2, 0, 5.4)), 0.36, 0.36, MAD_V, up=X_)
    barra(b, qs + V((-1.8, 0, 5.4)), qs + V((1.8, 0, 5.4)), 0.4, 0.5, MAD_V)
    torno(b, [(0.95, 3.2), (1.0, 3.35), (0.7, 3.9), (0.55, 4.6), (0.2, 4.95), (0.12, 5.2)], 11, LATAO, T(qs))
    corda(b, qs + V((0, 0, 3.3)), qs + V((0.2, -0.1, 1.2)), queda=0.05, r=0.06, n=3)
    for q, g in ((m @ V((W / 2 + 0.2, 6, 30)), 200), (m @ V((W / 2 + 0.2, 9, 27)), 120), (m @ V((W / 2 + 1.6, 1, 58)), 220)):
        gaivota(b, q, g)
    for q, g in ((V((-60, -30, 40)), 30), (V((20, -50, 56)), 190), (V((-30, 30, 60)), 100)):
        gaivota(b, q, g, voando=True)
    for x, y, g in ((-46, -34, 40), (4, -38, 160)):
        caranguejo(b, no_chao(x, y), g, 1.2)
    for x, y, r_ in ((-76, 20, 6), (58, -34, 6), (64, 26, 7), (-60, 46, 5), (20, 56, 5), (-84, -28, 4.5)):
        rochedo(p["Rochedos"], V((x, y, chao(x, y) + r_ * 0.35)), (r_, r_ * 0.8, r_ * 1.05), ROCHA, sub=2, mare=MAR, musgo=MUSGO, estratos=5)
