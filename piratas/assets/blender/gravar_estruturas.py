"""Aplica a gravura (Carta Náutica) em todas as estruturas aprovadas para modelar à parte.

Lê os .blend que estruturas_porto.py, estruturas_marcos.py e estruturas_lote2.py salvam (estrutura_<chave>.blend),
assa em cada malha a textura de papel + aquarela + hachura (o mesmo método de gravura_teste.py),
faz a casca de contorno a nanquim e exporta para o Roblox.

Uso:  <python com bpy> gravar_estruturas.py [--so=virado,farol,...] [--amostras=16] [--sem-render] [--reusar]
      --reusar: aproveita as texturas já assadas (só refaz contorno, FBX e prévias)

Saída:
  assets/roblox/estruturas_gravura/<chave>.fbx       malhas <Peca>_Pintado, <Peca>_Esboco (só as de fora)
                                                     e <Peca>_Contorno, com as texturas embutidas
  docs/mockups/gravura/<chave>_<vista>.jpg            prévias com a luz do Roblox (render do Blender)
Os vidros e lampiões (malha Vidros) e a água não levam gravura: no Roblox são Neon / Glass / água.
"""
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
ARGS = list(sys.argv)
import gravura_teste as gt  # noqa: E402  (zera sys.argv antes de importar gerar_sucata)
import estruturas_porto as ep  # noqa: E402
import estruturas_marcos as em  # noqa: E402
import estruturas_lote2 as l2  # noqa: E402
import estruturas_lote3 as l3  # noqa: E402

import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402

RAIZ = gt.RAIZ
SAIDA = os.path.join(RAIZ, "assets", "roblox", "estruturas_gravura")
PREVIA = os.path.join(RAIZ, "docs", "mockups", "gravura")
RES = 1024  # o Roblox reduz qualquer textura para no máximo 1024

# chave -> (função que monta a estrutura, peças padrão, vistas para a prévia)
ESTRUTURAS = {c: (f, ("Casco", "Conves", "Interior", "Aderecos")) for c, _t, f in ep.CASAS}
ESTRUTURAS.update({c: (f, None) for c, f in em.MARCOS})
ESTRUTURAS.update({c: (f, None) for c, f in l2.LOTE2})
ESTRUTURAS.update({c: (f, None) for c, f in l3.LOTE3})
DETALHADAS = l2.NOMES + l3.NOMES  # texto e corda finos: contorno por ilha e texturas no cache (ficam embutidas no FBX)
SEM_GRAVURA = ("Vidros", "Agua", "Boneco", "PreviaFundo", "PreviaFumaca", "PreviaAgua")
SO_CHAO = ("Areia", "Terreno", "Fundo")  # chão de apresentação: só a pintura (no mapa quem manda é o terreno da ilha)
SO_DENTRO = ("Interior", "Salao", "Lustre", "Trono", "Retratos")  # peças que só aparecem por dentro: sem esboço (a revelação é de fora)
VIVAS = ("Copa", "CopaMeio", "CopaAlta", "Fruta")  # Árvore Torta: precisa ser vista de longe como mágica
GROSSO = ("Rocha", "RochaAlta", "RochaLeste", "Agulha", "Rochedos", "RochedosFora", "Penhasco", "PenhascoNorte")  # malhas grandes: contorno mais grosso
MEDIO = ("Manto", "Capa", "Bracos", "Cabeca", "Barba", "Coroa", "Cupula", "Alicerce", "Tronco", "Cabos", "Raizes", "Copa", "CopaMeio", "CopaAlta", "Folhagem", "FolhagemMata", "Fachada", "Pilares", "PilaresLeste", "Arcos", "Torre")


def info_de(chave):
    """Remonta a estrutura só em bmesh (rápido) para pegar câmeras e lentes."""
    fazer, nomes = ESTRUTURAS[chave]

    class Pecas(dict):
        def __missing__(self, k):
            self[k] = em.kit.novo_bm()
            return self[k]

    pecas = Pecas({n: em.kit.novo_bm() for n in nomes}) if nomes else Pecas()
    brilho = em.kit.novo_bm()
    info = fazer(pecas, brilho, [])
    for bm in list(pecas.values()) + [brilho]:
        bm.free()
    return info


def area(obj):
    return sum(p.area for p in obj.data.polygons)


def desdobrar(obj):
    """UV com margem pequena (as estruturas têm milhares de ilhas) e a densidade real em pixels por stud."""
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0015, area_weight=1.0)
    bpy.ops.uv.pack_islands(rotate=True, margin=0.0015)
    bpy.ops.object.mode_set(mode="OBJECT")
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.active
    a_uv = a_3d = 0.0
    for f in bm.faces:
        a_3d += f.calc_area()
        p = [l[uv].uv for l in f.loops]
        a_uv += abs(sum(p[i].x * p[i - 1].y - p[i - 1].x * p[i].y for i in range(len(p)))) / 2
    bm.free()
    return a_3d, RES * math.sqrt(a_uv / max(a_3d, 1e-6))


def triangular(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(obj.data)
    bm.free()


def aguada_livre(cam):
    """Aquarela a partir da própria cor do vértice (as estruturas têm cores que a paleta do teste não tem)."""
    lin = np.clip(cam["cor"], 0, 1)
    cor = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    cinza = cor.mean(-1, keepdims=True)
    cor = cor + (cinza - cor) * 0.25  # aquarela é um pouco desbotada
    return np.clip(1 - (1 - cor) * 0.9, 0, 1)


def borrar(x, m, r=3):
    """Média numa janela (2r+1)² só entre os pixels cobertos pela UV (tira o ruído do bake)."""
    def caixa_(a):
        for eixo in (0, 1):
            c = np.cumsum(np.pad(a, [(r + 1, r) if e == eixo else (0, 0) for e in range(2)], mode="edge"), axis=eixo)
            a = (np.take(c, range(2 * r + 1, c.shape[eixo]), axis=eixo) - np.take(c, range(0, c.shape[eixo] - 2 * r - 1), axis=eixo))
        return a
    mf = m.astype(np.float32)
    return caixa_(x * mf) / np.maximum(caixa_(mf), 1e-3)


def mascara_miudos(obj, res, limite=2.6, tabua=9.0):
    """Pixels da UV das ilhas pequenas (letra, pote, vela, prego) e das tábuas finas (placas): nelas a hachura só atrapalha."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.active
    m, visto = np.zeros((res, res), bool), set()
    for v0 in bm.verts:
        if v0 in visto:
            continue
        visto.add(v0)
        pilha, ilha, faces = [v0], [], set()
        while pilha:
            v = pilha.pop()
            ilha.append(v.co)
            faces.update(v.link_faces)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in visto:
                    visto.add(w)
                    pilha.append(w)
        maior = max(max(c[i] for c in ilha) - min(c[i] for c in ilha) for i in range(3))
        if maior > limite:
            if maior > tabua:
                continue
            a_ = sum(f.calc_area() for f in faces)
            o = ilha[0]
            vol = abs(sum((f.verts[0].co - o).dot((f.verts[i].co - o).cross(f.verts[i + 1].co - o)) for f in faces for i in range(1, len(f.verts) - 1))) / 6
            if 2 * vol / max(a_, 1e-6) > 0.36:  # volume / área mede a finura, qualquer que seja a inclinação
                continue
        for f in faces:
            p = [(l[uv].uv.x * res, l[uv].uv.y * res) for l in f.loops]
            for i in range(1, len(p) - 1):
                (ax, ay), (bx, by), (cx, cy) = p[0], p[i], p[i + 1]
                x0, x1 = max(0, int(min(ax, bx, cx)) - 1), min(res, int(max(ax, bx, cx)) + 2)
                y0, y1 = max(0, int(min(ay, by, cy)) - 1), min(res, int(max(ay, by, cy)) + 2)
                if x0 >= x1 or y0 >= y1:
                    continue
                if (x1 - x0) * (y1 - y0) < 40:  # triângulo minúsculo: a caixa inteira
                    m[y0:y1, x0:x1] = True
                    continue
                gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
                d = [(q[0] - r[0]) * (gy - r[1]) - (q[1] - r[1]) * (gx - r[0]) for r, q in (((ax, ay), (bx, by)), ((bx, by), (cx, cy)), ((cx, cy), (ax, ay)))]
                m[y0:y1, x0:x1] |= ((d[0] >= -2) & (d[1] >= -2) & (d[2] >= -2)) | ((d[0] <= 2) & (d[1] <= 2) & (d[2] <= 2))
    bm.free()
    return m


def suavizar(cam):
    m = cam["cobre"]
    for k in ("luz", "ao"):
        canal = borrar(cam[k].mean(-1), m)
        if k == "ao":  # as estruturas têm muita fresta: o AO fica mais claro para a tinta ir só nos vincos fundos
            canal = np.clip(canal * 1.1 + 0.05, 0, 1)
        cam[k] = np.repeat(canal[..., None], 3, -1)
    return cam


def gravura_estrutura(cam, res, esboco, passo, miudos=None, dentro=False, viva=False):
    """Papel + aquarela (cor do vértice) + hachura pela posição no mundo.

    Diferente do teste: a luz assada não tem sombra projetada (no Roblox o sol anda, a sombra é
    dele), a hachura só marca o volume que fica de costas para a luz, e o nanquim dos vincos só
    entra nas dobras fundas (o contorno já desenha as bordas).
    """
    m = cam["cobre"]
    pos, luz, ao = (cam["posicao"] - 0.5) * 800, cam["luz"].mean(-1), cam["ao"].mean(-1)
    papel = gt.PAPEL * (0.94 + 0.06 * gt.ruido_uv(res, 4, 1) + 0.04 * gt.ruido_uv(res, 64, 2))[..., None]
    mancha = 0.88 + 0.12 * gt.ruido_uv(res, 16, 3)
    aguada = aguada_livre(cam)
    colorido = papel * (1 - 0.62 * (1 - aguada) * mancha[..., None])
    if viva:  # o papel amarelo mata o roxo: aqui a tinta é mais carregada e cobre o papel
        media = aguada.mean(-1, keepdims=True)
        forte = np.clip(media + (aguada - media) * 2.0, 0, 1)
        colorido = colorido * 0.25 + forte * (0.86 + 0.14 * mancha[..., None]) * 0.75
    luzn = np.clip(luz / max(np.percentile(luz[m], 92), 1e-3), 0, 1)
    tom = np.clip((1 - luzn) * 0.75 + (1 - ao) * 0.35 - 0.12, 0, 1)
    k = 2 * math.pi / passo
    l1 = np.sin((pos[..., 0] + pos[..., 1] + pos[..., 2] * 0.6) * k * 0.707)
    l2 = np.sin((pos[..., 0] - pos[..., 1] + pos[..., 2] * 0.6) * k * 0.707)
    l3 = np.sin(pos[..., 2] * k)
    c1 = np.clip((tom - 0.25) * 0.4, 0, 0.13)
    c2 = np.clip((tom - 0.5) * 0.4, 0, 0.10)
    c3 = np.clip((tom - 0.7) * 0.4, 0, 0.07)
    hach = np.maximum.reduce([l1 > 1 - 2 * c1, l2 > 1 - 2 * c2, l3 > 1 - 2 * c3]) & (tom > 0.25)
    if miudos is not None:
        hach &= ~miudos
    hach &= aguada.mean(-1) > 0.36  # quadro-negro e ferro já são escuros: riscar por cima só apaga o que está escrito
    forca = 0.42 if dentro else 0.75  # por dentro a luz é pouca e tudo ficaria riscado
    vinco = np.clip((0.32 - ao) * 3.5, 0, 1)
    if esboco:
        tinta = np.clip(vinco * 0.7 + hach * (tom > 0.4) * 0.45, 0, 1) * (gt.ruido_uv(res, 2, 4) > 0.3)
        out = papel + (gt.LAPIS - papel) * tinta[..., None] * 0.6
    else:
        tinta = np.clip(np.maximum(hach * forca, vinco * (0.6 if dentro else 0.8)), 0, 1)
        out = colorido + (gt.TINTA - colorido) * tinta[..., None] * 0.85
    out[~m] = gt.PAPEL
    return np.clip(out, 0, 1)


def salvar_jpg(arr, caminho):
    res = arr.shape[0]
    img = bpy.data.images.new(os.path.basename(caminho), res, res)
    img.pixels = np.concatenate([arr, np.ones((res, res, 1), np.float32)], -1).ravel()
    img.filepath_raw = caminho
    img.file_format = "JPEG"
    bpy.context.scene.render.image_settings.quality = 88
    img.save()
    return img


def gravar(chave, amostras, render, refazer=(), vistas=None):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(AQUI, f"estrutura_{chave}.blend"))
    gt.AMOSTRAS = amostras
    c = bpy.context.scene
    # no lote 2 as texturas vão só dentro do FBX (são ~30 por marco; soltas, dobrariam o repositório)
    pasta = os.path.join(AQUI, "cache_gravura", chave) if chave in DETALHADAS else os.path.join(SAIDA, chave)
    os.makedirs(pasta, exist_ok=True)
    malhas = [o for o in c.objects if o.type == "MESH" and not o.name.endswith(SEM_GRAVURA) and o.name != "Boneco"]
    exportar = []
    for obj in malhas:
        peca = obj.name.split("_")[-1] if obj.name != "Chao" else "Chao"
        triangular(obj)
        a, px_por_stud = desdobrar(obj)
        passo = max(0.9, 7.0 / px_por_stud)  # a hachura precisa de ~7 pixels por linha
        sombras = [(l, l.data.use_shadow) for l in c.objects if l.type == "LIGHT" and l.data.type == "SUN"]
        for l, _ in sombras:
            l.data.use_shadow = False  # só o volume; a sombra no jogo é do sol do Roblox
        prontas = [os.path.join(pasta, f"{peca}_{v}.jpg") for v in ("pintado", "esboco")]
        reusar = ("--reusar" in ARGS or refazer) and os.path.exists(prontas[0]) and peca not in refazer
        miudos = None if reusar or chave not in l3.NOMES else mascara_miudos(obj, RES)
        dentro = chave in l3.NOMES and peca in SO_DENTRO
        viva = chave == "arvore" and peca in VIVAS
        cam = None if reusar else suavizar(gt.assar(obj, RES))
        for l, u in sombras:
            l.data.use_shadow = u
        pint = bpy.data.images.load(prontas[0]) if reusar else salvar_jpg(gravura_estrutura(cam, RES, False, passo, miudos, dentro, viva), os.path.join(pasta, f"{peca}_pintado.jpg"))
        obj.data.materials.clear()
        obj.data.materials.append(gt.material_final(f"{peca}_Pintado", pint))
        base = obj.name
        obj.name = f"{base}_Pintado"
        print(f"{chave}/{peca}: área {a:.0f}, {px_por_stud:.1f} px/stud, passo da hachura {passo:.2f} stud", flush=True)
        if peca == "Chao":
            continue
        grupo = [obj]
        if peca in SO_CHAO:
            exportar.append(obj)
            continue
        if peca not in SO_DENTRO:
            esb = bpy.data.images.load(prontas[1]) if reusar else salvar_jpg(gravura_estrutura(cam, RES, True, passo, miudos, dentro), os.path.join(pasta, f"{peca}_esboco.jpg"))
            e = bpy.data.objects.new(f"{base}_Esboco", obj.data.copy())
            e.data.materials.clear()
            e.data.materials.append(gt.material_final(f"{peca}_Esboco", esb))
            c.collection.objects.link(e)
            e.hide_render = True  # na prévia aparece só a versão pintada
            grupo.append(e)
        grupo.append(gt.contorno(obj, f"{base}_Contorno", 0.3 if peca in GROSSO else 0.18 if peca in MEDIO and chave in l3.NOMES else 0.1, por_ilha=chave in DETALHADAS))
        exportar += grupo
    vidros = [o for o in c.objects if o.type == "MESH" and o.name.endswith("Vidros")]
    bpy.ops.object.select_all(action="DESELECT")
    for o in exportar + vidros:
        o.select_set(True)
    hidden = [o for o in exportar if o.hide_render]
    bpy.ops.export_scene.fbx(filepath=os.path.join(SAIDA, f"{chave}.fbx"), use_selection=True, path_mode="COPY", embed_textures=True,
                             apply_unit_scale=True, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", colors_type="SRGB")
    print(chave, "FBX:", len(exportar + vidros), "malhas", flush=True)
    for o in hidden:
        o.hide_render = True
    if not render:
        return
    # luz parecida com a do Roblox (Future, sol fraco, ambiente alto) e fundo de papel
    w = c.world
    bg = w.node_tree.nodes["Background"]
    brilho_luzes = 2.6 if chave == "palacio" else 1.0  # o salão tem 26 studs de altura
    bg.inputs["Color"].default_value = (*(gt.PAPEL ** 2.2), 1)
    bg.inputs["Strength"].default_value = 1.3
    for o in c.objects:
        if o.type == "LIGHT":
            o.data.energy = 1.1 if o.data.type == "SUN" else 350 * brilho_luzes
    c.cycles.samples = 32
    cam_ob = c.camera
    info = info_de(chave)
    lentes = info.get("lentes", {})
    os.makedirs(PREVIA, exist_ok=True)
    for vista in dict.fromkeys(("frente", "detalhe", *(v for v in info.get("nomes_vistas", {}) if v != "corte"), "dentro")):
        if vista not in info["cam"] or (vistas and vista not in vistas):
            continue
        de, para = info["cam"][vista]
        lente = lentes.get(vista, info.get("lente_detalhe", 45) if vista == "detalhe" else (18 if vista == "dentro" else 32))
        bg.inputs["Strength"].default_value = 0.7 if vista == "dentro" else 1.3
        ep.foto(c, cam_ob, os.path.join(PREVIA, f"{chave}_{vista}.jpg"), de, para, lente=lente)


def main():
    so, amostras, render, refazer, vistas = None, 32, "--sem-render" not in ARGS, (), None
    for a in ARGS:
        if a.startswith("--so="):
            so = a.split("=", 1)[1].split(",")
        if a.startswith("--amostras="):
            amostras = int(a.split("=", 1)[1])
        if a.startswith("--refazer="):  # reassa só estas peças; o resto vem do cache
            refazer = tuple(a.split("=", 1)[1].split(","))
        if a.startswith("--vistas="):
            vistas = a.split("=", 1)[1].split(",")
    os.makedirs(SAIDA, exist_ok=True)
    for chave in ESTRUTURAS:
        if so and chave not in so:
            continue
        gravar(chave, amostras, render, refazer, vistas)


if __name__ == "__main__":
    main()
