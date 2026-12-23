"""Teste da gravura (Carta Náutica) em 4 peças do Porto, com a textura assada para o Roblox.

Uso: <python com bpy> gravura_teste.py
Saída em piratas/assets/roblox/gravura_teste/:
  <peca>.fbx  com 3 malhas: <Peca>_Pintado, <Peca>_Esboco (mesma forma, textura a lápis) e
              <Peca>_Contorno (casca invertida escura, sem textura)
  <peca>_pintado.png, <peca>_esboco.png  (as texturas, também embutidas no FBX)
e prévias em piratas/docs/mockups/gravura_teste/.

Como a textura é feita (tudo assado do Blender, porque o Roblox não aceita shader próprio):
  1. desdobra a UV de cada peça;
  2. assa 4 camadas na UV: cor do vértice, luz difusa do sol, oclusão (AO) e posição no mundo;
  3. em numpy, monta o papel + aquarela + hachura. A hachura é calculada pela posição no mundo,
     então as linhas continuam certas através das costuras da UV.
"""
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.argv = [sys.argv[0]]  # gerar_sucata lê sys.argv
import gerar_sucata as gs  # noqa: E402  (traz bpy, bmesh, kit e as peças)

import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

kit = gs.kit
gs.chao = lambda x, y: 0.0  # as peças nascem no chão plano, na origem
RAIZ = os.path.dirname(os.path.dirname(AQUI))
SAIDA = os.path.join(RAIZ, "assets", "roblox", "gravura_teste")
PREVIA = os.path.join(RAIZ, "docs", "mockups", "gravura_teste")
os.makedirs(SAIDA, exist_ok=True)
os.makedirs(PREVIA, exist_ok=True)

PAPEL = np.array([0.93, 0.86, 0.70])
TINTA = np.array([0.24, 0.15, 0.08])
LAPIS = np.array([0.46, 0.43, 0.40])
PALETA = {  # aquarela: a cor do vértice puxa para o tom mais próximo
    "mato": (0.66, 0.76, 0.48), "madeira": (0.72, 0.52, 0.36), "madeira_clara": (0.84, 0.66, 0.46),
    "pedra": (0.74, 0.72, 0.66), "areia": (0.92, 0.80, 0.56), "ferro": (0.52, 0.50, 0.50),
    "terra": (0.80, 0.62, 0.44), "tronco": (0.62, 0.48, 0.36),
}
PAL = np.array(list(PALETA.values()))
REF = np.array([gs.GRAMA_MATA, gs.MADEIRA, gs.MADEIRA_CLARA, gs.ROCHA, gs.AREIA, gs.FERRO, gs.TERRA, (0.36, 0.26, 0.18)])


AMOSTRAS = 24  # amostras do bake de luz e de AO


def limpar_cena():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


# ------------------------------------------------------------------ as 4 peças


def peca_casa():
    bm = kit.novo_bm()
    L, W, H = 44, 17, 12.5
    gs.por(bm, gs.casco_virado(L, W, H, gs.MADEIRA), gs.T((0, 0, -1.5)))
    gs.por(bm, kit.bloco(L * 0.9, 1.6, 2.0, gs.rng, gs.MADEIRA_CLARA, chanfro=0.3), gs.T((0, 0, H - 1.5)))
    gs.por(bm, kit.bloco(4.5, 1.2, 7.5, gs.rng, (0.18, 0.12, 0.08), chanfro=0.2), gs.T((0, -W * 0.48, 2.3)))
    for sx in (-L * 0.25, L * 0.25):
        gs.por(bm, kit.torno([(1.4, 0), (1.4, 0.6)], 10, (0.95, 0.80, 0.40), gs.rng, tinta=1.0), gs.T((sx, -W * 0.46, 5)) @ gs.R(90, "X"))
    gs.por(bm, kit.torno([(1.3, 0), (1.1, 8), (1.6, 8), (1.6, 9.5)], 8, gs.FERRO, gs.rng), gs.T((L * 0.2, W * 0.1, H * 0.9 - 1.5)))
    return bm


def peca_arvore():
    bm = kit.novo_bm()
    gs.arvore(bm, Vector((0, 0)), 58)
    return bm


def peca_rocha():
    bm = kit.novo_bm()
    gs.por(bm, kit.fazer_rocha(4242, 16), gs.T((0, 0, -1)) @ gs.S(1, 1, 0.85))
    return bm


def peca_chao():
    """Placa de chão do Porto (64 x 64 studs): grama, uma trilha de terra e a beira de areia."""
    bm = kit.novo_bm()
    camada = bm.loops.layers.color["Col"]
    n, t = 16, 64
    vs = {}
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = i / n * t - t / 2, j / n * t - t / 2
            z = math.sin(x * 0.15) * 0.6 + math.cos(y * 0.11) * 0.5 if 0 < i < n and 0 < j < n else 0
            vs[i, j] = bm.verts.new((x + (gs.rng.uniform(-1, 1) if 0 < i < n else 0), y + (gs.rng.uniform(-1, 1) if 0 < j < n else 0), z))
    for j in range(n):
        for i in range(n):
            f = bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
            c = f.calc_center_median()
            if c.y < -18:
                cor = gs.AREIA
            elif abs(c.x - math.sin(c.y * 0.08) * 8) < 5:
                cor = gs.TERRA
            else:
                cor = gs.GRAMA if (i + j) % 3 else gs.GRAMA_CLARA
            for lp in f.loops:
                lp[camada] = (*cor, 1.0)
    return bm


PECAS = [("casa", "CasaDeCasco", peca_casa, 1024), ("arvore", "Arvore", peca_arvore, 1024),
         ("rocha", "Rocha", peca_rocha, 512), ("chao", "ChaoDoPorto", peca_chao, 1024)]


# ------------------------------------------------------------------ assar


def objeto_de(bm, nome):
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    # normais para fora (o Roblox esconde a face de trás; normal invertida some)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.001)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    malha = bpy.data.meshes.new(nome)
    bm.to_mesh(malha)
    bm.free()
    obj = bpy.data.objects.new(nome, malha)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def desdobrar(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")


def material_assar(nome, imagem, modo):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    saida = nt.nodes.new("ShaderNodeOutputMaterial")
    alvo = nt.nodes.new("ShaderNodeTexImage")
    alvo.image = imagem
    if modo == "cor":
        a = nt.nodes.new("ShaderNodeVertexColor")
        a.layer_name = "Col"
        em = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(a.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs["Emission"], saida.inputs["Surface"])
    elif modo == "posicao":
        g = nt.nodes.new("ShaderNodeNewGeometry")
        v = nt.nodes.new("ShaderNodeVectorMath")
        v.operation = "MULTIPLY_ADD"
        v.inputs[1].default_value = (1 / 800, 1 / 800, 1 / 800)
        v.inputs[2].default_value = (0.5, 0.5, 0.5)
        nt.links.new(g.outputs["Position"], v.inputs[0])
        em = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(v.outputs["Vector"], em.inputs["Color"])
        nt.links.new(em.outputs["Emission"], saida.inputs["Surface"])
    else:
        d = nt.nodes.new("ShaderNodeBsdfDiffuse")
        d.inputs["Color"].default_value = (0.8, 0.8, 0.8, 1)
        nt.links.new(d.outputs["BSDF"], saida.inputs["Surface"])
    nt.nodes.active = alvo
    alvo.select = True
    return m


def assar(obj, res):
    c = bpy.context.scene
    c.render.engine = "CYCLES"
    c.cycles.device = "CPU"
    c.render.bake.margin = 3
    camadas = {}
    for modo, tipo, amostras in (("cor", "EMIT", 1), ("posicao", "EMIT", 1), ("luz", "DIFFUSE", AMOSTRAS), ("ao", "AO", AMOSTRAS)):
        img = bpy.data.images.new(f"{obj.name}_{modo}", res, res, alpha=True, float_buffer=True)
        img.pixels = np.zeros(res * res * 4, np.float32)  # alfa 0 onde a UV não cobre
        obj.data.materials.clear()
        obj.data.materials.append(material_assar(f"assar_{modo}", img, modo))
        c.cycles.samples = amostras
        if tipo == "DIFFUSE":
            bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"})
        else:
            bpy.ops.object.bake(type=tipo)
        px = np.array(img.pixels[:], dtype=np.float32).reshape(res, res, 4)
        camadas[modo] = px[..., :3]
        if modo == "cor":
            camadas["cobre"] = px[..., 3] > 0.5
    return camadas


# ------------------------------------------------------------------ montar a gravura


def ruido_uv(res, escala, sem):
    r = np.random.default_rng(sem).random((res // escala + 3, res // escala + 3)).astype(np.float32)
    y = np.linspace(0, res // escala + 1, res)
    i0 = np.floor(y).astype(int)
    f = (y - i0)[:, None]
    lin = r[i0] * (1 - f) + r[i0 + 1] * f
    g = (y - i0)[None, :]
    return lin[:, i0] * (1 - g) + lin[:, i0 + 1] * g


def gravura(cam, res, esboco=False, passo=0.9):
    lin = np.clip(cam["cor"], 0, 1)
    cor = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)  # assado em linear -> sRGB
    pos, luz, ao = (cam["posicao"] - 0.5) * 800, cam["luz"].mean(-1), cam["ao"].mean(-1)
    papel = PAPEL * (0.93 + 0.08 * ruido_uv(res, 4, 1) + 0.04 * ruido_uv(res, 64, 2))[..., None]
    # aquarela: tom da paleta mais próximo da cor do vértice
    idx = np.argmin(((cor[..., None, :] - REF[None, None]) ** 2).sum(-1), -1)
    aguada = PAL[idx]
    mancha = 0.85 + 0.15 * ruido_uv(res, 16, 3)
    # aquarela é leve: o papel continua aparecendo por baixo
    colorido = papel * (1 - 0.55 * (1 - aguada) * mancha[..., None])
    # tom de sombra -> hachura pela posição no mundo (passo de ~0.9 stud); face no sol fica limpa
    luzn = np.clip(luz / max(np.percentile(luz[cam["cobre"]], 95), 1e-3), 0, 1)
    tom = np.clip((1 - luzn) * 0.65 + (1 - ao) * 0.45, 0, 1)
    k = 2 * math.pi / passo
    l1 = np.sin((pos[..., 0] + pos[..., 1] + pos[..., 2] * 0.6) * k * 0.707)
    l2 = np.sin((pos[..., 0] - pos[..., 1] + pos[..., 2] * 0.6) * k * 0.707)
    l3 = np.sin(pos[..., 2] * k)
    c1 = np.clip((tom - 0.2) * 0.5, 0, 0.17)
    c2 = np.clip((tom - 0.45) * 0.5, 0, 0.12)
    c3 = np.clip((tom - 0.62) * 0.5, 0, 0.08)
    hach = np.maximum.reduce([l1 > 1 - 2 * c1, l2 > 1 - 2 * c2, l3 > 1 - 2 * c3]) & (tom > 0.2)
    vinco = np.clip((0.55 - ao) * 4, 0, 1)  # dobras e encontros ficam em nanquim
    if esboco:
        tinta = np.clip(vinco * 0.8 + hach * (tom > 0.4) * 0.45, 0, 1) * (ruido_uv(res, 2, 4) > 0.3)
        out = papel + (LAPIS - papel) * tinta[..., None] * 0.6
    else:
        tinta = np.clip(np.maximum(hach * 0.8, vinco), 0, 1)
        out = colorido + (TINTA - colorido) * tinta[..., None] * 0.9
    out[~cam["cobre"]] = PAPEL
    return np.clip(out, 0, 1)


def salvar_png(arr, caminho):
    res = arr.shape[0]
    img = bpy.data.images.new(os.path.basename(caminho), res, res)
    rgba = np.concatenate([arr, np.ones((res, res, 1), np.float32)], -1)
    img.pixels = rgba.ravel()
    img.filepath_raw = caminho
    img.file_format = "PNG"
    img.save()
    return img


def material_final(nome, img):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 1.0
    return m


def espessura_por_ilha(bm, maxima, minima=0.025):
    """Contorno proporcional à finura de cada pedaço solto: corda e letra ganham traço fino, tábua o cheio.

    Volume / área mede a finura (num cilindro dá metade do raio, numa chapa metade da espessura).
    """
    esp, visto = {}, set()
    for v0 in bm.verts:
        if v0 in visto:
            continue
        visto.add(v0)
        pilha, ilha, faces = [v0], [], set()
        while pilha:
            v = pilha.pop()
            ilha.append(v)
            faces.update(v.link_faces)
            for e in v.link_edges:
                o = e.other_vert(v)
                if o not in visto:
                    visto.add(o)
                    pilha.append(o)
        o = v0.co
        vol = abs(sum((f.verts[0].co - o).dot((f.verts[i].co - o).cross(f.verts[i + 1].co - o)) for f in faces for i in range(1, len(f.verts) - 1))) / 6
        t = min(maxima, max(minima, 1.3 * vol / max(sum(f.calc_area() for f in faces), 1e-9)))
        for v in ilha:
            esp[v] = t
    return esp


def contorno(obj, nome, espessura, por_ilha=False):
    """Casca invertida: cópia inflada pela normal, com as faces viradas para dentro."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    esp = espessura_por_ilha(bm, espessura) if por_ilha else {}
    for v in bm.verts:
        v.co += v.normal * esp.get(v, espessura)
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    malha = bpy.data.meshes.new(nome)
    bm.to_mesh(malha)
    bm.free()
    m = bpy.data.materials.new(nome + "_mat")
    m.diffuse_color = (*TINTA, 1)
    # na prévia: a face de trás some (o Roblox faz isso sozinho, com o backface culling)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mixs = nt.nodes.new("ShaderNodeMixShader")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*(TINTA**2.2), 1)  # a prévia é em linear
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(geo.outputs["Backfacing"], mixs.inputs[0])
    nt.links.new(em.outputs["Emission"], mixs.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mixs.inputs[2])
    nt.links.new(mixs.outputs["Shader"], out.inputs["Surface"])
    malha.materials.append(m)
    o = bpy.data.objects.new(nome, malha)
    # a casca não faz sombra nem reflete luz (no Roblox: CastShadow = false)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    bpy.context.scene.collection.objects.link(o)
    return o


def previa(objs, nome, alvo, dist):
    """Render da peça com a luz que vamos usar no Roblox (sol fraco, ambiente alto, fundo de papel)."""
    c = bpy.context.scene
    c.render.engine = "CYCLES"
    c.cycles.samples = 24
    c.cycles.use_denoising = True
    c.view_settings.view_transform = "Standard"
    c.render.resolution_x, c.render.resolution_y = 900, 700
    w = bpy.data.worlds.new("Papel")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*PAPEL, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    c.render.film_transparent = True
    c.world = w
    sol = bpy.data.objects.new("Sol", bpy.data.lights.new("Sol", "SUN"))
    sol.data.energy = 1.6
    sol.rotation_euler = (math.radians(48), math.radians(8), math.radians(210))
    c.collection.objects.link(sol)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.lens = 40
    c.collection.objects.link(cam)
    c.camera = cam
    de = Vector(alvo) + Vector((dist * 0.75, -dist, dist * 0.45))
    cam.location = de
    cam.rotation_euler = (Vector(alvo) - de).to_track_quat("-Z", "Y").to_euler()
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = o not in objs
    c.render.filepath = os.path.join(PREVIA, nome.replace(".jpg", ".png"))
    c.render.image_settings.file_format = "PNG"
    c.render.image_settings.color_mode = "RGBA"
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(sol, do_unlink=True)
    bpy.data.objects.remove(cam, do_unlink=True)


def main():
    limpar_cena()
    # luz para assar a sombra (o mesmo sol das prévias do mapa) e um céu fraco para a luz indireta
    _sol = bpy.data.objects.new("SolAssar", bpy.data.lights.new("SolAssar", "SUN"))
    _sol.data.energy = 3.0
    _sol.rotation_euler = (math.radians(48), math.radians(8), math.radians(210))
    bpy.context.scene.collection.objects.link(_sol)
    _ceu = bpy.data.worlds.new("CeuAssar")
    _ceu.use_nodes = True
    _ceu.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    bpy.context.scene.world = _ceu
    for chave, nome, fazer, res in PECAS:
        obj = objeto_de(fazer(), nome + "_Pintado")
        desdobrar(obj)
        cam = assar(obj, res)
        pint = salvar_png(gravura(cam, res), os.path.join(SAIDA, f"{chave}_pintado.png"))
        esb = salvar_png(gravura(cam, res, esboco=True), os.path.join(SAIDA, f"{chave}_esboco.png"))
        obj.data.materials.clear()
        obj.data.materials.append(material_final(nome + "_Pintado", pint))
        esboco = bpy.data.objects.new(nome + "_Esboco", obj.data.copy())
        esboco.data.materials.clear()
        esboco.data.materials.append(material_final(nome + "_Esboco", esb))
        bpy.context.scene.collection.objects.link(esboco)
        cont = contorno(obj, nome + "_Contorno", 0.35 if chave != "chao" else 0.05)
        bpy.ops.object.select_all(action="DESELECT")
        for o in (obj, esboco, cont):
            o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=os.path.join(SAIDA, f"{chave}.fbx"), use_selection=True, path_mode="COPY",
                                 embed_textures=True, apply_unit_scale=True, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE")
        alvo = (0, 0, 8 if chave in ("casa", "rocha") else (35 if chave == "arvore" else 0))
        dist = {"casa": 55, "arvore": 85, "rocha": 32, "chao": 60}[chave]
        previa([obj, cont], f"{chave}_pintado.jpg", alvo, dist)
        previa([esboco], f"{chave}_esboco.jpg", alvo, dist)
        print("peça pronta:", chave, flush=True)
        for o in (obj, esboco, cont):
            o.hide_render = True


if __name__ == "__main__":
    main()
