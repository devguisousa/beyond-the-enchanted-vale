"""Lina, a irmã: 39 px de altura, a partir dos quadros do herói feitos no PixelLab.

O corpo é encurtado retirando fileiras e colunas inteiras, sempre as mesmas em todos os
quadros. Nada é redimensionado, então o traço e o passo continuam os do original.
Depois vêm as cores dela e as duas tranças, desenhadas à mão. Pode ser trocada por uma versão do PixelLab
quando houver saldo.
"""
import math
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import heroina as h  # noqa: E402
import rosto  # noqa: E402

Q, LINHA = m.Q, h.LINHA
FILEIRAS = (36, 39, 42, 45, 47, 50, 52, 55, 57, 60)        # fileiras retiradas do corpo
MOSTARDA = [(236, 186, 84), (205, 146, 56), (160, 104, 44), (108, 68, 40), (62, 38, 36)]
FITA = [(110, 176, 190), (58, 116, 138)]


def cores(q, topo):
    """Casaco mostarda, cachecol azul e cabelo um pouco mais vivo que o do irmão."""
    antes, q, azuis = q, q.copy(), []; px = q.load()
    for y in range(q.height):
        for x in range(q.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            if b > r + 14 and b >= g - 6 and g > r:
                v = (r + g + b) / 3
                px[x, y] = MOSTARDA[0 if v > 128 else 1 if v > 92 else 2 if v > 66 else 3 if v > 44 else 4] + (255,)
            elif topo + 14 <= y < topo + 33 and r > (138 if y < topo + 20 else 172) and r > g * 1.5 and r - b > 70:
                v = (r * 1.1 + g + b) / 3
                px[x, y] = (int(v * .50), min(255, int(v * 1.02)), min(255, int(v * 1.22)), 255); azuis.append((x, y))
            elif y < topo + 15 and r > g * 1.45 and r - b > 40 and r > 80:
                px[x, y] = (min(255, int(r * 1.10)), min(255, int(g * 1.06)), b, 255)
    h.so_manchas_grandes(antes, q, azuis)
    return q


def encurtar(q, meio, fileiras=FILEIRAS):
    """Retira as fileiras do corpo e duas colunas de cada lado do tronco. A cabeça fica inteira."""
    o = Image.new("RGBA", q.size, (0, 0, 0, 0)); y1 = Q - 1
    for y in range(Q - 1, -1, -1):
        if y in fileiras:
            continue
        lin = q.crop((0, y, Q, y + 1))
        if y > 35:
            e, d = meio - 5, meio + 4
            n = Image.new("RGBA", (Q, 1), (0, 0, 0, 0))
            n.paste(lin.crop((0, 0, e, 1)), (1, 0)); n.paste(lin.crop((e + 1, 0, d, 1)), (e + 1, 0)); n.paste(lin.crop((d + 1, 0, Q, 1)), (d, 0))
            lin = n
        o.paste(lin, (0, y1)); y1 -= 1
    return o


# Desenhos à mão: 0 claro a 4 escuro, f e F fita, . vazio. Cada linha se desloca com o balanço.
TRANCA = ("..12..", ".0113.", ".10123", ".11234", "..2123", ".21013", "201124", ".11234", "..3123", ".21013", ".1123.", ".1234.", "..fF..", "..FF..", "..12..", ".0113.", ".112..", "..12..", "..2...")
TRANCA_FINA = (".12.", ".013", "1124", ".123", "2013", "1124", ".123", ".213", ".12.", ".fF.", ".12.", "012.", ".12.", ".2..")
MECHA = ("12.", "012", "013", ".12", ".13", ".12", "..2")            # fios soltos ao lado do rosto


def cabelo(o, des, x, y, balanco=0.0, inclina=0.0, espelho=False):
    """Mecha desenhada, presa em cima e solta embaixo. Contorno preto só contra o fundo; sobre a roupa, uma sombra."""
    px, h_ = {}, len(des)
    for j, lin in enumerate(des):
        f = j / (h_ - 1); d = round(balanco * f ** 1.6 + inclina * f)
        for i, k in enumerate(lin[::-1] if espelho else lin):
            if k != ".":
                cor = FITA[0] if k == "f" else FITA[1] if k == "F" else h.FIO[min(4, int(k) + (1 if espelho and j % 4 == 0 else 0))]
                px[(x + i + d, y + j)] = cor
    for a, b in px:
        for i, j in ((1, 0), (-1, 0), (0, 1)):
            p = (a + i, b + j)
            if p in px or not (0 <= p[0] < Q and 0 <= p[1] < Q) or b == y and j == 0:
                continue
            q = o.getpixel(p)
            o.putpixel(p, LINHA if not q[3] else h.FIO[4] + (255,) if tuple(v & ~1 for v in q[:3]) in {tuple(v & ~1 for v in k) for k in h.FIO} else q if sum(q[:3]) < 120 else tuple(int(v * .62) for v in q[:3]) + (255,))
    for p, cor in px.items():
        if 0 <= p[0] < Q and 0 <= p[1] < Q:
            o.putpixel(p, cor + (255,))


def quadro(q, d, i, forca):
    topo, x0, x1 = h.achar_cabeca(q); meio = round((x0 + x1 + 1) / 2)
    o = encurtar(h.pentear(cores(q, topo), q, d), meio); topo += len(FILEIRAS)
    s = forca * 1.5 * math.sin(i / 8 * 4 * math.pi - 1.1); v = -forca * 1.6
    if d == 0:
        cabelo(o, TRANCA, x0 - 2, topo + 12, s, -.6); cabelo(o, TRANCA, x1 - 2, topo + 12, s, .6, True)
    elif d == 1:
        cabelo(o, TRANCA, x0 + 1, topo + 11, s + v, -.5); cabelo(o, MECHA, x0 + 3, topo + 8)
    elif d == 2:
        cabelo(o, TRANCA, x0 + 2, topo + 11, s + v * 1.4, -.8); cabelo(o, MECHA, x0 + 5, topo + 8)
    elif d == 3:
        tras = Image.new("RGBA", o.size, (0, 0, 0, 0)); cabelo(tras, TRANCA_FINA, x1 - 4, topo + 11, s + v * .4); tras.alpha_composite(o); o = tras
        cabelo(o, TRANCA, x0 + 2, topo + 12, s + v, -.4)
    else:
        cabelo(o, TRANCA, x0 + 1, topo + 12, s, -.6); cabelo(o, TRANCA, x1 - 5, topo + 12, s, .6, True)
    return o


def folha():
    """Parada e andando, nas cinco direções desenhadas."""
    im = Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA"); o = Image.new("RGBA", (Q * 8, Q * 10), (0, 0, 0, 0))
    for a, forca in enumerate((.3, 1.0)):
        for d in range(5):
            for i in range(8):
                y = (a * 5 + d) * Q
                q = im.crop((i * Q, y, i * Q + Q, y + Q))
                o.paste(rosto.pintar_olhos(quadro(q, d, i if a else 0, forca), rosto.achar_olhos(q, d), q, (86, 148, 96), len(FILEIRAS)), (i * Q, y))
    return o


if __name__ == "__main__":
    folha().save(f"{m.SAIDA}/lina.png")
