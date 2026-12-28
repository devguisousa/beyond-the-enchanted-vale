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


def recolorir(q, topo, d=None):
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
    if d is not None:                                      # sobras laranja na beira do cachecol, que pareciam cabelo na roupa
        import figurino as f
        seg, topo, x0, x1 = f.partes(antes, d); meio = (x0 + x1 + 1) / 2
        for (x, y), k in seg.items():
            r, g, b, a = q.getpixel((x, y)); alto = y - topo
            bolsa = d == 2 and x > meio and alto > 19 or d == 1 and x < meio + 3 and alto > 20 or d == 0 and x < meio + 1 and alto > 20
            boca = alto < 15 and seg.get((x, y + 1)) in ("pele", "rosto")
            if k in ("gola", "ponta") and alto > 12 and not boca and not (k == "ponta" and bolsa) and r > g * 1.3:
                v = (r * 1.1 + g + b) / 3; q.putpixel((x, y), (int(v * .60), min(255, int(v * 1.16)), min(255, int(v * 1.12)), 255))
    return q


_natural, _longo = [], []

# contorno do cabelo comprido, de perfil e de costas: linha a partir do alto da cabeça -> (esquerda, direita)
MOLDE = {2: {5: (-6, 7), 7: (-8, 5), 10: (-9, 2), 12: (-9, -1), 14: (-10, -1), 17: (-10, -2), 20: (-10, -3), 23: (-9, -4), 25: (-8, -5), 28: (-7, -6)},
         3: {5: (-6, 7), 7: (-8, 6), 9: (-9, 6), 11: (-9, 5), 14: (-10, 5), 17: (-9, 4), 20: (-8, 3), 22: (-6, 2), 24: (-5, 0), 28: (-4, -2)},
         4: {5: (-7, 6), 7: (-8, 7), 9: (-9, 8), 11: (-8, 7), 14: (-9, 7), 17: (-8, 7), 19: (-7, 6), 21: (-6, 5), 23: (-4, 4), 25: (-3, 3), 28: (0, 2)}}


def moldar(px, d, balanco):
    """Recorta o cabelo no contorno, que acompanha o balanço das pontas."""
    if d not in MOLDE:
        return px
    marcas, linhas, r = sorted(MOLDE[d]), {}, {}
    for (x, y), n in px.items():
        linhas.setdefault(y, {})[x] = n
    for y, fila in linhas.items():
        a = max([k for k in marcas if k <= y], default=marcas[0]); b = min([k for k in marcas if k >= y], default=marcas[-1]); u = (y - a) / (b - a) if b > a else 0
        vai = balanco * (max(0, y - 11.6) / 14) ** 1.5; lim = [round(MOLDE[d][a][k] + (MOLDE[d][b][k] - MOLDE[d][a][k]) * u + vai) for k in (0, 1)]
        fora = min(fila) - lim[1] if min(fila) > lim[1] else max(fila) - lim[0] if max(fila) < lim[0] else 0        # a ponta que escapou volta para dentro
        r.update({(x - fora, y): n for x, n in fila.items() if fora or lim[0] <= x <= lim[1]})
    return r


def penteado_natural():
    """Mechas do cabelo de sempre dos irmãos: redemoinho à direita, franja jogada e nuca curta."""
    import figurino as f
    if not _natural:
        _natural.extend(f.anel(95, 265, 8, 15, 5, var=1) + [f.mecha(a, b, w, vira=v, cima=c) for a, b, w, v, c in ((-86, 14, 5, 0, 0), (86, 14, 5, 0, 0), (-56, 13, 5, -14, .4), (-30, 12.4, 5.4, -20, .9), (-2, 12.4, 5.4, -26, 1.3), (24, 12.4, 5.2, 18, 1.1), (54, 13, 5, 20, .6))])
        _longo.extend(f.afinar([f.mecha(fi, fim, w, a, tom=k, ponta=.42, cima=c) for fi, fim, w, a, k, c in ((104, 23.5, 5, .6, .2, 0), (122, 27, 5.2, .3, 0, .2), (142, 26, 5, 0, .3, 0), (160, 29, 5.6, -.4, 0, .5), (181, 28, 5.4, -.4, -.2, .3), (199, 30, 5.4, -.4, 0, .6), (218, 27.6, 5.2, 0, .2, .1), (238, 28.4, 5, .3, 0, .3), (257, 24, 5, .6, 0, 0))], 6, 1.2, 186) + [f.mecha(-88, 21, 4.6, .4, cima=.6), f.mecha(88, 20, 4.4, .4, cima=.6), f.mecha(-76, 20.5, 3.6, 1, cima=.9, ponta=.6), f.mecha(76, 21.5, 3.4, 1, cima=.9, ponta=.6)])
    return _natural, _longo


def pentear(o, q, d, cabelo=None):
    """Refaz o alto da cabeça sem mudar a silhueta: mechas largas que saem do redemoinho, com brilho em arco."""
    import figurino as f
    seg, topo, x0, x1 = f.partes(q, d); ax = int((x0 + x1 + 1) / 2); cabelo = cabelo or FIO; px = {}
    tras, frente = f.tecer(d, penteado_natural()[0], vol=1.4, alto=.8, polo=(1.6, -.6), brilho=(4.2, 8))
    for (x, y), k in seg.items():
        if k == "cabelo" and o.getpixel((x, y))[3]:
            p = (x - ax, y - topo); n = frente.get(p, tras.get(p)); px[x, y] = 3 if n is None else min(4, n + (y == topo + 1 and n < 2))
    for (x, y), n in f.limpar(px).items():
        o.putpixel((x, y), tuple(cabelo[n]) + (255,))
    return o


def quadro(q, d, i, forca):
    """d: 0 sul, 1 sudeste, 2 leste, 3 nordeste, 4 norte. forca: quanto o cabelo balança."""
    import figurino as f
    topo, x0, x1 = achar_cabeca(q); guia = q; meio = (x0 + x1 + 1) / 2
    q = pentear(recolorir(q, topo, d), q, d)
    s = forca * math.sin(i / 8 * 4 * math.pi - .8)
    vento = -forca * 1.8 if d in (1, 2, 3) else 0          # ao andar de lado, vai para trás
    tras, frente = f.tecer(d, penteado_natural()[1], s, vento, vol=.5, nuca=0)
    tras, frente = moldar(tras, d, s + vento), moldar(frente, d, s + vento)
    corte = {0: 7, 1: 7, 2: 6}.get(d, 5)                   # o alto da cabeça continua o de sempre
    return f.por_cabelo(q, guia, d, topo, meio, {p: n for p, n in tras.items() if p[1] >= corte}, {p: n for p, n in frente.items() if p[1] >= corte + (abs(p[0]) < 5 if d > 2 else 0) and (d > 2 or p[0] < (99, 4, 1)[d])})


def pentear_folha(im):
    """O mesmo tratamento de cabelo no protagonista homem, em todos os quadros."""
    o = im.copy()
    for l in range(im.height // Q):
        for i in range(im.width // Q):
            c = (i * Q, l * Q, i * Q + Q, l * Q + Q); q = im.crop(c); o.paste(pentear(q.copy(), q, l % 5), c[:2])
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


def com_olhos(q, nome, iris):
    """Olhos pintados no corpo parado: depois de entrar a arma, já não daria para achar a cabeça."""
    import rosto
    guia = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); guia.alpha_composite(acoes.rot_heroi(nome), (14, 14)); r = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); r.alpha_composite(q, (14, 14)); d = m.DIRECOES.index(nome)
    return rosto.pintar_olhos(r, rosto.achar_olhos(guia, d), guia, iris).crop((14, 14, 66, 66))


def corpo_do(quem, iris):
    """Corpo parado de cada direção, com cabelo e olhos já tratados, e a cor da manga."""
    if quem == "heroi":
        def parada(nome):
            q = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); q.alpha_composite(acoes.rot_heroi(nome), (14, 14)); return com_olhos(pentear(q.copy(), q, m.DIRECOES.index(nome)).crop((14, 14, 66, 66)), nome, iris)
        return parada, None
    return lambda nome: com_olhos(quadro(acoes.rot_heroi(nome), m.DIRECOES.index(nome), 0, .3), nome, iris), MANGA


if __name__ == "__main__":
    folha().save(f"{m.SAIDA}/heroina.png")
