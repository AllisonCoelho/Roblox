"""Base do lote 2: importa as ferramentas e define o casco em pé e o mar da prévia."""
import math
import random

import estruturas_marcos as em
import estruturas_porto as ep
from mathutils import Matrix, Vector

import detalhes as dt
from detalhes import *  # noqa: F401,F403
from detalhes import (ALGA, CORDA, CRACA, E, FERRO, FERRUGEM, OURO, QUAD, R, RET, T, Z)  # noqa: F401

gs, kit = ep.gs, ep.kit
rng = random.Random(51)
dt.rng = rng
MAD, MAD_CL, MAD_V, MAD_ESC, MAD_NOVA = ep.MAD, ep.MAD_CL, ep.MAD_V, ep.MAD_ESC, ep.MAD_NOVA
LATAO, ZINCO = ep.LATAO, ep.ZINCO
PANO, PANO_VERM, PANO_AZUL, PAPEL, VIDRO, PEDRA = ep.PANO, ep.PANO_VERM, ep.PANO_AZUL, ep.PAPEL, ep.VIDRO, ep.PEDRA
OSSO, MUSGO, LODO = em.OSSO, em.MUSGO, em.LODO
PEDRA_RUINA, ROCHA, ROCHA_ESC = gs.PEDRA_RUINA, gs.ROCHA, gs.ROCHA_ESC
AREIA, AREIA_MOLHADA = gs.AREIA, gs.AREIA_MOLHADA
FULIGEM = (0.10, 0.09, 0.08)
VIDRO_ACESO = (1.0, 0.80, 0.42)


class Nau:
    """Casco em pé: t = 0 na popa, 1 na proa; th = 0 na quilha, ±th nas bordas (boreste negativo).

    Passa de 90 graus, então as bordas fecham para dentro, como uma caixa torácica.
    """

    def __init__(self, L, W, H, th=2.0, sobe_proa=0.12, sobe_popa=0.14, popa=0.66):
        self.L, self.W, self.H, self.th, self.sp, self.sr, self.popa = L, W, H, th, sobe_proa, sobe_popa, popa

    def afina(self, t):
        if t < 0.45:
            return self.popa + (1 - self.popa) * math.sin(t / 0.45 * math.pi / 2)
        return max(0.0, math.cos((t - 0.45) / 0.55 * math.pi / 2)) ** 0.62

    def fundo(self, t):
        z = 0.0
        if t > 0.78:
            z += ((t - 0.78) / 0.22) ** 2 * 0.30 * self.H
        if t < 0.14:
            z += ((0.14 - t) / 0.14) ** 2 * 0.16 * self.H
        return z

    def borda(self, t):
        return self.H * (1 + (self.sp * ((t - 0.5) * 2) ** 2 if t > 0.5 else self.sr * ((0.5 - t) * 2) ** 2))

    def pt(self, t, th):
        a = abs(th)
        y = math.copysign(math.sin(min(a, math.pi)) ** 0.8 if a > 0 else 0.0, th) * self.W / 2 * self.afina(t)
        f0, f1 = self.fundo(t), self.borda(t)
        return Vector(((t - 0.5) * self.L, y, f0 + (f1 - f0) * (1 - math.cos(a)) / (1 - math.cos(self.th))))

    def normal(self, t, th):
        e = 2e-3
        t = min(max(t, 0.004), 0.97)
        s = 1 if th >= 0 else -1
        if abs(th) < 0.02:
            return Vector((0, 0, -1))
        du = self.pt(t + e, th) - self.pt(t - e, th)
        dv = self.pt(t, th + s * e) - self.pt(t, th - s * e)
        n = du.cross(dv)
        if n.length < 1e-9:
            return Vector((0, s, 0))
        n.normalize()
        ref = Vector((0, s * math.sin(abs(th)), -math.cos(th)))
        return n if n.dot(ref) > 0 else -n

    def ang(self, t, z):
        """Ângulo th na altura z."""
        f = (z - self.fundo(t)) / (self.borda(t) - self.fundo(t))
        return math.acos(max(-1, min(1, 1 - f * (1 - math.cos(self.th)))))

    def meia(self, t, z):
        return abs(self.pt(t, self.ang(t, z)).y)


def mar(p, z, raio=900, cor=(0.24, 0.47, 0.52), n=26):
    """Lâmina d'água da prévia (peça Agua) e o fundo escuro (PreviaFundo, fora do FBX)."""
    vs, fs = [], []
    for i in range(n + 1):
        for j in range(n + 1):
            a, b = i / n * 2 - 1, j / n * 2 - 1
            x, y = math.copysign(abs(a) ** 1.8, a) * raio, math.copysign(abs(b) ** 1.8, b) * raio
            vs.append((x, y, z + 0.12 * math.sin(x * 0.21 + y * 0.13) + 0.08 * math.sin(y * 0.3)))
    w = n + 1
    for i in range(n):
        for j in range(n):
            fs.append((i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1))
    adicionar(p["Agua"], vs, fs, cor, fora=False, topo=0.0)
    r = raio
    adicionar(p["PreviaFundo"], [(-r, -r, z - 12), (r, -r, z - 12), (r, r, z - 12), (-r, r, z - 12)], [(0, 1, 2, 3)], (0.26, 0.44, 0.44), fora=False, topo=0.0)
