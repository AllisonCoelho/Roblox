"""Marcos de fora da ilha Sucata (farol, montanha, lago...), modelados à parte e contando uma história.

Padrão: piratas/docs/ESTRUTURAS.md. Cada marco tem um parágrafo de história, e cada detalhe
serve a ele. As fichas vão para docs/mockups/estruturas/ e os FBX para assets/roblox/estruturas/.

Uso:  <python com bpy> estruturas_marcos.py [--so=farol,espinhaco,lagoa] [--sem-render]
"""
import json
import math
import os
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import estruturas_porto as ep  # noqa: E402  (traz gerar_sucata, o kit e as ferramentas)

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

gs, kit = ep.gs, ep.kit
T, R, S, por = gs.T, gs.R, gs.S, gs.por
viga, caixa, cilindro, toro, anel, faixa, tom = ep.viga, ep.caixa, ep.cilindro, ep.toro, ep.anel, ep.faixa, ep.tom
Z = Vector((0, 0, 1))
rng = random.Random(23)
ep.rng = rng  # as ferramentas usam o rng do módulo delas

MAD, MAD_CL, MAD_V, MAD_ESC, MAD_NOVA = ep.MAD, ep.MAD_CL, ep.MAD_V, ep.MAD_ESC, ep.MAD_NOVA
FERRO, FERRUGEM, LATAO, ZINCO = ep.FERRO, ep.FERRUGEM, ep.LATAO, ep.ZINCO
PANO, PANO_VERM, PANO_AZUL, CORDA, PAPEL, VIDRO = ep.PANO, ep.PANO_VERM, ep.PANO_AZUL, ep.CORDA, ep.PAPEL, ep.VIDRO
PEDRA_RUINA = gs.PEDRA_RUINA
PEDRA_AZUL = gs.PEDRA_AZUL
ROCHA, ROCHA_ESC = gs.ROCHA, gs.ROCHA_ESC
ARENITO = (0.70, 0.60, 0.48)
OSSO = (0.88, 0.84, 0.72)
OSSO_VELHO = (0.74, 0.70, 0.58)
MUSGO = (0.30, 0.46, 0.24)
COBRE = (0.36, 0.56, 0.48)
LODO = (0.36, 0.40, 0.28)
JUNCO = (0.46, 0.56, 0.30)
ARDOSIA = (0.30, 0.32, 0.36)


def ang_dist(a, b):
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


def pedra(bm, c, tam, cor, achatar=0.7, alongar=1.0, giro=None, chanfro=0.15):
    """Rocha lapidada de qualquer cor (o fazer_rocha do kit só faz cinza)."""
    pts = []
    for _ in range(14):
        v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 1)))
        v.normalize()
        pts.append((v.x * tam * alongar * rng.uniform(0.7, 1.05), v.y * tam * rng.uniform(0.65, 1.0), v.z * tam * achatar * rng.uniform(0.7, 1.0)))
    pts += [(tam * alongar * 0.8, tam * 0.5, -tam * 0.1), (-tam * alongar * 0.8, tam * 0.45, -tam * 0.1), (0, -tam * 0.8, -tam * 0.1)]
    b = kit.casco(pts, cor, rng.uniform(0.86, 1.04), chanfro=min(chanfro, tam * 0.05))
    por(bm, b, T(c) @ R(giro if giro is not None else rng.uniform(0, 360), "Z"))


def marco(bm, c, alt=4.0, cor=ROCHA_ESC):
    """Pilha de pedras de trilha."""
    z = c[2]
    for k in range(int(alt / 1.1)):
        t = 1.6 - k * 0.22
        pedra(bm, (c[0] + rng.uniform(-0.2, 0.2), c[1] + rng.uniform(-0.2, 0.2), z + t * 0.3), t, tom(cor, rng.uniform(0.9, 1.15)), achatar=0.45)
        z += t * 0.55


def corrimao_corda(bm, pts, alt=3.2, cor=MAD):
    """Postes de madeira com corda caída entre eles."""
    for p in pts:
        viga(bm, p, p + Z * alt, 0.4, 0.4, cor, chanfro=0.06)
    for a, b in zip(pts, pts[1:]):
        m = (a + b) / 2 + Z * (alt - 0.9)
        viga(bm, a + Z * (alt - 0.3), m, 0.12, 0.12, CORDA, chanfro=0)
        viga(bm, m, b + Z * (alt - 0.3), 0.12, 0.12, CORDA, chanfro=0)


# ============================================================ 1. Farol da Vela Acesa

HIST_FAROL = ("O Farol da Vela Acesa foi erguido com pedras arrancadas da Cidade Afogada: dá para ver blocos azuis "
              "e um pedaço de coluna no meio do cinza. Numa noite de tempestade o faroleiro Bento subiu a escada em "
              "espiral para acender a luz e nunca mais desceu. O casaco dele ainda está no gancho e o diário está aberto "
              "na última página. A cama lá embaixo está arrumada e tem duas canecas na mesa. A luz nunca apagou: "
              "alguém ainda iça o óleo pelo moitão.")


def farol(p, brilho, luzes):
    torre, topo, inte, adr = p["Torre"], p["Topo"], p["Interior"], p["Aderecos"]
    H, CURSO, R0, R1, ESP = 42.0, 1.8, 9.0, 6.8, 1.6
    PORTA = math.pi

    def raio(z):
        return R0 + (R1 - R0) * min(z, H) / H

    PASSO_ANG, PASSO_Z = math.radians(21), 1.1
    degraus = []
    k = 0
    while True:
        z = 0.4 + (k + 1) * PASSO_Z
        if z > H - 1.8:
            break
        degraus.append((PORTA + 1.0 + k * PASSO_ANG, z))
        k += 1
    janelas = [(degraus[i][0] + 0.15, degraus[i][1] + 3.0) for i in range(5, len(degraus) - 3, 8)]
    # --- paredes em fiadas de pedra, cada uma desencontrada da de baixo
    for c in range(int(H / CURSO)):
        z0 = c * CURSO
        r = raio(z0 + CURSO / 2)
        n = max(12, round(2 * math.pi * r / 3.3))
        off = (c % 2) * 0.5
        alvo = torre if z0 < H * 0.55 else topo
        for i in range(n):
            a = (i + off) / n * 2 * math.pi
            if z0 < 7.6 and ang_dist(a, PORTA) * r < 2.6:
                continue
            if any(abs(z0 + CURSO / 2 - wz) < 1.7 and ang_dist(a, wa) * r < 1.0 for wa, wz in janelas):
                continue
            sorte = rng.random()
            cor = PEDRA_AZUL if sorte < 0.08 else (ROCHA if sorte < 0.3 else tom(PEDRA_RUINA, rng.uniform(0.82, 0.98)))
            larg = 2 * math.pi * r / n - 0.14
            caixa(alvo, (math.cos(a) * (r - ESP / 2), math.sin(a) * (r - ESP / 2), z0 + CURSO / 2), (ESP + rng.uniform(-0.1, 0.25), larg, CURSO - 0.1),
                  cor, giro=math.degrees(a), chanfro=0.2, tremor=0.07)
    # pedaço de coluna da Cidade Afogada no meio da parede (aparece de fora)
    a = PORTA - 0.9
    por(torre, kit.torno([(1.2, 0), (1.2, 3.4)], 10, PEDRA_RUINA, rng, estrela=0.12),
        T((math.cos(a) * (raio(16) + 0.1), math.sin(a) * (raio(16) + 0.1), 16)) @ R(math.degrees(a), "Z") @ R(90, "Y") @ T((0, 0, -1.7)))
    # verga e soleiras das janelas, verga da porta
    for wa, wz in janelas:
        r = raio(wz)
        for dz in (-1.75, 1.75):
            caixa(torre if wz < H * 0.55 else topo, (math.cos(wa) * (r - ESP / 2 + 0.2), math.sin(wa) * (r - ESP / 2 + 0.2), wz + dz),
                  (ESP + 0.5, 2.6, 0.45), PEDRA_RUINA, giro=math.degrees(wa), chanfro=0.12)
    caixa(torre, (-(R0 - ESP / 2) - 0.1, 0, 8.1), (ESP + 0.4, 6.4, 1.2), PEDRA_RUINA, giro=0, chanfro=0.2)
    for s in (-1, 1):
        viga(torre, (-(R0 - 0.4), s * 2.45, 0), (-(R0 - 0.4), s * 2.45, 7.5), 0.6, 0.6, MAD_ESC)
    dobra = T((-(R0 - ESP) + 0.3, 2.2, 0)) @ R(105, "Z")
    for i in range(3):
        caixa(torre, (0.2, -0.75 - i * 1.45, 3.6), (0.35, 1.4, 7.0), PANO_VERM, chanfro=0.06, m=dobra)
    for z in (1.4, 5.8):
        caixa(torre, (0.45, -2.2, z), (0.15, 4.0, 0.4), FERRO, chanfro=0.04, tremor=0, m=dobra)
    # timão de um naufrágio preso em cima da porta: o farol foi feito com o que o mar trouxe
    tm_ = T((-R0 - 0.35, 0, 10.6)) @ R(90, "Y")
    anel(torre, 1.7, 2.1, 0.4, MAD_ESC, tm_, lados=16)
    cilindro(torre, (0, 0, -0.3), 0.55, 0.8, LATAO, lados=8, m=tm_)
    for k in range(8):
        a = k / 8 * 2 * math.pi
        viga(torre, tm_ @ Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 0)), tm_ @ Vector((math.cos(a) * 2.9, math.sin(a) * 2.9, 0)), 0.28, 0.28, MAD_ESC, chanfro=0)
    # --- cornija, varanda com parapeito de ferro
    for i in range(24):
        a = i / 24 * 2 * math.pi
        caixa(topo, (math.cos(a) * (R1 + 0.4), math.sin(a) * (R1 + 0.4), H - 0.8), (2.4, 1.4, 1.2), PEDRA_RUINA, giro=math.degrees(a), chanfro=0.2)
    for i in range(16):
        a0, a1 = i / 16 * 2 * math.pi, (i + 1) / 16 * 2 * math.pi
        por(topo, kit.cunha(1.2, R1 + 2.6, a0, a1, H - 0.2, H + 0.4, rng, tom(PEDRA_RUINA, 0.9), chanfro=0.1, arcos=2), Matrix())
    for i in range(20):
        a = i / 20 * 2 * math.pi
        viga(topo, (math.cos(a) * (R1 + 2.3), math.sin(a) * (R1 + 2.3), H + 0.4), (math.cos(a) * (R1 + 2.3), math.sin(a) * (R1 + 2.3), H + 3.6), 0.22, 0.22, FERRO, chanfro=0)
    toro(topo, R1 + 2.3, 0.18, FERRO, T((0, 0, H + 3.6)), n1=28, n2=4)
    toro(topo, R1 + 2.3, 0.12, FERRO, T((0, 0, H + 2.0)), n1=28, n2=4)
    # sala de vigia: parede baixa por dentro do parapeito
    for i in range(18):
        a = (i + 0.5) / 18 * 2 * math.pi
        if ang_dist(a, 0.0) < 0.3:
            continue  # porta da varanda
        caixa(topo, (math.cos(a) * 4.8, math.sin(a) * 4.8, H + 2.2), (0.7, 1.7, 3.6), MAD_V, giro=math.degrees(a), chanfro=0.06)
    # --- lanterna: 8 montantes, vidraças, lente e cúpula de cobre
    ZL = H + 4.0
    por(topo, kit.torno([(5.2, 0), (5.2, 0.5)], 16, FERRO, rng), T((0, 0, ZL)))
    for i in range(8):
        a = i / 8 * 2 * math.pi
        viga(topo, (math.cos(a) * 4.4, math.sin(a) * 4.4, ZL + 0.5), (math.cos(a) * 4.2, math.sin(a) * 4.2, ZL + 7.0), 0.35, 0.35, FERRO, chanfro=0)
        b = (i + 0.5) / 8 * 2 * math.pi
        caixa(topo, (math.cos(b) * 4.3, math.sin(b) * 4.3, ZL + 3.8), (0.08, 3.2, 5.8), (0.75, 0.85, 0.85), giro=math.degrees(b), chanfro=0, tremor=0)
    for zz, rr in ((ZL + 2.0, 1.9), (ZL + 2.8, 2.2), (ZL + 3.7, 2.3), (ZL + 4.6, 2.2), (ZL + 5.4, 1.9)):
        toro(brilho, rr, 0.35, VIDRO, T((0, 0, zz)), n1=16, n2=5)
    cilindro(brilho, (0, 0, ZL + 2.4), 0.9, 2.8, (1.0, 0.85, 0.5), lados=10, tinta=1.0)
    cilindro(topo, (0, 0, ZL + 0.5), 0.7, 1.9, LATAO, lados=8)
    luzes.append(Vector((0, 0, ZL + 3.7)))
    por(topo, kit.torno([(5.4, 0), (5.0, 0.8), (3.6, 2.4), (1.6, 3.6), (0.5, 4.2), (0.001, 4.3)], 16, COBRE, rng), T((0, 0, ZL + 7.0)))
    por(topo, kit.torno([(0.001, 0), (0.7, 0.4), (0.7, 1.0), (0.001, 1.4)], 8, COBRE, rng), T((0, 0, ZL + 11.2)))
    cilindro(topo, (0, 0, ZL + 12.4), 0.12, 4.0, FERRO, lados=4)
    peixe = [(x, 0.08 * s, y) for x, y in ((1.8, 0), (0.8, 0.7), (-0.6, 0.6), (-1.6, 0), (-0.6, -0.6), (0.8, -0.7), (-2.4, 0.8), (-2.4, -0.8)) for s in (-1, 1)]
    por(topo, kit.casco(peixe, LATAO, 1.0), T((0.3, 0, ZL + 15.2)))
    # moitão: braço de madeira, roldana e corda até um balde lá embaixo
    a = math.pi / 2
    viga(topo, (0, R1 - 0.5, H + 1.0), (0, R1 + 6.0, H + 1.6), 0.8, 0.8, MAD_ESC)
    anel(topo, 0.3, 1.0, 0.35, MAD_CL, T((0, R1 + 5.6, H + 0.6)) @ R(90, "Y"), lados=10)
    viga(adr, (0.15, R1 + 6.5, H + 0.4), (0.15, R1 + 7.8, 3.6), 0.1, 0.1, CORDA, chanfro=0)
    por(adr, kit.torno([(0.9, 0), (1.2, 1.6), (1.2, 1.8)], 8, MAD_CL, rng), T((0.15, R1 + 7.8, 2.0)))
    toro(adr, 1.15, 0.1, FERRO, T((0.15, R1 + 7.8, 3.6)), n1=10, n2=4)

    # --- interior: escada em espiral presa na parede e no pilar do meio
    cilindro(inte, (0, 0, 0.3), 1.1, H - 0.4, tom(PEDRA_RUINA, 0.85), lados=10)
    for a, z in degraus:
        r = raio(z) - ESP + 0.05
        por(inte, kit.cunha(1.05, r, a - PASSO_ANG / 2, a + PASSO_ANG / 2 + 0.02, z - 0.45, z, rng, rng.choice([MAD_CL, tom(MAD_CL, 0.9)]),
                            chanfro=0.06, tremor=0.01), Matrix())
        if (degraus.index((a, z))) % 3 == 0:  # corrimão de corda preso em argolas
            p0 = Vector((math.cos(a) * (r - 0.3), math.sin(a) * (r - 0.3), z + 2.8))
            caixa(inte, p0, (0.3, 0.3, 0.3), FERRO, chanfro=0.05, tremor=0)
    pts = [Vector((math.cos(a) * (raio(z) - ESP - 0.3), math.sin(a) * (raio(z) - ESP - 0.3), z + 2.8)) for a, z in degraus[::3]]
    for a_, b_ in zip(pts, pts[1:]):
        viga(inte, a_, b_, 0.12, 0.12, CORDA, chanfro=0)
    # piso térreo em lajes e piso da sala de vigia em tábuas (com o alçapão da escada)
    for i in range(14):
        a0, a1 = i / 14 * 2 * math.pi, (i + 1) / 14 * 2 * math.pi
        por(inte, kit.cunha(1.1, R0 - ESP + 0.05, a0, a1, 0.0, 0.35, rng, tom(PEDRA_RUINA, rng.uniform(0.8, 0.95)), chanfro=0.08), Matrix())
    ultimo = degraus[-1][0]
    for i in range(18):
        a0, a1 = i / 18 * 2 * math.pi, (i + 1) / 18 * 2 * math.pi
        meio = (a0 + a1) / 2
        if ang_dist(meio, ultimo - 0.5) < 0.75:
            continue
        por(inte, kit.cunha(1.1, raio(H) - ESP + 0.05, a0, a1, H - 0.7, H - 0.2, rng, rng.choice([MAD_CL, MAD_V]), chanfro=0.05), Matrix())
    # sala de vigia (dentro da varanda): cadeira virada para o mar, luneta, atril com o diário, casaco no gancho
    zv = H + 0.4
    for i in range(10):
        a0, a1 = i / 10 * 2 * math.pi, (i + 1) / 10 * 2 * math.pi
        por(inte, kit.cunha(0.5, 4.5, a0, a1, zv - 0.3, zv, rng, MAD_CL, chanfro=0.05), Matrix())
    caixa(inte, (2.0, -1.6, zv + 1.2), (1.4, 1.4, 0.25), MAD, chanfro=0.06)
    caixa(inte, (1.4, -1.6, zv + 2.4), (0.25, 1.4, 2.2), MAD, chanfro=0.06)
    for dx in (-0.5, 0.5):
        for dy in (-0.5, 0.5):
            viga(inte, (2.0 + dx, -1.6 + dy, zv), (2.0 + dx, -1.6 + dy, zv + 1.1), 0.18, 0.18, MAD, chanfro=0)
    por(inte, kit.torno([(0.3, 0), (0.45, 2.6), (0.35, 2.8)], 8, LATAO, rng), T((3.2, -2.6, zv + 2.8)) @ R(80, "Y") @ R(-30, "X"))
    for s in (-1, 1):
        viga(inte, (2.4, -2.6 + s * 0.6, zv), (3.0, -2.6, zv + 2.8), 0.15, 0.15, MAD, chanfro=0)
    viga(inte, (-2.0, 2.0, zv), (-2.0, 2.0, zv + 3.2), 0.3, 0.3, MAD, chanfro=0.04)
    caixa(inte, (-2.0, 2.0, zv + 3.4), (1.6, 1.2, 0.2), MAD, giro=30, chanfro=0.04)
    caixa(inte, (-2.0, 2.0, zv + 3.55), (1.4, 1.0, 0.06), PAPEL, giro=30, chanfro=0, tremor=0)
    caixa(inte, (-3.6, -2.2, zv + 3.6), (0.3, 0.3, 0.3), FERRO, chanfro=0.05)
    caixa(inte, (-3.4, -2.0, zv + 2.0), (0.6, 1.8, 3.2), PANO_AZUL, giro=40, chanfro=0.1, tremor=0.08)  # o casaco dele
    lampiao_ = Vector((0, -3.0, zv + 0.1))
    ep.lampiao(inte, brilho, lampiao_, luzes)
    # escada de mão da sala de vigia para a lanterna
    for s in (-0.6, 0.6):
        viga(inte, (3.2, s, zv), (3.5, s, ZL + 0.5), 0.18, 0.18, MAD, chanfro=0)
    for k in range(5):
        viga(inte, (3.25 + k * 0.06, -0.6, zv + 0.7 + k * 0.75), (3.25 + k * 0.06, 0.6, zv + 0.7 + k * 0.75), 0.14, 0.14, MAD, chanfro=0)
    # térreo: barris de óleo e lampião
    for k, a in enumerate((0.4, 0.9, -0.5)):
        ep.barril(inte, (math.cos(a) * 5.6, math.sin(a) * 5.6, 0.35), cor=(0.42, 0.30, 0.18), esc=0.6)
    ep.lampiao(inte, brilho, (-5.5, -3.2, 5.0), luzes)
    viga(inte, (-6.2, -3.6, 6.3), (-5.5, -3.2, 6.3), 0.15, 0.15, FERRO, chanfro=0)

    # --- casa do faroleiro encostada na torre (porta para -X), com interior
    cx0, cx1, cy0, cy1, HC = -9.0, 5.0, 8.5, 18.5, 8.6
    for x in [cx0 + 0.5 + i * 1.9 for i in range(8)]:
        for lado, yy in ((0, cy1),):
            for zc in range(5):
                caixa(adr, (x, yy, zc * 1.75 + 0.9), (1.8, 1.2, 1.65), tom(PEDRA_RUINA, rng.uniform(0.8, 0.95)), chanfro=0.18, tremor=0.06)
    for xx in (cx0, cx1):
        for y in [cy0 + 0.6 + i * 1.9 for i in range(6)]:
            for zc in range(5):
                if xx == cx0 and abs(y - 13.5) < 2.4 and zc < 4:
                    continue
                caixa(adr, (xx, y, zc * 1.75 + 0.9), (1.2, 1.8, 1.65), tom(PEDRA_RUINA, rng.uniform(0.8, 0.95)), chanfro=0.18, tremor=0.06)
    caixa(adr, (cx0 - 0.1, 13.5, 7.6), (1.5, 5.6, 1.0), PEDRA_RUINA, chanfro=0.15)
    dobra = T((cx0 + 0.6, 11.4, 0)) @ R(-100, "Z")
    for i in range(3):
        caixa(adr, (0.2, 0.75 + i * 1.4, 3.5), (0.3, 1.35, 6.8), MAD_V, chanfro=0.06, m=dobra)
    # telhado de ardósia em uma água, encostado na torre
    for fila in range(8):
        y = cy1 + 0.8 - fila * 1.45
        z = HC + 0.4 + fila * 0.55
        x = cx0 - 1.0 + (fila % 2) * 0.6
        while x < cx1 + 1.0:
            caixa(adr, (x, y, z), (1.25, 1.9, 0.25), tom(ARDOSIA, rng.uniform(0.85, 1.15)), chanfro=0.04, tremor=0.03,
                  m=Matrix.Translation((0, 0, 0)) @ R(0, "Z"))
            x += 1.25
    caixa(adr, ((cx0 + cx1) / 2, (cy0 + cy1) / 2 + 0.4, HC + 0.3 + 2.0), (cx1 - cx0 + 1.6, cy1 - cy0 + 2.0, 0.3), MAD_ESC, chanfro=0.04, m=T((0, 0, 0)))
    for zc in range(4):  # chaminé
        caixa(adr, (cx1 - 2.0, cy1 - 1.0, HC + 2.6 + zc * 1.5), (2.2, 2.2, 1.4), tom(PEDRA_RUINA, 0.85), chanfro=0.15)
    # interior da casa: cama arrumada, mesa com duas canecas, lareira acesa, prateleira, cabide vazio
    caixa(adr, ((cx0 + cx1) / 2, (cy0 + cy1) / 2, 0.25), (cx1 - cx0 - 1.2, cy1 - cy0 - 1.2, 0.3), MAD_CL, chanfro=0.04)
    caixa(adr, (2.6, 16.2, 1.0), (3.4, 3.2, 1.3), MAD, chanfro=0.1)
    caixa(adr, (2.6, 16.2, 1.8), (3.2, 3.0, 0.45), PANO_VERM, chanfro=0.12, tremor=0.02)
    caixa(adr, (3.8, 16.2, 2.2), (0.8, 2.2, 0.4), PANO, chanfro=0.12)
    caixa(adr, (-3.5, 12.6, 3.0), (3.4, 2.4, 0.3), MAD_CL, chanfro=0.06)
    for dx in (-1.4, 1.4):
        for dy in (-0.9, 0.9):
            viga(adr, (-3.5 + dx, 12.6 + dy, 0.4), (-3.5 + dx, 12.6 + dy, 2.9), 0.25, 0.25, MAD, chanfro=0)
    for dx in (-0.6, 0.7):
        cilindro(adr, (-3.5 + dx, 12.6 + 0.3 * dx, 3.15), 0.32, 0.65, ZINCO, lados=8)
    caixa(adr, (-4.2, 12.2, 3.17), (1.4, 1.0, 0.05), PAPEL, chanfro=0, tremor=0, giro=12)
    caixa(adr, (cx1 - 2.0, cy1 - 1.4, 1.8), (3.0, 1.6, 3.2), tom(PEDRA_RUINA, 0.8), chanfro=0.2)
    caixa(brilho, (cx1 - 2.0, cy1 - 2.25, 1.2), (1.6, 0.1, 1.2), (1.0, 0.5, 0.18), chanfro=0.02, tinta=1.0)
    luzes.append(Vector((cx1 - 2.0, cy1 - 3.0, 1.5)))
    viga(adr, (cx0 + 1.0, 9.6, 0.3), (cx0 + 1.0, 9.6, 5.6), 0.25, 0.25, MAD, chanfro=0.04)
    for k in range(3):
        viga(adr, (cx0 + 1.0, 9.6, 5.0), (cx0 + 1.0 + 0.7 * math.cos(k * 2.1), 9.6 + 0.7 * math.sin(k * 2.1), 5.5), 0.1, 0.1, MAD, chanfro=0)
    # --- em volta: sino de névoa, banco de coluna caída, marco com o chapéu dele, pedras da base
    for s in (-1, 1):
        viga(adr, (-14.0, -5.0 + s * 1.8, 0), (-14.0, -5.0 + s * 1.8, 6.0), 0.5, 0.5, MAD_ESC)
    viga(adr, (-14.0, -7.2, 6.0), (-14.0, -2.8, 6.0), 0.6, 0.6, MAD_ESC)
    por(adr, kit.torno([(0.4, 0), (1.0, -0.4), (1.4, -1.6), (1.7, -2.4), (0.001, -2.4)], 10, LATAO, rng), T((-14.0, -5.0, 5.7)))
    viga(adr, (-14.0, -5.0, 3.3), (-14.6, -4.0, 0.6), 0.1, 0.1, CORDA, chanfro=0)
    por(adr, kit.torno([(1.2, 0), (1.2, 7)], 10, PEDRA_RUINA, rng, estrela=0.12), T((-15.0, 5.0, 1.0)) @ R(90, "Y") @ R(12, "X") @ T((0, 0, -3.5)))
    marco(adr, (-18.0, 12.0, 0.0), 3.6)
    por(adr, kit.torno([(1.4, 0), (1.4, 0.15), (0.8, 0.2), (0.75, 1.1), (0.001, 1.2)], 10, (0.20, 0.18, 0.20), rng), T((-18.0, 12.0, 3.6)) @ R(15, "X"))
    for i in range(26):
        a = i / 26 * 2 * math.pi
        pedra(adr, (math.cos(a) * (R0 + 1.2), math.sin(a) * (R0 + 1.2), -0.6), rng.uniform(1.4, 2.2), ROCHA, achatar=0.5)
    for k in range(6):
        caixa(adr, (-R0 - 2.0 - k * 2.4, rng.uniform(-0.5, 0.5), 0.1), (2.0, 2.4, 0.3), tom(PEDRA_RUINA, rng.uniform(0.85, 1.0)), giro=rng.uniform(-20, 20),
              chanfro=0.12, tremor=0.08)
    return dict(titulo="Farol da Vela Acesa", historia=HIST_FAROL,
                medidas="torre de 18 studs de diâmetro x 60 de altura (com o cata-vento); casa de 14 x 10",
                porta="torre 4,6 x 7,4; casa 4,6 x 7,0 studs",
                interior="escada em espiral (degraus de 1,1) até a sala de vigia; casa do faroleiro com cama, mesa e lareira",
                cam=dict(frente=((-92, -70, 34), (0, 2, 29)), tras=((66, 82, 44), (0, 4, 28)),
                         detalhe=((-24, 6, 13), (-8, 2, 7)), dentro=((-6.5, -1.0, 4.2), (4.0, 2.0, 12.0)),
                         corte=((0, -58, 34), (0, 0, 26))),
                lentes=dict(frente=34, tras=30, detalhe=34, dentro=16, corte=30),
                corte=dict(min=(-40, -40, 0.6), max=(40, -0.2, 80)), chao=dict(raio=60, cor=ROCHA))


# ============================================================ 2. Cume do Espinhaço

HIST_ESPINHACO = ("Na Grande Quebra uma criatura do Fundo, do tamanho de uma ilha, caiu do mar de cima. O corpo virou pedra "
                  "e a espinha virou o Espinhaço. Quem sobe a trilha pisa nas vértebras. Os mineiros descobriram que o osso "
                  "velho vale ouro no Porto: abriram uma mina no pé da montanha, seguindo uma costela para dentro, riscaram "
                  "na entrada quantos carrinhos tiraram e foram embora com pressa, largando o carrinho cheio. A ponte de corda leva à Agulha, onde fica o mirante do farol.")


def cume_espinhaco(p, brilho, luzes):
    base_m, alto_m, ossos, trilha = p["Rocha"], p["RochaAlta"], p["Ossos"], p["Trilha"]
    HM, LX, LY = 52.0, 82.0, 42.0

    def alt(x, y):
        f = 1 - (x / LX) ** 2 - (y / LY) ** 2
        return HM * max(f, 0) ** 0.8

    # núcleo escuro (fecha os vãos entre as rochas) e camadas de rocha com faixas de cor
    nucleo = []
    for k in range(7):
        z = k / 6 * HM * 0.92
        s = (1 - z / HM) ** 0.62
        for i in range(14):
            a = i / 14 * 2 * math.pi
            nucleo.append((math.cos(a) * LX * s * 0.86, math.sin(a) * LY * s * 0.86, z))
    por(base_m, kit.casco(nucleo, tom(ROCHA_ESC, 0.9), 1.0, chanfro=0.5), Matrix())
    camada = 0
    z = 0.0
    while z < HM - 4:
        s = (1 - z / HM) ** 0.62
        cor = (ROCHA, ARENITO, tom(ROCHA, 0.85), ROCHA, tom(ARENITO, 0.9))[camada % 5]
        n = max(6, int(2 * math.pi * LX * s / 13))
        for i in range(n):
            a = (i + rng.random() * 0.4) / n * 2 * math.pi
            alvo = (base_m if math.cos(a) < 0 else p["RochaLeste"]) if z < HM * 0.45 else alto_m
            rx, ry = math.cos(a) * LX * s * rng.uniform(0.9, 1.0), math.sin(a) * LY * s * rng.uniform(0.9, 1.0)
            pedra(alvo, (rx, ry, z), rng.uniform(7, 11) * (0.6 + 0.4 * s), tom(cor, rng.uniform(0.92, 1.06)), achatar=0.42,
                  alongar=1.5, giro=math.degrees(a) + 90 + rng.uniform(-15, 15), chanfro=0.3)
        z += rng.uniform(5.0, 6.5)
        camada += 1
    # musgo nos patamares do lado norte (sombra)
    for i in range(40):
        a = rng.uniform(0.2, math.pi - 0.2)
        zz = rng.uniform(4, HM * 0.7)
        s = (1 - zz / HM) ** 0.62
        caixa(alto_m if zz > HM * 0.45 else base_m, (math.cos(a) * LX * s * 0.98, math.sin(a) * LY * s * 0.98, zz + 2.6), (rng.uniform(2, 5), rng.uniform(2, 4), 0.5),
              tom(MUSGO, rng.uniform(0.85, 1.15)), giro=rng.uniform(0, 180), chanfro=0.2, tremor=0.2)

    # --- a espinha: vértebras ao longo da crista, meio enterradas, e costelas saindo da encosta
    xs = [-64 + i * 11.5 for i in range(12)]
    topo_v = []
    for i, x in enumerate(xs):
        zc = alt(x, 0) - 2.5
        cor = OSSO if i % 3 else OSSO_VELHO
        m = T((x, 0, zc)) @ R(90, "Y")
        por(ossos, kit.torno([(4.2, -4.4), (5.2, -3.6), (4.6, 0), (5.2, 3.6), (4.2, 4.4)], 12, cor, rng), m @ T((0, 0, 0)))
        quebrada = i in (3, 8)
        alto_e = 6 if quebrada else 14 + 6 * math.sin(i / 11 * math.pi)
        por(ossos, kit.espinho((x - 1.0, 0, zc + 3.6), (x - 4.0, 0, zc + 3.6 + alto_e), 3.6, cor, chanfro=0.2), Matrix())
        if quebrada:  # ponta quebrada caída do lado
            por(ossos, kit.espinho((x + 3.0, 6.0, zc + 1.5), (x + 9.0, 9.0, zc + 0.5), 2.6, OSSO_VELHO, chanfro=0.2), Matrix())
        for s in (-1, 1):
            por(ossos, kit.espinho((x, s * 3.0, zc + 1.0), (x - 1.5, s * 11.0, zc + 4.0), 2.4, cor, chanfro=0.2), Matrix())
        topo_v.append(Vector((x - 4.0, 0, zc + 3.6 + alto_e)))
        for k in range(3):  # rachaduras
            caixa(ossos, (x + rng.uniform(-2, 2), -4.9, zc + rng.uniform(-1.5, 2.5)), (rng.uniform(1.5, 3), 0.15, 0.2), (0.35, 0.30, 0.24), giro=rng.uniform(-20, 20),
                  chanfro=0, tremor=0.05)
    for i, x in enumerate(xs[1:-1:2]):  # costelas descendo a encosta sul, algumas quebradas
        pts = []
        comp = 1.0 if i % 2 == 0 else 0.6
        for k in range(9):
            f = k / 8 * comp
            y = -(4 + f * 44)
            pts.append(Vector((x + f * 6, y, alt(x, 0) - 3 + math.sin(f * 2.4) * 10 - f * 30)))
        for a_, b_ in zip(pts, pts[1:]):
            viga(ossos, a_, b_, 2.6, 2.2, OSSO if i % 2 else OSSO_VELHO, chanfro=0.4, up=Vector((0, 1, 0)))
    # crânio na ponta leste, com a órbita virada para o mar
    cr = Vector((LX - 6, -4, alt(LX - 20, 0) * 0.5 + 2))
    por(ossos, kit.casco([(rng.uniform(-11, 11), rng.uniform(-9, 9), rng.uniform(0, 13)) for _ in range(22)], OSSO_VELHO, 1.0, chanfro=0.6), T(cr))
    cilindro(ossos, (0, 0, 0), 3.4, 1.0, (0.10, 0.08, 0.08), lados=10, m=T(cr + Vector((4, -9.5, 7))) @ R(90, "X"), tinta=1.0)
    por(ossos, kit.espinho(tuple(cr + Vector((9, -3, 2))), tuple(cr + Vector((20, -8, -1))), 3.0, OSSO, chanfro=0.2), Matrix())

    # --- trilha: degraus de pedra em ziguezague pela face sul, com corrimão de corda
    caminho = []
    pontos = [(-70, -36), (-46, -34), (-26, -28), (-40, -18), (-22, -12), (-6, -14)]
    for a_, b_ in zip(pontos, pontos[1:]):
        for k in range(8):
            f = k / 8
            x, y = a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f
            caminho.append(Vector((x, y, alt(x, y) + 0.8)))
    caminho.append(Vector((pontos[-1][0], pontos[-1][1], alt(*pontos[-1]) + 0.8)))
    for i, c in enumerate(caminho):
        seg = caminho[min(i + 1, len(caminho) - 1)] - caminho[max(i - 1, 0)]
        giro = math.degrees(math.atan2(seg.y, seg.x))
        caixa(trilha, c, (3.4, 4.2, 0.7), tom(PEDRA_RUINA, rng.uniform(0.85, 1.0)), giro=giro, chanfro=0.15, tremor=0.08)
        pedra(trilha, c - Z * 1.6, 2.4, ROCHA, achatar=0.6)
    lado = [c + Vector((0, -2.6, 0)) for c in caminho[::3]]
    corrimao_corda(trilha, lado, 3.0)
    for c in caminho[4::10]:
        marco(trilha, (c.x + 3.5, c.y + 1.0, c.z - 0.4), 3.4)

    # --- Agulha (pináculo) com o mirante do farol, e a ponte de corda
    ag = Vector((30, -64, 0))
    z = -2.0
    k = 0
    while z < 46:
        rr = 11 - z * 0.12
        for i in range(6):
            a = i / 6 * 2 * math.pi + k * 0.4
            pedra(p["Agulha"], (ag.x + math.cos(a) * rr * 0.7, ag.y + math.sin(a) * rr * 0.7, z), rr * 0.7,
                  tom((ROCHA, ARENITO)[k % 2], rng.uniform(0.9, 1.05)), achatar=0.55, chanfro=0.3)
        z += 5.5
        k += 1
    zt = 48.0
    for i in range(12):  # tablado do mirante
        caixa(trilha, (ag.x - 6 + i * 1.1, ag.y, zt), (1.0, 13.0, 0.5), rng.choice([MAD_CL, MAD_V]), chanfro=0.05)
    for s in (-1, 1):
        for xx in (-6.5, 6.5):
            viga(trilha, (ag.x + xx, ag.y + s * 6.4, zt - 6), (ag.x + xx, ag.y + s * 6.4, zt + 3.2), 0.5, 0.5, MAD_ESC)
        viga(trilha, (ag.x - 6.5, ag.y + s * 6.4, zt + 3.0), (ag.x + 6.5, ag.y + s * 6.4, zt + 3.0), 0.4, 0.4, MAD_ESC)
    # ponta da ponte no cume (y = -14) até o mirante
    pa = Vector((ag.x, -12.0, alt(ag.x, -12) + 0.4))
    pb = Vector((ag.x, ag.y + 6.6, zt))
    n = 22
    tabuas = []
    for i in range(n + 1):
        f = i / n
        q = pa.lerp(pb, f) - Z * math.sin(f * math.pi) * 4.5
        tabuas.append(q)
        if i % 2 == 0 or rng.random() > 0.15:  # faltam algumas tábuas
            caixa(trilha, q, (3.4, 0.9, 0.25), rng.choice([MAD_V, MAD, MAD_CL]), giro=rng.uniform(-4, 4), chanfro=0.04, tremor=0.03)
    for s in (-1.7, 1.7):
        for a_, b_ in zip(tabuas[::2], tabuas[2::2]):
            viga(trilha, a_ + Vector((s, 0, 3.0)), b_ + Vector((s, 0, 3.0)), 0.14, 0.14, CORDA, chanfro=0)
            viga(trilha, a_ + Vector((s, 0, 0.1)), b_ + Vector((s, 0, 0.1)), 0.14, 0.14, CORDA, chanfro=0)
        for q in tabuas[::2]:
            viga(trilha, q + Vector((s, 0, 0.1)), q + Vector((s, 0, 3.0)), 0.08, 0.08, CORDA, chanfro=0)
    for q in (pa, pb):
        for s in (-1.9, 1.9):
            viga(trilha, q + Vector((s, 0, -1.0)), q + Vector((s, 0, 3.6)), 0.6, 0.6, MAD_ESC)
    # luneta e banco no mirante
    por(trilha, kit.torno([(0.4, 0), (0.6, 3.0)], 8, LATAO, rng), T((ag.x + 4, ag.y - 4, zt + 3.4)) @ R(75, "X"))
    for s in (-0.7, 0.7):
        viga(trilha, (ag.x + 4 + s, ag.y - 4, zt), (ag.x + 4, ag.y - 4, zt + 3.2), 0.15, 0.15, MAD, chanfro=0)

    # --- Mina da Vértebra: na base, com escoramento, trilhos, carrinho e as marcas de contagem
    mx, my = 6.0, -48.0
    mz = alt(mx, my) * 0.0
    boca = T((mx, my - 3.0, 0))
    caixa(trilha, (0, 4.0, 3.8), (6.6, 8.0, 7.6), (0.05, 0.04, 0.04), chanfro=0.3, tremor=0.15, m=boca, tinta=1.0)
    for s in (-1, 1):  # escoras de dentro, sumindo no escuro
        for k in range(3):
            viga(trilha, (mx + s * 3.0, my - 1.0 + k * 2.4, 0), (mx + s * 3.0, my - 1.0 + k * 2.4, 7.2), 0.6, 0.6, tom(MAD_ESC, 0.6 - k * 0.15))
    for s in (-1, 1):
        viga(trilha, (mx + s * 3.6, my - 3.6, 0), (mx + s * 3.2, my - 3.6, 7.8), 1.0, 1.0, MAD_ESC)
    viga(trilha, (mx - 4.6, my - 3.6, 8.0), (mx + 4.6, my - 3.6, 8.0), 1.1, 1.0, MAD_ESC)
    for k in range(6):  # marcas de contagem raspadas no osso da entrada
        caixa(trilha, (mx - 6.0 + k * 0.5, my - 4.3, 6.0 + (0.6 if k == 5 else 0)), (0.15, 0.2, 2.0), MAD_ESC, giro=0, chanfro=0, tremor=0,
              m=T((0, 0, 0)) @ R(0 if k < 5 else 0, "Z"))
    caixa(trilha, (mx + 6.0, my - 4.6, 4.5), (3.6, 0.3, 1.8), MAD_CL, chanfro=0.08, giro=4)
    for i in range(5):
        caixa(trilha, (mx + 4.7 + i * 0.65, my - 4.8, 4.5), (0.4, 0.06, 0.9), PANO_VERM, chanfro=0, tremor=0.03)
    for s in (-1, 1):
        viga(trilha, (mx + s * 1.2, my - 3.0, 0.2), (mx + s * 1.2 + 2.0, my - 24.0, 0.2), 0.3, 0.3, FERRO, chanfro=0)
    for k in range(10):
        f = k / 9
        caixa(trilha, (mx + f * 2.0, my - 3.0 - f * 21.0, 0.05), (3.4, 0.6, 0.2), MAD_V, giro=math.degrees(math.atan2(-21, 2)) + 90, chanfro=0.03)
    car = Vector((mx + 1.4, my - 16.0, 0.4))
    caixa(trilha, car + Vector((0, 0, 1.6)), (3.0, 4.0, 2.2), FERRUGEM, giro=5, chanfro=0.12)
    for s in (-1, 1):
        for t_ in (-1, 1):
            cilindro(trilha, (0, 0, 0), 0.6, 0.3, FERRO, lados=8, m=T(car + Vector((s * 1.6, t_ * 1.3, 0.6))) @ R(90, "Y"))
    for i in range(7):
        pedra(trilha, car + Vector((rng.uniform(-0.9, 0.9), rng.uniform(-1.3, 1.3), 2.8)), rng.uniform(0.6, 0.9), OSSO, achatar=0.7)
    for i in range(14):  # monte de lascas de osso
        pedra(trilha, (mx - 7 + rng.uniform(-2.5, 2.5), my - 10 + rng.uniform(-2.5, 2.5), 0.2), rng.uniform(0.6, 1.3), OSSO_VELHO, achatar=0.6)
    viga(trilha, (mx - 4.8, my - 9.0, 0.2), (mx - 3.8, my - 8.0, 4.8), 0.25, 0.25, MAD, chanfro=0)  # picareta encostada
    por(trilha, kit.espinho((mx - 3.8, my - 8.0, 4.8), (mx - 5.4, my - 8.6, 5.6), 0.5, FERRO), Matrix())
    por(trilha, kit.espinho((mx - 3.8, my - 8.0, 4.8), (mx - 2.4, my - 7.2, 4.3), 0.5, FERRO), Matrix())
    ep.lampiao(trilha, brilho, (mx + 3.6, my - 4.4, 5.8), luzes)
    # mochila e corda de escalada largadas na trilha
    caixa(trilha, caminho[20] + Vector((0.6, 1.5, 0.9)), (1.4, 1.0, 1.6), (0.48, 0.36, 0.22), giro=30, chanfro=0.25, tremor=0.05)
    ep.toro(trilha, 0.8, 0.22, CORDA, T(caminho[20] + Vector((-0.8, 1.6, 0.5))), n1=10, n2=4)
    return dict(titulo="Cume do Espinhaço", historia=HIST_ESPINHACO,
                medidas="164 x 84 studs; cume a 52 studs, vértebras até 72; Agulha com mirante a 48",
                porta="trilha de 3,4 de largura; ponte de corda de 52 studs; boca da mina 7 x 8",
                interior="mina só na entrada (escura); mirante no alto da Agulha",
                cam=dict(frente=((-150, -190, 95), (0, -10, 26)), tras=((150, 160, 110), (0, 0, 30)),
                         detalhe=((mx - 20, my - 40, 13), (mx, my - 8, 4)), dentro=((ag.x - 22, -6, 58), (ag.x, ag.y + 6, 44))),
                lentes=dict(frente=32, tras=32, detalhe=34, dentro=30),
                nomes_vistas=dict(dentro="ponte de corda e mirante"),
                corte=None, chao=dict(raio=140, cor=ROCHA))


# ============================================================ 3. Lagoa dos Afogados

HIST_LAGOA = ("Antes da água subir, aqui era a Vila dos Lenhadores. Numa noite a cascata encheu o vale e a vila afundou "
              "inteira. Os telhados ainda estão lá embaixo, e a torre do sino ficou com a cabeça para fora. Quando a maré "
              "da cascata chega, o sino toca sozinho. Os teimosos não foram embora: fizeram palafitas em cima dos "
              "próprios telhados. O Mergulhador ainda desce de capacete de latão para buscar o que ficou, e o guindaste "
              "dele tem um baú pendurado na metade do caminho. A placa avisa: NÃO NADE, O SINO PUXA.")


def lagoa(p, brilho, luzes):
    ext, casa, inte, adr, fundo, agua = p["Palafitas"], p["CasaMergulhador"], p["Interior"], p["Aderecos"], p["Fundo"], p["Agua"]
    LX, LY, PROF = 58.0, 44.0, 9.0
    NIVEL = 0.0
    camada = fundo.loops.layers.color["Col"]
    # fundo da lagoa e margem (malha própria, com a cor por altura)
    n = 36
    vs = {}
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = (i / n - 0.5) * 2 * (LX + 22), (j / n - 0.5) * 2 * (LY + 22)
            d = math.hypot(x / LX, y / LY)
            zz = -PROF * max(0, 1 - d ** 2) + max(0, d - 1) * 3.0 + 0.4 * math.sin(x * 0.3) * math.cos(y * 0.25)
            vs[i, j] = fundo.verts.new((x, y, zz))
    for j in range(n):
        for i in range(n):
            f = fundo.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
            zc = f.calc_center_median().z
            cor = LODO if zc < -0.6 else ((0.42, 0.38, 0.26) if zc < 0.8 else tom(gs.GRAMA_MATA, rng.uniform(1.0, 1.4)))
            for lp in f.loops:
                lp[camada] = (*tom(cor, rng.uniform(0.92, 1.05)), 1)
    bmesh.ops.recalc_face_normals(fundo, faces=fundo.faces[:])
    # água (plano com leve ondulação)
    cam_a = agua.loops.layers.color["Col"]
    na = 24
    va = {}
    for j in range(na + 1):
        for i in range(na + 1):
            x, y = (i / na - 0.5) * 2 * (LX + 4), (j / na - 0.5) * 2 * (LY + 4)
            va[i, j] = agua.verts.new((x, y, NIVEL + 0.12 * math.sin(x * 0.4 + y * 0.2)))
    for j in range(na):
        for i in range(na):
            f = agua.faces.new((va[i, j], va[i + 1, j], va[i + 1, j + 1], va[i, j + 1]))
            for lp in f.loops:
                lp[cam_a] = (0.30, 0.46, 0.40, 1)

    def h_fundo(x, y):
        d = math.hypot(x / LX, y / LY)
        return -PROF * max(0, 1 - d ** 2) + max(0, d - 1) * 3.0

    # --- a vila afundada: telhados lá embaixo, com chaminés e uma janela
    telhados = [(-26, 10, 25), (-8, -16, -10), (14, 14, 40), (30, -10, 5)]
    for (x, y, g) in telhados:
        zb = h_fundo(x, y)
        m = T((x, y, zb)) @ R(g, "Z")
        caixa(fundo, (0, 0, 2.5), (11, 8, 5), tom(MAD_V, 0.7), chanfro=0.2, m=m)
        for s in (-1, 1):
            caixa(fundo, (0, s * 2.3, 6.2), (12.4, 5.4, 0.5), tom(MAD_ESC, 0.85), chanfro=0.1, m=m @ T((0, 0, 0)) @ R(s * 32, "X"))
        caixa(fundo, (3.0, 2.0, 8.0), (1.4, 1.4, 3.0), tom(PEDRA_RUINA, 0.6), chanfro=0.12, m=m)
        caixa(fundo, (-2.0, -4.05, 2.6), (1.6, 0.1, 1.6), (0.20, 0.30, 0.30), chanfro=0, m=m)
    # --- a torre do sino, inclinada, com a cabeça para fora da água
    tb = Vector((4, -2, h_fundo(4, -2)))
    tm = T(tb) @ R(6, "Y") @ R(10, "Z")
    for c in range(9):
        z0 = c * 1.8
        for lado in range(4):
            for k in range(3):
                pos = Vector((-2.2 + k * 2.2, 3.4, z0 + 0.9))
                caixa(fundo if z0 < -tb.z - 1 else ext, (0, 0, 0), (2.1, 1.0, 1.7), tom(PEDRA_RUINA, rng.uniform(0.75, 0.9)), chanfro=0.15,
                      m=tm @ R(lado * 90, "Z") @ T(pos))
    zt = 16.2
    for s1 in (-1, 1):  # sineira: 4 pilares, arcos e telhado
        for s2 in (-1, 1):
            caixa(ext, (s1 * 3.0, s2 * 3.0, zt + 2.6), (1.2, 1.2, 5.2), PEDRA_RUINA, chanfro=0.15, m=tm)
    for lado in range(4):
        caixa(ext, (0, 3.0, zt + 5.6), (7.2, 1.2, 1.0), PEDRA_RUINA, chanfro=0.15, m=tm @ R(lado * 90, "Z"))
    caixa(ext, (0, 0, zt), (7.4, 7.4, 0.8), PEDRA_RUINA, chanfro=0.15, m=tm)
    por(ext, kit.torno([(5.6, 0), (0.001, 5.0)], 4, ARDOSIA, rng), tm @ T((0, 0, zt + 6.1)) @ R(45, "Z"))
    por(ext, kit.torno([(0.5, 0), (1.2, -0.6), (1.7, -2.0), (2.0, -3.0), (0.001, -3.0)], 12, LATAO, rng), tm @ T((0, 0, zt + 5.0)))
    viga(ext, tm @ Vector((-3.4, 0, zt + 5.4)), tm @ Vector((3.4, 0, zt + 5.4)), 0.4, 0.4, MAD_ESC)
    # algas penduradas e marca da cheia
    for k in range(8):
        a = k / 8 * 2 * math.pi
        viga(ext, tm @ Vector((math.cos(a) * 3.9, math.sin(a) * 3.9, zt - 0.6)), tm @ Vector((math.cos(a) * 4.0, math.sin(a) * 4.0, zt - 3.0)), 0.3, 0.12,
             MUSGO, chanfro=0)

    # --- passarela sobre estacas: margem -> palafita 1 -> torre -> palafita 2 (mergulhador) -> píer
    rota = [Vector((-LX - 6, 4, 1.8)), Vector((-36, 4, 1.8)), Vector((-26, 10, 1.8)), Vector((-12, 4, 1.8)), Vector((-2, -6, 1.8)),
            Vector((8, -16, 1.8)), Vector((20, -6, 1.8)), Vector((30, -10, 1.8)), Vector((40, -24, 1.8))]
    for a_, b_ in zip(rota, rota[1:]):
        d = b_ - a_
        n_t = int(d.length / 1.3)
        giro = math.degrees(math.atan2(d.y, d.x)) + 90
        for i in range(n_t):
            q = a_.lerp(b_, (i + 0.5) / n_t)
            if rng.random() < 0.06:
                continue  # tábua faltando
            caixa(ext, q, (3.6, 1.2, 0.3), rng.choice([MAD_V, MAD, tom(MAD_V, 0.85)]), giro=giro + rng.uniform(-3, 3), chanfro=0.04, tremor=0.03)
        for i in range(0, n_t, 3):
            q = a_.lerp(b_, (i + 0.5) / n_t)
            nrm = Vector((-d.y, d.x, 0)).normalized()
            for s in (-1.6, 1.6):
                base = q + nrm * s
                viga(ext, Vector((base.x, base.y, h_fundo(base.x, base.y) - 1)), base - Z * 0.2, 0.45, 0.45, MAD_ESC, chanfro=0.05, tremor=0.05)
        lado = [a_.lerp(b_, f) + Vector((-d.y, d.x, 0)).normalized() * 1.7 for f in (0, 0.33, 0.66, 1.0)]
        corrimao_corda(ext, lado, 3.0)

    def palafita(alvo, c, giro, L=10.0, W=8.0, HP=8.4, porta=True):
        m = T(c) @ R(giro, "Z")
        for sx in (-1, 1):  # estacas
            for sy in (-1, 1):
                b = m @ Vector((sx * (L / 2 - 0.4), sy * (W / 2 - 0.4), 0))
                viga(ext, Vector((b.x, b.y, h_fundo(b.x, b.y) - 1)), b, 0.8, 0.8, MAD_ESC, chanfro=0.08)
        caixa(alvo, (0, 0, 0.15), (L + 1.2, W + 1.2, 0.4), MAD_CL, chanfro=0.06, m=m)
        y = -W / 2
        while y < W / 2:  # paredes de tábua vertical
            larg = rng.uniform(1.0, 1.4)
            yc = y + larg / 2
            for sx in (-1, 1):
                if porta and sx < 0 and abs(yc) < 2.3:
                    caixa(alvo, (sx * L / 2, yc, 0.4 + 7.6 + (HP - 7.6) / 2), (0.4, larg - 0.08, HP - 7.6), MAD_V, m=m)
                else:
                    caixa(alvo, (sx * L / 2, yc, 0.4 + HP / 2), (0.4, larg - 0.08, HP), rng.choice([MAD_V, MAD, tom(MAD_V, 0.85)]), chanfro=0.05, m=m)
            y += larg
        x = -L / 2
        while x < L / 2:
            larg = rng.uniform(1.0, 1.4)
            xc = x + larg / 2
            for sy in (-1, 1):
                if sy > 0 and abs(xc - 1.5) < 1.2:
                    caixa(alvo, (xc, sy * W / 2, 0.4 + 1.6), (larg - 0.08, 0.4, 3.2), MAD_V, m=m)
                    caixa(alvo, (xc, sy * W / 2, 0.4 + 6.6), (larg - 0.08, 0.4, HP - 6.2), MAD_V, m=m)
                else:
                    caixa(alvo, (xc, sy * W / 2, 0.4 + HP / 2), (larg - 0.08, 0.4, HP), rng.choice([MAD_V, MAD]), chanfro=0.05, m=m)
            x += larg
        caixa(brilho, (1.5, W / 2 + 0.05, 4.8), (2.2, 0.1, 2.8), VIDRO, chanfro=0.02, m=m, tinta=1.0)
        for s in (-1, 1):  # telhado de palha em duas águas
            for fila in range(5):
                yy = s * (0.6 + fila * 1.1)
                zz = 0.4 + HP + 3.0 - fila * 0.66
                caixa(alvo, (0, 0, 0), (L + 2.0, 1.9, 0.5), tom((0.66, 0.56, 0.34), rng.uniform(0.85, 1.05)), chanfro=0.2, tremor=0.12,
                      m=m @ T((0, yy, zz)) @ R(-s * 31, "X"))
        viga(alvo, m @ Vector((-L / 2 - 1, 0, 0.4 + HP + 3.4)), m @ Vector((L / 2 + 1, 0, 0.4 + HP + 3.4)), 0.6, 0.6, MAD_ESC)
        return m

    palafita(ext, Vector((-26, 10, 1.6)), 25, L=9.0, W=7.0, HP=7.8, porta=False)
    ext_fecha = Vector((-26, 10, 1.6))
    caixa(ext, (0, 0, 0), (0.4, 4.2, 7.0), (0.24, 0.40, 0.40), chanfro=0.06, m=T(ext_fecha) @ R(25, "Z") @ T((-4.7, 0, 4.0)))
    mm = palafita(casa, Vector((24, -8, 1.6)), -15, L=12.0, W=9.0, HP=8.6)
    # interior do Mergulhador: capacete de latão, bomba de ar, rede, coisas resgatadas da vila
    capm = mm @ T((3.6, -2.6, 0.4))
    caixa(inte, (0, 0, 1.2), (2.4, 2.0, 2.4), MAD, chanfro=0.1, m=capm)
    por(inte, kit.torno([(0.001, -1.4), (1.2, -1.1), (1.5, 0), (1.2, 1.1), (0.001, 1.4)], 12, LATAO, rng), capm @ T((0, 0, 3.8)))
    for a in (0, 90, 180):
        anel(inte, 0.4, 0.65, 0.2, LATAO, capm @ T((0, 0, 3.8)) @ R(a, "Z") @ T((1.35, 0, 0)) @ R(90, "Y"), lados=10)
        cilindro(brilho, (0, 0, -0.05), 0.42, 0.2, (0.6, 0.8, 0.8), lados=10, m=capm @ T((0, 0, 3.8)) @ R(a, "Z") @ T((1.4, 0, 0)) @ R(90, "Y"), tinta=0.7)
    por(inte, kit.torno([(1.6, 0), (1.7, 0.6), (1.2, 0.8)], 12, LATAO, rng), capm @ T((0, 0, 2.4)))
    bm_ = mm @ T((-1.5, 3.0, 0.4))
    caixa(inte, (0, 0, 1.3), (2.6, 1.6, 2.2), (0.35, 0.40, 0.42), chanfro=0.1, m=bm_)
    toro(inte, 1.3, 0.15, PANO_VERM, bm_ @ T((0, -0.95, 1.6)) @ R(90, "X"), n1=14, n2=4)
    pts = [mm @ Vector((-1.5 + f * 5.1, 3.0 - f * 5.6, 0.6 + math.sin(f * math.pi) * 0.4)) for f in (0, 0.25, 0.5, 0.75, 1.0)]
    for a_, b_ in zip(pts, pts[1:]):
        viga(inte, a_, b_, 0.25, 0.25, (0.20, 0.20, 0.20), chanfro=0)
    caixa(inte, (0, 0, 0), (0.15, 3.0, 2.2), (0.55, 0.45, 0.30), chanfro=0.03, m=mm @ T((5.7, 1.5, 5.2)))  # quadro da vila antiga
    caixa(inte, (0, 0, 0), (0.1, 2.4, 1.6), (0.40, 0.55, 0.45), chanfro=0, m=mm @ T((5.6, 1.5, 5.2)))
    por(inte, kit.torno([(0.9, 0), (0.9, 0.2)], 12, MAD_CL, rng), mm @ T((5.6, -1.8, 5.8)) @ R(90, "Y"))  # relógio parado
    viga(inte, mm @ Vector((5.5, -1.8, 5.8)), mm @ Vector((5.5, -1.6, 6.5)), 0.08, 0.08, FERRO, chanfro=0)
    viga(inte, mm @ Vector((5.5, -1.8, 5.8)), mm @ Vector((5.5, -2.3, 5.8)), 0.08, 0.08, FERRO, chanfro=0)
    for k, (dx, dy) in enumerate(((-3.6, -2.8), (-2.6, -3.2))):
        cilindro(inte, (0, 0, 0), 0.3, 2.6, LATAO, lados=8, m=mm @ T((dx, dy, 0.4)))  # castiçais da igreja
    pts = [mm @ Vector((-4.6 + f * 5.0, 2.6, 5.6 - math.sin(f * math.pi) * 1.4)) for f in [i / 8 for i in range(9)]]
    faixa(inte, [q - Vector((0, 0.9, 0)) for q in pts], [q + Vector((0, 0.9, 0)) for q in pts], [Z] * 9, [Z] * 9, 0.12, PANO_AZUL)
    ep.lampiao(inte, brilho, mm @ Vector((0.0, 0.0, 6.4)), luzes)
    # guindaste de resgate no deque, com baú pendurado na metade do caminho
    gx = mm @ Vector((7.0, -3.0, 0.4))
    for s in (-1, 1):
        viga(adr, gx + Vector((0, s * 2.0, 0)), gx + Vector((4.0, 0, 9.0)), 0.5, 0.5, MAD_ESC)
    viga(adr, gx + Vector((4.0, 0, 9.0)), gx + Vector((9.0, 0, 8.0)), 0.5, 0.5, MAD_ESC)
    viga(adr, gx + Vector((9.0, 0, 8.0)), gx + Vector((9.0, 0, 3.0)), 0.1, 0.1, CORDA, chanfro=0)
    por(adr, gs.bau(), T(gx + Vector((9.0, 0, 1.2))) @ R(18, "Z") @ R(8, "X") @ S(0.5))
    caixa(adr, gx + Vector((0, 0, 1.0)), (1.4, 1.4, 1.4), MAD, chanfro=0.1)
    toro(adr, 0.7, 0.2, CORDA, T(gx + Vector((0, 0, 2.0))) @ R(90, "X"), n1=10, n2=4)
    # píer com o bote amarrado, armadilhas de peixe
    pier = rota[-1]
    por(adr, gs.casco_navio(12, 4.4, 1.8, MAD_V), T(pier + Vector((4.5, 3.0, -2.6))) @ R(-60, "Z"))
    for s in (-1, 1):
        viga(adr, pier + Vector((4.5 + s * 1.2, 3.0, -0.7)), pier + Vector((4.5 + s * 1.2 + 2.5, 3.0 + s * 1.2, -0.8)), 0.25, 0.25, MAD_CL, chanfro=0)  # remos
    viga(adr, pier + Vector((1.2, 0, 1.6)), pier + Vector((4.0, 2.0, -0.4)), 0.1, 0.1, CORDA, chanfro=0)
    for k in range(3):
        c = pier + Vector((-3 - k * 2.4, 3.4, -0.6))
        por(adr, kit.torno([(0.9, 0), (1.0, 1.2), (0.5, 2.2)], 8, (0.50, 0.40, 0.26), rng), T(c) @ R(80, "X"))
    # placa de aviso na margem
    pl = Vector((-LX - 2, -4, 0.8))
    viga(adr, pl, pl + Z * 5.0, 0.4, 0.4, MAD, chanfro=0.04)
    caixa(adr, pl + Vector((0, 0, 4.4)), (0.3, 4.6, 2.0), MAD_CL, giro=8, chanfro=0.06)
    for i in range(7):
        caixa(adr, pl + Vector((-0.18, -1.8 + i * 0.6, 4.7 if i < 4 else 4.1)), (0.04, 0.4, 0.5), PANO_VERM, chanfro=0, tremor=0.02)
    # margem: juncos, vitórias-régias, árvores mortas com barba-de-velho, pedras com musgo, vaga-lumes
    for i in range(140):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.88, 1.08)
        x, y = math.cos(a) * LX * d, math.sin(a) * LY * d
        b = Vector((x, y, h_fundo(x, y)))
        altj = rng.uniform(2.5, 5.0)
        viga(adr, b - Z * 0.3, b + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), altj)), 0.16, 0.16, tom(JUNCO, rng.uniform(0.8, 1.2)), chanfro=0, tremor=0.02)
        if rng.random() < 0.25:
            viga(adr, b + Z * altj, b + Z * (altj + 0.9), 0.35, 0.35, (0.42, 0.28, 0.16), chanfro=0.1)
    for i in range(30):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.3, 0.85)
        c = (math.cos(a) * LX * d, math.sin(a) * LY * d, NIVEL + 0.05)
        cilindro(adr, c, rng.uniform(0.8, 1.5), 0.08, tom((0.36, 0.56, 0.30), rng.uniform(0.9, 1.1)), lados=8)
        if rng.random() < 0.3:
            por(adr, kit.torno([(0.001, 0), (0.4, 0.2), (0.25, 0.5)], 6, (0.92, 0.62, 0.70), rng), T((c[0], c[1], NIVEL + 0.12)))
    for (x, y) in ((-48, 30), (44, 34), (52, -26), (-40, -36)):
        b = Vector((x, y, h_fundo(x, y)))
        tronco = [b]
        for k in range(5):
            tronco.append(tronco[-1] + Vector((rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4), 3.4)))
        for a_, b_ in zip(tronco, tronco[1:]):
            viga(adr, a_, b_, 1.6 - 0.2 * tronco.index(a_), 1.6 - 0.2 * tronco.index(a_), (0.34, 0.28, 0.22), chanfro=0.2)
        for k in range(4):
            g0 = tronco[2 + k % 3]
            g1 = g0 + Vector((rng.uniform(-6, 6), rng.uniform(-6, 6), rng.uniform(1, 4)))
            viga(adr, g0, g1, 0.5, 0.5, (0.34, 0.28, 0.22), chanfro=0.1)
            viga(adr, g1, g1 - Z * rng.uniform(2, 4), 0.5, 0.15, (0.46, 0.54, 0.40), chanfro=0)
    for i in range(18):
        a = rng.uniform(0, 2 * math.pi)
        x, y = math.cos(a) * LX * rng.uniform(1.02, 1.25), math.sin(a) * LY * rng.uniform(1.02, 1.25)
        pedra(adr, (x, y, h_fundo(x, y) - 0.4), rng.uniform(1.4, 3.0), ROCHA, achatar=0.55)
        caixa(adr, (x, y, h_fundo(x, y) + 0.8), (1.6, 1.4, 0.3), MUSGO, giro=rng.uniform(0, 90), chanfro=0.1, tremor=0.1)
    for i in range(40):
        c = (rng.uniform(-LX, LX), rng.uniform(-LY, LY), rng.uniform(1.5, 6))
        cilindro(brilho, c, 0.12, 0.2, (0.9, 1.0, 0.5), lados=4, tinta=1.0)
    for q in (rota[1], rota[4], rota[6]):
        viga(adr, q + Vector((0, 1.8, 0)), q + Vector((0, 1.8, 6.6)), 0.35, 0.35, MAD, chanfro=0.04)
        ep.lampiao(adr, brilho, q + Vector((0.0, 1.8, 6.8)), luzes)
    return dict(titulo="Lagoa dos Afogados", historia=HIST_LAGOA,
                medidas="lagoa de 116 x 88 studs, 9 de fundo; torre do sino até 22 acima da água",
                porta="passarela de 3,6 de largura; casa do Mergulhador 4,6 x 7,6 studs",
                interior="casa do Mergulhador (capacete de latão, bomba de ar, rede, o quadro e o relógio da vila)",
                cam=dict(frente=((-92, -86, 46), (0, -2, 0)), tras=((80, 74, 40), (0, 0, 2)),
                         detalhe=((-14, -30, 11), (4, -2, 11)), dentro=(tuple(mm @ Vector((-4.4, -2.6, 5.0))), tuple(mm @ Vector((4.0, 1.0, 3.4)))),
                         corte=((-30, -46, 26), (-6, -2, -5))),
                lentes=dict(frente=30, tras=30, detalhe=30, dentro=18, corte=22),
                nomes_vistas=dict(corte="sem a água: a vila afundada"),
                corte=None, debaixo=True, chao=None)


MARCOS = [("farol", farol), ("espinhaco", cume_espinhaco), ("lagoa", lagoa)]


# ============================================================ cena e saída

def chao_simples(raio, cor, todo=False):
    bm = kit.novo_bm()
    camada = bm.loops.layers.color["Col"]
    n = 40
    vs = {}
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = (i / n - 0.5) * 2 * raio, (j / n - 0.5) * 2 * raio
            vs[i, j] = bm.verts.new((x, y, -0.4 + 0.3 * math.sin(x * 0.11) * math.cos(y * 0.13)))
    for j in range(n):
        for i in range(n):
            f = bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
            c = f.calc_center_median()
            base = cor if (todo or math.hypot(c.x, c.y) < raio * 0.45) else gs.GRAMA
            mist = tuple(base[q] + ((gs.GRAMA_CLARA if not todo else tom(cor, 0.9))[q] - base[q]) * rng.random() * 0.25 for q in range(3))
            for lp in f.loops:
                lp[camada] = (*mist, 1)
    return bm


def material_agua():
    m = kit.criar_material("Agua", rugosidade=0.05)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Alpha"].default_value = 0.55
    try:
        m.blend_method = "BLEND"
    except AttributeError:
        pass
    return m


def main():
    so = None
    for a in sys.argv:
        if a.startswith("--so="):
            so = a.split("=", 1)[1].split(",")
    render = "--sem-render" not in sys.argv
    os.makedirs(ep.DIR_RENDER, exist_ok=True)
    os.makedirs(ep.DIR_FBX, exist_ok=True)
    fichas = {}
    for chave, fazer in MARCOS:
        if so and chave not in so:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mat = kit.criar_material("Madeira", rugosidade=0.85)
        mat_brilho = kit.criar_material("Brilho", emissao=3.0)
        mat_agua = material_agua()

        class Pecas(dict):
            def __missing__(self, k):
                self[k] = kit.novo_bm()
                return self[k]

        pecas = Pecas()
        brilho = kit.novo_bm()
        luzes = []
        info = fazer(pecas, brilho, luzes)
        objs, tris = {}, {}
        for nome, bm in list(pecas.items()) + [("Vidros", brilho)]:
            if not bm.faces:
                bm.free()
                continue
            mt = mat_brilho if nome == "Vidros" else (mat_agua if nome == "Agua" else mat)
            ob = kit.registrar(f"{chave}_{nome}", bm, mt)
            bpy.context.scene.collection.objects.link(ob)
            objs[nome] = ob
            tris[nome] = sum(len(pl.vertices) - 2 for pl in ob.data.polygons)
        print(chave, "triângulos:", tris, flush=True)
        bpy.ops.object.select_all(action="DESELECT")
        for nome, ob in objs.items():
            if nome != "Agua" and not nome.startswith("Previa"):  # a água vira Terrain/Part no Roblox; Previa* é só cenário
                ob.select_set(True)
        bpy.ops.export_scene.fbx(filepath=os.path.join(ep.DIR_FBX, f"{chave}.fbx"), use_selection=True, apply_unit_scale=True,
                                 axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", colors_type="SRGB")
        if render:
            if info.get("chao"):
                cfg = info["chao"]
                ob = kit.registrar("Chao", chao_simples(cfg["raio"], cfg["cor"], cfg.get("todo", False)), mat)
                bpy.context.scene.collection.objects.link(ob)
            bb = kit.novo_bm()
            alvo = Vector(info["cam"]["frente"][1])
            pos_b = info.get("boneco") or ((alvo.x - 14, alvo.y - 14, 0.0) if chave != "lagoa" else (-LAGOA_BONECO[0], LAGOA_BONECO[1], 2.0))
            ep.boneco(bb, pos_b, giro=30)
            ob = kit.registrar("Boneco", bb, mat)
            bpy.context.scene.collection.objects.link(ob)
            c, cam = ep.cena(luzes)
            c.cycles.samples = 40
            res = (1600, 1000)
            if "--rapido" in sys.argv:  # conferência durante a modelagem
                c.cycles.samples, res = 10, (960, 600)
            lentes = info.get("lentes", {})
            vistas = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--vistas=")), None)
            for vista, (de, para) in info["cam"].items():
                if vistas and vista not in vistas:
                    continue
                if vista == "corte" and info.get("corte"):
                    continue
                if vista == "dentro":
                    c.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
                if vista == "corte" and info.get("debaixo"):
                    objs["Agua"].hide_render = True
                ep.foto(c, cam, os.path.join(ep.DIR_RENDER, f"{chave}_{vista}.jpg"), de, para, lente=lentes.get(vista, 32), res=res)
                c.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
                if "Agua" in objs:
                    objs["Agua"].hide_render = False
            if info.get("corte"):
                cubo, mods = ep.cortar([o for n_, o in objs.items() if n_ not in ("Interior", "Agua")], info["corte"])
                de, para = info["cam"]["corte"]
                ep.foto(c, cam, os.path.join(ep.DIR_RENDER, f"{chave}_corte.jpg"), de, para, lente=lentes.get("corte", 30), res=res)
                for o, md in mods:
                    o.modifiers.remove(md)
                bpy.data.objects.remove(cubo, do_unlink=True)
        fichas[chave] = dict(titulo=info["titulo"], tris=tris, historia=info["historia"], nomes_vistas=info.get("nomes_vistas", {}),
                             **{k: v for k, v in info.items() if k in ("medidas", "porta", "interior")})
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, f"estrutura_{chave}.blend"))
    caminho = os.path.join(ep.DIR_RENDER, "fichas.json")
    antigo = json.load(open(caminho)) if os.path.exists(caminho) else {}
    antigo.update(fichas)
    json.dump(antigo, open(caminho, "w"), ensure_ascii=False, indent=1)


LAGOA_BONECO = (52.0, 4.0)

if __name__ == "__main__":
    main()
