"""Base do lote 3 (ruínas): alvenaria com vãos, arcos, colunas, hera, velas e a malha por seções das esculturas."""
from lote2_base import *  # noqa: F401,F403
from lote2_base import (AREIA, AREIA_MOLHADA, FULIGEM, MAD, MAD_CL, MAD_ESC, MAD_V, MUSGO, ROCHA)  # noqa: F401
import detalhes as dt

MARMORE = (0.80, 0.77, 0.69)
CALCARIO = (0.68, 0.64, 0.55)
LIMO = (0.34, 0.42, 0.26)
CERA = (0.93, 0.87, 0.70)
COBRE_V = (0.38, 0.56, 0.50)
FOLHA = (0.32, 0.46, 0.24)
CHAMA = (1.0, 0.74, 0.30)
X_, Y_ = Vector((1, 0, 0)), Vector((0, 1, 0))
QUINA = [(1, 0.82), (0.88, 1), (-0.88, 1), (-1, 0.82), (-1, -0.82), (-0.88, -1), (0.88, -1), (1, -0.82)]


def pedra_t(b, c, tam, giro=0.0, cor=CALCARIO, m=None, jit=0.07, var=0.13):
    """Pedra lavrada (28 triângulos) com quina quebrada. tam: comprimento, largura, altura."""
    mm = (m if m is not None else Matrix()) @ T(c) @ R(giro, "Z")
    varrer(b, [(-tam[0] / 2, 0, 0), (tam[0] / 2, 0, 0)], (tam[1], tam[2]), tom(cor, rng.uniform(1 - var, 1 + var * 0.45)), m=mm, jit=jit, perfil=QUINA)


def velho(cor, p, mare=None, musgo=0.35):
    """Cor de pedra antiga: mancha, musgo em cima e a faixa de alga e craca na linha d'água."""
    c = tom(cor, 1 + 0.10 * ruido(p.x * 0.16, p.y * 0.16, p.z * 0.16))
    if ruido(p.x * 0.09 + 7, p.y * 0.09, p.z * 0.12) > 0.22:
        c = mix(c, LIMO, musgo * rng.uniform(0.3, 1.0))
    if mare is not None:
        f = p.z - mare
        if f < -0.3:
            c = mix(tom(cor, 0.55), ALGA, 0.45)
        elif f < 1.4:
            c = mix(ALGA, tom(cor, 0.62), rng.uniform(0.15, 0.7))
        elif f < 3.0 and rng.random() < 0.5:
            c = mix(c, CRACA, rng.uniform(0.1, 0.4))
    return c


def muro(b, p0, p1, alt, esp=2.0, cor=CALCARIO, fiada=1.5, comp=(2.4, 3.8), vaos=(), topo=None, m=None, mare=None, musgo=0.35, z0=0.0, jit=0.06):
    """Parede de pedras em fiadas de p0 a p1. vaos: (centro, meia largura, z de baixo, z de cima, arco?).

    topo(s) devolve a altura da ruína em cada ponto; pedras acima dela não são postas.
    """
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    d.normalize()
    g = math.degrees(math.atan2(d.y, d.x))
    mm = m if m is not None else Matrix()
    nf = int(round((alt - z0) / fiada))
    for f in range(nf):
        z = z0 + fiada * (f + 0.5)
        livres = [(0.0, L)]
        for c, w, a, h, arco in vaos:
            if a - 0.05 <= z <= h:
                q = w
            elif arco == "ogiva" and h < z < h + w * 1.41:
                q = max(0.0, math.sqrt(max(0.0, 2.25 * w * w - (z - h) ** 2)) - 0.5 * w)
            elif arco and h < z < h + w:
                q = math.sqrt(max(0.0, w * w - (z - h) ** 2))
            else:
                continue
            novo = []
            for s0, s1 in livres:
                if c + q <= s0 or c - q >= s1:
                    novo.append((s0, s1))
                    continue
                if c - q - s0 > 0.35:
                    novo.append((s0, c - q))
                if s1 - c - q > 0.35:
                    novo.append((c + q, s1))
            livres = novo
        for s0, s1 in livres:
            s = s0
            primeira = f % 2
            miolo = []  # massa escura atrás das juntas, para a pedra não deixar passar luz
            while s < s1 - 0.05:
                w = rng.uniform(*comp) * (0.55 if primeira else 1)
                primeira = 0
                if s1 - s - w < comp[0] * 0.45:
                    w = s1 - s
                sc = s + w / 2
                s += w
                if topo and z + fiada * 0.3 > topo(sc):
                    continue
                c = p0 + d * sc + Z * z
                pw = mm @ c
                pedra_t(b, c, (w - 0.07, esp * rng.uniform(0.96, 1.03), fiada - 0.06), g, velho(cor, pw, mare, musgo), m, jit=jit)
                if miolo and abs(miolo[-1][1] - (sc - w / 2)) < 0.02:
                    miolo[-1][1] = sc + w / 2
                else:
                    miolo.append([sc - w / 2, sc + w / 2])
            for a0, a1 in miolo:
                cubo(b, p0 + d * ((a0 + a1) / 2) + Z * z, (a1 - a0 - 0.3, esp * 0.72, fiada + 0.1), tom(cor, 0.5), m, giro=g)


def aduelas(b, m, r0, r1, esp, n=9, a0=0.0, a1=180.0, cor=CALCARIO, chave=1.12, falta=(), mare=None, sobe=1.0):
    """Arco de pedras em cunha no plano XZ de `m` (Y = espessura), com a pedra-chave mais alta."""
    for k in range(n):
        if k in falta:
            continue
        g0, g1 = (math.radians(a0 + (a1 - a0) * (k + q) / n) for q in (0.012, 0.988))
        re = r1 * (chave if n % 2 and k == n // 2 else 1.0) + rng.uniform(-0.06, 0.06)
        e = esp / 2 * (1.06 if n % 2 and k == n // 2 else rng.uniform(0.96, 1.02))
        vs = [(r * math.cos(a), y, r * sobe * math.sin(a)) for y in (-e, e) for r, a in ((r0, g0), (re, g0), (re, g1), (r0, g1))]
        pw = (m if m is not None else Matrix()) @ (sum((Vector(v) for v in vs), Vector()) / 8)
        adicionar(b, vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], velho(cor, pw, mare), m, var=0.08)


def ogiva(b, m, w, larg, esp, n=5, cor=CALCARIO, falta=(), mare=None):
    """Arco em ponta (dois arcos de raio 1,5 w) no plano XZ de `m`, sobre um vão de meia largura w."""
    Rr = 1.5 * w
    ate = math.degrees(math.acos((Rr - w) / Rr))
    for s in (1, -1):
        mm = m @ T((-s * (Rr - w), 0, 0)) @ (Matrix() if s > 0 else R(180, "Z"))
        aduelas(b, mm, Rr, Rr + larg, esp, n, 0, ate, cor, 1.0, tuple(k for q, k in falta if q == s), mare)


def coluna(b, m, alt, r=2.2, cor=MARMORE, capitel=True, base=True, quebra=0.0, mare=None, lados=16, tambor=5.0):
    """Coluna canelada em tambores, com base, capitel de folhas e topo quebrado (quebra = altura das farpas)."""
    def cc(i, k, p):
        return velho(cor, m @ p, mare, 0.3)
    z = 0.0
    if base:
        pedra_t(b, (0, 0, 0.45), (r * 2.9, r * 2.9, 0.9), 0, velho(cor, m @ Vector((0, 0, 0.4)), mare), m, jit=0.05)
        torno(b, [(r * 1.34, 0.9), (r * 1.42, 1.2), (r * 1.3, 1.5), (r * 1.12, 1.65), (r * 1.2, 1.95), (r * 1.05, 2.15)], lados, cc, m)
        z = 2.15
    fim = alt - (2.6 if capitel and not quebra else 0)
    while z < fim - 0.4:
        h = min(tambor * rng.uniform(0.8, 1.15), fim - z)
        if fim - z - h < 1.2:
            h = fim - z
        f0, f1 = 1 - 0.14 * z / max(alt, 1), 1 - 0.14 * (z + h) / max(alt, 1)
        d = T((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), 0)) @ R(rng.uniform(-3, 3), "Z")
        ultimo = z + h >= fim - 0.01
        pr = [(r * f0 * 0.965, z), (r * f0, z + 0.16), (r * f1, z + h - 0.16), (r * f1 * 0.965, z + h)]
        if ultimo and quebra:
            vs, fs = [], []
            n = lados
            alts = [rng.uniform(0, quebra) for _ in range(n)]
            alts = [(alts[k] + alts[k - 1]) / 2 + (rng.uniform(0, quebra * 0.5) if k % 3 == 0 else 0) for k in range(n)]
            for zz, f in ((z, f0), (z + h, f1)):
                for k in range(n):
                    a = k / n * math.tau
                    rr = r * f * (1 - 0.09 * (k % 2))
                    vs.append((rr * math.cos(a), rr * math.sin(a), zz + (alts[k] if zz > z else 0)))
            vs.append((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), z + h + quebra * 0.25))
            fs = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)]
            adicionar(b, vs, fs, lambda i, p, nn: tom(velho(cor, m @ p, mare, 0.3), 1.08 if i >= n else 1.0), m @ d, var=0.05)
        else:
            torno(b, pr, lados, cc, m @ d, estrela=0.09)
        z += h
    if capitel and not quebra:
        rt = r * 0.86
        torno(b, [(rt * 1.02, z), (rt * 1.14, z + 0.25), (rt * 1.02, z + 0.5), (rt * 1.1, z + 1.2), (rt * 1.5, z + 1.9)], lados, cc, m)
        for k in range(8):
            a = k / 8 * math.tau
            d = Vector((math.cos(a), math.sin(a), 0))
            comp = 1.0 if k % 2 else 1.25
            varrer(b, [d * rt * 1.02 + Z * (z + 0.5), d * rt * 1.22 + Z * (z + 1.1 * comp), d * rt * 1.55 + Z * (z + 1.5 * comp), d * rt * 1.72 + Z * (z + 1.32 * comp)],
                   [(rt * 0.6, 0.22), (rt * 0.62, 0.2), (rt * 0.42, 0.16), (rt * 0.16, 0.12)], tom(velho(cor, m @ (d * rt + Z * z), mare), 1.05), up=[d] * 4, m=m, perfil=QUAD)
        pedra_t(b, (0, 0, z + 2.25), (rt * 3.3, rt * 3.3, 0.7), 0, tom(cor, 1.05), m, jit=0.05)


def tambores(b, c, giro, r=2.0, n=3, cor=MARMORE, mare=None):
    """Coluna caída: tambores deitados em fila, meio desalinhados."""
    p = Vector(c)
    for k in range(n):
        h = rng.uniform(3.6, 5.4)
        g = giro + rng.uniform(-9, 9)
        d = Vector((math.cos(math.radians(g)), math.sin(math.radians(g)), 0))
        m = T(p + d * h / 2 + Z * rng.uniform(-0.3, 0.2)) @ R(g, "Z") @ R(90 + rng.uniform(-5, 5), "Y") @ R(rng.uniform(0, 90), "Z")
        torno(b, [(r * 0.96, -h / 2), (r, -h / 2 + 0.2), (r, h / 2 - 0.2), (r * 0.96, h / 2)], 16, lambda i, k_, q: velho(cor, m @ q, mare), m, estrela=0.09)
        p += d * (h + rng.uniform(0.2, 1.4)) + Vector((-d.y, d.x, 0)) * rng.uniform(-0.8, 0.8)


def folhinha(b, p, n, tam, cor, giro=0.0):
    """Folha de 4 triângulos (dois lados), deitada na superfície de normal n e um pouco solta."""
    m = T(p) @ eixo_z(n) @ R(giro, "Z") @ R(rng.uniform(8, 35), "X")
    vs = [(0, 0, 0), (-tam * 0.42, tam * 0.5, 0.06 * tam), (0, tam, 0), (tam * 0.42, tam * 0.5, 0.06 * tam), (0, tam * 0.45, 0.14 * tam)]
    adicionar(b, vs, [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0), (0, 1, 2, 3)], tom(cor, rng.uniform(0.75, 1.25)), m, fora=False, topo=0.1)


def hera(b, pts, n, dens=2.2, tam=0.8, cor=FOLHA, larg=0.9, raio=0.1):
    """Ramo de hera subindo a parede: pontos na parede, normal n, folhas dos dois lados."""
    pts = [Vector(p) for p in pts]
    n = Vector(n).normalized()
    corda_pts(b, [p + n * 0.08 for p in pts], raio, (0.34, 0.26, 0.18), lados=3)
    for a, c in zip(pts, pts[1:]):
        d = (c - a)
        l = n.cross(d).normalized()
        for _ in range(max(1, int(d.length * dens))):
            folhinha(b, a + d * rng.random() + l * rng.uniform(-larg, larg) + n * 0.12, n, tam * rng.uniform(0.7, 1.3), cor, rng.uniform(0, 360))


def ramo(p, passos, sobe=(0, 0, 1), lado=(1, 0, 0), passo=1.6, torto=0.8):
    """Pontos de um ramo que sobe pela parede tremendo para os lados."""
    p, sobe, lado = Vector(p), Vector(sobe), Vector(lado)
    out = [p.copy()]
    for _ in range(passos):
        p = p + sobe * passo * rng.uniform(0.7, 1.2) + lado * rng.uniform(-torto, torto)
        out.append(p.copy())
    return out


def vela(b, brilho, c, alt=1.0, r=0.16, acesa=True, cor=CERA, m=None, luzes=None, escorre=True):
    """Vela com cera escorrida, pavio e chama."""
    mm = (m if m is not None else Matrix()) @ T(c)
    nl = 11 if r > 0.3 else 7
    if escorre:
        torno(b, [(r * 2.1, 0), (r * 1.6, 0.07), (r * 1.05, 0.16)], nl, tom(cor, 0.95), mm)
    torno(b, [(r, 0), (r * 0.96, alt * 0.9), (r * 1.08, alt), (r * 0.4, alt * 0.97)], nl, cor, mm, var=0.03)
    if escorre:
        for _ in range(5 if r > 0.3 else 2):
            a = rng.uniform(0, math.tau)
            q = Vector((math.cos(a) * r, math.sin(a) * r, 0))
            varrer(b, [q + Z * alt, q * 1.12 + Z * alt * 0.7, q * 1.05 + Z * alt * rng.uniform(0.3, 0.55)], [(r * 0.5, r * 0.4), (r * 0.6, r * 0.5), (r * 0.3, r * 0.2)], tom(cor, 1.04), up=q, m=mm, perfil=QUAD)
    cubo(b, (0, 0, alt + 0.05), (0.04, 0.04, 0.14), FULIGEM, mm)
    if acesa:
        torno(brilho, [(0.02, alt + 0.06), (r * 0.62, alt + 0.2), (r * 0.5, alt + 0.34), (0.01, alt + 0.62)], 5, CHAMA, mm, var=0)
        if luzes is not None:
            luzes.append(mm @ Vector((0, 0, alt + 1.0)))
    else:
        torno(b, [(0.03, alt + 0.1), (0.02, alt + 0.13)], 4, (0.3, 0.3, 0.3), mm)


def secoes(b, aneis, cor, m=None, tampas=(True, True), var=0.04, topo=0.22, fora=True):
    """Superfície por anéis fechados (todos com o mesmo número de pontos): esculturas, panejamento, troncos."""
    n = len(aneis[0])
    vs = [p for a in aneis for p in a]
    fs = []
    for i in range(len(aneis) - 1):
        for k in range(n):
            k2 = (k + 1) % n
            fs.append((i * n + k, i * n + k2, (i + 1) * n + k2, (i + 1) * n + k))
    if tampas[0]:
        fs.append(tuple(range(n)))
    if tampas[1]:
        fs.append(tuple((len(aneis) - 1) * n + k for k in range(n)))
    return adicionar(b, vs, fs, cor, m, var=var, fora=fora, topo=topo)


def placa_madeira(b, m, linhas, larg, alt, cor=MAD_CL, tinta=(0.15, 0.11, 0.09), tam=0.5, passo=None, pregos=True, tabuas=2):
    """Tábuas com letreiro: m = matriz de parede (plano XY, Z para fora)."""
    h = alt / tabuas
    for k in range(tabuas):
        y = -alt / 2 + h * (k + 0.5)
        tabua(b, (-larg / 2, y, 0), (larg / 2, y, 0), h - 0.05, 0.18, tom(cor, rng.uniform(0.9, 1.08)), m=m, quebra=(0.25, 0.25))
    passo = passo or tam * 1.45
    for i, l in enumerate(linhas):
        texto, t, c = l if isinstance(l, tuple) else (l, tam, tinta)
        letreiro(b, texto, t, c or tinta, m @ T((0, ((len(linhas) - 1) / 2 - i) * passo, 0.11)), esp=0.05)
    if pregos:
        for sx in (-1, 1):
            for sy in (-1, 1):
                prego(b, (sx * (larg / 2 - 0.35), sy * (alt / 2 - 0.25), 0.08), (0, 0, 1), 0.1, m=m)


def lajes(b, x0, x1, y0, y1, h, cor=CALCARIO, passo=(3.0, 4.6), lado=3.4, dentro=None, mare=None, afunda=0.25, falta=0.08):
    """Calçamento: h(x, y) dá a altura; dentro(x, y) recorta."""
    y = y0
    while y < y1:
        l = lado * rng.uniform(0.9, 1.1)
        x = x0 + rng.uniform(-1.5, 0)
        while x < x1:
            w = rng.uniform(*passo)
            c = Vector((x + w / 2, y + l / 2, 0))
            x += w
            if (dentro and not dentro(c.x, c.y)) or rng.random() < falta:
                continue
            c.z = h(c.x, c.y) + rng.uniform(-afunda, afunda * 0.4)
            pedra_t(b, c, (w - 0.14, l - 0.14, 0.9), rng.uniform(-1.5, 1.5), velho(cor, c, mare, 0.4), None, jit=0.08)
        y += l


def velinha(b, brilho, c, alt=0.8, r=0.13, acesa=True, cor=CERA, m=None):
    """Vela barata (cerca de 40 triângulos), para fazer às centenas."""
    mm = (m if m is not None else Matrix()) @ T(c)
    torno(b, [(r * 1.5, 0), (r, 0.12), (r * 0.95, alt), (0.01, alt * 0.97)], 5, tom(cor, rng.uniform(0.9, 1.05)), mm, var=0.03)
    if acesa:
        torno(brilho, [(0.02, alt + 0.04), (r * 0.66, alt + 0.2), (0.01, alt + 0.52)], 4, CHAMA, mm, var=0)


def tronco(b, pts, raios, cor, n=10, nos=0.12, giro=0.0, torce=0.0, m=None):
    """Tronco ou raiz por anéis, com nervuras que torcem ao longo do caminho."""
    pts = [Vector(q) for q in pts]
    aneis = []
    u = None
    for i, q in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if u is None:
            u = (X_ if abs(t.x) < 0.8 else Y_)
        u = (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        r = raios[i] if isinstance(raios, (list, tuple)) else raios
        an = []
        for k in range(n):
            a = k / n * math.tau + giro + torce * i
            rr = r * (1 + nos * (1 if k % 2 else -1) + rng.uniform(-nos, nos) * 0.5)
            an.append(q + (u * math.cos(a) + w * math.sin(a)) * rr)
        aneis.append(an)
    secoes(b, aneis, cor, m, var=0.10, topo=0.18)


def copa(b, c, r, cor, folhas=46, achata=0.72, tam=1.7, sub=2):
    """Bola de folhagem: massa facetada com folhas soltas na superfície."""
    c = Vector(c)
    rochedo(b, c, (r, r * rng.uniform(0.85, 1.0), r * achata), cor, sub=sub, planos=0, achata_base=False)
    for _ in range(folhas):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.25, 1))).normalized()
        folhinha(b, c + Vector((d.x * r, d.y * r, d.z * r * achata)) * rng.uniform(0.92, 1.04), d, tam * rng.uniform(0.7, 1.3), tom(cor, 1.14), rng.uniform(0, 360))


def cogumelo(b, c, esc=1.0, cor=(0.78, 0.34, 0.24)):
    m = T(c) @ E(esc)
    torno(b, [(0.16, 0), (0.12, 0.3), (0.13, 0.6)], 6, OSSO, m)
    torno(b, [(0.16, 0.5), (0.5, 0.56), (0.42, 0.82), (0.18, 0.98), (0.01, 1.0)], 8, cor, m)


def samambaia(b, c, tam=2.4, n=8, cor=(0.30, 0.46, 0.22)):
    c = Vector(c)
    for k in range(n):
        a = k / n * math.tau + rng.uniform(-0.3, 0.3)
        d = Vector((math.cos(a), math.sin(a), 0))
        t = tam * rng.uniform(0.7, 1.15)
        varrer(b, [c, c + d * t * 0.4 + Z * t * 0.55, c + d * t * 0.8 + Z * t * 0.6, c + d * t * 1.1 + Z * t * 0.3], [(0.12, 0.05), (t * 0.26, 0.05), (t * 0.2, 0.05), (0.03, 0.03)],
               tom(cor, rng.uniform(0.8, 1.2)), up=Z, perfil=QUAD)
