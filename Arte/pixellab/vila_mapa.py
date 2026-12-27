"""Mapa do vilarejo, depois do portão. Coordenadas em tiles de 32 px, origem no alto à esquerda."""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import mapa  # noqa: E402
import vila  # noqa: E402

COLUNAS, LINHAS, T = 58, 42, 32
PRACA = (29.0, 22.4, 6.0, 4.1)              # centro e raios
CAMINHOS = [
    [(29, 42), (29, 34), (28.6, 30), (29, 24)],                              # entrada, pelo sul
    [(29, 22), (29.2, 17), (29, 13)],                                        # até a biblioteca
    [(29, 21.6), (22, 21), (15, 21.4), (8, 21)],                             # rua oeste
    [(29, 21.6), (36, 21), (43, 21.5), (50.5, 21)],                          # rua leste
    [(29, 33.4), (22, 33.2), (14, 33.6), (9, 33.2)],                         # rua de baixo, oeste
    [(29, 33.4), (36, 33.3), (44, 33.6)],                                    # rua de baixo, leste
]
LARGURAS = [1.1, 1.0, .95, .95, .8, .8]
PREDIOS = [("biblioteca", 29, 13.2), ("loja", 17.2, 19.9), ("moradia1", 8.4, 19.7), ("ferraria", 41.6, 19.9), ("clinica", 15.2, 32.1), ("moradia2", 42.8, 32.1)]
PORTAS = {"moradia1": -26, "moradia2": 28}  # distância da porta ao centro, em px


def porta(n, x):
    return x + PORTAS.get(n, 0) / T


CAMINHOS += [[(porta(n, x), y - .2), (porta(n, x), y + 1.6)] for n, x, y in PREDIOS if n != "biblioteca"]
LARGURAS += [.62] * 5


def dist_caminho(p):
    d = min(min(mapa.dist_segmento(p, a, b) for a, b in zip(c, c[1:])) - w for c, w in zip(CAMINHOS, LARGURAS))
    x, y, rx, ry = PRACA
    return min(d, (math.hypot((p[0] - x) / rx, (p[1] - y) / ry) - 1) * min(rx, ry))


def tiles():
    r, n = random.Random(21), m.base.ruido(41, 2.3)
    terra = {(i, j) for i in range(COLUNAS + 1) for j in range(LINHAS + 1) if dist_caminho((i, j)) + (n(i, j) - .5) * .5 < 0
             and not any(abs(i - x) < 3.2 and y - 4 < j < y - .5 for _, x, y in PREDIOS)}
    linhas = []
    for j in range(LINHAS):
        linhas.append([])
        for i in range(COLUNAS):
            k = tuple((i + a, j + b) not in terra for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)))
            linhas[-1].append((k, r.choices(("liso", "normal", "espelhado"), (6, 2, 2))[0] if all(k) else "normal"))
    return linhas


def objetos():
    x, y, _, _ = PRACA
    o = list(PREDIOS) + [
        ("calcada", x, y + 2.7), ("poco", x, y + .5), ("banca1", x - 5.0, y - 1.6), ("banca2", x + 5.0, y - 1.6), ("banco", x - 4.6, y + 2.9), ("banco", x + 4.6, y + 2.9),
        ("lampiao", x - 2.4, y - 3.1), ("lampiao", x + 2.4, y - 3.1), ("lampiao", x - 6.4, y + 1.8), ("lampiao", x + 6.4, y + 1.8), ("lampiao", 12.6, 20.2), ("lampiao", 46.4, 20.3),
        ("lampiao", 27.2, 35.2), ("lampiao", 30.9, 35.2), ("lampiao", 19.6, 32.6), ("lampiao", 38.6, 32.6), ("placa_vila", 31.6, 36.9),
        ("bigorna", 46.0, 20.9), ("barril", 47.5, 20.0), ("caixote", 37.6, 20.2), ("caixote", 21.1, 20.2), ("caixote", 21.9, 20.6), ("barril", 13.5, 19.6), ("toco", 4.7, 20.2),
        ("floreira", 26.0, 13.5), ("floreira", 32.0, 13.5), ("floreira", 11.4, 32.5), ("floreira", 45.9, 32.4), ("floreira", 5.4, 19.4 + .9), ("banco", 24.6, 14.6),
        ("muro", 25.0, 38.6), ("muro", 33.2, 38.6), ("muro", 21.2, 38.8), ("muro", 37.0, 38.8), ("cerca", 51.0, 24.8), ("cerca", 7.2, 24.6), ("cerca", 48.4, 34.9), ("cerca", 9.0, 36.6)]
    r = random.Random(8)
    raio = {"calcada": 0, "cerca": 2.4, "muro": 2.1, "banca1": 1.8, "banca2": 1.8, "poco": 1.4}
    ocupado = [(a, b, raio.get(n, 1.1)) for n, a, b in o if n not in dict((p[0], 1) for p in PREDIOS)]

    def no_predio(a, b, f=0.0):
        return any(abs(a - px) < 4.0 + f and py - 6.8 - f < b < py + 1.4 + f for _, px, py in PREDIOS)

    def livre(a, b, q):
        return all(math.hypot(a - i, (b - j) * 1.3) > q + k * .72 for i, j, k in ocupado) and not no_predio(a, b)

    def esconde(a, b):                                       # a copa não cobre construções, passagens nem objetos
        if any(abs(a - px) < 6.0 and 0 < b - py < 5.4 for _, px, py in PREDIOS) or any(abs(a - i) < 2.4 and 0 < b - j < 5.2 for i, j, k in ocupado if k):
            return True
        return any(dist_caminho((a + dx, b - dy)) < .3 for dx in (-1.9, -.9, 0, .9, 1.9) for dy in (0, 1.2, 2.2, 3.2, 4.2, 5))

    arvores = []
    for _ in range(9000):
        a, b = r.uniform(-1, COLUNAS + 1), r.uniform(1.5, LINHAS + 4.5)
        borda = min(a, COLUNAS - a, b - 2, LINHAS + 2 - b)
        if r.random() > (1 if borda < 3.5 else .10):
            continue
        if esconde(a, b) or no_predio(a, b, .4) or not livre(a, b, 1.2) or any(math.hypot(a - i, (b - j) * 1.55) < (2.5 if borda < 3 else 5.2) for _, i, j in arvores):
            continue
        arvores.append(("arvore2" if m.base.ruido(15, 9)(a, b) > .58 else "arvore1", a, b))
    ocupado += [(a, b, .9) for _, a, b in arvores]
    for nomes, qtd, q, perto in ((("arbusto1", "arbusto2", "arbusto1", "arbusto3"), 34, 1.0, .8), (("pedra1", "pedra2", "pedra3"), 10, .7, .5), (("flores1", "flores2", "flores3"), 110, .8, .3)):
        feitos = 0
        for _ in range(9000):
            if feitos >= qtd:
                break
            a, b = r.uniform(.8, COLUNAS - .8), r.uniform(2, LINHAS - .6); d = dist_caminho((a, b))
            if d < perto or d > 8 or not livre(a, b, q):
                continue
            o.append((r.choice(nomes), a, b)); ocupado.append((a, b, .8)); feitos += 1
    return o + arvores


def cena():
    return {"linhas": tiles(), "objetos": sorted(objetos(), key=lambda p: p[2])}


def imagem(nome):
    n = "placa" if nome == "placa_vila" else nome
    pasta = "vila/" if n in vila.PREDIOS or n in vila.OBJETOS else ""
    return Image.open(f"{m.SAIDA}/{pasta}{n}.png").convert("RGBA")


def previa(c, arq):
    ts = m.tileset(); liso = m.tile_liso(ts[(True,) * 4]); im = Image.new("RGBA", (COLUNAS * T, LINHAS * T))
    for j, l in enumerate(c["linhas"]):
        for i, (k, v) in enumerate(l):
            im.paste(liso if v == "liso" else ts[k].transpose(Image.FLIP_LEFT_RIGHT) if v == "espelhado" else ts[k], (i * T, j * T))
    for n, x, y in sorted(c["objetos"], key=lambda o: (0 if o[0].startswith("flores") or o[0] == "calcada" else 1, o[2])):
        p = imagem(n); im.paste(p, (round(x * T - p.width / 2), round(y * T - p.height)), p)
    for n, x, y in (("dalva", 25.5, 25.6), ("cecilia", 24.2, 21.9), ("garrick", 44.6, 21.6), ("heroi", 29, 29)):
        p = Image.open(f"{m.SAIDA}/{n}.png").convert("RGBA").crop((0, 0, 80, 80)); im.paste(p, (round(x * T) - 40, round(y * T) - 65), p)
    im.convert("RGB").save(arq)


if __name__ == "__main__":
    c = cena(); n = [o[0] for o in c["objetos"]]; print({k: n.count(k) for k in sorted(set(n))}, len(n)); previa(c, sys.argv[1])
