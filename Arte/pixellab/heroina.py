"""Versão feminina do protagonista, a partir de todos os quadros do herói.

Acha a cabeça em cada quadro e acrescenta cabelo comprido, que balança com o passo.
O rosto, a altura e as animações são os mesmos, então tudo o que serve para um serve
para o outro. Pode ser trocada por uma versão do PixelLab quando houver saldo.
"""
import math
import random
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
    """Cabelo comprido em mechas: cada uma tem comprimento, curva e balanço próprios, e afina até a ponta."""
    r = random.Random(int(larg * 7 + alt * 3)); n = max(1, round(larg / 2.6)); px = {}
    ordem = sorted(range(n), key=lambda k: -abs(k - (n - 1) / 2))       # as de fora primeiro; as do meio por cima
    dados = [(r.uniform(-.14, .06), r.uniform(-.7, .7), r.uniform(0, 6.28), r.uniform(.8, 1.25)) for _ in range(n)]
    for k in ordem:
        falta, amp, fase, solto = dados[k]; u = (k + .5) / n; base = cx + (u - .5) * larg * .92; borda = abs(u - .5) * 2
        comp = max(4, int(alt * (1 + falta - borda * ponta * .22))); fecha = (cx - base) * ponta * .55; esp = min(3.6, larg / n + 1.3) if n > 1 else larg
        for j in range(comp):
            f = j / (comp - 1); w = esp * (1 if f < .5 else 1 - ((f - .5) / .5) ** 1.7 * .82)
            c = base + fecha * f ** 1.8 + sway * solto * f ** 1.6 + curva * math.sin(f * math.pi) + amp * math.sin(f * 4.2 + fase) * f
            x0 = int(math.floor(c - w / 2 + .5)); x1 = max(x0 + 1, int(math.floor(c + w / 2 + .5)))
            for x in range(x0, x1):
                e = (x - x0) / max(1, x1 - x0 - 1) if x1 - x0 > 1 else .5
                v = 1.25 + (u - luz) * 1.5 + (.75 if e > .8 else -.45 if e < .3 else 0) + f * .9 + (.5 if k % 2 else 0)
                if .10 < f < .30 and u < .72:                          # brilho no alto, quebrado de mecha em mecha
                    v -= 1.05 - (k % 3) * .25
                px[(x, y0 + j)] = FIO[max(0, min(4, int(v)))]
    if contorno:
        for (x, y) in px:
            for i, j in ((1, 0), (-1, 0), (0, 1)):
                p = (x + i, y + j)
                if p not in px and 0 <= p[0] < o.width and 0 <= p[1] < o.height:
                    o.putpixel(p, LINHA)
    for (x, y), c in px.items():
        if 0 <= x < o.width and 0 <= y < o.height:
            o.putpixel((x, y), c + (255,))


def pentear(o, q, d, cabelo=None):
    """Refaz o alto da cabeça: fios que saem do topo e acompanham o crânio, com brilho em arco."""
    import figurino as f
    seg, topo, x0, x1 = f.partes(q, d); meio = (x0 + x1 + 1) / 2; cabelo = cabelo or FIO
    # redemoinho de onde saem os fios, e mechas largas que descem dele
    cx, cy = meio + (2.5, -1.5, -3.5, -1, 0)[d], topo + (1.5, 1.5, 2, 3, 4)[d]; esq = [random.Random(k * 31 + 7 + d).uniform(-.5, .5) for k in range(40)]
    for (x, y), k in seg.items():
        if k != "cabelo" or not o.getpixel((x, y))[3]:
            continue
        dx, dy = x - cx + .01, y - cy; r = math.hypot(dx, dy * 1.1); a = math.atan2(dy + 1.5, dx) + .07 * r * (1 if dx < 0 else -1) * .35
        t = (a + math.pi) / (2 * math.pi) * 15; n = int(t) % 40; u = t - int(t); lado = (x - x0) / (x1 - x0)
        v = 1.15 + lado * 1.1 + esq[n] * .7 + (1.05 if u < .16 and r > 3 else .35 if u > .86 else 0) + max(0, y - topo - 8) * .16
        alto = topo + 3.6 + abs(x - (x0 + x1) / 2 + 2) * .22                 # arco de brilho, cortado pelas divisões das mechas
        if alto <= y < alto + 2.2 and lado < .74 and u > .2:
            v -= 1.1
        elif y < topo + 2:
            v += .5
        o.putpixel((x, y), tuple(cabelo[max(0, min(4, int(v)))]) + (255,))
    return o


def quadro(q, d, i, forca):
    """d: 0 sul, 1 sudeste, 2 leste, 3 nordeste, 4 norte. forca: quanto o cabelo balança."""
    topo, x0, x1 = achar_cabeca(q)
    q = pentear(recolorir(q, topo), q, d)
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


def folha_acoes_heroi(iris):
    """Ações do protagonista homem, com o cabelo e os olhos tratados antes."""
    def parada(nome):
        q = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); q.alpha_composite(acoes.rot_heroi(nome), (14, 14)); return com_olhos(pentear(q.copy(), q, m.DIRECOES.index(nome)).crop((14, 14, 66, 66)), nome, iris)
    return acoes.folha(parada)


def folha_acoes(iris):
    return acoes.folha(lambda nome: com_olhos(quadro(acoes.rot_heroi(nome), m.DIRECOES.index(nome), 0, .3), nome, iris), MANGA, "heroina")


if __name__ == "__main__":
    folha().save(f"{m.SAIDA}/heroina.png")
