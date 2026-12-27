"""Versão feminina do protagonista, a partir de todos os quadros do herói.

Acha a cabeça em cada quadro e acrescenta cabelo comprido, que balança com o passo.
O rosto, a altura e as animações são os mesmos, então tudo o que serve para um serve
para o outro. Pode ser trocada por uma versão do PixelLab quando houver saldo.
"""
import math
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import acoes  # noqa: E402

Q = m.Q
FIO = [(222, 134, 78), (194, 102, 58), (156, 74, 47), (112, 50, 39), (74, 32, 32)]
LINHA = (16, 12, 24, 255)
MANGA = [m.base.c(x) for x in ("#b0747c", "#8c5260", "#673848", "#452434")]


def achar_cabeca(q):
    """Topo e lados da cabeça, pelos pixels de cabelo do alto."""
    bb = q.getbbox()
    topo = bb[1]
    xs = []
    for y in range(topo + 3, topo + 10):
        for x in range(bb[0], bb[2]):
            r, g, b, a = q.getpixel((x, y))
            if a and r > 90 and r > g * 1.45 and r - b > 48 and not (r > 230 and g > 165):
                xs.append(x)
    return topo, min(xs), max(xs)


def so_manchas_grandes(antes, depois, azuis, minimo=7):
    """O cachecol é uma mancha grande. Pixels soltos são pele do rosto ou das mãos: voltam à cor original."""
    falta = set(azuis)
    while falta:
        grupo, fila = set(), [falta.pop()]
        while fila:
            x, y = fila.pop(); grupo.add((x, y))
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    if (x + i, y + j) in falta:
                        falta.remove((x + i, y + j)); fila.append((x + i, y + j))
        if len(grupo) < minimo:
            for p in grupo:
                depois.putpixel(p, antes.getpixel(p))


def recolorir(q, topo):
    """Casaco vinho e cachecol verde-azulado. O cachecol ruivo, junto do cabelo, pareceria barba."""
    antes, q, azuis = q, q.copy(), []
    px = q.load()
    for y in range(q.height):
        for x in range(q.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            if b > r + 14 and b >= g - 6 and g > r:
                v = (r + g + b) / 3
                px[x, y] = (min(255, int(v * 1.36)), int(v * .80), int(v * .92), 255)
            elif topo + 14 <= y < topo + 33 and r > (138 if y < topo + 20 else 172) and r > g * 1.5 and r - b > 70:
                v = (r * 1.1 + g + b) / 3
                px[x, y] = (int(v * .60), min(255, int(v * 1.16)), min(255, int(v * 1.12)), 255); azuis.append((x, y))
    so_manchas_grandes(antes, q, azuis)
    return q


def massa(o, cx, y0, larg, alt, sway, curva=0.0, luz=.25, ponta=.55, contorno=True):
    """Cabelo em uma massa só: fios em tons, sem linhas pretas por dentro, e ponta irregular."""
    px = {}
    for j in range(alt):
        f = j / (alt - 1)
        w = larg * (.86 + .14 * min(1, f * 4)) * (1 - ponta * max(0, (f - .6) / .4) ** 1.5)
        c = cx + sway * f ** 1.6 + curva * math.sin(f * math.pi)
        for x in range(round(c - w / 2), round(c + w / 2)):
            u = (x - c + w / 2) / max(1, w)
            fio = round((u * larg)) % 4
            if f > .86 and fio == 3:
                continue                                   # pontas separadas
            v = abs(u - luz) * 1.5 + f * .28 + (.26 if fio == 3 else .10 if fio == 1 else 0)
            px[(x, y0 + j)] = FIO[0 if v < .22 and .1 < f < .55 else 1 if v < .55 else 2 if v < .95 else 3 if v < 1.32 else 4]
    if contorno:
        for (x, y) in px:
            for i, j in ((1, 0), (-1, 0), (0, 1)):
                p = (x + i, y + j)
                if p not in px and 0 <= p[0] < o.width and 0 <= p[1] < o.height:
                    o.putpixel(p, LINHA)
    for (x, y), c in px.items():
        if 0 <= x < o.width and 0 <= y < o.height:
            o.putpixel((x, y), c + (255,))


def quadro(q, d, i, forca):
    """d: 0 sul, 1 sudeste, 2 leste, 3 nordeste, 4 norte. forca: quanto o cabelo balança."""
    topo, x0, x1 = achar_cabeca(q)
    q = recolorir(q, topo)
    meio = (x0 + x1 + 1) / 2
    s = forca * math.sin(i / 8 * 4 * math.pi - .8)
    vento = -forca * 1.8 if d in (1, 2, 3) else 0          # ao andar de lado, vai para trás
    tras, frente = Image.new("RGBA", q.size, (0, 0, 0, 0)), Image.new("RGBA", q.size, (0, 0, 0, 0))
    if d == 0:
        massa(tras, meio, topo + 8, x1 - x0 + 5, 19, s, ponta=.25)
        massa(frente, x0 + .5, topo + 10, 3, 11, s * .5, -.6)
        massa(frente, x1 + 1, topo + 10, 3, 11, s * .5, .6, luz=0)
    elif d == 1:
        massa(tras, x0 + 5, topo + 8, 13, 20, s + vento, -1.4, ponta=.3)
        massa(frente, x0 + 2, topo + 10, 4, 13, s * .6 + vento * .6, -.8)
    elif d == 2:
        massa(tras, x0 + 5, topo + 7, 11, 21, s + vento * 1.3, -1.8, ponta=.35)
        massa(frente, x0 + 4, topo + 9, 7, 16, s + vento, -1.4)
    elif d == 3:
        massa(frente, meio - 1, topo + 9, x1 - x0 + 1, 18, s + vento * .8, -.8)
    else:
        massa(frente, meio, topo + 9, x1 - x0 + 2, 18, s)
    o = Image.new("RGBA", q.size, (0, 0, 0, 0))
    o.alpha_composite(tras); o.alpha_composite(q); o.alpha_composite(frente)
    return o


def folha():
    """Parado, andar e correr, na mesma ordem da folha do herói."""
    im = Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA")
    o = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for a, forca in enumerate((.3, .8, 1.8)):
        for d in range(5):
            for i in range(8):
                y = (a * 5 + d) * Q
                o.paste(quadro(im.crop((i * Q, y, i * Q + Q, y + Q)), d, i if a else 0, forca), (i * Q, y))
    return o


def folha_acoes():
    parada = lambda nome: quadro(acoes.rot_heroi(nome), m.DIRECOES.index(nome), 0, .3)
    return acoes.folha(parada, MANGA)


if __name__ == "__main__":
    folha().save(f"{m.SAIDA}/heroina.png")
    folha_acoes().save(f"{m.SAIDA}/heroina_acoes.png")
