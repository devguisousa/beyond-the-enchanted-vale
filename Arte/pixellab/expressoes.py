"""Expressões dos retratos das cenas, desenhadas por cima de cada original.

Só mexem no rosto: sobrancelha, pálpebra e boca. A pele de baixo é refeita com os tons vizinhos do próprio retrato, então o traço
continua o mesmo. Cada pessoa tem as suas medidas em ROSTOS; barba e bigode não têm a boca trocada.
"""
import math
import sys
from collections import deque
from PIL import Image

sys.dont_write_bytecode = True
TRACO, DENTRO, LINGUA, DENTE = (26, 14, 22, 255), (104, 22, 36, 255), (214, 96, 96, 255), (250, 244, 232, 255)
EXPRESSOES = ("feliz", "triste", "surpresa", "brava", "fechada", "calma")

# olhos: centro e meia-medida. sobrancelhas: caixa e lado de dentro. boca: caixa a refazer, centro e meia-largura
ROSTOS = {
    "edith": dict(olhos=((67, 74, 8, 6), (101, 74, 10, 6)), cenho=((61, 55, 77, 67, 1), (84, 55, 116, 67, -1)), boca=((72, 109, 107, 119), 89, 114, 13), idade=1),
    "ambrose": dict(olhos=((104, 58, 7, 4), (130, 58, 7, 4)), cenho=((95, 49, 114, 56, 1), (121, 49, 140, 56, -1)), boca=None, idade=1),
    "rowan": dict(olhos=((76, 93, 6, 9), (107, 93, 12, 10)), cenho=((68, 77, 80, 84, 1), (89, 74, 109, 83, -1)), boca=((75, 119, 101, 131), 87, 124, 9)),
    "thorne": dict(olhos=((84, 70, 7, 5), (112, 70, 10, 6)), cenho=((74, 56, 89, 63, 1), (95, 56, 122, 64, -1)), boca=((80, 101, 107, 113), 94, 105, 10)),
    "miguel": dict(olhos=((70, 111, 10, 14), (117, 111, 16, 14)), cenho=((63, 81, 76, 90, 1), (100, 80, 130, 90, -1)), boca=((76, 141, 111, 153), 93, 147, 13)),
    "cecilia": dict(olhos=((90, 85, 7, 7), (120, 84, 11, 8)), cenho=None, boca=((97, 103, 119, 118), 107, 111, 8)),
    "dalva": dict(olhos=((117, 71, 12, 8), (151, 72, 9, 8)), cenho=((107, 54, 134, 61, 1), (145, 56, 160, 63, -1)), boca=((120, 98, 149, 114), 135, 104, 10), idade=1),
    "garrick": dict(olhos=((89, 57, 5, 4), (114, 57, 9, 5)), cenho=((82, 49, 97, 58, 1), (100, 47, 127, 57, -1)), boca=None),
    "lina": dict(olhos=((71, 90, 8, 12), (112, 91, 15, 13)), cenho=None, boca=((73, 112, 104, 137), 88, 120, 10)),
    "morgana": dict(olhos=((85, 73, 7, 6), (115, 73, 11, 7)), cenho=((77, 58, 92, 67, 1), (97, 58, 114, 67, -1)), boca=((88, 97, 109, 109), 97, 102, 7)),
}


def luz(p):
    return p[0] * .4 + p[1] * .45 + p[2] * .15


def pele_de(im, caixa):
    """O tom que mais aparece em volta: quente, claro e opaco."""
    c = {}; x0, y0, x1, y1 = caixa
    for x in range(max(0, x0 - 4), min(im.width, x1 + 5)):
        for y in range(max(0, y0 - 6), min(im.height, y1 + 7)):
            p = im.getpixel((x, y))
            if p[3] and p[0] > 170 and p[0] - p[2] > 18 and p[1] > 110:
                c[p] = c.get(p, 0) + 1
    return max(c, key=c.get)


def eh_pele(p, pele):
    return p[3] and p[0] > 150 and p[0] >= p[1] and abs(p[0] - pele[0]) < 62 and abs(p[1] - pele[1]) < 74 and abs(p[2] - pele[2]) < 74 and p[0] - p[2] > 12


def refazer(im, mascara, pele):
    """Cobre os pontos com o tom de pele mais próximo, sem trazer linha nem brilho."""
    px = im.load(); dono = {}; fila = deque()
    for x, y in mascara:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + a, y + b)
            if q not in mascara and 0 <= q[0] < im.width and 0 <= q[1] < im.height and q not in dono:
                p = px[q]; rosado = p[0] - p[1] > pele[0] - pele[1] + 16; dono[q] = p if eh_pele(p, pele) and not rosado and luz(p) < luz(pele) + 8 else pele; fila.append(q)
    while fila:
        x, y = fila.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + a, y + b)
            if q in mascara and q not in dono:
                dono[q] = dono[x, y]; fila.append(q)
    for q in mascara:
        px[q] = dono.get(q, pele)


def ponto(im, x, y, k):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < im.width and 0 <= y < im.height and im.getpixel((x, y))[3]:
        im.putpixel((x, y), k)


def curva(im, x0, x1, y, alto, k=TRACO, larg=1, inclina=None):
    """Arco de x0 a x1: alto positivo sobe no meio, negativo desce."""
    n = int(abs(x1 - x0) * 2) + 1
    for i in range(n + 1):
        t = i / n; Y = y - alto * (1 - (2 * t - 1) ** 2)
        for j in range(larg if .12 < t < .88 else 1):
            x = x0 + (x1 - x0) * t; ponto(im, x, Y + j + (inclina(x) if inclina else 0), k)


def sobrancelhas(im, r, dentro, fora):
    """Sobe (negativo) ou desce cada ponta. A de dentro é a que muda a emoção."""
    if not r["cenho"]:
        return
    for x0, y0, x1, y1, lado in r["cenho"]:
        pele = pele_de(im, (x0, y0, x1, y1)); px = im.load(); pelos = {}
        for x in range(x0, x1):
            for y in range(y0, y1):
                p = px[x, y]
                if p[3] and not eh_pele(p, pele) and not (r.get("cabelo") and r["cabelo"](p)):
                    pelos[x, y] = p
        refazer(im, set(pelos), pele)
        for (x, y), p in pelos.items():
            t = (x - x0) / (x1 - x0); t = t if lado > 0 else 1 - t; ponto(im, x, y + round(fora + (dentro - fora) * t), p)


def palpebras(im, r, quanto, arco=0, cai=0):
    """quanto: 0 aberto, 1 fechado. arco positivo sorri com os olhos; negativo, olhar baixo."""
    for k, (cx, cy, w, h) in enumerate(r["olhos"]):
        inclina = lambda x: cai * h * .3 * (x - cx) / w * (1 if k else -1)          # positivo: a ponta de fora desce
        pele = pele_de(im, (cx - w, cy - h, cx + w, cy + h)); mask = set()
        for x in range(cx - w - 2, cx + w + 3):
            for y in range(cy - h - 2, cy + h + 3):
                if ((x - cx) / (w + 1.5)) ** 2 + ((y - cy) / (h + 1.5)) ** 2 < 1.12 and im.getpixel((x, y))[3]:
                    if quanto >= 1 or y < cy - h + 2 * h * quanto + inclina(x) - h * .3 * (1 - ((x - cx) / w) ** 2):
                        mask.add((x, y))
        # a linha do rosto, atrás do olho mais longe, não pode sumir
        borda = {q for q in mask if any(not im.getpixel((q[0] + a, q[1]))[3] for a in (-1, 1, -2, 2))}; refazer(im, mask - borda, pele)
        if quanto >= 1 and r.get("idade"):                                   # pálpebra de quem já viveu: um tom abaixo
            for q in mask - borda:
                if q[1] < cy:
                    im.putpixel(q, tuple(int(v * z) for v, z in zip(im.getpixel(q)[:3], (.93, .88, .86))) + (255,))
        y = cy - h + 2 * h * quanto if quanto < 1 else cy + (h * .35 if arco <= 0 else h * .2); a = arco * h * .55 if quanto >= 1 else h * .3; curva(im, cx - w, cx + w, y, a, TRACO, 2, inclina)
        if quanto >= 1:
            sombra = tuple(int(v * k) for v, k in zip(pele[:3], (.80, .70, .70))) + (255,); curva(im, cx - w + 2, cx + w - 2, y - h * .75, max(a, 1), sombra)
            for s in (-1, 1):
                ponto(im, cx + s * (w + 1), y + (1 if arco > 0 else -1), TRACO)


def boca(im, r, tipo):
    if not r["boca"]:
        return
    caixa, cx, cy, w = r["boca"]; x0, y0, x1, y1 = caixa; pele = pele_de(im, caixa); mask = {(x, y) for x in range(x0, x1) for y in range(y0, y1) if im.getpixel((x, y))[3]}
    borda = {q for q in mask if any(not im.getpixel((max(0, q[0] + a), q[1]))[3] for a in (-1, -2))}; refazer(im, mask - borda, pele); sombra = tuple(int(v * k) for v, k in zip(pele[:3], (.84, .68, .66))) + (255,)
    if tipo == "sorriso":
        curva(im, cx - w, cx + w, cy - 1, -w * .34, TRACO, 2); ponto(im, cx - w - 1, cy - 2, TRACO); ponto(im, cx + w + 1, cy - 2, TRACO); curva(im, cx - 3, cx + 3, cy + w * .34 + 4, -1, sombra)
    elif tipo == "triste":
        curva(im, cx - w * .75, cx + w * .75, cy + 2, w * .24, TRACO, 2); ponto(im, cx - w * .75 - 1, cy + 3, TRACO); ponto(im, cx + w * .75 + 1, cy + 3, TRACO); curva(im, cx - 3, cx + 3, cy + 6, 1, sombra)
    elif tipo == "firme":
        curva(im, cx - w * .8, cx + w * .8, cy + 1, w * .10, TRACO, 2); ponto(im, cx - w * .8 - 1, cy + 2, TRACO); curva(im, cx - 3, cx + 3, cy + 5, 0, sombra)
    elif tipo == "aberta":
        a, h = max(4, w * .42), max(5, w * .52)
        for y in range(int(-h) - 1, int(h) + 2):
            for x in range(int(-a) - 1, int(a) + 2):
                d = (x / a) ** 2 + (y / h) ** 2
                if d < 1.25:
                    ponto(im, cx + x, cy + 2 + y, TRACO if d > .74 else LINGUA if y > h * .35 else DENTRO)
    elif tipo == "neutra":
        curva(im, cx - w * .7, cx + w * .7, cy, -1.2, TRACO, 1); curva(im, cx - 3, cx + 3, cy + 4, 0, sombra)


def expressao(im, nome, qual):
    im = im.copy(); r = ROSTOS[nome]; f = max(1, r["olhos"][1][3] / 7)
    if qual == "feliz":
        sobrancelhas(im, r, -1, -1); palpebras(im, r, 1, 1); boca(im, r, "sorriso")
    elif qual == "triste":
        sobrancelhas(im, r, -round(2.4 * f), round(1.6 * f)); palpebras(im, r, .32, cai=1); boca(im, r, "triste")
    elif qual == "surpresa":
        sobrancelhas(im, r, -round(2.6 * f), -round(3 * f)); boca(im, r, "aberta")
    elif qual == "brava":
        sobrancelhas(im, r, round(2.2 * f), -round(1.2 * f)); palpebras(im, r, .27, cai=-1); boca(im, r, "firme")
    elif qual == "fechada":
        sobrancelhas(im, r, -1, 1); palpebras(im, r, 1, -1); boca(im, r, "neutra")
    elif qual == "calma":
        boca(im, r, "neutra")
    return im


if __name__ == "__main__":
    pasta, saida = sys.argv[1:3]; nomes = sys.argv[3:] or list(ROSTOS); W = Image.new("RGB", (7 * 330, len(nomes) * 300), (70, 90, 60))
    for j, n in enumerate(nomes):
        im = Image.open(f"{pasta}/{n}.png").convert("RGBA"); o = ROSTOS[n]["olhos"]; cx, cy = (o[0][0] + o[1][0]) // 2, o[0][1] + 14
        for i, q in enumerate((None,) + EXPRESSOES):
            c = (im if q is None else expressao(im, n, q)).crop((cx - 54, cy - 49, cx + 54, cy + 49)).resize((324, 294), 0); W.paste(c, (i * 330, j * 300), c)
    W.save(saida)
