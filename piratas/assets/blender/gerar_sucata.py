"""Ilha Sucata (jogo de piratas) modelada com o mesmo kit do Nexo do Despertar.

Usa assets/nexo/source/generate_nexo.py (torno, casco, bloco com chanfro, rochas lapidadas,
cores por vértice) para um visual low-poly trabalhado, nada de cubos/voxels.

Uso (bpy como módulo Python):
    python piratas/assets/blender/gerar_sucata.py            # gera piratas/assets/blender/sucata.blend
    python piratas/assets/blender/gerar_sucata.py --render   # e as prévias em piratas/docs/mockups/blender/

Escala: 1 unidade = 1 stud. X = leste, Y = norte (no Roblox, Z = -Y). Medidas das regiões =
mockup aprovado para estudo (piratas/docs/mockups/fonte/layout.js).
"""

import math
import os
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ_PIRATAS = os.path.abspath(os.path.join(AQUI, "..", ".."))
RAIZ = os.path.abspath(os.path.join(RAIZ_PIRATAS, ".."))
sys.path.insert(0, os.path.join(RAIZ, "assets", "nexo", "source"))
sys.dont_write_bytecode = True

import bpy  # noqa: E402  (antes de bmesh/mathutils)
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import generate_nexo as kit  # noqa: E402

SAIDA_BLEND = os.path.join(AQUI, "sucata.blend")
DIR_PREV = os.path.join(RAIZ_PIRATAS, "docs", "mockups", "blender")
rng = random.Random(7)

PASSO = 10  # studs entre vértices do terreno
AGUA = 0.0

REGIOES = {
    "porto": dict(x=-220, z=780, r=230),
    "praia": dict(x=470, z=690, r=260),
    "mata": dict(x=-660, z=40, r=390),
    "cidade": dict(x=720, z=-80, r=360),
    "espinhaco": dict(x=20, z=-330, r=300),
    "pe": dict(x=0, z=-770, r=260),
}
CAMINHOS = [("porto", "praia"), ("porto", "mata"), ("praia", "cidade"), ("mata", "espinhaco"),
            ("cidade", "espinhaco"), ("cidade", "pe"), ("mata", "pe"), ("porto", "espinhaco")]

# Rio Caído: nasce na bacia da cascata e corta a ilha até a Cidade Afogada (coords do Blender)
_RIO_BASE = [(0, 700), (110, 610), (260, 520), (400, 390), (520, 250), (630, 130), (700, 70)]
RIO = []
for _i in range(len(_RIO_BASE) - 1):
    for _k in range(8):
        _t = _k / 8
        _a, _b = _RIO_BASE[_i], _RIO_BASE[_i + 1]
        _x, _y = _a[0] + (_b[0] - _a[0]) * _t, _a[1] + (_b[1] - _a[1]) * _t
        _n = (-(_b[1] - _a[1]), _b[0] - _a[0])
        _l = math.hypot(*_n)
        _w = math.sin((_i * 8 + _k) * 0.55) * 26
        RIO.append((_x + _n[0] / _l * _w, _y + _n[1] / _l * _w))
RIO.append(_RIO_BASE[-1])

# Zonas de jogo, no padrão dos jogos de pirata do Roblox: cada região é uma "ilha" com faixa de
# nível, NPC de missão (!), 2 acampamentos de inimigos em clareiras e uma arena de chefe.
# Posições em coords do Blender, relativas ao centro da região. A cor marca a zona (bandeiras).
ZONAS = {
    "praia": dict(nivel="1-10", cor=(0.95, 0.80, 0.35), npc=(-90, 60), campos=[(130, -60), (-170, -100)], chefe=(-40, -150)),
    "mata": dict(nivel="10-25", cor=(0.35, 0.80, 0.40), npc=(250, -200), campos=[(-150, 130), (-90, -170)], chefe=(40, 60)),
    "cidade": dict(nivel="25-45", cor=(0.35, 0.70, 0.95), npc=(-300, -40), campos=[(-210, 260), (280, 240)], chefe=(150, -130)),
    "espinhaco": dict(nivel="45-70", cor=(0.85, 0.45, 0.30), npc=(-30, -290), campos=[(-230, 60), (230, -80)], chefe=(0, 0)),
    "pe": dict(nivel="70-90", cor=(0.75, 0.35, 0.85), npc=(-150, -330), campos=[(-280, -170), (290, -260)], chefe=(0, -205)),
}
RAIO_CAMPO = 46


def campos_do_mapa():
    """[(x, y)] de todos os acampamentos (clareiras planas)."""
    saida = []
    for nome, z in ZONAS.items():
        c = P2(nome) if nome in REGIOES else Vector((0, 0))
        for dx, dy in z["campos"]:
            saida.append(Vector((c.x + dx, c.y + dy)))
    return saida


def pontos_livres():
    """Lugares que o preenchimento não pode cobrir: acampamentos, NPCs, praça e lojas."""
    pts = [(c, RAIO_CAMPO + 8) for c in campos_do_mapa()]
    for nome, z in ZONAS.items():
        pts.append((P2(nome) + Vector(z["npc"]), 30))
    pts.append((P2("porto") + Vector((0, 70)), 70))
    return pts


# paleta
GRAMA = (0.43, 0.60, 0.30)
GRAMA_CLARA = (0.55, 0.68, 0.34)
GRAMA_MATA = (0.20, 0.42, 0.24)
AREIA = (0.93, 0.84, 0.60)
AREIA_MOLHADA = (0.70, 0.64, 0.48)
FUNDO_MAR = (0.32, 0.48, 0.50)
TERRA = (0.62, 0.46, 0.30)
ROCHA = (0.52, 0.49, 0.46)
ROCHA_ESC = (0.38, 0.36, 0.36)
PEDRA_RUINA = (0.80, 0.77, 0.70)
PEDRA_AZUL = (0.55, 0.64, 0.66)
MADEIRA = (0.42, 0.26, 0.14)
MADEIRA_CLARA = (0.62, 0.42, 0.24)
MADEIRA_VELHA = (0.50, 0.40, 0.30)
VELA = (0.94, 0.91, 0.82)
OURO = (0.92, 0.72, 0.30)
FERRO = (0.24, 0.23, 0.25)
VERMELHO = (0.68, 0.20, 0.18)
LANTERNA = (1.0, 0.72, 0.30)


def P2(nome):
    r = REGIOES[nome]
    return Vector((r["x"], -r["z"]))


def no(nome):
    """Onde as trilhas chegam: no Espinhaço é o pé da montanha (a subida é a trilha em zigue-zague)."""
    if nome == "espinhaco":
        return P2("espinhaco") + Vector((0, -250))
    return P2(nome)


def suave(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# ============================================================ relevo (contínuo, sem degraus)

def borda(a):
    return 1 + 0.07 * math.sin(a * 5 + 1) + 0.05 * math.sin(a * 11 + 2) + 0.03 * math.sin(a * 23)


def mascara(x, y):
    z = -y
    a = math.atan2(z, x)
    d = math.sqrt((x / (1200 * borda(a))) ** 2 + (z / (1000 * borda(a))) ** 2)
    if z < -760:
        d = max(d, (-z) / 860)
    return d


def ruido(x, y):
    return (math.sin(x * 0.011) * math.cos(y * 0.013) + 0.6 * math.sin(x * 0.023 + 1.7) * math.sin(y * 0.019 + 0.4)
            + 0.3 * math.sin(x * 0.05 + y * 0.04))


def dist(x, y, nome):
    return (Vector((x, y)) - P2(nome)).length


_CENTROS = {}


def altura(x, y):
    h = altura_base(x, y)
    for c in campos_do_mapa():
        dd = (Vector((x, y)) - c).length
        if dd < RAIO_CAMPO + 20:
            chave = (round(c.x), round(c.y))
            if chave not in _CENTROS:
                _CENTROS[chave] = max(altura_base(c.x, c.y), 4.0)
            k = 1 - suave(RAIO_CAMPO, RAIO_CAMPO + 20, dd)
            h = h * (1 - k) + _CENTROS[chave] * k
    return h


def altura_base(x, y):
    d = mascara(x, y)
    # fundo do mar descendo a partir da costa
    if d >= 1.0:
        return -6 - min((d - 1) * 220, 40) + ruido(x, y) * 2
    h = 2 + suave(0.0, 0.16, 1 - d) * 10 + ruido(x, y) * 4
    # Espinhaço: montanha alongada com ombros
    e = REGIOES["espinhaco"]
    dx, dy = x - e["x"], y + e["z"]
    rot = math.radians(-20)
    u = dx * math.cos(rot) - dy * math.sin(rot)
    v = dx * math.sin(rot) + dy * math.cos(rot)
    re = math.sqrt((u / 330) ** 2 + (v / 240) ** 2)
    if re < 1.5:
        h += 405 * max(0.0, 1 - re) ** 1.6 + 34 * max(0.0, 1.5 - re) + ruido(x * 3, y * 3) * 10 * max(0, 1 - re)
    # platôs com borda íngreme (o terreno em degraus naturais dos jogos de ilha do Roblox)
    for cx, cy, r, alt in ((-430, 470, 210, 34), (930, 520, 190, 30), (-980, -420, 170, 26), (280, -380, 140, 18)):
        dp = math.hypot(x - cx, y - cy) / (r * (1 + 0.15 * math.sin(math.atan2(y - cy, x - cx) * 4)))
        h += alt * (1 - suave(0.86, 1.0, dp))
    # Mata: colinas
    rm = dist(x, y, "mata") / REGIOES["mata"]["r"]
    if rm < 1.15:
        h += (1.15 - rm) * 16 + ruido(x * 2.1, y * 1.7) * 7
    # Cidade Afogada: o chão afunda e o mar entra
    ac = math.atan2(y + REGIOES["cidade"]["z"], x - REGIOES["cidade"]["x"])
    rc = dist(x, y, "cidade") / (REGIOES["cidade"]["r"] * (1 + 0.16 * math.sin(ac * 3 + 0.5) + 0.08 * math.sin(ac * 7)))
    if rc < 1.0:
        h = h * suave(0.55, 1.0, rc) + (-10 + ruido(x * 3, y * 3) * 3) * (1 - suave(0.55, 1.0, rc))
    # Pé da Cascata: bacia funda + margem de pedra
    rp = dist(x, y, "pe") / 165
    if rp < 1.0:
        h = -16 + rp * 6
    elif rp < 1.8:
        h = max(h, 16 + (rp - 1) * 12 + ruido(x * 4, y * 4) * 3)
    # Porto e Praia: chão baixo e plano
    for nome, alvo in (("porto", 6), ("praia", 3)):
        rr = dist(x, y, nome) / REGIOES[nome]["r"]
        k = 1 - suave(0.55, 1.0, rr)
        h = h * (1 - k) + (alvo + ruido(x * 2, y * 2)) * k
    # costa: praia em quase toda a volta; falésias no nordeste e no oeste
    falesia = max(suave(500, 700, y) * suave(500, 800, x), suave(-700, -900, x) * suave(-200, 200, y))
    if d > 0.9:
        praia_h = 1.5 + (1 - d) / 0.1 * 4
        h = praia_h * (1 - falesia) + h * falesia if d < 0.965 else min(h, praia_h)
    # Rio Caído: leito abaixo do nível do mar, margens em rampa
    dr = distancia_rio(x, y)
    if dr < 28 and d < 0.97:
        k = suave(9, 28, dr)
        h = h * k + (-5 + ruido(x * 5, y * 5)) * (1 - k)
    # trilhas levemente afundadas
    if distancia_caminho(x, y) < 12:
        h -= 0.8
    return h


_seg = []


def segmentos():
    if _seg:
        return _seg
    for a, b in CAMINHOS:
        A, B = no(a), no(b)
        ab = B - A
        normal = Vector((-ab.y, ab.x)).normalized()
        anterior = A
        for k in range(1, 25):
            t = k / 24
            p = A + ab * t + normal * math.sin(t * math.pi) * ab.length * 0.08
            _seg.append((anterior, p))
            anterior = p
    # trilha em zigue-zague subindo o Espinhaço
    e = P2("espinhaco")
    pts = [e + Vector((0, -250))]
    for k in range(7):
        pts.append(e + Vector(((1 if k % 2 else -1) * (150 - k * 18), -210 + k * 32)))
    pts.append(e)
    for i in range(len(pts) - 1):
        _seg.append((pts[i], pts[i + 1]))
    return _seg


def distancia_rio(x, y):
    p = Vector((x, y))
    melhor = 1e9
    for i in range(len(RIO) - 1):
        a, b = Vector(RIO[i]), Vector(RIO[i + 1])
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        melhor = min(melhor, (p - (a + ab * t)).length)
    return melhor


def costa(graus, frac=0.92):
    """Ponto na direção `graus` (0 = leste, 90 = norte) onde a máscara vale `frac`."""
    a = math.radians(graus)
    r0, r1 = 0.0, 1600.0
    for _ in range(30):
        rm = (r0 + r1) / 2
        if mascara(math.cos(a) * rm, math.sin(a) * rm) < frac:
            r0 = rm
        else:
            r1 = rm
    return Vector((math.cos(a) * r0, math.sin(a) * r0))


def distancia_caminho(x, y):
    p = Vector((x, y))
    melhor = 1e9
    for a, b in segmentos():
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-6)))
        melhor = min(melhor, (p - (a + ab * t)).length)
    return melhor


def cor_terreno(x, y, h, inclinacao):
    if h < -1.5:
        if distancia_rio(x, y) < 26:
            return mix(AREIA_MOLHADA, (0.40, 0.46, 0.40), 0.5)
        return mix(AREIA_MOLHADA, FUNDO_MAR, suave(-2, -14, h))
    d = mascara(x, y)
    cor = mix(GRAMA, GRAMA_CLARA, 0.5 + 0.5 * math.sin(x * 0.02 + y * 0.015))
    rm = dist(x, y, "mata") / REGIOES["mata"]["r"]
    cor = mix(cor, GRAMA_MATA, 1 - suave(0.7, 1.05, rm))
    ac = math.atan2(y + REGIOES["cidade"]["z"], x - REGIOES["cidade"]["x"])
    rc = dist(x, y, "cidade") / (REGIOES["cidade"]["r"] * (1 + 0.16 * math.sin(ac * 3 + 0.5) + 0.08 * math.sin(ac * 7)))
    cor = mix(cor, PEDRA_AZUL, (1 - suave(0.6, 1.0, rc)) * 0.6)
    # rocha: encostas íngremes e alto
    rocha = max(suave(0.55, 0.95, inclinacao), suave(70, 140, h))
    cor = mix(cor, mix(ROCHA, ROCHA_ESC, suave(200, 380, h)), rocha)
    # areia na costa
    cor = mix(cor, AREIA, max(suave(0.86, 0.94, d), suave(4.5, 2.0, h)))
    rpr = dist(x, y, "praia") / REGIOES["praia"]["r"]
    cor = mix(cor, AREIA, 1 - suave(0.6, 0.95, rpr))
    # trilhas de terra
    dc = distancia_caminho(x, y)
    cor = mix(cor, TERRA, 1 - suave(9, 16, dc))
    return cor


def terreno():
    bm = kit.novo_bm()
    camada = bm.loops.layers.color["Col"]
    xs = range(-1400, 1401, PASSO)
    ys = range(-1150, 1251, PASSO)
    grade = {}
    for iy, y in enumerate(ys):
        for ix, x in enumerate(xs):
            jx = rng.uniform(-2.5, 2.5)
            jy = rng.uniform(-2.5, 2.5)
            h = altura(x + jx, y + jy)
            grade[(ix, iy)] = bm.verts.new((x + jx, y + jy, h))
    nx, ny = len(xs), len(ys)
    for iy in range(ny - 1):
        for ix in range(nx - 1):
            a, b = grade[(ix, iy)], grade[(ix + 1, iy)]
            c, d = grade[(ix + 1, iy + 1)], grade[(ix, iy + 1)]
            tris = ((a, b, c), (a, c, d)) if (ix + iy) % 2 == 0 else ((a, b, d), (b, c, d))
            for t in tris:
                bm.faces.new(t)
    bm.normal_update()
    # cor por vértice (gradiente liso, como o terreno liso do Roblox) com leve variação
    cores = {}
    for v in bm.verts:
        inc = 1 - max(v.normal.z, 0)
        cor = cor_terreno(v.co.x, v.co.y, v.co.z, inc)
        var = 0.97 + rng.random() * 0.05
        cores[v] = (cor[0] * var, cor[1] * var, cor[2] * var, 1.0)
    for f in bm.faces:
        f.smooth = True
        for l in f.loops:
            l[camada] = cores[l.vert]
    print("triângulos do terreno:", len(bm.faces))
    return bm


def chao(x, y):
    return altura(x, y)


# ============================================================ peças

def T(c):
    return Matrix.Translation(Vector(c))


def R(graus, eixo):
    return Matrix.Rotation(math.radians(graus), 4, eixo)


def S(x, y=None, z=None):
    return Matrix.Diagonal((x, y if y is not None else x, z if z is not None else x, 1))


def por(bm, pedaco, matriz):
    kit.juntar(bm, pedaco, matriz)


def casco_virado(L, W, H, cor):
    """Casco de barco de cabeça para baixo (as casas do Porto): proa pontuda, quilha em cima."""
    pts = []
    for i in range(13):
        t = i / 12
        x = (t - 0.5) * L
        afina = math.sin(t * math.pi) ** 0.6
        for k in range(7):
            a = k / 6 * math.pi
            pts.append((x, math.cos(a) * W / 2 * afina, math.sin(a) * H * (0.4 + 0.6 * afina)))
    return kit.casco(pts, cor, rng.uniform(0.9, 1.05), chanfro=0.4)


def casco_navio(L, W, H, cor):
    """Casco de navio em pé (fundo em V)."""
    pts = []
    for i in range(13):
        t = i / 12
        x = (t - 0.5) * L
        afina = math.sin(t * math.pi) ** 0.5
        for k in range(7):
            a = math.pi + k / 6 * math.pi
            pts.append((x, math.cos(a) * W / 2 * afina, H + math.sin(a) * H * afina))
        pts.append((x, W / 2 * afina, H * (1.1 if t > 0.8 else 1.0)))
        pts.append((x, -W / 2 * afina, H * (1.1 if t > 0.8 else 1.0)))
    return kit.casco(pts, cor, 1.0, chanfro=0.3)


def vela(larg, alt, bojo, cor):
    """Vela curva (grade com barriga), aberta dos dois lados."""
    bm = kit.novo_bm()
    n, m = 6, 6
    vs = {}
    for i in range(n + 1):
        for j in range(m + 1):
            u, v = i / n, j / m
            vs[(i, j)] = bm.verts.new(((u - 0.5) * larg, math.sin(u * math.pi) * math.sin(v * math.pi) * bojo, v * alt))
    for i in range(n):
        for j in range(m):
            bm.faces.new((vs[(i, j)], vs[(i + 1, j)], vs[(i + 1, j + 1)], vs[(i, j + 1)]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.4)
    kit.pintar(bm, cor, 1.0, topo_claro=0.1)
    return bm


def barril(cor=MADEIRA_CLARA):
    return kit.torno([(0.001, 0), (1.6, 0), (2.0, 1.4), (2.1, 2.2), (2.0, 3.0), (1.6, 4.4), (0.001, 4.4)], 10, cor, rng)


def caixote(t=4.0):
    return kit.bloco(t, t, t, rng, MADEIRA_CLARA, chanfro=0.25, tremor=0.08)


def bau():
    bm = kit.novo_bm()
    kit.juntar(bm, kit.bloco(6, 4, 3.4, rng, MADEIRA, chanfro=0.2), T((0, 0, 1.7)))
    kit.juntar(bm, kit.torno([(2.0, -3), (2.0, 3)], 10, MADEIRA_CLARA, rng), T((0, 0, 3.4)) @ R(90, "Y") @ S(1, 1.0, 1))
    for x in (-2.6, 2.6):
        kit.juntar(bm, kit.bloco(0.5, 4.3, 5.6, rng, OURO, chanfro=0.1, tremor=0.0), T((x, 0, 2.6)))
    return bm


def poste_lanterna(bm, brilho, c):
    h = chao(c.x, c.y)
    por(bm, kit.torno([(0.5, 0), (0.4, 9), (0.001, 9.2)], 6, MADEIRA, rng), T((c.x, c.y, h)))
    por(bm, kit.bloco(3, 0.4, 0.4, rng, MADEIRA, chanfro=0.05, tremor=0.0), T((c.x + 1.2, c.y, h + 8.6)))
    por(brilho, kit.torno([(0.001, 0), (0.9, 0.2), (1.0, 1.6), (0.001, 2.0)], 6, LANTERNA, rng, tinta=1.0), T((c.x + 2.4, c.y, h + 6.4)))


def rocha(bm, c, tam, achatar=1.0, rot=0):
    por(bm, kit.fazer_rocha(rng.randint(1, 99999), tam), T((c[0], c[1], c[2])) @ R(rot, "Z") @ S(1, 1, achatar))


# ============================================================ regiões

def porto(bm, brilho):
    p = P2("porto")
    for i in range(14):
        ang = i / 14 * math.pi * 2 + rng.uniform(-0.1, 0.1)
        rr = 95 + (i % 3) * 42
        c = p + Vector((math.cos(ang) * rr, math.sin(ang) * rr * 0.8))
        if (c - (p + Vector((0, 70)))).length < 85:
            continue
        h = chao(c.x, c.y)
        L, W, H = rng.uniform(38, 52), rng.uniform(15, 19), rng.uniform(11, 14)
        giro = math.degrees(ang) + 90
        base = T((c.x, c.y, h - 1.5)) @ R(giro, "Z")
        por(bm, casco_virado(L, W, H, MADEIRA if i % 2 else MADEIRA_VELHA), base)
        por(bm, kit.bloco(L * 0.9, 1.6, 2.0, rng, MADEIRA_CLARA, chanfro=0.3), base @ T((0, 0, H * 1.0)))  # quilha
        por(bm, kit.bloco(4.5, 1.2, 7.5, rng, (0.18, 0.12, 0.08), chanfro=0.2), base @ T((0, -W * 0.48, 3.8)))  # porta
        for sx in (-L * 0.25, L * 0.25):  # janelas redondas
            por(brilho, kit.torno([(1.4, 0), (1.4, 0.6)], 10, LANTERNA, rng, tinta=1.0), base @ T((sx, -W * 0.46, 6.5)) @ R(90, "X"))
        por(bm, kit.torno([(1.3, 0), (1.1, 8), (1.6, 8), (1.6, 9.5)], 8, FERRO, rng), base @ T((L * 0.2, W * 0.1, H * 0.9)))  # chaminé
        poste_lanterna(bm, brilho, c + Vector((math.cos(ang), math.sin(ang))) * 30)
    # Navio-Taverna: navio inteiro encalhado no centro
    h = chao(p.x, p.y)
    base = T((p.x, p.y, h - 6)) @ R(12, "Z") @ R(4, "X")
    por(bm, casco_navio(90, 26, 12, MADEIRA), base)
    por(bm, kit.bloco(70, 22, 1.2, rng, MADEIRA_CLARA, chanfro=0.2), base @ T((0, 0, 12.5)))
    por(bm, kit.bloco(22, 18, 10, rng, MADEIRA_VELHA, chanfro=0.4), base @ T((-26, 0, 18)))
    for mx, alt in ((-5, 70), (22, 56)):
        por(bm, kit.torno([(1.6, 0), (1.1, alt)], 8, MADEIRA, rng), base @ T((mx, 0, 12)))
        por(bm, kit.torno([(0.8, -16), (0.8, 16)], 6, MADEIRA, rng), base @ T((mx, 0, 12 + alt * 0.8)) @ R(90, "X"))
        por(bm, vela(30, alt * 0.55, 6, VELA), base @ T((mx, 1.2, 12 + alt * 0.2)) @ R(90, "Z"))
    por(bm, kit.torno([(0.001, 0), (6, 0), (6, 1)], 12, OURO, rng), base @ T((-26, -9.2, 18)) @ R(90, "X"))  # placa
    # cais
    cais = p + Vector((0, -230))
    for k in range(3):
        cx = cais.x - 60 + k * 60
        for j in range(9):
            y = cais.y - j * 14
            por(bm, kit.bloco(12, 13, 1.4, rng, MADEIRA_CLARA, chanfro=0.15, tremor=0.15), T((cx, y, 3.5)) @ R(rng.uniform(-3, 3), "Z"))
            for sx in (-5, 5):
                por(bm, kit.torno([(0.9, -10), (0.9, 4.5)], 6, MADEIRA, rng), T((cx + sx, y, 0)))
    for j in range(16):
        por(bm, kit.bloco(13.5, 12, 1.4, rng, MADEIRA_CLARA, chanfro=0.15, tremor=0.15), T((cais.x - 100 + j * 13.3, cais.y - 132, 3.5)))
    # barcos atracados
    for k in range(2):
        por(bm, casco_navio(26, 9, 4, MADEIRA_VELHA), T((cais.x - 30 + k * 60, cais.y - 100, -3)) @ R(90, "Z"))
    # barris e caixotes pela vila
    for i in range(30):
        c = p + Vector((rng.uniform(-150, 150), rng.uniform(-130, 130)))
        if (c - p).length < 60:
            continue
        por(bm, barril() if i % 2 else caixote(rng.uniform(3, 5)), T((c.x, c.y, chao(c.x, c.y))) @ R(rng.uniform(0, 90), "Z"))


def praia(bm):
    p = P2("praia")
    # costelas de um navio enorme meio enterrado
    q = p + Vector((-80, 40))
    for k in range(9):
        x = q.x + k * 12
        for lado in (-1, 1):
            for s in range(5):
                a = math.radians(s * 18)
                por(bm, kit.bloco(2.2, 2.2, 9, rng, (0.88, 0.84, 0.74), chanfro=0.2, tremor=0.1),
                    T((x, q.y + lado * (14 - math.cos(a) * 14 + 2), 2 + math.sin(a) * 22)) @ R(lado * (-90 + s * 18) * 0.0 + lado * s * 16, "X"))
    por(bm, kit.bloco(110, 3, 3, rng, (0.86, 0.82, 0.72), chanfro=0.3), T((q.x + 48, q.y, 1.5)))  # espinha (quilha)
    # meio casco tombado
    por(bm, casco_navio(60, 22, 10, MADEIRA_VELHA), T((p.x + 120, p.y - 60, -4)) @ R(-30, "Z") @ R(35, "X"))
    # mastro gigante cravado com vela rasgada
    m = p + Vector((60, 20))
    por(bm, kit.torno([(4.5, 0), (2.5, 150)], 10, MADEIRA, rng), T((m.x, m.y, chao(m.x, m.y) - 8)) @ R(14, "Y"))
    por(bm, vela(50, 40, 8, VELA), T((m.x + 22, m.y, 95)) @ R(14, "Y") @ R(90, "Z"))
    # tábuas, mastros, caixotes, barris e baús do tutorial
    for i in range(50):
        c = p + Vector((rng.uniform(-230, 230), rng.uniform(-200, 130)))
        h = chao(c.x, c.y)
        por(bm, kit.bloco(rng.uniform(14, 34), 3.2, 1.2, rng, MADEIRA_VELHA, chanfro=0.15, tremor=0.2),
            T((c.x, c.y, h + 0.6)) @ R(rng.uniform(0, 180), "Z") @ R(rng.uniform(-12, 12), "X"))
    for i in range(16):
        c = p + Vector((rng.uniform(-220, 220), rng.uniform(-170, 120)))
        por(bm, barril(MADEIRA_VELHA) if i % 3 else caixote(), T((c.x, c.y, chao(c.x, c.y) - 0.5)) @ R(rng.uniform(-30, 30), "X"))
    for i in range(5):
        c = p + Vector((-150 + i * 46, -60 + (i % 2) * 18))
        por(bm, bau(), T((c.x, c.y, chao(c.x, c.y))) @ R(rng.uniform(-30, 30), "Z"))
    for i in range(14):
        c = p + Vector((rng.uniform(-240, 240), rng.uniform(-230, -120)))
        rocha(bm, (c.x, c.y, chao(c.x, c.y) - 1), rng.uniform(5, 14), 0.7, rng.uniform(0, 360))


def arvore(bm, c, alt, gigante=False):
    h = chao(c.x, c.y)
    r0 = alt * (0.08 if gigante else 0.06)
    por(bm, kit.torno([(r0 * 1.6, 0), (r0, alt * 0.15), (r0 * 0.7, alt * 0.85), (r0 * 0.5, alt)], 8, (0.36, 0.26, 0.18), rng), T((c.x, c.y, h - 1)))
    for k in range(5):  # raízes
        a = k / 5 * math.pi * 2 + rng.uniform(-0.3, 0.3)
        por(bm, kit.espinho((c.x, c.y, h + r0 * 1.2), (c.x + math.cos(a) * r0 * 3.5, c.y + math.sin(a) * r0 * 3.5, h - 1), r0 * 0.8, (0.33, 0.24, 0.16)), Matrix.Identity(4))
    copa = 3 if not gigante else 6
    for k in range(copa):
        off = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.4))) * alt * 0.22
        raio = alt * rng.uniform(0.2, 0.3)
        bola = kit.novo_bm()
        bmesh.ops.create_icosphere(bola, subdivisions=2, radius=raio)
        kit.tremer(bola, rng, raio * 0.06)
        kit.pintar(bola, mix(GRAMA_MATA, (0.30, 0.55, 0.32), rng.random()), rng.uniform(0.85, 1.1), topo_claro=0.35)
        por(bm, bola, T((c.x + off.x, c.y + off.y, h + alt * 0.95 + off.z)) @ S(1, 1, 0.75))


def mata(bm, neblina, agua):
    m = P2("mata")
    for i in range(110):
        a = rng.uniform(0, math.pi * 2)
        rr = math.sqrt(rng.random()) * REGIOES["mata"]["r"] * 1.0
        c = m + Vector((math.cos(a) * rr, math.sin(a) * rr))
        if distancia_caminho(c.x, c.y) < 18 or chao(c.x, c.y) < 4:
            continue
        if any((c - q).length < r for q, r in pontos_livres()):
            continue
        arvore(bm, c, rng.uniform(45, 85))
    for k in range(6):  # gigantes
        a = k / 6 * math.pi * 2 + 0.4
        c = m + Vector((math.cos(a), math.sin(a))) * 170
        if any((c - q).length < r for q, r in pontos_livres()):
            continue
        arvore(bm, c, rng.uniform(130, 170), gigante=True)
    # clareira com a árvore torta (futura 1ª fruta)
    c = m + Vector((40, 60))
    h = chao(c.x, c.y)
    por(bm, kit.torno([(4, 0), (2.5, 60)], 8, (0.30, 0.22, 0.15), rng), T((c.x, c.y, h)) @ R(24, "X"))
    bola = kit.novo_bm()
    bmesh.ops.create_icosphere(bola, subdivisions=1, radius=20)
    kit.tremer(bola, rng, 2)
    kit.pintar(bola, (0.55, 0.32, 0.58), 1.0, topo_claro=0.3)
    por(bm, bola, T((c.x, c.y + 24, h + 58)) @ S(1, 1, 0.7))
    # poças e neblina baixa
    for i in range(22):
        c = m + Vector((rng.uniform(-330, 330), rng.uniform(-300, 300)))
        if distancia_caminho(c.x, c.y) < 18:
            continue
        r = rng.uniform(10, 26)
        por(agua, kit.torno([(r, 0), (r * 0.98, 0.3), (0.001, 0.35)], 14, (0.45, 0.70, 0.75), rng, tinta=1.0), T((c.x, c.y, chao(c.x, c.y) + 0.4)) @ S(1, rng.uniform(0.6, 1.0), 1))
    for i in range(0):  # a névoa vira efeito de atmosfera no Roblox
        c = m + Vector((rng.uniform(-300, 300), rng.uniform(-280, 280)))
        bola = kit.novo_bm()
        bmesh.ops.create_icosphere(bola, subdivisions=2, radius=1)
        kit.pintar(bola, (1, 1, 1), 1.0, topo_claro=0.0)
        por(neblina, bola, T((c.x, c.y, chao(c.x, c.y) + rng.uniform(25, 45))) @ S(rng.uniform(70, 110), rng.uniform(50, 80), rng.uniform(16, 24)))


def predio(bm, c, lado, alt, inclina, giro):
    base = T((c.x, c.y, chao(c.x, c.y) - 4)) @ R(giro, "Z") @ R(inclina, "X")
    por(bm, kit.bloco(lado, lado, alt, rng, PEDRA_RUINA, chanfro=0.6, tremor=0.4), base @ T((0, 0, alt / 2)))
    por(bm, kit.bloco(lado + 3, lado + 3, 2.5, rng, (0.66, 0.66, 0.62), chanfro=0.4), base @ T((0, 0, alt * 0.35)))
    if rng.random() < 0.6:  # telhado cônico
        por(bm, kit.torno([(lado * 0.75, 0), (0.001, lado * 0.9)], 8, (0.36, 0.52, 0.58), rng), base @ T((0, 0, alt)))
    else:  # topo quebrado
        for k in range(4):
            por(bm, kit.bloco(lado * 0.3, lado * 0.3, rng.uniform(3, 9), rng, PEDRA_RUINA, chanfro=0.3), base @ T(((k % 2 - 0.5) * lado * 0.6, (k // 2 - 0.5) * lado * 0.6, alt + 2)))
    for k in range(int(alt // 14)):  # janelas escuras
        por(bm, kit.bloco(lado * 0.25, 0.8, 5, rng, (0.20, 0.24, 0.26), chanfro=0.1, tremor=0.0), base @ T((0, -lado / 2, 10 + k * 14)))


def coluna(bm, c, alt, inclina=0.0, giro=0.0):
    base = T((c.x, c.y, chao(c.x, c.y) - 2)) @ R(giro, "Z") @ R(inclina, "X")
    por(bm, kit.torno([(4.6, 0), (4.6, 2), (3.4, 3), (3.4, alt - 3), (4.4, alt - 2), (4.4, alt)], 12, PEDRA_RUINA, rng, estrela=0.08), base)


def arco(bm, c, raio, larg, giro):
    base = T((c.x, c.y, chao(c.x, c.y) - 2)) @ R(giro, "Z")
    for lado in (-1, 1):
        por(bm, kit.bloco(larg, larg, raio * 1.2, rng, PEDRA_RUINA, chanfro=0.5), base @ T((lado * raio, 0, raio * 0.6)))
    peca = kit.cunha(raio - larg / 2, raio + larg / 2, 0, math.pi, -larg / 2, larg / 2, rng, PEDRA_RUINA, chanfro=0.4, arcos=8)
    por(bm, peca, base @ T((0, 0, raio * 1.2)) @ R(90, "X"))


def cidade(bm):
    c0 = P2("cidade")
    for i in range(20):
        a = rng.uniform(0, math.pi * 2)
        rr = 60 + math.sqrt(rng.random()) * 250
        c = c0 + Vector((math.cos(a) * rr, math.sin(a) * rr))
        predio(bm, c, rng.uniform(16, 30), rng.uniform(40, 110), rng.uniform(-22, 22), rng.uniform(0, 90))
    for i in range(16):
        a = i / 16 * math.pi * 2
        c = c0 + Vector((math.cos(a), math.sin(a))) * 110
        coluna(bm, c, rng.uniform(20, 45), rng.uniform(-15, 15), rng.uniform(0, 360))
    arco(bm, c0 + Vector((0, 40)), 26, 9, 10)
    arco(bm, c0 + Vector((-160, 120)), 20, 7, -40)
    # palácio caído de lado, com cúpula
    pal = c0 + Vector((150, -130))
    base = T((pal.x, pal.y, 2)) @ R(30, "Z") @ R(72, "Y")
    por(bm, kit.bloco(110, 70, 48, rng, (0.84, 0.80, 0.72), chanfro=0.8, tremor=0.5), base)
    por(bm, kit.torno([(26, 0), (25, 10), (18, 22), (8, 28), (0.001, 30)], 16, (0.40, 0.56, 0.62), rng), base @ T((0, 0, 24)))
    for k in range(5):
        por(bm, kit.bloco(8, 70, 20, rng, (0.74, 0.70, 0.62), chanfro=0.4), base @ T((-50 + k * 25, 0, -30)))
    # rei sem cabeça
    rei = c0 + Vector((-120, -60))
    h = chao(rei.x, rei.y)
    por(bm, kit.torno([(10, 0), (10, 6), (8, 8), (8, 12)], 8, (0.66, 0.66, 0.62), rng), T((rei.x, rei.y, h - 2)))
    por(bm, kit.bloco(10, 7, 22, rng, PEDRA_RUINA, chanfro=0.6), T((rei.x, rei.y, h + 21)))
    por(bm, kit.bloco(26, 6, 6, rng, PEDRA_RUINA, chanfro=0.5), T((rei.x, rei.y, h + 31)))
    por(bm, kit.bloco(14, 8, 3, rng, OURO, chanfro=0.3), T((rei.x, rei.y - 2, h + 26)))
    # pedras e entulho
    for i in range(40):
        c = c0 + Vector((rng.uniform(-320, 320), rng.uniform(-300, 300)))
        rocha(bm, (c.x, c.y, chao(c.x, c.y) - 1), rng.uniform(3, 9), 0.6, rng.uniform(0, 360))


def farol(bm, brilho, c, h):
    perfil = [(13, 0), (13, 3), (11, 4), (9.5, 40), (10.5, 41), (10.5, 43), (8, 44), (8, 45)]
    por(bm, kit.torno(perfil, 14, (0.95, 0.93, 0.88), rng, tinta=1.0), T((c.x, c.y, h)))
    for z in (12, 26):
        por(bm, kit.torno([(10.6, 0), (10.3, 5)], 14, VERMELHO, rng, tinta=1.0), T((c.x, c.y, h + z)))
    por(brilho, kit.torno([(6, 0), (6, 9)], 12, LANTERNA, rng, tinta=1.0), T((c.x, c.y, h + 45)))
    for k in range(6):
        a = k / 6 * math.pi * 2
        por(bm, kit.bloco(0.8, 0.8, 9, rng, FERRO, chanfro=0.0, tremor=0.0), T((c.x + math.cos(a) * 6.5, c.y + math.sin(a) * 6.5, h + 49.5)))
    por(bm, kit.torno([(9, 0), (0.001, 10)], 14, VERMELHO, rng, tinta=1.0), T((c.x, c.y, h + 54)))
    por(bm, kit.torno([(15, 0), (15, 1.2)], 16, FERRO, rng), T((c.x, c.y, h + 43)))  # varanda


def espinhaco(bm, brilho):
    e = P2("espinhaco")
    topo, ht = e, chao(e.x, e.y)
    for dx in range(-90, 91, 10):
        for dy in range(-90, 91, 10):
            hh = chao(e.x + dx, e.y + dy)
            if hh > ht:
                topo, ht = Vector((e.x + dx, e.y + dy)), hh
    por(bm, kit.torno([(26, -6), (24, 2), (0.001, 3)], 16, ROCHA, rng), T((topo.x, topo.y, ht)))  # plataforma do mirante
    farol(bm, brilho, topo, ht + 2)
    # rochas pelas encostas
    for i in range(90):
        a = rng.uniform(0, math.pi * 2)
        rr = math.sqrt(rng.random()) * 380
        c = e + Vector((math.cos(a) * rr, math.sin(a) * rr * 0.8))
        h = chao(c.x, c.y)
        if h < 20 or distancia_caminho(c.x, c.y) < 14:
            continue
        rocha(bm, (c.x, c.y, h - 2), rng.uniform(6, 22), rng.uniform(0.6, 1.2), rng.uniform(0, 360))
    # ossos de uma criatura enorme
    b = e + Vector((200, -40))
    hb = chao(b.x, b.y)
    por(bm, kit.bloco(120, 6, 6, rng, (0.92, 0.89, 0.80), chanfro=0.8), T((b.x, b.y, hb + 3)) @ R(-15, "Z"))
    for k in range(8):
        for lado in (-1, 1):
            por(bm, kit.espinho((b.x - 50 + k * 13, b.y + lado * 2, hb + 4), (b.x - 50 + k * 13 + 6, b.y + lado * 26, hb + 30 - k * 2), 3.4, (0.92, 0.89, 0.80), chanfro=0.2), Matrix.Identity(4))
    cranio = kit.casco([(rng.uniform(-14, 14), rng.uniform(-11, 11), rng.uniform(0, 16)) for _ in range(20)], (0.93, 0.90, 0.82), 1.0, chanfro=0.5)
    por(bm, cranio, T((b.x + 70, b.y - 18, hb)))
    # marcos de pedra ao longo da trilha
    for a, bb in segmentos()[-8:]:
        c = (a + bb) / 2 + Vector((8, 0))
        por(bm, kit.torno([(2.6, 0), (2.0, 5), (0.001, 6)], 6, ROCHA_ESC, rng), T((c.x, c.y, chao(c.x, c.y) - 1)))


def pe(bm, brilho, agua_cascata, espuma):
    p = P2("pe")
    # paredão de rocha ao norte (de onde a água cai): lajes em camadas, topo plano
    for i in range(48):
        x = -1320 + i * 56 + rng.uniform(-6, 6)
        if abs(x) < 150:
            continue  # vão da cascata
        prof = rng.uniform(70, 120)
        topo = 880 + rng.uniform(-25, 25)
        y = 910 + rng.uniform(-10, 25)
        for k, (z0, z1) in enumerate(((-20, 300), (300, 620), (620, topo))):
            recuo = k * 10 + rng.uniform(-6, 6)
            cor = mix((0.42, 0.40, 0.38), (0.62, 0.58, 0.52), k / 2)
            pts = [(rng.uniform(-38, 38), rng.uniform(-prof / 2, prof / 2), rng.uniform(z0, z1)) for _ in range(14)]
            pts += [(sx * rng.uniform(28, 36), sy * prof / 2 * rng.uniform(0.7, 1.0), zz) for sx in (-1, 1) for sy in (-1, 1) for zz in (z0, z1)]
            por(bm, kit.casco(pts, cor, rng.uniform(0.85, 1.05), chanfro=3.0), T((x, y + prof / 2 + recuo, 0)))
        if rng.random() < 0.5:
            rocha(bm, (x + rng.uniform(-20, 20), y - 10, -10), rng.uniform(30, 60), 1.4, rng.uniform(0, 360))
    # garganta da cascata: paredes laterais
    for lado in (-1, 1):
        for k in range(6):
            pts = [(rng.uniform(-24, 24), rng.uniform(-60, 60), rng.uniform(-80, 80)) for _ in range(16)]
            por(bm, kit.casco(pts, mix((0.42, 0.40, 0.38), (0.62, 0.58, 0.52), k / 5), 1.0, chanfro=3.0), T((lado * 172, 960, 80 + k * 150)))
    # beiral do mar de cima (pedra lascada no topo)
    for i in range(36):
        x = -320 + i * 18
        rocha(bm, (x, 900, 860 + rng.uniform(-10, 10)), rng.uniform(14, 24), 0.6, rng.uniform(0, 360))
    # a cascata: cortinas curvas que caem do topo e abrem embaixo
    for k in range(5):
        cort = kit.novo_bm()
        n, m = 14, 24
        vs = {}
        larg = 300 - k * 22
        for i in range(n + 1):
            for j in range(m + 1):
                u, v = i / n, j / m
                z = 880 * (1 - v)
                y = 902 - k * 5 - (math.sin(v * math.pi * 0.5) ** 2) * 70 - v * 30
                x = (u - 0.5) * larg * (1 + v * 0.35)
                vs[(i, j)] = cort.verts.new((x + rng.uniform(-2, 2), y, z))
        for i in range(n):
            for j in range(m):
                cort.faces.new((vs[(i, j)], vs[(i + 1, j)], vs[(i + 1, j + 1)], vs[(i, j + 1)]))
        kit.pintar(cort, (0.80, 0.94, 1.0), 1.0, topo_claro=0.0, gradiente=(0, 880, (0.95, 1.0, 1.0), (0.62, 0.86, 0.96)))
        por(agua_cascata, cort, Matrix.Identity(4))
    for i in range(70):  # espuma e névoa na base
        bola = kit.novo_bm()
        bmesh.ops.create_icosphere(bola, subdivisions=1, radius=1)
        kit.pintar(bola, (1, 1, 1), 1.0, topo_claro=0.0)
        por(espuma, bola, T((rng.uniform(-200, 200), rng.uniform(770, 880), rng.uniform(0, 70))) @ S(rng.uniform(20, 45)))
    # arena de pedra molhada na margem da bacia
    a = p + Vector((0, -205))
    h = chao(a.x, a.y)
    for k, (r0, r1) in enumerate(((0, 30), (30, 52), (52, 72))):
        n = 8 + k * 8
        for j in range(n):
            ang0, ang1 = j / n * math.pi * 2, (j + 1) / n * math.pi * 2
            por(bm, kit.cunha(max(r0, 0.5), r1, ang0, ang1, -3, 1.5, rng, (0.44, 0.46, 0.50), chanfro=0.4, arcos=2), T((a.x, a.y, h)))
    for k in range(10):
        ang = k / 10 * math.pi * 2
        coluna(bm, a + Vector((math.cos(ang), math.sin(ang))) * 78, rng.uniform(16, 28), rng.uniform(-8, 8), rng.uniform(0, 360))
    # Elevador do Cobrador: torre de ferro e madeira encostada no paredão
    tx, ty = p.x + 200, p.y + 165
    for dx in (-11, 11):
        for dy in (-11, 11):
            por(bm, kit.torno([(2.2, 0), (2.2, 880)], 6, FERRO, rng), T((tx + dx, ty + dy, -10)))
    for k in range(29):
        z = 20 + k * 30
        for lado in range(4):
            por(bm, kit.bloco(24, 1.6, 1.6, rng, MADEIRA, chanfro=0.1, tremor=0.0), T((tx, ty, z)) @ R(lado * 90, "Z") @ T((0, 11, 0)))
        por(bm, kit.bloco(26, 1.2, 1.2, rng, FERRO, chanfro=0.0, tremor=0.0), T((tx, ty, z + 15)) @ R(45 + k * 90, "Z"))
    for k in range(60):  # corrente
        por(bm, kit.torno([(1.4, -0.4), (1.4, 0.4)], 8, (0.55, 0.52, 0.48), rng), T((tx + 16, ty, 30 + k * 14)) @ R(90 * (k % 2), "Z") @ R(90, "X"))
    por(bm, kit.bloco(20, 20, 2, rng, OURO, chanfro=0.3), T((tx, ty, 60)))  # plataforma
    for k in range(3):  # engrenagens
        por(bm, kit.torno([(12, -1.5), (12, 1.5)], 24, OURO, rng, estrela=0.15), T((tx + 22, ty - 4 + k * 4, 30 + k * 22)) @ R(90, "Y"))
    # cabine do pedágio com o símbolo do Cobrador
    cb = Vector((tx - 60, ty - 80))
    h = chao(cb.x, cb.y)
    por(bm, kit.bloco(30, 24, 20, rng, (0.25, 0.27, 0.31), chanfro=0.5), T((cb.x, cb.y, h + 10)))
    por(bm, kit.torno([(22, 0), (0.001, 10)], 4, VERMELHO, rng), T((cb.x, cb.y, h + 20)) @ R(45, "Z"))
    por(bm, kit.torno([(6, 0), (6, 1.2)], 16, OURO, rng), T((cb.x, cb.y - 12.5, h + 13)) @ R(90, "X"))
    por(brilho, kit.bloco(8, 0.6, 5, rng, LANTERNA, chanfro=0.0, tremor=0.0), T((cb.x + 8, cb.y - 12.2, h + 8)))
    for k in range(2):  # cancela
        por(bm, kit.bloco(40, 1.6, 1.6, rng, VERMELHO if k else (0.9, 0.9, 0.85), chanfro=0.1), T((cb.x - 36, cb.y - 14, h + 8 + k * 0.01)))
    # rochas na margem
    for i in range(40):
        ang = rng.uniform(0, math.pi * 2)
        c = p + Vector((math.cos(ang), math.sin(ang))) * rng.uniform(170, 260)
        rocha(bm, (c.x, c.y, chao(c.x, c.y) - 2), rng.uniform(6, 18), 0.8, rng.uniform(0, 360))


# ============================================================ mini-locais (algo a cada ~20-30 s de caminhada)

def cruzamentos():
    """Pontos onde as trilhas cruzam o rio (onde vão as pontes) e a direção da trilha."""
    saida = []
    for a, b in segmentos():
        for i in range(len(RIO) - 1):
            p, r = Vector(RIO[i]), Vector(RIO[i + 1]) - Vector(RIO[i])
            q, s_ = a, b - a
            den = r.x * s_.y - r.y * s_.x
            if abs(den) < 1e-6:
                continue
            t = ((q - p).x * s_.y - (q - p).y * s_.x) / den
            u = ((q - p).x * r.y - (q - p).y * r.x) / den
            if 0 <= t <= 1 and 0 <= u <= 1:
                saida.append((p + r * t, s_.normalized()))
    return saida


def ponte(bm, c, direcao):
    ang = math.degrees(math.atan2(direcao.y, direcao.x))
    base = T((c.x, c.y, 9)) @ R(ang, "Z")
    for k in range(-7, 8):
        por(bm, kit.bloco(5.6, 16, 1.4, rng, MADEIRA_CLARA, chanfro=0.15, tremor=0.15), base @ T((k * 6, 0, 0)) @ R(rng.uniform(-2, 2), "Z"))
    for lado in (-1, 1):
        por(bm, kit.bloco(90, 1.2, 1.2, rng, MADEIRA, chanfro=0.1, tremor=0.1), base @ T((0, lado * 7.5, 5)))
        for k in range(-3, 4):
            por(bm, kit.torno([(0.9, -14), (0.8, 5.5)], 6, MADEIRA, rng), base @ T((k * 14, lado * 7.5, 0)))


def placa(bm, c, giros):
    h = chao(c.x, c.y)
    por(bm, kit.torno([(0.8, 0), (0.7, 14)], 6, MADEIRA, rng), T((c.x, c.y, h)))
    for k, g in enumerate(giros):
        por(bm, kit.bloco(12, 0.8, 2.6, rng, MADEIRA_CLARA, chanfro=0.15), T((c.x, c.y, h + 12 - k * 3.2)) @ R(g, "Z") @ T((6, 0, 0)))


def canhao(bm, c, giro):
    h = chao(c.x, c.y)
    base = T((c.x, c.y, h)) @ R(giro, "Z")
    por(bm, kit.bloco(8, 6, 3, rng, MADEIRA, chanfro=0.3), base @ T((0, 0, 1.5)))
    for lado in (-1, 1):
        por(bm, kit.torno([(2.2, -0.6), (2.2, 0.6)], 10, MADEIRA_CLARA, rng), base @ T((0, lado * 3.4, 2.2)) @ R(90, "X"))
    por(bm, kit.torno([(2.0, 0), (1.6, 10), (1.9, 11), (1.9, 12)], 10, FERRO, rng), base @ T((-3, 0, 4)) @ R(80, "Y"))


def ancora(bm, c, giro, esc=1.0):
    h = chao(c.x, c.y)
    base = T((c.x, c.y, h - 6 * esc)) @ R(giro, "Z") @ R(12, "X") @ S(esc)
    por(bm, kit.bloco(3, 3, 40, rng, FERRO, chanfro=0.4, tremor=0.2), base @ T((0, 0, 20)))
    por(bm, kit.bloco(22, 3, 3, rng, FERRO, chanfro=0.4), base @ T((0, 0, 34)))
    por(bm, kit.torno([(3.5, -1), (3.5, 1)], 12, FERRO, rng), base @ T((0, 0, 42)) @ R(90, "X"))
    for lado in (-1, 1):
        por(bm, kit.espinho((0, 0, 2), (lado * 14, 0, 10), 3.4, FERRO), base)


def cabana(bm, c, giro, cor=MADEIRA_VELHA):
    h = chao(c.x, c.y)
    base = T((c.x, c.y, h)) @ R(giro, "Z")
    for dx in (-7, 7):
        for dy in (-6, 6):
            por(bm, kit.torno([(0.8, -2), (0.8, 8)], 6, MADEIRA, rng), base @ T((dx, dy, 0)))
    por(bm, kit.bloco(16, 14, 1.2, rng, MADEIRA_CLARA, chanfro=0.15), base @ T((0, 0, 3)))
    por(bm, kit.bloco(13, 11, 7, rng, cor, chanfro=0.4), base @ T((0, 0, 7)))
    por(bm, kit.torno([(11, 0), (0.001, 7)], 4, (0.72, 0.62, 0.40), rng), base @ T((0, 0, 10.5)) @ R(45, "Z"))


def palmeira(bm, c, alt):
    h = chao(c.x, c.y)
    inclina = rng.uniform(-18, 18)
    topo = Vector((c.x, c.y, h))
    passos = 6
    for k in range(passos):
        a = topo.copy()
        topo = a + Vector((math.sin(math.radians(inclina)) * alt / passos * (1 + k * 0.08), 0, alt / passos))
        por(bm, kit.torno([(1.6 - k * 0.12, 0), (1.4 - k * 0.12, (topo - a).length)], 7, (0.55, 0.42, 0.28), rng),
            T(a) @ (Vector((0, 0, 1)).rotation_difference(topo - a).to_matrix().to_4x4()))
    for k in range(7):
        ang = k / 7 * math.pi * 2
        ponta = topo + Vector((math.cos(ang) * alt * 0.35, math.sin(ang) * alt * 0.35, -alt * 0.12))
        por(bm, kit.espinho(tuple(topo), tuple(ponta), alt * 0.08, (0.30, 0.58, 0.28)), Matrix.Identity(4))


def moinho(bm, c):
    h = chao(c.x, c.y)
    por(bm, kit.torno([(9, 0), (7, 30), (5.5, 34), (0.001, 40)], 8, MADEIRA_VELHA, rng), T((c.x, c.y, h)))
    eixo = T((c.x, c.y - 7, h + 30))
    for k in range(4):
        por(bm, vela(7, 22, 1.5, VELA), eixo @ R(90, "X") @ R(k * 90 + 20, "Y") @ T((0, 0, 2)) @ R(-90, "X"))
        por(bm, kit.bloco(1, 1, 26, rng, MADEIRA, chanfro=0.05, tremor=0.0), eixo @ R(k * 90 + 20, "Y") @ T((0, 0, 13)))


def capela(bm, c, giro):
    h = chao(c.x, c.y)
    base = T((c.x, c.y, h)) @ R(giro, "Z")
    for lado in (-1, 1):
        por(bm, kit.bloco(3, 40, rng.uniform(12, 22), rng, PEDRA_RUINA, chanfro=0.5, tremor=0.4), base @ T((lado * 11, 0, 8)))
    por(bm, kit.bloco(25, 3, 26, rng, PEDRA_RUINA, chanfro=0.5, tremor=0.4), base @ T((0, 20, 13)))
    arco_base = base @ T((0, -20, 0))
    for lado in (-1, 1):
        por(bm, kit.bloco(4, 4, 18, rng, PEDRA_RUINA, chanfro=0.4), arco_base @ T((lado * 9, 0, 9)))
    por(bm, kit.cunha(7, 11, 0, math.pi, -2, 2, rng, PEDRA_RUINA, chanfro=0.3, arcos=6), arco_base @ T((0, 0, 18)) @ R(90, "X"))
    por(bm, kit.torno([(5, 0), (5, 1)], 12, (0.30, 0.55, 0.70), rng), base @ T((0, 21.6, 18)) @ R(90, "X"))  # vitral


def torre_vigia(bm, brilho, c):
    h = chao(c.x, c.y)
    for dx in (-6, 6):
        for dy in (-6, 6):
            por(bm, kit.torno([(1.0, 0), (0.8, 40)], 6, MADEIRA, rng), T((c.x + dx * 0.9, c.y + dy * 0.9, h)) @ R(-dx * 0.5, "Y") @ R(dy * 0.5, "X"))
    por(bm, kit.bloco(16, 16, 1.4, rng, MADEIRA_CLARA, chanfro=0.2), T((c.x, c.y, h + 40)))
    por(bm, kit.torno([(12, 0), (0.001, 9)], 4, VERMELHO, rng), T((c.x, c.y, h + 50)) @ R(45, "Z"))
    for k in range(4):
        por(bm, kit.bloco(16, 0.8, 4, rng, MADEIRA, chanfro=0.1), T((c.x, c.y, h + 42.5)) @ R(k * 90, "Z") @ T((0, 7.6, 0)))
    por(brilho, kit.torno([(1.2, 0), (1.2, 2)], 8, LANTERNA, rng, tinta=1.0), T((c.x, c.y, h + 44)))


def monte_de_sucata(bm, c):
    """Marco no meio do campo: uma montanha de tudo o que caiu (cascos, mastros, canhões, ruínas)."""
    h = chao(c.x, c.y)
    for k in range(60):
        a = rng.uniform(0, math.pi * 2)
        r = rng.uniform(0, 40) * (1 - k / 90)
        z = h + k * 0.9
        pos = Vector((c.x + math.cos(a) * r, c.y + math.sin(a) * r, z))
        tipo = k % 6
        rot = R(rng.uniform(0, 360), "Z") @ R(rng.uniform(-50, 50), "X")
        if tipo == 0:
            por(bm, casco_virado(rng.uniform(20, 30), 10, 7, MADEIRA_VELHA), T(pos) @ rot)
        elif tipo == 1:
            por(bm, kit.torno([(1.4, 0), (1.0, rng.uniform(25, 45))], 6, MADEIRA, rng), T(pos) @ rot)
        elif tipo == 2:
            por(bm, barril(), T(pos) @ rot)
        elif tipo == 3:
            por(bm, kit.bloco(rng.uniform(8, 14), rng.uniform(8, 14), rng.uniform(6, 10), rng, PEDRA_RUINA, chanfro=0.4, tremor=0.5), T(pos) @ rot)
        elif tipo == 4:
            por(bm, caixote(rng.uniform(4, 7)), T(pos) @ rot)
        else:
            por(bm, kit.torno([(2.0, 0), (1.6, 10)], 10, FERRO, rng), T(pos) @ rot)
    por(bm, kit.torno([(1.6, 0), (1.2, 40)], 8, MADEIRA, rng), T((c.x, c.y, h + 50)))  # mastro com bandeira no topo
    por(bm, vela(14, 9, 2, VERMELHO), T((c.x + 7, c.y, h + 78)) @ R(90, "Z") @ R(90, "Y"))


def mini_locais(bm, brilho):
    porto_p, praia_p, mata_p = P2("porto"), P2("praia"), P2("mata")
    e = P2("espinhaco")
    # pontes onde as trilhas cruzam o rio
    for c, d in cruzamentos():
        ponte(bm, c, d)
    # placas nas encruzilhadas (início de cada trilha)
    for nome in REGIOES:
        c = P2(nome) + (Vector((0, 0)) - P2(nome)).normalized() * 70
        placa(bm, c, [rng.uniform(0, 360) for _ in range(3)])
    monte_de_sucata(bm, Vector((180, 120)))
    # acampamento de pescadores na costa oeste
    acamp = costa(175, 0.86)
    for k in range(4):
        cabana(bm, acamp + Vector((k * 26 - 30, (k % 2) * 22 - 10)), rng.uniform(0, 360))
    for k in range(3):
        por(bm, casco_navio(18, 6, 3, MADEIRA_VELHA), T((acamp.x - 60, acamp.y - 30 + k * 18, -1.5)) @ R(rng.uniform(70, 110), "Z"))
    # bateria de canhões na costa leste
    bat = costa(25, 0.86)
    for k in range(5):
        canhao(bm, bat + Vector((0, k * 14 - 28)), 180 + rng.uniform(-10, 10))
    por(bm, kit.bloco(30, 70, 4, rng, PEDRA_RUINA, chanfro=0.6, tremor=0.5), T((bat.x + 10, bat.y, chao(bat.x, bat.y) + 1)))
    # torre de vigia entre o Porto e a Mata, moinho e âncora gigante perto do Porto
    torre_vigia(bm, brilho, Vector((-470, -430)))
    moinho(bm, porto_p + Vector((-230, 120)))
    ancora(bm, porto_p + Vector((240, 110)), 30, 1.4)
    # capela em ruínas na borda da Mata
    capela(bm, mata_p + Vector((330, -240)), 25)
    # naufrágio grande partido em dois na costa noroeste
    nau = costa(140, 1.0)
    por(bm, casco_navio(80, 24, 12, MADEIRA_VELHA), T((nau.x, nau.y, -6)) @ R(30, "Z") @ R(25, "X"))
    por(bm, casco_navio(60, 24, 12, MADEIRA), T((nau.x + 50, nau.y - 40, -8)) @ R(60, "Z") @ R(-35, "X"))
    por(bm, kit.torno([(2.4, 0), (1.6, 70)], 8, MADEIRA, rng), T((nau.x + 10, nau.y, 0)) @ R(40, "Y"))
    # caverna na encosta sul do Espinhaço
    cv = e + Vector((-150, -150))
    hc = chao(cv.x, cv.y)
    for k in range(9):
        ang = math.pi * k / 8
        rocha(bm, (cv.x + math.cos(ang) * 20, cv.y - 6, hc + math.sin(ang) * 20), rng.uniform(8, 12), 1.0, rng.uniform(0, 360))
    por(bm, kit.torno([(14, 0), (14, 1)], 16, (0.06, 0.05, 0.07), rng, tinta=1.0), T((cv.x, cv.y - 2, hc + 8)) @ R(90, "X") @ S(1, 1, 1))
    # pilhas de pedra no mar (rochedos) e uma ilhota com palmeira
    for ang in (200, 215, 300, 320, 340, 35, 60):
        c = costa(ang, 1.12)
        rocha(bm, (c.x, c.y, -14), rng.uniform(16, 30), rng.uniform(1.4, 2.4), rng.uniform(0, 360))
    ilhota = costa(305, 1.28)
    por(bm, kit.torno([(40, -12), (34, 2), (20, 4), (0.001, 5)], 14, AREIA, rng), T((ilhota.x, ilhota.y, 0)))
    palmeira(bm, Vector((ilhota.x, ilhota.y)), 34)
    # postes de lanterna na estrada Porto -> Praia e cerca na saída do Porto
    for k in range(1, 8):
        t = k / 8
        ab = praia_p - porto_p
        pt = porto_p + ab * t + Vector((-ab.y, ab.x)).normalized() * (math.sin(t * math.pi) * ab.length * 0.08 + 14)
        poste_lanterna(bm, brilho, pt)


def bioma(x, y):
    """Bioma do ponto: a região mais próxima (pelo raio dela) ou o campo aberto do meio."""
    melhor, nome_melhor = 1.15, "campo"
    for nome, r in REGIOES.items():
        rr = dist(x, y, nome) / r["r"]
        if rr < melhor:
            melhor, nome_melhor = rr, nome
    if mascara(x, y) > 0.86 and nome_melhor in ("campo", "mata"):
        return "costa"
    return nome_melhor


def samambaia(bm, c, h, tam):
    for k in range(7):
        a = k / 7 * math.pi * 2 + rng.uniform(-0.2, 0.2)
        por(bm, kit.espinho((c.x, c.y, h), (c.x + math.cos(a) * tam, c.y + math.sin(a) * tam, h + tam * 0.45), tam * 0.28,
                            mix((0.22, 0.48, 0.24), (0.36, 0.62, 0.30), rng.random())), Matrix.Identity(4))


def cogumelo(bm, c, h, tam):
    cor = rng.choice([(0.85, 0.30, 0.25), (0.92, 0.75, 0.40), (0.62, 0.40, 0.75)])
    por(bm, kit.torno([(tam * 0.18, 0), (tam * 0.14, tam * 0.8)], 6, (0.93, 0.90, 0.82), rng), T((c.x, c.y, h)))
    por(bm, kit.torno([(tam * 0.55, 0), (tam * 0.5, tam * 0.15), (tam * 0.3, tam * 0.35), (0.001, tam * 0.42)], 8, cor, rng), T((c.x, c.y, h + tam * 0.75)))


def tronco_caido(bm, c, h, comp):
    por(bm, kit.torno([(2.6, -comp / 2), (2.2, comp / 2)], 8, (0.36, 0.26, 0.18), rng), T((c.x, c.y, h + 1.8)) @ R(rng.uniform(0, 180), "Z") @ R(90, "Y"))
    for k in range(3):
        samambaia(bm, c + Vector((rng.uniform(-comp / 3, comp / 3), rng.uniform(-3, 3))), h + 3.5, 2.5)


def entulho(bm, c, h):
    for k in range(rng.randint(2, 4)):
        q = c + Vector((rng.uniform(-8, 8), rng.uniform(-8, 8)))
        if rng.random() < 0.5:
            por(bm, kit.torno([(3.4, 0), (3.4, rng.uniform(4, 10))], 10, PEDRA_RUINA, rng, estrela=0.08), T((q.x, q.y, h - 1)) @ R(rng.uniform(0, 180), "Z") @ R(rng.choice([0, 0, 90]), "Y"))
        else:
            por(bm, kit.bloco(rng.uniform(4, 9), rng.uniform(4, 9), rng.uniform(2, 5), rng, PEDRA_RUINA, chanfro=0.4, tremor=0.4), T((q.x, q.y, h)) @ R(rng.uniform(0, 90), "Z") @ R(rng.uniform(-20, 20), "X"))


def feno(bm, c, h):
    por(bm, kit.torno([(5, 0), (5.2, 3), (4, 6), (0.001, 7.5)], 10, (0.88, 0.74, 0.38), rng), T((c.x, c.y, h - 0.5)))


def cerca(bm, c, h):
    giro = rng.uniform(0, 180)
    base = T((c.x, c.y, h)) @ R(giro, "Z")
    for k in range(4):
        por(bm, kit.torno([(0.6, -1), (0.5, 5)], 5, MADEIRA_VELHA, rng), base @ T((k * 6 - 9, 0, 0)))
    for z in (2, 4):
        por(bm, kit.bloco(20, 0.6, 0.8, rng, MADEIRA_VELHA, chanfro=0.05, tremor=0.1), base @ T((0, 0, z)))


def osso(bm, c, h):
    a = rng.uniform(0, math.pi)
    por(bm, kit.espinho((c.x, c.y, h), (c.x + math.cos(a) * 12, c.y + math.sin(a) * 12, h + rng.uniform(2, 8)), 2.0, (0.92, 0.89, 0.80), chanfro=0.2), Matrix.Identity(4))


def pedra_musgo(bm, c, h, tam):
    rocha(bm, (c.x, c.y, h - 1), tam, 0.8, rng.uniform(0, 360))
    bola = kit.novo_bm()
    bmesh.ops.create_icosphere(bola, subdivisions=1, radius=1)
    kit.tremer(bola, rng, 0.1)
    kit.pintar(bola, (0.30, 0.55, 0.30), 1.0, topo_claro=0.3)
    por(bm, bola, T((c.x, c.y, h + tam * 0.45)) @ S(tam * 0.7, tam * 0.6, tam * 0.25))


def estalagmite(bm, c, h):
    por(bm, kit.espinho((c.x, c.y, h - 1), (c.x + rng.uniform(-2, 2), c.y + rng.uniform(-2, 2), h + rng.uniform(8, 18)), rng.uniform(3, 5), ROCHA_ESC, chanfro=0.3), Matrix.Identity(4))


def preencher_biomas(bm):
    """Cada região com o próprio kit de peças (como as ilhas temáticas dos jogos de pirata do Roblox)."""
    n = {}
    tentativas = 0
    while sum(n.values()) < 1300 and tentativas < 12000:
        tentativas += 1
        x, y = rng.uniform(-1250, 1250), rng.uniform(-1050, 900)
        h = chao(x, y)
        if mascara(x, y) > 0.97 or h < 1.5 or distancia_caminho(x, y) < 14 or distancia_rio(x, y) < 24:
            continue
        if any((Vector((x, y)) - c).length < r for c, r in pontos_livres()):
            continue
        b = bioma(x, y)
        c = Vector((x, y))
        sorte = rng.random()
        if b == "mata":
            if sorte < 0.45:
                samambaia(bm, c, h, rng.uniform(3, 6))
            elif sorte < 0.7:
                for k in range(rng.randint(2, 5)):
                    cogumelo(bm, c + Vector((rng.uniform(-5, 5), rng.uniform(-5, 5))), h, rng.uniform(2, 5))
            elif sorte < 0.85:
                tronco_caido(bm, c, h, rng.uniform(18, 30))
            else:
                pedra_musgo(bm, c, h, rng.uniform(4, 9))
        elif b == "cidade":
            if sorte < 0.6:
                entulho(bm, c, h)
            else:
                pedra_musgo(bm, c, h, rng.uniform(3, 7))
        elif b == "espinhaco":
            if sorte < 0.6:
                rocha(bm, (x, y, h - 2), rng.uniform(6, 18), rng.uniform(0.6, 1.2), rng.uniform(0, 360))
            elif sorte < 0.8:
                osso(bm, c, h)
            else:
                for k in range(4):
                    por(bm, kit.espinho((x + rng.uniform(-3, 3), y + rng.uniform(-3, 3), h), (x + rng.uniform(-4, 4), y + rng.uniform(-4, 4), h + 4), 1.0, (0.62, 0.62, 0.40)), Matrix.Identity(4))
        elif b == "pe":
            if sorte < 0.5:
                pedra_musgo(bm, c, h, rng.uniform(5, 12))
            else:
                estalagmite(bm, c, h)
        elif b == "campo":
            if sorte < 0.12:
                feno(bm, c, h)
            elif sorte < 0.22:
                cerca(bm, c, h)
            elif sorte < 0.6:
                for k in range(6):
                    cor = rng.choice([(0.95, 0.85, 0.30), (0.92, 0.45, 0.55), (0.95, 0.95, 0.95), (0.55, 0.60, 0.95)])
                    por(bm, kit.torno([(0.9, 0), (0.001, 0.8)], 5, cor, rng, tinta=1.0), T((x + rng.uniform(-10, 10), y + rng.uniform(-10, 10), h + 1.2)))
            else:
                continue  # o resto do campo fica com o preenchimento comum
        else:
            continue
        n[b] = n.get(b, 0) + 1
    print("biomas:", n)


def preencher(bm):
    """Preenchimento: arbustos, pedras, tufos, flores, sucata e palmeiras, sem cobrir trilhas e rio."""
    n = {"arbusto": 0, "pedra": 0, "sucata": 0, "palmeira": 0, "tufo": 0}
    tentativas = 0
    while sum(n.values()) < 1500 and tentativas < 9000:
        tentativas += 1
        x, y = rng.uniform(-1250, 1250), rng.uniform(-1050, 900)
        d = mascara(x, y)
        h = chao(x, y)
        if d > 0.97 or h < 1.5 or distancia_caminho(x, y) < 16 or distancia_rio(x, y) < 26:
            continue
        if dist(x, y, "mata") < REGIOES["mata"]["r"] * 0.9 or dist(x, y, "cidade") < REGIOES["cidade"]["r"] * 0.8:
            continue
        if dist(x, y, "porto") < 170 or dist(x, y, "pe") < 280:
            continue
        if any((Vector((x, y)) - c).length < r for c, r in pontos_livres()):
            continue
        if ruido(x * 0.7 + 300, y * 0.7) < -0.35 and rng.random() < 0.7:
            continue  # clareiras: o preenchimento fica em manchas
        sorteio = rng.random()
        if d > 0.84 and sorteio < 0.18:
            palmeira(bm, Vector((x, y)), rng.uniform(26, 40))
            n["palmeira"] += 1
        elif sorteio < 0.45:
            for k in range(rng.randint(2, 4)):
                bola = kit.novo_bm()
                bmesh.ops.create_icosphere(bola, subdivisions=1, radius=1)
                kit.tremer(bola, rng, 0.12)
                kit.pintar(bola, mix(GRAMA_MATA, (0.40, 0.62, 0.30), rng.random()), rng.uniform(0.85, 1.05), topo_claro=0.35)
                r = rng.uniform(3, 7)
                por(bm, bola, T((x + rng.uniform(-6, 6), y + rng.uniform(-6, 6), h + r * 0.5)) @ S(r, r, r * 0.8))
            if rng.random() < 0.3:  # flores
                for k in range(5):
                    cor = rng.choice([(0.95, 0.85, 0.30), (0.92, 0.45, 0.55), (0.95, 0.95, 0.95)])
                    por(bm, kit.torno([(0.9, 0), (0.001, 0.8)], 5, cor, rng, tinta=1.0), T((x + rng.uniform(-9, 9), y + rng.uniform(-9, 9), h + 1.2)))
            n["arbusto"] += 1
        elif sorteio < 0.62:
            rocha(bm, (x, y, h - 1), rng.uniform(3, 10) * (1.6 if h > 60 else 1.0), rng.uniform(0.5, 1.0), rng.uniform(0, 360))
            n["pedra"] += 1
        elif sorteio < 0.8:
            for k in range(rng.randint(3, 6)):
                por(bm, kit.espinho((x + rng.uniform(-4, 4), y + rng.uniform(-4, 4), h), (x + rng.uniform(-5, 5), y + rng.uniform(-5, 5), h + rng.uniform(3, 6)), 1.2, mix(GRAMA, (0.65, 0.72, 0.36), rng.random())), Matrix.Identity(4))
            n["tufo"] += 1
        else:  # pilhazinha de sucata (a ilha é feita do que caiu)
            for k in range(rng.randint(2, 4)):
                peca = rng.choice(["caixote", "barril", "tabua", "canhao"])
                c = Vector((x + rng.uniform(-8, 8), y + rng.uniform(-8, 8)))
                hh = chao(c.x, c.y)
                if peca == "caixote":
                    por(bm, caixote(rng.uniform(3, 5)), T((c.x, c.y, hh + 1.5)) @ R(rng.uniform(0, 90), "Z") @ R(rng.uniform(-20, 20), "X"))
                elif peca == "barril":
                    por(bm, barril(MADEIRA_VELHA), T((c.x, c.y, hh)) @ R(rng.uniform(0, 90), "Z") @ R(rng.choice([0, 90]), "X"))
                elif peca == "tabua":
                    por(bm, kit.bloco(rng.uniform(10, 20), 2.6, 1.0, rng, MADEIRA_VELHA, chanfro=0.1, tremor=0.2), T((c.x, c.y, hh + 0.5)) @ R(rng.uniform(0, 180), "Z"))
                else:
                    canhao(bm, c, rng.uniform(0, 360))
            n["sucata"] += 1
    print("preenchimento:", n)


# ============================================================ camada de jogo (padrão Blox Fruits / Vox Seas)

def bandeira(bm, c, cor, alt=22):
    h = chao(c.x, c.y)
    por(bm, kit.torno([(0.8, 0), (0.6, alt)], 6, MADEIRA, rng), T((c.x, c.y, h)))
    por(bm, vela(9, 6, 1.2, cor), T((c.x + 4.5, c.y, h + alt - 7)) @ R(90, "Z") @ R(90, "Y"))


def acampamento(bm, brilho, c, cor):
    """Clareira de inimigos: barracas, fogueira, caixotes e paliçada baixa (bem aberta no meio)."""
    h = chao(c.x, c.y)
    por(bm, kit.torno([(4, 0), (3.2, 1.2)], 10, ROCHA_ESC, rng), T((c.x, c.y, h)))  # fogueira
    for k in range(5):
        a = k / 5 * math.pi * 2
        por(bm, kit.torno([(0.7, -3), (0.7, 3)], 6, MADEIRA, rng), T((c.x + math.cos(a) * 2, c.y + math.sin(a) * 2, h + 1.4)) @ R(math.degrees(a), "Z") @ R(70, "Y"))
    por(brilho, kit.torno([(2.4, 0), (0.001, 6)], 6, (1.0, 0.55, 0.15), rng, tinta=1.0), T((c.x, c.y, h + 1.2)))
    for k in range(4):  # barracas na borda
        a = k / 4 * math.pi * 2 + 0.4
        t = c + Vector((math.cos(a), math.sin(a))) * (RAIO_CAMPO - 10)
        ht = chao(t.x, t.y)
        por(bm, kit.torno([(9, 0), (0.001, 11)], 4, mix(VELA, cor, 0.45), rng), T((t.x, t.y, ht)) @ R(math.degrees(a) + 45, "Z"))
        por(bm, caixote(3.5), T((t.x + 6, t.y + 4, ht + 1.5)))
    for k in range(26):  # paliçada com duas aberturas
        a = k / 26 * math.pi * 2
        if abs(math.sin(a)) < 0.25:
            continue
        p = c + Vector((math.cos(a), math.sin(a))) * (RAIO_CAMPO + 4)
        por(bm, kit.torno([(1.2, -1), (1.0, 7), (0.001, 9)], 6, MADEIRA_VELHA, rng), T((p.x, p.y, chao(p.x, p.y))))
    bandeira(bm, c + Vector((RAIO_CAMPO - 4, 0)), cor)


def npc_missao(bm, brilho, c, cor, nivel):
    """Posto do NPC de missão: barraca, quadro de cartazes e o '!' brilhando no alto."""
    h = chao(c.x, c.y)
    por(bm, kit.bloco(14, 10, 1, rng, MADEIRA_CLARA, chanfro=0.15), T((c.x, c.y, h + 0.5)))
    for dx in (-6, 6):
        por(bm, kit.torno([(0.6, 0), (0.6, 10)], 6, MADEIRA, rng), T((c.x + dx, c.y - 4, h)))
    por(bm, vela(14, 6, 1.5, mix(VELA, cor, 0.5)), T((c.x, c.y - 3, h + 10)) @ R(90, "X") @ R(180, "Z"))
    por(bm, kit.bloco(10, 1, 7, rng, MADEIRA, chanfro=0.2), T((c.x, c.y + 4, h + 5)))  # quadro
    for k in range(4):
        por(bm, kit.bloco(2.2, 0.3, 2.8, rng, VELA, chanfro=0.0, tremor=0.0), T((c.x - 3.3 + k * 2.2, c.y + 3.4, h + 5 + (k % 2) * 0.8)))
    por(brilho, kit.bloco(1.6, 1.6, 5, rng, (1.0, 0.85, 0.20), chanfro=0.2, tremor=0.0), T((c.x, c.y, h + 21)))  # "!"
    por(brilho, kit.bloco(1.6, 1.6, 1.6, rng, (1.0, 0.85, 0.20), chanfro=0.2, tremor=0.0), T((c.x, c.y, h + 16.5)))
    bandeira(bm, c + Vector((10, 0)), cor, 16)


def loja(bm, c, cor, icone, giro):
    """Barraca de loja do hub: toldo listrado, balcão e placa com o ícone."""
    h = chao(c.x, c.y)
    base = T((c.x, c.y, h)) @ R(giro, "Z")
    por(bm, kit.bloco(22, 14, 6, rng, MADEIRA_CLARA, chanfro=0.4), base @ T((0, 0, 3)))  # balcão
    por(bm, kit.bloco(22, 2, 14, rng, MADEIRA_VELHA, chanfro=0.4), base @ T((0, 7, 7)))  # fundo
    for dx in (-10, 10):
        por(bm, kit.torno([(0.8, 0), (0.8, 15)], 6, MADEIRA, rng), base @ T((dx, -6, 0)))
    for k in range(6):  # toldo listrado
        por(bm, kit.bloco(4, 18, 0.6, rng, cor if k % 2 else VELA, chanfro=0.05, tremor=0.0), base @ T((-10 + k * 4, 0, 15.5)) @ R(-12, "X"))
    placa_ = base @ T((0, -1, 21))
    por(bm, kit.bloco(12, 1, 7, rng, MADEIRA, chanfro=0.3), placa_)
    if icone == "espada":
        por(bm, kit.espinho((0, -0.7, -2.5), (0, -0.7, 3.2), 1.2, (0.85, 0.88, 0.92)), placa_)
        por(bm, kit.bloco(4, 0.4, 0.8, rng, OURO, chanfro=0.0, tremor=0.0), placa_ @ T((0, -0.7, -1.5)))
    elif icone == "fruta":
        bola = kit.novo_bm()
        bmesh.ops.create_icosphere(bola, subdivisions=1, radius=2.4)
        kit.pintar(bola, (0.62, 0.30, 0.75), 1.0)
        por(bm, bola, placa_ @ T((0, -1.2, 0)))
    elif icone == "barco":
        por(bm, casco_navio(8, 3, 1.4, MADEIRA_CLARA), placa_ @ T((0, -0.8, -2)) @ R(0, "Z"))
    else:  # bigorna
        por(bm, kit.bloco(6, 0.6, 2, rng, FERRO, chanfro=0.2), placa_ @ T((0, -0.8, 0.5)))
        por(bm, kit.bloco(2.5, 0.6, 2.6, rng, FERRO, chanfro=0.2), placa_ @ T((0, -0.8, -1.5)))


def hub_do_porto(bm, brilho):
    p = P2("porto")
    praca = p + Vector((0, 70))
    h = chao(praca.x, praca.y)
    # praça de spawn: anéis de pedra (como o Nexo) e uma rosa dos ventos dourada no centro
    for k, (r0, r1, n) in enumerate(((0.5, 12, 8), (12, 24, 14), (24, 36, 20))):
        for j in range(n):
            a0, a1 = j / n * math.pi * 2, (j + 1) / n * math.pi * 2
            por(bm, kit.cunha(r0, r1, a0, a1, -2, 0.6, rng, PEDRA_RUINA if k != 1 else (0.70, 0.66, 0.58), chanfro=0.25, arcos=2), T((praca.x, praca.y, h)))
    for k in range(4):
        por(brilho, kit.espinho((praca.x, praca.y, h + 0.8), (praca.x + math.cos(k * math.pi / 2) * 10, praca.y + math.sin(k * math.pi / 2) * 10, h + 0.8), 3, OURO), Matrix.Identity(4))
    # lojas em volta da praça (armas, frutas, barcos, ferreiro)
    for k, (icone, cor) in enumerate((("espada", (0.75, 0.22, 0.22)), ("fruta", (0.55, 0.28, 0.70)), ("barco", (0.25, 0.50, 0.75)), ("bigorna", (0.45, 0.45, 0.48)))):
        a = math.radians(30 + k * 40)
        c = praca + Vector((math.cos(a), math.sin(a))) * 58
        loja(bm, c, cor, icone, math.degrees(a) + 90)
    # cais do vendedor de barcos com um barco no estaleiro
    est = p + Vector((150, -170))
    por(bm, casco_navio(30, 10, 5, MADEIRA_CLARA), T((est.x, est.y, chao(est.x, est.y) + 4)) @ R(70, "Z"))
    for k in range(4):
        por(bm, kit.bloco(2, 14, 4, rng, MADEIRA, chanfro=0.2), T((est.x - 12 + k * 8, est.y, chao(est.x, est.y) + 2)) @ R(70, "Z"))


def camada_de_jogo(bm, brilho):
    hub_do_porto(bm, brilho)
    for nome, z in ZONAS.items():
        c = P2(nome)
        for dx, dy in z["campos"]:
            acampamento(bm, brilho, Vector((c.x + dx, c.y + dy)), z["cor"])
        npc_missao(bm, brilho, c + Vector(z["npc"]), z["cor"], z["nivel"])
        bandeira(bm, c + Vector(z["chefe"]) + Vector((20, 20)), z["cor"], 30)


def boneco(bm, x, y):
    """Boneco de 5 studs (tamanho de um jogador) para dar escala."""
    h = chao(x, y)
    por(bm, kit.bloco(2, 1, 2, rng, (0.2, 0.3, 0.6), chanfro=0.05, tremor=0.0), T((x, y, h + 1)))
    por(bm, kit.bloco(2, 1, 2, rng, (0.85, 0.2, 0.2), chanfro=0.05, tremor=0.0), T((x, y, h + 3)))
    por(bm, kit.bloco(1.2, 1.2, 1.2, rng, (0.96, 0.80, 0.55), chanfro=0.1, tremor=0.0), T((x, y, h + 4.6)))


# ============================================================ montagem

def material_cor(nome, cor, alfa=1.0, emissao=0.0, rug=0.5):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor, 1)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Alpha"].default_value = alfa
    if emissao:
        b.inputs["Emission Color"].default_value = (*cor, 1)
        b.inputs["Emission Strength"].default_value = emissao
    return m


def objeto(nome, bm, mat):
    ob = kit.registrar(nome, bm, mat)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def montar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = kit.criar_material("Sucata", rugosidade=0.85)
    mat_brilho = kit.criar_material("SucataBrilho", emissao=4.0)
    mat_cascata = kit.criar_material("Cascata", emissao=0.6)
    mat_cascata.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.75
    mat_neblina = kit.criar_material("Neblina", emissao=0.2)
    mat_neblina.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.14
    mat_espuma = kit.criar_material("Espuma", emissao=0.3)
    mat_espuma.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.6
    mat_agua = kit.criar_material("Pocas", rugosidade=0.1)
    mat_terreno = kit.criar_material("Terreno", rugosidade=0.9)
    nt = mat_terreno.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    vc = [n for n in nt.nodes if n.type == "VERTEX_COLOR"][0]
    ruido_ = nt.nodes.new("ShaderNodeTexNoise")
    ruido_.inputs["Scale"].default_value = 0.08
    ruido_.inputs["Detail"].default_value = 6
    rampa = nt.nodes.new("ShaderNodeMapRange")
    rampa.inputs["To Min"].default_value = 0.88
    rampa.inputs["To Max"].default_value = 1.08
    nt.links.new(ruido_.outputs["Fac"], rampa.inputs["Value"])
    mult = nt.nodes.new("ShaderNodeMixRGB")
    mult.blend_type = "MULTIPLY"
    mult.inputs["Fac"].default_value = 1.0
    nt.links.new(vc.outputs["Color"], mult.inputs["Color1"])
    nt.links.new(rampa.outputs["Result"], mult.inputs["Color2"])
    nt.links.new(mult.outputs["Color"], bsdf.inputs["Base Color"])
    terr = objeto("Terreno", terreno(), mat_terreno)
    for poli in terr.data.polygons:
        poli.use_smooth = True
    bm, brilho, neblina, agua, cascata, espuma = (kit.novo_bm() for _ in range(6))
    porto(bm, brilho)
    praia(bm)
    mata(bm, neblina, agua)
    cidade(bm)
    espinhaco(bm, brilho)
    pe(bm, brilho, cascata, espuma)
    mini_locais(bm, brilho)
    camada_de_jogo(bm, brilho)
    preencher(bm)
    preencher_biomas(bm)
    for nome in REGIOES:
        p = P2(nome)
        boneco(bm, p.x + 34, p.y - 34)
    objeto("Regioes", bm, mat)
    objeto("Brilhos", brilho, mat_brilho)
    objeto("Neblina", neblina, mat_neblina)
    objeto("Pocas", agua, mat_agua)
    objeto("Cascata", cascata, mat_cascata)
    objeto("Espuma", espuma, mat_espuma)
    bpy.ops.mesh.primitive_plane_add(size=9000, location=(0, 0, AGUA))
    mar = bpy.context.object
    mar.name = "Mar"
    mar.data.materials.append(material_cor("Mar", (0.10, 0.45, 0.60), alfa=0.72, rug=0.5))


def cena_render():
    c = bpy.context.scene
    c.render.engine = "CYCLES"
    c.cycles.samples = 32
    c.cycles.use_denoising = True
    c.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("Ceu")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.60, 0.80, 0.96, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.85
    c.world = w
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(48), math.radians(8), math.radians(210)))
    bpy.context.object.data.energy = 3.6
    bpy.context.object.data.angle = math.radians(3)
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.data.clip_end = 30000
    c.camera = cam
    return c, cam


def foto(c, cam, nome, de, para, lente=35, orto=None, res=(1600, 1000)):
    c.render.resolution_x, c.render.resolution_y = res
    cam.location = de
    cam.rotation_euler = (Vector(para) - Vector(de)).to_track_quat("-Z", "Y").to_euler()
    if orto:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = orto
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lente
    os.makedirs(DIR_PREV, exist_ok=True)
    c.render.filepath = os.path.join(DIR_PREV, nome)
    c.render.image_settings.file_format = "JPEG"
    bpy.ops.render.render(write_still=True)
    print("render:", nome, flush=True)


def renderizar(so=None):
    c, cam = cena_render()

    def P(n, dx=0, dy=0, z=0):
        r = REGIOES[n]
        return (r["x"] + dx, -r["z"] + dy, z)

    fotos = [
        ("01_vista_de_cima.jpg", (0, 80, 6000), (0, 81, 0), dict(orto=2900, res=(1600, 1340))),
        ("02_visao_geral.jpg", (1000, -2350, 1250), (0, 200, 120), dict(lente=30)),
        ("03_porto.jpg", P("porto", 190, -250, 70), P("porto", -10, 30, 12), dict(lente=30)),
        ("04_praia.jpg", P("praia", -200, -260, 70), P("praia", 30, 30, 15), dict(lente=30)),
        ("05_mata.jpg", P("mata", 300, -300, 220), P("mata", 0, 40, 50), dict(lente=30)),
        ("06_cidade.jpg", P("cidade", -330, -300, 150), P("cidade", 30, 10, 10), dict(lente=30)),
        ("07_espinhaco.jpg", P("espinhaco", 520, -700, 330), P("espinhaco", 0, 0, 200), dict(lente=30)),
        ("08_pe_da_cascata.jpg", P("pe", -420, -620, 180), P("pe", 60, 160, 300), dict(lente=24)),
        ("09_rio_e_pontes.jpg", (520, 140, 160), (250, 500, 20), dict(lente=30)),
        ("10_hub_do_porto.jpg", P("porto", 60, -40, 70), P("porto", 0, 80, 5), dict(lente=28)),
        ("11_acampamento.jpg", P("praia", 210, -160, 45), P("praia", 130, -60, 5), dict(lente=30)),
    ]
    for nome, de, para, op in fotos:
        if so and not any(s in nome for s in so):
            continue
        foto(c, cam, nome, de, para, **op)


def exportar_roblox():
    """Heightmap (cinza 16 bits) e mapa de materiais da ilha para o terreno liso do Roblox.

    1 pixel = 4 studs (o importador de heightmap do Roblox usa essa escala). Altura de H0 a H1.
    Os materiais usam a nossa chave (ver PALETA_MATERIAIS); o script de terreno lê essa chave.
    """
    H0, H1 = -50.0, 450.0
    x0, x1, y0, y1 = -1400, 1400, -1150, 1250
    passo = 4
    w, h = (x1 - x0) // passo, (y1 - y0) // passo
    alt = bpy.data.images.new("heightmap", w, h, float_buffer=True, is_data=True)
    mapa = bpy.data.images.new("materiais", w, h)
    px_a, px_m = [], []
    chave = {"agua": (0, 0, 1), "areia": (1, 0.85, 0.5), "grama": (0.3, 0.7, 0.2), "rocha": (0.5, 0.5, 0.5),
             "terra": (0.6, 0.4, 0.2), "mata": (0.1, 0.4, 0.15), "pedra": (0.8, 0.8, 0.75)}
    for j in range(h):
        y = y0 + j * passo
        for i in range(w):
            x = x0 + i * passo
            hh = altura(x, y)
            g = min(max((hh - H0) / (H1 - H0), 0.0), 1.0)
            px_a += [g, g, g, 1.0]
            d = mascara(x, y)
            if hh < -1:
                m = "agua"
            elif d > 0.9 or hh < 4:
                m = "areia"
            elif distancia_caminho(x, y) < 12:
                m = "terra"
            elif hh > 90:
                m = "rocha"
            elif dist(x, y, "mata") < REGIOES["mata"]["r"]:
                m = "mata"
            elif dist(x, y, "cidade") < REGIOES["cidade"]["r"] * 0.8:
                m = "pedra"
            else:
                m = "grama"
            px_m += [*chave[m], 1.0]
    alt.pixels = px_a
    mapa.pixels = px_m
    destino = os.path.join(RAIZ_PIRATAS, "assets", "roblox")
    os.makedirs(destino, exist_ok=True)
    alt.filepath_raw = os.path.join(destino, "sucata_heightmap.png")
    alt.file_format = "PNG"
    bpy.context.scene.render.image_settings.color_depth = "16"
    alt.save_render(alt.filepath_raw)
    mapa.filepath_raw = os.path.join(destino, "sucata_materiais.png")
    mapa.file_format = "PNG"
    mapa.save()
    print("heightmap:", w, "x", h, "px, altura", H0, "a", H1)


if __name__ == "__main__":
    montar()
    os.makedirs(os.path.dirname(SAIDA_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=SAIDA_BLEND)
    if "--roblox" in sys.argv:
        exportar_roblox()
    if "--render" in sys.argv:
        so = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--so=")]
        renderizar(so[0].split(",") if so else None)
