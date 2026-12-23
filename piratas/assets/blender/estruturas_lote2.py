"""Marcos do lote 2 (Praia e costa): Costelas do Gigante, Naufrágio, Acampamento e Bateria.

Cada marco tem o seu arquivo (lote2_<nome>.py); as formas estão em detalhes.py e o casco em
lote2_base.py. O runner (renders, FBX, .blend e fichas.json) é o de estruturas_marcos.py.

Uso:  <python com bpy> estruturas_lote2.py [--so=costelas,naufragio,acampamento,bateria]
          [--sem-render] [--rapido] [--vistas=frente,detalhe]
"""
import importlib
import os
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import estruturas_marcos as em  # noqa: E402

NOMES = ("costelas", "naufragio", "acampamento", "bateria")


def _fazer(nome):
    def f(p, brilho, luzes):
        md = importlib.import_module(f"lote2_{nome}")
        r = random.Random(51)  # cada marco sai igual, rodando sozinho ou junto com os outros
        import detalhes
        import lote2_base
        detalhes.rng = lote2_base.rng = md.rng = em.rng = em.ep.rng = r
        return getattr(md, nome)(p, brilho, luzes)
    return f


LOTE2 = [(n, _fazer(n)) for n in NOMES if os.path.exists(os.path.join(AQUI, f"lote2_{n}.py"))]

if __name__ == "__main__":
    em.MARCOS[:] = LOTE2
    em.main()
