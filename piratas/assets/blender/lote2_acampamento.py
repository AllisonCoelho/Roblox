"""Marco do lote 2: o acampamento de pescadores da família Anzol e a Rede do Céu."""
from lote2_base import *
from lote2_naufragio import bote

HIST = ("A família Anzol pesca no mar de baixo e no de cima. Do céu sempre cai alguma coisa: peixe, carga, gente. Por isso eles "
        "armaram uma rede enorme virada para o alto, a Rede do Céu, e anotam no quadro da cabana tudo o que cai nela. O tio Zé "
        "caiu na rede numa sexta e ficou para o jantar; mora lá até hoje. O defumadouro nunca apaga, os barcos ficam puxados na "
        "areia com as redes para remendar, e a última linha do quadro diz: 1 bota. Só uma.")
PALHA = (0.66, 0.54, 0.30)
AZUL = (0.26, 0.42, 0.54)
MAR = -1.6
BOIAS = [(0.80, 0.30, 0.22), (0.90, 0.72, 0.30), (0.30, 0.50, 0.56), (0.92, 0.88, 0.78)]


def chao(x, y):
    """Praia: o mar fica a oeste (-X); uma duna baixa fecha o leste."""
    z = 0.4 * ruido(x * 0.05, y * 0.05) + 0.2 * ruido(x * 0.14, y * 0.14) + 0.12 * math.sin(x * 0.8 + y * 0.3 + 2 * ruido(x * 0.05, y * 0.05))
    z *= 0.5
    z += 6.0 * suave(38, 62, x + 6 * ruido(y * 0.04, 2)) * (0.8 + 0.4 * ruido(x * 0.05, y * 0.05))
    z -= 9.0 * suave(-34, -84, x + 5 * math.sin(y * 0.05))
    d = math.hypot(x / 100, y / 82)
    return z * suave(1.05, 0.85, d) - 11 * suave(0.80, 1.22, d + 0.05 * ruido(x * 0.03, y * 0.03))


def no_chao(x, y, dz=0.0):
    return Vector((x, y, chao(x, y) + dz))


def telhado(b, m, L, W, z, sobe, beiral=1.3, filas=8, cor=PALHA):
    """Telhado de palha em camadas: cada fila é um feixe com a barra desfiada, mais cumeeira amarrada."""
    larg = W / 2 + beiral
    ang = math.atan2(sobe, W / 2)
    comp = larg / math.cos(ang)
    for s in (-1, 1):
        for f in range(filas):
            c = tom(cor, rng.uniform(0.86, 1.06) * (0.88 + 0.03 * f))
            d0, d1 = comp * (f - 0.25) / filas, comp * (f + 1.12) / filas
            nx = int(L / 0.62)
            tufo = [rng.uniform(0.72, 1.18) for _ in range(nx + 1)]

            def g(u, v, f=f, s=s, d0=d0, d1=d1):
                d = d0 + (d1 - d0) * v
                franja = (rng.uniform(-0.1, 0.55) * (1 if int(round(u * nx)) % 2 else -0.5) if v > 0.99 else 0)
                d += franja
                return Vector(((u - 0.5) * (L + 2 * beiral) + rng.uniform(-0.08, 0.08), s * d * math.cos(ang), z + sobe - d * math.sin(ang) + 0.34 - 0.20 * v + 0.08 * math.sin(u * 40)))
            superficie(b, g, nx, 2, lambda u, v: tom(c, tufo[int(u * nx)] * (1.08 - 0.26 * v)), esp=0.34, m=m, var=0.1)
    varrer(b, [(-L / 2 - beiral - 0.2, 0, z + sobe + 0.45), (0, 0, z + sobe + 0.36), (L / 2 + beiral + 0.2, 0, z + sobe + 0.45)], (1.5, 0.7), tom(cor, 0.8), m=m, jit=0.05)
    n = int(L / 2.4)
    for k in range(n + 1):
        amarra(b, (-L / 2 + k * L / n, 0, z + sobe + 0.4), Vector((1, 0, 0)), 0.66, 2, m=m)
    for s in (-1, 1):  # caibros aparecendo na ponta e varas por cima da palha
        for k in range(4):
            f = 0.2 + k * 0.25
            y, zz = s * comp * f * math.cos(ang), z + sobe - comp * f * math.sin(ang) + 0.62
            cilindro(b, (-L / 2 - beiral, y, zz), (L / 2 + beiral, y, zz), 0.08, 0.08, MAD_V, 5, m)


def cabana(ext, inte, brilho, c, giro, L=13.0, W=10.0, HP=8.6, cor=MAD_V, porta=True, tinta=AZUL, alto=2.3, varanda=False):
    """Cabana de estacas: esteio cruzado, tábua vertical irregular, janela com tampa, palha em camadas."""
    m = T(c) @ R(giro, "Z")
    b = ext
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            cilindro(b, (sx * (L / 2 - 0.4), sy * (W / 2 - 0.3), -2.0), (sx * (L / 2 - 0.4), sy * (W / 2 - 0.3), alto), 0.42, 0.36, MAD_ESC, 7, m)
            amarra(b, (sx * (L / 2 - 0.4), sy * (W / 2 - 0.3), alto - 0.5), Z, 0.38, 3, m=m)
    for sy in (-1, 1):
        barra(b, (-L / 2 + 0.6, sy * (W / 2 - 0.3), 0.2), (0, sy * (W / 2 - 0.3), alto - 0.4), 0.25, 0.25, MAD_V, m=m)
        barra(b, (L / 2 - 0.6, sy * (W / 2 - 0.3), 0.2), (0, sy * (W / 2 - 0.3), alto - 0.4), 0.25, 0.25, MAD_V, m=m)
        barra(b, (-L / 2 - 0.9, sy * (W / 2 - 0.3), alto + 0.05), (L / 2 + 0.9, sy * (W / 2 - 0.3), alto + 0.05), 0.5, 0.6, MAD_ESC, m=m)
    x0p = -L / 2 - (4.6 if varanda else 0.9)
    y = -W / 2 - 0.6
    while y < W / 2 + 0.6:
        lg = rng.uniform(1.0, 1.35)
        tabua(b, (x0p + rng.uniform(-0.3, 0.2), y + lg / 2, alto + 0.45), (L / 2 + 0.8 + rng.uniform(-0.2, 0.3), y + lg / 2, alto + 0.45), lg - 0.07, 0.3, tom(MAD_CL, rng.uniform(0.72, 1.0)), m=m, quebra=(0.2, 0.2), pregos=True)
        y += lg
    zb = alto + 0.6
    # paredes
    y = -W / 2
    while y < W / 2 - 0.1:
        lg = min(rng.uniform(0.9, 1.35), W / 2 - y)
        yc = y + lg / 2
        emp = (W / 2 - abs(yc)) / (W / 2) * 3.6  # empena acompanha o telhado
        for sx in (-1, 1):
            c_ = tom(rng.choice([cor, cor, MAD, tom(cor, 0.85)]), rng.uniform(0.9, 1.1))
            z0 = zb + 7.5 if (porta and sx < 0 and abs(yc) < 2.35) else zb
            tabua(b, (sx * L / 2, yc, z0), (sx * L / 2, yc, zb + HP + emp - 0.2), lg - 0.07, 0.35, c_, up=Vector((sx, 0, 0)), m=m, quebra=(0, 0.15), pregos=True, tiras=3)
        y += lg
    x = -L / 2
    jan = L * 0.12
    while x < L / 2 - 0.1:
        lg = min(rng.uniform(0.9, 1.35), L / 2 - x)
        xc = x + lg / 2
        for sy in (-1, 1):
            c_ = tom(rng.choice([cor, cor, MAD, tom(cor, 0.85)]), rng.uniform(0.9, 1.1))
            if abs(xc - jan) < 1.6:
                tabua(b, (xc, sy * W / 2, zb), (xc, sy * W / 2, zb + 3.1), lg - 0.07, 0.35, c_, up=Vector((0, sy, 0)), m=m)
                tabua(b, (xc, sy * W / 2, zb + 6.2), (xc, sy * W / 2, zb + HP), lg - 0.07, 0.35, c_, up=Vector((0, sy, 0)), m=m)
            else:
                tabua(b, (xc, sy * W / 2, zb), (xc, sy * W / 2, zb + HP), lg - 0.07, 0.35, c_, up=Vector((0, sy, 0)), m=m, pregos=True)
        x += lg
    for sy in (-1, 1):  # janela: caixilho, vidro aceso, tampa de tábuas erguida por uma vara, floreira de boias
        j = m @ parede((jan, sy * (W / 2 + 0.1), zb + 4.65), (0, sy, 0))
        adicionar(brilho, [(-1.6, -1.5, 0), (1.6, -1.5, 0), (1.6, 1.5, 0), (-1.6, 1.5, 0)], [(0, 1, 2, 3)], VIDRO_ACESO, j, fora=False, topo=0)
        for q in (-1.6, 1.6):
            barra(b, (-1.9, q, 0.15), (1.9, q, 0.15), 0.35, 0.4, tinta, m=j, perfil=QUAD, up=Vector((0, 0, 1)))
            barra(b, (q * 1.08, -1.6, 0.15), (q * 1.08, 1.6, 0.15), 0.35, 0.4, tinta, m=j, perfil=QUAD, up=Vector((0, 0, 1)))
        barra(b, (0, -1.5, 0.12), (0, 1.5, 0.12), 0.16, 0.16, tinta, m=j, perfil=QUAD, up=Vector((0, 0, 1)))
        barra(b, (-1.6, 0, 0.12), (1.6, 0, 0.12), 0.16, 0.16, tinta, m=j, perfil=QUAD, up=Vector((0, 0, 1)))
        tp = j @ T((0, 1.85, 0.3)) @ R(-52, "X")
        for k in range(3):
            tabua(b, (-1.2 + k * 1.2, 0, 0), (-1.2 + k * 1.2, -3.2, 0), 1.14, 0.18, tom(tinta, rng.uniform(0.85, 1.1)), up=Vector((0, 0, 1)), m=tp, tiras=2)
        for q in (-0.7, -2.6):
            barra(b, (-1.8, q, 0.14), (1.8, q, 0.14), 0.3, 0.12, tom(tinta, 0.75), m=tp, perfil=QUAD, up=Vector((0, 0, 1)))
        barra(b, (1.4, -1.5, 0.3), tuple(j.inverted() @ (tp @ Vector((1.4, -2.9, 0)))), 0.12, 0.12, MAD_V, m=j, perfil=QUAD, up=Vector((1, 0, 0)))
    for sx in (-1, 1):  # esteios de canto e frechal
        for sy in (-1, 1):
            varrer(b, [(sx * (L / 2 + 0.05), sy * (W / 2 + 0.05), zb - 0.3), (sx * (L / 2 + 0.05), sy * (W / 2 + 0.05), zb + HP + 0.2)], (0.75, 0.75), MAD_ESC, up=Vector((1, 0, 0)), m=m)
    telhado(b, m, L, W, zb + HP, 4.2)
    if porta:
        for s in (-1, 1):
            barra(b, (-L / 2 - 0.15, s * 2.5, zb), (-L / 2 - 0.15, s * 2.5, zb + 7.5), 0.45, 0.5, tinta, up=Vector((-1, 0, 0)), m=m)
        barra(b, (-L / 2 - 0.15, -2.9, zb + 7.7), (-L / 2 - 0.15, 2.9, zb + 7.7), 0.5, 0.55, tinta, m=m)
        dob = m @ T((-L / 2 - 0.3, 2.3, zb + 0.1)) @ R(-112, "Z")
        for k in range(3):
            tabua(b, (0, -0.75 - k * 1.42, 0), (0, -0.75 - k * 1.42, 7.1), 1.38, 0.25, tom(tinta, rng.uniform(0.9, 1.15)), up=Vector((-1, 0, 0)), m=dob, pregos=True)
        for z in (1.2, 5.8):
            cubo(b, (-0.18, -2.1, z), (0.1, 4.0, 0.4), FERRO, dob)
        aro(b, 0.24, 0.06, LATAO, dob @ T((-0.3, -3.8, 3.6)) @ R(90, "Y"), n1=8)
        nd = 3
        for k in range(nd):
            zz = (alto + 0.3) * (1 - (k + 1) / (nd + 1))
            tabua(b, (x0p - 0.7 - k * 1.05, -2.3, zz), (x0p - 0.7 - k * 1.05, 2.3, zz), 1.1, 0.3, tom(MAD_CL, rng.uniform(0.75, 0.95)), m=m, tiras=2, pregos=True)
        for s in (-1, 1):
            barra(b, (x0p - 0.1, s * 2.0, alto + 0.1), (x0p - 3.6, s * 2.0, -0.4), 0.3, 0.7, MAD_ESC, m=m)
    return m, zb


def acampamento(p, brilho, luzes):
    ext, inte = p["CabanaGrande"], p["Interior"]
    terreno(p["Areia"], chao, lambda x, y, z, inc: mix(mix(mix(tom(AREIA, 0.98 + 0.09 * ruido(x * 0.05, y * 0.05) + 0.1 * ruido(x * 0.3, y * 0.3)), (0.99, 0.95, 0.80), suave(3, 7, z) * 0.5),
                                                               AREIA_MOLHADA, suave(MAR + 1.3, MAR + 0.2, z)), (0.40, 0.52, 0.48), suave(MAR - 0.5, MAR - 7, z)), -122, 118, -100, 100, 84, 70)
    # ============================================================ cabana grande com varanda
    LC, WC, HP = 17.0, 12.5, 8.8
    m, zb = cabana(ext, inte, brilho, Vector((4, 6, 0)), 0, L=LC, W=WC, HP=HP, varanda=True)
    fx = -LC / 2 - 4.3
    b = p["Varanda"]
    for s in (-1, 1):
        cilindro(b, (fx, s * (WC / 2), -2), (fx, s * (WC / 2), zb + 7.8), 0.42, 0.34, MAD_ESC, 7, m)
        amarra(b, (fx, s * WC / 2, zb + 7.0), Z, 0.38, 3, m=m)
        barra(b, (fx, s * (WC / 2 - 0.2), zb + 5.4), (fx, s * (WC / 2 - 2.6), zb + 7.7), 0.3, 0.3, MAD_V, m=m)
    cilindro(b, (fx, -WC / 2 - 1.2, zb + 7.9), (fx, WC / 2 + 1.2, zb + 7.9), 0.36, 0.36, MAD_ESC, 7, m)
    for f in range(4):  # palha da varanda
        x0, x1 = -LC / 2 - 0.2 - f * 1.35 + 0.4, -LC / 2 - 0.2 - (f + 1) * 1.35 - 0.3
        z0, z1 = zb + 9.0 - f * 0.36, zb + 9.0 - (f + 1) * 0.36 - 0.2
        superficie(b, lambda u, v: Vector((x0 + (x1 - x0) * v - (rng.uniform(-0.25, 0.3) if v > 0.99 else 0), (u - 0.5) * (WC + 2.6), z0 + (z1 - z0) * v + 0.06 * math.sin(u * 60))), 20, 2, lambda u, v: tom(PALHA, 1.0 - 0.2 * v), esp=0.36, m=m, var=0.12)
    for s, y0, y1 in ((-1, -WC / 2, -2.6), (1, 2.6, WC / 2)):  # guarda da varanda com rede estendida e boias
        barra(b, (fx, y0, zb + 3.0), (fx, y1, zb + 3.0), 0.35, 0.3, MAD_V, m=m)
        barra(b, (fx, y0, zb + 0.7), (fx, y1, zb + 0.7), 0.3, 0.25, MAD_V, m=m)
        for k in range(5):
            y = y0 + (y1 - y0) * k / 4
            barra(b, (fx, y, zb), (fx, y, zb + 3.0), 0.22, 0.22, MAD_V, up=Vector((1, 0, 0)), m=m, perfil=QUAD)
    pl = m @ parede((fx - 0.5, 0, zb + 7.7), (-1, 0, 0), giro=2)  # placa
    tabua(b, (-4.4, 0, 0), (4.4, 0, 0), 1.7, 0.25, tom(AZUL, 1.05), m=pl, quebra=(0.5, 0.6), tiras=3)
    letreiro(b, "FAMÍLIA ANZOL", 0.86, (0.95, 0.90, 0.78), pl @ T((0, 0, 0.14)), esp=0.09)
    varrer(b, [(4.9, 0.7, 0.2), (4.9, -0.9, 0.2), (5.3, -1.5, 0.2), (5.9, -1.4, 0.2), (6.1, -0.8, 0.2)], [(0.2, 0.2)] * 4 + [(0.05, 0.05)], FERRO, up=Vector((0, 0, 1)), m=pl)
    for k in range(7):  # boias coloridas penduradas na parede lateral
        q = Vector((-LC / 2 + 0.8 + k * 0.95, -WC / 2 - 0.55, zb + 7.6 - 0.5 * (k % 3)))
        corda_pts(b, [q + Z * 1.0, q], 0.04, m=m)
        torno(b, [(0.06, 0), (0.42, -0.35), (0.48, -0.9), (0.3, -1.5), (0.06, -1.7)], 8, [BOIAS[k % 4], BOIAS[(k + 1) % 4], BOIAS[k % 4], BOIAS[k % 4]], m @ T(q))
    # cadeira de balanço da avó na varanda, com o tricô de rede; chinelos; balde
    cb = m @ T((-LC / 2 - 2.0, 4.4, zb)) @ R(200, "Z")
    for s in (-1, 1):
        varrer(b, [(-1.6, s * 0.75, 0.5), (-0.6, s * 0.75, 0.14), (0.6, s * 0.75, 0.14), (1.6, s * 0.75, 0.5)], (0.2, 0.25), MAD_ESC, m=cb)
        for x in (-0.6, 0.6):
            barra(b, (x, s * 0.75, 0.2), (x, s * 0.75, 1.7), 0.18, 0.18, MAD, up=Vector((1, 0, 0)), m=cb, perfil=QUAD)
        barra(b, (-0.7, s * 0.75, 1.7), (-1.3, s * 0.75, 4.2), 0.2, 0.2, MAD, up=Vector((1, 0, 0)), m=cb, perfil=QUAD)
        barra(b, (-0.8, s * 0.85, 2.7), (0.8, s * 0.85, 2.6), 0.25, 0.16, MAD, m=cb, perfil=QUAD)
    tabua(b, (0.8, 0, 1.75), (-0.8, 0, 1.65), 1.6, 0.2, PANO_VERM, m=cb)
    for k in range(4):
        barra(b, (-0.85 - k * 0.12, -0.75, 2.3 + k * 0.5), (-0.85 - k * 0.12, 0.75, 2.3 + k * 0.5), 0.1, 0.3, MAD, m=cb, perfil=QUAD)
    superficie(b, lambda u, v: Vector((0.3 + 0.9 * u + 0.2, (v - 0.5) * 1.6, 1.95 - 1.7 * max(0, u - 0.35))), 5, 4, tom(CORDA, 1.1), esp=0.05, m=cb, furo=lambda i, j: (i + j) % 2 == 0 and i > 2)
    for k in range(2):
        cubo(b, (-LC / 2 - 1.0 + k * 0.5, -3.3 + k * 0.2, zb + 0.1), (0.9, 0.36, 0.14), PANO_AZUL, m, giro=12 * k)
    lampiao(b, brilho, m @ Vector((fx + 1.2, -4.0, zb + 4.6)), luzes=luzes)
    corda_pts(b, [m @ Vector((fx + 1.2, -4.0, zb + 6.9)), m @ Vector((fx + 1.2, -4.0, zb + 8.0))], 0.05)
    # chaminé de lata torta com chapéu
    ch = m @ Vector((LC / 2 - 2.4, -WC / 2 + 2.2, 0))
    varrer(b, [ch + Z * (zb + 7), ch + Z * (zb + 13.6), ch + Vector((0.4, 0, zb + 15.2)), ch + Vector((0.4, 0, zb + 17))], (0.9, 0.9), FERRUGEM, perfil=redondo(8), up=Vector((1, 0, 0)))
    torno(b, [(1.0, 0), (0.05, 0.7)], 8, FERRO, T(ch + Vector((0.4, 0, zb + 17.4))))
    # ------------------------------------------------------------ interior
    bi = inte
    zf = zb
    # quadro negro com o registro da Rede do Céu
    qd = m @ parede((LC / 2 - 0.3, 1.2, zf + 4.9), (-1, 0, 0), giro=-1.5)
    tabua(bi, (-3.1, 0, 0), (3.1, 0, 0), 4.6, 0.14, (0.16, 0.21, 0.19), m=qd, tiras=1)
    for q in (-2.4, 2.4):
        barra(bi, (-3.3, q, 0.1), (3.3, q, 0.1), 0.26, 0.26, MAD_CL, m=qd, perfil=QUAD, up=Vector((0, 0, 1)))
        barra(bi, (q * 1.33, -2.4, 0.1), (q * 1.33, 2.4, 0.1), 0.26, 0.26, MAD_CL, m=qd, perfil=QUAD, up=Vector((0, 0, 1)))
    letreiro(bi, "CAIU DO CÉU", 0.44, (0.95, 0.84, 0.46), qd @ T((0, 1.85, 0.09)), esp=0.02)
    for k, tx in enumerate(("SEG  3 ATUNS", "TER  1 BAÚ (VAZIO)", "QUA  NADA", "QUI  CAIXA DE PREGO", "SEX  O TIO ZÉ", "SÁB  1 GUARDA-CHUVA", "DOM  1 BOTA. SÓ UMA.")):
        letreiro(bi, tx, 0.27, (0.92, 0.92, 0.86), qd @ T((0, 1.15 - k * 0.5, 0.09)) @ R(rng.uniform(-1.2, 1.2), "Z"), esp=0.02)
    for k in range(3):
        cubo(bi, (-2.2 + k * 0.35, -2.35, 0.26), (0.26, 0.09, 0.09), (0.95, 0.94, 0.9), qd)
    # duas redes de dormir coloridas
    for y, cor in ((4.4, PANO_VERM), (-4.6, AZUL)):
        x0, x1 = -LC / 2 + 0.4, 1.2
        a, c_ = Vector((x0, y, zf + 6.4)), Vector((x1, y, zf + 6.4))
        cilindro(bi, (x1, y, zf), (x1, y, zf + 8.4), 0.3, 0.26, MAD_ESC, 7, m)
        for e, f in ((a, 0.14), (c_, 0.86)):
            for w in (-1.1, -0.4, 0.4, 1.1):
                corda_pts(bi, [e, a.lerp(c_, f) - Z * 1.3 + Vector((0, w, 0))], 0.045, m=m)
        superficie(bi, lambda u, v: a.lerp(c_, 0.14 + 0.72 * u) - Z * (1.3 + 1.7 * math.sin(u * math.pi)) + Vector((0, (v - 0.5) * 2.4, 0.9 * (abs(v - 0.5) * 2) ** 2)), 10, 4,
                   lambda u, v: tom(cor, 1.12 if int(v * 4) % 2 else 0.82), esp=0.08, m=m)
        for s in (-1, 1):  # franjas
            for j in range(9):
                f = 0.18 + j * 0.08
                q = a.lerp(c_, f) - Z * (1.3 + 1.7 * math.sin((f - 0.14) / 0.72 * math.pi) - 0.9) + Vector((0, s * 1.2, 0))
                barra(bi, q, q - Z * 0.6, 0.1, 0.05, tom(cor, 1.1), up=Vector((1, 0, 0)), m=m, perfil=QUAD)
    # fogão de ferro com panela e chaleira, lenha
    fo = m @ T((LC / 2 - 2.4, -WC / 2 + 2.2, zf))
    cubo(bi, (0, 0, 1.7), (2.6, 2.4, 2.0), FERRO, fo)
    cubo(bi, (0, 0, 2.8), (3.0, 2.8, 0.25), tom(FERRO, 1.2), fo)
    for sx in (-1, 1):
        for sy in (-1, 1):
            torno(bi, [(0.12, 0), (0.24, 0.7)], 6, FERRO, fo @ T((sx * 1.0, sy * 0.9, 0)))
    adicionar(brilho, [(-0.6, -0.45, 0), (0.6, -0.45, 0), (0.6, 0.45, 0), (-0.6, 0.45, 0)], [(0, 1, 2, 3)], (1.0, 0.45, 0.14), fo @ parede((-1.32, 0, 1.6), (-1, 0, 0)), fora=False, topo=0)
    for k in range(4):
        barra(bi, (-1.36, -0.5 + k * 0.33, 1.1), (-1.36, -0.5 + k * 0.33, 2.1), 0.08, 0.1, FERRO, up=Vector((-1, 0, 0)), m=fo, perfil=QUAD)
    cilindro(bi, (0.7, 0, 2.9), (0.7, 0, 9.5), 0.4, 0.4, FERRUGEM, 8, fo)
    torno(bi, [(0.62, 0), (0.7, 0.2), (0.7, 0.9), (0.76, 0.95), (0.6, 0.95)], 10, FERRO, fo @ T((-0.5, -0.5, 2.92)))
    torno(bi, [(0.6, 0.85), (0.01, 0.87)], 10, (0.80, 0.44, 0.20), fo @ T((-0.5, -0.5, 2.92)))
    torno(bi, [(0.42, 0), (0.46, 0.4), (0.24, 0.8), (0.06, 0.92)], 9, LATAO, fo @ T((-0.4, 0.75, 2.92)))
    luzes.append(fo @ Vector((-2.4, 0, 2.2)))
    for k in range(6):
        cilindro(bi, (-0.6, 2.0 + (k % 3) * 0.46, 0.25 + (k // 3) * 0.42), (1.2, 2.0 + (k % 3) * 0.46, 0.25 + (k // 3) * 0.42), 0.22, 0.22, MAD_CL, 6, fo)
    # mesa com pratos, peixe na travessa, bancos, vela na garrafa
    me = m @ T((1.6, -0.6, zf)) @ R(6, "Z")
    for k in range(3):
        tabua(bi, (-2.6, -1.1 + k * 1.1, 2.9), (2.6, -1.1 + k * 1.1, 2.9), 1.06, 0.25, tom(MAD_CL, rng.uniform(0.85, 1.05)), m=me, pregos=True)
    for sx in (-1, 1):
        barra(bi, (sx * 2.1, -1.3, 0), (sx * 2.1, 1.1, 2.8), 0.28, 0.35, MAD, m=me, up=Vector((1, 0, 0)))
        barra(bi, (sx * 2.1, 1.3, 0), (sx * 2.1, -1.1, 2.8), 0.28, 0.35, MAD, m=me, up=Vector((1, 0, 0)))
    for sy in (-1, 1):
        tabua(bi, (-2.3, sy * 2.6, 1.7), (2.3, sy * 2.6, 1.7), 1.0, 0.22, MAD, m=me, tiras=2)
        for sx in (-1.8, 1.8):
            barra(bi, (sx, sy * 2.6 - 0.3, 0), (sx, sy * 2.6, 1.6), 0.22, 0.4, MAD_ESC, m=me, up=Vector((1, 0, 0)))
    for x, y in ((-1.6, -1.0), (0.2, -1.05), (-1.5, 1.0), (0.4, 1.0), (1.9, 0.0)):
        torno(bi, [(0.3, 0), (0.52, 0.1), (0.55, 0.14)], 10, rng.choice([(0.90, 0.88, 0.80), (0.52, 0.62, 0.62)]), me @ T((x, y, 3.03)))
    torno(bi, [(0.7, 0), (0.95, 0.12)], 10, ZINCO, me @ T((-0.7, 0, 3.03)) @ E(1.4, 0.8, 1))
    peixe(bi, me @ T((-0.7, 0, 3.32)) @ R(90, "X"), 0.95, (0.74, 0.50, 0.28))
    torno(bi, [(0.24, 0), (0.26, 0.6), (0.09, 0.95), (0.09, 1.2)], 7, (0.24, 0.40, 0.30), me @ T((0.9, 0.1, 3.03)))
    torno(bi, [(0.09, 1.2), (0.08, 1.9)], 6, OSSO, me @ T((0.9, 0.1, 3.03)))
    bola(brilho, me @ Vector((0.9, 0.1, 5.08)), 0.1, (1.0, 0.78, 0.34), lados=5, achata=1.8)
    # caibros com peixe defumado, réstias de alho, cestos, panelas
    for x in (-5.0, 0.0, 5.0):
        barra(bi, (x, -WC / 2 + 0.2, zf + HP - 0.3), (x, WC / 2 - 0.2, zf + HP - 0.3), 0.45, 0.5, MAD_ESC, m=m)
    cilindro(bi, (0.4, 3.6, zf + HP - 0.9), (LC / 2 - 0.4, 3.6, zf + HP - 0.9), 0.1, 0.1, MAD_V, 6, m)
    for k in range(8):
        x = 1.2 + k * 0.92
        corda_pts(bi, [Vector((x, 3.6, zf + HP - 0.9)), Vector((x, 3.6, zf + HP - 1.5))], 0.04, m=m)
        peixe(bi, m @ T((x, 3.6, zf + HP - 2.4)) @ R(-90, "Y") @ R(rng.uniform(-20, 20), "X"), 0.85, rng.choice([(0.66, 0.44, 0.24), (0.58, 0.38, 0.22)]), (0.76, 0.56, 0.32))
    for k in range(6):
        bola(bi, (0.0, -2.8 + 0.1 * (k % 2), zf + HP - 1.0 - k * 0.4), 0.22, (0.94, 0.90, 0.84), m, lados=6)
    # prateleira com potes, livros de maré, concha grande; vara de pescar no canto; mapa de marés
    for z in (1.6, 3.4):
        tabua(bi, (-6.6, WC / 2 - 0.75, zf + z), (-1.6, WC / 2 - 0.75, zf + z), 1.1, 0.2, MAD, m=m, tiras=2)
        x = -6.2
        while x < -2.0:
            c_ = rng.choice([(0.70, 0.46, 0.30), (0.50, 0.58, 0.54), (0.86, 0.80, 0.66), AZUL])
            h_ = rng.uniform(0.6, 1.1)
            torno(bi, [(0.26, 0), (0.36, h_ * 0.4), (0.3, h_ * 0.85), (0.2, h_), (0.26, h_ * 1.08)], 8, c_, m @ T((x, WC / 2 - 0.75, zf + z + 0.1)))
            x += rng.uniform(0.8, 1.1)
    for x in (-6.4, -1.8):
        barra(bi, (x, WC / 2 - 0.75, zf), (x, WC / 2 - 0.75, zf + 3.4), 0.25, 0.9, MAD, up=Vector((0, 1, 0)), m=m, perfil=QUAD)
    for k in range(3):
        cilindro(bi, (LC / 2 - 0.9, WC / 2 - 1.0 - k * 0.4, zf), (LC / 2 - 2.0 - k * 0.3, WC / 2 - 0.6, zf + 8.6), 0.08, 0.04, MAD_CL, 5, m)
    ce = m @ T((5.6, 4.6, zf))
    torno(bi, [(0.9, 0), (1.15, 0.5), (1.25, 1.1), (1.1, 1.1), (1.0, 0.7)], 12, lambda i, k, q: tom(PALHA, 1.1 if (i + k) % 2 else 0.78), ce)
    for k in range(5):
        bola(bi, (math.cos(k * 1.3) * 0.5, math.sin(k * 1.3) * 0.5, 1.0), 0.36, (0.80, 0.52, 0.24), ce, lados=6)
    lampiao(bi, brilho, m @ Vector((-2.6, 0, zf + 5.6)), luzes=luzes)
    corda_pts(bi, [m @ Vector((-2.6, 0, zf + 7.9)), m @ Vector((-2.6, 0, zf + 11))], 0.05)
    # a primeira bota que caiu, guardada como troféu
    to = m @ T((LC / 2 - 1.8, 4.6, zf))
    bota(bi, to @ T((0, 0, 0)))

    # ============================================================ as outras duas cabanas
    b2 = p["CabanasPequenas"]
    ma, za = cabana(b2, inte, brilho, Vector((27, 27, chao(27, 27) - 0.3)), 205, L=11.0, W=9.0, HP=8.0, porta=True, tinta=PANO_VERM)
    mb, zb2 = cabana(b2, inte, brilho, Vector((-9, 36, 0)), 118, L=10.0, W=8.6, HP=7.8, porta=True, cor=MAD, tinta=(0.78, 0.60, 0.28))
    for mm_, zz_, cor in ((ma, za, PANO_VERM), (mb, zb2, AZUL)):  # dentro das pequenas: cama, arca, lampião
        superficie(bi, lambda u, v: Vector((1.0 + u * 3.4, -3.6 + v * 2.6, zz_ + 1.4 + 0.1 * math.sin(u * 12))), 6, 3, lambda u, v: tom(cor, 0.85 + 0.25 * (int(u * 6) % 2)), esp=0.6, m=mm_)
        cubo(bi, (2.7, -2.3, zz_ + 0.6), (3.6, 2.8, 1.0), MAD, mm_)
        bau(bi, mm_ @ T((2.4, 2.6, zz_)) @ R(0, "Z"), aberto=0, cheio=False, esc=0.8)
        lampiao(bi, brilho, mm_ @ Vector((-0.6, 0, zz_ + 5.2)), luzes=luzes)

    # ============================================================ a Rede do Céu
    b = p["RedeDoCeu"]
    rc = Vector((34, -22, 0))
    A, HR = 14.0, 31.0
    cantos = []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = no_chao(rc.x + sx * A, rc.y + sy * A, 0)
        fora = Vector((sx, sy, 0)).normalized()
        tp = Vector((q.x, q.y, HR)) + fora * 3.4
        varrer(b, [q - Z * 2.5, q.lerp(tp, 0.5) + fora * -0.5, tp, tp + (tp - q).normalized() * 3.4], [(1.5, 1.5), (1.3, 1.3), (1.05, 1.05), (0.8, 0.8)], lambda i, k, r_: tom(MAD_V, rng.uniform(0.92, 1.1)), perfil=redondo(8), up=Vector((1, 0, 0)))
        for f in (0.25, 0.5, 0.75):
            amarra(b, q.lerp(tp, f) - fora * 0.5 * math.sin(f * math.pi), tp - q, 0.68, 4)
        torno(b, [(0.55, 0), (0.65, 0.3), (0.2, 0.6)], 8, FERRO, T(tp + (tp - q).normalized() * 3.3) @ eixo_z(tp - q))
        for g in (-24, 24):  # estais com esticador e estaca
            e = R(g, "Z").to_3x3() @ fora
            q2 = no_chao(q.x + e.x * 15, q.y + e.y * 15, 0.3)
            corda(b, tp, q2, queda=1.0, r=0.1, n=8)
            polia(b, q2.lerp(tp, 0.08), giro=math.degrees(math.atan2(e.y, e.x)))
            cilindro(b, q2 - Z * 1.6 - e * 0.4, q2 + Z * 0.9 + e * 0.3, 0.26, 0.2, MAD_ESC, 6)
        for k in range(3):
            a = rng.uniform(0, 6)
            rochedo(b, q + Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, 0)), (1.1, 0.9, 0.8), ROCHA, sub=1)
        polia(b, tp - fora * 1.3 - Z * 0.4, esc=1.4)
        cantos.append(tp - fora * 2.2 - Z * 0.8)
    N = 14
    peso = [(0.42, 0.55, 2.2), (0.63, 0.36, 2.0), (0.30, 0.34, 1.4), (0.66, 0.68, 1.0)]  # onde há carga a rede afunda

    def rede(u, v):
        q = cantos[0].lerp(cantos[1], u).lerp(cantos[3].lerp(cantos[2], u), v)
        z = 8.6 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2) + 1.6 * (math.sin(u * math.pi) + math.sin(v * math.pi)) * (1 if (u in (0, 1) or v in (0, 1)) else 0.4)
        for a, c_, d in peso:
            z += d * math.exp(-((u - a) ** 2 + (v - c_) ** 2) / 0.012)
        return q - Z * z
    for i in range(N + 1):
        grossa = i in (0, N)
        for f in (lambda t, i=i: rede(i / N, t), lambda t, i=i: rede(t, i / N)):
            corda_pts(b, [f(j / N) for j in range(N + 1)], 0.2 if grossa else 0.075, lados=4 if grossa else 3)
    for i in range(1, N):  # nós
        for j in range(1, N):
            if (i + j) % 2 == 0:
                bola(b, rede(i / N, j / N), 0.13, tom(CORDA, 0.8), lados=4)
    for i in range(0, N + 1, 2):  # boias de cortiça na borda
        for u, v in ((i / N, 0), (i / N, 1), (0, i / N), (1, i / N)):
            torno(b, [(0.2, -0.3), (0.38, -0.2), (0.38, 0.2), (0.2, 0.3)], 7, BOIAS[i // 2 % 4], T(rede(u, v)))
    # o que caiu hoje
    c_ = p["CaiuDoCeu"]
    q = rede(0.42, 0.55)
    bau(c_, T(q + Z * 0.5) @ R(35, "Z") @ R(14, "X"), aberto=110, cheio=False, esc=1.2)
    q = rede(0.63, 0.36)
    peixe(c_, T(q + Z * 1.6) @ R(-30, "Z") @ R(8, "Y"), 3.4, (0.32, 0.44, 0.56))
    q = rede(0.30, 0.34)
    bota(c_, T(q + Z * 0.1) @ R(60, "Z") @ R(18, "Y"))
    q = rede(0.66, 0.68)  # guarda-chuva aberto
    gm = T(q + Z * 0.8) @ R(50, "Y") @ R(40, "Z")
    for k in range(8):
        a0, a1 = k / 8 * math.tau, (k + 1) / 8 * math.tau
        superficie(c_, lambda u, v: Vector((math.cos(a0 + (a1 - a0) * u) * 2.2 * v, math.sin(a0 + (a1 - a0) * u) * 2.2 * v, 1.5 * (1 - v * v) + (0.16 if u in (0, 1) else 0))), 2, 4, PANO_VERM if k % 2 else OSSO, esp=0.06, m=gm)
    cilindro(c_, (0, 0, -2.0), (0, 0, 1.9), 0.07, 0.07, MAD, 5, gm)
    varrer(c_, [(0, 0, -2.0), (0, 0, -2.5), (0.35, 0, -2.6), (0.5, 0, -2.2)], (0.16, 0.16), MAD_ESC, up=Vector((0, 1, 0)), m=gm)
    caixote(c_, T(rede(0.52, 0.78) + Z * 1.1) @ R(20, "Z") @ R(-16, "Y"), 2.2, texto="PREGO")
    for u, v in ((0.5, 0.42), (0.36, 0.7), (0.74, 0.5), (0.55, 0.6)):
        peixe(c_, T(rede(u, v) + Z * 0.4) @ R(rng.uniform(0, 360), "Z") @ R(70, "X"), rng.uniform(0.9, 1.3), rng.choice([(0.86, 0.56, 0.28), (0.56, 0.66, 0.74)]))
    # torre de vigia com escada ao lado da rede: plataforma, luneta, sino e placa
    tb = p["Vigia"]
    vg = no_chao(rc.x - A - 9.5, rc.y + 3)
    ZV = 24.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            cilindro(tb, vg + Vector((sx * 3.4, sy * 3.4, -2)), vg + Vector((sx * 2.4, sy * 2.4, ZV)), 0.45, 0.36, MAD_V, 7)
    for k in range(3):
        f0, f1 = k / 3, (k + 1) / 3
        w0, w1 = 3.4 - f0, 3.4 - f1
        for g in range(4):
            r_ = T(vg) @ R(90 * g, "Z")
            barra(tb, (w0, -w0, ZV * f0 + 0.5), (w1, w1, ZV * f1), 0.28, 0.28, MAD_V, m=r_)
            barra(tb, (w1, -w1 - 0.3, ZV * f1), (w1, w1 + 0.3, ZV * f1), 0.4, 0.45, MAD_ESC, m=r_)
            amarra(tb, (w1, w1, ZV * f1), Z, 0.42, 3, m=r_)
    y = -3.8
    while y < 3.8:
        tabua(tb, vg + Vector((-3.8, y + 0.55, ZV + 0.4)), vg + Vector((3.8, y + 0.55, ZV + 0.4)), 1.03, 0.3, tom(MAD_CL, rng.uniform(0.8, 1.0)), quebra=(0.25, 0.25), pregos=True)
        y += 1.1
    for g in range(4):
        r_ = T(vg + Z * (ZV + 0.5)) @ R(90 * g, "Z")
        cilindro(tb, (3.5, 3.5, -0.3), (3.5, 3.5, 9.5), 0.24, 0.2, MAD_V, 6, r_)
        if g != 2:
            for z in (1.6, 3.2):
                barra(tb, (3.5, -3.5, z), (3.5, 3.5, z), 0.26, 0.26, MAD_V, m=r_)
    tm = T(vg + Z * (ZV + 9.6))
    telhado(tb, tm, 7.0, 7.0, 0.0, 2.8, beiral=1.0, filas=4)
    for s in (-1.1, 1.1):  # escada do lado oeste
        cilindro(tb, vg + Vector((-5.6, s, -0.6)), vg + Vector((-3.7, s, ZV + 4.0)), 0.2, 0.18, MAD_V, 6)
    for k in range(17):
        f = (k + 0.7) / 19.5
        x = -5.6 + 1.9 * f
        cilindro(tb, vg + Vector((x, -1.3, (ZV + 4.6) * f)), vg + Vector((x, 1.3, (ZV + 4.6) * f)), 0.13, 0.13, MAD_CL, 6)
    lampiao(tb, brilho, vg + Vector((0, 0, ZV + 6.2)), luzes=luzes)
    corda_pts(tb, [vg + Vector((0, 0, ZV + 8.4)), vg + Vector((0, 0, ZV + 12))], 0.05)
    torno(tb, [(0.05, 0.9), (0.38, 0.82), (0.5, 0.4), (0.62, 0.05), (0.85, -0.25), (0.78, -0.25), (0.5, 0.1)], 10, LATAO, T(vg + Vector((2.6, -2.6, ZV + 7.6))))
    corda_pts(tb, [vg + Vector((2.6, -2.6, ZV + 8.4)), vg + Vector((2.6, -2.6, ZV + 10.4))], 0.05)
    pl = parede(vg + Vector((-3.6, -5.2, 6.4)), (-1, -0.6, 0), giro=-4)
    tabua(tb, (-3.0, 0, 0), (3.0, 0, 0), 2.6, 0.22, MAD_CL, m=pl, quebra=(0.4, 0.5), tiras=3)
    letreiro(tb, "REDE DO CÉU", 0.66, (0.16, 0.12, 0.10), pl @ T((0, 0.45, 0.12)), esp=0.05)
    letreiro(tb, "OLHE PARA CIMA", 0.4, PANO_VERM, pl @ T((0, -0.55, 0.12)), esp=0.05)
    cilindro(tb, pl @ Vector((0, -6.4, -0.25)), pl @ Vector((0, 1.5, -0.25)), 0.26, 0.22, MAD_V, 7)
    superficie(tb, lambda u, v: vg + Vector((3.7 + u * 5.5, -3.4 + 0.5 * math.sin(u * 6), ZV + 9.6 - v * 2.4 - u * 0.5)), 7, 3, lambda u, v: OSSO if v > 0.35 and v < 0.7 else AZUL, esp=0.08, furo=lambda i, j: i == 6 and j != 1)

    # ============================================================ trabalho: varais, defumadouro, barcos, redes
    b = p["Trabalho"]
    for k in range(3):
        vm = T(no_chao(-20 + k * 1.0, -8 - k * 6.4)) @ R(8 + k * 3, "Z")
        for s in (-1, 1):
            for dx in (-1, 1):
                cilindro(b, (s * 6.4, dx * 1.3, -0.5), (s * 6.2, -dx * 0.25, 6.2), 0.2, 0.16, MAD_V, 6, vm)
            amarra(b, (s * 6.2, 0, 5.5), Z, 0.24, 3, m=vm)
        for dz in (5.5, 3.7):
            cilindro(b, (-7.0, 0, dz), (7.0, 0, dz), 0.13, 0.13, MAD_V, 6, vm)
            for i in range(10):
                x = -5.4 + i * 1.2 + rng.uniform(-0.15, 0.15)
                if rng.random() < 0.1:
                    continue
                corda_pts(b, [Vector((x, 0, dz)), Vector((x, 0, dz - 0.35))], 0.035, m=vm, lados=3)
                peixe(b, vm @ T((x, 0, dz - 1.05)) @ R(-90, "Y") @ R(rng.uniform(-25, 25), "X"), rng.uniform(0.52, 0.66), rng.choice([(0.72, 0.60, 0.42), (0.66, 0.50, 0.34), (0.60, 0.64, 0.68)]), (0.86, 0.78, 0.60))
    # defumadouro: pedra em fiadas, porta de ferro acesa, telhado de tábua com lanternim e fumaça
    d_ = p["Defumadouro"]
    dm = T(no_chao(-24, 23)) @ R(-25, "Z")
    for fi in range(5):
        n = 5
        for g in range(4):
            r_ = dm @ R(g * 90, "Z")
            for i in range(n):
                y = -3.6 + (i + 0.5 * (fi % 2)) * 1.6 + 0.2
                if y > 3.4:
                    continue
                if g == 2 and abs(y) < 1.2 and fi < 3:
                    continue
                varrer(d_, [(3.6, y - 0.76, 0.75 + fi * 1.42), (3.6, y + 0.76, 0.75 + fi * 1.42)], (1.5, 1.34), tom(PEDRA_RUINA, rng.uniform(0.62, 0.9)), m=r_, jit=0.09)
    for s in (-1, 1):
        for k in range(5):
            d0 = k * 1.1
            tabua(d_, (-5.0, s * (0.5 + d0), 11.2 - d0 * 0.66), (5.0, s * (0.5 + d0), 11.2 - d0 * 0.66), 1.3, 0.22, tom(rng.choice([MAD_V, MAD, FERRUGEM]), rng.uniform(0.8, 1.05)), up=Vector((0, s * 0.55, 0.83)), m=dm, quebra=(0.3, 0.3))
        for y in range(4):  # empenas de tábua
            tabua(d_, (s * 3.6, -2.4 + y * 1.6, 7.2), (s * 3.6, -2.4 + y * 1.6, 11.0 - abs(-2.4 + y * 1.6) * 0.66), 1.5, 0.25, tom(MAD, 0.8), up=Vector((s, 0, 0)), m=dm)
    cubo(d_, (0, 0, 11.7), (4.4, 1.6, 0.3), MAD_ESC, dm)
    for x in (-1.8, 1.8):
        barra(d_, (x, 0, 10.8), (x, 0, 12.6), 0.3, 1.2, MAD_ESC, up=Vector((1, 0, 0)), m=dm)
    tabua(d_, (-2.6, -0.6, 12.9), (2.6, -0.6, 12.9), 1.4, 0.2, MAD, up=Vector((0, -0.4, 1)), m=dm)
    tabua(d_, (-2.6, 0.6, 12.9), (2.6, 0.6, 12.9), 1.4, 0.2, MAD, up=Vector((0, 0.4, 1)), m=dm)
    adicionar(brilho, [(-1.1, -1.9, 0), (1.1, -1.9, 0), (1.1, 1.9, 0), (-1.1, 1.9, 0)], [(0, 1, 2, 3)], (1.0, 0.42, 0.14), dm @ parede((-3.2, 0, 2.1), (-1, 0, 0)), fora=False, topo=0)
    luzes.append(dm @ Vector((-6.0, 0, 2.6)))
    dob = dm @ T((-4.4, -1.4, 0.2)) @ R(-70, "Z")
    for k in range(2):
        tabua(d_, (0, 0.6 + k * 1.15, 0), (0, 0.6 + k * 1.15, 3.8), 1.1, 0.2, FERRUGEM, up=Vector((-1, 0, 0)), m=dob)
    for k in range(6):  # fumaça estilizada em novelos
        q = dm @ Vector((0.6 + k * 0.9 + 0.15 * k * k, 0.6 * math.sin(k * 1.4), 13.8 + k * 2.2))
        rochedo(p["PreviaFumaca"], q, (0.9 + k * 0.36, 0.8 + k * 0.32, 0.7 + k * 0.28), (0.86, 0.85, 0.82), sub=2, planos=0)
    for k in range(9):  # lenha empilhada
        cilindro(d_, dm @ Vector((-1.8 + (k % 5) * 0.8 + 0.4 * (k // 5), 5.2, 0.4 + (k // 5) * 0.72)), dm @ Vector((-1.8 + (k % 5) * 0.8 + 0.4 * (k // 5), 8.2, 0.4 + (k // 5) * 0.72)), 0.38, 0.38, lambda i, kk, q: tom(MAD, rng.uniform(0.9, 1.3)), 7)
    # barcos: um na areia, um virado no cavalete sendo calafetado, um na água
    bc = p["Barcos"]
    bote(bc, T(no_chao(-37, 6, 0.1)) @ R(168, "Z") @ R(7, "X"), None, None, comp=18, larg=6.2, cor=MAD_CL, faixa=AZUL)
    bote(bc, T(no_chao(-30, -33, 7.0)) @ R(24, "Z") @ R(180, "X"), None, None, comp=15, larg=5.4, cor=MAD_V, faixa=(0.80, 0.62, 0.28), remos=False)
    cv = T(no_chao(-30, -33)) @ R(24, "Z")
    for s in (-1, 1):
        for q in (-1, 1):
            cilindro(bc, (s * 4, q * 2.4, -0.4), (s * 4, q * 0.8, 4.2), 0.2, 0.18, MAD_V, 6, cv)
        barra(bc, (s * 4, -2.9, 4.0), (s * 4, 2.9, 4.0), 0.5, 0.5, MAD_V, m=cv)
    pc = no_chao(-24, -37)  # caldeirão de piche, trincha e estopa
    fogueira(bc, brilho, pc, luzes, r=1.3)
    torno(bc, [(0.5, 0), (0.85, 0.4), (0.85, 1.2), (0.95, 1.3), (0.75, 1.3), (0.7, 1.0)], 10, FERRO, T(pc + Z * 1.4))
    torno(bc, [(0.72, 1.05), (0.01, 1.07)], 10, FULIGEM, T(pc + Z * 1.4))
    cilindro(bc, pc + Vector((0.3, 0, 2.4)), pc + Vector((1.5, 0.5, 5.0)), 0.09, 0.08, MAD_CL, 5)
    bote(bc, T((-66, 12, MAR - 0.7)) @ R(14, "Z"), brilho, luzes, comp=16, larg=5.6, cor=MAD_CL, faixa=PANO_VERM)
    # quadro de remendar rede, com a rede rasgada e a agulha
    qr = T(no_chao(-14, -31)) @ R(-10, "Z")
    for s in (-1, 1):
        cilindro(b, (s * 5.5, 0, -0.6), (s * 5.5, 0, 7.4), 0.28, 0.22, MAD_V, 7, qr)
        cilindro(b, (s * 5.5, 0, 5.0), (s * 5.5, 3.2, -0.2), 0.16, 0.16, MAD_V, 6, qr)
    cilindro(b, (-6.4, 0, 6.9), (6.4, 0, 6.9), 0.2, 0.2, MAD_V, 6, qr)
    ni, nj = 16, 10

    def rq(i, j):
        return Vector(((i / ni - 0.5) * 10.4, 0.5 * math.sin(i * 0.5) * j / nj, 6.7 - j * 0.6 - 0.3 * math.sin(i / ni * math.pi) * (j / nj)))
    fr = {(6, 5), (7, 5), (7, 6), (8, 6), (8, 5), (9, 6), (8, 7)}
    for i in range(ni):
        for j in range(nj):
            if (i, j) in fr:
                continue
            corda_pts(b, [rq(i, j), rq(i + 1, j + 1)], 0.04, m=qr, lados=3)
            corda_pts(b, [rq(i + 1, j), rq(i, j + 1)], 0.04, m=qr, lados=3)
    for i in range(0, ni + 1, 2):
        torno(b, [(0.16, -0.26), (0.3, -0.16), (0.3, 0.16), (0.16, 0.26)], 6, BOIAS[i // 2 % 4], qr @ T(rq(i, 0)) @ R(90, "Y"))
    cilindro(b, (0.6, -2.2, 0), (0.6, -2.2, 1.6), 0.75, 0.7, MAD_CL, 9, qr)  # toco de sentar
    rolo(b, (2.4, -2.0, 0.05), 0.9, 4, m=qr)
    b = p["Quintal"]
    # covos de vime empilhados
    for k, (dx, dy, dz) in enumerate(((0, 0, 0), (2.5, 0.2, 0), (5.0, -0.1, 0), (1.2, 0, 2.05), (3.8, 0.1, 2.05), (2.5, 0, 4.1))):
        cm = T(no_chao(8 + dx, -14 + dy, 1.05 + dz)) @ R(90 + rng.uniform(-6, 6), "Z") @ R(90, "X")
        for z in (-1.2, -0.4, 0.4, 1.2):
            aro(b, 1.0, 0.07, PALHA, cm @ T((0, 0, z)), n1=12, n2=3)
        for q in range(12):
            a = q / 12 * math.tau
            barra(b, (math.cos(a), math.sin(a), -1.25), (math.cos(a), math.sin(a), 1.25), 0.06, 0.06, tom(PALHA, 0.85), up=Vector((1, 0.1, 0)), m=cm, perfil=QUAD)
        if k in (0, 4):
            caranguejo(b, no_chao(8 + dx, -14 + dy, 0.2 + dz), 90, 0.75)
    # fogueira com bancos, violão, espeto de peixe; mesa de limpar peixe com balança; barris de sal
    fg = no_chao(12, -3.5)
    fogueira(b, brilho, fg, luzes, r=1.7)
    for s in (-1, 1):
        cilindro(b, fg + Vector((s * 2.0, 0, -0.3)), fg + Vector((s * 2.0, 0, 2.7)), 0.13, 0.1, MAD_V, 5)
    cilindro(b, fg + Vector((-2.4, 0, 2.6)), fg + Vector((2.4, 0, 2.6)), 0.07, 0.07, FERRO, 5)
    for x in (-0.9, 0.3, 1.2):
        peixe(b, T(fg + Vector((x, 0, 2.6))) @ R(90, "Z"), 0.6, (0.74, 0.48, 0.24))
    for a in (0.9, 2.6, 4.6):
        q = fg + Vector((math.cos(a) * 5.0, math.sin(a) * 5.0, 0))
        d = Vector((-math.sin(a), math.cos(a), 0)) * 2.2
        varrer(b, [q - d + Z * 0.6, q + Z * 0.66, q + d + Z * 0.6], [(1.35, 1.2), (1.45, 1.3), (1.3, 1.2)], lambda i, k, r_: tom(MAD_V, rng.uniform(0.8, 1.05)), perfil=redondo(8), jit=0.05)
    vi = T(fg + Vector((math.cos(2.6) * 5.0 + 0.4, math.sin(2.6) * 5.0, 1.5))) @ R(60, "Z") @ R(-62, "Y")  # violão encostado
    torno(b, [(1.0, -0.22), (1.05, 0), (1.0, 0.22)], 12, (0.72, 0.44, 0.22), vi @ E(1.0, 0.95, 1))
    torno(b, [(0.72, -0.22), (0.76, 0), (0.72, 0.22)], 12, (0.72, 0.44, 0.22), vi @ T((1.15, 0, 0)))
    torno(b, [(0.3, 0.22), (0.3, 0.25)], 9, FULIGEM, vi @ T((0.7, 0, 0)))
    barra(b, (1.6, 0, 0.18), (4.0, 0, 0.12), 0.32, 0.16, MAD_ESC, m=vi)
    barra(b, (4.0, 0, 0.12), (4.7, 0, 0.0), 0.5, 0.14, MAD_ESC, m=vi)
    ml = T(no_chao(-4, -17)) @ R(14, "Z")
    for k in range(3):
        tabua(b, (-3.0, -0.9 + k * 0.95, 3.0), (3.0, -0.9 + k * 0.95, 3.0), 0.9, 0.25, tom(OSSO, rng.uniform(0.78, 0.92)), m=ml, pregos=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            barra(b, (sx * 2.6, sy * 0.9, -0.3), (sx * 2.4, sy * 0.8, 2.9), 0.32, 0.32, MAD_V, up=Vector((1, 0, 0)), m=ml)
    for k in range(3):
        peixe(b, ml @ T((-1.6 + k * 1.3, 0.1 * k, 3.3)) @ R(86, "Z") @ R(90, "X"), 0.75, rng.choice([(0.86, 0.56, 0.30), (0.56, 0.66, 0.74)]))
    superficie(b, lambda u, v: Vector((1.9 + v * 0.35, -0.4 + u * 1.0, 3.2)), 2, 1, ZINCO, esp=0.04, m=ml)
    barra(b, (2.05, -0.9, 3.22), (2.05, -0.4, 3.22), 0.16, 0.12, MAD_ESC, m=ml, perfil=QUAD)
    cilindro(b, (3.6, 0, -0.4), (3.6, 0, 7.0), 0.22, 0.18, MAD_V, 6, ml)  # balança de pescador
    barra(b, (3.6, 0, 6.8), (1.4, 0, 6.8), 0.22, 0.22, MAD_V, m=ml)
    torno(b, [(0.5, -0.1), (0.5, 0.1)], 12, LATAO, ml @ T((1.6, 0, 5.9)) @ R(90, "X"))
    corrente(b, [ml @ Vector((1.6, 0, 5.4)), ml @ Vector((1.6, 0, 4.4))], 0.16, FERRO)
    torno(b, [(0.1, 0), (0.7, 0.2), (0.75, 0.3)], 10, LATAO, ml @ T((1.6, 0, 4.0)))
    for x, y, e, ch in ((-8.6, -12.6, 0.9, (0.94, 0.94, 0.92)), (-10.4, -14.4, 0.8, None), (20, 9, 1.0, (0.30, 0.44, 0.50)), (22.4, 7.6, 0.85, None)):
        barril(b, T(no_chao(x, y)), cor=rng.choice([MAD_CL, MAD_V]), esc=e, cheio=ch)
    caixote(b, T(no_chao(16.4, -9.0, 1.15)) @ R(14, "Z"), 2.4, texto="SAL")
    caixote(b, T(no_chao(18.8, -10.4, 1.05)) @ R(-20, "Z"), 2.2)
    # varal de roupa entre as cabanas, com o casaco do tio Zé (de capitão do mar de cima)
    a_, c2 = m @ Vector((LC / 2 + 0.4, WC / 2, zb + 6.6)), ma @ Vector((-4.6, 4.4, za + 5.8))
    corda(b, a_, c2, queda=1.2, r=0.08, n=10)
    for k, (cor, w, h) in enumerate(((OSSO, 1.8, 2.3), (AZUL, 2.6, 3.4), (PANO_VERM, 1.3, 1.8))):
        f = 0.26 + k * 0.23
        q = a_.lerp(c2, f) - Z * math.sin(f * math.pi) * 1.2
        d = (c2 - a_).normalized()
        n_ = Vector((-d.y, d.x, 0))
        superficie(b, lambda u, v: q + d * (u - 0.5) * w * (1 + 0.25 * v) - Z * v * h + n_ * 0.35 * math.sin(v * 3 + u * 3 + k), 4, 4, cor, esp=0.09)
        if k == 1:  # mangas e galões do casaco
            for s in (-1, 1):
                varrer(b, [q + d * s * 1.2 - Z * 0.2, q + d * s * 1.9 - Z * 1.4, q + d * s * 2.0 - Z * 2.6], [(0.8, 0.5), (0.75, 0.45), (0.7, 0.4)], AZUL, up=n_, perfil=redondo(6))
                varrer(b, [q + d * s * 0.9 - Z * 0.02, q + d * s * 1.5 - Z * 0.1], (0.6, 0.2), LATAO)
                for j in range(4):
                    bola(b, q + d * s * 0.35 - Z * (0.8 + j * 0.6) - n_ * 0.32, 0.1, LATAO, lados=5)
    # píer curto
    b = p["Pier"]
    x = -44.0
    while x > -72:
        tabua(b, (x, -3.0 + rng.uniform(-0.2, 0.2), 1.9), (x, 3.0 + rng.uniform(-0.2, 0.2), 1.9), 1.15, 0.3, tom(rng.choice([MAD_V, MAD_CL, MAD]), rng.uniform(0.8, 1.05)), quebra=(0.15, 0.15), pregos=True)
        x -= 1.24 if rng.random() > 0.08 else 2.5
    for x in (-45, -54, -63, -71):
        for s in (-1, 1):
            alt = 4.6 if x in (-54, -71) else 2.6
            cilindro(b, (x, s * 2.7, chao(x, s * 2.7) - 2), (x, s * 2.7, alt), 0.5, 0.42, lambda i, k, q: MAD_V, 8)
            torno(b, [(0.56, 0), (0.6, 0.6), (0.52, 1.2)], 8, ALGA, T((x, s * 2.7, MAR - 0.3)))
            cracas(b, (x, s * 2.7 - s * 0.5, MAR + 1.1), (0, -s, 0), 4, 0.35)
        barra(b, (x, -3.1, 1.5), (x, 3.1, 1.5), 0.5, 0.6, MAD_ESC)
    for s in (-1, 1):
        barra(b, (-43.5, s * 2.4, 1.5), (-72, s * 2.4, 1.5), 0.45, 0.45, MAD_ESC)
    lampiao(b, brilho, (-71, -2.7, 4.7), luzes=luzes)
    luzes[-1] = Vector((-69.6, -1.4, 6.0))
    corda(b, (-63, 2.7, 2.4), (-60, 10.4, MAR + 2.6), queda=0.5)
    amarra(b, (-63, 2.7, 2.0), Z, 0.46, 3)
    rolo(b, (-57, -1.8, 2.1), 0.9, 4)
    caixote(b, T((-49, 1.6, 3.1)) @ R(12, "Z"), 2.2, texto="ISCA")
    cilindro(b, (-70.4, 2.2, 2.0), (-77, 4.0, 6.6), 0.1, 0.04, MAD_CL, 5)  # vara de pescar armada
    corda_pts(b, [Vector((-77, 4.0, 6.6)), Vector((-78.4, 4.4, MAR))], 0.03, (0.92, 0.92, 0.9), lados=3)
    torno(b, [(0.05, 0.4), (0.26, 0), (0.05, -0.4)], 6, [PANO_VERM, OSSO], T((-78.4, 4.4, MAR + 0.2)))
    # ============================================================ praia
    b = p["Praia"]
    for x, y, h_, inc, g in ((56, 34, 25, 7, 3.4), (62, 24, 20, 6, 3.0), (54, 52, 22, 8, 4.0), (60, -46, 26, 8, 2.6), (-20, 56, 22, 6, 4.4), (68, -30, 19, 6, 2.0)):
        palmeira(b, no_chao(x, y, -0.4), h_, inc, g)
    for k in range(58):
        x, y = rng.uniform(26, 78), rng.uniform(-60, 60)
        if math.hypot(x - rc.x, y - rc.y) > 23 and math.hypot(x - 27, y - 27) > 11:
            capim(b, no_chao(x, y, -0.1), rng.uniform(1.6, 3.2), 7)
    for k in range(34):
        y = rng.uniform(-62, 62)
        x = -34.0
        while chao(x, y) > MAR + 0.8 and x > -110:
            x -= 1
        q = no_chao(x + rng.uniform(0, 3), y, 0.06)
        t_ = rng.random()
        if t_ < 0.45:
            alga(b, q, Vector((0.1, 1, 0)), rng.uniform(1.6, 3.4), 0.6, cai=0)
        elif t_ < 0.75:
            concha(b, q + Z * 0.1, rng.uniform(0.3, 0.5), rng.uniform(0, 360))
        else:
            estrela(b, q, rng.uniform(0.5, 0.8), giro=rng.uniform(0, 6))
    for x, y, g in ((-32, -14, 100), (-40, -24, 200), (-28, 38, 60)):
        caranguejo(b, no_chao(x, y), g, 1.1)
    gaivota(b, Vector((-71, 2.7, 4.6)), 200)
    gaivota(b, Vector((-54, -2.7, 4.6)), 120)
    gaivota(b, no_chao(-6.4, -19.4), 40)
    for q, g in ((Vector((20, -30, 44)), 60), (Vector((-30, 10, 30)), 200), (Vector((44, -8, 40)), 20)):
        gaivota(b, q, g, voando=True)
    for k in range(6):
        x, y = rng.uniform(-60, -40), rng.choice((-1, 1)) * rng.uniform(34, 60)
        rochedo(b, no_chao(x, y, -0.5), (rng.uniform(2.5, 5), rng.uniform(2.5, 4), rng.uniform(2, 3.6)), ROCHA_ESC, mare=MAR, estratos=5)
    mar(p, MAR)
    return dict(titulo="Acampamento da família Anzol", historia=HIST,
                medidas="praia com 3 cabanas (a maior 17 x 12,5), Rede do Céu de 28 x 28 a 31 de altura, torre de vigia e píer de 28",
                porta="as três cabanas abrem: porta 4,7 x 7,5 studs; escada até a torre de vigia (24 de altura)",
                interior="cabana grande: quadro do que caiu do céu, redes de dormir, fogão, mesa posta, peixe defumado e a bota de troféu",
                cam=dict(frente=((-70, -78, 37), (6, -3, 12)), tras=((26, 104, 42), (6, -4, 11)), detalhe=((29, -66, 38), (33, -22, 22)),
                         quintal=((-30, -46, 13), (-2, -4, 4.5)), dentro=(tuple(m @ Vector((-LC / 2 + 1.0, 1.4, zf + 6.6))), tuple(m @ Vector((LC / 2, 0.2, zf + 3.7))))),
                lentes=dict(frente=30, tras=28, detalhe=30, dentro=17, quintal=26),
                nomes_vistas=dict(detalhe="a Rede do Céu e o que caiu hoje", quintal="varais, barcos e a rede para remendar", dentro="a cabana grande e o quadro"),
                corte=None, chao=None, boneco=tuple(no_chao(-12, -10)))


def bota(bm, m):
    C = (0.30, 0.20, 0.13)
    varrer(bm, [(-0.1, 0, 0.35), (-0.05, 0, 1.0), (0, 0, 1.8), (-0.05, 0, 2.5)], [(0.95, 0.95), (0.85, 0.9), (1.0, 1.05), (1.15, 1.2)], C, perfil=redondo(9), up=Vector((1, 0, 0)), m=m)
    varrer(bm, [(-0.55, 0, 0.42), (0.2, 0, 0.45), (1.0, 0, 0.36), (1.45, 0, 0.3)], [(0.8, 0.6), (0.95, 0.75), (0.95, 0.55), (0.55, 0.35)], C, perfil=redondo(8), m=m)
    varrer(bm, [(-0.6, 0, 0.08), (0.4, 0, 0.08), (1.45, 0, 0.08)], [(0.8, 0.16), (0.95, 0.16), (0.6, 0.16)], MAD_ESC, m=m)
    cubo(bm, (-0.4, 0, 0.02), (0.55, 0.8, 0.3), MAD_ESC, m)
    torno(bm, [(0.62, 2.3), (0.68, 2.36), (0.66, 2.75), (0.5, 2.75), (0.46, 2.4)], 10, tom(C, 1.5), m @ T((-0.05, 0, 0)))
    aro(bm, 0.56, 0.07, tom(C, 0.6), m @ T((0, 0, 0.95)), n1=10)
    cubo(bm, (0.55, 0, 0.95), (0.12, 0.34, 0.3), LATAO, m)
