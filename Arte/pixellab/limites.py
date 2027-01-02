"""Até onde dá para andar em cada mapa.

O limite sai do próprio cenário: a mata fechada da borda, os muros, as cercas e o que mais o mapa
marcar como barreira. Assim a parede fica onde o jogador já vê uma. O resultado é um contorno,
em pixels, que a Unity transforma em colisão.

Não confundir com a câmera: ela para na borda do desenho, e o herói para na borda da mata.
"""
import math
import random
import sys
from PIL import Image, ImageDraw, ImageFilter

sys.dont_write_bytecode = True

E = 8                                   # casas por tile
FOLGA = .45                             # distância do tronco até a parede
BORDA = 3.2                             # só a mata ligada à borda do mapa fecha o caminho
ALTO = 1.9                              # a cabeça do herói (50 px) nunca sai pelo alto do mapa
LADO = .7
# largura e altura da copa, em tiles, acima da base: serve para achar onde o herói sumiria
COPA = {"arvore1": (3.4, 1.5, 4.6), "arvore2": (3.4, 1.5, 4.6), "arvore5": (3.2, 1.3, 3.7), "arvore6": (3.2, 1.3, 3.7), "arvore3": (1.9, .7, 4.0), "arvore4": (1.9, 1.6, 4.0), "arvore8": (1.9, .7, 4.0), "arvore7": (1.4, .8, 2.3)}
SOLIDOS = {"muro": (1.85, .45), "cerca": (1.95, .4)}


def plantar(objetos, sebes, sem):
    """Sebe de moitas ao longo de cada linha, no lugar das plantas soltas que estavam ali."""
    r, novas = random.Random(sem), []
    for linha in sebes:
        for (x0, y0), (x1, y1) in zip(linha, linha[1:]):
            n = max(1, round(math.hypot(x1 - x0, y1 - y0) / .78))
            novas += [(r.choice(("arbusto1", "arbusto3", "arbusto4", "arbusto5")), x0 + (x1 - x0) * k / n + r.uniform(-.1, .1), y0 + (y1 - y0) * k / n + r.uniform(-.08, .08)) for k in range(n + (linha[-1] == (x1, y1)))]
    solta = lambda o: o[0].startswith(("capim", "samambaia", "cogumelos", "flores", "arbusto", "pedra")) and any(math.hypot(o[1] - x, o[2] - y) < .9 for _, x, y in novas)
    return [o for o in objetos if not solta(o)] + novas


def _tamanho(mod):
    return mod.COLUNAS * E + 1, mod.LINHAS * E + 1


def _disco(d, x, y, r, cor=255):
    d.ellipse([(x - r) * E, (y - r) * E, (x + r) * E, (y + r) * E], fill=cor)


def mata(mod, objetos, protegido):
    """Máscara da mata fechada: vãos entre troncos vizinhos e lugares cobertos por duas copas."""
    w, h = _tamanho(mod); arvores = [o for o in objetos if o[0].startswith("arvore")]; im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    perto = [[k for k in range(len(arvores)) if k > i and math.dist(arvores[i][1:], arvores[k][1:]) < mod.VAO] for i in range(len(arvores))]; c = [(x * E, (y - .15) * E) for _, x, y in arvores]
    for i, viz in enumerate(perto):
        _disco(d, c[i][0] / E, c[i][1] / E, FOLGA)
        for k in viz:
            d.line([c[i], c[k]], fill=255, width=round(FOLGA * 2 * E))
            for n in viz:
                if n in perto[k]:
                    d.polygon([c[i], c[k], c[n]], fill=255)
    copas = [[0] * w for _ in range(h)]
    for n, x, y in arvores:
        meia, baixo, alto = COPA[n][0] / 2, COPA[n][1], COPA[n][2]
        for j in range(max(0, int((y - alto + 1.2) * E)), min(h, int((y - baixo + .6) * E))):
            for i in range(max(0, int((x - meia + .3) * E)), min(w, int((x + meia - .3) * E))):
                copas[j][i] += 1
    px = im.load()
    for j in range(h):
        for i in range(w):
            if copas[j][i] > 1:
                px[i, j] = 255
    im = im.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3)); px = im.load()
    for j in range(h):
        for i in range(w):
            if px[i, j] and protegido(i / E, j / E):
                px[i, j] = 0
    # fica só o que encosta na faixa de borda: um bosque no meio do mapa continua aberto
    d = ImageDraw.Draw(im); b = int(BORDA * E)
    for j in range(h):
        for i in range(w):
            if px[i, j] == 255 and (i < b or j < b or i >= w - b or j >= h - b):
                ImageDraw.floodfill(im, (i, j), 128)
    return im.point(lambda v: 255 if v == 128 else 0)


def area(mod, objetos, partida, barreiras, protegido):
    """Máscara de onde o herói pode estar, a partir de um ponto do caminho."""
    w, h = _tamanho(mod); im = mata(mod, objetos, protegido); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, ALTO * E], fill=255); d.rectangle([0, 0, LADO * E, h], fill=255); d.rectangle([w - 1 - LADO * E, 0, w, h], fill=255); d.rectangle([0, h - 3, w, h], fill=255)
    for n, x, y in objetos:
        if n in SOLIDOS:
            a, b = SOLIDOS[n]; d.rectangle([(x - a) * E, (y - b) * E, (x + a) * E, y * E], fill=255)
    for a, b in barreiras:
        d.line([a[0] * E, a[1] * E, b[0] * E, b[1] * E], fill=255, width=3)
    # passagens mais estreitas que o corpo do herói não contam
    larga = im.filter(ImageFilter.MaxFilter(5)); ImageDraw.floodfill(larga, (int(partida[0] * E), int(partida[1] * E)), 77)
    m, moldura = 16, None; a = larga.point(lambda v: 255 if v == 77 else 0); moldura = Image.new("L", (w + 2 * m, h + 2 * m), 0); moldura.paste(a, (m, m))
    # tapa as frestas atrás de cercas e tira as pontas finas, onde o herói só ficaria entalado
    for filtro, n in ((ImageFilter.MaxFilter, 13), (ImageFilter.MinFilter, 13 + 14), (ImageFilter.MaxFilter, 14 + 5)):
        moldura = moldura.filter(filtro(n if n % 2 else n + 1))
    return moldura.crop((m, m, m + w, m + h))


def contorno(mascara):
    """Volta completa pela borda da área, em coordenadas de tile. Buracos no meio são ignorados."""
    w, h = mascara.size; px = mascara.load(); dentro = lambda i, j: 0 <= i < w and 0 <= j < h and px[i, j] > 0
    i0, j0 = next((i, j) for j in range(h) for i in range(w) if dentro(i, j))
    # anda pelas quinas das casas com a área sempre à direita
    p, lado, pts = (i0, j0), (1, 0), []
    while True:
        pts.append(p); dx, dy = lado
        frente_dir = dentro(p[0] + (dx - dy - 1) // 2 + (dx == 1 and 0), p[1] + (dy + dx - 1) // 2)
        frente_esq = dentro(p[0] + (dx + dy - 1) // 2, p[1] + (dy - dx - 1) // 2)
        if frente_esq:
            lado = (dy, -dx)
        elif not frente_dir:
            lado = (-dy, dx)
        dx, dy = lado; p = (p[0] + dx, p[1] + dy)
        if p == (i0, j0):
            break
    return [(a / E, b / E) for a, b in simplificar(pts + [pts[0]], 1.1)[:-1]]


def simplificar(pts, tolerancia):
    """Douglas-Peucker: tira os pontos que quase não mudam o contorno."""
    fica, pilha = {0, len(pts) - 1}, [(0, len(pts) - 1)]
    while pilha:
        a, b = pilha.pop(); (x0, y0), (x1, y1) = pts[a], pts[b]; c = math.hypot(x1 - x0, y1 - y0); pior, k = 0, None
        for i in range(a + 1, b):
            x, y = pts[i]; dist = abs((x1 - x0) * (y0 - y) - (x0 - x) * (y1 - y0)) / c if c else math.hypot(x - x0, y - y0)
            if dist > pior:
                pior, k = dist, i
        if pior > tolerancia:
            fica.add(k); pilha += [(a, k), (k, b)]
    return [pts[i] for i in sorted(fica)]


def do_mapa(mod, objetos):
    """Contorno de um mapa (mapa ou vila_mapa), em pixels, com a origem no alto à esquerda."""
    livre = lambda x, y: mod.dist_caminho((x, y)) < .9 or any(math.hypot(x - a, y - b) < r for a, b, r in mod.LIVRES)
    return [(round(x * mod.T), round(y * mod.T)) for x, y in contorno(area(mod, objetos, mod.PARTIDA, mod.BARREIRAS + [p for linha in mod.SEBES for p in zip(linha, linha[1:])], livre))]


if __name__ == "__main__":
    import mapa
    import vila_mapa
    for mod, arq in ((mapa, sys.argv[1]), (vila_mapa, sys.argv[2])):
        c = mod.cena(); mod.previa(c, arq); im = Image.open(arq).convert("RGB"); pts = do_mapa(mod, c["objetos"]); fora = Image.new("L", im.size, 255)
        ImageDraw.Draw(fora).polygon(pts, fill=0); im = Image.composite(Image.blend(im, Image.new("RGB", im.size, (20, 14, 46)), .5), im, fora)
        ImageDraw.Draw(im).line(pts + [pts[0]], fill=(255, 60, 120), width=5); im.save(arq); print(arq, len(pts), "pontos")
