"""Direção de arte "Carta Náutica": o jogo como uma história sendo desenhada num diário de bordo.

Uso: python3 carta.py <passes da vista do porto> <passes da vista de cima> <pasta de saída>
As camadas (luz, albedo, normal, prof) vêm de piratas/assets/blender/passes_estetica.py.
Gera as telas-chave da direção de arte. São prévias, não prints do Roblox.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PORTO, CIMA, SAI = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(SAI, exist_ok=True)

# ------------------------------------------------------------------ paleta da carta
PAPEL = np.array([0.93, 0.86, 0.70], np.float32)
PAPEL_ESCURO = np.array([0.80, 0.68, 0.48], np.float32)
TINTA = np.array([0.24, 0.15, 0.08], np.float32)  # sépia
TINTA_AZUL = np.array([0.16, 0.24, 0.32], np.float32)
AGUADA = {  # aquarela leve por cima do nanquim
    "mar": np.array([0.62, 0.76, 0.76], np.float32),
    "mato": np.array([0.68, 0.76, 0.50], np.float32),
    "areia": np.array([0.92, 0.80, 0.56], np.float32),
    "pedra": np.array([0.74, 0.72, 0.66], np.float32),
    "telhado": np.array([0.78, 0.45, 0.32], np.float32),
    "ouro": np.array([0.86, 0.68, 0.30], np.float32),
}
VERMELHO = (150, 40, 30)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def fonte_italica():
    for c in ("/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"):
        if os.path.exists(c):
            return c
    return SERIF


ITALICA = fonte_italica()
ITALICA_B = next((c for c in ("/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf",
                              "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf") if os.path.exists(c)), SERIF_B)


def F(caminho, t):
    return ImageFont.truetype(caminho, t)


# ------------------------------------------------------------------ utilidades


class Camadas:
    def __init__(self, pasta, escala_prof):
        def ler(n):
            return np.asarray(Image.open(os.path.join(pasta, n)).convert("RGB"), dtype=np.float32) / 255

        def lin(x):
            return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)

        self.luz = ler("luz.png")
        self.alb = ler("albedo.png")
        self.nor = lin(ler("normal.png")) * 2 - 1
        self.prof = lin(ler("prof.png"))[..., 0] * escala_prof
        self.H, self.W = self.prof.shape
        self.Y, self.X = np.mgrid[0 : self.H, 0 : self.W].astype(np.float32)
        self.ceu = self.prof > escala_prof * 0.97
        preto = self.alb.sum(-1) < 0.03
        self.mar = preto & ~self.ceu
        self.alb[preto] = np.clip(self.luz[preto] * 1.1, 0, 1)
        lum = lambda c: c[..., 0] * 0.3 + c[..., 1] * 0.59 + c[..., 2] * 0.11
        self.lum = lum
        self.sombra = np.clip(lum(self.luz) / np.maximum(lum(self.alb), 0.04), 0, 1.6)
        self.sombra[self.ceu] = 1

    def ruido(self, escala, sem):
        H, W = self.H, self.W
        r = np.random.default_rng(sem).random((H // escala + 2, W // escala + 2)).astype(np.float32)
        img = Image.fromarray((r * 255).astype(np.uint8)).resize((W + escala * 2, H + escala * 2), Image.BICUBIC)
        return (np.asarray(img, dtype=np.float32) / 255)[:H, :W]

    def bordas(self, lp=0.06, ln=1.0, longe=1400):
        d = np.log(self.prof + 1)
        gd = np.maximum(np.abs(d - np.roll(d, 1, 0)), np.abs(d - np.roll(d, 1, 1)))
        n = borrar(self.nor, 1)
        gn = np.maximum(np.abs(n - np.roll(n, 2, 0)).sum(-1), np.abs(n - np.roll(n, 2, 1)).sum(-1))
        perto = np.clip(1 - self.prof / longe, 0, 1)
        return ((gd > lp) | (gn * perto > ln)).astype(np.float32)

    def classes(self):
        a = self.alb
        verde = (a[..., 1] > a[..., 0] * 1.12) & (a[..., 1] > a[..., 2] * 1.2)
        areia = (a[..., 0] > 0.6) & (a[..., 1] > 0.5) & (a[..., 2] < a[..., 0] * 0.85) & ~verde
        cinza = (np.abs(a[..., 0] - a[..., 1]) < 0.05) & (np.abs(a[..., 1] - a[..., 2]) < 0.07) & (a.mean(-1) > 0.25)
        vermelho = (a[..., 0] > a[..., 1] * 1.5) & (a[..., 0] > 0.4)
        return dict(mato=verde, areia=areia, pedra=cinza, telhado=vermelho)


def borrar(a, r):
    for _ in range(3):
        for eixo in (0, 1):
            pad = [(r + 1, r) if e == eixo else (0, 0) for e in range(a.ndim)]
            p = np.cumsum(np.pad(a, pad, mode="edge"), axis=eixo)
            n = p.shape[eixo]
            a = (np.take(p, range(2 * r + 1, n), axis=eixo) - np.take(p, range(0, n - 2 * r - 1), axis=eixo)) / (2 * r + 1)
    return a


def engrossar(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                out = np.maximum(out, np.roll(np.roll(m, dy, 0), dx, 1))
    return out


def distancia(mascara, maximo):
    """Distância em pixels até a máscara (aproximada por dilatações), até 'maximo'."""
    d = np.full(mascara.shape, maximo, np.float32)
    atual = mascara.copy()
    d[atual] = 0
    for k in range(1, maximo):
        novo = atual | np.roll(atual, 1, 0) | np.roll(atual, -1, 0) | np.roll(atual, 1, 1) | np.roll(atual, -1, 1)
        if k % 2 == 0:
            novo |= np.roll(np.roll(atual, 1, 0), 1, 1) | np.roll(np.roll(atual, -1, 0), -1, 1)
        d[novo & ~atual] = k
        atual = novo
    return d


def mix(a, b, k):
    return a + (b - a) * k[..., None]


def papel(c, envelhecer=1.0, dobras=True):
    H, W, X, Y = c.H, c.W, c.X, c.Y
    g = c.ruido(3, 1) * 0.45 + c.ruido(50, 2) * 0.55
    base = np.ones((H, W, 3), np.float32) * PAPEL
    base = mix(base, np.ones_like(base) * PAPEL_ESCURO, np.clip((g - 0.5) * 0.9 * envelhecer, 0, 0.35))
    manchas = np.clip((c.ruido(120, 3) - 0.78) * 4, 0, 1) * 0.18 * envelhecer
    base = mix(base, np.ones_like(base) * PAPEL_ESCURO * 0.85, manchas)
    if dobras:
        for fx in (1 / 3, 2 / 3):
            dob = np.exp(-((X - W * fx) ** 2) / 8) * 0.08
            base = base * (1 - dob)[..., None] + dob[..., None] * 1.0
        dob = np.exp(-((Y - H / 2) ** 2) / 8) * 0.07
        base = base * (1 - dob)[..., None] + dob[..., None]
    vinheta = 1 - 0.32 * (((X - W / 2) / W) ** 2 + ((Y - H / 2) / H) ** 2) * 2.4
    return base * vinheta[..., None]


def hachura(c, tom, passo=1.0, ang=1):
    """Linhas de gravura que ficam mais densas quanto mais escuro o tom (0 claro .. 1 escuro)."""
    X, Y = c.X, c.Y
    l1 = (np.sin((X + Y * ang) * 0.85 * passo) > 1.0 - 1.9 * tom).astype(np.float32)
    l2 = (np.sin((X - Y * ang) * 0.85 * passo) > 1.0 - 1.5 * (tom - 0.35)).astype(np.float32) * (tom > 0.4)
    l3 = (np.sin(X * 0.85 * passo) > 1.0 - 1.4 * (tom - 0.65)).astype(np.float32) * (tom > 0.7)
    return np.maximum.reduce([l1, l2, l3])


def tinta_sobre(base, mascara, cor=TINTA, forca=0.88):
    return mix(base, np.ones_like(base) * cor, np.clip(mascara, 0, 1) * forca)


def para_img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


# ------------------------------------------------------------------ estilo da carta em 3D (vista do jogo)


def carta_3d(c, etapa=1.0, revelado=None):
    """Vista do jogo desenhada como gravura. etapa: 0 = esboço a lápis, 0.5 = nanquim, 1 = nanquim + aquarela.
    revelado: máscara 0..1 do que já foi explorado (o resto fica em esboço)."""
    base = papel(c, dobras=False)
    E = c.bordas()
    tom = np.clip(1 - c.sombra * (0.35 + c.lum(c.alb)) * 1.3, 0, 1) * 0.85
    cls = c.classes()
    # aquarela
    aguada = np.ones_like(base)
    for nome, m in cls.items():
        aguada[m] = AGUADA[nome]
    aguada[c.mar] = AGUADA["mar"]
    aguada = borrar(aguada, 2)
    borda_aguada = (c.ruido(6, 5) * 0.25 + 0.75)
    colorido = base * (0.55 + 0.45 * aguada * borda_aguada[..., None])
    # nanquim: contorno + hachura (terra) + linhas de onda (mar)
    hach = hachura(c, tom) * ~c.mar * ~c.ceu
    ondas = ((np.sin(c.Y * 0.95 + np.sin(c.X * 0.045) * 3.2) > 0.82) * c.mar).astype(np.float32)
    ondas *= (c.ruido(8, 6) > 0.35)
    contorno = engrossar(E, 1) * ~c.ceu
    nanquim = np.maximum.reduce([contorno, hach * 0.9, ondas * 0.8])
    # nuvens desenhadas no céu
    nuvem = np.clip((c.ruido(70, 7) - 0.55) * 6, 0, 1) * c.ceu * (c.Y < c.H * 0.35)
    contorno_nuvem = (np.abs(borrar(nuvem, 1) - 0.5) < 0.12) * c.ceu
    # lápis (esboço): só contorno fino e cinza, sem hachura
    lapis = tinta_sobre(base, contorno * (c.ruido(2, 9) > 0.3), cor=np.array([0.45, 0.42, 0.40]), forca=0.55)
    tinta = tinta_sobre(base, nanquim)
    cor_final = tinta_sobre(colorido, nanquim)
    if revelado is None:
        if etapa <= 0:
            return lapis
        if etapa <= 0.5:
            return mix(lapis, tinta, np.full(c.prof.shape, etapa * 2))
        return mix(tinta, cor_final, np.full(c.prof.shape, (etapa - 0.5) * 2))
    return mix(lapis, cor_final, revelado)


# ------------------------------------------------------------------ desenhos com PIL (rosa dos ventos, cartela, monstro...)


def rosa_dos_ventos(d, cx, cy, r, cor=(60, 38, 20)):
    for k in range(32):
        a = k / 32 * math.tau
        d.line([(cx, cy), (cx + math.cos(a) * r * 1.6, cy + math.sin(a) * r * 1.6)], fill=cor + (90,), width=1)
    for k, (raio, larg) in enumerate(((r, 0.16), (r * 0.72, 0.13), (r * 0.5, 0.11))):
        n = 4 * (2 ** k) if k < 2 else 16
        for j in range(4 if k == 0 else 4):
            a = (j / 4) * math.tau + (math.pi / 4 if k == 1 else 0) + (math.pi / 8 if k == 2 else 0)
            for lado in (-1, 1):
                p1 = (cx + math.cos(a) * raio, cy + math.sin(a) * raio)
                p2 = (cx + math.cos(a + lado * math.pi / 2) * raio * larg, cy + math.sin(a + lado * math.pi / 2) * raio * larg)
                cheio = (lado == 1) ^ (j % 2 == 0)
                d.polygon([(cx, cy), p1, p2], fill=cor if cheio else (238, 224, 190), outline=cor)
    d.ellipse([cx - r * 1.05, cy - r * 1.05, cx + r * 1.05, cy + r * 1.05], outline=cor, width=2)
    d.ellipse([cx - r * 1.12, cy - r * 1.12, cx + r * 1.12, cy + r * 1.12], outline=cor, width=1)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(170, 50, 35), outline=cor)
    f = F(ITALICA_B, int(r * 0.32))
    d.text((cx, cy - r * 1.32), "N", font=f, fill=(150, 40, 30), anchor="mm")
    # flor-de-lis simplificada no norte
    d.polygon([(cx, cy - r * 1.18), (cx - r * 0.08, cy - r * 1.06), (cx + r * 0.08, cy - r * 1.06)], fill=(150, 40, 30))


def moldura(d, W, H, m=26, cor=(60, 38, 20)):
    d.rectangle([m, m, W - m, H - m], outline=cor, width=3)
    d.rectangle([m + 10, m + 10, W - m - 10, H - m - 10], outline=cor, width=1)
    passo = 40
    for i, x in enumerate(range(m + 10, W - m - 10, passo)):
        if i % 2 == 0:
            d.rectangle([x, m + 3, min(x + passo, W - m - 10), m + 8], fill=cor)
            d.rectangle([x, H - m - 8, min(x + passo, W - m - 10), H - m - 3], fill=cor)
    for i, y in enumerate(range(m + 10, H - m - 10, passo)):
        if i % 2 == 0:
            d.rectangle([m + 3, y, m + 8, min(y + passo, H - m - 10)], fill=cor)
            d.rectangle([W - m - 8, y, W - m - 3, min(y + passo, H - m - 10)], fill=cor)


def cartela(d, x, y, w, h, titulo, sub, cor=(60, 38, 20)):
    d.rectangle([x, y, x + w, y + h], fill=(240, 228, 196), outline=cor, width=3)
    d.rectangle([x + 7, y + 7, x + w - 7, y + h - 7], outline=cor, width=1)
    for cx, cy in ((x, y), (x + w, y), (x, y + h), (x + w, y + h)):
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(240, 228, 196), outline=cor, width=2)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=cor)
    d.text((x + w / 2, y + h * 0.40), titulo, font=F(ITALICA_B, int(h * 0.34)), fill=cor, anchor="mm")
    d.line([(x + w * 0.2, y + h * 0.62), (x + w * 0.8, y + h * 0.62)], fill=cor, width=1)
    d.text((x + w / 2, y + h * 0.78), sub, font=F(ITALICA, int(h * 0.15)), fill=cor, anchor="mm")


def serpente(d, x, y, esc, cor=(60, 38, 20)):
    """Monstro marinho de margem de mapa: corcovas saindo das ondas e uma cabeça com crista."""
    for k in range(3):
        cx = x + k * 46 * esc
        d.arc([cx - 20 * esc, y - 26 * esc, cx + 20 * esc, y + 14 * esc], 180, 360, fill=cor, width=int(5 * esc))
        for j in range(4):
            d.line([(cx - 12 * esc + j * 8 * esc, y - 20 * esc), (cx - 14 * esc + j * 8 * esc, y - 28 * esc)], fill=cor, width=2)
    hx, hy = x - 34 * esc, y - 34 * esc
    d.line([(x - 20 * esc, y), (hx + 6 * esc, hy + 14 * esc)], fill=cor, width=int(6 * esc))
    d.polygon([(hx - 20 * esc, hy + 2 * esc), (hx + 10 * esc, hy - 8 * esc), (hx + 14 * esc, hy + 10 * esc), (hx - 6 * esc, hy + 14 * esc)], fill=(238, 224, 190), outline=cor)
    d.ellipse([hx - 2 * esc, hy - 2 * esc, hx + 3 * esc, hy + 3 * esc], fill=cor)
    for j in range(5):
        d.line([(hx + 2 * esc + j * 3 * esc, hy - 6 * esc), (hx + 6 * esc + j * 4 * esc, hy - 16 * esc)], fill=cor, width=2)
    d.line([(hx - 20 * esc, hy + 4 * esc), (hx - 30 * esc, hy + 10 * esc), (hx - 26 * esc, hy + 2 * esc)], fill=(150, 40, 30), width=2)
    for k in range(5):
        d.arc([x - 40 * esc + k * 30 * esc, y + 4 * esc, x - 16 * esc + k * 30 * esc, y + 16 * esc], 180, 360, fill=cor, width=2)


def navio(d, x, y, esc, cor=(60, 38, 20)):
    d.polygon([(x - 18 * esc, y), (x + 18 * esc, y), (x + 12 * esc, y + 8 * esc), (x - 12 * esc, y + 8 * esc)], fill=(238, 224, 190), outline=cor)
    d.line([(x, y), (x, y - 30 * esc)], fill=cor, width=2)
    d.polygon([(x + 1, y - 28 * esc), (x + 15 * esc, y - 16 * esc), (x + 1, y - 6 * esc)], fill=(238, 224, 190), outline=cor)
    d.polygon([(x - 1, y - 24 * esc), (x - 12 * esc, y - 12 * esc), (x - 1, y - 6 * esc)], fill=(238, 224, 190), outline=cor)
    d.polygon([(x, y - 30 * esc), (x + 8 * esc, y - 34 * esc), (x, y - 36 * esc)], fill=VERMELHO)


def tracejado(d, pts, cor=VERMELHO, larg=3, traco=10, vao=8):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        t = 0
        while t < L:
            a, b = t / L, min(t + traco, L) / L
            d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=cor, width=larg)
            t += traco + vao


def caixa_narrador(img, texto, autor="— do Diário do Cartógrafo", y=40, largura=0.62):
    """Fita de pergaminho no alto da tela com a frase do narrador (a história sendo contada)."""
    d = ImageDraw.Draw(img, "RGBA")
    W = img.width
    w = int(W * largura)
    x = (W - w) // 2
    h = 96
    d.polygon([(x - 34, y + 14), (x, y + 6), (x, y + h - 6), (x - 34, y + h + 4), (x - 18, y + h / 2 + 8)], fill=(214, 194, 150, 255), outline=(60, 38, 20))
    d.polygon([(x + w + 34, y + 14), (x + w, y + 6), (x + w, y + h - 6), (x + w + 34, y + h + 4), (x + w + 18, y + h / 2 + 8)], fill=(214, 194, 150, 255), outline=(60, 38, 20))
    d.rectangle([x, y, x + w, y + h], fill=(240, 228, 196, 245), outline=(60, 38, 20), width=2)
    d.text((x + w / 2, y + 38), texto, font=F(ITALICA, 30), fill=(50, 30, 15), anchor="mm")
    d.text((x + w - 18, y + h - 20), autor, font=F(ITALICA, 17), fill=(120, 80, 50), anchor="rm")


# ------------------------------------------------------------------ 1. a carta da Sucata vista de cima


def carta_de_cima():
    c = Camadas(CIMA, 7000)
    H, W = c.H, c.W
    alt = 6000 - c.prof
    terra = ~c.mar
    base = papel(c)
    S = 2900 / W

    def px(bx, by):
        return (W / 2 + bx / S, H / 2 - (by - 81) / S)

    # explorado: Porto, Praia e o caminho entre eles, com borda de mancha de tinta
    revel = np.zeros((H, W), np.float32)
    for (bx, by), r in (((-220, -780), 400), ((470, -690), 390), ((120, -740), 280)):
        x0, y0 = px(bx, by)
        revel = np.maximum(revel, np.clip((r / S - np.hypot(c.X - x0, c.Y - y0)) / 18 + (c.ruido(14, 21) - 0.5) * 3, 0, 1))
    # mar: linhas paralelas à costa, pontilhado raso e sondagens
    dist = distancia(terra, 46)
    linhas_costa = np.zeros((H, W), np.float32)
    for k in (4, 9, 15, 23, 33, 44):
        linhas_costa = np.maximum(linhas_costa, (np.abs(dist - k) < 0.8) * (1 - k / 60))
    pontos = ((c.ruido(1, 22) > 0.83) & (dist < 12) & c.mar).astype(np.float32)
    mar_tinta = np.maximum(linhas_costa, pontos * 0.6) * c.mar
    # terra: curvas de nível, hachura por sombra, contorno da costa e o que está em cima
    curvas = (np.abs(np.sin(alt / 18 * math.pi)) < 0.05) * terra * (alt > 8)
    tom = np.clip(1 - c.sombra * 0.95, 0, 1)
    hach = hachura(c, tom * 0.9) * terra
    costa = engrossar((dist == 1).astype(np.float32), 1)
    objetos = c.bordas(0.004, 0.9, longe=99999) * terra * (alt > 6)
    tinta = np.maximum.reduce([mar_tinta * 0.75, curvas * 0.55, hach * 0.65, costa, objetos * 0.85])
    cls = c.classes()
    aguada = np.ones_like(base)
    for nome, m in cls.items():
        aguada[m] = AGUADA[nome]
    aguada[c.mar] = mix(np.ones((H, W, 3)) * AGUADA["mar"], np.ones((H, W, 3)), np.clip(dist / 46, 0, 1))[c.mar]
    aguada = borrar(aguada, 3)
    colorido = base * (0.5 + 0.5 * aguada)
    feito = tinta_sobre(colorido, tinta)
    # não explorado: só o contorno da costa a lápis
    esboco = tinta_sobre(base, costa * (c.ruido(2, 23) > 0.35), cor=np.array([0.48, 0.44, 0.40]), forca=0.6)
    esboco = tinta_sobre(esboco, curvas * 0.25 * (c.ruido(2, 24) > 0.5), cor=np.array([0.5, 0.46, 0.42]), forca=0.5)
    final = mix(esboco, feito, revel)
    # respingos de tinta na borda do explorado
    borda = (revel > 0.05) & (revel < 0.6) & (c.ruido(1, 25) > 0.9)
    final = tinta_sobre(final, borda.astype(np.float32), forca=0.7)
    img = para_img(final).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    tin = (60, 38, 20)
    # loxodromias e rosa dos ventos
    rx, ry = px(-1050, 500)
    rosa_dos_ventos(d, rx, ry, 70)
    for a in range(0, 360, 22):
        aa = math.radians(a + 11)
        d.line([(rx, ry), (rx + math.cos(aa) * 2200, ry + math.sin(aa) * 2200)], fill=tin + (40,), width=1)
    # nomes dos lugares
    nomes = [((-220, -780), "Porto dos Caídos", True), ((470, -690), "Praia dos Destroços", True),
             ((-660, -40), "Mata Encharcada", False), ((720, 80), "Cidade Afogada", False),
             ((20, 330), "o Espinhaço", False), ((0, 770), "Pé da Cascata", False)]
    for (bx, by), nome, visto in nomes:
        x, y = px(bx, by)
        f = F(ITALICA_B if visto else ITALICA, 30 if visto else 26)
        d.text((x, y + 70), nome if visto else nome + " ?", font=f, fill=tin if visto else (110, 100, 90), anchor="mm")
    x, y = px(-600, 250)
    d.text((x, y), "Terra Incógnita", font=F(ITALICA, 40), fill=(120, 108, 95), anchor="mm")
    # o caminho que o jogador fez
    caminho = [px(-220, -760), px(-90, -820), px(80, -790), px(250, -720), px(420, -700)]
    tracejado(d, caminho)
    x, y = caminho[-1]
    d.line([(x - 10, y - 10), (x + 10, y + 10)], fill=VERMELHO, width=4)
    d.line([(x - 10, y + 10), (x + 10, y - 10)], fill=VERMELHO, width=4)
    d.text((x + 16, y - 26), "você está aqui", font=F(ITALICA, 20), fill=VERMELHO)
    navio(d, *px(-330, -1010), 1.6)
    # monstro na margem, perto do que ainda não se sabe
    serpente(d, *px(1000, 640), 1.3)
    x, y = px(1000, 560)
    d.text((x - 30, y + 150), "Aqui há monstros", font=F(ITALICA, 24), fill=tin, anchor="mm")
    # a cascata, com o aviso do Cobrador
    x, y = px(0, 960)
    d.text((x, y + 4), "a Grande Cascata — dizem que alguém cobra para subir", font=F(ITALICA, 20), fill=tin, anchor="mm")
    # escala
    x0, y0 = W - 360, H - 110
    for k in range(5):
        d.rectangle([x0 + k * 52, y0, x0 + (k + 1) * 52, y0 + 10], fill=tin if k % 2 == 0 else (238, 224, 190), outline=tin)
    d.text((x0 + 130, y0 + 28), "escala: 500 studs", font=F(ITALICA, 18), fill=tin, anchor="mm")
    cartela(d, W - 520, 60, 460, 150, "Svcata", "ilha do Fundo · primeira página do diário")
    moldura(d, W, H)
    d.text((40, H - 22), "Prévia da direção de arte (não é print do Roblox)", font=F(ITALICA, 16), fill=(90, 70, 50))
    img.convert("RGB").save(os.path.join(SAI, "1_carta_da_sucata.jpg"), quality=90)
    print("ok carta de cima", flush=True)


# ------------------------------------------------------------------ 2. a vista do jogo com a interface de diário


def vista_do_jogo():
    c = Camadas(PORTO, 3000)
    H, W = c.H, c.W
    img = para_img(carta_3d(c, 1.0)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    tin = (60, 38, 20)
    caixa_narrador(img, "Ninguém nasce no Porto dos Caídos. Todo mundo cai nele.")
    # trilha do jogador (pegadas em tracejado)
    tracejado(d, [(600, 740), (640, 660), (700, 600), (760, 560)], larg=3)
    # vida: "linha de vida" a nanquim, com borrão de tinta no fim
    x, y = 40, H - 80
    d.text((x, y - 26), "Vida", font=F(ITALICA_B, 22), fill=tin)
    d.rectangle([x, y, x + 300, y + 16], outline=tin, width=2)
    for k in range(0, 220, 4):
        d.line([(x + k, y + 16), (x + k + 10, y)], fill=(150, 40, 30), width=2)
    d.ellipse([x + 214, y - 4, x + 232, y + 20], fill=(150, 40, 30, 200))
    # missão: bilhete preso com alfinete
    bx, by = W - 340, 170
    d.polygon([(bx, by), (bx + 300, by + 8), (bx + 296, by + 150), (bx - 6, by + 140)], fill=(240, 228, 196, 240), outline=tin)
    d.ellipse([bx + 140, by - 6, bx + 156, by + 10], fill=(150, 40, 30), outline=tin)
    d.text((bx + 18, by + 22), "Missão", font=F(ITALICA_B, 24), fill=tin)
    d.text((bx + 18, by + 58), "Fale com a Velha do Farol", font=F(ITALICA, 20), fill=tin)
    d.text((bx + 18, by + 86), "e descubra quem te puxou", font=F(ITALICA, 20), fill=tin)
    d.text((bx + 18, by + 112), "da água.", font=F(ITALICA, 20), fill=tin)
    # minimapa: canto rasgado de carta com rosa dos ventos
    mx, my = W - 150, H - 150
    d.ellipse([mx - 110, my - 110, mx + 110, my + 110], fill=(236, 222, 186, 235), outline=tin, width=3)
    rosa_dos_ventos(d, mx, my, 50)
    d.text((mx, my + 92), "Porto dos Caídos", font=F(ITALICA, 16), fill=tin, anchor="mm")
    # nome do lugar como letreiro de carta
    d.rectangle([24, 156, 420, 254], fill=(240, 228, 196, 225), outline=tin, width=2)
    d.text((40, 160), "Porto dos Caídos", font=F(ITALICA_B, 44), fill=tin)
    d.line([(40, 214), (380, 214)], fill=tin, width=2)
    d.text((40, 222), "capítulo I · nível 1–10", font=F(ITALICA, 20), fill=(110, 80, 50))
    d.text((W - 20, H - 16), "Prévia da direção de arte (não é print do Roblox)", font=F(ITALICA, 14), fill=(90, 70, 50), anchor="rd")
    img.convert("RGB").save(os.path.join(SAI, "2_vista_do_jogo.jpg"), quality=90)
    print("ok vista do jogo", flush=True)
    return c


# ------------------------------------------------------------------ 3. o mundo sendo desenhado (revelar ao explorar)


def revelacao(c):
    H, W = c.H, c.W
    quadros = []
    rotulos = ["1 · ainda não visto: esboço a lápis", "2 · você chega: o nanquim espalha", "3 · explorado: nanquim e aquarela"]
    cx, cy = W * 0.45, H * 0.75
    for k, raio in enumerate((0, 420, 2000)):
        manchas = (c.ruido(16, 31) - 0.5) * 140
        rev = np.clip((raio - np.hypot(c.X - cx, c.Y - cy) + manchas) / 40, 0, 1)
        img = para_img(carta_3d(c, revelado=rev)).convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        if k == 1:  # respingos na frente da tinta
            rr = np.random.default_rng(4)
            for _ in range(60):
                a = rr.random() * math.tau
                r = raio + rr.normal(0, 30)
                x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
                s = rr.random() * 5 + 1
                d.ellipse([x - s, y - s, x + s, y + s], fill=(60, 38, 20, 200))
        d.rectangle([0, H - 60, W, H], fill=(240, 228, 196, 235))
        d.text((24, H - 30), rotulos[k], font=F(ITALICA_B, 30), fill=(60, 38, 20), anchor="lm")
        quadros.append(img.convert("RGB"))
    folha = Image.new("RGB", (W, H * 3))
    for k, q in enumerate(quadros):
        folha.paste(q, (0, k * H))
    folha = folha.resize((W * 2 // 3, H * 2), Image.LANCZOS)
    folha.save(os.path.join(SAI, "3_mundo_sendo_desenhado.jpg"), quality=88)
    print("ok revelação", flush=True)


# ------------------------------------------------------------------ 4. abertura de capítulo (página do diário)


def abertura_capitulo(c):
    W, H = 1600, 1000
    pg = Image.new("RGB", (W, H))
    fundo = papel(type("C", (), dict(H=H, W=W, X=np.mgrid[0:H, 0:W][1].astype(np.float32), Y=np.mgrid[0:H, 0:W][0].astype(np.float32),
                                     ruido=lambda s, e, sem: Camadas.ruido(s, e, sem)))(), envelhecer=1.3)
    pg = para_img(fundo).convert("RGBA")
    d = ImageDraw.Draw(pg, "RGBA")
    tin = (60, 38, 20)
    # lombada do caderno
    d.rectangle([W / 2 - 6, 0, W / 2 + 6, H], fill=(150, 125, 90, 120))
    for k in range(30):
        d.line([(W / 2 - 40 + k, 0), (W / 2 - 40 + k, H)], fill=(80, 60, 40, int(3 * (30 - abs(k - 15)) / 3)))
    # página esquerda: ilustração (a vista do porto em gravura, sem aquarela)
    ilu = para_img(carta_3d(c, 0.5)).resize((660, 412), Image.LANCZOS)
    pg.paste(ilu, (70, 150))
    d.rectangle([70, 150, 730, 562], outline=tin, width=3)
    d.text((400, 600), "fig. 1 — o Porto, visto da praia, na manhã em que você caiu", font=F(ITALICA, 20), fill=tin, anchor="mm")
    d.text((400, 690), "O Porto foi feito de cascos de navios que despencaram", font=F(ITALICA, 22), fill=tin, anchor="mm")
    d.text((400, 722), "dos mares de cima. Virados de boca para baixo,", font=F(ITALICA, 22), fill=tin, anchor="mm")
    d.text((400, 754), "viraram casas. Quem cai, fica. Quase sempre.", font=F(ITALICA, 22), fill=tin, anchor="mm")
    # página direita: título do capítulo
    d.text((1200, 230), "Capítulo I", font=F(ITALICA, 44), fill=(130, 90, 55), anchor="mm")
    d.text((1200, 320), "O Porto dos Caídos", font=F(ITALICA_B, 64), fill=tin, anchor="mm")
    d.line([(950, 380), (1450, 380)], fill=tin, width=2)
    d.ellipse([1194, 374, 1206, 386], fill=VERMELHO)
    texto = ["Antes da Grande Quebra, o mar era um só.",
             "Depois dela, virou degraus — um em cima do outro,",
             "ligados por cascatas do tamanho de montanhas.",
             "",
             "Você está no último degrau. No Fundo.",
             "E a única saída é para cima."]
    for k, linha in enumerate(texto):
        d.text((1200, 450 + k * 40), linha, font=F(ITALICA, 26), fill=tin, anchor="mm")
    # capitular decorada e selo de lacre
    d.ellipse([1340, 800, 1440, 900], fill=(150, 40, 30), outline=(110, 25, 20), width=4)
    d.text((1390, 850), "S", font=F(ITALICA_B, 54), fill=(240, 200, 170), anchor="mm")
    d.text((1200, 940), "toque para virar a página", font=F(ITALICA, 20), fill=(130, 100, 70), anchor="mm")
    navio(d, 1050, 860, 2.0)
    d.text((24, H - 14), "Prévia da direção de arte (não é print do Roblox)", font=F(ITALICA, 14), fill=(90, 70, 50), anchor="ld")
    pg.convert("RGB").save(os.path.join(SAI, "4_abertura_de_capitulo.jpg"), quality=90)
    print("ok abertura", flush=True)


carta_de_cima()
cam = vista_do_jogo()
revelacao(cam)
abertura_capitulo(cam)
