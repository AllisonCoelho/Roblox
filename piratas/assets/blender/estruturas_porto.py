"""Casas do Porto dos Caídos, modeladas à parte, com detalhe e com interior explorável.

Padrão do projeto (ver piratas/docs/ESTRUTURAS.md): toda estrutura é modelada e renderizada
sozinha, com fichas para aprovação, e só depois entra no mapa.

Uso:  <python com bpy> estruturas_porto.py [--so=virado,popa,barraco] [--sem-render]
Saída:
  piratas/assets/blender/estruturas_porto.blend            (ignorado pelo git)
  piratas/docs/mockups/estruturas/<casa>_<vista>.jpg       renders
  piratas/assets/roblox/estruturas/<casa>.fbx              malhas separadas (casco, interior...)

Escala: 1 unidade = 1 stud. Jogador = 5 studs. Porta livre >= 4 x 7 studs. A casa fica na
origem, com a porta virada para -X (no mapa a gente gira e posiciona).
"""
import math
import os
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
_args = sys.argv[:]
sys.argv = [sys.argv[0]]
import gerar_sucata as gs  # noqa: E402

sys.argv = _args
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

kit = gs.kit
gs.chao = lambda x, y: 0.0
T, R, S, por = gs.T, gs.R, gs.S, gs.por
RAIZ = os.path.dirname(os.path.dirname(AQUI))
DIR_RENDER = os.path.join(RAIZ, "docs", "mockups", "estruturas")
DIR_FBX = os.path.join(RAIZ, "assets", "roblox", "estruturas")
Z = Vector((0, 0, 1))
rng = random.Random(11)

# paleta (mesma família do mapa)
MAD = gs.MADEIRA
MAD_CL = gs.MADEIRA_CLARA
MAD_V = gs.MADEIRA_VELHA
MAD_NOVA = (0.74, 0.56, 0.34)
MAD_ESC = (0.28, 0.17, 0.10)
FERRO = gs.FERRO
FERRUGEM = (0.52, 0.28, 0.16)
LATAO = (0.80, 0.62, 0.28)
ZINCO = (0.56, 0.58, 0.58)
PANO = (0.86, 0.80, 0.66)
PANO_VERM = (0.66, 0.22, 0.18)
PANO_AZUL = (0.26, 0.40, 0.55)
CORDA = (0.72, 0.60, 0.40)
PEDRA = gs.ROCHA
PORTA_TINTA = (0.22, 0.40, 0.40)
VIDRO = gs.LANTERNA
PAPEL = (0.90, 0.84, 0.68)


# ============================================================ ferramentas

def eixo(d, up=Z):
    """Matriz que leva o eixo X para a direção d (Z fica o mais perto possível de up)."""
    x = d.normalized()
    y = up.cross(x)
    if y.length < 1e-5:
        y = Vector((0, 1, 0)).cross(x)
    y.normalize()
    z = x.cross(y)
    return Matrix((x, y, z)).transposed().to_4x4()


def viga(bm, p0, p1, s1, s2, cor, chanfro=0.08, tremor=0.02, up=Z, tinta=None):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    if d.length < 1e-4:
        return
    b = kit.bloco(d.length, s1, s2, rng, cor, chanfro=min(chanfro, s1 * 0.3, s2 * 0.3), tremor=tremor, tinta=tinta)
    por(bm, b, T((p0 + p1) / 2) @ eixo(d, up))


def caixa(bm, c, tam, cor, giro=0.0, chanfro=0.1, tremor=0.02, tinta=None, m=None):
    b = kit.bloco(tam[0], tam[1], tam[2], rng, cor, chanfro=min(chanfro, min(tam) * 0.3), tremor=tremor, tinta=tinta)
    por(bm, b, (m or Matrix()) @ T(c) @ R(giro, "Z"))


def cilindro(bm, c, r, h, cor, lados=8, m=None, tinta=None):
    por(bm, kit.torno([(r, 0), (r, h)], lados, cor, rng, tinta=tinta), (m or Matrix()) @ T(c))


def toro(bm, R_, r, cor, m, n1=14, n2=6, cores=None):
    """Anel (boia, rolo de corda, aro). cores = lista alternada por gomo."""
    b = kit.novo_bm()
    an = []
    for i in range(n1):
        a = i / n1 * math.tau
        c, s = math.cos(a), math.sin(a)
        an.append([b.verts.new(((R_ + r * math.cos(k / n2 * math.tau)) * c, (R_ + r * math.cos(k / n2 * math.tau)) * s,
                                r * math.sin(k / n2 * math.tau))) for k in range(n2)])
    camada = b.loops.layers.color["Col"]
    for i in range(n1):
        j = (i + 1) % n1
        for k in range(n2):
            q = (k + 1) % n2
            f = b.faces.new((an[i][k], an[j][k], an[j][q], an[i][q]))
            cc = cores[(i * len(cores)) // n1] if cores else cor
            for lp in f.loops:
                lp[camada] = (*cc, 1)
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    if not cores:
        kit.pintar(b, cor, rng.uniform(0.9, 1.05))
    por(bm, b, m)


def anel(bm, r1, r2, esp, cor, m, lados=12):
    """Aro chato (moldura de escotilha)."""
    b = kit.novo_bm()
    vs = []
    for i in range(lados):
        a = i / lados * math.tau
        c, s = math.cos(a), math.sin(a)
        vs.append([b.verts.new((r * c, r * s, z)) for r, z in ((r1, 0), (r2, 0), (r2, esp), (r1, esp))])
    for i in range(lados):
        j = (i + 1) % lados
        for k in range(4):
            q = (k + 1) % 4
            b.faces.new((vs[i][k], vs[j][k], vs[j][q], vs[i][q]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    kit.pintar(b, cor, rng.uniform(0.92, 1.05))
    por(bm, b, m)


def faixa(bm, b1, b2, n1, n2, esp, cor, tinta=None):
    """Sólido de uma tábua curva: duas bordas (listas de pontos) e a normal de cada ponto."""
    b = kit.novo_bm()
    A = [b.verts.new(p) for p in b1]
    B = [b.verts.new(p) for p in b2]
    A2 = [b.verts.new(p + n * esp) for p, n in zip(b1, n1)]
    B2 = [b.verts.new(p + n * esp) for p, n in zip(b2, n2)]
    for i in range(len(A) - 1):
        for quad in ((A2[i], A2[i + 1], B2[i + 1], B2[i]), (A[i], B[i], B[i + 1], A[i + 1]),
                     (A[i], A[i + 1], A2[i + 1], A2[i]), (B[i], B2[i], B2[i + 1], B[i + 1])):
            try:
                b.faces.new(quad)
            except ValueError:
                pass
    for i in (0, len(A) - 1):
        try:
            b.faces.new((A[i], A2[i], B2[i], B[i]))
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    kit.pintar(b, cor, tinta if tinta is not None else rng.uniform(0.84, 1.08), topo_claro=0.2)
    por(bm, b, Matrix())


def tom(cor, f):
    return tuple(min(c * f, 1) for c in cor)


def rocha(bm, c, tam, achatar=0.55):
    por(bm, kit.fazer_rocha(rng.randint(1, 99999), tam), T(c) @ R(rng.uniform(0, 360), "Z") @ S(1, 1, achatar))


def barril(bm, c, cor=MAD_CL, deitado=False, esc=1.0):
    m = T(c) @ (R(90, "Y") @ T((0, 0, -2.2 * esc)) if deitado else Matrix()) @ S(esc)
    por(bm, gs.barril(cor), m)
    for z in (0.6, 3.8):  # aros de ferro
        anel(bm, 1.75, 1.95, 0.3, FERRO, m @ T((0, 0, z)), lados=10)


def caixote(bm, c, t=3.0, giro=0.0):
    caixa(bm, c, (t, t, t), MAD_CL, giro, chanfro=0.15, tremor=0.04)
    for s in (-1, 1):  # ripas
        caixa(bm, c, (t * 1.02, 0.3, t * 0.16), MAD, giro, chanfro=0.05, m=T((0, 0, s * t * 0.32)))


def lampiao(bm, brilho, c, luzes=None):
    caixa(bm, Vector(c) + Vector((0, 0, 1.25)), (1.0, 1.0, 0.25), FERRO, chanfro=0.05)
    caixa(bm, Vector(c) + Vector((0, 0, -0.1)), (1.0, 1.0, 0.25), FERRO, chanfro=0.05)
    for dx in (-0.45, 0.45):
        for dy in (-0.45, 0.45):
            viga(bm, Vector(c) + Vector((dx, dy, 0)), Vector(c) + Vector((dx, dy, 1.2)), 0.12, 0.12, FERRO, chanfro=0)
    caixa(brilho, Vector(c) + Vector((0, 0, 0.55)), (0.75, 0.75, 1.0), VIDRO, chanfro=0.05, tinta=1.0)
    if luzes is not None:
        luzes.append(Vector(c) + Vector((0, 0, -0.7)))  # logo abaixo (dentro do vidro a luz ficaria presa)


def boneco(bm, c, giro=0.0):
    """Boneco de 5 studs para escala."""
    x, y, z = c
    m = T((x, y, z)) @ R(giro, "Z")
    for dy in (-0.5, 0.5):
        caixa(bm, (0, dy, 1.0), (1, 1, 2), (0.2, 0.3, 0.6), chanfro=0.05, tremor=0, m=m)
    caixa(bm, (0, 0, 3.0), (1, 2, 2), PANO_VERM, chanfro=0.05, tremor=0, m=m)
    caixa(bm, (0, 0, 4.6), (1.2, 1.2, 1.2), (0.96, 0.80, 0.55), chanfro=0.1, tremor=0, m=m)


# ============================================================ casa 1: Casco Virado (moradia)

class Casco:
    """Casco de barco de cabeça para baixo: popa reta (onde fica a porta) e proa pontuda."""

    def __init__(self, L, W, H):
        self.L, self.W, self.H = L, W, H

    def afina(self, t):
        return 0.82 + 0.18 * math.sin(t * math.pi) if t < 0.5 else math.sin(t * math.pi) ** 0.6

    def pt(self, t, a):
        af = self.afina(t)
        return Vector(((t - 0.5) * self.L, math.cos(a) * self.W / 2 * af, math.sin(a) * self.H * (0.45 + 0.55 * af)))

    def normal(self, t, a):
        e = 1e-3
        du = self.pt(t + e, a) - self.pt(t - e, a)
        dv = self.pt(t, a + e) - self.pt(t, a - e)
        n = du.cross(dv).normalized()
        p = self.pt(t, a)
        if n.dot(Vector((0, p.y, p.z))) < 0:
            n = -n
        return n

    def altura_em(self, t, y):
        """Altura do teto (por dentro) na posição t, y."""
        af = self.afina(t)
        c = max(-1, min(1, y / (self.W / 2 * af)))
        return math.sin(math.acos(c)) * self.H * (0.45 + 0.55 * af)


def casco_virado(pecas, brilho, luzes):
    """Moradia do pescador: casco virado de 40 x 18 x 13 studs, com interior."""
    cs = Casco(40, 18, 13)
    ext, inte, adr = pecas["Casco"], pecas["Interior"], pecas["Aderecos"]
    ESP = 0.45
    FRESTA = 0.012  # em radianos (~0,1 stud): 0 fecha as frestas
    T_MAX = 0.975
    # --- tábuas do costado (fiadas), com emendas e remendos
    K = 10
    for k in range(K):
        # frestas de propósito (pedido do dono): o sol e a lua passam entre as tábuas
        a0, a1 = k / K * math.pi + FRESTA, (k + 1) / K * math.pi - FRESTA
        sobe = 0.0
        cortes = [0.0] + sorted(rng.uniform(0.15, 0.85) for _ in range(rng.randint(1, 2))) + [T_MAX]
        for s in range(len(cortes) - 1):
            t0, t1 = cortes[s] + (0.003 if s else 0), cortes[s + 1] - (0.003 if s < len(cortes) - 2 else 0)
            ts = [t0 + (t1 - t0) * i / 16 for i in range(17)]
            cor = rng.choice([MAD, MAD, MAD_V, MAD_V, tom(MAD, 0.8)])
            if rng.random() < 0.12:
                cor = MAD_NOVA  # tábua trocada há pouco
            faixa(ext, [cs.pt(t, a0) + cs.normal(t, a0) * sobe for t in ts], [cs.pt(t, a1) + cs.normal(t, a1) * sobe for t in ts],
                  [cs.normal(t, a0) for t in ts], [cs.normal(t, a1) for t in ts], ESP, cor)
    # bico da proa fechado (o costado termina antes da ponta)
    anel_proa = [cs.pt(T_MAX - 0.004, math.pi * i / 12) + cs.normal(T_MAX, math.pi * i / 12) * 0.3 for i in range(13)]
    ponta = cs.pt(1.0, math.pi / 2)
    por(ext, kit.casco([tuple(p) for p in anel_proa] + [(ponta.x + 0.6, 0, 0.0), (ponta.x + 0.6, 0, anel_proa[6].z * 0.6)],
                       MAD_ESC, 1.0, chanfro=0.05), Matrix())
    # --- cintas (verdugos) e cintas de ferro
    for a in (0.32, math.pi - 0.32):
        ts = [i / 24 * T_MAX for i in range(25)]
        faixa(ext, [cs.pt(t, a - 0.035) + cs.normal(t, a) * ESP for t in ts], [cs.pt(t, a + 0.035) + cs.normal(t, a) * ESP for t in ts],
              [cs.normal(t, a) for t in ts], [cs.normal(t, a) for t in ts], 0.4, MAD_ESC)
    for t in (0.18, 0.47, 0.74):
        aas = [0.04 + (math.pi - 0.08) * i / 20 for i in range(21)]
        dt = 0.6 / cs.L
        faixa(ext, [cs.pt(t - dt, a) + cs.normal(t, a) * ESP for a in aas], [cs.pt(t + dt, a) + cs.normal(t, a) * ESP for a in aas],
              [cs.normal(t, a) for a in aas], [cs.normal(t, a) for a in aas], 0.18, FERRUGEM)
        for a in aas[1:-1:3]:  # rebites
            p = cs.pt(t, a) + cs.normal(t, a) * (ESP + 0.15)
            caixa(ext, p, (0.3, 0.3, 0.3), FERRO, chanfro=0.08, tremor=0)
    # remendo de chapa com rebites
    for (t, a, lw) in ((0.6, 0.75, (3.2, 2.4)), (0.3, math.pi - 0.9, (2.6, 2.0))):
        n = cs.normal(t, a)
        m = T(cs.pt(t, a) + n * (ESP + 0.08)) @ n.to_track_quat("Z", "X").to_matrix().to_4x4() @ R(rng.uniform(-12, 12), "Z")
        caixa(ext, (0, 0, 0), (lw[0], lw[1], 0.14), ZINCO, chanfro=0.04, tremor=0.01, m=m)
        for sx in (-1, 1):
            for sy in (-1, 1):
                caixa(ext, (sx * (lw[0] / 2 - 0.3), sy * (lw[1] / 2 - 0.3), 0.1), (0.25, 0.25, 0.2), FERRO, chanfro=0.05, tremor=0, m=m)
    # --- quilha por cima e roda de proa que sobe e enrola
    ts = [i / 30 * T_MAX for i in range(31)]
    for i in range(30):
        p0 = cs.pt(ts[i], math.pi / 2) + Z * ESP
        p1 = cs.pt(ts[i + 1], math.pi / 2) + Z * ESP
        viga(ext, p0, p1, 1.3, 1.1, MAD_ESC, chanfro=0.15)
    proa = cs.pt(T_MAX, math.pi / 2)
    base_proa = Vector((proa.x, 0, 0))
    curva = [base_proa + Vector((0.8, 0, 0))]
    for i in range(10):
        f = i / 9
        curva.append(base_proa + Vector((1.2 + 2.4 * math.sin(f * 1.6), 0, (proa.z + 3.5) * f ** 0.85)))
    for i in range(6):  # voluta no topo
        a = i / 6 * math.pi * 1.4
        curva.append(curva[10] + Vector((-1.3 + 1.3 * math.cos(a), 0, 1.3 * math.sin(a))))
    for i in range(len(curva) - 1):
        larg = 1.4 if i < 11 else 1.0
        viga(ext, curva[i], curva[i + 1], larg, larg * 0.9, MAD_ESC, chanfro=0.12, up=Vector((0, 1, 0)))
    # --- parede da popa (porta) em tábuas verticais
    x0 = -cs.L / 2
    meia = cs.W / 2 * cs.afina(0)
    PORTA_L, PORTA_A = 4.6, 7.8
    y = -meia + 0.6
    while y < meia - 0.3:
        larg = rng.uniform(1.1, 1.5)
        yc = y + larg / 2
        topo = cs.altura_em(0.0, yc) - 0.2
        if topo > 0.6:
            if abs(yc) < PORTA_L / 2 + 0.2:
                if topo > PORTA_A + 0.6:
                    caixa(ext, (x0 + 0.25, yc, (PORTA_A + 0.6 + topo) / 2), (0.5, larg - 0.08, topo - PORTA_A - 0.6), MAD_V)
            else:
                caixa(ext, (x0 + 0.25, yc, topo / 2), (0.5, larg - 0.08, topo), rng.choice([MAD_V, MAD, tom(MAD_V, 0.85)]))
        y += larg
    # travessas por dentro da parede
    for z in (2.5, 9.5):
        w = math.sqrt(max(0, 1 - (z / cs.altura_em(0.0, 0)) ** 2)) * meia - 0.4
        for s in (-1, 1):
            viga(inte, (x0 + 0.7, s * (PORTA_L / 2 + 0.5), z), (x0 + 0.7, s * w, z), 0.5, 0.6, MAD_ESC)
    # batente e porta aberta para dentro (passagem livre de 4.6 x 7.8)
    for s in (-1, 1):
        viga(ext, (x0 - 0.1, s * (PORTA_L / 2 + 0.25), 0), (x0 - 0.1, s * (PORTA_L / 2 + 0.25), PORTA_A + 0.4), 0.9, 0.5, MAD_ESC)
    viga(ext, (x0 - 0.1, -PORTA_L / 2 - 0.8, PORTA_A + 0.5), (x0 - 0.1, PORTA_L / 2 + 0.8, PORTA_A + 0.5), 0.9, 0.7, MAD_ESC)
    dobra = T((x0 + 0.5, PORTA_L / 2 - 0.1, 0)) @ R(100, "Z")  # abre para dentro
    for i in range(3):
        caixa(ext, (0.2, -0.75 - i * 1.45, PORTA_A / 2), (0.35, 1.4, PORTA_A - 0.3), PORTA_TINTA, chanfro=0.06, m=dobra)
    for z in (1.6, PORTA_A - 1.6):
        caixa(ext, (0.45, -2.2, z), (0.15, 4.0, 0.4), FERRO, chanfro=0.04, tremor=0, m=dobra)
    anel(ext, 0.35, 0.5, 0.12, LATAO, dobra @ T((0.5, -3.8, 3.8)) @ R(90, "Y"), lados=8)
    # degraus de pedra e placa com o nome
    caixa(ext, (x0 - 1.4, 0, 0.25), (2.6, 5.5, 0.5), PEDRA, chanfro=0.15, tremor=0.08)
    caixa(ext, (x0 - 2.9, 0.3, 0.12), (1.8, 4.2, 0.3), tom(PEDRA, 0.9), chanfro=0.12, tremor=0.08, giro=6)
    caixa(ext, (x0 - 0.6, 0, PORTA_A + 2.0), (0.3, 6.0, 1.5), MAD_CL, chanfro=0.1)
    for s in (-1, 1):
        viga(ext, (x0 - 0.6, s * 2.4, PORTA_A + 2.75), (x0 - 0.4, s * 2.4, PORTA_A + 3.6), 0.12, 0.12, FERRO, chanfro=0)
    for i in range(5):  # "letras" pintadas
        caixa(ext, (x0 - 0.78, -2.0 + i * 1.0, PORTA_A + 2.0), (0.05, 0.6, 0.7 if i % 2 else 0.5), MAD_ESC, chanfro=0, tremor=0.03)
    # boia salva-vidas e lampião da porta
    toro(ext, 1.2, 0.35, None, T((x0 - 0.35, -4.4, 5.5)) @ R(90, "Y"), n1=16, n2=6, cores=[PANO_VERM, PANO, PANO_VERM, PANO])
    caixa(ext, (x0 - 0.9, PORTA_L / 2 + 1.6, PORTA_A - 0.6), (2.0, 0.25, 0.25), FERRO, chanfro=0.04)
    lampiao(ext, brilho, (x0 - 1.7, PORTA_L / 2 + 1.6, PORTA_A - 2.4), luzes)
    # --- escotilhas redondas: aro de latão por fora, aro por dentro e vidro
    for t in (0.3, 0.62):
        for a in (0.6, math.pi - 0.6):
            n = cs.normal(t, a)
            rot = n.to_track_quat("Z", "X").to_matrix().to_4x4()
            p = cs.pt(t, a)
            anel(ext, 0.9, 1.35, 0.3, LATAO, T(p + n * ESP) @ rot)
            for k in range(6):
                caixa(ext, (1.12 * math.cos(k / 6 * math.tau), 1.12 * math.sin(k / 6 * math.tau), 0.3), (0.18, 0.18, 0.12), FERRO,
                      chanfro=0.04, tremor=0, m=T(p + n * ESP) @ rot)
            cilindro(brilho, (0, 0, -0.05), 0.92, ESP + 0.15, VIDRO, lados=12, m=T(p) @ rot, tinta=1.0)
            anel(inte, 0.9, 1.25, 0.2, MAD_ESC, T(p - n * 0.2) @ rot)
    # --- chaminé de ferro (sai do fogão lá dentro)
    xs, ys = -cs.L / 2 + 9.0, 4.6
    t_ch = (xs / cs.L) + 0.5
    zt = cs.altura_em(t_ch, ys)
    cilindro(ext, (xs, ys, 3.6), 0.55, zt + 4.5 - 3.6, FERRO, lados=8)
    caixa(ext, (xs, ys, zt + 0.4), (2.4, 2.4, 0.15), ZINCO, chanfro=0.04, giro=10)
    por(ext, kit.torno([(0.9, 0), (1.5, 0.3), (0.2, 1.4)], 8, FERRUGEM, rng), T((xs, ys, zt + 4.6)))
    for s in (-1, 1):  # suportes do chapéu
        viga(ext, (xs + s * 0.5, ys, zt + 4.4), (xs + s * 1.0, ys, zt + 4.8), 0.12, 0.12, FERRO, chanfro=0)
    # --- base de pedras ao longo da borda
    for a in (0.0, math.pi):
        t = 0.04
        while t < 0.93:
            p = cs.pt(t, a)
            rocha(ext, (p.x, p.y * 1.04, 0.1), rng.uniform(1.0, 1.6))
            t += rng.uniform(0.06, 0.09)
    rocha(ext, (base_proa.x + 1.2, 1.6, 0.0), 1.6)
    rocha(ext, (base_proa.x + 1.0, -1.5, 0.0), 1.4)

    # ===================== interior
    # cavernas (costelas) e sobrequilha
    t = 0.07
    while t < 0.9:
        aas = [0.03 + (math.pi - 0.06) * i / 16 for i in range(17)]
        for i in range(16):
            p0 = cs.pt(t, aas[i]) - cs.normal(t, aas[i]) * 0.02
            p1 = cs.pt(t, aas[i + 1]) - cs.normal(t, aas[i + 1]) * 0.02
            n = cs.normal(t, (aas[i] + aas[i + 1]) / 2)
            viga(inte, p0 - n * 0.4, p1 - n * 0.4, 0.75, 0.8, MAD_ESC, chanfro=0.1, up=n)
        t += 0.085
    for i in range(2, 27):
        p0 = cs.pt(ts[i], math.pi / 2) - Z * 1.1
        p1 = cs.pt(ts[i + 1], math.pi / 2) - Z * 1.1
        viga(inte, p0, p1, 1.0, 0.9, MAD_ESC, chanfro=0.12)
    # assoalho em tábuas compridas
    y = -cs.W / 2
    while y < cs.W / 2:
        larg = rng.uniform(1.0, 1.4)
        yc = y + larg / 2
        ts_ok = [tt / 100 for tt in range(0, 96) if cs.W / 2 * cs.afina(tt / 100) - 0.7 > abs(yc) + larg / 2]
        if ts_ok:
            xa, xb = (ts_ok[0] - 0.5) * cs.L + 0.55, (ts_ok[-1] - 0.5) * cs.L
            caixa(inte, ((xa + xb) / 2, yc, 0.35), (xb - xa, larg - 0.08, 0.4), rng.choice([MAD_CL, tom(MAD_CL, 0.9), MAD_V]),
                  chanfro=0.06, tremor=0.01)
        y += larg
    # fogão de ferro
    caixa(inte, (xs, ys, 1.9), (3.0, 2.6, 2.4), FERRO, chanfro=0.15)
    caixa(inte, (xs, ys, 3.25), (3.3, 2.9, 0.3), tom(FERRO, 1.3), chanfro=0.08)
    for dx in (-1.2, 1.2):
        for dy in (-1.0, 1.0):
            viga(inte, (xs + dx, ys + dy, 0.5), (xs + dx, ys + dy, 0.75), 0.4, 0.4, FERRO, chanfro=0)
    caixa(brilho, (xs, ys - 1.32, 1.7), (1.3, 0.1, 0.8), (1.0, 0.45, 0.15), chanfro=0.02, tinta=1.0)
    caixa(inte, (xs + 2.5, ys, 0.9), (1.4, 1.4, 1.2), MAD_V, chanfro=0.1)  # lenha
    for i in range(4):
        viga(inte, (xs + 1.9, ys - 0.5 + i * 0.35, 1.7), (xs + 3.1, ys - 0.5 + i * 0.35, 1.7), 0.32, 0.32, MAD, chanfro=0.05)
    por(inte, kit.torno([(0.6, 0), (0.7, 0.8), (0.5, 0.9)], 8, FERRUGEM, rng), T((xs - 0.6, ys, 3.4)))  # chaleira
    # mesa com bancos, vela, mapa e caneca
    mx, my = -2.0, -2.5
    caixa(inte, (mx, my, 3.1), (5.0, 3.0, 0.3), MAD_CL, chanfro=0.08)
    for dx in (-2.0, 2.0):
        for dy in (-1.1, 1.1):
            viga(inte, (mx + dx, my + dy, 0.55), (mx + dx, my + dy, 3.0), 0.35, 0.35, MAD, chanfro=0.05)
    for dx in (-3.6, 3.6):
        caixa(inte, (mx + dx, my, 1.9), (1.4, 1.4, 0.25), MAD_CL, chanfro=0.06)
        por(inte, kit.torno([(0.5, 0), (0.4, 1.3)], 6, MAD, rng), T((mx + dx, my, 0.55)))
    caixa(inte, (mx + 0.6, my - 0.2, 3.27), (2.4, 1.8, 0.04), PAPEL, chanfro=0, tremor=0, giro=8)
    cilindro(inte, (mx - 1.6, my + 0.6, 3.25), 0.3, 0.6, LATAO, lados=8)
    cilindro(brilho, (mx - 1.6, my + 0.6, 3.85), 0.15, 0.5, PANO, lados=6, tinta=1.0)
    cilindro(inte, (mx + 1.7, my + 0.8, 3.25), 0.35, 0.7, ZINCO, lados=8)
    # rede de dormir entre duas cavernas, perto da proa
    hx0, hx1 = 7.0, 13.5
    pts = [Vector((hx0 + (hx1 - hx0) * i / 10, 3.2, 5.0 - math.sin(i / 10 * math.pi) * 1.6)) for i in range(11)]
    faixa(inte, [p + Vector((0, -1.1, 0)) for p in pts], [p + Vector((0, 1.1, 0)) for p in pts], [Z] * 11, [Z] * 11, 0.15, PANO_AZUL)
    for p, q in ((pts[0], Vector((hx0 - 1.2, 3.2, 6.0))), (pts[-1], Vector((hx1 + 1.2, 3.2, 6.0)))):
        viga(inte, p, q, 0.12, 0.12, CORDA, chanfro=0)
    caixa(inte, (10.2, 3.2, 3.75), (1.6, 1.0, 0.5), PANO, chanfro=0.15, tremor=0.05)  # travesseiro
    # baú, prateleira com potes, sacos e barris
    por(inte, gs.bau(), T((12.0, -3.0, 0.55)) @ R(-10, "Z") @ S(0.55))
    sx = x0 + 1.0
    for z in (3.0, 5.2):
        caixa(inte, (sx + 0.6, -5.0, z), (1.2, 3.6, 0.2), MAD_CL, chanfro=0.04)
        for i in range(4):
            cilindro(inte, (sx + 0.6, -6.4 + i * 0.95, z + 0.1), rng.uniform(0.25, 0.35), rng.uniform(0.6, 1.0),
                     rng.choice([ZINCO, FERRUGEM, PANO, (0.3, 0.45, 0.3)]), lados=6)
    for dy in (-6.8, -3.2):
        viga(inte, (sx + 0.6, dy, 0.7), (sx + 0.6, dy, 5.4), 0.25, 0.25, MAD, chanfro=0)
    for i, (dx, dy) in enumerate(((3.5, -5.6), (4.6, -5.0), (16.0, 1.2))):
        caixa(inte, (dx, dy, 1.3), (1.6, 1.3, 1.6), (0.70, 0.62, 0.45), giro=rng.uniform(0, 40), chanfro=0.4, tremor=0.15)
    barril(inte, (4.5, 5.8, 0.55), esc=0.7)
    # tapete, remos cruzados e mapa pregado na parede da popa
    caixa(inte, (-4.0, 1.0, 0.6), (6.0, 3.6, 0.06), PANO_VERM, chanfro=0, tremor=0)
    for i in range(3):
        caixa(inte, (-4.0, -0.2 + i * 1.2, 0.64), (6.0, 0.2, 0.03), PANO, chanfro=0, tremor=0)
    for s in (-1, 1):
        viga(inte, (x0 + 0.8, 3.8 + s * 2.0, 3.0), (x0 + 0.8, 3.8 - s * 2.0, 8.0), 0.25, 0.25, MAD_CL, chanfro=0.05)
        caixa(inte, (x0 + 0.8, 3.8 - s * 2.1, 8.4 if s > 0 else 2.6), (0.15, 0.9, 1.6), MAD_CL, chanfro=0.05)
    caixa(inte, (x0 + 0.62, -4.3, 7.2), (0.04, 3.0, 2.2), PAPEL, chanfro=0, tremor=0.01)
    # rede de pesca e boias penduradas nas cavernas
    for i in range(6):
        p = Vector((-8 + i * 1.1, 6.0 - i * 0.05, 7.6 - abs(i - 2.5) * 0.5))
        viga(inte, p, p + Vector((0.3, 0.4, -3.6)), 0.08, 0.08, CORDA, chanfro=0)
    for i in range(4):
        viga(inte, Vector((-8.2, 6.1, 7.0 - i * 0.9)), Vector((-2.2, 6.0, 7.0 - i * 0.9 - 0.2 * (i % 2))), 0.08, 0.08, CORDA, chanfro=0)
    for i in range(3):
        toro(inte, 0.35, 0.18, (0.85, 0.55, 0.25), T((-7.0 + i * 2.2, 5.8, 3.7)) @ R(80, "X"), n1=8, n2=4)
    # lampião pendurado na sobrequilha
    for lx in (-6.0, 6.0):
        viga(inte, (lx, 0, cs.H - 1.6), (lx, 0, cs.H - 3.6), 0.1, 0.1, FERRO, chanfro=0)
        lampiao(inte, brilho, (lx, 0, cs.H - 5.0), luzes)

    # ===================== adereços de fora (opcionais no mapa)
    barril(adr, (x0 - 1.5, -7.2, 0))
    barril(adr, (x0 - 3.6, -6.2, 0), cor=MAD_V, esc=0.9)
    barril(adr, (x0 - 2.0, -8.6, 2.2), deitado=True, esc=0.8)
    caixote(adr, (x0 - 2.2, 7.6, 1.5), 3.0, giro=12)
    caixote(adr, (x0 - 2.0, 7.4, 4.5), 2.4, giro=-8)
    toro(adr, 1.4, 0.4, CORDA, T((x0 - 5.0, 6.0, 0.4)), n1=14, n2=5)
    toro(adr, 1.0, 0.4, CORDA, T((x0 - 5.0, 6.0, 1.1)), n1=12, n2=5)
    # banco de tábua em dois tocos
    for dy in (-1.8, 1.8):
        por(adr, kit.torno([(0.7, 0), (0.65, 1.6)], 7, MAD_V, rng), T((-10, -cs.W / 2 - 2.2 + dy * 0.1, 0)) @ T((0, dy, 0)))
    caixa(adr, (-10, -cs.W / 2 - 2.2, 1.75), (1.4, 5.2, 0.35), MAD_CL, chanfro=0.08)
    # varal: dois postes, corda e roupas
    p0, p1 = Vector((4.0, -cs.W / 2 - 5.5, 0)), Vector((16.0, -cs.W / 2 - 4.0, 0))
    for p in (p0, p1):
        por(adr, kit.torno([(0.35, 0), (0.3, 7.5)], 6, MAD, rng), T(p))
    viga(adr, p0 + Z * 7.2, p1 + Z * 7.2, 0.08, 0.08, CORDA, chanfro=0)
    for i, cor in enumerate((PANO, PANO_AZUL, PANO_VERM, PANO)):
        f = 0.18 + i * 0.2
        p = p0.lerp(p1, f) + Z * 7.15
        caixa(adr, p - Z * 1.3, (1.8, 0.12, 2.6 - (i % 2) * 0.8), cor, giro=math.degrees(math.atan2(p1.y - p0.y, p1.x - p0.x)),
              chanfro=0.03, tremor=0.06)
    # poste com lanterna no caminho e trilha de pedras
    por(adr, kit.torno([(0.5, 0), (0.4, 9), (0.001, 9.2)], 6, MAD, rng), T((x0 - 6.0, -4.5, 0)))
    caixa(adr, (x0 - 6.0, -3.6, 8.6), (0.4, 2.2, 0.4), MAD, chanfro=0.05)
    lampiao(adr, brilho, (x0 - 6.0, -2.6, 6.9), luzes)
    for i in range(6):
        caixa(adr, (x0 - 5.0 - i * 2.6, rng.uniform(-0.6, 0.6), 0.1), (rng.uniform(1.6, 2.2), rng.uniform(1.6, 2.4), 0.3),
              tom(PEDRA, rng.uniform(0.9, 1.1)), giro=rng.uniform(0, 90), chanfro=0.12, tremor=0.1)
    # âncora velha encostada na proa
    m = T((base_proa.x + 4.5, -4.5, 0)) @ R(-30, "Z") @ R(-18, "Y") @ S(0.28)
    por(adr, kit.bloco(3, 3, 40, rng, FERRUGEM, chanfro=0.4, tremor=0.2), m @ T((0, 0, 20)))
    por(adr, kit.bloco(22, 3, 3, rng, FERRUGEM, chanfro=0.4), m @ T((0, 0, 34)))
    for lado in (-1, 1):
        por(adr, kit.espinho((0, 0, 2), (lado * 14, 0, 10), 3.4, FERRUGEM), m)
    return dict(medidas="40 x 18 x 13 studs (sem a proa enrolada)", porta=f"{PORTA_L} x {PORTA_A} studs",
                interior="1 cômodo: fogão, mesa, rede, baú, prateleiras, redes de pesca",
                cam=dict(frente=((-46, -34, 20), (-6, 0, 5)), tras=((40, 30, 24), (0, 0, 5)),
                         corte=((-8, -40, 30), (0, 0, 3)), dentro=((x0 + 1.5, -1.5, 4.6), (10, 1.2, 3.2)),
                         detalhe=((x0 - 17, -11, 7.5), (x0, -1, 5.5))),
                corte=dict(min=(-30, -30, 1.0), max=(30, -0.8, 30)))


# ============================================================ casa 2: Casa da Popa (sobrado)

def casa_da_popa(pecas, brilho, luzes):
    """A popa de um navio enterrada até a linha d'água: térreo + convés + camarote em cima."""
    ext, inte, adr = pecas["Casco"], pecas["Interior"], pecas["Aderecos"]
    LP, ZD = 34.0, 12.0  # comprimento, altura do convés

    def meia(x, z=0.0):
        f = x / LP
        return 9.2 * (1 - 0.22 * f ** 2.5) * (1 - 0.06 * (z / ZD) ** 2)

    ESP = 0.5
    # --- costado em fiadas horizontais, nos dois lados
    linhas = [i * 1.25 for i in range(11)] + [ZD + 0.2]
    for lado in (-1, 1):
        for k in range(len(linhas) - 1):
            z0, z1 = linhas[k] + 0.06, linhas[k + 1] - 0.06  # frestas de ~0,12 stud
            cortes = [0.3] + sorted(rng.uniform(6, LP - 6) for _ in range(rng.randint(0, 2))) + [LP - 0.3]
            for s in range(len(cortes) - 1):
                xs = [cortes[s] + 0.08 + (cortes[s + 1] - cortes[s] - 0.16) * i / 10 for i in range(11)]
                b1 = [Vector((x, lado * meia(x, z0), z0)) for x in xs]
                b2 = [Vector((x, lado * meia(x, z1), z1)) for x in xs]
                ns = [Vector((0, lado, 0.06)).normalized()] * 11
                cor = rng.choice([MAD, MAD_V, tom(MAD, 0.85)])
                if rng.random() < 0.08:
                    cor = MAD_NOVA
                faixa(ext, b1, b2, ns, ns, ESP, cor)
        # verdugos
        for z in (3.9, 8.9):
            xs = [0.2 + (LP - 0.4) * i / 12 for i in range(13)]
            ns = [Vector((0, lado, 0))] * 13
            faixa(ext, [Vector((x, lado * (meia(x, z) + ESP), z - 0.3)) for x in xs], [Vector((x, lado * (meia(x, z) + ESP), z + 0.3)) for x in xs],
                  ns, ns, 0.4, MAD_ESC)
        # portinholas de canhão: uma fechada, uma aberta com o cano para fora
        for i, x in enumerate((9.0, 21.0)):
            y = lado * (meia(x, 6) + ESP + 0.1)
            if i == 0 or lado < 0:
                caixa(ext, (x, y, 6.4), (2.8, 0.3, 2.6), PANO_VERM if lado > 0 else MAD_ESC, chanfro=0.08)
                for z in (5.6, 7.2):
                    caixa(ext, (x, y + lado * 0.15, z), (3.0, 0.12, 0.3), FERRO, chanfro=0.03, tremor=0)
            else:
                caixa(ext, (x, y, 6.4), (3.0, 0.3, 2.8), MAD_ESC, chanfro=0.06)
                m = T((x, y + lado * 0.2, 7.9)) @ R(-lado * 70, "X")
                caixa(ext, (0, 0, 1.3), (2.8, 0.25, 2.6), PANO_VERM, chanfro=0.06, m=m)
                cano = T((x, lado * (meia(x, 6) - 2.0), 6.2)) @ R(-lado * 90, "X")
                por(ext, kit.torno([(0.75, 0), (0.6, 4.0), (0.75, 4.2), (0.75, 4.6)], 10, FERRO, rng), cano)
    # --- espelho de popa: tábuas horizontais, janelas de galeria, frisos
    def popa_y(z):
        return meia(LP, z) + ESP
    z = 0.0
    while z < ZD + 3.5:
        h = 1.2
        w = popa_y(min(z, ZD))
        caixa(ext, (LP + 0.25 + z * 0.04, 0, z + h / 2), (0.5, 2 * w, h - 0.08), rng.choice([MAD, MAD_V]), chanfro=0.08)
        z += h
    for i in range(4):  # galeria do térreo
        y = -4.8 + i * 3.2
        caixa(brilho, (LP + 0.7 + 7 * 0.04, y, 7.2), (0.2, 2.0, 2.8), VIDRO, chanfro=0.05, tinta=1.0)
        caixa(ext, (LP + 0.85 + 7 * 0.04, y, 7.2), (0.25, 0.25, 2.8), MAD_ESC, chanfro=0.04)
        caixa(ext, (LP + 0.85 + 7 * 0.04, y, 7.2), (0.25, 2.0, 0.25), MAD_ESC, chanfro=0.04)
        for zz in (5.7, 8.7):
            caixa(ext, (LP + 0.9 + 7 * 0.04, y, zz), (0.4, 2.6, 0.35), MAD_CL, chanfro=0.06)
    for zz in (4.6, 9.6):  # frisos dourados
        caixa(ext, (LP + 0.9 + zz * 0.04, 0, zz), (0.3, 2 * popa_y(zz) - 0.6, 0.35), LATAO, chanfro=0.05)
    # leme com ferragens
    viga(ext, (LP + 2.2, 0, -1.0), (LP + 1.3, 0, ZD + 1.0), 3.4, 0.8, MAD_ESC, up=Vector((0, 1, 0)))
    for zz in (2.0, 5.5, 9.0):
        caixa(ext, (LP + 1.4 + zz * 0.04, 0, zz), (2.2, 1.2, 0.4), FERRO, chanfro=0.05)
    # --- parede da frente (onde o navio partiu): tábuas verticais, porta e janela
    PORTA_L, PORTA_A = 4.4, 7.6
    y = -meia(0) - ESP
    while y < meia(0) + ESP:
        larg = rng.uniform(1.1, 1.5)
        yc = y + larg / 2
        topo = ZD + rng.uniform(-0.2, 0.6)
        if abs(yc) < PORTA_L / 2 + 0.2:
            caixa(ext, (0.0, yc, (PORTA_A + 0.6 + topo) / 2), (0.5, larg - 0.08, topo - PORTA_A - 0.6), MAD_V)
        elif 3.6 < yc < 6.4:
            caixa(ext, (0.0, yc, 1.9), (0.5, larg - 0.08, 3.8), MAD_V)
            caixa(ext, (0.0, yc, (6.8 + topo) / 2), (0.5, larg - 0.08, topo - 6.8), MAD_V)
        else:
            caixa(ext, (0.0, yc, topo / 2), (0.5, larg - 0.08, topo), rng.choice([MAD_V, MAD, tom(MAD_V, 0.85)]))
        y += larg
    # pontas quebradas do costado (lascas)
    for lado in (-1, 1):
        for k in range(6):
            zz = 1 + k * 2
            por(ext, kit.espinho((0.2, lado * (meia(0, zz) + 0.25), zz), (-1.5 - rng.uniform(0, 1.5), lado * (meia(0, zz) + 0.3), zz + 0.5),
                                 0.9, MAD_V), Matrix())
    for s in (-1, 1):
        viga(ext, (-0.35, s * (PORTA_L / 2 + 0.25), 0), (-0.35, s * (PORTA_L / 2 + 0.25), PORTA_A + 0.4), 0.9, 0.5, MAD_ESC)
    viga(ext, (-0.35, -PORTA_L / 2 - 0.8, PORTA_A + 0.5), (-0.35, PORTA_L / 2 + 0.8, PORTA_A + 0.5), 0.9, 0.7, MAD_ESC)
    dobra = T((0.4, -PORTA_L / 2 + 0.1, 0)) @ R(-100, "Z")  # abre para dentro
    for i in range(3):
        caixa(ext, (0.2, 0.72 + i * 1.42, PORTA_A / 2), (0.35, 1.38, PORTA_A - 0.3), PANO_VERM, chanfro=0.06, m=dobra)
    caixa(brilho, (0.05, 5.0, 5.3), (0.1, 2.6, 2.8), VIDRO, chanfro=0.04, tinta=1.0)
    for zz in (3.8, 6.8):
        caixa(ext, (-0.4, 5.0, zz), (0.5, 3.4, 0.35), MAD_ESC, chanfro=0.05)
    caixa(ext, (-0.45, 5.0, 5.3), (0.2, 0.25, 2.8), MAD_ESC, chanfro=0.03)
    caixa(ext, (-1.5, 0, 0.25), (2.6, 5.4, 0.5), PEDRA, chanfro=0.15, tremor=0.08)
    lampiao(ext, brilho, (-1.4, -PORTA_L / 2 - 1.4, PORTA_A - 2.2), luzes)
    caixa(ext, (-0.75, -PORTA_L / 2 - 1.4, PORTA_A - 0.4), (1.5, 0.25, 0.25), FERRO, chanfro=0.04)

    # ===================== convés (malha própria: o casco sozinho já passa de 20 mil triângulos)
    ext = pecas["Conves"]
    y = -meia(0) - ESP
    while y < meia(0) + ESP:
        larg = 1.25
        yc = y + larg / 2
        xs = [x / 2 for x in range(0, int(LP * 2) + 1) if meia(x / 2) + ESP > abs(yc) + 0.6]
        if xs:
            x_a, x_b = xs[0] + 0.25, xs[-1]
            buraco = 2.2 < yc < 6.8  # vão da escada
            if buraco:
                if 5.6 - x_a > 0.5:
                    caixa(ext, ((x_a + 5.6) / 2, yc, ZD + 0.25), (5.6 - x_a, larg - 0.06, 0.5), MAD_CL, chanfro=0.05)
                caixa(ext, ((13.4 + x_b) / 2, yc, ZD + 0.25), (x_b - 13.4, larg - 0.06, 0.5), MAD_CL, chanfro=0.05)
            else:
                caixa(ext, ((x_a + x_b) / 2, yc, ZD + 0.25), (x_b - x_a, larg - 0.06, 0.5), rng.choice([MAD_CL, tom(MAD_CL, 0.9)]),
                      chanfro=0.05)
        y += larg
    # amurada com balaústres e corrimão (sobe para a popa)
    for lado in (-1, 1):
        xs = [0.3 + (LP - 0.6) * i / 14 for i in range(15)]
        for i in range(14):
            xa, xb = xs[i], xs[i + 1]
            ya, yb = lado * (meia(xa, ZD) + 0.1), lado * (meia(xb, ZD) + 0.1)
            ha, hb = ZD + 3.0 + 1.5 * (xa / LP) ** 2, ZD + 3.0 + 1.5 * (xb / LP) ** 2
            viga(ext, (xa, ya, ha), (xb, yb, hb), 0.6, 0.45, MAD_ESC)
            viga(ext, (xa, ya, ZD + 0.5), (xa, ya, ha), 0.35, 0.35, MAD, chanfro=0.05)
            viga(ext, ((xa + xb) / 2, (ya + yb) / 2, ZD + 0.5), ((xa + xb) / 2, (ya + yb) / 2, (ha + hb) / 2), 0.28, 0.28, MAD, chanfro=0.05)
    for s in (-1, 1):  # frente do convés
        viga(ext, (0.2, s * 2.0, ZD + 3.0), (0.2, s * (meia(0) + 0.1), ZD + 3.0), 0.5, 0.45, MAD_ESC)
        for k in range(5):
            yy = s * (2.0 + k * (meia(0) - 1.9) / 4)
            viga(ext, (0.2, yy, ZD + 0.5), (0.2, yy, ZD + 3.0), 0.3, 0.3, MAD, chanfro=0.05)
    # brazola do vão da escada
    for xx in (5.6, 13.4):
        viga(ext, (xx, 2.2, ZD + 0.8), (xx, 6.8, ZD + 0.8), 0.4, 0.6, MAD_ESC)
    viga(ext, (5.6, 6.9, ZD + 0.8), (13.4, 6.9, ZD + 0.8), 0.4, 0.6, MAD_ESC)
    for xx in (5.6, 9.5, 13.4):
        viga(ext, (xx, 2.1, ZD + 0.5), (xx, 2.1, ZD + 3.4), 0.3, 0.3, MAD, chanfro=0.05)
    viga(ext, (5.6, 2.1, ZD + 3.4), (13.4, 2.1, ZD + 3.4), 0.4, 0.4, MAD_ESC)
    # toco do mastro com cesto da gávea, bandeira e cabos
    cilindro(ext, (9.0, -3.0, ZD + 0.5), 1.1, 14.0, MAD, lados=10)
    for zz in (ZD + 3, ZD + 9):
        anel(ext, 1.1, 1.35, 0.4, FERRO, T((9.0, -3.0, zz)), lados=10)
    anel(ext, 1.3, 2.8, 0.4, MAD_CL, T((9.0, -3.0, ZD + 12.0)), lados=12)
    for k in range(12):
        a = k / 12 * math.tau
        viga(ext, (9 + 2.6 * math.cos(a), -3 + 2.6 * math.sin(a), ZD + 12.4), (9 + 2.6 * math.cos(a), -3 + 2.6 * math.sin(a), ZD + 14.0),
             0.2, 0.2, MAD, chanfro=0)
    anel(ext, 2.4, 2.8, 0.3, MAD_ESC, T((9.0, -3.0, ZD + 14.0)), lados=12)
    cilindro(ext, (9.0, -3.0, ZD + 14.5), 0.3, 6.0, MAD, lados=6)
    for i in range(6):
        caixa(ext, (10.4, -3.0, ZD + 19.6 - i * 0.45), (2.6, 0.08, 0.45), PANO_VERM if i % 2 else PANO, chanfro=0, tremor=0.04)
    for lado in (-1, 1):
        viga(ext, (9.0, -3.0, ZD + 11.8), (6.0, lado * (meia(6, ZD) + 0.2), ZD + 3.2), 0.12, 0.12, CORDA, chanfro=0)
        viga(ext, (9.0, -3.0, ZD + 11.8), (12.0, lado * (meia(12, ZD) + 0.2), ZD + 3.2), 0.12, 0.12, CORDA, chanfro=0)
    # timão no convés (de enfeite, na frente do camarote)
    m = T((16.0, -3.0, ZD + 4.2)) @ R(90, "Y")
    toro(ext, 1.8, 0.18, MAD_CL, m, n1=16, n2=4)
    for k in range(8):
        a = k / 8 * math.tau
        viga(ext, m @ Vector((0, 0, 0)), m @ Vector((2.6 * math.cos(a), 2.6 * math.sin(a), 0)), 0.18, 0.18, MAD_CL, chanfro=0)
    caixa(ext, (16.0, -3.0, ZD + 2.3), (0.8, 0.9, 3.6), MAD_ESC, chanfro=0.1)

    # ===================== camarote (segundo andar), x de 18 a 33
    CX0, CX1, CH = 18.5, 32.5, 8.5
    def cam_y(x):
        return meia(x, ZD) - 0.9
    for lado in (-1, 1):
        x = CX0
        while x < CX1:
            larg = rng.uniform(1.1, 1.4)
            xc = x + larg / 2
            yy = lado * cam_y(xc)
            if 21.5 < xc < 24.5 or 27.5 < xc < 30.5:  # janelas
                caixa(ext, (xc, yy, ZD + 0.5 + 1.6), (larg - 0.06, 0.45, 3.2), MAD_V)
                caixa(ext, (xc, yy, ZD + 0.5 + 6.8), (larg - 0.06, 0.45, CH - 6.6), MAD_V)
            else:
                caixa(ext, (xc, yy, ZD + 0.5 + CH / 2), (larg - 0.06, 0.45, CH), rng.choice([MAD_V, MAD, tom(MAD_V, 0.85)]))
            x += larg
        for x0w in (23.0, 29.0):
            caixa(brilho, (x0w, lado * cam_y(x0w), ZD + 5.2), (2.8, 0.1, 3.4), VIDRO, chanfro=0.03, tinta=1.0)
            for zz in (ZD + 3.6, ZD + 6.9):
                caixa(ext, (x0w, lado * (cam_y(x0w) + 0.3), zz), (3.6, 0.4, 0.35), MAD_ESC, chanfro=0.05)
            caixa(ext, (x0w, lado * (cam_y(x0w) + 0.3), ZD + 5.2), (0.25, 0.25, 3.4), MAD_ESC, chanfro=0.03)
            caixa(ext, (x0w + 2.2, lado * (cam_y(x0w) + 0.6), ZD + 5.2), (0.15, 0.9, 3.4), PORTA_TINTA, chanfro=0.03)  # postigo
    # frente do camarote com porta
    y = -cam_y(CX0)
    while y < cam_y(CX0):
        larg = 1.3
        yc = y + larg / 2
        if abs(yc + 0.5) < 2.3:
            caixa(ext, (CX0, yc, ZD + 0.5 + 7.9), (0.45, larg - 0.06, 1.2), MAD_V)
        else:
            caixa(ext, (CX0, yc, ZD + 0.5 + CH / 2), (0.45, larg - 0.06, CH), MAD_V)
        y += larg
    for s in (-1, 1):
        viga(ext, (CX0 - 0.3, -0.5 + s * 2.4, ZD + 0.5), (CX0 - 0.3, -0.5 + s * 2.4, ZD + 7.6), 0.8, 0.45, MAD_ESC)
    viga(ext, (CX0 - 0.3, -3.3, ZD + 7.7), (CX0 - 0.3, 2.3, ZD + 7.7), 0.8, 0.6, MAD_ESC)
    # telhado de telhas de madeira com beiral
    meia_t = cam_y(25) + 1.4
    queda = math.degrees(math.atan2(3.2, meia_t))
    agua_l = math.hypot(3.2, meia_t)
    for lado in (-1, 1):
        # forro inclinado (fecha o telhado) e telhas por cima, em fiadas que se sobrepõem
        agua = T((0, 0, ZD + 0.5 + CH + 3.2)) @ R(-lado * queda, "X")
        caixa(ext, ((CX0 + CX1) / 2, lado * agua_l / 2, -0.35), (CX1 - CX0 + 3.2, agua_l, 0.3), MAD_V, chanfro=0.05, m=agua)
        for fila in range(7):
            yy = lado * (0.6 + fila * (agua_l - 0.6) / 6.5)
            x = CX0 - 1.4 + (fila % 2) * 0.7
            while x < CX1 + 1.4:
                caixa(ext, (x, yy, 0.0 + fila * 0.0), (1.3, 1.9, 0.3), rng.choice([MAD_ESC, tom(MAD_ESC, 1.2), FERRUGEM]),
                      chanfro=0.05, tremor=0.04, m=agua @ R(lado * -6, "X"))
                x += 1.4
        viga(ext, (CX0 - 1.6, 0, ZD + 0.5 + CH + 3.3), (CX1 + 1.6, 0, ZD + 0.5 + CH + 3.3), 0.8, 0.8, MAD_ESC)
    for x in (CX0, CX1):  # empenas
        for lado in (-1, 1):
            viga(ext, (x, lado * (cam_y(25) + 0.4), ZD + 0.5 + CH), (x, 0, ZD + 0.5 + CH + 3.2), 0.5, 0.5, MAD_ESC)
        for k in range(5):
            yy = -cam_y(25) + 0.6 + k * (2 * cam_y(25) - 1.2) / 4
            hz = 3.2 * (1 - abs(yy) / (cam_y(25) + 0.4))
            if hz > 0.4:
                caixa(ext, (x, yy, ZD + 0.5 + CH + hz / 2), (0.4, 1.9, hz), MAD_V, chanfro=0.05)
    # lanterna grande de popa
    cilindro(ext, (CX1 + 1.0, 0, ZD + 0.5 + CH + 3.6), 0.25, 2.0, FERRO, lados=6)
    por(ext, kit.torno([(0.6, 0), (1.4, 0.5), (1.4, 2.4), (0.4, 3.2), (0.1, 3.8)], 8, LATAO, rng), T((CX1 + 1.0, 0, ZD + CH + 5.8)))
    por(brilho, kit.torno([(1.0, 0), (1.45, 0.5), (1.45, 2.3), (0.9, 2.6)], 8, VIDRO, rng, tinta=1.0), T((CX1 + 1.0, 0, ZD + CH + 6.0)))
    luzes.append(Vector((CX1 + 1.0, 0, ZD + CH + 7.2)))

    # ===================== interior
    # cavernas por dentro do costado e vaus do convés
    x = 2.0
    while x < LP - 1:
        for lado in (-1, 1):
            zs = [i * 1.2 for i in range(11)]
            for i in range(10):
                viga(inte, (x, lado * (meia(x, zs[i]) - 0.4), zs[i]), (x, lado * (meia(x, zs[i + 1]) - 0.4), zs[i + 1]), 0.8, 0.8, MAD_ESC,
                     up=Vector((0, -lado, 0)))
        if not (5.0 < x < 14.0):
            viga(inte, (x, -meia(x, ZD) + 0.4, ZD - 0.4), (x, meia(x, ZD) - 0.4, ZD - 0.4), 0.8, 0.8, MAD_ESC)
        x += 3.2
    # assoalho do térreo
    y = -meia(0)
    while y < meia(0):
        larg = rng.uniform(1.0, 1.4)
        yc = y + larg / 2
        xs = [x / 2 for x in range(1, int(LP * 2)) if meia(x / 2) - 0.6 > abs(yc) + larg / 2]
        if xs:
            caixa(inte, ((xs[0] + xs[-1]) / 2 + 0.3, yc, 0.35), (xs[-1] - xs[0], larg - 0.08, 0.4), rng.choice([MAD_CL, tom(MAD_CL, 0.9), MAD_V]),
                  chanfro=0.06, tremor=0.01)
        y += larg
    # escada de navio até o convés: degraus de 1.15 de altura, 4 de largura
    for i in range(10):
        z = 0.55 + (i + 1) * 1.15
        xx = 2.6 + i * 1.15 + 0.9
        caixa(inte, (xx, 4.5, z - 0.2), (1.5, 4.2, 0.4), MAD_CL, chanfro=0.06)
    for yy in (2.3, 6.7):
        viga(inte, (2.4, yy, 0.6), (14.5, yy, ZD + 0.3), 0.4, 1.4, MAD_ESC)
        viga(inte, (2.2, yy, 3.6), (13.0, yy, ZD + 3.0), 0.25, 0.25, MAD, chanfro=0.04)
    # térreo: mesa grande, cadeiras, armário, fogão, barris, mapa e redes
    mx, my = 20.0, -1.5
    caixa(inte, (mx, my, 3.1), (7.0, 3.6, 0.35), MAD_CL, chanfro=0.08)
    for dx in (-3.0, 3.0):
        for dy in (-1.4, 1.4):
            viga(inte, (mx + dx, my + dy, 0.55), (mx + dx, my + dy, 2.95), 0.4, 0.4, MAD, chanfro=0.05)
    for dx in (-2.0, 0.0, 2.0):
        for s in (-1, 1):
            c = Vector((mx + dx, my + s * 3.0, 0))
            caixa(inte, c + Vector((0, 0, 1.95)), (1.4, 1.4, 0.25), MAD, chanfro=0.06)
            for ddx in (-0.5, 0.5):
                for ddy in (-0.5, 0.5):
                    viga(inte, c + Vector((ddx, ddy, 0.55)), c + Vector((ddx, ddy, 1.85)), 0.2, 0.2, MAD, chanfro=0)
            caixa(inte, c + Vector((0, s * 0.6, 3.1)), (1.4, 0.2, 2.2), MAD, chanfro=0.05)
    caixa(inte, (mx - 1.0, my, 3.3), (3.0, 2.2, 0.04), PAPEL, chanfro=0, tremor=0, giro=-6)
    cilindro(inte, (mx + 2.2, my + 0.8, 3.28), 0.3, 0.6, LATAO, lados=8)
    cilindro(brilho, (mx + 2.2, my + 0.8, 3.88), 0.15, 0.5, PANO, lados=6, tinta=1.0)
    caixa(inte, (LP - 1.6, 5.0, 4.0), (1.6, 4.0, 7.0), MAD, chanfro=0.12)  # armário
    for zz in (2.0, 4.0, 6.0):
        caixa(inte, (LP - 2.42, 5.0, zz), (0.1, 3.6, 0.15), MAD_ESC, chanfro=0)
    caixa(inte, (LP - 1.8, -4.5, 1.9), (2.6, 2.6, 2.4), FERRO, chanfro=0.15)  # fogão
    caixa(brilho, (LP - 3.12, -4.5, 1.7), (0.1, 1.2, 0.8), (1.0, 0.45, 0.15), chanfro=0.02, tinta=1.0)
    cilindro(inte, (LP - 1.8, -4.5, 3.1), 0.5, ZD - 3.1, FERRO, lados=8)
    for p in ((15.5, -6.5), (15.5, -4.0), (17.6, -6.7)):
        barril(inte, (p[0], p[1], 0.55), esc=0.75)
    for lx in (18.0, 27.0):
        viga(inte, (lx, 0.5, ZD - 0.8), (lx, 0.5, ZD - 2.2), 0.1, 0.1, FERRO, chanfro=0)
        lampiao(inte, brilho, (lx, 0.5, ZD - 3.6), luzes)
    # camarote: cama, escrivaninha com cartas, baú, globo de papel, rede, tapete
    z1 = ZD + 0.5
    caixa(inte, (30.0, 4.5, z1 + 1.0), (5.0, 3.4, 1.4), MAD, chanfro=0.12)
    caixa(inte, (30.0, 4.5, z1 + 1.9), (4.8, 3.2, 0.5), PANO_AZUL, chanfro=0.15, tremor=0.05)
    caixa(inte, (31.8, 4.5, z1 + 2.4), (1.0, 2.4, 0.5), PANO, chanfro=0.15, tremor=0.05)
    caixa(inte, (32.4, 4.5, z1 + 2.6), (0.4, 3.6, 4.0), MAD_ESC, chanfro=0.08)
    caixa(inte, (24.0, -5.0, z1 + 3.0), (4.0, 2.0, 0.3), MAD_CL, chanfro=0.08)
    for dx in (-1.7, 1.7):
        caixa(inte, (24.0 + dx, -5.0, z1 + 1.45), (0.5, 1.8, 2.8), MAD, chanfro=0.06)
    caixa(inte, (24.0, -5.0, z1 + 3.18), (2.6, 1.6, 0.04), PAPEL, chanfro=0, tremor=0, giro=4)
    por(inte, kit.torno([(0.001, -0.9), (0.6, -0.75), (0.9, 0), (0.6, 0.75), (0.001, 0.9)], 10, (0.55, 0.62, 0.50), rng),
        T((25.5, -5.0, z1 + 4.4)))
    cilindro(inte, (25.5, -5.0, z1 + 3.15), 0.12, 0.4, LATAO, lados=6)
    por(inte, gs.bau(), T((20.5, 4.5, z1)) @ R(90, "Z") @ S(0.5))
    caixa(inte, (25.5, 0.0, z1 + 0.05), (6.0, 4.0, 0.06), PANO_VERM, chanfro=0, tremor=0)
    lampiao(inte, brilho, (26.0, 0.0, z1 + CH - 2.0), luzes)
    viga(inte, (26.0, 0.0, z1 + CH - 0.6), (26.0, 0.0, z1 + CH + 1.0), 0.1, 0.1, FERRO, chanfro=0)

    # ===================== adereços de fora
    for p in ((-2.6, 7.0), (-4.4, 8.4)):
        barril(adr, (p[0], p[1], 0), cor=MAD_V)
    caixote(adr, (-2.6, -8.0, 1.5), 3.0, giro=20)
    toro(adr, 1.5, 0.4, CORDA, T((-4.6, -6.2, 0.4)), n1=14, n2=5)
    por(adr, kit.torno([(0.5, 0), (0.4, 9), (0.001, 9.2)], 6, MAD, rng), T((-7.0, 3.5, 0)))
    caixa(adr, (-7.0, 4.4, 8.6), (0.4, 2.2, 0.4), MAD, chanfro=0.05)
    lampiao(adr, brilho, (-7.0, 5.4, 6.9), luzes)
    for i in range(6):
        caixa(adr, (-3.5 - i * 2.6, rng.uniform(-0.6, 0.6), 0.1), (rng.uniform(1.6, 2.2), rng.uniform(1.6, 2.4), 0.3),
              tom(PEDRA, rng.uniform(0.9, 1.1)), giro=rng.uniform(0, 90), chanfro=0.12, tremor=0.1)
    for lado in (-1, 1):  # pedras onde o casco encosta no chão
        x = 0.5
        while x < LP:
            rocha(adr, (x, lado * (meia(x) + 0.9), 0.0), rng.uniform(1.0, 1.7))
            x += rng.uniform(2.6, 3.8)
    return dict(medidas="34 x 20 x 33 studs (com o mastro)", porta=f"{PORTA_L} x {PORTA_A} studs",
                interior="térreo (mesa de 6 lugares, fogão, armário) + escada + camarote (cama, escrivaninha, baú)",
                cam=dict(frente=((-36, -34, 30), (12, 0, 10)), tras=((70, 34, 34), (17, 0, 12)),
                         corte=((16, -52, 30), (17, 0, 9)), dentro=((2.5, 0.8, 5.0), (24, -1.5, 3.4)),
                         detalhe=((20.0, -4.0, ZD + 5.6), (31.0, 4.0, ZD + 2.2))),
                lente_detalhe=18,
                corte=dict(min=(-10, -30, 0.9), max=(50, -0.6, 40)))


# ============================================================ casa 3: Barraco de Remendos (fechado)

def barraco(pecas, brilho, luzes):
    """Barraco pequeno de tábuas e chapas, sem interior (fica trancado): 14 x 11 studs."""
    ext, adr = pecas["Casco"], pecas["Aderecos"]
    LX, LY, HP = 14.0, 11.0, 9.0
    caixa(ext, (0, 0, 0.6), (LX + 1.0, LY + 1.0, 1.2), PEDRA, chanfro=0.3, tremor=0.15)  # base
    for lado in (-1, 1):  # paredes compridas (y)
        x = -LX / 2
        while x < LX / 2:
            larg = rng.uniform(0.9, 1.6)
            h = HP + rng.uniform(-0.3, 0.4) - (0 if lado > 0 else 1.2)
            cor = rng.choice([MAD_V, MAD, MAD_NOVA, tom(MAD_V, 0.8), PORTA_TINTA, (0.55, 0.30, 0.22)])
            caixa(ext, (x + larg / 2, lado * LY / 2, 1.2 + h / 2), (larg - 0.1, 0.45, h), cor, giro=rng.uniform(-1, 1), chanfro=0.06, tremor=0.05)
            x += larg
    for lado in (-1, 1):  # paredes curtas (x)
        y = -LY / 2
        while y < LY / 2:
            larg = rng.uniform(0.9, 1.6)
            yc = y + larg / 2
            hmax = HP - 1.2 * (0.5 - yc / LY)  # telhado de uma água
            cor = rng.choice([MAD_V, MAD, tom(MAD_V, 0.8), (0.55, 0.30, 0.22)])
            if lado < 0 and abs(yc) < 2.1:
                caixa(ext, (lado * LX / 2, yc, 1.2 + 7.4 + (hmax - 7.4) / 2), (0.45, larg - 0.1, hmax - 7.4), cor)
            else:
                caixa(ext, (lado * LX / 2, yc, 1.2 + hmax / 2), (0.45, larg - 0.1, hmax), cor, chanfro=0.06, tremor=0.05)
            y += larg
    # porta fechada feita de tampa de escotilha + cadeado
    caixa(ext, (-LX / 2 - 0.1, 0, 1.2 + 3.6), (0.4, 4.0, 7.2), PORTA_TINTA, chanfro=0.1)
    for z in (2.4, 6.4):
        caixa(ext, (-LX / 2 - 0.35, 0, 1.2 + z), (0.15, 4.2, 0.4), FERRO, chanfro=0.04, tremor=0)
    caixa(ext, (-LX / 2 - 0.45, 1.4, 1.2 + 3.8), (0.3, 0.6, 0.8), LATAO, chanfro=0.08)
    # janela com roda de leme
    m = T((LX / 2 + 0.35, 0.5, 1.2 + 5.0)) @ R(90, "Y")
    cilindro(brilho, (0, 0, -0.3), 1.6, 0.2, VIDRO, lados=12, m=m, tinta=1.0)
    toro(ext, 1.7, 0.2, MAD_CL, m, n1=16, n2=4)
    for k in range(8):
        a = k / 8 * math.tau
        viga(ext, m @ Vector((0, 0, 0)), m @ Vector((2.5 * math.cos(a), 2.5 * math.sin(a), 0)), 0.2, 0.2, MAD_CL, chanfro=0)
    # telhado de chapas onduladas, cada uma com uma cor de ferrugem
    inc = math.atan2(1.2, LY)
    for i in range(6):
        x = -LX / 2 - 0.8 + i * (LX + 1.6) / 6 + (LX + 1.6) / 12
        cor = rng.choice([ZINCO, FERRUGEM, tom(ZINCO, 0.8), (0.40, 0.45, 0.42)])
        mm = T((x, 0, 1.2 + HP - 0.6 + 0.3)) @ R(math.degrees(inc), "X") @ R(rng.uniform(-2, 2), "Z")
        for k in range(6):  # ondas
            caixa(ext, (-1.2 + k * 0.5, 0, 0.12 * (k % 2)), (0.55, LY + 2.0, 0.12), cor, chanfro=0.02, tremor=0.01, m=mm)
        for yy in (-LY / 2, 0, LY / 2):
            caixa(ext, (0, yy, 0.25), (0.25, 0.25, 0.2), FERRO, chanfro=0.04, tremor=0, m=mm)
    # chaminé de barris empilhados
    zb = 1.2 + HP - 0.2
    for k in range(3):
        esc = 0.55 - k * 0.07
        barril(ext, (LX / 2 - 2.5, LY / 2 - 2.0, zb), cor=FERRUGEM, esc=esc)
        zb += 4.4 * esc - 0.15
    # toldo de vela velha em dois postes
    for s in (-1, 1):
        por(ext, kit.torno([(0.35, 0), (0.3, 7.0)], 6, MAD, rng), T((-LX / 2 - 5.0, s * 4.0, 0)))
    pts = [Vector((-LX / 2 - 5.0 + 5.0 * i / 8, 0, 7.0 + 1.6 * i / 8 - math.sin(i / 8 * math.pi) * 0.8)) for i in range(9)]
    faixa(ext, [p + Vector((0, -4.6, 0)) for p in pts], [p + Vector((0, 4.6, 0)) for p in pts], [Z] * 9, [Z] * 9, 0.12, PANO)
    for i in range(0, 9, 2):
        caixa(ext, pts[i] + Vector((0, 0, 0.1)), (0.3, 9.2, 0.06), PANO_VERM, chanfro=0, tremor=0.01)
    # varanda de caixotes, rede, lampião, placa torta
    caixote(adr, (-LX / 2 - 3.0, -4.0, 1.5), 3.0, giro=8)
    caixote(adr, (-LX / 2 - 3.2, -3.8, 4.3), 2.6, giro=-10)
    barril(adr, (-LX / 2 - 3.0, 4.2, 0), cor=MAD_V)
    lampiao(ext, brilho, (-LX / 2 - 1.2, -2.8, 1.2 + 6.0), luzes)
    caixa(ext, (-LX / 2 - 0.7, -2.8, 1.2 + 7.7), (1.2, 0.25, 0.25), FERRO, chanfro=0.04)
    caixa(ext, (-LX / 2 - 0.35, 3.6, 1.2 + 6.6), (0.2, 3.2, 1.3), MAD_CL, chanfro=0.08, giro=0, m=T((0, 0, 0)) @ R(6, "X"))
    for i in range(6):
        p = Vector((LX / 2 - 1 - i * 1.6, -LY / 2 - 0.5, 1.2 + 7.6 - abs(i - 2.5) * 0.35))
        viga(adr, p, p + Vector((0.2, -0.3, -3.4)), 0.08, 0.08, CORDA, chanfro=0)
    for i in range(3):
        viga(adr, Vector((LX / 2 - 1, -LY / 2 - 0.55, 1.2 + 7.0 - i * 1.0)), Vector((LX / 2 - 9, -LY / 2 - 0.55, 1.2 + 7.0 - i * 1.0)),
             0.08, 0.08, CORDA, chanfro=0)
    for i in range(5):
        caixa(adr, (-LX / 2 - 6.0 - i * 2.4, rng.uniform(-0.5, 0.5), 0.1), (2.0, 2.0, 0.3), tom(PEDRA, rng.uniform(0.9, 1.1)),
              giro=rng.uniform(0, 90), chanfro=0.12, tremor=0.1)
    return dict(medidas="15 x 12 x 15 studs (com a chaminé)", porta="fechada (sem interior)", interior="não tem (trancado)",
                cam=dict(frente=((-30, -24, 14), (-2, 0, 5)), tras=((26, 22, 16), (0, 0, 5)), detalhe=((-27, -12, 8.5), (-7, 0, 5.0))),
                corte=None)


CASAS = [("virado", "Casco Virado", casco_virado), ("popa", "Casa da Popa", casa_da_popa), ("barraco", "Barraco de Remendos", barraco)]


# ============================================================ cena, render e exportação

def chao_render(raio=60):
    bm = kit.novo_bm()
    camada = bm.loops.layers.color["Col"]
    n = 40
    vs = {}
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = (i / n - 0.5) * 2 * raio, (j / n - 0.5) * 2 * raio
            vs[i, j] = bm.verts.new((x, y, -0.05 + 0.15 * math.sin(x * 0.3) * math.cos(y * 0.27)))
    for j in range(n):
        for i in range(n):
            f = bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
            c = f.calc_center_median()
            d = math.hypot(c.x, c.y)
            cor = gs.TERRA if d < 22 + 4 * math.sin(c.x * 0.2) else gs.GRAMA.__class__(gs.GRAMA[q] + (gs.GRAMA_CLARA[q] - gs.GRAMA[q]) * rng.random() * 0.6 for q in range(3))
            if c.x < -20 and abs(c.y) < 3 + 0.5 * math.sin(c.x):
                cor = tom(gs.TERRA, 0.9)
            for lp in f.loops:
                lp[camada] = (*tom(cor, 0.95 + 0.05 * math.sin(i * 1.7 + j * 2.3)), 1)
    return bm


def cena(luzes_pontos):
    c = bpy.context.scene
    c.render.engine = "CYCLES"
    c.cycles.samples = 48
    c.cycles.use_denoising = True
    c.cycles.max_bounces = 6
    c.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("Ceu")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.62, 0.80, 0.95, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
    c.world = w
    sol = bpy.data.objects.new("Sol", bpy.data.lights.new("Sol", "SUN"))
    sol.data.energy = 3.4
    sol.data.angle = math.radians(3)
    sol.rotation_euler = (math.radians(50), math.radians(10), math.radians(215))
    c.collection.objects.link(sol)
    for i, p in enumerate(luzes_pontos):
        lz = bpy.data.objects.new(f"Luz{i}", bpy.data.lights.new(f"Luz{i}", "POINT"))
        lz.data.energy = 900
        lz.data.color = (1.0, 0.72, 0.42)
        lz.data.shadow_soft_size = 0.4
        lz.location = p
        c.collection.objects.link(lz)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.clip_start = 0.1
    c.collection.objects.link(cam)
    c.camera = cam
    return c, cam


def foto(c, cam, caminho, de, para, lente=32, res=(1600, 1000)):
    c.render.resolution_x, c.render.resolution_y = res
    cam.location = de
    cam.rotation_euler = (Vector(para) - Vector(de)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lente
    c.render.filepath = caminho
    c.render.image_settings.file_format = "JPEG"
    c.render.image_settings.quality = 90
    bpy.ops.render.render(write_still=True)
    print("render:", os.path.basename(caminho), flush=True)


def cortar(objs, caixa_corte):
    """Corte para mostrar o interior: subtrai uma caixa das malhas de fora (só para o render)."""
    lo, hi = Vector(caixa_corte["min"]), Vector(caixa_corte["max"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(lo + hi) / 2)
    cubo = bpy.context.object
    cubo.scale = hi - lo
    cubo.hide_render = True
    cubo.display_type = "WIRE"
    mods = []
    for o in objs:
        md = o.modifiers.new("Corte", "BOOLEAN")
        md.operation = "DIFFERENCE"
        md.solver = "FLOAT" if "FLOAT" in [i.identifier for i in md.bl_rna.properties["solver"].enum_items] else "FAST"
        md.object = cubo
        mods.append((o, md))
    return cubo, mods


def main():
    so = None
    for a in sys.argv:
        if a.startswith("--so="):
            so = a.split("=", 1)[1].split(",")
    render = "--sem-render" not in sys.argv
    os.makedirs(DIR_RENDER, exist_ok=True)
    os.makedirs(DIR_FBX, exist_ok=True)
    fichas = {}
    for chave, titulo, fazer in CASAS:
        if so and chave not in so:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mat = kit.criar_material("Madeira", rugosidade=0.85)
        mat_brilho = kit.criar_material("Brilho", emissao=3.0)
        pecas = {n: kit.novo_bm() for n in ("Casco", "Conves", "Interior", "Aderecos")}
        brilho = kit.novo_bm()
        luzes = []
        info = fazer(pecas, brilho, luzes)
        objs = {}
        tris = {}
        for nome, bm in list(pecas.items()) + [("Vidros", brilho)]:
            if not bm.faces:
                bm.free()
                continue
            ob = kit.registrar(f"{titulo.replace(' ', '')}_{nome}", bm, mat_brilho if nome == "Vidros" else mat)
            bpy.context.scene.collection.objects.link(ob)
            objs[nome] = ob
            tris[nome] = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        print(chave, "triângulos:", tris, flush=True)
        # FBX para o Roblox (cada malha vira uma MeshPart; nenhuma passa de 20 mil triângulos)
        bpy.ops.object.select_all(action="DESELECT")
        for ob in objs.values():
            ob.select_set(True)
        bpy.ops.export_scene.fbx(filepath=os.path.join(DIR_FBX, f"{chave}.fbx"), use_selection=True, apply_unit_scale=True,
                                 axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", colors_type="SRGB")
        if render:
            chao_ob = kit.registrar("Chao", chao_render(), mat)
            bpy.context.scene.collection.objects.link(chao_ob)
            boneco_bm = kit.novo_bm()
            cams = info["cam"]
            p_frente = Vector(cams["frente"][1])
            boneco(boneco_bm, (p_frente.x - 10, p_frente.y - 6, 0), giro=30)
            bon = kit.registrar("Boneco", boneco_bm, mat)
            bpy.context.scene.collection.objects.link(bon)
            c, cam = cena(luzes)
            for vista in ("frente", "tras", "detalhe"):
                de, para = cams[vista]
                foto(c, cam, os.path.join(DIR_RENDER, f"{chave}_{vista}.jpg"), de, para, lente=info.get("lente_detalhe", 45) if vista == "detalhe" else 32)
            if info.get("corte"):
                de, para = cams["dentro"]
                c.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
                foto(c, cam, os.path.join(DIR_RENDER, f"{chave}_dentro.jpg"), de, para, lente=18)
                c.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
                cubo, mods = cortar([objs[n] for n in ("Casco", "Conves", "Vidros") if n in objs], info["corte"])
                de, para = cams["corte"]
                foto(c, cam, os.path.join(DIR_RENDER, f"{chave}_corte.jpg"), de, para, lente=30)
                for o, md in mods:
                    o.modifiers.remove(md)
                bpy.data.objects.remove(cubo, do_unlink=True)
        fichas[chave] = dict(titulo=titulo, tris=tris, **{k: v for k, v in info.items() if k in ("medidas", "porta", "interior")})
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, f"estrutura_{chave}.blend"))
    import json
    caminho = os.path.join(DIR_RENDER, "fichas.json")
    antigo = json.load(open(caminho)) if os.path.exists(caminho) else {}
    antigo.update(fichas)
    json.dump(antigo, open(caminho, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
