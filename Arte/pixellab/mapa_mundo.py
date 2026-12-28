"""Mapa do mundo no papel velho da família: tinta e aguada no que já foi visitado, carvão esfumado no resto (decisão 081)."""
import math
import random
import sys
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import interface  # noqa: E402

b, c, TAU = m.base, m.base.c, 2 * math.pi
W, H = 640, 400
PAPEL = [c(x) for x in ("#f3e4bd", "#e8d5a8", "#d8bf8c", "#bd9c6a", "#8e6a48")]
TINTA = [c(x) for x in ("#33202a", "#5a3a38", "#8a6248")]
CARVAO = [c(x) for x in ("#4c433f", "#756a5e", "#a39279")]
VERDE = [c(x) for x in ("#3f5c36", "#6b8a48", "#9db566", "#c9cf86")]
AGUA = [c(x) for x in ("#2c5470", "#4f86a0", "#8cbcc2", "#c4dcd0")]
TELHA = [c(x) for x in ("#7c3a30", "#b05e44", "#d8946a")]
OURO = [c(x) for x in ("#7a4c22", "#b98238", "#e4bc66")]
FONTE = "../../Jogo/Assets/_Project/Art/Fonts/Jersey10/Jersey10-Regular.ttf"

# nome, posição do nome, visitado
REGIOES = {
    "casa": ("Casa do pai", 214, 244, True), "vila": ("Vilarejo", 322, 220, True), "rio": ("Beira do rio", 412, 128, True),
    "mata": ("Mata Calada", 104, 252, False), "lago": ("Lago Fundo", 256, 366, False), "serra": ("Serra Alta", 250, 92, False),
    "campo": ("Campo Raso", 498, 232, False), "charco": ("Charco dos Lampiões", 476, 352, False), "mosteiro": ("Mosteiro do Sino", 516, 112, False),
}


CAVERNAS = ((66, 226), (150, 168), (318, 320), (204, 96), (288, 98), (560, 214), (416, 340), (596, 100))


class Pena:
    """Traço à mão. A tinta engrossa e afina; o carvão falha e deixa pó em volta."""
    def __init__(s, im, visto, sem):
        s.px, s.w, s.h, s.r, s.visto = im.load(), im.width, im.height, random.Random(sem), visto; s.n, s.g = b.ruido(sem + 90, 3), b.ruido(sem + 190, 1)

    def por(s, x, y, k):
        x, y = round(x), round(y)
        if 12 < x < s.w - 13 and 12 < y < s.h - 13:
            s.px[x, y] = k

    def traco(s, P, k=None, grosso=False):
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            d = max(1, int(math.hypot(x1 - x0, y1 - y0) * 1.2)); t = s.r.uniform(-.8, .8)
            for i in range(d + 1):
                q = i / d; x, y = x0 + (x1 - x0) * q + t * math.sin(q * math.pi), y0 + (y1 - y0) * q + t * math.sin(q * math.pi)
                if s.visto:
                    s.por(x, y, k or TINTA[0]); (s.por(x + 1, y, k or TINTA[1]) if grosso and .15 < q < .85 else None)
                else:
                    f = s.g(x, y)
                    if f < .84:
                        s.por(x, y, k or CARVAO[0 if s.n(x, y) < .62 else 1])
                    if f > .52:
                        s.por(x + 1, y + (f > .76), CARVAO[1 if grosso else 2])

    def area(s, dentro, caixa, tons, forca):
        """Aguada (tinta) ou esfumado (carvão). dentro: 0 no centro e 1 na beira."""
        x0, y0, x1, y1 = caixa
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                d = dentro(x, y) + (s.n(x, y) - .5) * .5
                if d >= 1:
                    continue
                if s.visto:
                    s.por(x, y, tons[min(len(tons) - 1, int(d * len(tons)))])
                elif s.g(x, y) < forca * (1 - d) + .06 and (x + y) % 2 == 0:
                    s.por(x, y, tons)

    # ------------------------------------------------------------------ símbolos
    def arvore(s, x, y, t=8, pinho=False):
        if pinho:
            h = t * 2.5; s.area(lambda u, v: abs(u - x) / max(.5, t * .95 * (v - y + h) / h) if v > y - h else 9, (x - t, y - h, x + t, y), [VERDE[1], VERDE[1], VERDE[0]] if s.visto else CARVAO[1], .75)
            for k in range(3):
                a, z = t * (.45 + .27 * k), y - h * (.62 - .31 * k); s.traco([(x, y - h * (1 - .28 * k)), (x - a, z), (x - a * .3, z - 1)]); s.traco([(x, y - h * (1 - .28 * k)), (x + a, z), (x + a * .3, z - 1)])
            s.traco([(x, y), (x, y + 3)])
        else:
            s.area(lambda u, v: math.hypot((u - x + 1.5) / t, (v - y + t * 1.05) / (t * .9)), (x - t, y - 2 * t, x + t, y), [VERDE[3], VERDE[2], VERDE[1], VERDE[1], VERDE[0]] if s.visto else CARVAO[2], .6)
            n = 9; s.traco([(x + t * (1 + .13 * (a % 2)) * math.cos(a / n * TAU), y - t * 1.05 + t * .92 * (1 + .13 * (a % 2)) * math.sin(a / n * TAU)) for a in range(n + 1)]); s.traco([(x - 1, y - 1), (x - 1, y + 4)]); s.traco([(x + 1, y - 1), (x + 2, y + 4)])

    def casa(s, x, y, w=13, h=7, porta=True, torta=0):
        a, t = w / 2, h * .95
        if s.visto:
            [s.por(x + u, y - v, PAPEL[0 if u < a * .4 else 2]) for v in range(1, h) for u in range(int(-a) + 1, int(a))]
            for v in range(int(t) + 1):
                l = a + 1.5 - v * (a / t) * .62; [s.por(x + u, y - h - v, TELHA[2 if u < -l * .4 else 1 if u < l * .45 else 0]) for u in range(int(-l), int(l) + 1)]
        else:
            [s.por(x + u, y - h - v, CARVAO[1]) for v in range(int(t)) for u in range(int(-a), int(a)) if (u + v) % 2 == 0 and s.g(x + u, y + v) < .7]
        s.traco([(x - a, y), (x - a + torta, y - h), (x - a - 2, y - h), (x - a * .4, y - h - t), (x + a * .4 + torta, y - h - t), (x + a + 2, y - h), (x + a, y - h), (x + a, y), (x - a, y)])
        if porta:
            [s.por(x + u, y - v, TINTA[1] if s.visto else CARVAO[0]) for v in range(1, 5) for u in (0, 1)]

    def monte(s, x, y, w, h, neve=True):
        crista = [(x - w, y), (x - w * .62, y - h * .42), (x - w * .46, y - h * .46), (x - w * .16, y - h * .88), (x, y - h), (x + w * .20, y - h * .74), (x + w * .34, y - h * .70), (x + w * .66, y - h * .28), (x + w, y)]
        # o lado da sombra é hachurado
        for k in range(int(w / 2.2)):
            q = k / (w / 2.2); x0 = x + w * .04 + q * w * .8; topo = y - h * (1 - q) * .92; s.traco([(x0, topo + 2), (x0 - 3 - 4 * q, min(y, topo + h * .42 * (1 - q * .6)))], CARVAO[1 if k % 2 else 2])
        s.traco(crista, grosso=True)
        if neve:
            s.traco([(x - w * .24, y - h * .72), (x - w * .12, y - h * .62), (x - w * .04, y - h * .74), (x + w * .08, y - h * .60), (x + w * .20, y - h * .72)])

    def ondas(s, x, y, n, k):
        for i in range(n):
            s.traco([(x + i * 9, y), (x + 2 + i * 9, y - 2), (x + 5 + i * 9, y), (x + 7 + i * 9, y - 1)], k)


def papel():
    """Papel com dobras, manchas, beira queimada e uma moldura riscada à mão."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); px = im.load(); n, f, g = b.ruido(501, 26), b.ruido(502, 7), b.ruido(503, 1); beira = b.ruido(504, 5)
    for y in range(H):
        for x in range(W):
            d = min(x, y, W - 1 - x, H - 1 - y) - 5 * beira(x, y) - 7 * max(0, n(x, y) - .55); canto = min(math.hypot(x - W, y - H), math.hypot(x, y) * 1.15) - 26 - 14 * f(x, y)
            if d < 0 or canto < 0:
                continue
            v = (n(x + 60, y) - .5) * 1.5 + (f(x, y) - .5) * .7 + (g(x, y) - .5) * .22 + 1.0; v += 1.3 if min(d, canto) < 3 else .55 if min(d, canto) < 9 else 0
            for dobra in (W / 3, 2 * W / 3):
                e = x - dobra - 1.5 * math.sin(y * .05); v += .9 if abs(e) < .8 and g(x, y) < .8 else -.5 if 0 < e < 4 else .3 if -4 < e < 0 else 0
            e = y - H / 2 - 1.2 * math.sin(x * .04); v += .9 if abs(e) < .8 and g(x, y) < .8 else -.5 if 0 < e < 4 else .3 if -4 < e < 0 else 0
            px[x, y] = PAPEL[4 if min(d, canto) < 1.2 else max(0, min(3, int(v)))]
    p = Pena(im, True, 505)
    for r_, k in ((17, TINTA[1]), (21, TINTA[2])):
        p.traco([(r_, r_ + 8), (r_ + 8, r_), (W - r_ - 8, r_), (W - r_, r_ + 8), (W - r_, H - r_ - 8), (W - r_ - 8, H - r_), (r_ + 8, H - r_), (r_, H - r_ - 8), (r_, r_ + 8)], k)
    for x in range(34, W - 30, 12):
        [p.por(x + i, y, TINTA[2]) for y in (19, H - 20) for i in range(5)]
    for y in range(34, H - 30, 12):
        [p.por(x, y + i, TINTA[2]) for x in (19, W - 20) for i in range(5)]
    return im


def estrada(im, P, visto, sem):
    p = Pena(im, True, sem); n = 0
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        d = int(math.hypot(x1 - x0, y1 - y0))
        for i in range(d):
            n += 1; q = i / d; t = 2.4 * math.sin(n * .07 + sem); x, y = x0 + (x1 - x0) * q + t, y0 + (y1 - y0) * q + t * .7
            if n % 9 < 5:
                p.por(x, y, TINTA[1] if visto else CARVAO[1]); p.por(x, y + 1, TINTA[2] if visto else CARVAO[2])


def rio(im, P, vistos):
    for i in range(len(P) - 1):
        visto = i in vistos; p = Pena(im, visto, 60 + i); (x0, y0), (x1, y1) = P[i], P[i + 1]; d = int(math.hypot(x1 - x0, y1 - y0) * 1.3); nx, ny = -(y1 - y0) / d * 1.3, (x1 - x0) / d * 1.3
        for k in range(d + 1):
            q = k / d; o = 3 * math.sin((i + q) * 4.4); x, y = x0 + (x1 - x0) * q + nx * o, y0 + (y1 - y0) * q + ny * o; w = 3.4 + .5 * i * .5
            for j in range(-8, 9):
                e = j / 2
                if abs(e) <= w:
                    if visto:
                        p.por(x + nx * e, y + ny * e, AGUA[0] if abs(e) > w - .8 else AGUA[1] if e > w * .2 else AGUA[2])
                    elif abs(e) > w - .6 and p.g(x + j, y) < .74:
                        p.por(x + nx * e, y + ny * e, CARVAO[1])
            if visto and k % 13 < 5:
                p.por(x, y - 1, AGUA[3])


def mapa():
    im = papel(); r = random.Random(8); v, s = Pena(im, True, 1), Pena(im, False, 2)
    # o vale conhecido tem uma aguada de capim por baixo
    v.area(lambda x, y: math.hypot((x - 286) / 128, (y - 196) / 60) + .12, (150, 128, 420, 260), [c("#cfcf8e"), c("#d3d096"), c("#dcd3a0"), c("#e2d5a6")], 1)
    s.area(lambda x, y: math.hypot((x - 104) / 78, (y - 190) / 66), (24, 120, 186, 260), CARVAO[2], .62); s.area(lambda x, y: math.hypot((x - 470) / 92, (y - 318) / 34), (374, 280, 566, 356), CARVAO[2], .5)
    s.area(lambda x, y: math.hypot((x - 516) / 80, (y - 92) / 22), (430, 66, 600, 116), CARVAO[2], .5); s.area(lambda x, y: math.hypot((x - 250) / 130, (y - 78) / 22), (110, 54, 392, 102), CARVAO[2], .5)
    rio(im, [(300, 74), (352, 100), (396, 146), (344, 158), (268, 166), (206, 162), (178, 190), (172, 250), (206, 290), (226, 308)], (2, 3, 4))
    for i, (P, vis) in enumerate((([(222, 226), (262, 232), (300, 214), (316, 204)], True), ([(320, 192), (326, 164), (340, 140)], True), ([(206, 224), (170, 222), (128, 206)], False), ([(256, 234), (246, 268), (252, 304)], False), ([(344, 130), (330, 106), (300, 84)], False), ([(342, 204), (396, 208), (452, 198)], False), ([(492, 212), (504, 250), (482, 292)], False), ([(334, 72), (396, 58), (448, 82)], False))):
        estrada(im, P, vis, i)
    # casa do pai: horta, cerca e a mata em volta
    for x, y, t in ((190, 196, 8), (176, 208, 7), (184, 224, 8), (242, 200, 7), (232, 190, 6)):
        v.arvore(x, y, t)
    v.casa(212, 214, 19, 9); [v.traco([(230 + k * 4, 222), (229 + k * 4, 229)], VERDE[0]) for k in range(6)]; [v.por(230 + k * 4, 221, VERDE[1]) for k in range(6)]; v.traco([(226, 231), (254, 231)], TINTA[2])
    # vilarejo
    for x, y, w in sorted(((286, 184, 12), (302, 178, 14), (322, 174, 13), (344, 180, 14), (360, 192, 12), (282, 202, 13), (298, 210, 12), (346, 212, 14), (364, 208, 11), (330, 216, 11)), key=lambda q: q[1]):
        v.casa(x, y, w, 7)
    v.area(lambda x, y: math.hypot((x - 322) / 13, (y - 196) / 6), (308, 189, 336, 203), [PAPEL[2], PAPEL[3], PAPEL[3]], 1); v.traco([(318, 197), (318, 192), (326, 192), (326, 197), (318, 197)], TINTA[0]); v.traco([(317, 191), (322, 187), (327, 191)], TINTA[0])
    v.traco([(384, 200), (382, 184), (390, 184), (388, 200), (384, 200)]); [v.traco([(386, 184), (386 + 13 * math.cos(a), 184 + 13 * math.sin(a))], TINTA[1], True) for a in (.5, .5 + TAU / 4, .5 + TAU / 2, .5 + 3 * TAU / 4)]
    [v.arvore(x, y, t) for x, y, t in ((268, 190, 6), (376, 222, 7), (310, 226, 6), (398, 192, 6), (270, 216, 5))]
    # beira do rio: a boca da gruta
    v.area(lambda x, y: math.hypot((x - 352) / 19, (y - 128) / 14), (332, 113, 372, 132), [PAPEL[2], PAPEL[3], c("#9a8468")], 1); v.traco([(332, 133), (336, 120), (344, 113), (356, 112), (366, 119), (372, 133)], None, True); v.area(lambda x, y: math.hypot((x - 352) / 7, (y - 133) / 11) if y <= 133 else 9, (344, 121, 360, 133), [TINTA[0]] * 2, 1)
    [v.arvore(x, y, 6, True) for x, y in ((322, 134), (312, 142), (384, 128))]
    # Mata Calada: pinheiros fechados e uma casa sozinha com fumaça
    P = [(104 + 72 * math.sqrt(r.random()) * math.cos(a), 192 + 52 * math.sqrt(r.random()) * math.sin(a)) for a in (r.uniform(0, TAU) for _ in range(64))]
    for x, y in sorted(P, key=lambda q: q[1]):
        if math.hypot(x - 112, (y - 200) * 1.2) > 21:
            s.arvore(x, y, r.uniform(5.5, 8.5), r.random() < .78)
    s.casa(112, 208, 15, 8, torta=1); s.traco([(117, 192), (120, 186), (116, 181), (121, 175), (118, 169)], CARVAO[1])
    # Lago Fundo: margem torta, casas na água e um barco vazio
    f = lambda q, e=1.0: (258 + 62 * e * math.cos(q) * (1 + .09 * math.sin(3 * q + 1)), 330 + 25 * e * math.sin(q) * (1 + .10 * math.cos(2 * q))); s.area(lambda x, y: math.hypot((x - 258) / 62, (y - 330) / 25), (194, 304, 324, 356), CARVAO[2], .85)
    for e, k in ((1, None), (.86, CARVAO[2])):
        s.traco([f(a / 60 * TAU, e) for a in range(61)], k, e == 1)
    [s.ondas(x, y, 2, CARVAO[1]) for x, y in ((226, 322), (262, 316), (282, 334), (240, 342))]; [s.casa(x, y, 11, 6, torta=t) for x, y, t in ((196, 322, 1), (208, 346, -1), (322, 346, 0))]; s.traco([(210, 340), (232, 338)]); [s.traco([(212 + k * 6, 340), (212 + k * 6, 345)]) for k in range(4)]; s.traco([(250, 330), (253, 334), (264, 334), (268, 329), (250, 330)], None, True)
    # Serra Alta
    [s.monte(*q) for q in ((150, 92, 30, 32), (346, 82, 26, 26), (190, 88, 34, 48), (306, 84, 32, 40), (248, 88, 40, 60))]; s.traco([(222, 90), (222, 83), (230, 83), (230, 90)]); s.traco([(219, 83), (226, 78), (233, 83)])
    # Campo Raso: forte partido, trigo e um espantalho
    s.traco([(452, 200), (452, 172), (458, 172), (458, 177), (464, 177), (464, 172), (470, 172), (470, 177), (476, 178), (480, 186), (488, 184), (492, 190), (492, 200), (452, 200)], None, True); s.traco([(468, 200), (468, 190), (472, 187), (476, 190), (476, 200)]); s.traco([(461, 172), (461, 158)]); s.traco([(461, 158), (470, 161), (461, 165)])
    for k in range(34):
        x, y = 506 + r.uniform(-52, 54), 214 + r.uniform(-9, 12); s.traco([(x, y), (x + 1, y - 7)], CARVAO[1]); s.traco([(x + 1, y - 7), (x + 3, y - 9)], CARVAO[1])
    s.traco([(540, 208), (540, 184)], None, True); s.traco([(531, 191), (549, 191)]); s.traco([(537, 184), (540, 179), (544, 184), (540, 187), (537, 184)])
    # Charco dos Lampiões
    for k in range(17):
        x, y = 470 + r.uniform(-78, 78), 318 + r.uniform(-24, 24); s.ondas(x - 8, y, 2, CARVAO[2]); [s.traco([(x + j * 3, y), (x + j * 4 - 2, y - r.uniform(7, 13))], CARVAO[1]) for j in range(-1, 2)] if k % 3 else None
    for x, y in ((420, 316), (452, 334), (478, 306), (512, 328), (536, 310)):
        s.traco([(x, y), (x, y - 17)], None, True); s.traco([(x, y - 17), (x + 6, y - 17), (x + 6, y - 14)]); s.traco([(x + 3, y - 14), (x + 9, y - 14), (x + 9, y - 6), (x + 3, y - 6), (x + 3, y - 14)]); [im.putpixel((x + 6 + i, y - 10 + j), c("#8fae5c")) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    # Mosteiro do Sino: muro caído no alto do morro e a torre com o sino
    s.traco([(446, 108), (462, 98), (484, 91), (512, 88), (540, 91), (562, 99), (582, 108)], None, True); [s.traco([(470 + k * 13, 97 + abs(3.5 - k) * 1.2), (467 + k * 13, 104 + abs(3.5 - k))], CARVAO[2]) for k in range(8)]
    s.traco([(478, 92), (478, 72), (474, 72), (496, 60), (518, 72), (514, 72), (514, 88)], None, True); [s.traco([(480 + k * 4, 70 - min(k, 8 - k) * 1.9), (479 + k * 4, 73)], CARVAO[1]) for k in range(9)]; s.traco([(492, 89), (492, 81), (496, 77), (500, 81), (500, 88)]); [s.traco([(x, 82), (x, 77), (x + 3, 77), (x + 3, 82), (x, 82)]) for x in (483, 506)]
    s.traco([(520, 88), (520, 44), (517, 44), (529, 28), (541, 44), (538, 44), (538, 90)], None, True); s.traco([(523, 60), (523, 50), (529, 46), (535, 50), (535, 60), (523, 60)]); [s.por(529 + u, 50 + v, CARVAO[0]) for v in range(8) for u in range(-1 - v // 3, 2 + v // 3)]; [s.traco([(533 + k * 2, 64), (533 + k * 2, 86)], CARVAO[2]) for k in range(2)]; s.traco([(529, 28), (529, 22)])
    s.traco([(538, 90), (538, 78), (546, 78), (546, 82), (552, 83), (552, 88), (560, 90), (560, 98)]); s.traco([(478, 80), (468, 82), (468, 88), (460, 90), (460, 99)])
    [s.arvore(x, y, 5, True) for x, y in ((450, 108), (572, 110))]
    # as oito cavernas, com o que restou dos Elfos Superiores lá embaixo
    for x, y in CAVERNAS:
        s.area(lambda u, w: math.hypot((u - x) / 10, (w - y) / 8) if w <= y else 9, (x - 10, y - 8, x + 10, y), PAPEL[1], 9); [im.putpixel((x + u, y - w), PAPEL[1]) for w in range(0, 9) for u in range(-9, 10) if math.hypot(u / 9, w / 9) < 1]
        s.traco([(x - 9, y), (x - 7, y - 6), (x - 2, y - 10), (x + 4, y - 9), (x + 8, y - 5), (x + 9, y)], CARVAO[0], True); [im.putpixel((x + u, y - w), CARVAO[0]) for w in range(0, 7) for u in range(-4, 5) if math.hypot(u / 4.5, w / 6.5) < 1]
    rosa(im, 578, 344)
    return im


def rosa(im, x, y):
    p = Pena(im, True, 9); [p.traco([(x + R * math.cos(a / 40 * TAU), y + R * math.sin(a / 40 * TAU)) for a in range(41)], TINTA[2]) for R in (15, 18)]
    for k in range(8):
        a = k * TAU / 8 - TAU / 4; R = 25 if k % 2 == 0 else 13; e = 4 if k % 2 == 0 else 2.6
        for i in range(R * 2):
            q = i / (R * 2); w = e * (1 - q)
            for j in range(-10, 11):
                if abs(j / 2) <= w:
                    p.por(x + math.cos(a) * R * q - math.sin(a) * j / 2, y + math.sin(a) * R * q + math.cos(a) * j / 2, (OURO[2] if j < 0 else TELHA[0]) if k == 0 else PAPEL[0] if j < 0 else TINTA[1])
        p.traco([(x + math.cos(a) * R, y + math.sin(a) * R), (x - math.sin(a) * e, y + math.cos(a) * e)], TINTA[0]); p.traco([(x + math.cos(a) * R, y + math.sin(a) * R), (x + math.sin(a) * e, y - math.cos(a) * e)], TINTA[0])


def com_nomes(zoom=3):
    """O mapa ampliado, com os nomes em letra nítida sobre uma tira de papel limpo."""
    im = mapa().resize((W * zoom, H * zoom), 0); d = ImageDraw.Draw(im)
    def escrever(texto, x, y, tam, cor):
        f = ImageFont.truetype(FONTE, tam * zoom); larg = d.textlength(texto, font=f); d.text((x * zoom - larg / 2, y * zoom), texto, font=f, fill=cor, stroke_width=zoom + 1, stroke_fill=PAPEL[1])
    for nome, x, y, visto in REGIOES.values():
        escrever(nome, x, y, 15 if visto else 14, TINTA[0] if visto else CARVAO[0])
    escrever("N", 578, 300, 15, TINTA[0]); return im


if __name__ == "__main__":
    com_nomes().save(sys.argv[1])
