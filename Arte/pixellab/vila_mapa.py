"""Mapa do vilarejo, depois do portão. Coordenadas em tiles de 32 px, origem no alto à esquerda."""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import agua  # noqa: E402
import mapa  # noqa: E402
import vegetacao  # noqa: E402
import vila_casas as casas  # noqa: E402

COLUNAS, LINHAS, T = 84, 56, 32
PRACA = (42.0, 36.4, 6.0, 4.1)              # centro e raios
PONTE_X = 36.0
CLAREIRA = (36.0, 5.3, 4.2, 2.3)            # do outro lado do rio
RESERVADOS = [(36.4, 44.5), (34.4, 43.2), (35.6, 43.3), (33.2, 43.2), (18.3, 39.2), (19.6, 38.9), (41.4, 43.4)]   # onde os moradores ficam fora da rua


def rio_centro(x):
    """Meio do rio, em pixels."""
    return 11.0 * T + 24 * math.sin(x / 190) + 9 * math.sin(x / 71 + 1)


def rio_meia(x):
    return 47 + 5 * math.sin(x / 130 + 2)


def dist_rio(x, y):
    """Distância até a margem, em tiles."""
    return (abs(y * T - rio_centro(x * T)) - rio_meia(x * T)) / T


CAMINHOS = [
    [(42, 56), (42, 48), (41.6, 44), (42, 38)],                              # entrada, pelo sul
    [(42, 36), (42.2, 31), (42, 28)],                                        # até a biblioteca
    [(42, 35.6), (35, 35), (28, 35.4), (21, 35), (15, 35.3), (8.5, 35)],     # rua oeste, até a carpintaria
    [(42, 35.6), (49, 35), (56, 35.5), (64, 35.1), (74, 35.2)],              # rua leste, até o celeiro
    [(42, 47.4), (35, 47.2), (27, 47.6), (19, 47.2), (12, 47.4)],            # rua de baixo, oeste
    [(42, 47.4), (49, 47.3), (57, 47.6), (67, 47.3)],                        # rua de baixo, leste
    [(42, 28.6), (37, 28), (35.4, 26), (31, 25.5), (22, 25.7), (11, 25.4)],  # rua de cima, oeste, até o moinho
    [(42, 28.6), (47, 28), (48.8, 26), (54, 25.6), (62, 25.7), (67, 25.5)],  # rua de cima, leste
    [(12, 47.4), (9.6, 46.4), (8.6, 44)],                                    # até o moinho
    [(21.6, 35.4), (22.0, 37.6)],                                              # até o lago
    [(35.4, 26), (35.9, 22), (35.6, 18), (PONTE_X, 15), (PONTE_X, 6.4)],      # trilha da ponte
    [(72, 35.4), (72.4, 38), (72.4, 45.4)],                                  # entre as plantações
]
LARGURAS = [1.1, 1.0, .95, .95, .8, .8, .8, .8, .7, .6, .62, .6]
SOLEIRA = [(PONTE_X, 7.6), (PONTE_X + .1, 5.1)]                         # a trilha entra na gruta; à parte, para não mudar o que cresce em volta
# para a Mata Calada, as Colinas do Vento e a Serra Alta. À parte, para não mudar o que cresce em volta
SAIDAS = [([(8.6, 35.2), (4, 35.5), (-1, 35.4)], .8), ([(74, 35.3), (79, 35.9), (85, 35.9)], .9), ([(36.2, 8), (40.5, 7.6), (46, 6.4), (50.4, 3.6), (51.5, -1)], .75)]
PREDIOS = [("biblioteca", 42, 27.2), ("loja", 30.2, 33.9), ("moradia1", 21.2, 33.7), ("ferraria", 54.6, 33.9), ("clinica", 28.2, 46.1), ("moradia2", 55.8, 46.1),
           ("estalagem", 55.2, 24.2), ("sobrado", 30.6, 24.2), ("cabana", 21.2, 24.2), ("casa_pedra", 11.4, 24.2), ("moinho", 8.6, 42.6), ("casa_l", 66.4, 24.2), ("chale", 65.0, 33.8),
           ("carpintaria", 10.6, 33.8), ("celeiro", 74.6, 33.6), ("chale_alto", 17.6, 46.0), ("chale2", 66.6, 46.0)]


CHAO = ("calcada", "ponte", "lago", "plantio1", "plantio2")


def porta(n, x):
    return x + (casas.DADOS[n][1] or 0) / T


CAMINHOS += [[(porta(n, x), y - .2), (porta(n, x), y + 1.6)] for n, x, y in PREDIOS if n != "biblioteca"]
LARGURAS += [.62] * (len(PREDIOS) - 1)


def dist_caminho(p):
    d = min(min(mapa.dist_segmento(p, a, b) for a, b in zip(c, c[1:])) - w for c, w in zip(CAMINHOS, LARGURAS))
    x, y, rx, ry = PRACA
    return min(d, (math.hypot((p[0] - x) / rx, (p[1] - y) / ry) - 1) * min(rx, ry))


def meia(n):
    """Meia largura da construção, em tiles."""
    return casas.DADOS[n][0] / 2 / T + .3


def tiles():
    r, n = random.Random(21), m.base.ruido(41, 2.3)
    terra = {(i, j) for i in range(COLUNAS + 1) for j in range(LINHAS + 1) if dist_caminho((i, j)) + (n(i, j) - .5) * .5 < 0
             and not any(abs(i - x) < meia(n_) - .3 and y - 4 < j < y - .5 for n_, x, y in PREDIOS)}
    terra |= {(i, j) for i in range(int(PONTE_X) - 2, int(PONTE_X) + 3) for j in range(4, 9) if mapa.dist_segmento((i, j), *SOLEIRA) - 1.05 + (n(i, j) - .5) * .4 < 0}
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
        # praça
        ("calcada", x, y + 2.7), ("poco", x, y + .5), ("banca1", x - 5.0, y - 1.6), ("banca2", x + 5.0, y - 1.6), ("banco", x - 4.6, y + 2.9), ("banco", x + 4.6, y + 2.9), ("quadro", x + 2.9, y - 4.6),
        ("lampiao", x - 2.4, y - 3.1), ("lampiao", x + 5.2, y - 3.7), ("lampiao", x - 6.4, y + 1.8), ("lampiao", x + 6.4, y + 1.8),
        ("caixote", 34.1, 34.2), ("caixote", 34.9, 34.6), ("floreira", 38.4, 27.5), ("floreira", 45.6, 27.5), ("banco", 37.0, 29.7),
        # rua oeste
        ("lampiao", 25.6, 34.2), ("barril", 26.5, 33.6), ("floreira", 18.2, 34.2), ("lampiao", 15.3, 34.0), ("toras", 5.2, 34.4), ("toras", 4.4, 36.6), ("toco", 5.0, 38.4), ("lago", 22.1, 41.9), ("banco", 18.3, 38.4), ("balanco", 34.4, 42.3),
        # rua leste
        ("bigorna", 59.0, 34.9), ("barril", 60.2, 34.0), ("caixote", 50.6, 34.2), ("lampiao", 61.2, 34.3), ("lampiao", 70.0, 34.0), ("feno", 78.6, 33.9), ("feno", 79.6, 34.9), ("carroca", 77.6, 37.0),
        ("plantio1", 67.8, 39.4), ("plantio2", 77.0, 40.4), ("plantio1", 77.0, 43.2), ("espantalho", 79.9, 42.0), ("cerca", 77.2, 45.4), ("cerca", 73.4 + 7.6, 45.4),
        # rua de cima
        ("lampiao", 26.1, 24.6), ("lampiao", 34.0, 24.5), ("lampiao", 49.6, 24.5), ("lampiao", 61.4, 24.5), ("barril", 60.6, 24.1), ("barril", 59.9, 24.4), ("carroca", 15.6, 24.4), ("feno", 6.6, 24.6), ("feno", 5.6, 42.2), ("carroca", 12.2, 41.2), ("floreira", 24.4, 24.4), ("floreira", 69.9, 24.4), ("cerca", 5.4, 27.6),
        # outro lado do rio
        ("gruta", 36.0, 5.2), ("marco2", 32.7, 5.0), ("marco3", 39.4, 5.2), ("banco", 32.2, 7.0), ("lampiao", 33.9, 14.6),
        # rua de baixo
        ("lampiao", 40.2, 49.2), ("lampiao", 43.9, 49.2), ("lampiao", 32.6, 46.6), ("lampiao", 51.6, 46.6), ("lampiao", 61.0, 46.5), ("floreira", 24.4, 46.5), ("floreira", 58.9, 46.4), ("varal", 13.0, 44.8), ("floreira", 20.2, 46.4), ("placa_vila", 44.6, 50.9),
        ("muro", 38.0, 52.6), ("muro", 46.2, 52.6), ("muro", 34.2, 52.8), ("muro", 50.0, 52.8), ("cerca", 61.4, 49.4), ("cerca", 22.0, 50.6)]
    r = random.Random(8)
    raio = {"calcada": 0, "gruta": 2.6, "cerca": 2.4, "muro": 2.1, "banca1": 1.8, "banca2": 1.8, "poco": 1.4, "lago": 3.4, "plantio1": 2.4, "plantio2": 2.4, "carroca": 1.6, "varal": 1.9}
    ocupado = [(a, b, raio.get(n, 1.1)) for n, a, b in o if n not in dict((p[0], 1) for p in PREDIOS)]

    def no_predio(a, b, f=0.0):
        return any(abs(a - px) < meia(n) + .8 + f and py - 6.8 - f < b < py + 1.4 + f for n, px, py in PREDIOS)

    ocupado += [(a, b, 1.0) for a, b in RESERVADOS]

    def livre(a, b, q):
        return dist_rio(a, b) > .35 and all(math.hypot(a - i, (b - j) * 1.3) > q + k * .72 for i, j, k in ocupado) and not no_predio(a, b)

    def esconde(a, b):                                       # a copa não cobre construções, passagens nem objetos
        if any(abs(a - px) < meia(n) + 2.2 and 0 < b - py < 5.4 for n, px, py in PREDIOS) or any(abs(a - i) < 2.4 and 0 < b - j < 5.2 for i, j, k in ocupado if k):
            return True
        return any(dist_caminho((a + dx, b - dy)) < .3 for dx in (-1.9, -.9, 0, .9, 1.9) for dy in (0, 1.2, 2.2, 3.2, 4.2, 5))

    arvores = []
    for _ in range(9000):
        a, b = r.uniform(-1, COLUNAS + 1), r.uniform(1.5, LINHAS + 4.5)
        borda = min(a, COLUNAS - a, b - 2, LINHAS + 2 - b)
        if r.random() > (1 if borda < 3.5 else .10):
            continue
        x0, y0, rx, ry = CLAREIRA
        if ((a - x0) / rx) ** 2 + ((b - 1 - y0) / (ry + 1)) ** 2 < 1 or dist_rio(a, b) < .5 or 0 < b - 11 < 5 and abs(a - PONTE_X) < 3.5:
            continue
        if esconde(a, b) or no_predio(a, b, .4) or not livre(a, b, 1.2) or any(math.hypot(a - i, (b - j) * 1.55) < (2.5 if borda < 3 else 5.2) for _, i, j in arvores):
            continue
        arvores.append(("arvore2" if m.base.ruido(15, 9)(a, b) > .58 else "arvore1", a, b))
    ocupado += [(a, b, .9) for _, a, b in arvores]
    for nomes, qtd, q, perto in ((("arbusto1", "arbusto2", "arbusto1", "arbusto3"), 52, 1.0, .8), (("pedra1", "pedra2", "pedra3"), 16, .7, .5), (("flores1", "flores2", "flores3"), 190, .8, .3)):
        feitos = 0
        for _ in range(9000):
            if feitos >= qtd:
                break
            a, b = r.uniform(.8, COLUNAS - .8), r.uniform(2, LINHAS - .6); d = dist_caminho((a, b))
            if d < perto or d > 8 or not livre(a, b, q):
                continue
            o.append((r.choice(nomes), a, b)); ocupado.append((a, b, .8)); feitos += 1
    return o + arvores


MORADORES = {"dalva": (39.4, 40), "cecilia": (37.1, 36.4), "garrick": (57.6, 35.9), "thorne": (13.6, 35.6), "bento": (72.4, 40.6), "eleanor": (43.4, 29.4), "ambrose": (52.6, 26.2), "heroi": (42, 43)}


def cena():
    o = vegetacao.variar(objetos(), 23); r = random.Random(5)
    bx, by = next((x, y) for n, x, y in o if n == "balanco")         # nada crescendo embaixo do balanço
    o = [q for q in o if not (q[0].startswith(("arbusto", "pedra", "flores")) and abs(q[1] - bx) < 3.2 and -2.4 < q[2] - by < 1.2)]
    fixos = [(x, y, {"poco": 1.2, "banca1": 1.5, "banca2": 1.5, "lago": 3.0, "plantio1": 2.7, "plantio2": 2.7, "cerca": 2.0, "muro": 1.9, "varal": 1.6, "carroca": 1.3}.get(n, .7), 3.6 if n == "lago" else 2.7 if n in CHAO else 1.1) for n, x, y in o if not n.startswith(("arvore", "arbusto", "flores", "pedra")) and n not in casas.DADOS]

    def pode(x, y):
        return (dist_caminho((x, y)) > .75 and dist_rio(x, y) > .25 and all(abs(x - a) > c + .2 or not -.5 < b - y + .4 < d for a, b, c, d in fixos)
                and not any(abs(x - a) < meia(n) + .3 and b - 2.2 < y < b + .7 for n, a, b in PREDIOS) and all(math.hypot(x - a, y - b) > .5 for a, b in RESERVADOS))
    o = [q for q in o if not q[0].startswith("flores") or pode(q[1], q[2])]
    x, y, _, _ = PRACA; o = [(n, x + 7.7, y - 3.0) if (n, a, b) == ("lampiao", x + 5.2, y - 3.7) else (n, a, b) for n, a, b in o]      # longe da moita e do toldo da banca
    o += vegetacao.semear(330, COLUNAS, LINHAS, pode, 24)
    for _ in range(46):                                              # taboas nas margens do rio
        x = r.uniform(1, COLUNAS - 1); sul = r.random() < .6
        if abs(x - PONTE_X) > 2.2:
            o.append(("taboa", x, (rio_centro(x * T) + (rio_meia(x * T) + 5 if sul else 9 - rio_meia(x * T))) / T))
    o += [("taboa", 19.6, 41.5), ("taboa", 20.2, 41.8), ("taboa", 24.3, 41.4), ("taboa", 24.8, 40.9)]
    o.append(("ponte", PONTE_X, (rio_centro(PONTE_X * T) + ponte_comp() / 2) / T))
    o = [q for q in o if q[0] in ("gruta", "ponte") or mapa.dist_segmento(q[1:], *SOLEIRA) > 1.1]
    return mapa.abrir({"linhas": tiles(), "objetos": sorted(o, key=lambda p: p[2])}, SAIDAS)


def ponte_comp():
    return int(2 * rio_meia(PONTE_X * T)) + 30


def aguas():
    """Lista de (nome, quadros, x, y do canto) e caixas sólidas, em pixels."""
    pedras = [(300, -6, 1), (640, 14, 2), (905, -12, 3), (1420, 8, 1), (1760, -10, 2), (2080, 12, 1), (2430, -4, 3)]
    qs, y0 = agua.rio(COLUNAS * T, rio_centro, rio_meia, pedras=pedras); metade = COLUNAS * T // 2; h = qs[0].height
    lista = [(f"rio{i}", [q.crop((i * metade, 0, i * metade + metade, h)) for q in qs], i * metade, y0) for i in (0, 1)]
    lx, ly = next((x, y) for n, x, y in objetos() if n == "lago"); lg = agua.lago(); lista.append(("lago", lg, round(lx * T) - 88, round(ly * T) - 112))
    caixas = []
    for x in range(0, COLUNAS * T, 32):
        if abs(x + 16 - PONTE_X * T) > 46:
            caixas.append((x, round(rio_centro(x + 16) - rio_meia(x + 16)) + 4, 32, round(2 * rio_meia(x + 16)) - 8))
    px, c0, meia_r = round(PONTE_X * T), rio_centro(PONTE_X * T), rio_meia(PONTE_X * T)
    for x0, x1 in ((PONTE_X * T - 62, PONTE_X * T - 34), (PONTE_X * T + 34, PONTE_X * T + 62)):          # fecha os vãos ao lado da ponte
        caixas.append((round(x0), round(c0 - meia_r) - 10, round(x1 - x0), round(2 * meia_r) + 20))
    for i in range(0, 176, 16):
        ys = [y for y in range(112) if lg[0].getpixel((i + 8, y))[3]]
        if len(ys) > 14:
            caixas.append((lista[2][2] + i, lista[2][3] + ys[0] + 5, 16, len(ys) - 12))
    return lista, caixas


def imagem(nome):
    n = "placa" if nome == "placa_vila" else nome
    if n == "ponte":
        return agua.ponte(ponte_comp())
    pasta = "vila/" if n in casas.PREDIOS or n in casas.OBJETOS or n in casas.ANIMADOS else ""
    im = Image.open(f"{m.SAIDA}/{pasta}{n}.png" if pasta else vegetacao.arte(n)).convert("RGBA")
    return im.crop((0, 0, casas.ANIMADOS[n][1], im.height)) if n in casas.ANIMADOS else im


def previa(c, arq):
    ts = m.tileset(); liso = m.tile_liso(ts[(True,) * 4]); im = Image.new("RGBA", (COLUNAS * T, LINHAS * T))
    for j, l in enumerate(c["linhas"]):
        for i, (k, v) in enumerate(l):
            im.paste(liso if v == "liso" else ts[k].transpose(Image.FLIP_LEFT_RIGHT) if v == "espelhado" else ts[k], (i * T, j * T))
    for _, qs, x, y in aguas()[0]:
        im.paste(qs[0], (x, y), qs[0])
    c = {**c, "objetos": [q for q in c["objetos"] if q[0] != "lago"]}
    for n, x, y in sorted(c["objetos"], key=lambda o: (0 if o[0] in CHAO else 1, o[2])):
        p = imagem(n); im.paste(p, (round(x * T - p.width / 2), round(y * T - p.height)), p)
        if n == "moinho":
            q = Image.open(f"{m.SAIDA}/vila/pas.png").crop((144, 0, 288, 144)); im.paste(q, (round(x * T) - 72, round(y * T) - p.height + 66 - 72), q)
    for n, (x, y) in MORADORES.items():
        p = Image.open(f"{m.SAIDA}/{n}.png").convert("RGBA").crop((0, 0, 80, 80)); im.paste(p, (round(x * T) - 40, round(y * T) - 65), p)
    im.convert("RGB").save(arq)


if __name__ == "__main__":
    c = cena(); n = [o[0] for o in c["objetos"]]; print({k: n.count(k) for k in sorted(set(n))}, len(n)); previa(c, sys.argv[1])
