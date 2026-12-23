"""Monta as fichas das estruturas (docs/mockups/estruturas/ficha_<casa>.jpg) a partir dos renders.

Uso: python3 piratas/docs/mockups/fonte/fichas.py
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(os.path.dirname(AQUI), "estruturas")
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONTE_T = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
PAPEL = (237, 222, 186)
TINTA = (62, 39, 20)
VERMELHO = (150, 45, 35)


def fonte(caminho, tam):
    try:
        return ImageFont.truetype(caminho, tam)
    except OSError:
        return ImageFont.load_default()


def ficha(chave, info):
    vistas = [v for v in dict.fromkeys(("frente", "tras", "detalhe", *(v for v in info.get("nomes_vistas", {}) if v != "corte"), "dentro", "corte")) if os.path.exists(os.path.join(DIR, f"{chave}_{v}.jpg"))]
    if not vistas:
        print("sem renders:", chave)
        return
    W = 2000
    grande = Image.open(os.path.join(DIR, f"{chave}_{vistas[0]}.jpg")).resize((1300, 812))
    peq = [Image.open(os.path.join(DIR, f"{chave}_{v}.jpg")).resize((600, 375)) for v in vistas[1:]]
    linhas = (len(peq) + 2) // 3
    d0 = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    hist = []
    if info.get("historia"):
        linha = ""
        for p in info["historia"].split():
            if d0.textlength(linha + " " + p, font=fonte(FONTE_T, 30)) > W - 140:
                hist.append(linha.strip())
                linha = ""
            linha += " " + p
        hist.append(linha.strip())
    faixa = (60 + len(hist) * 42 + 20) if hist else 0
    H = 140 + 812 + 40 + faixa + linhas * 430 + 40
    o = Image.new("RGB", (W, H), PAPEL)
    d = ImageDraw.Draw(o)
    if hist:
        yh = 140 + 812 + 30
        d.text((60, yh), "A história", font=fonte(FONTE, 34), fill=VERMELHO)
        for i, l in enumerate(hist):
            d.text((60, yh + 52 + i * 42), l, font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", 30)
                   if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf") else fonte(FONTE_T, 30), fill=TINTA)
    d.text((60, 40), info["titulo"], font=fonte(FONTE, 64), fill=TINTA)
    d.text((W - 60, 66), "render do Blender — não é print do Roblox", font=fonte(FONTE_T, 26), fill=VERMELHO, anchor="ra")
    o.paste(grande, (60, 140))
    d.rectangle((58, 138, 1362, 954), outline=TINTA, width=3)
    x, y = 1400, 160
    texto = [
        ("Medidas", info["medidas"]), ("Acesso" if info.get("historia") else "Porta", info["porta"]), ("Interior", info["interior"]), ("Triângulos", "")]
    for rot, val in texto:
        d.text((x, y), rot, font=fonte(FONTE, 30), fill=VERMELHO)
        y += 42
        palavras, linha = val.split(), ""
        for p in palavras:
            if d.textlength(linha + " " + p, font=fonte(FONTE_T, 26)) > 540:
                d.text((x, y), linha.strip(), font=fonte(FONTE_T, 26), fill=TINTA)
                y += 34
                linha = ""
            linha += " " + p
        if linha.strip():
            d.text((x, y), linha.strip(), font=fonte(FONTE_T, 26), fill=TINTA)
            y += 34
        y += 18
    tris = {k: n for k, n in info["tris"].items() if k != "Agua" and not k.startswith("Previa")}
    if len(tris) > 9:  # lista comprida invadiria a história: mostra só o resumo
        maior = max(tris, key=tris.get)
        tris = {f"{len(tris)} malhas, total": sum(tris.values()), f"maior ({maior})": tris[maior]}
        info = dict(info, tris=tris)
    for nome, n in info["tris"].items():
        limite = " (acima de 20 mil!)" if n > 20000 and "total" not in nome else ""
        d.text((x, y), f"{nome}: " + f"{n:,}".replace(",", ".") + limite, font=fonte(FONTE_T, 26), fill=TINTA)
        y += 34
    for i, (im, v) in enumerate(zip(peq, vistas[1:])):
        px, py = 60 + (i % 3) * 600 + (i % 3) * 40, 140 + 812 + 40 + faixa + (i // 3) * 430
        o.paste(im, (px, py))
        d.rectangle((px - 2, py - 2, px + 602, py + 377), outline=TINTA, width=2)
        nomes = {"tras": "de trás", "detalhe": "detalhe", "dentro": "por dentro (da porta)", "corte": "em corte"}
        nomes.update(info.get("nomes_vistas", {}))
        d.text((px, py + 385), nomes[v],
               font=fonte(FONTE_T, 26), fill=TINTA)
    o.save(os.path.join(DIR, f"ficha_{chave}.jpg"), quality=88)
    print("ficha:", chave)


if __name__ == "__main__":
    fichas = json.load(open(os.path.join(DIR, "fichas.json")))
    for chave, info in fichas.items():
        ficha(chave, info)
