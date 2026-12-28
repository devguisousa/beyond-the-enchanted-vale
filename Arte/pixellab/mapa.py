"""Desenha o mapa da casa até a entrada do vilarejo e gera uma prévia.

Coordenadas em tiles de 32 px, com a origem no alto à esquerda. O resultado
(tiles e objetos) vai para a Unity por exportar_unity.py.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import pecas  # noqa: E402
import vegetacao  # noqa: E402

COLUNAS, LINHAS, T = 60, 34, 32
CASA = (12.0, 19.0)                       # centro x e base y da casa
PORTAO = (47.0, 7.6)

# caminhos: pontos por onde o meio da terra passa
CAMINHOS = [
    [(12, 18.6), (12, 21.5), (14, 22.6), (18, 22.8), (22, 21.6), (26, 21), (31, 21.4), (35, 21), (39, 19.2), (43, 17), (46, 14), (47, 11), (47, 6), (47, 0)],
    [(35, 21), (35.6, 24.5), (34.4, 28), (35, 34)],          # desvio para o sul, fechado
    [(12, 21.5), (9.4, 24.4), (8.6, 27)],                    # trilha curta até o fundo do terreno
]
LARGURAS = [1.05, .8, .62]


def dist_segmento(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)


def dist_caminho(p):
    """Distância até a borda do caminho mais próximo (negativa = em cima dele)."""
    return min(min(dist_segmento(p, a, b) for a, b in zip(c, c[1:])) - w for c, w in zip(CAMINHOS, LARGURAS))


def tiles():
    r, n = random.Random(12), m.base.ruido(77, 2.3)
    terra = {(i, j) for i in range(COLUNAS + 1) for j in range(LINHAS + 1) if dist_caminho((i, j)) + (n(i, j) - .5) * .5 < 0 and not (abs(i - CASA[0]) < 4 and j < CASA[1] - .5)}
    linhas = []
    for j in range(LINHAS):
        linhas.append([])
        for i in range(COLUNAS):
            k = tuple((i + a, j + b) not in terra for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)))
            linhas[-1].append((k, r.choices(("liso", "normal", "espelhado"), (6, 2, 2))[0] if all(k) else "normal"))
    return linhas


def objetos():
    """Lista de (nome, x, base y) em tiles."""
    cx, cy = CASA
    o = [("casa", cx, cy), ("barril", cx - 3.9, cy + .2), ("toco", cx + 5.0, cy + .1), ("lampiao", cx + 1.9, cy + .85),
         ("cerca", cx - 6.3, cy + 1.4), ("muro", cx + 8.6, cy + .9),
         ("placa", 36.7, 19.7), ("lampiao", 33.3, 19.7), ("cerca", 34.6, 25.6), ("cerca", 30.75, 25.6), ("cerca", 39.6, 25.7), ("placa_fechado", 36.9, 25.9),
         ("marco1", 25.4, 17.6), ("marco2", 23.4, 18.3), ("marco3", 27.3, 18.5), ("pedra1", 24.4, 19.1), ("pedra3", 28.4, 17.6),
         ("portao", *PORTAO), ("lampiao", 44.2, 8.1), ("lampiao", 49.8, 8.1), ("muro", 42.0, 7.2), ("muro", 52.0, 7.2), ("muro", 38.3, 7.2), ("muro", 55.7, 7.2),
         ("arbusto1", 40.2, 8.3), ("arbusto3", 53.7, 8.4), ("arbusto2", 21.4, 17.9)]
    o += [("canteiro", 3.7 + i, 21.65 + j * .9) for j in range(3) for i in range(5)]
    r = random.Random(4)
    ocupado = [(x, y, {"casa": 4.6, "portao": 3.6, "canteiro": .9, "cerca": 2.4, "muro": 2.1}.get(n, 1.2)) for n, x, y in o]
    clareiras = [(cx, cy + 1, 8.2, 5.4), (25.4, 18.4, 3.6, 2.6), (47, 9, 5.5, 4.5), (cx - 2, cy + 7.5, 4.2, 2.6), (5.7, 22.4, 4.4, 3.2)]

    def livre(x, y, raio):
        return all(math.hypot(x - a, (y - b) * 1.3) > raio + c * .72 for a, b, c in ocupado)

    def cobre_caminho(x, y):                                 # a copa não pode esconder a passagem
        return any(dist_caminho((x + dx, y - dy)) < .35 for dx in (-1.9, -.9, 0, .9, 1.9) for dy in (0, 1.2, 2.2, 3.2, 4.2, 5))

    marcos = [(x, y) for n, x, y in o if n in ("casa", "canteiro", "cerca", "muro", "portao", "placa", "placa_fechado", "lampiao", "marco1", "marco2", "marco3", "barril", "toco")]

    def esconde_marco(x, y):                                 # nem os pontos de interesse
        return any(abs(x - a) < 4.0 and 0 < y - c < 6.2 for a, c in marcos)

    arvores = []
    for _ in range(9000):
        x, y = r.uniform(-1, COLUNAS + 1), r.uniform(1.5, LINHAS + 4.5)
        borda = min(x, COLUNAS - x, y - 2, LINHAS + 2 - y)
        if r.random() > (1 if borda < 3.5 else .62):
            continue
        if any(((x - a) / rx) ** 2 + ((y - 1 - b) / (ry + 1.5)) ** 2 < 1 for a, b, rx, ry in clareiras):
            continue
        esp = 2.5 if borda < 3 else 3.1
        if cobre_caminho(x, y) or esconde_marco(x, y) or not livre(x, y, 1.2) or any(math.hypot(x - a, (y - b) * 1.55) < esp for _, a, b in arvores):
            continue
        # tom de outono em manchas, não salpicado
        outono = m.base.ruido(5, 9)(x, y) > .60
        arvores.append(("arvore2" if outono else "arvore1", x, y))
    ocupado += [(x, y, .9) for _, x, y in arvores]

    for nomes, qtd, raio, perto in ((("arbusto1", "arbusto2", "arbusto1", "arbusto3"), 46, 1.0, 1.0), (("pedra1", "pedra2", "pedra3"), 22, .7, .5), (("flores1", "flores2", "flores3"), 60, .9, .4)):
        feitos = 0
        for _ in range(6000):
            if feitos >= qtd:
                break
            x, y = r.uniform(.8, COLUNAS - .8), r.uniform(2, LINHAS - .6)
            d = dist_caminho((x, y))
            if d < perto or d > 7 or not livre(x, y, raio) or (nomes[0] != "flores1" and abs(x - cx) < 6 and abs(y - cy) < 4):
                continue
            o.append((r.choice(nomes), x, y)); ocupado.append((x, y, .8)); feitos += 1
    return o + arvores


def abrir(c, saidas):
    """Abre uma saída no mapa pronto: tira o que cresce no caminho e põe terra. O resto não muda de lugar."""
    def dist(x, y):
        return min(dist_segmento((x, y), a, b) - w for P, w in saidas for a, b in zip(P, P[1:]))
    n = m.base.ruido(91, 2.3); L = c["linhas"]; lin, col = len(L), len(L[0]); grama = {}
    for j, l in enumerate(L):
        for i, (k, _) in enumerate(l):
            for q, (a, b) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
                grama[i + a, j + b] = grama.get((i + a, j + b), True) and k[q]
    nova = {q for q in grama if grama[q] and dist(*q) + (n(*q) - .5) * .5 < 0}
    for q in nova:
        grama[q] = False
    for j in range(lin):
        for i in range(col):
            k = tuple(grama[i + a, j + b] for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)))
            if k != L[j][i][0]:
                L[j][i] = (k, "normal")
    def fica(q):
        nome, x, y = q
        if nome.startswith("arvore"):                                    # nem o tronco nem a copa por cima da passagem
            return min(dist(x + dx, y - dy) for dx in (-1.7, 0, 1.7) for dy in (0, 1.2, 2.4, 3.6, 4.6)) > .5
        return not nome.startswith(("arbusto", "pedra", "flores", "capim", "samambaia", "cogumelos", "taboa")) or dist(x, y - .2) > .55
    return {**c, "linhas": L, "objetos": [q for q in c["objetos"] if fica(q)]}


SAIDAS = [([(8.6, 26.6), (8.2, 30), (7.6, 34.5)], .8)]                 # para o Bosque Dourado


def cena():
    o = vegetacao.variar(objetos(), 11)
    fixos = [(x, y, {"casa": 3.6, "portao": 2.6, "canteiro": .8, "cerca": 2.0, "muro": 1.9}.get(n, .7)) for n, x, y in o if not n.startswith(("arvore", "arbusto", "flores", "pedra"))]

    def pode(x, y):
        return dist_caminho((x, y)) > .75 and all(abs(x - a) > c + .2 or not -.5 < b - y + .4 < (6.8 if c > 3 else 1.1) for a, b, c in fixos)
    o = [q for q in o if not q[0].startswith("flores") or pode(q[1], q[2])]
    o += vegetacao.semear(230, COLUNAS, LINHAS, pode, 12)
    return abrir({"linhas": tiles(), "objetos": sorted(o, key=lambda p: p[2])}, SAIDAS)


def previa(c, arq):
    ts, liso = m.tileset(), None
    liso = m.tile_liso(ts[(True,) * 4])
    im = Image.new("RGBA", (COLUNAS * T, LINHAS * T))
    for j, l in enumerate(c["linhas"]):
        for i, (k, v) in enumerate(l):
            im.paste(liso if v == "liso" else ts[k].transpose(Image.FLIP_LEFT_RIGHT) if v == "espelhado" else ts[k], (i * T, j * T))
    man = Image.open(f"{m.SAIDA}/manchas_grama.png")
    for y in range(0, im.height, man.height):
        for x in range(0, im.width, man.width):
            t = Image.new("RGBA", im.size, (0, 0, 0, 0)); t.paste(man, (x, y)); im = Image.alpha_composite(im, t)
    for n, x, y in sorted(c["objetos"], key=lambda o: (0 if o[0].startswith("flores") or o[0] == "canteiro" else 1, o[2])):
        p = Image.open(vegetacao.arte("horta/canteiro_seco" if n == "canteiro" else n.replace("_fechado", ""))).convert("RGBA")
        im.paste(p, (round(x * T - p.width / 2), round(y * T - p.height)), p)
    im.convert("RGB").save(arq)


if __name__ == "__main__":
    pecas.main()
    c = cena()
    n = [o[0] for o in c["objetos"]]
    print({k: n.count(k) for k in sorted(set(n))}, len(n))
    previa(c, sys.argv[1] if len(sys.argv) > 1 else f"{m.SAIDA}/mapa_previa.png")
