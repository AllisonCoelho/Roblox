"""Gera a grade de profundidade do mar em volta da Sucata a partir do heightmap exportado pelo Blender.

Saídas:
  src/shared/Agua/ProfundidadeSucata.luau  (usada pela água no jogo: cor, espuma da costa, ondas menores no raso)
  docs/mockups/fonte/profundidade.js        (a mesma grade, para a prévia animada)

Heightmap: 1 px = 4 studs, cinza 0..255 = altura -50..450, x Roblox = -1400 + 4*coluna,
z Roblox = -1246 + 4*linha (o eixo y do Blender vira -z no Roblox).
"""
import json
import os

from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PASSO = 16  # studs por célula da grade
H0, H1 = -50.0, 450.0
X0, Z0 = -1400, -1246

im = Image.open(os.path.join(RAIZ, "assets", "roblox", "sucata_heightmap.png")).convert("L")
w, h = im.size
px = im.load()
salto = PASSO // 4
colunas, linhas = w // salto, h // salto
valores, cinza = [], []
for r in range(linhas):
    for c in range(colunas):
        alt = H0 + px[c * salto, r * salto] / 255 * (H1 - H0)
        prof = max(0.0, min(127.0, -alt))  # profundidade em studs (0 = terra ou linha d'água)
        terra = alt > 0.5
        cinza.append(px[c * salto, r * salto])
        valores.append(255 if terra else int(round(prof * 2)))  # 0..254 = profundidade*2, 255 = terra
texto = "".join("%02x" % v for v in valores)

luau = f"""--!strict
-- Gerado por piratas/assets/roblox/gerar_profundidade.py a partir do heightmap da Sucata. Não editar à mão.
-- Grade de {colunas}x{linhas} células de {PASSO} studs. Cada célula: 2 dígitos hex,
-- 00..fe = profundidade*2 (studs), ff = terra.
return {{
	x0 = {X0},
	z0 = {Z0},
	passo = {PASSO},
	colunas = {colunas},
	linhas = {linhas},
	dados = "{texto}",
}}
"""
with open(os.path.join(RAIZ, "src", "shared", "Agua", "ProfundidadeSucata.luau"), "w") as f:
    f.write(luau)
with open(os.path.join(RAIZ, "docs", "mockups", "fonte", "profundidade.js"), "w") as f:
    f.write("// gerado por gerar_profundidade.py\nconst PROF=" + json.dumps(dict(x0=X0, z0=Z0, passo=PASSO, colunas=colunas, linhas=linhas, dados=texto, alt="".join("%02x" % v for v in cinza), h0=H0, h1=H1)) + ";\n")
print("grade", colunas, "x", linhas, "terra:", sum(v == 255 for v in valores))
