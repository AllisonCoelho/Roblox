"""Pranchas da gravura: antes x depois de cada estrutura e as vistas do mapa gravado.

Uso: python3 piratas/docs/mockups/fonte/pranchas_gravura.py [--so=rei,palacio]
Saída: docs/mockups/gravura/prancha_<chave>.jpg, prancha_estruturas.jpg e prancha_mapa.jpg
"""
import json
import os
import sys

from PIL import Image, ImageDraw

from fichas import FONTE, FONTE_T, PAPEL, TINTA, VERMELHO, fonte

AQUI = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.dirname(AQUI)
GRAV = os.path.join(MOCK, "gravura")
ESTR = os.path.join(MOCK, "estruturas")
AVISO = "render do Blender — não é print do Roblox"
FICHAS = json.load(open(os.path.join(ESTR, "fichas.json")))
LOTE2 = ["costelas", "naufragio", "acampamento", "bateria"]
LOTE3 = ["rei", "palacio", "aqueduto", "capela", "arvore"]
ORDEM = ["virado", "popa", "barraco", "farol", "espinhaco", "lagoa"] + LOTE2 + LOTE3


def moldura(o, im, x, y, w, h, legenda=None):
    o.paste(im.resize((w, h)), (x, y))
    d = ImageDraw.Draw(o)
    d.rectangle((x - 2, y - 2, x + w + 1, y + h + 1), outline=TINTA, width=3)
    if legenda:
        d.text((x, y + h + 10), legenda, font=fonte(FONTE_T, 26), fill=TINTA)


def cabecalho(o, titulo, sub=None):
    d = ImageDraw.Draw(o)
    d.text((60, 40), titulo, font=fonte(FONTE, 64), fill=TINTA)
    d.text((o.width - 60, 66), AVISO, font=fonte(FONTE_T, 26), fill=VERMELHO, anchor="ra")
    if sub:
        d.text((60, 118), sub, font=fonte(FONTE_T, 28), fill=TINTA)


def prancha(chave):
    titulo = FICHAS.get(chave, {}).get("titulo", chave)
    chaves = dict.fromkeys(("detalhe", *FICHAS.get(chave, {}).get("nomes_vistas", {}), "dentro"))
    vistas = [v for v in chaves if os.path.exists(os.path.join(GRAV, f"{chave}_{v}.jpg"))]
    alt = 575 if chave in LOTE2 + LOTE3 else 400
    W, H = 2000, 170 + 600 + 70 + (len(vistas) + 1) // 2 * (alt + 65) + 15
    o = Image.new("RGB", (W, H), PAPEL)
    cabecalho(o, titulo, "antes (cor do Blender)  ×  depois (gravura Carta Náutica assada na textura)")
    moldura(o, Image.open(os.path.join(ESTR, f"{chave}_frente.jpg")), 60, 170, 920, 575, "antes")
    moldura(o, Image.open(os.path.join(GRAV, f"{chave}_frente.jpg")), 1020, 170, 920, 575, "depois")
    nomes = {"detalhe": "detalhe", "dentro": "por dentro"}
    nomes.update(FICHAS.get(chave, {}).get("nomes_vistas", {}))
    nomes = {k: v + " (gravura)" for k, v in nomes.items()}
    for i, v in enumerate(vistas):
        moldura(o, Image.open(os.path.join(GRAV, f"{chave}_{v}.jpg")), 60 + i % 2 * 960, 840 + i // 2 * (alt + 65), 920, alt, nomes[v])
    o.save(os.path.join(GRAV, f"prancha_{chave}.jpg"), quality=88)
    print("prancha:", chave)


def prancha_estruturas():
    W, H = 2000, 170 + (len(ORDEM) + 1) // 2 * 560 + 40
    o = Image.new("RGB", (W, H), PAPEL)
    cabecalho(o, "Estruturas com a gravura", "as 3 casas do Porto, os 3 marcos do lote 1, os 4 do lote 2 e os 5 do lote 3")
    for i, chave in enumerate(ORDEM):
        x, y = 60 + (i % 2) * 960, 170 + (i // 2) * 560
        moldura(o, Image.open(os.path.join(GRAV, f"{chave}_frente.jpg")), x, y, 920, 480, FICHAS.get(chave, {}).get("titulo", chave))
    o.save(os.path.join(GRAV, "prancha_estruturas.jpg"), quality=88)


def prancha_mapa():
    vistas = sorted(f for f in os.listdir(GRAV) if f.startswith("mapa_"))
    if not vistas:
        return
    nomes = {"01": "vista de cima", "02": "visão geral", "03": "Porto dos Caídos", "04": "Praia dos Destroços", "05": "Mata Encharcada",
             "06": "Cidade Afogada", "07": "Espinhaço", "08": "Pé da Cascata"}
    resto = [v for v in vistas if not v.startswith("mapa_01")]
    W, H = 2000, 170 + 1130 + 70 + ((len(resto) + 1) // 2) * 560 + 40
    o = Image.new("RGB", (W, H), PAPEL)
    cabecalho(o, "A ilha Sucata em gravura", "prévia: a gravura montada sobre o render do mapa (o mapa ainda é rascunho)")
    y = 170
    if any(v.startswith("mapa_01") for v in vistas):
        im = Image.open(os.path.join(GRAV, "mapa_01_vista_de_cima.jpg"))
        h = 1130
        w = int(im.width * h / im.height)
        moldura(o, im, (W - w) // 2, y, w, h, "vista de cima")
        y += h + 70
    for i, v in enumerate(resto):
        x, yy = 60 + (i % 2) * 960, y + (i // 2) * 560
        moldura(o, Image.open(os.path.join(GRAV, v)), x, yy, 920, 480, nomes.get(v[5:7], v))
    o.save(os.path.join(GRAV, "prancha_mapa.jpg"), quality=88)
    print("prancha: mapa")


if __name__ == "__main__":
    so = [a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")]
    for c in so[0] if so else ORDEM:
        prancha(c)
    prancha_estruturas()
    prancha_mapa()
