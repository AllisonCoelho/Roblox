"""Ferramentas de detalhe para as estruturas (a partir do lote 2 dos marcos).

O kit do Nexo faz blocos chanfrados; aqui ficam as formas que ele não tem: madeira contínua que
curva e afina, ponta lascada, tábua com veio e prego, rocha facetada com linha de maré, terreno,
tecido com rasgo, corda torcida, corrente, letreiro legível, palmeira, bicho de praia.

Tudo escreve direto no bmesh de destino, com a cor no atributo "Col", e aceita uma matriz `m`.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

Z = Vector((0, 0, 1))
rng = random.Random(77)

RET = [(1, 0.7), (0.7, 1), (-0.7, 1), (-1, 0.7), (-1, -0.7), (-0.7, -1), (0.7, -1), (1, -0.7)]  # retângulo de quina quebrada
QUAD = [(1, 1), (-1, 1), (-1, -1), (1, -1)]


def redondo(n, giro=0.0):
    return [(math.cos(i / n * math.tau + giro), math.sin(i / n * math.tau + giro)) for i in range(n)]


def tom(cor, f):
    return tuple(max(0.0, min(c * f, 1.0)) for c in cor)


def mix(a, b, f):
    f = max(0.0, min(1.0, f))
    return tuple(a[i] + (b[i] - a[i]) * f for i in range(3))


def suave(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ruido(x, y, z=0.0):
    return noise.noise(Vector((x, y, z)))


def T(*c):
    return Matrix.Translation(c[0] if len(c) == 1 else c)


def R(g, e):
    return Matrix.Rotation(math.radians(g), 4, e)


def E(x, y=None, z=None):
    return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))


def parede(p, n, giro=0.0):
    """Matriz de um plano de parede: X para a direita de quem olha, Y para cima, Z saindo da parede."""
    n = Vector(n).normalized()
    x = Z.cross(n)
    x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0))
    y = n.cross(x)
    return Matrix.Translation(p) @ Matrix((x, y, n)).transposed().to_4x4() @ R(giro, "Z")


def adicionar(bm, vs, fs, cor, m=None, var=0.0, fora=True, topo=0.22):
    """Junta vértices e faces ao bmesh. cor: tupla, lista por face ou função(i_face, centro, normal)."""
    camada = bm.loops.layers.color["Col"]
    bv = [bm.verts.new(m @ Vector(v) if m is not None else v) for v in vs]
    novas, idx = [], []
    for i, f in enumerate(fs):
        try:
            novas.append(bm.faces.new([bv[k] for k in f]))
            idx.append(i)
        except ValueError:
            pass
    if fora:
        bmesh.ops.recalc_face_normals(bm, faces=novas)
    for i, f in zip(idx, novas):
        f.normal_update()
        n = f.normal
        c = cor(i, f.calc_center_median(), n) if callable(cor) else (cor[i] if isinstance(cor, list) else cor)
        l = (1 - topo) + topo * max(n.z, 0) if n.z > -0.3 else (1 - topo) * 0.85
        c = tom(c, l * (1 + (rng.uniform(-var, var) if var else 0)))
        for lp in f.loops:
            lp[camada] = (*c, 1)
    return novas


# ------------------------------------------------------------------ varredura

def varrer(bm, pts, secs, cor, up=Z, perfil=RET, m=None, jit=0.0, var=0.07, tampas=True):
    """Peça contínua que segue os pontos. secs: (largura, altura) ou lista por ponto.

    cor: tupla ou função(i_segmento, k_lado, ponto). up: vetor ou lista por ponto (a altura aponta para ele).
    """
    pts = [Vector(p) for p in pts]
    n, q = len(pts), len(perfil)
    vs, fs, cs = [], [], []
    faixa = [1 + rng.uniform(-var, var) for _ in range(q)]
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        u = Vector(up[i] if isinstance(up, list) else up)
        lado = u.cross(t)
        if lado.length < 1e-4:
            lado = Vector((0, 1, 0)).cross(t)
        lado.normalize()
        cima = t.cross(lado)
        w, h = secs[i] if isinstance(secs, list) else secs
        for a, b in perfil:
            j = Vector((rng.uniform(-jit, jit), rng.uniform(-jit, jit), rng.uniform(-jit, jit))) if jit else Vector()
            vs.append(p + lado * a * w / 2 + cima * b * h / 2 + j)
    for i in range(n - 1):
        seg = 1 + rng.uniform(-var, var) * 0.5
        for k in range(q):
            k2 = (k + 1) % q
            fs.append((i * q + k, i * q + k2, (i + 1) * q + k2, (i + 1) * q + k))
            c = cor(i, k, (pts[i] + pts[i + 1]) / 2) if callable(cor) else cor
            cs.append(tom(c, faixa[k] * seg))
    if tampas:
        for i in (0, n - 1):
            fs.append(tuple(i * q + k for k in range(q)))
            c = cor(min(i, n - 2), 0, pts[i]) if callable(cor) else cor
            cs.append(tom(c, 1.08))
    adicionar(bm, vs, fs, cs, m)


def barra(bm, p0, p1, w, h, cor, up=Z, m=None, perfil=RET, var=0.06):
    varrer(bm, [p0, p1], (w, h), cor, up=up, m=m, perfil=perfil, var=var)


def lascas(bm, p, d, w, h, cor, up=Z, m=None, comp=1.5, nx=3, nz=2):
    """Ponta quebrada: a seção vira farpas de comprimento diferente."""
    p, d = Vector(p), Vector(d).normalized()
    lado = Vector(up).cross(d)
    lado = lado.normalized() if lado.length > 1e-4 else Vector((0, 1, 0))
    cima = d.cross(lado)
    for i in range(nx):
        for j in range(nz):
            a0, a1 = i / nx - 0.5, (i + 1) / nx - 0.5
            b0, b1 = j / nz - 0.5, (j + 1) / nz - 0.5
            base = [p + lado * a * w * 0.92 + cima * b * h * 0.92 for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
            c = sum(base, Vector()) / 4
            ponta = c + d * comp * rng.uniform(0.25, 1.0) + lado * rng.uniform(-0.1, 0.1) * w + cima * rng.uniform(-0.1, 0.1) * h
            adicionar(bm, base + [ponta], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], cor, m, var=0.12)


def prego(bm, p, n, r=0.13, cor=(0.20, 0.19, 0.19), m=None):
    mm = (m if m is not None else Matrix()) @ T(p) @ Vector(n).to_track_quat("Z", "X").to_matrix().to_4x4()
    vs = [(x * r, y * r, 0) for x, y in QUAD] + [(x * r * 0.6, y * r * 0.6, r * 0.8) for x, y in QUAD]
    adicionar(bm, vs, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], cor, mm, fora=False)


def tabua(bm, p0, p1, larg, esp, cor, up=Z, m=None, tiras=3, quebra=(0.0, 0.0), pregos=False, empeno=0.0):
    """Tábua com veio (tiras de tom diferente), ponta irregular e pregos. up = face larga."""
    p0, p1, up = Vector(p0), Vector(p1), Vector(up)
    d = (p1 - p0).normalized()
    lado = up.cross(d).normalized()
    up = d.cross(lado)
    nl = 3 if empeno else 1
    off0 = [rng.uniform(0, quebra[0]) if quebra[0] else rng.uniform(0, 0.05) for _ in range(tiras + 1)]
    off1 = [rng.uniform(0, quebra[1]) if quebra[1] else rng.uniform(0, 0.05) for _ in range(tiras + 1)]
    vs = []
    for s in (1, -1):
        for i in range(nl + 1):
            f = i / nl
            arco = up * empeno * math.sin(f * math.pi)
            for j in range(tiras + 1):
                a, b = p0 + d * off0[j], p1 - d * off1[j]
                calha = 0.03 if 0 < j < tiras and s > 0 else 0.0
                vs.append(a.lerp(b, f) + arco + lado * (j / tiras - 0.5) * larg + up * (s * esp / 2 - calha))
    w = tiras + 1
    base = (nl + 1) * w
    tons = [rng.uniform(0.88, 1.08) for _ in range(tiras)]
    fs, cs = [], []
    for i in range(nl):
        for j in range(tiras):
            a = i * w + j
            fs += [(a, a + 1, a + 1 + w, a + w), (base + a, base + a + w, base + a + 1 + w, base + a + 1)]
            cs += [tom(cor, tons[j]), tom(cor, tons[j] * 0.9)]
        for j in (0, tiras):
            a = i * w + j
            fs.append((a, a + w, base + a + w, base + a))
            cs.append(tom(cor, 0.85))
    for i in (0, nl):
        for j in range(tiras):
            a = i * w + j
            fs.append((a, a + 1, base + a + 1, base + a))
            cs.append(tom(cor, 1.12))  # topo do corte, mais claro
    adicionar(bm, vs, fs, cs, m)
    if pregos:
        for f, o in ((0, off0), (1, off1)):
            q = p0 + d * (max(o) + 0.35) if f == 0 else p1 - d * (max(o) + 0.35)
            for s in ((-1, 1) if larg > 0.8 else (0,)):
                prego(bm, q + lado * s * larg * 0.28 + up * esp / 2, up, m=m)


def torno(bm, perfil, lados, cor, m=None, var=0.05, giro=0.0, estrela=0.0, tampas=True):
    """Peça torneada. perfil: [(raio, z)]. cor: tupla, lista por anel ou função(i, k, centro). tampas=False deixa o miolo vazado."""
    vs, fs, cs = [], [], []
    for r, z in perfil:
        for k in range(lados):
            a = k / lados * math.tau + giro
            rr = max(r, 0.001) * (1 - estrela * (k % 2))
            vs.append((rr * math.cos(a), rr * math.sin(a), z))
    for i in range(len(perfil) - 1):
        for k in range(lados):
            k2 = (k + 1) % lados
            fs.append((i * lados + k, i * lados + k2, (i + 1) * lados + k2, (i + 1) * lados + k))
            z = (perfil[i][1] + perfil[i + 1][1]) / 2
            a = (k + 0.5) / lados * math.tau + giro
            c = cor(i, k, Vector((perfil[i][0] * math.cos(a), perfil[i][0] * math.sin(a), z))) if callable(cor) else (
                cor[min(i, len(cor) - 1)] if isinstance(cor, list) else cor)
            cs.append(tom(c, 1 + rng.uniform(-var, var)))
    for i in (0, len(perfil) - 1):
        if tampas and perfil[i][0] > 0.02:
            fs.append(tuple(i * lados + k for k in range(lados)))
            c = cor(min(i, len(perfil) - 2), 0, Vector((0, 0, perfil[i][1]))) if callable(cor) else (cor[min(i, len(cor) - 1)] if isinstance(cor, list) else cor)
            cs.append(c)
    adicionar(bm, vs, fs, cs, m)


def eixo_z(d):
    return Vector(d).to_track_quat("Z", "X").to_matrix().to_4x4()


def cilindro(bm, p0, p1, r0, r1, cor, lados=8, m=None, var=0.05):
    p0, p1 = Vector(p0), Vector(p1)
    torno(bm, [(r0, 0), (r1, (p1 - p0).length)], lados, cor, (m if m is not None else Matrix()) @ T(p0) @ eixo_z(p1 - p0), var=var)


def aro(bm, R_, r, cor, m, n1=12, n2=4, achata=1.0, oval=1.0):
    vs, fs = [], []
    for i in range(n1):
        a = i / n1 * math.tau
        for k in range(n2):
            b = k / n2 * math.tau + math.pi / n2
            rr = R_ + r * math.cos(b)
            vs.append((rr * math.cos(a) * oval, rr * math.sin(a), r * math.sin(b) * achata))
    for i in range(n1):
        j = (i + 1) % n1
        for k in range(n2):
            q = (k + 1) % n2
            fs.append((i * n2 + k, j * n2 + k, j * n2 + q, i * n2 + q))
    adicionar(bm, vs, fs, cor, m, var=0.06)


def bola(bm, c, r, cor, m=None, lados=8, achata=1.0, var=0.05):
    pr = [(r * math.sin(i / 5 * math.pi), -r * achata * math.cos(i / 5 * math.pi)) for i in range(6)]
    torno(bm, pr, lados, cor, (m if m is not None else Matrix()) @ T(c), var=var)


def cubo(bm, c, tam, cor, m=None, giro=0.0, var=0.05):
    """Caixa simples (12 triângulos) para miudezas."""
    mm = (m if m is not None else Matrix()) @ T(c) @ R(giro, "Z") @ E(*tam)
    vs = [(x / 2, y / 2, z / 2) for z in (-1, 1) for x, y in QUAD]
    adicionar(bm, vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], cor, mm, var=var)


# ------------------------------------------------------------------ corda, corrente, tecido

CORDA = (0.70, 0.58, 0.38)
FERRO = (0.24, 0.24, 0.26)
FERRUGEM = (0.46, 0.27, 0.17)
MAD = (0.36, 0.25, 0.17)
MAD_CL = (0.58, 0.42, 0.26)
MAD_ESC = (0.24, 0.17, 0.12)


def corda(bm, a, b, queda=0.6, r=0.09, cor=CORDA, n=6, m=None, lados=4):
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / n) - Z * math.sin(i / n * math.pi) * queda for i in range(n + 1)]
    varrer(bm, pts, (r * 2, r * 2), lambda i, k, p: tom(cor, 1.08 if (i + k) % 2 else 0.86), perfil=redondo(lados), m=m, tampas=False, var=0.02)


def corda_pts(bm, pts, r=0.09, cor=CORDA, m=None, lados=4):
    varrer(bm, pts, (r * 2, r * 2), lambda i, k, p: tom(cor, 1.08 if (i + k) % 2 else 0.86), perfil=redondo(lados), m=m, tampas=False, var=0.02)


def amarra(bm, p, d, r, voltas=4, cor=CORDA, m=None, e=0.22):
    """Voltas de corda em torno de uma viga (centro p, direção d)."""
    pr = [(r, -voltas * e / 2)]
    for i in range(voltas):
        z = (i - voltas / 2) * e
        k = min(0.55, 0.3 + 0.12 / max(r, 0.1))
        pr += [(r + e * k, z + e * 0.3), (r + e * k, z + e * 0.7), (r + e * 0.08, z + e)]
    torno(bm, pr, 8 if r < 1 else 14, cor, (m if m is not None else Matrix()) @ T(p) @ eixo_z(d), var=0.1)


def rolo(bm, c, R_=1.0, voltas=3, cor=CORDA, m=None):
    """Corda enrolada no chão."""
    for i in range(voltas):
        aro(bm, R_ - (i % 2) * 0.1, 0.14, tom(cor, rng.uniform(0.9, 1.05)), (m if m is not None else Matrix()) @ T(Vector(c) + Z * (0.14 + i * 0.24)), n1=12)


def corrente(bm, pts, tam=0.5, cor=FERRUGEM, m=None):
    """Elos ovais ao longo dos pontos, um de pé e um deitado."""
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    n = max(2, int(total / (tam * 1.55)))
    acum, k = 0.0, 0
    segs = [(a, b, (b - a).length) for a, b in zip(pts, pts[1:])]
    for i in range(n):
        s = (i + 0.5) / n * total
        while k < len(segs) - 1 and acum + segs[k][2] < s:
            acum += segs[k][2]
            k += 1
        a, b, l = segs[k]
        p = a.lerp(b, (s - acum) / l)
        base = (b - a).to_track_quat("X", "Z").to_matrix().to_4x4()
        aro(bm, tam * 0.62, tam * 0.17, cor, (m if m is not None else Matrix()) @ T(p) @ base @ R(90 * (i % 2), "X"), n1=8, oval=1.6)


def superficie(bm, f, nu, nv, cor, esp=0.08, furo=None, m=None, var=0.05):
    """Folha com espessura: f(u, v) -> ponto. furo(i, j) True = célula rasgada. cor: tupla ou função(u, v)."""
    P = [[Vector(f(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    N = [[None] * (nv + 1) for _ in range(nu + 1)]
    for i in range(nu + 1):
        for j in range(nv + 1):
            du = P[min(i + 1, nu)][j] - P[max(i - 1, 0)][j]
            dv = P[i][min(j + 1, nv)] - P[i][max(j - 1, 0)]
            n = du.cross(dv)
            N[i][j] = n.normalized() if n.length > 1e-6 else Z
    if furo:  # a borda do rasgo sai do alinhamento da grade (pano rasga torto)
        falta = [[not (0 <= i < nu and 0 <= j < nv) or bool(furo(i, j)) for j in range(-1, nv + 1)] for i in range(-1, nu + 1)]
        novo = {}
        for i in range(nu + 1):
            for j in range(nv + 1):
                viz = [(a, b) for a in (i - 1, i) for b in (j - 1, j) if 0 <= a < nu and 0 <= b < nv]
                fora_ = sum(1 for a, b in viz if falta[a + 1][b + 1])
                if 0 < fora_ < len(viz) and j > 0:
                    du = (P[min(i + 1, nu)][j] - P[max(i - 1, 0)][j]) / 2
                    dv = (P[i][min(j + 1, nv)] - P[i][max(j - 1, 0)]) / 2
                    novo[i, j] = P[i][j] + du * rng.uniform(-0.42, 0.42) + dv * rng.uniform(-0.42, 0.42)
        for (i, j), q in novo.items():
            P[i][j] = q
    w = nv + 1
    base = (nu + 1) * w
    vs = [P[i][j] + N[i][j] * esp / 2 for i in range(nu + 1) for j in range(nv + 1)]
    vs += [P[i][j] - N[i][j] * esp / 2 for i in range(nu + 1) for j in range(nv + 1)]
    ok = {(i, j) for i in range(nu) for j in range(nv) if not (furo and furo(i, j))}
    fs, cs = [], []
    for i, j in ok:
        a = i * w + j
        c = cor((i + 0.5) / nu, (j + 0.5) / nv) if callable(cor) else cor
        c = tom(c, 1 + rng.uniform(-var, var))
        fs += [(a, a + w, a + w + 1, a + 1), (base + a, base + a + 1, base + a + w + 1, base + a + w)]
        cs += [c, tom(c, 0.92)]
        for viz, e in (((i - 1, j), (a, a + 1)), ((i + 1, j), (a + w + 1, a + w)), ((i, j - 1), (a + w, a)), ((i, j + 1), (a + 1, a + w + 1))):
            if viz not in ok:
                fs.append((e[0], e[1], base + e[1], base + e[0]))
                cs.append(tom(c, 0.85))
    adicionar(bm, vs, fs, cs, m, fora=False)


def rasgado(nu, nv, buracos=3, barra_=0.5):
    """Padrão de rasgo para `superficie`: barra de baixo (v=1) comida e alguns buracos."""
    fundo = [nv - int(abs(rng.gauss(0, nv * barra_ * 0.5))) for _ in range(nu)]
    furos = set()
    for _ in range(buracos):
        i, j = rng.randrange(nu), rng.randrange(1, max(2, nv - 1))
        furos |= {(i, j)} | ({(i, j + 1)} if rng.random() < 0.6 else {(i + 1, j)})
    return lambda i, j: j >= max(1, fundo[i]) or (i, j) in furos


# ------------------------------------------------------------------ rocha, terreno, plantas

ALGA = (0.24, 0.36, 0.20)
CRACA = (0.84, 0.82, 0.76)


def rochedo(bm, c, tam, cor, sub=2, m=None, mare=None, musgo=None, planos=9, achata_base=True, estratos=0.0):
    """Rocha facetada: esfera deformada por ruído e cortada por planos. mare = altura (mundo) da linha d'água."""
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1.0)
    s = Vector((rng.uniform(0, 99), rng.uniform(0, 99), rng.uniform(0, 99)))
    cortes = []
    for _ in range(planos):
        n = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.2, 0.8))).normalized()
        cortes.append((n, rng.uniform(0.62, 0.9)))
    gi = R(rng.uniform(0, 360), "Z")
    vs = []
    for v in b.verts:
        p = v.co * (1 + 0.42 * noise.noise(v.co * 1.2 + s) + 0.20 * noise.noise(v.co * 3.1 + s))
        for n, d in cortes:
            q = p.dot(n) - d
            if q > 0:
                p = p - n * q * 0.8
        if estratos:
            k = math.sin(p.z * estratos + s.x)
            p = Vector((p.x * (1 + 0.07 * (1 if k > 0 else -1)), p.y * (1 + 0.07 * (1 if k > 0 else -1)), p.z))
        p = gi.to_3x3() @ p
        vs.append(Vector((p.x * tam[0], p.y * tam[1], p.z * tam[2])))
    fs = [tuple(v.index for v in f.verts) for f in b.faces]
    b.free()

    def cor_f(i, p, n):
        k = 1 + 0.14 * noise.noise(p * 0.22 + s) + rng.uniform(-0.05, 0.05)
        cc = tom(cor, k)
        if musgo and n.z > 0.62 and noise.noise(p * 0.3) > -0.15:
            cc = mix(cc, musgo, rng.uniform(0.35, 0.8))
        if mare is not None:
            f = p.z - mare
            if f < -0.2:
                cc = mix(tom(cor, 0.5), ALGA, 0.35)
            elif f < 0.7:
                cc = mix(ALGA, tom(cor, 0.6), rng.uniform(0.1, 0.7))
            elif f < 1.7 and rng.random() < 0.6:
                cc = mix(cc, CRACA, rng.uniform(0.12, 0.42))
        return cc
    adicionar(bm, vs, fs, cor_f, (m if m is not None else Matrix()) @ T(c), topo=0.25)


def terreno(bm, h, cor, x0, x1, y0, y1, nx, ny, fora_=None):
    """Malha de chão: h(x, y) -> altura; cor(x, y, z, inclinacao) -> cor (por vértice, para a aquarela misturar)."""
    camada = bm.loops.layers.color["Col"]
    V, C = {}, {}
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            if 0 < i < nx and 0 < j < ny:
                x += rng.uniform(-0.25, 0.25) * (x1 - x0) / nx
                y += rng.uniform(-0.25, 0.25) * (y1 - y0) / ny
            if fora_ and fora_(x, y):
                continue
            z = h(x, y)
            e = 0.6
            inc = math.hypot(h(x + e, y) - z, h(x, y + e) - z) / e
            V[i, j] = bm.verts.new((x, y, z))
            C[i, j] = cor(x, y, z, inc)
    for j in range(ny):
        for i in range(nx):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if not all(k in V for k in q):
                continue
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if (i + j) % 2 else ((q[0], q[1], q[3]), (q[1], q[2], q[3])):
                f = bm.faces.new([V[k] for k in tri])
                k_ = rng.uniform(0.97, 1.03)
                for lp, k in zip(f.loops, tri):
                    lp[camada] = (*tom(C[k], k_), 1)


def capim(bm, c, alt=2.0, n=9, cor=(0.55, 0.58, 0.30), m=None, abre=0.7):
    c = Vector(c)
    for _ in range(n):
        a = rng.uniform(0, math.tau)
        d = Vector((math.cos(a), math.sin(a), 0))
        l = Vector((-d.y, d.x, 0)) * 0.09
        b = c + d * rng.uniform(0, 0.4)
        h = alt * rng.uniform(0.6, 1.1)
        mei = b + d * abre * h * 0.25 + Z * h * 0.6
        pt = b + d * abre * h * 0.8 + Z * h
        adicionar(bm, [b - l, b + l, b + d * 0.12, mei - l * 0.8, mei + l * 0.8, mei + d * 0.08, pt],
                  [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 6), (4, 5, 6), (5, 3, 6)], tom(cor, rng.uniform(0.8, 1.15)), m)


def alga(bm, p, d, comp=2.5, larg=0.45, cor=ALGA, m=None, cai=1.0):
    """Tira de alga pendurada (ou jogada na areia, com cai=0)."""
    p, d = Vector(p), Vector(d).normalized()
    l = Vector((-d.y, d.x, 0))
    l = l.normalized() if l.length > 0.1 else Vector((1, 0, 0))
    fase = rng.uniform(0, 6)

    def f(u, v):
        return p + (d * (1 - cai) + Vector((0, 0, -cai))) * comp * v + d * 0.15 * math.sin(v * 7 + fase) + l * ((u - 0.5) * larg * (1 - v * 0.6) + 0.2 * math.sin(v * 5 + fase))
    superficie(bm, f, 1, 4, tom(cor, rng.uniform(0.8, 1.2)), esp=0.06, m=m)


def cracas(bm, p, n, qtd=5, esp=0.8, m=None):
    p, n = Vector(p), Vector(n).normalized()
    b = eixo_z(n)
    for _ in range(qtd):
        r = rng.uniform(0.14, 0.32)
        q = p + (b.to_3x3() @ Vector((rng.uniform(-esp, esp), rng.uniform(-esp, esp), -0.05)))
        torno(bm, [(r, 0), (r * 0.55, r * 1.1), (r * 0.3, r * 0.7)], 5, CRACA, (m if m is not None else Matrix()) @ T(q) @ b, var=0.1)


def palmeira(bm, c, alt=22.0, inclina=5.0, giro=0.0, folhas=9, cor=(0.34, 0.50, 0.24)):
    c = Vector(c)
    d = Vector((math.cos(giro), math.sin(giro), 0))
    n = 12
    pts = [c + d * inclina * (i / n) ** 1.7 + Z * alt * i / n for i in range(n + 1)]
    varrer(bm, pts, [((1.9 if i == 0 else 1.25 - 0.5 * i / n + 0.14 * (i % 2)),) * 2 for i in range(n + 1)],
           lambda i, k, p: tom((0.56, 0.46, 0.34), 0.88 if i % 2 else 1.04), perfil=redondo(7), up=Vector((d.y, -d.x, 0.01)))
    topo = pts[-1]
    for k in range(folhas):
        a = k / folhas * math.tau + rng.uniform(-0.25, 0.25)
        fd = Vector((math.cos(a), math.sin(a), 0))
        fl = Vector((-fd.y, fd.x, 0))
        comp = alt * rng.uniform(0.36, 0.48)
        sobe = rng.uniform(0.15, 0.5)
        ns = 7
        for s in (-1, 1):
            def f(u, v, s=s):
                esp_ = topo + fd * comp * v * (1 - 0.18 * v) + Z * comp * (sobe * math.sin(v * 2.2) - 0.75 * v * v)
                w = comp * 0.17 * math.sin(min(1, v * 1.15 + 0.12) * math.pi) ** 0.7 * (1 if int(round(v * ns)) % 2 else 0.62)
                return esp_ + (fl * s * w + Z * -0.45 * w) * u
            superficie(bm, f, 1, ns, lambda u, v: tom(cor, 0.85 + 0.35 * v), esp=0.07, var=0.08)
    for k in range(4):
        a = k / 4 * math.tau
        bola(bm, topo + Vector((math.cos(a) * 0.7, math.sin(a) * 0.7, -0.6)), 0.5, (0.42, 0.30, 0.18), lados=6)


# ------------------------------------------------------------------ letreiro e bichos

def letreiro(bm, texto, alt, cor, m, esp=0.06):
    """Texto legível (fonte do Blender) em malha, centrado na origem de `m` (plano XY)."""
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = texto
    cu.size = alt * 1.4
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.resolution_u = 2
    cu.extrude = esp / 2
    ob = bpy.data.objects.new("txt", cu)
    me = bpy.data.meshes.new_from_object(ob)
    vs = [v.co.copy() + Vector((0, 0, esp / 2)) for v in me.vertices]
    fs = [tuple(p.vertices) for p in me.polygons]
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    bpy.data.meshes.remove(me)
    adicionar(bm, vs, fs, cor, m, fora=False, topo=0.0)


def gaivota(bm, c, giro=0.0, voando=False):
    m = T(c) @ R(giro, "Z")
    B, A = (0.95, 0.94, 0.90), (0.62, 0.66, 0.70)
    varrer(bm, [(0.75, 0, 0.72), (0.5, 0, 0.8), (0, 0, 0.62), (-0.6, 0, 0.55), (-1.0, 0, 0.52)], [(0.1, 0.1), (0.42, 0.45), (0.62, 0.6), (0.4, 0.34), (0.3, 0.06)],
           lambda i, k, p: B if i < 3 else A, perfil=redondo(6), m=m)
    varrer(bm, [(0.62, 0, 0.78), (0.72, 0, 1.12)], [(0.34, 0.34), (0.36, 0.36)], B, perfil=redondo(6), up=Vector((1, 0, 0)), m=m)
    torno(bm, [(0.1, 0), (0.0, 0.42)], 4, (0.90, 0.62, 0.20), m @ T((0.86, 0, 1.1)) @ R(98, "Y"))
    for s in (-1, 1):
        if voando:
            superficie(bm, lambda u, v, s=s: Vector((0.35 - u * 0.75 - v * 0.35, s * (0.25 + v * 2.1), 0.75 + math.sin(v * 2.4) * 0.55)), 1, 3,
                       lambda u, v: B if v < 0.7 else (0.25, 0.25, 0.27), esp=0.06, m=m)
        else:
            varrer(bm, [(0.35, s * 0.3, 0.68), (-0.95, s * 0.16, 0.62)], [(0.12, 0.42), (0.06, 0.12)], A, m=m, perfil=QUAD)
            barra(bm, (0.05, s * 0.13, 0.35), (0.05, s * 0.13, 0), 0.06, 0.06, (0.90, 0.62, 0.20), m=m, perfil=QUAD, up=Vector((1, 0, 0)))


def caranguejo(bm, c, giro=0.0, esc=1.0, cor=(0.82, 0.34, 0.20)):
    m = T(c) @ R(giro, "Z") @ E(esc)
    bola(bm, (0, 0, 0.42), 0.55, cor, m @ E(0.85, 1.15, 1) @ T((0, 0, 0.0)), lados=8, achata=0.5)
    for s in (-1, 1):
        for k in range(3):
            x = -0.3 + k * 0.28
            corda_pts(bm, [Vector((x, s * 0.5, 0.42)), Vector((x * 1.3, s * 0.95, 0.6)), Vector((x * 1.6, s * 1.2, 0.0))], 0.05, tom(cor, 0.9), m)
        corda_pts(bm, [Vector((0.35, s * 0.45, 0.42)), Vector((0.8, s * 0.7, 0.55)), Vector((1.0, s * 0.45, 0.6))], 0.08, cor, m)
        varrer(bm, [(0.95, s * 0.5, 0.6), (1.25, s * 0.42, 0.62), (1.55, s * 0.2, 0.6)], [(0.14, 0.14), (0.36, 0.3), (0.06, 0.06)], tom(cor, 1.1), m=m, perfil=redondo(5))
        bola(bm, (0.42, s * 0.18, 0.78), 0.07, (0.1, 0.1, 0.1), m, lados=4)


def estrela(bm, c, r=0.6, cor=(0.86, 0.46, 0.26), giro=0.0):
    pts = [(0, 0, 0.18)]
    for k in range(10):
        a = k / 10 * math.tau + giro
        rr = r if k % 2 == 0 else r * 0.38
        pts.append((math.cos(a) * rr, math.sin(a) * rr, 0.02))
    adicionar(bm, pts, [(0, 1 + k, 1 + (k + 1) % 10) for k in range(10)], cor, T(c), var=0.1)


def concha(bm, c, r=0.35, giro=0.0, cor=(0.94, 0.86, 0.76)):
    torno(bm, [(0.02, 0.5), (0.3, 0.3), (0.45, 0.1), (0.3, -0.1)], 6, lambda i, k, p: tom(cor, 1.05 if k % 2 else 0.85), T(c) @ R(giro, "Z") @ R(80, "X") @ E(r * 2), estrela=0.12)


def peixe(bm, m, tam=1.0, cor=(0.60, 0.66, 0.72), barriga=(0.90, 0.90, 0.86)):
    """Peixe com corpo, cauda, nadadeiras e olho (cabeça em +X)."""
    mm = m @ E(tam)
    varrer(bm, [(1.0, 0, 0), (0.75, 0, 0.02), (0.3, 0, 0.03), (-0.3, 0, 0), (-0.75, 0, 0), (-0.95, 0, 0)],
           [(0.06, 0.1), (0.24, 0.42), (0.32, 0.62), (0.24, 0.46), (0.1, 0.16), (0.05, 0.14)],
           lambda i, k, p: cor if k in (0, 1, 2) else (barriga if k in (4,) else mix(cor, barriga, 0.5)), perfil=redondo(6, 0.52), m=mm)
    adicionar(bm, [(-0.9, 0.03, 0), (-0.9, -0.03, 0), (-1.45, 0, 0.45), (-1.25, 0, 0), (-1.45, 0, -0.42)],
              [(0, 2, 3), (1, 3, 2), (0, 3, 4), (1, 4, 3), (0, 1, 2), (1, 0, 4)], tom(cor, 0.8), mm, fora=False)
    adicionar(bm, [(0.35, 0.04, 0.28), (0.35, -0.04, 0.28), (-0.35, 0, 0.2), (-0.15, 0, 0.55)], [(0, 2, 3), (1, 3, 2), (0, 3, 1)], tom(cor, 0.75), mm, fora=False)
    for s in (-1, 1):
        bola(bm, (0.72, s * 0.11, 0.06), 0.05, (0.08, 0.08, 0.08), mm, lados=4)


# ------------------------------------------------------------------ móveis de bordo

def barril(bm, m, cor=MAD_CL, esc=1.0, cheio=None, aros=FERRO):
    """Barril de aduelas com 4 aros; cheio = cor do conteúdo (sem tampa)."""
    mm = m @ E(esc)
    pr = [(1.15, 0), (1.42, 0.9), (1.5, 1.8), (1.42, 2.7), (1.15, 3.6)]
    ton = [rng.uniform(0.85, 1.1) for _ in range(12)]
    torno(bm, pr, 12, lambda i, k, p: tom(cor, ton[k]), mm, var=0.02)
    for z, r in ((0.25, 1.24), (1.05, 1.46), (2.55, 1.46), (3.35, 1.24)):
        torno(bm, [(r, -0.12), (r + 0.07, -0.12), (r + 0.07, 0.12), (r, 0.12)], 12, aros, mm @ T((0, 0, z)))
    torno(bm, [(1.02, 3.6), (1.18, 3.6), (1.18, 3.75), (1.02, 3.75)], 12, tom(cor, 0.9), mm)
    if cheio:
        torno(bm, [(1.0, 3.61), (1.0, 3.66)], 10, cheio, mm)


def caixote(bm, m, t=2.6, cor=MAD_CL, texto=None, faixa=None, cor_txt=(0.16, 0.12, 0.10), aberto=False):
    """Caixote de ripas com moldura, travessa em diagonal e letreiro."""
    h = t / 2
    cubo(bm, (0, 0, 0), (t * 0.93, t * 0.93, t * (0.80 if aberto else 0.93)), tom(cor, 0.9), m)
    q = t * 0.13
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            a = h - q / 2  # só a ripa em X vai até o canto: duas no mesmo lugar deixam mancha preta
            for e0, e1, up in (((-h, s1 * a, s2 * a), (h, s1 * a, s2 * a), Z), ((s1 * a, q - h, s2 * a), (s1 * a, h - q, s2 * a), Z), ((s1 * a, s2 * a, q - h), (s1 * a, s2 * a, h - q), Vector((1, 0, 0)))):
                barra(bm, e0, e1, q, q, tom(cor, rng.uniform(0.8, 1.0)), up=up, m=m, perfil=QUAD)
    for s in (-1, 1):
        for k in (-1, 0, 1):  # fendas entre as ripas
            cubo(bm, (s * h * 0.935, 0, k * t * 0.23), (0.04, t * 0.74, 0.05), tom(cor, 0.4), m)
            cubo(bm, (0, s * h * 0.935, k * t * 0.23), (t * 0.74, 0.04, 0.05), tom(cor, 0.4), m)
        if not texto:
            barra(bm, (s * h * 0.95, -h * 0.75, -h * 0.75), (s * h * 0.95, h * 0.75, h * 0.75), q * 0.9, 0.1, tom(cor, 0.85), up=Vector((s, 0, 0)), m=m, perfil=QUAD)
    if faixa:
        for s in (-1, 1):
            cubo(bm, (0, s * h * 0.97, 0), (t * 0.74, 0.06, t * 0.3), faixa, m)
            cubo(bm, (s * h * 0.97, 0, 0), (0.06, t * 0.74, t * 0.3), faixa, m)
    if texto:
        alt = t * min(0.24, 0.8 / len(texto))  # palavra comprida encolhe para caber na tampa
        for s in (-1, 1):
            letreiro(bm, texto, alt, cor_txt, m @ parede((0, s * h * 1.0, 0), (0, s, 0)), esp=0.05)
            letreiro(bm, texto, alt, cor_txt, m @ parede((s * h * 1.0, 0, 0), (s, 0, 0)), esp=0.05)


OURO = (0.92, 0.72, 0.24)


def bau(bm, m, aberto=65.0, cor=MAD, cheio=True, esc=1.0):
    """Baú de tábuas com cantoneiras, fechadura e tampa abaulada."""
    mm = m @ E(esc)
    L, W, H = 3.6, 2.2, 1.6
    for k in range(3):
        z = H * (k + 0.5) / 3
        for s in (-1, 1):
            tabua(bm, (-L / 2, s * (W / 2 - 0.1), z), (L / 2, s * (W / 2 - 0.1), z), H / 3 - 0.03, 0.2, tom(cor, rng.uniform(0.9, 1.1)), up=Vector((0, s, 0)), m=mm, tiras=2)
            tabua(bm, (s * (L / 2 - 0.1), -W / 2 + 0.2, z), (s * (L / 2 - 0.1), W / 2 - 0.2, z), H / 3 - 0.03, 0.2, tom(cor, rng.uniform(0.9, 1.1)), up=Vector((s, 0, 0)), m=mm, tiras=2)
    cubo(bm, (0, 0, 0.12), (L - 0.3, W - 0.3, 0.2), tom(cor, 0.7), mm)
    for x in (-L / 2 + 0.25, 0.0, L / 2 - 0.25):
        for s in (-1, 1):
            cubo(bm, (x, s * (W / 2 + 0.03), H / 2), (0.34, 0.1, H), (0.62, 0.48, 0.22), mm)
            for z in (0.3, H - 0.3):
                prego(bm, (x, s * (W / 2 + 0.08), z), (0, s, 0), 0.09, m=mm)
    tp = mm @ T((0, W / 2, H)) @ R(-aberto, "X") @ T((0, -W / 2, 0))
    ns = 6
    for k in range(ns):
        a0, a1 = k / ns * math.pi, (k + 1) / ns * math.pi
        p = [Vector((0, math.cos(a) * W / 2, math.sin(a) * W * 0.38)) for a in (a0, a1)]
        c = (p[0] + p[1]) / 2
        tabua(bm, c - Vector((L / 2, 0, 0)), c + Vector((L / 2, 0, 0)), (p[1] - p[0]).length, 0.16, tom(cor, rng.uniform(0.9, 1.1)), up=Vector((0, c.y, c.z + 0.1)), m=tp, tiras=2)
        for x in (-L / 2 + 0.25, 0.0, L / 2 - 0.25):
            tabua(bm, c * 1.08 - Vector((0.17 - x, 0, 0)), c * 1.08 + Vector((0.17 + x, 0, 0)), (p[1] - p[0]).length * 1.06, 0.1, (0.62, 0.48, 0.22), up=Vector((0, c.y, c.z + 0.1)), m=tp, tiras=1)
    for s in (-1, 1):
        vs = [(s * (L / 2 - 0.12), math.cos(i / ns * math.pi) * W / 2, math.sin(i / ns * math.pi) * W * 0.38) for i in range(ns + 1)]
        vs += [(x + s * 0.12, y, z) for x, y, z in vs]
        n = ns + 1
        adicionar(bm, vs, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, i + 1, n + i + 1, n + i) for i in range(ns)], tom(cor, 0.9), tp)
    cubo(bm, (0, -W / 2 - 0.1, H - 0.3), (0.7, 0.16, 0.7), (0.72, 0.56, 0.24), mm)
    cubo(bm, (0, -W / 2 - 0.2, H - 0.36), (0.12, 0.08, 0.26), (0.1, 0.09, 0.08), mm)
    if cheio:
        superficie(bm, lambda u, v: Vector(((u - 0.5) * (L - 0.5), (v - 0.5) * (W - 0.5), H * 0.62 + 0.45 * math.sin(u * 3.14) * math.sin(v * 3.14) + 0.1 * noise.noise(Vector((u * 9, v * 9, 0))))), 7, 5,
                   lambda u, v: tom(OURO, rng.uniform(0.75, 1.1)), esp=0.05, m=mm)
        for _ in range(9):
            p = Vector((rng.uniform(-1.3, 1.3), rng.uniform(-0.7, 0.7), H * 0.62 + 0.42))
            torno(bm, [(0.2, 0), (0.2, 0.06)], 7, OURO, mm @ T(p) @ R(rng.uniform(-40, 40), "X") @ R(rng.uniform(-40, 40), "Y"))


def lampiao(bm, brilho, c, m=None, luzes=None, acesa=True, esc=1.0, gancho=True):
    """Lampião de navio sextavado: base, barras, vidro, chapéu e argola."""
    mm = (m if m is not None else Matrix()) @ T(c) @ E(esc)
    torno(bm, [(0.62, 0), (0.66, 0.12), (0.5, 0.24)], 6, FERRO, mm)
    torno(bm, [(0.66, 1.3), (0.74, 1.38), (0.42, 1.75), (0.2, 1.85), (0.22, 2.0), (0.02, 2.12)], 6, FERRO, mm)
    for k in range(6):
        a = k / 6 * math.tau
        barra(bm, (math.cos(a) * 0.54, math.sin(a) * 0.54, 0.2), (math.cos(a) * 0.54, math.sin(a) * 0.54, 1.32), 0.09, 0.09, FERRO, up=Vector((1, 0, 0)), m=mm, perfil=QUAD)
    torno(brilho if acesa else bm, [(0.44, 0.24), (0.48, 0.75), (0.44, 1.3)], 6, (1.0, 0.80, 0.42) if acesa else (0.40, 0.46, 0.48), mm, var=0)
    if gancho:
        aro(bm, 0.2, 0.05, FERRO, mm @ T((0, 0, 2.28)) @ R(90, "X"), n1=8)
    if luzes is not None and acesa:
        luzes.append(mm @ Vector((0, 0, -0.7)))


def polia(bm, p, m=None, esc=1.0, giro=0.0):
    """Moitão de madeira com roldana."""
    mm = (m if m is not None else Matrix()) @ T(p) @ R(giro, "Z") @ E(esc)
    for s in (-1, 1):
        torno(bm, [(0.42, -0.1), (0.5, 0), (0.42, 0.1)], 8, MAD_CL, mm @ T((0, s * 0.2, 0)) @ R(90, "X") @ E(0.8, 1.1, 1))
    torno(bm, [(0.34, -0.12), (0.34, 0.12)], 8, FERRO, mm @ R(90, "X"))


def canhao(bm, m, estourado=False, sola=True):
    """Canhão naval na carreta em degraus, 4 rodas com aro, munhões, reforços, alças e boca torneada (+X)."""
    MA, FE = (0.42, 0.26, 0.17), (0.25, 0.26, 0.28)
    if sola:
        for s in (-1, 1):  # falcas em degraus
            for x0, x1, z1 in ((-2.6, 2.2, 1.5), (-1.7, 2.2, 2.1), (-0.8, 2.2, 2.7)):
                z0 = 0.8 if z1 < 1.6 else z1 - 0.62
                barra(bm, (x0, s * 1.05, (z0 + z1) / 2), (x1, s * 1.05, (z0 + z1) / 2), 0.5, z1 - z0, tom(MA, rng.uniform(0.92, 1.06)), m=m)
            for x in (-1.9, 0.0, 1.6):
                prego(bm, (x, s * 1.31, 1.15), (0, s, 0), 0.16, m=m)
            aro(bm, 0.24, 0.07, FE, m @ T((-1.4, s * 1.4, 1.5)) @ R(90, "X"), n1=8)
        for x in (-1.7, 1.5):
            cilindro(bm, (x, -1.7, 0.75), (x, 1.7, 0.75), 0.22, 0.22, MAD_ESC, 6, m)
            for s in (-1, 1):
                w = m @ T((x, s * 1.62, 0.75)) @ R(90, "X")
                torno(bm, [(0.72, -0.24), (0.78, -0.2), (0.78, 0.2), (0.72, 0.24)], 12, [MA, FE, MA], w)
                torno(bm, [(0.2, -0.32), (0.2, 0.32)], 6, FE, w)
        barra(bm, (-2.5, 0, 1.0), (2.1, 0, 1.0), 1.7, 0.3, tom(MA, 0.8), m=m)
        varrer(bm, [(-2.2, 0, 1.35), (-1.2, 0, 1.55)], [(1.2, 0.3), (1.0, 0.8)], MAD_CL, m=m)  # cunha de pontaria
    cano = m @ T((0.3, 0, 2.75)) @ R(90, "Y") @ T((0, 0, -2.4))
    perfil = [(0.02, -1.15), (0.26, -1.05), (0.34, -0.85), (0.22, -0.62), (0.3, -0.5), (0.98, -0.3), (1.05, 0), (0.95, 0.1), (0.92, 1.5), (1.02, 1.55), (1.02, 1.8), (0.86, 1.86)]
    if not estourado:
        perfil += [(0.8, 3.3), (0.9, 3.35), (0.9, 3.58), (0.74, 3.65), (0.62, 6.0), (0.72, 6.1), (0.66, 6.25), (0.86, 6.75), (0.86, 6.95), (0.5, 6.98), (0.42, 6.6)]
        torno(bm, perfil, 12, lambda i, k, p: tom(FE, 1.15 if i in (6, 9, 13, 18) else 1.0), cano)
        torno(bm, [(0.42, 6.6), (0.001, 6.55)], 12, (0.05, 0.05, 0.05), cano)
        for s in (-1, 1):  # alças ("golfinhos")
            aro(bm, 0.32, 0.09, FE, cano @ T((-0.86, s * 0.32, 2.7)) @ R(90, "X"), n1=8)
    else:
        perfil += [(0.82, 2.6)]
        torno(bm, perfil, 12, FE, cano)
        torno(bm, [(0.6, 2.62), (0.001, 1.6)], 12, (0.05, 0.05, 0.05), cano)
        for k in range(7):  # pétalas de ferro rasgado
            a = k / 7 * math.tau + 0.2
            d = Vector((math.cos(a), math.sin(a), 0))
            comp = rng.uniform(1.4, 3.0)
            ab = rng.uniform(0.5, 1.1)
            pts = [d * 0.72 + Z * 2.5, d * (0.8 + ab * 0.35) + Z * (2.5 + comp * 0.45), d * (0.8 + ab * 1.3) + Z * (2.5 + comp * 0.8), d * (0.8 + ab * 2.2) + Z * (2.5 + comp * 0.75)]
            varrer(bm, pts, [(0.72, 0.24), (0.66, 0.2), (0.44, 0.15), (0.06, 0.05)], lambda i, k, p: mix(FE, (0.10, 0.08, 0.07), 0.6 - i * 0.2), up=[d] * 4, m=cano, jit=0.04)
    for s in (-1, 1):
        cilindro(bm, (0, s * 0.8, 2.6), (0, s * 1.4, 2.6), 0.28, 0.28, FE, 8, cano)
    torno(bm, [(0.1, 0), (0.1, 0.12)], 6, (0.05, 0.05, 0.05), cano @ T((-1.0, 0, 0.6)) @ R(-90, "Y"))


def bala(bm, c, r=0.42):
    bola(bm, c, r, (0.22, 0.22, 0.25), lados=7)


def balas(bm, c, n=4):
    """Pirâmide de balas numa moldura de madeira."""
    c = Vector(c)
    r = 0.42
    w = n * r + 0.15
    for s in (-1, 1):
        barra(bm, c + Vector((-w, s * w, 0.15)), c + Vector((w, s * w, 0.15)), 0.22, 0.3, MAD, perfil=QUAD)
        barra(bm, c + Vector((s * w, -w, 0.15)), c + Vector((s * w, w, 0.15)), 0.22, 0.3, MAD, perfil=QUAD)
    for k in range(n):
        for i in range(n - k):
            for j in range(n - k):
                if 0 < i < n - k - 1 and 0 < j < n - k - 1:
                    continue  # miolo que não aparece
                bala(bm, c + Vector(((i - (n - k - 1) / 2) * 2 * r, (j - (n - k - 1) / 2) * 2 * r, r + k * r * 1.42)), r)


def ancora(bm, m, esc=1.0, cor=FERRUGEM):
    """Âncora de almirantado: haste, cepo de madeira com cintas, argola, braços curvos e patas (haste em +Z, cruz em 0)."""
    mm = m @ E(esc)
    varrer(bm, [(0, 0, 0), (0, 0, 5), (0, 0, 10)], [(1.3, 1.3), (1.0, 1.0), (0.8, 0.8)], cor, up=Vector((1, 0, 0)), m=mm)
    varrer(bm, [(-5.2, 0, 8.8), (-2, 0, 8.9), (0, 0, 9.0), (2, 0, 8.9), (5.2, 0, 8.8)], [(0.6, 0.6), (0.95, 0.95), (1.2, 1.2), (0.95, 0.95), (0.6, 0.6)], MAD, m=mm)
    for x in (-3.6, -1.2, 1.2, 3.6):
        s = 1.3 - abs(x) * 0.12
        barra(bm, (x - 0.15, 0, 8.93), (x + 0.15, 0, 8.93), s, s, FERRO, m=mm)
    aro(bm, 1.0, 0.18, cor, mm @ T((0, 0, 10.9)) @ R(90, "X"), n1=12, n2=5)
    for s in (-1, 1):
        pts = [Vector((0, s * 5.2 * math.sin(f * 1.25), 5.2 * (1 - math.cos(f * 1.25)) * 0.95)) for f in [i / 6 for i in range(7)]]
        varrer(bm, pts, [(1.2 - 0.09 * i, 1.4 - 0.12 * i) for i in range(7)], cor, up=Vector((1, 0, 0)), m=mm)
        p = pts[-1]
        adicionar(bm, [p + Vector((-1.3, s * -0.9, -1.0)), p + Vector((1.3, s * -0.9, -1.0)), p + Vector((0, s * 0.7, 1.6)), p + Vector((0, s * -0.4, -0.2)), p + Vector((0, s * -1.2, 0.1))],
                  [(0, 1, 2), (0, 4, 1), (1, 4, 2), (2, 4, 0)], cor, mm, var=0.1)


def fogueira(bm, brilho, c, luzes=None, r=1.5):
    c = Vector(c)
    for k in range(10):
        a = k / 10 * math.tau
        rochedo(bm, c + Vector((math.cos(a) * r, math.sin(a) * r, 0.15)), (0.55, 0.45, 0.42), (0.44, 0.42, 0.42), sub=1)
    torno(bm, [(r * 0.85, 0.04), (r * 0.5, 0.16), (0.01, 0.2)], 9, (0.16, 0.14, 0.13), T(c))
    for k in range(6):
        a = k / 6 * math.tau
        cilindro(bm, c + Vector((math.cos(a) * r * 0.8, math.sin(a) * r * 0.8, 0.2)), c + Vector((math.cos(a) * -0.15, math.sin(a) * -0.15, 1.1)), 0.17, 0.13,
                 lambda i, k_, p: (0.14, 0.11, 0.10), 6)
    for k in range(5):  # chamas
        a = k / 5 * math.tau
        h = rng.uniform(1.1, 2.0)
        d = Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, 0))
        varrer(brilho, [c + d + Z * 0.3, c + d * 1.3 + Z * (0.3 + h * 0.4), c + d * 0.4 + Z * (0.3 + h)], [(0.5, 0.5), (0.42, 0.42), (0.03, 0.03)],
               lambda i, k_, p: (1.0, 0.62, 0.22) if i else (1.0, 0.42, 0.14), perfil=redondo(5), up=Vector((1, 0, 0)), var=0)
    if luzes is not None:
        luzes.append(c + Vector((0, -0.2, 2.7)))
