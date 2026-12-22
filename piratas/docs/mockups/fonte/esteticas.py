"""Aplica estéticas diferentes na mesma vista da Sucata (pós-produção em numpy sobre as camadas do Blender).

Uso: python3 esteticas.py <pasta com luz.png albedo.png normal.png prof.png> <pasta de saída>
As camadas vêm de piratas/assets/blender/passes_estetica.py. Cada estética é uma função que recebe as
camadas e devolve uma imagem RGB 0..1. É uma prévia do visual, não um print do Roblox.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ENT, SAI = sys.argv[1], sys.argv[2]
os.makedirs(SAI, exist_ok=True)
rng = np.random.default_rng(7)


def ler(n):
    return np.asarray(Image.open(os.path.join(ENT, n)).convert("RGB"), dtype=np.float32) / 255


def lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


LUZ = ler("luz.png")
ALB = ler("albedo.png")
NOR = lin(ler("normal.png")) * 2 - 1
PROF = lin(ler("prof.png"))[..., 0] * 3000
H, W = PROF.shape
# o mar usa material próprio (sem cor de vértice): no passe de albedo ele sai preto, então usa a luz
_preto = ALB.sum(-1) < 0.03
ALB[_preto] = np.clip(LUZ[_preto] * 1.1, 0, 1)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
CEU = PROF > 2900


def lum(c):
    return c[..., 0] * 0.3 + c[..., 1] * 0.59 + c[..., 2] * 0.11


SOMBRA = np.clip(lum(LUZ) / np.maximum(lum(ALB), 0.04), 0, 1.6)
SOMBRA[CEU] = 1.0


def borrar(a, r):
    """Borrão em caixa (3 passadas ~ gaussiano)."""
    for _ in range(3):
        for eixo in (0, 1):
            p = np.cumsum(np.pad(a, [(r + 1, r) if e == eixo else (0, 0) for e in range(a.ndim)], mode="edge"), axis=eixo)
            a = (np.take(p, range(2 * r + 1, p.shape[eixo]), axis=eixo) - np.take(p, range(0, p.shape[eixo] - 2 * r - 1), axis=eixo)) / (2 * r + 1)
    return a


def bordas(limiar_prof=0.06, limiar_normal=1.0):
    """Contorno: salto de distância (silhuetas) ou dobra forte da normal (quinas), com a normal suavizada."""
    d = np.log(PROF + 1)
    gd = np.maximum(np.abs(d - np.roll(d, 1, 0)), np.abs(d - np.roll(d, 1, 1)))
    n = borrar(NOR, 1)
    gn = np.maximum(np.abs(n - np.roll(n, 2, 0)).sum(-1), np.abs(n - np.roll(n, 2, 1)).sum(-1))
    perto = np.clip(1 - PROF / 1400, 0, 1)  # longe, só silhueta (senão vira chiado)
    return ((gd > limiar_prof) | (gn * perto > limiar_normal)).astype(np.float32)


def engrossar(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                out = np.maximum(out, np.roll(np.roll(m, dy, 0), dx, 1))
    return out


def ruido(escala, sem=0):
    r = np.random.default_rng(sem).random((H // escala + 2, W // escala + 2)).astype(np.float32)
    img = np.asarray(Image.fromarray((r * 255).astype(np.uint8)).resize((W + escala * 2, H + escala * 2), Image.BICUBIC), dtype=np.float32) / 255
    return img[:H, :W]


def papel(cor):
    g = ruido(3, 1) * 0.5 + ruido(40, 2) * 0.5
    return np.ones((H, W, 3), np.float32) * np.array(cor, np.float32) * (0.92 + 0.12 * g)[..., None]


def misturar(a, b, k):
    return a + (b - a) * k[..., None]


AGUA = (ALB[..., 2] > ALB[..., 0] * 1.4) & (ALB[..., 2] > 0.35) & ~CEU
E = bordas()
print("contorno cobre %.1f%% da imagem" % (E.mean() * 100))

# ------------------------------------------------------------------ estéticas


def atual():
    return LUZ


def carta_nautica():
    """Gravura de carta náutica antiga: papel envelhecido, nanquim sépia, hachura que escurece com a sombra."""
    base = papel((0.93, 0.85, 0.68))
    tom = np.clip(SOMBRA * (0.35 + lum(ALB)), 0, 1)
    l1 = (np.sin((X + Y) * 0.85) > 1.6 * tom - 0.55).astype(np.float32)
    l2 = (np.sin((X - Y) * 0.85) > 2.2 * tom - 0.35).astype(np.float32)
    ondas = (np.sin(Y * 0.9 + np.sin(X * 0.05) * 3) > 0.75).astype(np.float32) * AGUA
    tinta = np.maximum.reduce([l1 * (~AGUA), l2 * (~AGUA) * (tom < 0.5), ondas, engrossar(E, 1)])
    tinta *= ~CEU
    tinta = np.maximum(tinta, ((np.abs(np.sin(X * 0.02)) < 0.01) | (np.abs(np.sin(Y * 0.02)) < 0.01)) * CEU * 0.5)  # grade de latitude
    out = misturar(base, np.array([0.28, 0.17, 0.09]) * np.ones_like(base), tinta * 0.85)
    # tingimento à mão: azul aguado no mar, verde no mato
    aguada = np.where(AGUA[..., None], [0.55, 0.72, 0.78], np.where((ALB[..., 1] > ALB[..., 0] * 1.15)[..., None], [0.70, 0.80, 0.55], [1, 1, 1]))
    out = out * (0.6 + 0.4 * aguada)
    vinheta = 1 - 0.35 * (((X - W / 2) / W) ** 2 + ((Y - H / 2) / H) ** 2) * 2.2
    return out * vinheta[..., None]


def papel_recortado():
    """Papel recortado em camadas: cores chapadas, bordas brancas do corte e sombra de uma camada na outra."""
    q = np.round(ALB * 5) / 5
    luz = np.where(SOMBRA > 0.65, 1.0, 0.78)
    out = q * luz[..., None] * (0.9 + 0.12 * ruido(2, 3))[..., None]
    d = np.log(PROF + 1)
    corte = (np.roll(d, -2, 0) - d < -0.06) | (np.roll(d, -2, 1) - d < -0.06)  # só onde uma camada passa na frente
    sombra = engrossar(corte.astype(np.float32), 3)
    sombra = np.roll(np.roll(sombra, 5, 0), 4, 1)
    out *= (1 - 0.35 * sombra * (~CEU))[..., None]
    borda = engrossar(E, 1) * (~CEU)
    out = misturar(out, np.ones_like(out) * 0.97, borda)
    ceu = papel((0.98, 0.86, 0.62)) * (1 - 0.25 * (Y / H))[..., None]
    nuvens = (ruido(60, 4) > 0.62).astype(np.float32)
    ceu = misturar(ceu, np.ones_like(ceu) * 0.99, nuvens * (Y < H * 0.5))
    return np.where(CEU[..., None], ceu, out)


PALETA_XILO = np.array([[0.10, 0.12, 0.22], [0.16, 0.27, 0.48], [0.42, 0.60, 0.70], [0.93, 0.88, 0.74],
                        [0.80, 0.30, 0.22], [0.78, 0.62, 0.35], [0.30, 0.42, 0.28], [0.52, 0.60, 0.38]], np.float32)


def mais_proxima(img, pal):
    d = ((img[..., None, :] - pal[None, None]) ** 2).sum(-1)
    return pal[np.argmin(d, -1)]


def xilogravura():
    """Xilogravura japonesa (estilo ukiyo-e): poucas tintas chapadas, contorno grosso e céu em faixas degradê."""
    c = ALB * np.where(SOMBRA > 0.6, 1.0, 0.55)[..., None]
    out = mais_proxima(c, PALETA_XILO)
    veio = (np.sin(Y * 0.35 + np.sin(X * 0.01) * 6 + ruido(30, 5) * 4) * 0.5 + 0.5) * 0.08
    out = out * (0.96 + veio)[..., None]
    crista = AGUA & (np.sin(X * 0.08 + np.sin(Y * 0.3) * 2) > 0.92)
    out[crista] = [0.95, 0.92, 0.82]
    out = misturar(out, np.zeros_like(out) + 0.08, engrossar(E, 2) * (~CEU))
    faixa = np.clip(Y / (H * 0.45), 0, 1)
    ceu = misturar(np.zeros((H, W, 3)) + [0.16, 0.27, 0.48], np.zeros((H, W, 3)) + [0.93, 0.86, 0.70], np.round(faixa * 5) / 5)
    return np.where(CEU[..., None], ceu, out) * (0.97 + 0.06 * ruido(2, 6))[..., None]


def retícula(tom, ang, passo, desloc):
    a = np.radians(ang)
    u = (X + desloc[0]) * np.cos(a) - (Y + desloc[1]) * np.sin(a)
    v = (X + desloc[0]) * np.sin(a) + (Y + desloc[1]) * np.cos(a)
    du, dv = (u % passo) - passo / 2, (v % passo) - passo / 2
    raio = np.sqrt(np.clip(tom, 0, 1)) * passo * 0.62
    return (du * du + dv * dv < raio * raio).astype(np.float32)


def risografia():
    """Risografia de 3 tintas fluorescentes: retícula de pontos, tintas fora de registro e papel cru."""
    c = np.clip(ALB * np.clip(SOMBRA, 0.3, 1.1)[..., None], 0, 1)
    ciano = 1 - c[..., 0]
    rosa = 1 - c[..., 1]
    amarelo = 1 - c[..., 2]
    k = np.minimum.reduce([ciano, rosa, amarelo]) * 0.6
    tintas = [((0.0, 0.62, 0.66), retícula(ciano - k * 0.5, 15, 7, (0, 0))),
              ((1.0, 0.28, 0.56), retícula(rosa - k * 0.5, 75, 7, (3, 2))),
              ((1.0, 0.86, 0.10), retícula(amarelo - k * 0.5, 0, 7, (-2, 3))),
              ((0.18, 0.16, 0.30), retícula(k + E * 0.8, 45, 5, (1, -1)))]
    out = papel((0.97, 0.94, 0.88))
    for cor, m in tintas:
        out = out * (1 - m[..., None] * (1 - np.array(cor, np.float32)) * 0.9)
    return out


def massinha():
    """Massinha (claymation): formas fofas, cor saturada, digital de dedo na superfície e sombra macia."""
    a = borrar(ALB, 2)
    m = a.mean(-1, keepdims=True)
    a = np.clip(m + (a - m) * 1.45, 0, 1)
    dedo = ruido(6, 8) * 0.6 + np.sin(np.hypot(X % 37 - 18, Y % 29 - 14) * 1.3) * 0.08
    gx, gy = np.gradient(borrar(dedo, 1))
    rel = 1 + (gx - gy) * 6
    s = borrar(np.clip(SOMBRA, 0, 1.2), 3)
    out = a * (0.35 + 0.75 * s)[..., None] * rel[..., None]
    out *= (1 - 0.45 * borrar(engrossar(E, 1), 2) * (~CEU))[..., None]
    ceu = np.zeros((H, W, 3)) + [0.62, 0.80, 0.95]
    return np.clip(np.where(CEU[..., None], ceu * (1 + 0.04 * ruido(20, 9))[..., None], out), 0, 1)


def vitral():
    """Vitral: cada faceta vira um vidro colorido que brilha, separado por chumbo escuro."""
    a = np.clip(ALB * 1.25, 0, 1)
    m = a.mean(-1, keepdims=True)
    a = np.clip(m + (a - m) * 1.8, 0, 1)
    brilho = 0.75 + 0.45 * np.clip(SOMBRA, 0, 1)
    pequeno = np.zeros((H // 6, W // 6))
    pts = rng.random((260, 2)) * [W // 6, H // 6]
    yy, xx = np.mgrid[0 : H // 6, 0 : W // 6]
    d = (xx[..., None] - pts[:, 0]) ** 2 + (yy[..., None] - pts[:, 1]) ** 2
    idx = np.argmin(d, -1)
    pequeno = idx.astype(np.float32)
    cel = np.asarray(Image.fromarray(pequeno.astype(np.int32)).resize((W, H), Image.NEAREST))
    lead_ceu = ((np.roll(cel, 1, 0) != cel) | (np.roll(cel, 1, 1) != cel)).astype(np.float32)
    tons = np.random.default_rng(3).random(300)
    ceu = np.stack([0.35 + tons[cel] * 0.25, 0.60 + tons[cel] * 0.25, 0.85 + tons[cel] * 0.1], -1)
    chumbo = bordas(0.03, 0.55)
    out = a * brilho[..., None]
    out = np.where(CEU[..., None], ceu, out)
    linhas = np.maximum(engrossar(chumbo, 1) * (~CEU), engrossar(lead_ceu, 1) * CEU)
    out = misturar(out, np.zeros_like(out) + 0.06, linhas)
    raio = np.clip(1 - np.abs((X - W * 0.75) * 0.9 + (Y) * 0.6 - W * 0.2) / 260, 0, 1) * 0.18
    return np.clip(out + raio[..., None], 0, 1)


def lata_pintada():
    """Brinquedo de lata (a cara da Sucata): esmalte brilhante, tinta lascada mostrando metal e rebites nas bordas."""
    esmalte = np.round(ALB * 4) / 4
    esmalte = np.clip(esmalte * 1.1, 0, 1)
    s = np.where(SOMBRA > 0.6, 1.0, 0.62)
    especular = np.clip(NOR[..., 2] * 0.5 + NOR[..., 0] * 0.6, 0, 1) ** 12 * 0.9
    out = esmalte * s[..., None] + especular[..., None]
    borda = engrossar(E, 3)
    lasca = (ruido(4, 11) > 0.55) & (borda > 0) & ~CEU
    metal = 0.55 + 0.25 * ruido(1, 12)
    out[lasca] = np.stack([metal, metal, metal * 1.02], -1)[lasca]
    rebite = ((X % 14 < 3) & (Y % 14 < 3) & (engrossar(E, 1) > 0) & ~CEU)
    out[rebite] = [0.85, 0.82, 0.70]
    out = misturar(out, np.zeros_like(out) + 0.12, E * (~CEU))
    ceu = np.zeros((H, W, 3)) + [0.95, 0.80, 0.45]
    listras = (np.sin(np.arctan2(Y - H * 1.1, X - W * 0.5) * 40) > 0).astype(np.float32)
    ceu = misturar(ceu, np.zeros_like(ceu) + [0.92, 0.55, 0.30], listras * 0.6)
    return np.clip(np.where(CEU[..., None], ceu, out), 0, 1)


def cianotipia():
    """Cianotipia (planta de engenharia): papel azul-prússia, linhas brancas, curvas de nível e grade."""
    base = papel((0.11, 0.24, 0.50))
    curva = (np.abs(np.sin(np.log(PROF + 1) * 40)) < 0.06) * (~CEU) * 0.35
    tom = np.clip(SOMBRA * lum(ALB) * 1.6, 0, 1)
    hach = (np.sin((X - Y) * 0.7) > 0.4 + tom * 1.2) * (~CEU) * (~AGUA) * 0.45
    ondas = (np.abs(np.sin(Y * 0.5 + np.sin(X * 0.04) * 2)) < 0.08) * AGUA * 0.6
    grade = ((X % 40 < 1) | (Y % 40 < 1)) * 0.18
    linhas = np.maximum.reduce([engrossar(E, 1) * (~CEU), curva, hach, ondas, grade])
    return misturar(base, np.zeros_like(base) + [0.90, 0.95, 1.0], linhas)


ESTETICAS = [
    ("00_atual", "Atual (low-poly liso)", "o que temos hoje", "-", atual),
    ("01_carta_nautica", "Carta Náutica", "o mundo é um mapa antigo desenhado a nanquim", "★★★★", carta_nautica),
    ("02_papel_recortado", "Papel Recortado", "ilhas de papel em camadas, sombra entre elas", "★★★★", papel_recortado),
    ("03_xilogravura", "Xilogravura", "gravura japonesa: poucas tintas e contorno grosso", "★★★", xilogravura),
    ("04_risografia", "Risografia", "impressão em 3 tintas neon, pontinhos fora de registro", "★★", risografia),
    ("05_massinha", "Massinha", "tudo de argila fofa, com digital de dedo", "★★★★", massinha),
    ("06_vitral", "Vitral", "cada faceta é vidro colorido com chumbo", "★★★", vitral),
    ("07_lata_pintada", "Lata Pintada", "brinquedo de lata: esmalte lascado e rebites", "★★★★★", lata_pintada),
    ("08_cianotipia", "Cianotipia", "planta azul de engenheiro, linhas brancas", "★★★", cianotipia),
]

fonte = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
fonte2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
quadros = []
for chave, nome, desc, nota, f in ESTETICAS:
    img = Image.fromarray((np.clip(f(), 0, 1) * 255).astype(np.uint8))
    img.save(os.path.join(SAI, chave + ".jpg"), quality=90)
    d = ImageDraw.Draw(img)
    d.rectangle([0, H - 92, W, H], fill=(10, 16, 28))
    d.text((18, H - 86), nome, font=fonte, fill=(255, 255, 255))
    d.text((18, H - 44), desc + ("   ·   no Roblox: " + nota if nota != "-" else ""), font=fonte2, fill=(200, 215, 230))
    quadros.append(img)
    print("ok", chave, flush=True)
folha = Image.new("RGB", (W * 3, H * 3))
for k, q in enumerate(quadros):
    folha.paste(q, ((k % 3) * W, (k // 3) * H))
folha = folha.resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS)
ImageDraw.Draw(folha).text((14, 8), "Prévias de estética (pós-produção sobre o render do Blender) · não é print do Roblox", font=fonte2, fill=(255, 255, 255))
folha.save(os.path.join(SAI, "..", "6_esteticas.jpg"), quality=88)
