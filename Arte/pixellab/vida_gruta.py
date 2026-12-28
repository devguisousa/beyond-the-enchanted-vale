"""O que dá vida às grutas: cogumelos de luz, morcegos, goteiras, reflexos na água, névoa baixa e o brilho dos minérios.

Luz desenhada em degraus de borda dura, como os raios de sol de caverna.py. A Light2D da cena só completa.
"""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import brasas as br  # noqa: E402
import grao  # noqa: E402

c, TAU = br.c, br.TAU
LUME = [c(x) for x in ("#0b1f2c", "#12465a", "#1d8290", "#46c8b8", "#a4f2d4", "#f0fff0")]
TALO = [c(x) for x in ("#26303c", "#5b6e78", "#9fb4ac")]
PELO = [c(x) for x in ("#120e1a", "#2b2234", "#4a3a50", "#75607a")]
AGUA = [c(x) for x in ("#2f4a5e", "#4a7f92", "#86c4cc", "#d8f4ee")]


def vazio(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


# ------------------------------------------------------------------ cogumelos de luz
TUFOS = (((-7, 0, 9, 5, 0), (1, 1, 15, 7, .3), (9, 0, 6, 4, .6)), ((-9, 1, 6, 4, .1), (-2, 0, 11, 6, .5), (6, 1, 18, 6, .8), (11, 2, 5, 3, .2)), ((-4, 1, 7, 5, .4), (4, 0, 12, 5, 0)))


def cogumelos(qual, n=8):
    """Cada chapéu pulsa no próprio tempo. Quadros do apagado ao aceso: quem diz qual mostrar é a distância do herói."""
    L = []
    for i in range(n):
        T = br.Tela(40, 36, 50 + qual); forca = i / (n - 1)
        for x, y, alto, R, fase in TUFOS[qual]:
            cx, pe = 20 + x, 31 + y; torto = 1.6 * math.sin(fase * 9)
            for j in range(alto):
                f = j / alto
                for u in (-1, 0, 1) if R > 4 else (0, 1):
                    T.ponto(cx + torto * f + u, pe - j, TALO[2 if u < 0 else 1 if f < .8 else 0])
            for v in range(-R, 3):
                w = R * max(0, 1 - (v / (R * 1.02)) ** 2) ** .5 if v <= 0 else R * .82
                for u in range(int(-w), int(w) + 1):
                    k = 2.1 - u / R * .9 - v / R * .8 + forca * 1.9 - (1.4 if v > 0 else 0); T.ponto(cx + torto + u, pe - alto + v, LUME[max(1, min(5, int(k)))])
            for u, v in ((-R * .45, -R * .5), (R * .2, -R * .68), (R * .5, -R * .2)):
                T.ponto(cx + torto + u, pe - alto + v, LUME[5 if forca > .5 else 4])
            if forca > .3:                                       # lamelas acesas por baixo
                for u in range(int(-R * .6), int(R * .6) + 1, 2):
                    T.ponto(cx + torto + u, pe - alto + 2, LUME[4 if forca > .7 else 3])
        L.append(grao.contornar(T.im, LUME[0]))
    return L


def esporos(n=16):
    """Pontinhos de luz que sobem dos cogumelos acesos."""
    r = random.Random(3); P = [(r.uniform(-20, 20), r.random(), r.uniform(18, 44), r.uniform(0, 6)) for _ in range(13)]; L = []
    for i in range(n):
        im = vazio(56, 64); px = im.load()
        for x, z, alto, fs in P:
            q = (z + i / n) % 1; a, b = 28 + x * (.6 + .5 * q) + 3 * math.sin(q * 5 + fs), 58 - alto * q; k = 4 if q < .4 else 3 if q < .75 else 2
            px[int(a), int(b)] = LUME[k][:3] + (255 if q < .75 else 150,)
            if q < .3 and z > .5:
                px[int(a) + 1, int(b)] = LUME[3][:3] + (200,)
        L.append(im)
    return L


# ------------------------------------------------------------------ morcegos
def morcego(tipo, i):
    """0 e 1: pendurado, dormindo e de olho aberto. Depois, quatro batidas de asa. 32x24."""
    T = br.Tela(32, 24, 60)
    if tipo == "pendurado":
        for y in range(3, 17):
            f = (y - 3) / 13; w = 1.2 + 3.6 * math.sin(math.pi * min(1, f * 1.02)) ** .8
            for x in range(int(-w), int(w) + 1):
                T.ponto(16 + x, y, PELO[1 if x > w * .3 else 3 if x < -w * .4 and f < .7 else 2])
        for x, y in ((14, 2), (17, 2), (14, 1), (17, 1)):
            T.ponto(x, y, PELO[1])
        for y in range(15, 19):                                         # cabeça e orelhas, de ponta-cabeça
            for x in (-2, -1, 0, 1):
                T.ponto(16 + x, y, PELO[2 if x < 0 else 1])
        [T.ponto(x, y, PELO[1]) for x, y in ((13, 19), (13, 20), (18, 19), (18, 20))]
        if i:
            T.ponto(14, 17, c("#ffb84a")); T.ponto(16, 17, c("#ffb84a"))
    else:
        sobe = (-7, -2, 5, 1)[i]
        for s in (-1, 1):
            for k in range(13):
                q = k / 12; x = 16 + s * (1.5 + k); y = 12 + sobe * math.sin(q * 1.9) - 2.5 * math.sin(q * math.pi); alto = (6.5 - 4 * q) * (1 if (k // 3) % 2 else .68)
                for j in range(int(alto) + 1):
                    T.ponto(x, y + j, PELO[3 if j == 0 else 1 if j > alto * .6 else 2])
        for y in range(9, 17):
            for x in (-1, 0, 1):
                T.ponto(16 + x, y + sobe * -.15, PELO[2 if x < 1 else 1])
        [T.ponto(x, 8 + sobe * -.15, PELO[2]) for x in (15, 17)]; T.ponto(15, 11 + sobe * -.15, c("#ffb84a")); T.ponto(17, 11 + sobe * -.15, c("#ffb84a"))
    return grao.contornar(T.im, PELO[0])


# ------------------------------------------------------------------ água
def goteira(n=16):
    """A gota cai do teto, abre dois anéis e some. A linha do chão fica a 10 px da base."""
    L = []
    for i in range(n):
        im = vazio(32, 96); px = im.load(); chao = 86
        if i < 6:
            y = 4 + 82 * (i / 6) ** 2
            for k in range(1 + i // 2):
                px[16, max(0, int(y) - k)] = AGUA[3 if k == 0 else 2 if k < 3 else 1]
        else:
            q = (i - 6) / 9
            for g, ini in ((1, 0), (.6, .22)):
                R = 13 * g * max(0, q - ini) ** .6
                for a in range(48):
                    b = a / 48 * TAU
                    if R > 1 and (a * 7 + i) % 9 > q * 8:
                        px[int(16 + R * math.cos(b)), int(chao + R * .42 * math.sin(b))] = AGUA[3 if q < .3 else 2 if q < .6 else 1]
            for dx, h in ((-4, 9), (3, 12), (6, 6)):
                z = h * 4 * q * 1.4 * (1 - q * 1.4)
                if z > 0:
                    px[int(16 + dx * q * 1.6), int(chao - z)] = AGUA[3]
        L.append(im)
    return L


def reflexo(rx, ry, n=12):
    """Malha de luz que ondula por cima da poça."""
    n1, n2 = br.m.base.ruido(71, 9), br.m.base.ruido(72, 7); L = []
    for i in range(n):
        im = vazio(rx * 2, ry * 2); px = im.load(); a = i / n * TAU
        for y in range(ry * 2):
            for x in range(rx * 2):
                d = math.hypot((x - rx) / rx, (y - ry) / ry)
                if d < .86:
                    v = abs(n1(x * .6 + 4 * math.cos(a) + 20, y * 2.6 + 4 * math.sin(a) + 20) + n2(x * .6 - 3 * math.sin(a) + 40, y * 2.6 + 3 * math.cos(a) + 40) - 1)
                    if v < .012 and y < ry:
                        px[x, y] = AGUA[3][:3] + (190,)
                    elif v < .040:
                        px[x, y] = AGUA[1 if y > ry else 2][:3] + (130,)
        L.append(im)
    return L


def nevoa(w=320, h=96, sem=9):
    """Faixa de névoa rente ao chão, em dois tons. As pontas se encontram: dá para repetir de lado."""
    im = vazio(w, h); px = im.load(); r = random.Random(sem); B = [(r.uniform(0, w), r.uniform(h * .35, h * .72), r.uniform(26, 58), r.uniform(7, 14)) for _ in range(17)]; n = br.m.base.ruido(sem, 6)
    for y in range(h):
        for x in range(w):
            v = 0
            for a, b, rx, ry in B:
                dx = min(abs(x - a), w - abs(x - a)); d = (dx / rx) ** 2 + ((y - b) / ry) ** 2
                if d < 1:
                    v += (1 - d)
            v += (n(x // 2 % 80, y // 2) - .5) * .30
            if v > .22:
                px[x, y] = c("#a9b6cc")[:3] + (44 if v > 1.0 else 32 if v > .58 else 18,)
    return im


def cintila(n=30):
    """Faísca no veio do minério: acende uma vez a cada volta."""
    L = []
    for i in range(n):
        im = vazio(16, 16); px = im.load()
        for x, y, ini, cor in ((5, 9, 0, "#ffe6a0"), (11, 6, 13, "#fff4d8")):
            k = i - ini
            if 0 <= k < 6:
                R = (0, 1, 3, 2, 1, 0)[k]
                for d in range(-R, R + 1):
                    px[x + d, y] = c(cor if abs(d) < 2 else "#d89a48"); px[x, y + d] = c(cor if abs(d) < 2 else "#d89a48")
        L.append(im)
    return L


def exportar(pasta):
    os.makedirs(pasta, exist_ok=True); o = {}
    for k in range(3):
        o[f"cogluz{k}"] = cogumelos(k)
    o["esporos_luz"] = esporos(); o["morcego"] = [morcego("pendurado", 0), morcego("pendurado", 1)] + [morcego("voo", i) for i in range(4)]; o["goteira"] = goteira(); o["reflexo"] = reflexo(50, 22); o["nevoa"] = [nevoa(), nevoa(320, 96, 14)]
    o["cintila"] = cintila()
    for nome, L in o.items():
        for i, q in enumerate(L):
            q.save(f"{pasta}/{nome}_{i:02}.png")
    return o
