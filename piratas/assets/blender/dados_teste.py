"""Gera ferramentas/Estruturas.luau: medidas, luzes e lugar do jogador de cada estrutura, para o teste no Studio.

Uso:  <python com bpy> dados_teste.py     (precisa dos estrutura_<chave>.blend e dos FBX de estruturas_gravura/)
Coordenadas já no eixo do Roblox: (x, y, z) do Blender vira (x, z, -y).
"""
import os
import re

import bpy
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
FBX = os.path.join(RAIZ, "assets", "roblox", "estruturas_gravura")
SAIDA = os.path.join(RAIZ, "ferramentas", "Estruturas.luau")
ORDEM = ["virado", "popa", "barraco", "farol", "espinhaco", "lagoa", "costelas", "naufragio", "acampamento", "bateria",
         "rei", "palacio", "aqueduto", "capela", "arvore"]


def nivel_da_agua(chave):
    """Altura do mar (ou da lagoa) na estrutura; None = não tem água."""
    ob = bpy.data.objects.get(f"{chave}_Agua")
    if not ob:
        return None
    zs = sorted((ob.matrix_world @ v.co).z for v in ob.data.vertices)
    return round(zs[len(zs) // 2], 2)


def v3(v):
    return "{ %g, %g, %g }" % (round(v.x, 2), round(v.z, 2), round(-v.y, 2))


def caixa(objs):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in objs:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            lo, hi = Vector(map(min, lo, w)), Vector(map(max, hi, w))
    return lo, hi


def main():
    linhas = ["--!strict", "-- GERADO por assets/blender/dados_teste.py. Não editar à mão.",
              "-- Medidas em studs, no eixo do Roblox, com a origem da estrutura em (0, 0, 0) e o chão em y = 0.", "",
              "export type Dados = {", "\tchave: string,", "\tprefixo: string, -- começo do nome das MeshParts no FBX", "\ttamanho: { number },",
              "\tcentro: { number }, -- centro da caixa em relação à origem", "\tmalhas: number,", "\tagua: number?, -- altura da água, quando tem",
              "\tjogador: { number }, -- lugar do boneco da ficha", "\tluzes: { { number } },", "}", "", "local lista: { Dados } = {"]
    for chave in ORDEM:
        fbx, blend = os.path.join(FBX, f"{chave}.fbx"), os.path.join(AQUI, f"estrutura_{chave}.blend")
        if not (os.path.exists(fbx) and os.path.exists(blend)):
            print("falta:", chave)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=fbx)
        malhas = [o for o in bpy.data.objects if o.type == "MESH"]
        lo, hi = caixa(malhas)
        prefixo = re.match(r"[^_]+_", malhas[0].name).group(0)
        n = len(malhas)
        bpy.ops.wm.open_mainfile(filepath=blend)
        luzes = [o.location.copy() for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith("Luz")]
        bo = bpy.data.objects.get("Boneco")
        b0, b1 = caixa([bo]) if bo else (Vector((lo.x, 0, 0)),) * 2
        pe = Vector(((b0.x + b1.x) / 2, (b0.y + b1.y) / 2, b0.z))
        agua = nivel_da_agua(chave)
        t, c = hi - lo, (hi + lo) / 2
        linhas += ["\t{", f'\t\tchave = "{chave}",', f'\t\tprefixo = "{prefixo}",', "\t\ttamanho = { %g, %g, %g }," % (round(t.x, 2), round(t.z, 2), round(t.y, 2)),
                   f"\t\tcentro = {v3(c)},", f"\t\tmalhas = {n},", f"\t\tagua = {'nil' if agua is None else '%g' % agua},", f"\t\tjogador = {v3(pe)},"]
        if luzes:
            linhas += ["\t\tluzes = {"] + [f"\t\t\t{v3(l)}," for l in luzes] + ["\t\t},"]
        else:
            linhas.append("\t\tluzes = {},")
        linhas.append("\t},")
        print(chave, n, "malhas", len(luzes), "luzes", flush=True)
    linhas += ["}", "", "return lista", ""]
    open(SAIDA, "w").write("\n".join(linhas))


if __name__ == "__main__":
    main()
