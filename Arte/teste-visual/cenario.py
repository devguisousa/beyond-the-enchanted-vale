"""Gera a casa e o cenário de teste (base de 640x360, tile de 32 px)."""
import json
import math
import os
import random
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "png")
W, H = 640, 360


def c(h, a=255):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)


GRAMA = [c(x) for x in ("#4f8a5a", "#69a062", "#7fb06c", "#8cbb73", "#a2c880")]
FOLHA = [c(x) for x in ("#16302c", "#1f4537", "#2d5f43", "#447f52", "#66a35f", "#93c272")]
OUTONO = [c(x) for x in ("#2a3322", "#46502b", "#6b7434", "#93973f", "#bdb956", "#dfd583")]
MADEIRA = [c(x) for x in ("#2f1c22", "#4b2f2d", "#6a4437", "#8a5f45", "#aa7d57", "#c79d72")]
TELHA = [c(x) for x in ("#251f29", "#3a3039", "#51434a", "#6a5858", "#86716a", "#a48f7f")]
PEDRA = [c(x) for x in ("#2d2b32", "#4a464a", "#6b645f", "#8d8476", "#aea48f", "#cdc4ab")]
TERRA = [c(x) for x in ("#7d6146", "#a5855c", "#c2a273", "#d3b684", "#e2cb9c")]
MUSGO = [c(x) for x in ("#3a5a38", "#577a42", "#7c9c50")]
VIDRO = [c(x) for x in ("#22364a", "#355a70", "#5b8b9b", "#a5cdc9")]


def nova(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def ret(im, x, y, w, h, cor):
    im.paste(cor, (int(x), int(y), int(x + w), int(y + h)))


def ponto(im, x, y, cor):
    x, y = int(x), int(y)
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), cor)


def contornar(im, cor):
    """Contorno de 1 px por fora do desenho."""
    o = im.copy()
    a = im.getchannel("A").load()
    for y in range(im.height):
        for x in range(im.width):
            if a[x, y] == 0 and any(0 <= x + i < im.width and 0 <= y + j < im.height and a[x + i, y + j] == 255
                                    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o.putpixel((x, y), cor)
    return o


# ---------------------------------------------------------------- casa
def casa():
    r = random.Random(11)
    im = nova(224, 216)
    x0, x1 = 16, 208            # paredes: 192 px = 6 tiles
    base, alto_pedra, topo_parede = 200, 14, 108
    # paredes de tábuas
    y, n = topo_parede, 0
    while y < base - alto_pedra:
        for x in range(x0, x1):
            t = 3 if n % 3 else 2
            im.putpixel((x, y), MADEIRA[4 if n % 9 < 5 and r.random() < .06 else t])
        ret(im, x0, y, x1 - x0, 1, MADEIRA[4])
        for yy in range(y + 1, min(y + 8, base - alto_pedra)):
            tom = 3 if yy < y + 5 else 2
            ret(im, x0, yy, x1 - x0, 1, MADEIRA[tom])
        ret(im, x0, min(y + 8, base - alto_pedra - 1), x1 - x0, 1, MADEIRA[1])
        for _ in range(3):      # emendas e veios
            xx = r.randrange(x0 + 6, x1 - 6)
            ret(im, xx, y + 1, 1, 7, MADEIRA[1])
            xx = r.randrange(x0 + 6, x1 - 22)
            ret(im, xx, y + 3 + r.randrange(3), r.randrange(6, 15), 1, MADEIRA[2])
        y += 9
        n += 1
    # sombra do beiral
    for yy, k in ((topo_parede, 0), (topo_parede + 1, 0), (topo_parede + 2, 0)):
        ret(im, x0, yy + 6, x1 - x0, 1, MADEIRA[1])
    ret(im, x0, topo_parede + 9, x1 - x0, 4, MADEIRA[2])
    # base de pedras
    ret(im, x0 - 2, base - alto_pedra, x1 - x0 + 4, alto_pedra, PEDRA[1])
    for fila in range(2):
        x = x0 - 2 - (5 if fila else 0)
        while x < x1 + 2:
            w = r.randrange(9, 17)
            a, b = max(x, x0 - 2), min(x + w - 1, x1 + 2)
            if b > a:
                yy = base - alto_pedra + fila * 7
                ret(im, a, yy, b - a, 6, PEDRA[r.choice((2, 3, 3))])
                ret(im, a, yy, b - a, 1, PEDRA[4])
                ret(im, a, yy + 5, b - a, 1, PEDRA[2])
            x += w
    # vigas
    for x in (x0, 86, 131, x1 - 7):
        ret(im, x, topo_parede, 7, base - topo_parede - 3, MADEIRA[2])
        ret(im, x, topo_parede, 2, base - topo_parede - 3, MADEIRA[4])
        ret(im, x + 6, topo_parede, 1, base - topo_parede - 3, MADEIRA[0])
        ret(im, x - 1, topo_parede + 12, 1, base - topo_parede - 15, MADEIRA[1])
    # porta
    ret(im, 96, 134, 32, 66, MADEIRA[0])
    for i in range(4):
        ret(im, 98 + i * 7, 137, 6, 60, c("#6f3f36"))
        ret(im, 98 + i * 7, 137, 1, 60, c("#935a45"))
        ret(im, 104 + i * 7, 137, 1, 60, MADEIRA[0])
    for yy in (146, 180):
        ret(im, 98, yy, 28, 4, MADEIRA[1])
        ret(im, 98, yy, 28, 1, MADEIRA[3])
        ponto(im, 100, yy + 2, PEDRA[4]); ponto(im, 123, yy + 2, PEDRA[4])
    ret(im, 121, 165, 3, 4, c("#e8c069")); ret(im, 121, 168, 3, 1, c("#8a6234"))
    ret(im, 94, 131, 36, 4, MADEIRA[3]); ret(im, 94, 131, 36, 1, MADEIRA[5]); ret(im, 94, 135, 36, 1, MADEIRA[0])
    # degraus
    for i, (a, w) in enumerate(((92, 40), (88, 48))):
        ret(im, a, 197 + i * 6, w, 7, PEDRA[0]); ret(im, a + 1, 197 + i * 6, w - 2, 6, PEDRA[2])
        ret(im, a + 1, 197 + i * 6, w - 2, 3, PEDRA[4]); ret(im, a + 1, 197 + i * 6, w - 2, 1, PEDRA[5])
        for k in range(a + 12, a + w - 4, 14):
            ret(im, k, 199 + i * 6, 1, 4, PEDRA[1])
    # janelas (a direita está quebrada e remendada)
    for xj, quebrada in ((40, False), (152, True)):
        ret(im, xj, 136, 32, 32, MADEIRA[0])
        ret(im, xj + 2, 138, 28, 28, VIDRO[1])
        for i in range(28):
            for j in range(28):
                s = i + j
                if 14 < s < 20 or 23 < s < 26:
                    ponto(im, xj + 2 + i, 138 + j, VIDRO[2])
        ret(im, xj + 2, 138, 28, 3, VIDRO[0])
        ret(im, xj + 15, 138, 2, 28, MADEIRA[4]); ret(im, xj + 2, 151, 28, 2, MADEIRA[4])
        ret(im, xj - 3, 168, 38, 4, MADEIRA[4]); ret(im, xj - 3, 168, 38, 1, MADEIRA[5]); ret(im, xj - 3, 172, 38, 1, MADEIRA[0])
        ret(im, xj - 1, 133, 34, 3, MADEIRA[3]); ret(im, xj - 1, 133, 34, 1, MADEIRA[5])
        if quebrada:
            for i, j in ((17, 14), (18, 14), (18, 15), (19, 16), (20, 15), (21, 14), (21, 17), (22, 18), (20, 17), (19, 14), (20, 14), (22, 14), (22, 15), (21, 15), (21, 16), (20, 16), (19, 15), (23, 14), (23, 16)):
                ponto(im, xj + i + 1, 138 + j + 1, c("#141726"))
            d = ImageDraw.Draw(im)
            for k in range(5):
                d.line((xj - 2, 146 + k, xj + 33, 139 + k), fill=MADEIRA[(5, 4, 4, 3, 1)[k]])
    # vaso com flores na janela inteira
    ret(im, 42, 162, 28, 6, MADEIRA[2]); ret(im, 42, 162, 28, 1, MADEIRA[4])
    for i in range(26):
        ponto(im, 43 + i, 161 - r.randrange(3), FOLHA[r.choice((2, 3, 4))]); ponto(im, 43 + i, 161, FOLHA[3])
    for i in range(3, 26, 5):
        ret(im, 42 + i, 157 + i % 2, 2, 2, c("#e7a06a")); ponto(im, 42 + i, 157 + i % 2, c("#f7d9a0"))
    # telhado: água frontal em telhas de madeira, com cumeeira caída no meio
    topo, beiral = 22, 118
    for y in range(topo, beiral):
        f = (y - topo) / (beiral - topo)
        folga = int(20 * (1 - f) ** 1.4)
        for x in range(4 + folga, 220 - folga):
            cai = int(4 * math.sin(max(0, min(1, (x - 40) / 144)) * math.pi) * (1 - f))
            yy = y + cai
            fila = int((y - topo) // 9)
            pos = (y - topo) % 9
            rr = random.Random(fila * 977 + (x + (fila % 2) * 6 + fila * 3) // 12)
            tom = rr.choice((2, 3, 3, 3, 4))
            borda = (x + (fila % 2) * 6 + fila * 3) % 12
            if pos == 0:
                k = TELHA[min(5, tom + 1)]
            elif pos == 8 or borda == 0:
                k = TELHA[1]
            elif pos >= 6:
                k = TELHA[max(1, tom - 1)]
            else:
                k = TELHA[tom]
            if rr.random() < .035:
                k = TELHA[0] if pos > 1 else TELHA[1]      # telha que falta
            if yy < beiral:
                im.putpixel((x, yy), k)
    # musgo
    for mx, my, mr in ((38, 96, 12), (56, 108, 9), (176, 50, 11), (196, 92, 10), (120, 112, 7)):
        for _ in range(mr * 14):
            a, d = r.random() * 6.28, mr * math.sqrt(r.random())
            x, y = int(mx + d * 1.6 * math.cos(a)), int(my + d * .6 * math.sin(a))
            if 0 <= y < beiral and im.getpixel((x, y))[3]:
                ponto(im, x, y, MUSGO[2 if d < mr * .4 else r.choice((0, 1, 1))])
    ret(im, 4, beiral - 1, 216, 3, MADEIRA[1]); ret(im, 4, beiral - 1, 216, 1, MADEIRA[3])
    for x in range(26, 198):    # cumeeira
        cai = int(4 * math.sin(max(0, min(1, (x - 40) / 144)) * math.pi))
        for k in range(4):
            ponto(im, x, topo - 2 + cai + k, TELHA[(5, 4, 3, 1)[k]])
        if x % 16 == 0:
            ret(im, x, topo - 1 + cai, 1, 3, TELHA[1])
    # frontão sobre a porta
    for i in range(30):
        w = 2 + i * 1.05
        a, b = int(112 - w), int(112 + w)
        ret(im, a, 92 + i, b - a, 1, MADEIRA[2 if i % 6 else 1])
        for k, tom in ((0, 1), (1, 5), (2, 4), (3, 3), (4, 1)):
            ponto(im, a + k, 92 + i, TELHA[tom]); ponto(im, b - 1 - k, 92 + i, TELHA[max(0, tom - 1)])
    ret(im, 80, 121, 64, 3, MADEIRA[3]); ret(im, 80, 121, 64, 1, MADEIRA[5]); ret(im, 80, 124, 64, 1, MADEIRA[0])
    ret(im, 108, 107, 8, 8, MADEIRA[0]); ret(im, 109, 108, 6, 6, VIDRO[1]); ret(im, 109, 108, 3, 2, VIDRO[3]); ret(im, 112, 108, 1, 6, MADEIRA[3])
    # chaminé
    ret(im, 164, 4, 22, 34, PEDRA[1])
    for fila in range(5):
        for k in range(-1, 3):
            a = 164 + k * 9 + (fila % 2) * 4
            u, v = max(a, 164), min(a + 8, 186)
            if v > u:
                ret(im, u, 9 + fila * 6, v - u, 5, PEDRA[r.choice((2, 3, 3))]); ret(im, u, 9 + fila * 6, v - u, 1, PEDRA[4])
    ret(im, 161, 3, 28, 5, PEDRA[3]); ret(im, 161, 3, 28, 1, PEDRA[5]); ret(im, 161, 7, 28, 1, PEDRA[1]); ret(im, 167, 2, 16, 2, PEDRA[0])
    # hera na quina esquerda
    for i in range(150):
        yy = 118 + int(80 * r.random() ** .8)
        xx = 14 + int(r.random() * (4 + 9 * ((yy - 110) / 90)))
        ret(im, xx, yy, 2, 2, FOLHA[r.choice((1, 2, 3, 3, 4))])
    return contornar(im, c("#1d141c"))


# ---------------------------------------------------------------- árvore
def arvore(semente, esc=1.0, rampa=FOLHA):
    r = random.Random(semente)
    w, h = int(150 * esc), int(176 * esc)
    im = nova(w, h)
    cx, base = w // 2, h - 8
    # tronco com raízes
    alt = int(74 * esc)
    for j in range(alt):
        f = j / alt
        larg = 8 * esc + 13 * esc * max(0, (f - .72) / .28) ** 2 + 5 * esc * max(0, .25 - f) * 2
        des = math.sin(f * 3 + semente) * 2.4
        a, b = int(cx + des - larg), int(cx + des + larg)
        for x in range(a, b):
            g = (x - a) / max(1, b - a)
            tom = 3 if g < .22 else 2 if g < .62 else 1
            if (x * 7 + int(math.sin(j / 7 + x) * 3)) % 11 == 0:
                tom = max(0, tom - 1)
            if f < .34:
                tom = max(0, tom - 1)
            ponto(im, x, base - alt + j, MADEIRA[tom])
    for lado, comp in ((-1, 17), (1, 19), (-1, 10), (1, 8)):
        for i in range(int(comp * esc)):
            x = cx + lado * (10 * esc + i)
            for k in range(max(1, int(4 - i / 6))):
                ponto(im, x, base - 5 + i * .32 + k, MADEIRA[3 if k == 0 and lado < 0 else 2 if k == 0 else 1])
    # copa: grupos de folhas, cada um com seu volume
    grupos = []
    for a, d, rr in ((0, 0, 40), (200, 34, 27), (-20, 35, 27), (250, 34, 27), (290, 34, 27), (165, 30, 22), (15, 30, 22), (120, 22, 23), (60, 22, 23)):
        a = math.radians(a + r.randrange(-9, 10))
        grupos.append((cx + math.cos(a) * d * 1.18 * esc, 66 * esc + math.sin(a) * d * esc, rr * esc))
    grupos.sort(key=lambda g: -g[1])
    grupos = grupos[::1]
    # massas grandes de cor com borda recortada, poucas marcas de folha
    borda, veio = ruido(semente * 31 + 1, 3.2), ruido(semente * 31 + 2, 7)
    def massa(gx, gy, gr, tom_fixo=None):
        for y in range(int(gy - gr) - 3, int(gy + gr) + 4):
            for x in range(int(gx - gr) - 3, int(gx + gr) + 4):
                nx, ny = (x - gx) / gr, (y - gy) / (gr * .88)
                d = math.hypot(nx, ny) + (borda(x, y) - .5) * 4.6 / gr
                if d > 1:
                    continue
                if tom_fixo is not None:
                    ponto(im, x, y, rampa[tom_fixo])
                    continue
                luz = -nx * .52 - ny * .8 + math.sqrt(max(0, 1 - min(1, nx * nx + ny * ny))) * .40
                geral = -(gy - 62 * esc) / (100 * esc) - (gx - cx) / (200 * esc)
                v = luz * 1.25 + geral + (veio(x, y) - .5) * .5 + (borda(x + 50, y) - .5) * .42
                ponto(im, x, y, rampa[1 if v < -.42 else 2 if v < .36 else 3 if v < 1.12 else 4])
    for gx, gy, gr in grupos:
        massa(gx + 1, gy + 4 * esc, gr * 1.04, 0)
    for gx, gy, gr in sorted(grupos, key=lambda g: g[1]):
        massa(gx, gy, gr)
    for _ in range(int(70 * esc)):                 # marcas soltas de folha
        gx, gy, gr = r.choice(grupos)
        a, d = r.random() * 6.283, gr * .8 * math.sqrt(r.random())
        x, y = int(gx + math.cos(a) * d), int(gy + math.sin(a) * d * .85)
        if 2 < x < w - 4 and 2 < y < h - 3 and im.getpixel((x, y)) in rampa[1:5]:
            k = rampa.index(im.getpixel((x, y)))
            novo = rampa[min(5, k + 1) if math.sin(a) < 0 else max(0, k - 1)]
            for i, jj in ((0, 0), (1, 0), (2, 1), (-1, 1)):
                if im.getpixel((x + i, y + jj))[3]:
                    ponto(im, x + i, y + jj, novo)
    return contornar(im, c("#10221f") if rampa is FOLHA else c("#1d2318"))


# ---------------------------------------------------------------- objetos
def muro(n):
    r = random.Random(n)
    im = nova(n + 4, 40)
    ret(im, 2, 6, n, 30, PEDRA[1])
    for fila, (yy, hh) in enumerate(((6, 8), (15, 10), (26, 10))):
        x = 2 - r.randrange(8)
        while x < n + 2:
            w = r.randrange(11, 22)
            a, b = max(2, x), min(n + 2, x + w - 1)
            if b - a > 1:
                k = r.choice((2, 3, 3)) + (1 if fila == 0 else 0)
                ret(im, a, yy, b - a, hh, PEDRA[k]); ret(im, a, yy, b - a, 2 if fila == 0 else 1, PEDRA[min(5, k + 1)])
                ret(im, a, yy + hh - 2, b - a, 2, PEDRA[k - 1])
                ponto(im, a, yy, PEDRA[1]); ponto(im, b - 1, yy, PEDRA[1])
            x += w
    for _ in range(n):
        x = r.randrange(2, n)
        if math.sin(x / 13 + n) > .25:
            ret(im, x, 5 + r.randrange(5), 2, 1, MUSGO[r.randrange(3)])
    im = contornar(im, c("#1f1d24"))
    for x in range(1, n + 2, 2):
        k = r.randrange(5)
        ret(im, x, 37 - k, 1, k + 2, GRAMA[r.choice((0, 0, 1))])
    return im


def cerca(n):
    im = nova(n + 4, 34)
    for y in (12, 21):
        ret(im, 1, y, n, 4, MADEIRA[3]); ret(im, 1, y, n, 1, MADEIRA[5]); ret(im, 1, y + 3, n, 1, MADEIRA[1])
    for i, x in enumerate(range(3, n - 4, 24)):
        t = 5 + (i % 3)
        ret(im, x, t, 6, 32 - t, MADEIRA[3]); ret(im, x, t, 2, 32 - t, MADEIRA[4]); ret(im, x + 5, t, 1, 32 - t, MADEIRA[1]); ret(im, x + 1, t - 1, 4, 1, MADEIRA[5])
    return contornar(im, c("#24161c"))


def barril():
    im = nova(28, 34)
    for y in range(4, 32):
        l = 9 + int(2.4 * math.sin((y - 4) / 27 * math.pi))
        for x in range(14 - l, 14 + l):
            g = (x - 14 + l) / (2 * l)
            ponto(im, x, y, MADEIRA[4 if g < .25 else 3 if g < .6 else 2] if (x - 14) % 5 else MADEIRA[1])
        if y in (9, 10, 25, 26):
            for x in range(14 - l, 14 + l):
                ponto(im, x, y, PEDRA[3 if x < 12 else 1])
    for y in range(2, 7):
        l = int(9 * math.sqrt(max(0, 1 - ((y - 4) / 3) ** 2)))
        ret(im, 14 - l, y, 2 * l, 1, c("#3a6a7c") if 2 < y < 6 else MADEIRA[4])
    ret(im, 9, 4, 5, 1, c("#8fc0c4"))
    return contornar(im, c("#24161c"))


def toco():
    im = nova(44, 40)
    for y in range(18, 36):
        l = 12 + (y > 31) * 2
        for x in range(20 - l, 20 + l):
            ponto(im, x, y, MADEIRA[3 if x < 14 else 2 if x < 26 else 1] if (x * 5 + y // 4) % 7 else MADEIRA[1])
    for y in range(13, 23):
        l = int(12 * math.sqrt(max(0, 1 - ((y - 17.5) / 5) ** 2)))
        ret(im, 20 - l, y, 2 * l, 1, MADEIRA[5])
        if l > 6:
            ret(im, 20 - l + 4, y, 1, 1, MADEIRA[4]); ret(im, 20 + l - 5, y, 1, 1, MADEIRA[4])
    ret(im, 16, 17, 7, 1, MADEIRA[4])
    d = ImageDraw.Draw(im)                          # machado
    for k in range(3):
        d.line((22 + k, 15, 36 + k, 2), fill=MADEIRA[(5, 4, 2)[k]])
    ret(im, 17, 10, 9, 6, PEDRA[4]); ret(im, 17, 10, 9, 1, PEDRA[5]); ret(im, 17, 10, 2, 7, c("#e6e2d2")); ret(im, 24, 11, 2, 5, PEDRA[2])
    return contornar(im, c("#24161c"))


def lampiao():
    im = nova(20, 60)
    ret(im, 9, 18, 4, 39, MADEIRA[2]); ret(im, 9, 18, 1, 39, MADEIRA[4]); ret(im, 12, 18, 1, 39, MADEIRA[1])
    ret(im, 5, 4, 11, 14, PEDRA[0]); ret(im, 7, 7, 7, 9, c("#e9b25a")); ret(im, 8, 8, 3, 5, c("#fbe3a2")); ret(im, 4, 4, 13, 2, PEDRA[1]); ret(im, 8, 2, 5, 2, PEDRA[1])
    ret(im, 6, 55, 10, 3, PEDRA[2]); ret(im, 6, 55, 10, 1, PEDRA[4])
    return contornar(im, c("#1d1820"))


# ---------------------------------------------------------------- chão
def ruido(sem, esc):
    r = random.Random(sem)
    g = {}
    def v(i, j):
        if (i, j) not in g:
            g[(i, j)] = random.Random(i * 7919 + j * 104729 + sem).random()
        return g[(i, j)]
    def f(x, y):
        x, y = x / esc, y / esc
        i, j = math.floor(x), math.floor(y)
        a, b = x - i, y - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        return (v(i, j) * (1 - a) + v(i + 1, j) * a) * (1 - b) + (v(i, j + 1) * (1 - a) + v(i + 1, j + 1) * a) * b
    return f


def chao():
    r = random.Random(5)
    im = nova(W, H)
    n1, n2, n3 = ruido(1, 74), ruido(2, 13), ruido(3, 5)
    cam = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            v = n1(x, y * 1.5) + (n3(x, y) - .5) * .16
            k = GRAMA[4] if v > .74 else GRAMA[3] if v > .3 else GRAMA[2]
            # caminho: da porta até embaixo, com um ramo para a direita
            meio = 300 + 26 * math.sin((y - 180) / 46)
            d = abs(x - meio) - (19 + max(0, y - 200) * .06) if y > 188 else 99
            yb = 292 - 26 * math.sin((x - 300) / 100)
            d2 = abs(y - yb) * 1.15 - 17 if x > 300 else 99
            d = min(d, d2) + (n2(x, y) - .5) * 9 + (n3(x, y) - .5) * 5
            if d < 0:
                cam[y][x] = 1
                k = TERRA[1] if d > -1.6 else TERRA[2] if d > -4 else TERRA[4] if n2(x + 90, y * 2) > .78 else TERRA[3]
            im.putpixel((x, y), k)
    for _ in range(170):                            # pedrinhas e marcas do caminho
        x, y = r.randrange(W - 6), r.randrange(180, H - 4)
        if cam[y][x] and cam[y + 2][x + 4]:
            ret(im, x, y, r.randrange(2, 5), 1, TERRA[1]); 
            if r.random() < .4:
                ret(im, x, y - 1, 2, 1, TERRA[4])
    for _ in range(420):                            # tufos
        x, y = r.randrange(4, W - 8), r.randrange(8, H - 3)
        if cam[y][x] or cam[min(H - 1, y + 2)][x] or n1(x + 300, y) < .42:
            continue
        k = GRAMA[r.choice((0, 1, 1))]
        for i, hh in enumerate(r.choice(((2, 4, 3), (3, 5, 2, 3), (2, 3), (3, 2, 4, 2)))):
            ret(im, x + i * 2, y - hh, 1, hh, k)
    for y in range(3, H - 3):                       # grama invadindo a beira do caminho
        for x in range(3, W - 3):
            if cam[y][x] and not cam[y - 1][x] and r.random() < .5:
                ret(im, x, y, 1, r.randrange(1, 4), GRAMA[1])
            elif not cam[y][x] and cam[y - 1][x] and r.random() < .55:
                ret(im, x, y - r.randrange(1, 4), 1, 3, GRAMA[2])
    for cx, cy, cor in ((196, 262, "#f4ead2"), (442, 214, "#e8b04e"), (506, 334, "#f4ead2"), (214, 330, "#d9798a"), (590, 236, "#d9798a"), (420, 344, "#e8b04e"), (30, 300, "#e8b04e")):
        for _ in range(11):
            x, y = int(cx + r.gauss(0, 15)), int(cy + r.gauss(0, 7))
            if 2 < x < W - 4 and 2 < y < H - 4 and not cam[y][x]:
                ret(im, x, y + 1, 1, 3, GRAMA[0]); ret(im, x - 1, y, 3, 1, c(cor)); ponto(im, x, y - 1, c(cor)); ponto(im, x, y, c("#c9853f"))
    # horta
    for i in range(3):
        y = 224 + i * 17
        ret(im, 92 + 0, y, 0, 0, TERRA[0])
        for x in range(60, 164):
            t = 11 + int(1.6 * n3(x, y * 3))
            ret(im, x, y, 1, t, c("#5d4035")); ret(im, x, y, 1, 3, c("#7b5642")); ret(im, x, y + t - 2, 1, 2, c("#3f2a2a"))
        for x in range(67, 162, 13):
            if r.random() < .82:
                for a, b in ((0, 0), (-1, -1), (1, -1), (-2, -2), (2, -2), (-3, -2), (3, -2), (0, -1), (0, -2), (-1, -3), (1, -4), (0, -3)):
                    ponto(im, x + a, y + 4 + b, FOLHA[5 if b < -1 and a < 1 else 4 if a < 1 else 3])
                if i == 1:
                    ret(im, x, y + 3, 3, 3, c("#cf6a3c")); ponto(im, x, y + 3, c("#f0a868"))
    return im


def sombra(ch, elipses):
    """Sombra em massa única, tom mais escuro da própria superfície."""
    for cx, cy, rx, ry in elipses:
        n = ruido(int(cx), 5)
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if 0 <= x < W and 0 <= y < H and ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + (n(x, y) - .5) * .35 < 1:
                    p = ch.getpixel((x, y))
                    if p[3] == 255 and p[:3] not in SOMBRAS:
                        q = (int(p[0] * .52), int(p[1] * .66), int(p[2] * .72))
                        SOMBRAS.add(q)
                        ch.putpixel((x, y), q + (255,))


SOMBRAS = set()


def main():
    os.makedirs(SAIDA, exist_ok=True)
    ch = chao()
    objs = {"casa": casa(), "arvore1": arvore(3), "arvore2": arvore(8, .86), "arvore3": arvore(14, .94, OUTONO), "arvore4": arvore(21, 1.06),
            "muro": muro(128), "cerca": cerca(124), "barril": barril(), "toco": toco(), "lampiao": lampiao()}
    # nome, x e y do canto, linha de base para a ordem de desenho
    pos = [("arvore2", -34, -34), ("arvore4", 452, -58), ("arvore1", 60, -52), ("casa", 188, -2), ("arvore3", 540, 6), ("arvore2", 392, -70),
           ("barril", 168, 178), ("toco", 416, 178), ("lampiao", 346, 180), ("cerca", 50, 194), ("muro", 506, 206),
           ("arvore1", -96, 178), ("arvore4", 556, 214)]
    ordem = []
    for n, x, y in pos:
        im = objs[n]
        b = y + im.height
        if n.startswith("arvore"):
            sombra(ch, [(x + im.width * .5 + 16, b - 10, im.width * .42, 15)])
        elif n == "casa":
            sombra(ch, [(x + 118, b - 14, 122, 15)])
        elif n in ("barril", "toco"):
            sombra(ch, [(x + im.width * .5 + 5, b - 4, im.width * .5, 5)])
        elif n == "lampiao":
            sombra(ch, [(x + 16, b - 3, 11, 3)])
        elif n in ("muro", "cerca"):
            sombra(ch, [(x + im.width * .5 + 3, b - 3, im.width * .52, 5)])
        ordem.append({"n": n, "x": x, "y": y, "b": b - (10 if n == "casa" else 6)})
    ch.convert("RGB").save(os.path.join(SAIDA, "chao.png"))
    for n, im in objs.items():
        im.save(os.path.join(SAIDA, n + ".png"))
    ordem.sort(key=lambda o: o["b"])
    json.dump(ordem, open(os.path.join(SAIDA, "cena.json"), "w"))
    cena = ch.copy()
    p = Image.open(os.path.join(SAIDA, "heroi_1.png")).crop((0, 0, 64, 64))
    feito = False
    for o in ordem + [{"b": 999}]:
        if not feito and o["b"] > 278:
            cena.alpha_composite(p, (278, 216)); feito = True
        if "n" in o:
            im = objs[o["n"]]
            cx, cy = max(0, -o["x"]), max(0, -o["y"])
            cena.alpha_composite(im.crop((cx, cy, im.width, im.height)), (max(0, o["x"]), max(0, o["y"]))) if o["y"] + im.height <= H and o["x"] + im.width <= W else cena.paste(im, (o["x"], o["y"]), im)
    cena.convert("RGB").save(os.path.join(SAIDA, "cena_dia.png"))
    print({n: i.size for n, i in objs.items()})


if __name__ == "__main__":
    main()
