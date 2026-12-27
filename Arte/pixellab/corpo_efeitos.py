"""O que acontece em volta do corpo dos monstros: passo, pó, rastro de golpe, clarão e queda.

Tudo trabalha em pixels inteiros. Lascas e pedaços andam sem deformar.
"""
import math
import random
from PIL import Image
from corpo import TAU, base, suave

POEIRA = [base.c(x) for x in ("#ad9c7c", "#80705e", "#5b5150", "#3e3a42")]


def passo(f, amplitude, alto, apoio=.6):
    """Pé que pisa: no apoio recua por igual, na velocidade do chão; no ar, volta pelo alto. Devolve (x, altura)."""
    f %= 1
    if f < apoio:
        return amplitude * (1 - 2 * f / apoio), 0.0
    u = (f - apoio) / (1 - apoio); return amplitude * (2 * suave(u) - 1), alto * math.sin(u * math.pi) ** .8


def poeira(im, x, y, f, larg=22, sem=4, lascas=6, tons=POEIRA, frente=1.0):
    """Pó que se levanta rente ao chão e se rasga; f de 0 a 1."""
    r = random.Random(sem); n = base.ruido(sem + 70, 3.4); px = im.load(); o = 1 - (1 - f) ** 2
    n2 = base.ruido(sem + 71, 1.8); m = {}
    for i in range(13):                                                 # rolos de pó: um só volume, claro no alto e à esquerda
        u = r.uniform(-1, 1); a = x + (u * larg * (.35 + .85 * o)) + frente * larg * .25 * o; q = r.uniform(2.6, 6.2) * (.65 + .6 * math.sin(min(1, f + .25) * math.pi)) * (1.15 - .5 * abs(u)); z = y - r.uniform(0, 5) * (.4 + o) - 5 * o * (1 - abs(u))
        for j in range(int(z - q), int(min(im.height - 1, y + 1, z + q)) + 1):
            for l in range(int(a - q * 1.3), int(a + q * 1.3) + 1):
                e = ((l - a) / (q * 1.3)) ** 2 + ((j - z) / q) ** 2 + (n2(l, j) - .5) * .7
                if e < 1 and 0 <= l < im.width and j >= 0 and n(l + 5, j * 1.3) > f * 1.1 - .32 + max(0, e) * .22:
                    m[l, j] = max(m.get((l, j), -9), -((l - a) * .5 + (j - z)) / q + (n(l * 1.2, j) - .5) * 1.3)
    for p, v in m.items():
        px[p] = tons[0 if v > .62 else 1 if v > -.1 else 2]
    for i in range(lascas):
        a = r.uniform(-2.6, -.5); v = r.uniform(16, 34); l, j = int(x + math.cos(a) * v * f * 1.3), int(y - 2 + math.sin(a) * v * f * 1.5 + 34 * f * f)
        if f < .9 and j < y + 1:
            for p, q in ((0, 0), (1, 0), (0, 1), (1, 1))[:4 if i % 2 else 3]:
                if 0 <= l + p < im.width and 0 <= j + q < im.height:
                    px[l + p, j + q] = tons[1 if p + q == 0 else 3]
    return im


def rastro(im, cx, cy, raio, larg, a0, a1, tons, sem=3, achata=.92, atras=True):
    """Lua de ar deixada por um golpe: grossa na ponta e rasgada na cauda."""
    n = base.ruido(sem + 11, 2.6); px = im.load(); s = 1 if a1 > a0 else -1; t = abs(a1 - a0)
    for y in range(max(0, int(cy - raio) - 2), min(im.height, int(cy + raio) + 3)):
        for x in range(max(0, int(cx - raio) - 2), min(im.width, int(cx + raio) + 3)):
            dx, dy = x - cx, (y - cy) / achata; d = math.hypot(dx, dy); u = ((math.atan2(dy, dx) - a0) * s) % TAU / t
            if u <= 1 and raio - larg * u ** .8 < d <= raio + .4 and n(d * 1.8, u * 14) < .35 + u * .75 and (not atras or not px[x, y][3]):
                px[x, y] = tons[0 if u > .6 and d > raio - larg * u * .45 else 1 if u > .3 else 2]
    return im


def pedacos(im, f, chao, sem=5, tam=9, espalha=5, some=.75):
    """Quebra em lascas que caem até o chão e vão sumindo. Cada lasca anda inteira, sem deformar."""
    r = random.Random(sem); x0, y0, x1, y1 = im.getbbox() or (0, 0, 1, 1); S = [(r.uniform(x0, x1), r.uniform(y0, y1)) for _ in range(max(6, (x1 - x0) * (y1 - y0) // (tam * tam)))]
    g = {}; px = im.load()
    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[x, y][3]:
                g.setdefault(min(range(len(S)), key=lambda i: (S[i][0] - x) ** 2 + ((S[i][1] - y) * 1.3) ** 2), []).append((x, y))
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); q = o.load(); meio = (x0 + x1) / 2
    for i in sorted(g, key=lambda i: S[i][1]):
        P = g[i]; fundo = max(y for _, y in P); v = r.uniform(.6, 1.3); fim = some + r.uniform(-.25, .25)
        if f > fim:
            continue
        dy = int(min(chao - fundo, 90 * (f * v) ** 2)); dx = int((S[i][0] - meio) / max(8, (x1 - x0) / 2) * espalha * f * v); N = {(x + dx, y + dy) for x, y in P}; roi = max(0, (f - fim + .3) / .3)
        for x, y in P:
            a, z = x + dx, y + dy
            if 0 <= a < im.width and 0 <= z < im.height and not (roi and sum((a + j, z + l) in N for j, l in ((1, 0), (-1, 0), (0, 1), (0, -1))) < 4 * min(1, roi)):
                q[a, z] = px[x, y]
    return o


def recolorir(im, tons, f=1.0, sem=8, de_baixo=False, faixa=.35):
    """Troca as cores pela escala nova, em manchas que se espalham: virar pedra, secar, apodrecer."""
    n = base.ruido(sem + 90, 6); o = im.copy(); px = o.load(); x0, y0, x1, y1 = im.getbbox() or (0, 0, 1, 1); q = len(tons)
    for y in range(y0, y1):
        for x in range(x0, x1):
            p = px[x, y]; h = (y1 - y) / max(1, y1 - y0) if de_baixo else n(x, y)
            if p[3] and (h * (1 - faixa) + n(x + 30, y) * faixa if de_baixo else h) < f * 1.02:
                l = (p[0] * 3 + p[1] * 5 + p[2] * 2) / 10; px[x, y] = tons[min(q - 1, int((1 - min(.999, l / 200)) * q))]
    return o


def deslocar(im, dx, dy):
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); o.paste(im, (dx, dy)); return o


def clarao(im):
    """O instante da pancada: o corpo todo clareia, só o contorno continua escuro."""
    o = im.copy(); px = o.load()
    for y in range(o.height):
        for x in range(o.width):
            r, g, z, a = px[x, y]
            if a > 100 and r + g + z > 110:
                px[x, y] = tuple(int(v + (w - v) * .72) for v, w in zip((r, g, z), (255, 240, 214))) + (a,)
    return o


def folhear(partes, col=6):
    """Junta as partes na ordem da folha e diz onde cada uma começa: ([quadros], {parte: (primeiro, quantidade)})."""
    L, onde = [], {}
    for n, p in partes.items():
        onde[n] = (len(L), len(p)); L += p
    return L, onde
