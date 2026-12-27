"""Lina, a irmã: 39 px de altura, a partir dos quadros do herói feitos no PixelLab.

O corpo é encurtado retirando fileiras e colunas inteiras, sempre as mesmas em todos os
quadros. Nada é redimensionado, então o traço e o passo continuam os do original.
Depois vêm as cores dela e as duas tranças. Pode ser trocada por uma versão do PixelLab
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


def tranca(o, x, y, alt, sway, luz=0):
    """Trança em gomos, com fita na ponta."""
    px = {}
    for j in range(alt):
        f = j / (alt - 1); cx = x + sway * f ** 1.4; g = j % 4
        w = 4 if g in (1, 2) else 3
        if j >= alt - 3:
            w = 3 if j < alt - 1 else 2
        for i in range(w):
            k = 1 if g == 1 and i == luz else 0 if g == 1 and i == luz + 1 else 3 if g == 0 or i == w - 1 else 2 if g == 3 else 1
            cor = FITA[0 if i == 0 else 1] if j == alt - 4 else h.FIO[k]
            px[(round(cx - w / 2) + i, y + j)] = cor
    for (a, b) in px:
        for i, j in ((1, 0), (-1, 0), (0, 1)):
            p = (a + i, b + j)
            if p not in px:
                o.putpixel(p, LINHA)
    for p, cor in px.items():
        o.putpixel(p, cor + (255,))


def quadro(q, d, i, forca):
    topo, x0, x1 = h.achar_cabeca(q)
    q = encurtar(cores(q, topo), round((x0 + x1 + 1) / 2))
    topo += len(FILEIRAS); s = forca * math.sin(i / 8 * 4 * math.pi - .8); v = -forca * 1.5 if d in (1, 2, 3) else 0
    tras, frente = Image.new("RGBA", q.size, (0, 0, 0, 0)), Image.new("RGBA", q.size, (0, 0, 0, 0))
    if d == 0:
        tranca(frente, x0 - .5, topo + 11, 14, s); tranca(frente, x1 + 2, topo + 11, 14, s)
    elif d == 1:
        tranca(tras, x1 + 1, topo + 11, 11, s + v * .5); tranca(frente, x0 + 1, topo + 11, 14, s + v)
    elif d == 2:
        tranca(frente, x0 + 3, topo + 11, 14, s + v * 1.3)
    elif d == 3:
        tranca(tras, x1 + 1, topo + 11, 10, s + v * .5); tranca(frente, x0 + 3, topo + 12, 14, s + v)
    else:
        tranca(frente, x0 + 2, topo + 12, 14, s); tranca(frente, x1, topo + 12, 14, s)
    o = Image.new("RGBA", q.size, (0, 0, 0, 0)); o.alpha_composite(tras); o.alpha_composite(q); o.alpha_composite(frente)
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
