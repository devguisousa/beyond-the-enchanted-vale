"""Criaturas sombrias do vale: monta as folhas e diz onde fica cada movimento.

O desenho de cada uma está em monstro_*.py, sobre o motor de corpo.py. Os quadros saem prontos, seis
por linha, olhando para a direita. "dano" são quatro: clarão, recuo, tranco e volta. Depois dele vêm os outros
dois ataques de cada uma, cada um com aviso e golpe.
"""
import sys
from PIL import Image

sys.dont_write_bytecode = True
import corpo_efeitos as fx  # noqa: E402
import monstro_afogado  # noqa: E402
import monstro_fantasma  # noqa: E402
import monstro_fungo  # noqa: E402
import monstro_galhos  # noqa: E402
import monstro_zeladora  # noqa: E402
import monstro_lobo  # noqa: E402
import monstro_raiz  # noqa: E402
import monstro_sineiro  # noqa: E402
import chefes  # noqa: E402
import monstro_fellen  # noqa: E402
import monstro_metrius  # noqa: E402
import monstro_slime  # noqa: E402
import monstro_troll  # noqa: E402

PARTES = {"slime": monstro_slime.partes, "fungo": monstro_fungo.partes, "troll": monstro_troll.partes, "enraizado": monstro_raiz.partes, "fantasma": monstro_fantasma.partes, "lobisomem": monstro_lobo.partes, "afogado": monstro_afogado.partes, "sineiro": monstro_sineiro.partes, "galhos": monstro_galhos.partes, "zeladora": monstro_zeladora.partes, "metrius": lambda: chefes.partes("metrius"), "fellen": monstro_fellen.partes, "dhormyn": lambda: chefes.partes("dhormyn"), "fyxes": lambda: chefes.partes("fyxes"), "aluzius": lambda: chefes.partes("aluzius"), "borius": lambda: chefes.partes("borius")}

# nome -> {movimento: (primeiro quadro, quantidade)}
QUADROS = {
    "slime": {"parado": (0, 8), "aviso": (8, 3), "salto": (11, 4), "pouso": (15, 3), "tonto": (18, 2), "morte": (20, 6), "dano": (26, 4), "aviso2": (30, 3), "golpe2": (33, 2), "aviso3": (35, 3), "golpe3": (38, 2)},
    "fungo": {"disfarce": (0, 2), "acordar": (2, 4), "parado": (6, 6), "andar": (12, 8), "aviso": (20, 4), "golpe": (24, 2), "cansado": (26, 3), "tonto": (29, 2), "morte": (31, 7), "dano": (38, 4), "aviso2": (42, 3), "golpe2": (45, 2), "aviso3": (47, 3), "golpe3": (50, 2)},
    "troll": {"parado": (0, 8), "andar": (8, 8), "aviso": (16, 4), "golpe": (20, 5), "cansado": (25, 3), "tonto": (28, 2), "morte": (30, 8), "dano": (38, 4), "aviso2": (42, 4), "golpe2": (46, 3), "aviso3": (49, 3), "golpe3": (52, 3)},
    "enraizado": {"disfarce": (0, 2), "acordar": (2, 4), "parado": (6, 8), "andar": (14, 8), "aviso": (22, 4), "golpe": (26, 5), "cansado": (31, 3), "tonto": (34, 2), "morte": (36, 8), "dano": (44, 4), "aviso2": (48, 3), "golpe2": (51, 2), "aviso3": (53, 3), "golpe3": (56, 2)},
    "fantasma": {"parado": (0, 8), "andar": (8, 8), "sumir": (16, 4), "aviso": (20, 3), "golpe": (23, 3), "cansado": (26, 3), "tonto": (29, 2), "morte": (31, 8), "dano": (39, 4), "aviso2": (43, 3), "golpe2": (46, 3), "aviso3": (49, 3), "golpe3": (52, 2)},
    "zeladora": {"disfarce": (0, 2), "acordar": (2, 4), "parado": (6, 6), "andar": (12, 8), "aviso": (20, 3), "golpe": (23, 3), "cansado": (26, 3), "tonto": (29, 2), "morte": (31, 8), "dano": (39, 4)},
    "metrius": {"disfarce": (0, 2), "acordar": (2, 6), "parado": (8, 12), "andar": (20, 12), "aviso": (32, 7), "golpe": (39, 7), "cansado": (46, 8), "tonto": (54, 6), "morte": (60, 12), "dano": (72, 5)},
    "fellen": {"disfarce": (0, 2), "acordar": (2, 6), "parado": (8, 12), "andar": (20, 12), "aviso": (32, 7), "golpe": (39, 7), "cansado": (46, 8), "tonto": (54, 6), "morte": (60, 12), "dano": (72, 5)},
    "dhormyn": {"disfarce": (0, 2), "acordar": (2, 6), "parado": (8, 12), "andar": (20, 12), "aviso": (32, 7), "golpe": (39, 7), "cansado": (46, 8), "tonto": (54, 6), "morte": (60, 12), "dano": (72, 5)},
    "fyxes": {"disfarce": (0, 2), "acordar": (2, 6), "parado": (8, 12), "andar": (20, 12), "aviso": (32, 7), "golpe": (39, 7), "cansado": (46, 8), "tonto": (54, 6), "morte": (60, 12), "dano": (72, 5)},
    "aluzius": {"disfarce": (0, 2), "acordar": (2, 6), "parado": (8, 12), "andar": (20, 12), "aviso": (32, 7), "golpe": (39, 7), "cansado": (46, 8), "tonto": (54, 6), "morte": (60, 12), "dano": (72, 5)},
    "borius": {"disfarce": (0, 2), "acordar": (2, 6), "parado": (8, 12), "andar": (20, 12), "aviso": (32, 7), "golpe": (39, 7), "cansado": (46, 8), "tonto": (54, 6), "morte": (60, 12), "dano": (72, 5)},
    "galhos": {"disfarce": (0, 2), "acordar": (2, 4), "parado": (6, 8), "andar": (14, 8), "aviso": (22, 4), "golpe": (26, 4), "cansado": (30, 3), "tonto": (33, 2), "morte": (35, 8), "dano": (43, 4), "aviso2": (47, 3), "golpe2": (50, 2), "aviso3": (52, 3), "golpe3": (55, 2)},
    "afogado": {"disfarce": (0, 2), "acordar": (2, 4), "parado": (6, 8), "andar": (14, 8), "aviso": (22, 3), "golpe": (25, 4), "cansado": (29, 3), "tonto": (32, 2), "morte": (34, 8), "dano": (42, 4), "aviso2": (46, 3), "golpe2": (49, 3), "aviso3": (52, 3), "golpe3": (55, 3)},
    "sineiro": {"disfarce": (0, 2), "acordar": (2, 4), "parado": (6, 8), "andar": (14, 8), "aviso": (22, 4), "golpe": (26, 4), "cansado": (30, 3), "tonto": (33, 2), "morte": (35, 8), "dano": (43, 4), "aviso2": (47, 3), "golpe2": (50, 3), "aviso3": (53, 3), "golpe3": (56, 3)},
    "lobisomem": {"parado": (0, 8), "andar": (8, 8), "aviso": (16, 4), "golpe": (20, 4), "cansado": (24, 3), "tonto": (27, 2), "morte": (29, 8), "dano": (37, 4), "aviso2": (41, 2), "golpe2": (43, 4), "aviso3": (47, 2), "golpe3": (49, 3)},
}
# nome -> largura e altura da célula, e a distância dos pés até a base
CELULAS = {"slime": (48, 48, 5), "fungo": (48, 48, 5), "troll": (152, 120, 7), "enraizado": (128, 112, 6), "fantasma": (128, 96, 6), "lobisomem": (128, 96, 7), "afogado": (128, 96, 6), "sineiro": (152, 120, 7), "galhos": (136, 96, 7), "zeladora": (104, 120, 7), "metrius": (280, 222, 8), "fellen": (200, 176, 14), "dhormyn": (348, 250, 10), "fyxes": (428, 306, 8), "aluzius": (300, 220, 8), "borius": (376, 254, 10)}
ASSENTO = {"fungo": 1, "troll": 1, "enraizado": 1, "lobisomem": 1}                       # desce a figura até a linha de chão que o jogo já usa
# pixels que a criatura avança em um ciclo de "andar": nessa velocidade o pé não desliza
PASSADA = {"fungo": 15, "troll": 43, "enraizado": 26, "lobisomem": 60, "afogado": 26, "sineiro": 34, "galhos": 48, "zeladora": 40, "metrius": 40, "fellen": 40, "dhormyn": 60, "fyxes": 50, "aluzius": 44, "borius": 60}
clarao = fx.clarao


def folha(nome):
    """Todos os quadros, conferidos com QUADROS e CELULAS."""
    L, onde = fx.folhear(PARTES[nome]()); L = [fx.deslocar(q, 0, ASSENTO.get(nome, 0)) for q in L]
    assert onde == QUADROS[nome], f"{nome}: QUADROS diz {QUADROS[nome]}, mas a folha tem {onde}"
    assert all(q.size == CELULAS[nome][:2] for q in L), f"{nome}: célula fora da medida"
    return L


def com_dor(nome):
    return folha(nome)


# as criaturas grandes; slime e fungo saem por combate.py
FOLHAS = {n: (lambda n=n: folha(n)) for n in ("lobisomem", "enraizado", "fantasma", "troll", "afogado", "sineiro", "galhos", "zeladora", "metrius", "fellen", "dhormyn", "fyxes", "aluzius", "borius")}


def grade(L, col=6):
    w, h = L[0].size; o = Image.new("RGBA", (w * col, h * ((len(L) + col - 1) // col)), (0, 0, 0, 0))
    for i, q in enumerate(L):
        o.paste(q, (i % col * w, i // col * h))
    return o


if __name__ == "__main__":
    d = sys.argv[1]; heroi = Image.open("png/heroi.png").convert("RGBA").crop((14, 6, 66, 74))
    for n in sys.argv[2:] or FOLHAS:
        g = grade(com_dor(n)); s = Image.new("RGBA", (g.width + 60, g.height), (86, 104, 96, 255)); s.alpha_composite(g, (60, 0)); s.alpha_composite(heroi, (4, max(0, CELULAS[n][1] - 74))); s.resize((s.width * 2, s.height * 2), 0).convert("RGB").save(f"{d}/c_{n}.png")
