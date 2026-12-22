"""Renderiza as camadas (passes) de uma vista da Sucata para testar estéticas na pós-produção.

Uso: <python com bpy> passes_estetica.py
Precisa de assets/blender/sucata.blend (gerado por gerar_sucata.py). Saída em /tmp ou no 1º argumento:
luz.png (render normal), albedo.png (cor pura), normal.png (normal do mundo), prof.png (distância).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
SAIDA = ARGS[0] if ARGS else "/tmp/passes"
VISTA = ARGS[1] if len(ARGS) > 1 else "porto"  # porto | cima
os.makedirs(SAIDA, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(AQUI, "sucata.blend"))
c = bpy.context.scene
c.render.engine = "CYCLES"
c.view_settings.view_transform = "Standard"
c.render.resolution_x, c.render.resolution_y = (1200, 750) if VISTA == "porto" else (1500, 1256)
c.render.image_settings.file_format = "PNG"

w = bpy.data.worlds.new("Ceu")
w.use_nodes = True
fundo = w.node_tree.nodes["Background"]
c.world = w
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(48), math.radians(8), math.radians(210)))
bpy.context.object.data.energy = 3.6
bpy.context.object.data.angle = math.radians(3)
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.data.clip_end = 30000
cam.data.lens = 30
c.camera = cam
if VISTA == "porto":
    de, para = Vector((-30, -1030, 70)), Vector((-230, -750, 12))
else:
    de, para = Vector((0, 80, 6000)), Vector((0, 81, 0))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2900
cam.location = de
cam.rotation_euler = (para - de).to_track_quat("-Z", "Y").to_euler()


def emissao(nome, montar):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    saida = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(montar(nt), em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], saida.inputs["Surface"])
    return m


def cor(nt):
    a = nt.nodes.new("ShaderNodeVertexColor")
    a.layer_name = "Col"
    return a.outputs["Color"]


def normal(nt):
    g = nt.nodes.new("ShaderNodeNewGeometry")
    v = nt.nodes.new("ShaderNodeVectorMath")
    v.operation = "MULTIPLY_ADD"
    v.inputs[1].default_value = (0.5, 0.5, 0.5)
    v.inputs[2].default_value = (0.5, 0.5, 0.5)
    nt.links.new(g.outputs["Normal"], v.inputs[0])
    return v.outputs["Vector"]


def distancia(nt):
    d = nt.nodes.new("ShaderNodeCameraData")
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = "DIVIDE"
    m.inputs[1].default_value = 3000 if VISTA == "porto" else 7000
    nt.links.new(d.outputs["View Distance"], m.inputs[0])
    return m.outputs["Value"]


def render(nome, amostras, ceu, material=None):
    c.cycles.samples = amostras
    c.cycles.use_denoising = material is None
    fundo.inputs["Color"].default_value = ceu
    fundo.inputs["Strength"].default_value = 0.85 if material is None else 1.0
    c.view_layers[0].material_override = material
    c.render.filepath = os.path.join(SAIDA, nome)
    bpy.ops.render.render(write_still=True)
    print("pass:", nome, flush=True)


render("luz.png", 32, (0.60, 0.80, 0.96, 1))
render("albedo.png", 8, (0.60, 0.80, 0.96, 1), emissao("Albedo", cor))
render("normal.png", 8, (0.5, 0.5, 1.0, 1), emissao("Normal", normal))
render("prof.png", 8, (1, 1, 1, 1), emissao("Prof", distancia))
