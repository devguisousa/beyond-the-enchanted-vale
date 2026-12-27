"""Peças do caminho até o vilarejo, feitas por código com texturas já aprovadas.

Arbustos saem das copas das árvores, pedras saem do muro e a cobertura do portão
sai do telhado da casa. Assim o traço combina com o que veio do PixelLab.
"""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

b = m.base
MAD, PED, MUS = b.MADEIRA, b.PEDRA, b.MUSGO
ESCURO = b.c("#1a141f")


def peca(nome):
    return Image.open(f"{m.SAIDA}/{nome}.png").convert("RGBA")


def recorte_circulos(fonte, w, h, circulos, contorno, escuro=.62):
    """Recorta uma textura em forma de moita, com a parte de baixo na sombra."""
    n = b.ruido(w * 13 + h, 2.6)
    o = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(h):
        for x in range(w):
            if any(((x - cx) / r) ** 2 + ((y - cy) / (r * .86)) ** 2 + (n(x, y) - .5) * .55 < 1 for cx, cy, r in circulos):
                p = fonte.getpixel((x, y))
                if p[3]:
                    k = y / h + (n(x + 60, y) - .5) * .34
                    f = 1 if k < .58 else escuro if k > .84 else .8
                    o.putpixel((x, y), tuple(int(c * f) for c in p[:3]) + (255,))
    return b.contornar(o, contorno)


def arbusto(var):
    if var == 1:
        return recorte_circulos(peca("arvore1").crop((14, 18, 62, 50)), 48, 32, ((15, 19, 13), (31, 17, 14), (23, 12, 11)), b.c("#0f2426"))
    if var == 2:
        return recorte_circulos(peca("arvore1").crop((62, 26, 98, 52)), 36, 26, ((12, 15, 10), (23, 14, 11)), b.c("#0c1f24"))
    return recorte_circulos(peca("arvore2").crop((16, 18, 60, 48)), 44, 30, ((14, 18, 12), (29, 16, 13), (21, 11, 9)), b.c("#241c14"))


def pedra(var):
    x0, x1 = {1: (20, 48), 2: (57, 83), 3: (99, 113)}[var]
    t = peca("muro").crop((x0, 3, x1, 12))
    w, h = t.width + 2, t.height + 6
    o = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(h):
        for x in range(w):
            if abs(x - w / 2) ** 2.6 / (w / 2) ** 2.6 + abs(y - h / 2) ** 2.6 / (h / 2) ** 2.6 < .8:
                p = t.getpixel((min(t.width - 1, max(0, x - 1)), min(t.height - 1, y * t.height // h)))
                f = 1.16 if y < h * .35 else .72 if y > h * .72 else 1
                o.putpixel((x, y), tuple(min(255, int(c * f)) for c in p[:3]) + (255,)) if p[3] else None
    return b.contornar(o, ESCURO)


def poste(im, x, y, w, h, sem=1):
    r = random.Random(sem)
    for i in range(w):
        tom = 4 if i == 0 else 3 if i < w * .45 else 2 if i < w - 2 else 1
        b.ret(im, x + i, y, 1, h, MAD[tom])
    for _ in range(h // 5):                                   # veios
        i, j = r.randrange(1, w - 1), r.randrange(0, h - 6)
        b.ret(im, x + i, y + j, 1, r.randrange(3, 8), MAD[r.choice((1, 2))])
    b.ret(im, x, y, w, 1, MAD[5])


def viga(im, x, y, w, h, sem=2):
    r = random.Random(sem)
    for j in range(h):
        b.ret(im, x, y + j, w, 1, MAD[5 if j == 0 else 4 if j < 2 else 3 if j < h - 2 else 1])
    for _ in range(w // 7):
        b.ret(im, x + r.randrange(2, w - 14), y + r.randrange(2, h - 1), r.randrange(5, 14), 1, MAD[2])


def placa():
    """Placa de direções; a tábua de cima foi arrancada."""
    im = Image.new("RGBA", (56, 62), (0, 0, 0, 0))
    poste(im, 25, 8, 6, 52, 4)
    for x0, y0, w, lado in ((9, 24, 40, 1), (5, 37, 38, -1)):
        viga(im, x0, y0, w, 10, y0)
        for j in range(10):                                   # ponta em seta
            k = 5 - abs(j - 4.5)
            for i in range(int(k)):
                b.ponto(im, x0 + w + i if lado > 0 else x0 - 1 - i, y0 + j, MAD[4 if j < 3 else 3 if j < 8 else 1])
        for i in range(7, w - 7, 1):                          # letras gastas
            if (i * 7 + y0) % 5 < 3 and i % 6:
                b.ponto(im, x0 + i, y0 + 4 + (i * 3 + y0) % 3, MAD[1])
    for i, h in enumerate((3, 5, 2, 4, 1, 3)):                # resto da tábua arrancada
        b.ret(im, 23 + i * 2, 14, 2, h + 2, MAD[3 if i < 3 else 2])
    b.ret(im, 27, 16, 1, 1, PED[4])
    return b.contornar(im, ESCURO)


def portao():
    """Entrada do vilarejo: dois postes sobre pedras, viga e cobertura de telhas."""
    im = Image.new("RGBA", (168, 126), (0, 0, 0, 0))
    base = peca("muro")
    for x in (14, 142):
        poste(im, x, 28, 12, 86, x)
    viga(im, 6, 36, 156, 9, 5)
    viga(im, 20, 52, 128, 5, 6)
    for x, d in ((26, 1), (141, -1)):                         # mãos-francesas
        for i in range(13):
            b.ret(im, x + i * d, 58 + 12 - i, 3, 3, MAD[3 if d > 0 else 2])
    telha = peca("casa").crop((24, 60, 192, 82))
    for y in range(22):                                       # cobertura
        folga = max(0, 8 - y // 2)
        for x in range(folga, 168 - folga):
            p = telha.getpixel((x, y))
            if p[3]:
                im.putpixel((x, 12 + y), p)
    b.ret(im, 8, 11, 152, 2, MAD[1])
    for x0 in (8, 136):                                       # base de pedras
        pd = base.crop((20, 1, 44, 19)) if x0 == 8 else base.crop((57, 1, 81, 19))
        im.alpha_composite(pd, (x0, 106))
    for x in (70, 96):                                        # tabuleta pendurada
        b.ret(im, x, 57, 1, 6, PED[2])
    viga(im, 62, 62, 43, 17, 8)
    for i, j in ((74, 73), (75, 72), (76, 71), (77, 70), (78, 69), (79, 68), (80, 69), (81, 70), (82, 71), (83, 70), (84, 69), (85, 68), (86, 67), (87, 68), (88, 69), (89, 70), (90, 71), (91, 72), (92, 73)):
        b.ret(im, i, j, 1, 2, MAD[1])                         # montanhas entalhadas
    return b.contornar(im, ESCURO)


def marco(var):
    """Pedra em pé da civilização antiga, com sinais gravados."""
    w, h = ((26, 60), (22, 44), (30, 34))[var - 1]
    n, r = b.ruido(var * 91, 6), random.Random(var)
    im = Image.new("RGBA", (w + 4, h + 4), (0, 0, 0, 0))
    for y in range(h):
        f = y / h
        meio = w / 2 + (f - 1) * (3 if var == 1 else -4 if var == 2 else 2)
        larg = w / 2 * (.58 + .42 * min(1, f * 2.2)) * (1 if f < .92 else .96)
        for x in range(w):
            u = (x - meio) / larg
            if abs(u) + (n(x, y) - .5) * .18 < 1:
                v = .62 - .85 * u - .5 * f + (n(x + 40, y * 1.4) - .5) * .8
                b.ponto(im, x + 2, y + 2, PED[4 if v > .85 else 3 if v > .4 else 2 if v > -.05 else 1])
    if var < 3:                                               # sinais
        cx = w // 2 + 1
        for dx, dy in ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (-1, 2), (-2, 3), (-3, 4), (1, 2), (2, 1), (3, 0), (-2, 8), (-1, 8), (0, 8), (1, 8), (2, 8), (0, 10), (-1, 11), (1, 11), (0, 12)):
            b.ponto(im, cx + dx, 16 + dy + (4 if var == 1 else 0), PED[0])
            if (dx + dy) % 3 == 0:
                b.ponto(im, cx + dx + 1, 17 + dy + (4 if var == 1 else 0), PED[4])
    for _ in range(w * 5):                                    # musgo no topo e no pé
        x, y = r.randrange(w), int(r.random() ** 2 * h * .3) if r.random() < .55 else h - 1 - int(r.random() ** 2 * 9)
        if im.getpixel((x + 2, y + 2))[3]:
            b.ponto(im, x + 2, y + 2, MUS[r.randrange(3)])
    return b.contornar(im, ESCURO)


def flores(cor, sem):
    r, im = random.Random(sem), Image.new("RGBA", (56, 26), (0, 0, 0, 0))
    for _ in range(10):
        x, y = int(min(52, max(3, r.gauss(28, 13)))), int(min(20, max(3, r.gauss(12, 5))))
        b.ret(im, x, y + 1, 1, 3, b.GRAMA[0]); b.ret(im, x - 1, y, 3, 1, b.c(cor)); b.ponto(im, x, y - 1, b.c(cor)); b.ponto(im, x, y, b.c("#c9853f"))
    return im


def horta():
    im, n3 = Image.new("RGBA", (106, 50), (0, 0, 0, 0)), b.ruido(3, 5)
    c = b.c
    for i in range(3):
        y = 2 + i * 17
        for x in range(1, 105):
            t = 11 + int(1.6 * n3(x, y * 3))
            b.ret(im, x, y, 1, t, c("#5d4035")); b.ret(im, x, y, 1, 3, c("#7b5642")); b.ret(im, x, y + t - 2, 1, 2, c("#3f2a2a"))
        for x in range(8, 103, 13):
            for dx, dy in ((0, 0), (-1, -1), (1, -1), (-2, -2), (2, -2), (-3, -2), (3, -2), (0, -1), (0, -2), (-1, -3), (1, -4), (0, -3)):
                b.ponto(im, x + dx, y + 4 + dy, b.FOLHA[5 if dy < -1 and dx < 1 else 4 if dx < 1 else 3])
            if i == 1:
                b.ret(im, x, y + 3, 3, 3, c("#cf6a3c")); b.ponto(im, x, y + 3, c("#f0a868"))
    return im


def manchas(lado=768):
    """Manchas de tom do gramado: textura que se repete sem emenda."""
    def camada(sem, esc):
        q, vals = lado // esc, {}
        def v(i, j):
            k = (i % q, j % q)
            if k not in vals:
                vals[k] = random.Random(k[0] * 7919 + k[1] * 104729 + sem).random()
            return vals[k]
        def f(x, y):
            i, j = x // esc, y // esc
            u, w = (x % esc) / esc, (y % esc) / esc
            u, w = u * u * (3 - 2 * u), w * w * (3 - 2 * w)
            return (v(i, j) * (1 - u) + v(i + 1, j) * u) * (1 - w) + (v(i, j + 1) * (1 - u) + v(i + 1, j + 1) * u) * w
        return f
    g, p = camada(1, 96), camada(9, 6)
    im = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    for y in range(lado):
        for x in range(lado):
            k = g(x, (y * 3 // 2) % lado if False else y) + (p(x, y) - .5) * .16
            if k > .70:
                im.putpixel((x, y), (226, 240, 150, 26))
            elif k < .31:
                im.putpixel((x, y), (30, 70, 60, 24))
    return im


PECAS = {"arbusto1": lambda: arbusto(1), "arbusto2": lambda: arbusto(2), "arbusto3": lambda: arbusto(3), "pedra1": lambda: pedra(1), "pedra2": lambda: pedra(2),
         "pedra3": lambda: pedra(3), "placa": placa, "portao": portao, "marco1": lambda: marco(1), "marco2": lambda: marco(2), "marco3": lambda: marco(3),
         "flores1": lambda: flores("#f4ead2", 1), "flores2": lambda: flores("#e8b04e", 2), "flores3": lambda: flores("#d9798a", 3), "horta": horta}


def main():
    for n, f in PECAS.items():
        im = f()
        im.crop(im.getbbox()).save(f"{m.SAIDA}/{n}.png")
    manchas().save(f"{m.SAIDA}/manchas_grama.png")


if __name__ == "__main__":
    main()
