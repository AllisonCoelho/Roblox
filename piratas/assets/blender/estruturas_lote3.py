"""Marcos do lote 3 (Cidade Afogada e Mata): Rei sem Cabeça, Palácio Caído, Aqueduto, Capela e Árvore Torta.

Mesmo esquema do lote 2: um arquivo por marco (lote3_<nome>.py), formas em detalhes.py e lote3_base.py.

Uso:  <python com bpy> estruturas_lote3.py [--so=rei,palacio,aqueduto,capela,arvore]
          [--sem-render] [--rapido] [--vistas=frente,detalhe]
"""
import importlib
import os
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import estruturas_marcos as em  # noqa: E402

NOMES = ("rei", "palacio", "aqueduto", "capela", "arvore")


def _fazer(nome):
    def f(p, brilho, luzes):
        md = importlib.import_module(f"lote3_{nome}")
        r = random.Random(73)  # cada marco sai igual, rodando sozinho ou junto com os outros
        import detalhes
        import lote2_base
        import lote2_naufragio
        import lote3_base
        for x in (detalhes, lote2_base, lote2_naufragio, lote3_base, md, em, em.ep):
            x.rng = r
        return getattr(md, nome)(p, brilho, luzes)
    return f


LOTE3 = [(n, _fazer(n)) for n in NOMES if os.path.exists(os.path.join(AQUI, f"lote3_{n}.py"))]

if __name__ == "__main__":
    em.MARCOS[:] = LOTE3
    em.main()
