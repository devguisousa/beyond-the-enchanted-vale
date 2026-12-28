"""Mapa do mundo no papel velho da família: tinta e aguada no que já foi visitado, carvão esfumado no resto (decisão 081)."""
import math
import random
import sys
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import interface  # noqa: E402

b, c, TAU = m.base, m.base.c, 2 * math.pi
W, H = 608, 344
PAPEL = [c(x) for x in ("#f3e4bd", "#e8d5a8", "#d8bf8c", "#bd9c6a", "#8e6a48")]
TINTA = [c(x) for x in ("#33202a", "#5a3a38", "#8a6248")]
CARVAO = [c(x) for x in ("#4c433f", "#756a5e", "#a39279")]
VERDE = [c(x) for x in ("#3f5c36", "#6b8a48", "#9db566", "#c9cf86")]
AGUA = [c(x) for x in ("#2c5470", "#4f86a0", "#8cbcc2", "#c4dcd0")]
TELHA = [c(x) for x in ("#7c3a30", "#b05e44", "#d8946a")]
OURO = [c(x) for x in ("#7a4c22", "#b98238", "#e4bc66")]
FONTE = "../../Jogo/Assets/_Project/Art/Fonts/Jersey10/Jersey10-Regular.ttf"

# nome, posição do nome e centro da região. O jogo usa o centro para marcar onde o herói está
REGIOES = {
    "vale": ("Casa do pai", 172, 214, 170, 190), "vila": ("Vilarejo", 288, 196, 288, 172), "gruta": ("Beira do rio", 356, 116, 312, 116), "mata": ("Mata Calada", 74, 184, 76, 134), "bosque": ("Bosque Dourado", 104, 292, 104, 254),
    "colinas": ("Colinas do Vento", 392, 188, 392, 160), "campo": ("Campo Raso", 470, 244, 470, 214), "serra": ("Serra Alta", 226, 84, 226, 58), "lago": ("Lago Fundo", 238, 308, 238, 276),
    "charco": ("Charco dos Lampiões", 372, 306, 372, 274), "costa": ("Costa Partida", 530, 212, 556, 176), "mosteiro": ("Mosteiro do Sino", 440, 104, 440, 70),
}


CAVERNAS = {"mata": ((38, 164), (112, 98)), "lago": ((296, 262),), "serra": ((184, 88), (270, 88)), "campo": ((430, 224),), "charco": ((326, 286),), "mosteiro": ((502, 96),)}


class Pena:
    """Traço à mão. A tinta engrossa e afina; o carvão falha e deixa pó em volta."""
    def __init__(s, im, visto, sem):
        s.px, s.w, s.h, s.r, s.visto = im.load(), im.width, im.height, random.Random(sem), visto; s.n, s.g = b.ruido(sem + 90, 3), b.ruido(sem + 190, 1)

    def por(s, x, y, k):
        x, y = round(x), round(y)
        if 12 < x < s.w - 13 and 12 < y < s.h - 13 and s.px[x, y][3]:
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


def desenhar(visitadas):
    """O mapa com tinta nas regiões visitadas e carvão nas outras."""
    im = papel(); r = random.Random(8); V = lambda k: k in visitadas; P = lambda k, sem: Pena(im, V(k), sem); cor = lambda k, tinta, carvao=None: tinta if V(k) else carvao or CARVAO[1]
    campo_ = lambda k, x, y, rx, ry, tons, f=.55: P(k, 3).area(lambda u, v: math.hypot((u - x) / rx, (v - y) / ry) + (.12 if V(k) else 0), (x - rx, y - ry, x + rx, y + ry), [c(t) for t in tons] if V(k) else CARVAO[2], f)
    # aguadas de fundo
    campo_("vale", 176, 190, 62, 44, ("#cfcf8e", "#d3d096", "#dcd3a0", "#e2d5a6")); campo_("vila", 288, 170, 66, 42, ("#cfcf8e", "#d3d096", "#dcd3a0", "#e2d5a6")); campo_("mata", 76, 134, 70, 58, ("#8fa98e", "#a3b596", "#b9bf98", "#cfc798"), .62)
    campo_("bosque", 104, 252, 72, 42, ("#e0b26c", "#e2bc78", "#e3c586", "#e4cd92")); campo_("colinas", 392, 158, 56, 36, ("#cdd488", "#d3d68e", "#dad698", "#e0d6a0"), .3); campo_("campo", 470, 216, 58, 30, ("#c9b083", "#cfb88a", "#d6c092", "#dcc89a"), .4)
    campo_("serra", 226, 62, 116, 26, ("#dfe3e2", "#e0dfd2", "#e2dbc0", "#e4d8b0"), .5); campo_("charco", 372, 274, 82, 34, ("#a4ae78", "#b0b680", "#bfbd88", "#cfc692"), .5); campo_("mosteiro", 440, 78, 66, 24, ("#d5cba6", "#dacda4", "#ded0a2", "#e2d3a4"), .45)
    # mar, a leste
    s = P("costa", 70); margem = lambda y: 556 + 9 * math.sin(y * .045) + 5 * math.sin(y * .11 + 1)
    s.area(lambda x, y: 9 if x > 585 else 0 if x > margem(y) + 8 else .9 if x > margem(y) else 9, (530, 24, 594, 318), [AGUA[2], AGUA[2], AGUA[2], AGUA[3]] if V("costa") else CARVAO[2], .5)
    s.traco([(margem(y), y) for y in range(24, 320, 4)], cor("costa", TINTA[0], CARVAO[0]), True); [s.ondas(568 + (k * 7) % 11, 36 + k * 17, 2, cor("costa", AGUA[0])) for k in range(17)]
    vistos_rio = {q for q, k in ((0, "serra"), (1, "gruta"), (2, "gruta"), (3, "vila"), (4, "vila"), (5, "vale"), (6, "bosque"), (7, "bosque"), (8, "lago")) if V(k)}
    rio(im, [(262, 70), (306, 90), (352, 128), (310, 138), (244, 142), (196, 140), (160, 156), (150, 206), (172, 244), (198, 262)], vistos_rio)
    for i, (Q, a, b_) in enumerate((([(180, 200), (226, 206), (262, 190), (282, 180)], "vale", "vila"), ([(286, 164), (292, 142), (304, 124)], "vila", "gruta"), ([(246, 174), (190, 160), (126, 146)], "vila", "mata"), ([(160, 204), (142, 224), (122, 240)], "vale", "bosque"), ([(78, 170), (84, 206), (92, 228)], "mata", "bosque"), ([(222, 206), (216, 232), (228, 256)], "vale", "lago"), ([(300, 110), (278, 94), (256, 78)], "gruta", "serra"),
                                    ([(334, 174), (356, 172), (380, 168)], "vila", "colinas"), ([(410, 170), (434, 188), (448, 206)], "colinas", "campo"), ([(292, 62), (340, 48), (396, 72)], "serra", "mosteiro"), ([(280, 276), (308, 268), (330, 272)], "lago", "charco"), ([(462, 232), (440, 252), (420, 266)], "campo", "charco"), ([(496, 208), (522, 196), (544, 182)], "campo", "costa"))):
        estrada(im, Q, V(a) and V(b_), i)
    v = P("vale", 1); [v.arvore(x, y, t) for x, y, t in ((148, 176, 7), (138, 188, 6), (198, 176, 6), (190, 166, 6))]; v.casa(170, 192, 18, 9); [v.traco([(186 + k * 4, 198), (185 + k * 4, 204)], cor("vale", VERDE[0])) for k in range(6)]
    v = P("vila", 11)
    for x, y, w in ((254, 162, 12), (270, 156, 13), (290, 152, 13), (311, 158, 13), (326, 169, 12), (250, 180, 12), (266, 188, 12), (314, 190, 13), (331, 186, 11), (297, 194, 11)):
        v.casa(x, y, w, 7)
    v.traco([(284, 175), (284, 170), (292, 170), (292, 175), (284, 175)]); v.traco([(283, 169), (288, 165), (293, 169)]); [v.arvore(x, y, 5) for x, y in ((238, 170, ), (340, 178), (280, 200))]
    v = P("gruta", 12); v.area(lambda x, y: math.hypot((x - 312) / 18, (y - 122) / 14), (294, 107, 330, 124), [PAPEL[2], PAPEL[3], c("#9a8468")] if V("gruta") else CARVAO[2], .7); v.traco([(293, 125), (297, 112), (305, 106), (316, 105), (326, 112), (331, 125)], None, True); [v.por(312 + u, 125 - w, TINTA[0] if V("gruta") else CARVAO[0]) for w in range(12) for u in range(-7, 8) if math.hypot(u / 7, w / 11) < 1]; [v.arvore(x, y, 5, True) for x, y in ((284, 126), (276, 132))]
    s = P("mata", 2); Q = [(76 + 58 * math.sqrt(r.random()) * math.cos(a), 138 + 46 * math.sqrt(r.random()) * math.sin(a)) for a in (r.uniform(0, TAU) for _ in range(58))]
    for x, y in sorted(Q, key=lambda q: q[1]):
        if math.hypot(x - 82, (y - 146) * 1.2) > 19 and x > 26:
            s.arvore(x, y, r.uniform(5, 7.5), r.random() < .8)
    s.casa(82, 152, 14, 8, torta=1); s.traco([(87, 137), (90, 131), (86, 126), (91, 120), (88, 114)], cor("mata", TINTA[2]))
    s = P("bosque", 21); O = [c(x) for x in ("#e8b458", "#d8923c", "#b86a2c", "#94502a", "#743c28")]
    for x, y in sorted([(104 + 58 * math.sqrt(r.random()) * math.cos(a), 254 + 32 * math.sqrt(r.random()) * math.sin(a)) for a in (r.uniform(0, TAU) for _ in range(34))], key=lambda q: q[1]):
        if math.hypot(x - 104, (y - 258) * 1.2) > 17 and x > 28:
            t = r.uniform(5, 7.5); s.arvore(x, y, t); (s.area(lambda u, w: math.hypot((u - x + 1.5) / (t - 1), (w - y + t * 1.05) / (t * .8)), (x - t, y - 2 * t, x + t, y), O, 1) if V("bosque") else None)
    s.casa(104, 264, 15, 7); [s.traco([(116, 263 - k * 3), (127 - k * 2, 263 - k * 3)]) for k in range(3)]
    s = P("colinas", 22)
    for x, y, w, h in ((362, 168, 24, 11), (398, 160, 28, 14), (424, 172, 22, 10), (384, 178, 26, 10)):
        s.traco([(x - w, y), (x - w * .5, y - h * .8), (x, y - h), (x + w * .5, y - h * .75), (x + w, y)]); [s.traco([(x + w * (.2 + .2 * k), y - h * (.8 - .22 * k)), (x + w * (.12 + .2 * k), y - h * (.4 - .15 * k))], cor("colinas", VERDE[1], CARVAO[2])) for k in range(3)]
    for x, y in ((368, 156), (402, 145), (426, 161)):
        s.traco([(x - 3, y), (x - 2, y - 14), (x + 2, y - 14), (x + 3, y), (x - 3, y)]); [s.traco([(x, y - 14), (x + 10 * math.cos(a), y - 14 + 10 * math.sin(a))], cor("colinas", TINTA[1], CARVAO[0]), True) for a in (.4, .4 + TAU / 4, .4 + TAU / 2, .4 + 3 * TAU / 4)]
    s = P("serra", 23); [s.monte(*q) for q in ((140, 74, 26, 28), (306, 68, 24, 24), (176, 72, 30, 40), (272, 70, 28, 34), (224, 74, 36, 48))]; s.traco([(200, 75), (200, 69), (207, 69), (207, 75)]); s.traco([(197, 69), (203.5, 64), (210, 69)])
    s = P("campo", 24); s.traco([(446, 210), (446, 188), (451, 188), (451, 192), (456, 192), (456, 188), (461, 188), (461, 192), (466, 193), (470, 200), (477, 199), (481, 204), (481, 210), (446, 210)], None, True); s.traco([(458, 210), (458, 202), (462, 199), (466, 202), (466, 210)]); s.traco([(454, 188), (454, 176)]); s.traco([(454, 176), (462, 179), (454, 182)])
    for q in range(30):
        x, y = 486 + r.uniform(-50, 40), 226 + r.uniform(-7, 10); s.traco([(x, y), (x + 1, y - 6)], cor("campo", OURO[1])); s.traco([(x + 1, y - 6), (x + 3, y - 8)], cor("campo", OURO[2]))
    s.traco([(500, 214), (500, 194)], None, True); s.traco([(492, 200), (508, 200)]); s.traco([(497, 194), (500, 189), (504, 194), (500, 197), (497, 194)])
    s = P("lago", 25); f = lambda q, e=1.0: (238 + 52 * e * math.cos(q) * (1 + .09 * math.sin(3 * q + 1)), 280 + 20 * e * math.sin(q) * (1 + .10 * math.cos(2 * q))); s.area(lambda x, y: math.hypot((x - 238) / 52, (y - 280) / 20), (184, 258, 292, 302), [AGUA[0], AGUA[1], AGUA[1], AGUA[2]] if V("lago") else CARVAO[2], .85)
    s.traco([f(a / 60 * TAU) for a in range(61)], None, True); [s.ondas(x, y, 2, cor("lago", AGUA[3])) for x, y in ((212, 274), (244, 270), (258, 286), (222, 290))]; [s.casa(x, y, 10, 6, torta=t) for x, y, t in ((190, 272, 1), (200, 296, -1), (290, 294, 0))]; s.traco([(230, 280), (233, 284), (243, 284), (247, 279), (230, 280)], None, True)
    s = P("charco", 26)
    for q in range(16):
        x, y = 372 + r.uniform(-68, 68), 278 + r.uniform(-20, 18); s.ondas(x - 8, y, 2, cor("charco", AGUA[1], CARVAO[2])); [s.traco([(x + j * 3, y), (x + j * 4 - 2, y - r.uniform(6, 11))], cor("charco", VERDE[0])) for j in range(-1, 2)] if q % 3 else None
    for x, y in ((332, 276), (358, 290), (380, 264), (406, 286), (428, 270)):
        s.traco([(x, y), (x, y - 15)], None, True); s.traco([(x, y - 15), (x + 5, y - 15), (x + 5, y - 12)]); s.traco([(x + 2, y - 12), (x + 8, y - 12), (x + 8, y - 5), (x + 2, y - 5), (x + 2, y - 12)]); [s.por(x + 5 + i, y - 9 + j, c("#a8cc5c")) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    s = P("costa", 27); s.traco([(546, 172), (552, 162), (560, 166), (566, 158), (572, 168), (578, 172)], None, True); s.traco([(558, 164), (557, 140), (565, 140), (567, 160)], None, True); s.traco([(555, 140), (567, 140), (565, 132), (557, 132), (555, 140)]); s.traco([(556, 132), (561, 126), (566, 132)]); [s.traco([(557, 158 - k * 7), (565, 156 - k * 7)], cor("costa", TELHA[0])) for k in range(3)]
    s.traco([(566, 246), (570, 254), (586, 254), (590, 245), (566, 246)], None, True); s.traco([(576, 245), (580, 226)]); s.traco([(580, 228), (588, 240), (578, 241)]); s.traco([(550, 206), (556, 200), (562, 207)]); s.traco([(562, 280), (568, 272), (575, 281)])
    s = P("mosteiro", 28); s.traco([(384, 96), (398, 88), (418, 81), (442, 78), (466, 81), (484, 88), (500, 96)], None, True); s.traco([(406, 82), (406, 65), (402, 65), (422, 54), (442, 65), (438, 65), (438, 78)], None, True); [s.traco([(408 + q * 4, 64 - min(q, 7 - q) * 1.8), (407 + q * 4, 66)], cor("mosteiro", TELHA[1])) for q in range(8)]; s.traco([(418, 79), (418, 72), (422, 68), (426, 72), (426, 78)])
    s.traco([(444, 78), (444, 42), (441, 42), (452, 28), (463, 42), (460, 42), (460, 80)], None, True); s.traco([(447, 56), (447, 47), (452, 43), (457, 47), (457, 56), (447, 56)]); [s.por(452 + u, 47 + w, cor("mosteiro", OURO[1], CARVAO[0])) for w in range(7) for u in range(-1 - w // 3, 2 + w // 3)]; s.traco([(460, 80), (460, 70), (467, 70), (467, 74), (473, 75), (473, 80), (480, 82), (480, 88)]); s.traco([(406, 72), (397, 74), (397, 80), (390, 82), (390, 90)]); [s.arvore(x, y, 4.5, True) for x, y in ((390, 98), (494, 98))]
    for k_, L in CAVERNAS.items():
        s = P(k_, 30)
        for x, y in L:
            [s.por(x + u, y - w, PAPEL[1]) for w in range(9) for u in range(-9, 10) if math.hypot(u / 9, w / 9) < 1]; s.traco([(x - 9, y), (x - 7, y - 6), (x - 2, y - 10), (x + 4, y - 9), (x + 8, y - 5), (x + 9, y)], None, True); [s.por(x + u, y - w, TINTA[0] if V(k_) else CARVAO[0]) for w in range(7) for u in range(-4, 5) if math.hypot(u / 4.5, w / 6.5) < 1]
    rosa(im, 548, 292); return im


def rosa(im, x, y):
    p = Pena(im, True, 9); [p.traco([(x + R * math.cos(a / 40 * TAU), y + R * math.sin(a / 40 * TAU)) for a in range(41)], TINTA[2]) for R in (13, 16)]
    for k in range(8):
        a = k * TAU / 8 - TAU / 4; R = 22 if k % 2 == 0 else 11; e = 4 if k % 2 == 0 else 2.6
        for i in range(R * 2):
            q = i / (R * 2); w = e * (1 - q)
            for j in range(-10, 11):
                if abs(j / 2) <= w:
                    p.por(x + math.cos(a) * R * q - math.sin(a) * j / 2, y + math.sin(a) * R * q + math.cos(a) * j / 2, (OURO[2] if j < 0 else TELHA[0]) if k == 0 else PAPEL[0] if j < 0 else TINTA[1])
        p.traco([(x + math.cos(a) * R, y + math.sin(a) * R), (x - math.sin(a) * e, y + math.cos(a) * e)], TINTA[0]); p.traco([(x + math.cos(a) * R, y + math.sin(a) * R), (x + math.sin(a) * e, y - math.cos(a) * e)], TINTA[0])


def camadas():
    """Para o jogo: o mapa a carvão e, por cima, um pedaço em tinta para cada região. As beiras são tortas, para a tinta parecer espalhada."""
    fundo, tinta = desenhar(()), desenhar(REGIOES); n = b.ruido(610, 9); pf, pt = fundo.load(), tinta.load(); o = {k: Image.new("RGBA", (W, H), (0, 0, 0, 0)) for k in REGIOES}; px = {k: q.load() for k, q in o.items()}
    peso = {"serra": 1.5, "vila": 1.0, "gruta": .55, "vale": .85, "costa": 1.25}
    for y in range(H):
        for x in range(W):
            if pf[x, y] != pt[x, y]:
                k = min(REGIOES, key=lambda q: math.hypot((x - REGIOES[q][3]) * (.55 if q == "serra" else 1), (y - REGIOES[q][4]) * (.45 if q == "costa" else 1)) / peso.get(q, 1) + 16 * (n(x + 40 * len(q), y) - .5)); px[k][x, y] = pt[x, y]
    return fundo, o


def exportar(pasta):
    fundo, o = camadas(); fundo.save(f"{pasta}/mundo.png")
    for k, q in o.items():
        q.save(f"{pasta}/mundo_{k}.png")
    alfinete = Image.new("RGBA", (12, 16), (0, 0, 0, 0)); pena = ("....kkkk....", "...krrrrk...", "..krwrrrrk..", "..krrrrrRk..", "..krrrrrRk..", "..kRrrrRRk..", "...kRRRRk...", "....kkkk....", ".....kk.....", ".....kk.....", ".....kk.....", ".....kk.....", "......k.....")
    for y, l in enumerate(pena):
        for x, z in enumerate(l):
            if z != ".":
                alfinete.putpixel((x, y), {"k": TINTA[0], "r": c("#d8503c"), "R": c("#9c3030"), "w": c("#ffd8c8")}[z])
    alfinete.save(f"{pasta}/mundo_alfinete.png")


def com_nomes(visitadas=("vale", "vila", "gruta"), zoom=3):
    """O mapa ampliado, com os nomes em letra nítida."""
    im = desenhar(visitadas).resize((W * zoom, H * zoom), 0); d = ImageDraw.Draw(im)
    for k, (nome, x, y, _, _) in REGIOES.items():
        f = ImageFont.truetype(FONTE, 14 * zoom); larg = d.textlength(nome, font=f); d.text((x * zoom - larg / 2, y * zoom), nome, font=f, fill=TINTA[0] if k in visitadas else CARVAO[0], stroke_width=zoom + 1, stroke_fill=PAPEL[1])
    return im


if __name__ == "__main__":
    com_nomes(sys.argv[2].split(",") if len(sys.argv) > 2 else ("vale", "vila", "gruta")).save(sys.argv[1])
