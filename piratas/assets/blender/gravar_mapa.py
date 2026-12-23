"""Prévia da ilha Sucata inteira com a gravura (Carta Náutica), feita sobre o render.

O mapa ainda é rascunho: as malhas dele são grandes demais para assar textura (400 mil faces).
Quando cada estrutura entrar no mapa, ela já vem assada por gravar_estruturas.py. Aqui a mesma
receita (papel + aquarela + hachura pela posição no mundo + nanquim) é montada em cima de passes
do render, pixel a pixel, para mostrar como a ilha vai ficar.

Uso:  <python com bpy> gravar_mapa.py [--so=01,03]
Saída: docs/mockups/gravura/mapa_<nome>.jpg
"""
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
ARGS = list(sys.argv)
import gravura_teste as gt  # noqa: E402
import gravar_estruturas as ge  # noqa: E402

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

gs = gt.gs
PREVIA = ge.PREVIA
TMP = os.path.join(os.environ.get("TMPDIR", "/tmp"), "gravura_mapa")
RES = (1600, 1000)


def P(n, dx=0, dy=0, z=0):
    r = gs.REGIOES[n]
    return (r["x"] + dx, -r["z"] + dy, z)


FOTOS = [
    ("01_vista_de_cima", (0, 80, 6000), (0, 81, 0), dict(orto=2900, res=(1600, 1340))),
    ("02_visao_geral", (1000, -2350, 1250), (0, 200, 120), dict(lente=30)),
    ("03_porto", P("porto", 190, -250, 70), P("porto", -10, 30, 12), dict(lente=30)),
    ("04_praia", P("praia", -200, -260, 70), P("praia", 30, 30, 15), dict(lente=30)),
    ("05_mata", P("mata", 300, -300, 220), P("mata", 0, 40, 50), dict(lente=30)),
    ("06_cidade", P("cidade", -330, -300, 150), P("cidade", 30, 10, 10), dict(lente=30)),
    ("07_espinhaco", P("espinhaco", 520, -700, 330), P("espinhaco", 0, 0, 200), dict(lente=30)),
    ("08_pe_da_cascata", P("pe", -420, -620, 180), P("pe", 60, 160, 300), dict(lente=24)),
]


def mat_passe(modo):
    m = bpy.data.materials.new(f"passe_{modo}")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    if modo == "cor":
        a = nt.nodes.new("ShaderNodeVertexColor")
        a.layer_name = "Col"
        nt.links.new(a.outputs["Color"], em.inputs["Color"])
    elif modo in ("posicao", "normal"):
        g = nt.nodes.new("ShaderNodeNewGeometry")
        nt.links.new(g.outputs["Position" if modo == "posicao" else "Normal"], em.inputs["Color"])
    elif modo == "ao":
        a = nt.nodes.new("ShaderNodeAmbientOcclusion")
        a.inputs["Distance"].default_value = 12.0
        nt.links.new(a.outputs["AO"], em.inputs["Color"])
    else:  # luz: difuso branco
        d = nt.nodes.new("ShaderNodeBsdfDiffuse")
        d.inputs["Color"].default_value = (0.8, 0.8, 0.8, 1)
        nt.links.new(d.outputs["BSDF"], out.inputs["Surface"])
    return m


def preparar():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(AQUI, "sucata.blend"))
    c = bpy.context.scene
    for o in list(c.objects):
        if o.type in ("LIGHT", "CAMERA") or o.name in ("Neblina",):
            bpy.data.objects.remove(o, do_unlink=True)
    mar = bpy.data.objects.get("Mar")
    if mar and "Col" not in mar.data.color_attributes:  # o mar não tem cor de vértice: ganha a dele
        at = mar.data.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        for d in at.data:
            d.color = (0.10, 0.45, 0.60, 1)
    c.render.engine = "CYCLES"
    c.cycles.device = "CPU"
    c.cycles.use_denoising = False
    c.view_settings.view_transform = "Standard"
    c.render.film_transparent = True
    c.render.image_settings.file_format = "OPEN_EXR"
    c.render.image_settings.color_depth = "32"
    w = bpy.data.worlds.new("Ceu")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    c.world = w
    sol = bpy.data.objects.new("Sol", bpy.data.lights.new("Sol", "SUN"))
    sol.data.energy = 3.0
    sol.data.angle = math.radians(3)
    sol.rotation_euler = (math.radians(48), math.radians(8), math.radians(210))
    c.collection.objects.link(sol)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.clip_end = 30000
    c.collection.objects.link(cam)
    c.camera = cam
    return c, cam, sol


def passe(c, modo, nome, amostras, sombra=True, sol=None):
    c.view_layers[0].material_override = mat_passe(modo)
    c.cycles.samples = amostras
    sol.data.use_shadow = sombra
    caminho = os.path.join(TMP, f"{nome}_{modo}{'' if sombra else '_sem'}.exr")
    c.render.filepath = caminho
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(caminho)
    w, h = img.size
    px = np.array(img.pixels[:], np.float32).reshape(h, w, 4)[::-1]  # de cima para baixo
    bpy.data.images.remove(img)
    return px


def borda(dist, nrm, cobre):
    """Nanquim onde a profundidade pula ou a normal vira (contorno em tela, ~1,5 px)."""
    def dif(a, eixo):
        d = np.zeros_like(a)
        if eixo == 0:
            d[1:] = np.abs(a[1:] - a[:-1])
        else:
            d[:, 1:] = np.abs(a[:, 1:] - a[:, :-1])
        return d
    rel = np.maximum(dif(dist, 0), dif(dist, 1)) / np.maximum(dist, 1)
    nd = np.maximum(dif(nrm[..., 0], 0) + dif(nrm[..., 1], 0) + dif(nrm[..., 2], 0),
                    dif(nrm[..., 0], 1) + dif(nrm[..., 1], 1) + dif(nrm[..., 2], 1))
    tinta = np.clip((rel - 0.025) * 30, 0, 1) + np.clip((nd - 0.6) * 1.5, 0, 1) * 0.7
    cob = cobre.astype(np.float32)
    tinta = np.maximum(tinta, np.clip(np.maximum(dif(cob, 0), dif(cob, 1)), 0, 1))
    # engrossa um pouco (máximo de 3x3)
    t = tinta.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            t = np.maximum(t, np.roll(np.roll(tinta, dy, 0), dx, 1) * 0.55)
    return np.clip(t, 0, 1)


def compor(p, cam_loc, studs_por_px):
    cobre = p["cor"][..., 3] > 0.5
    pos = p["posicao"][..., :3]
    dist = np.linalg.norm(pos - np.array(cam_loc)[None, None], axis=-1)
    dist[~cobre] = 1e6
    h, w = cobre.shape
    lin = np.clip(p["cor"][..., :3], 0, 1)
    cor = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    cinza = cor.mean(-1, keepdims=True)
    agua = np.clip(1 - (1 - (cor + (cinza - cor) * 0.25)) * 0.9, 0, 1)
    rr = max(h, w)
    papel = gt.PAPEL * (0.94 + 0.06 * gt.ruido_uv(rr, 3, 1)[:h, :w] + 0.05 * gt.ruido_uv(rr, 90, 2)[:h, :w])[..., None]
    mancha = 0.86 + 0.14 * gt.ruido_uv(rr, 40, 3)[:h, :w]
    colorido = papel * (1 - 0.62 * (1 - agua) * mancha[..., None])
    luz_sem = p["luz_sem"][..., :3].mean(-1)
    luz_com = p["luz"][..., :3].mean(-1)
    sombra = np.clip(luz_com / np.maximum(luz_sem, 1e-4), 0, 1)
    ao = np.clip(p["ao"][..., :3].mean(-1) * 1.1 + 0.05, 0, 1)
    luzn = np.clip(luz_sem / max(np.percentile(luz_sem[cobre], 92), 1e-3), 0, 1)
    tom = np.clip((1 - luzn) * 0.75 + (1 - ao) * 0.35 - 0.12, 0, 1)
    tom = np.maximum(tom, (1 - sombra) * 0.55)  # a sombra do sol vira hachura no mapa (prévia parada)
    # hachura em faixas de passo (1, 2, 4... studs), escolhidas pela distância: ~7 px por linha
    px_stud = dist * studs_por_px
    nivel = np.clip(np.round(np.log2(np.maximum(px_stud * 7, 0.9) / 0.9)), 0, 7)
    hach = np.zeros((h, w), bool)
    for n in range(8):
        sel = (nivel == n) & cobre
        if not sel.any():
            continue
        k = 2 * math.pi / (0.9 * 2 ** n)
        q = pos[sel]
        l1 = np.sin((q[:, 0] + q[:, 1] + q[:, 2] * 0.6) * k * 0.707)
        l2 = np.sin((q[:, 0] - q[:, 1] + q[:, 2] * 0.6) * k * 0.707)
        l3 = np.sin(q[:, 2] * k)
        t = tom[sel]
        c1, c2, c3 = np.clip((t - 0.25) * 0.4, 0, 0.13), np.clip((t - 0.5) * 0.4, 0, 0.1), np.clip((t - 0.7) * 0.4, 0, 0.07)
        hach[sel] = (np.maximum.reduce([l1 > 1 - 2 * c1, l2 > 1 - 2 * c2, l3 > 1 - 2 * c3]) & (t > 0.25))
    # o mar: papel azulado com linhas paralelas (como as cartas antigas), mais fracas longe
    mar = cobre & (np.abs(pos[..., 2] - gs.AGUA) < 0.3)
    passo_mar = 6.0 * 2 ** np.clip(np.round(np.log2(np.maximum(px_stud * 7, 6) / 6)), 0, 7)
    ondas = (np.sin(pos[..., 1] * 2 * math.pi / passo_mar + np.sin(pos[..., 0] * 0.01) * 2) > 0.93) & mar
    nanquim = borda(dist, p["normal"][..., :3], cobre)
    vinco = np.clip((0.3 - ao) * 3.5, 0, 1)
    tinta = np.clip(np.maximum.reduce([hach * 0.7, vinco * 0.7, nanquim * 0.95, ondas * 0.35]), 0, 1)
    out = colorido + (gt.TINTA - colorido) * tinta[..., None] * 0.85
    out *= (0.8 + 0.2 * sombra)[..., None]
    out[~cobre] = papel[~cobre]
    # vinheta de papel envelhecido nas bordas
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    out *= (1 - 0.18 * np.clip(r - 0.75, 0, 1))[..., None]
    return np.clip(out, 0, 1)


def salvar(arr, caminho):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(os.path.basename(caminho), w, h)
    img.pixels = np.concatenate([arr, np.ones((h, w, 1), np.float32)], -1)[::-1].ravel()
    img.filepath_raw = caminho
    img.file_format = "JPEG"
    img.save()


def main():
    so = None
    for a in ARGS:
        if a.startswith("--so="):
            so = a.split("=", 1)[1].split(",")
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(PREVIA, exist_ok=True)
    c, cam, sol = preparar()
    for nome, de, para, op in FOTOS:
        if so and not any(s in nome for s in so):
            continue
        res = op.get("res", RES)
        c.render.resolution_x, c.render.resolution_y = res
        cam.location = de
        cam.rotation_euler = (Vector(para) - Vector(de)).to_track_quat("-Z", "Y").to_euler()
        if op.get("orto"):
            cam.data.type, cam.data.ortho_scale = "ORTHO", op["orto"]
            studs_por_px = None
        else:
            cam.data.type, cam.data.lens = "PERSP", op["lente"]
            studs_por_px = 36.0 / op["lente"] / res[0]  # studs por pixel a 1 stud de distância
        p = {}
        for modo, am in (("cor", 1), ("posicao", 1), ("normal", 1), ("ao", 16)):
            p[modo] = passe(c, modo, nome, am, sol=sol)
        p["luz"] = passe(c, "luz", nome, 16, sombra=True, sol=sol)
        p["luz_sem"] = passe(c, "luz", nome, 16, sombra=False, sol=sol)
        if studs_por_px is None:  # ortográfica: passo fixo pela escala
            dist_ref = np.linalg.norm(p["posicao"][..., :3] - np.array(de)[None, None], axis=-1)
            studs_por_px = (op["orto"] / res[0]) / np.maximum(dist_ref, 1)
        out = compor(p, de, studs_por_px)
        salvar(out, os.path.join(PREVIA, f"mapa_{nome}.jpg"))
        print("render:", nome, flush=True)


if __name__ == "__main__":
    main()
