"""Interior da casa da família, montado com as texturas da própria casa aprovada.

Tábuas, vigas, janelas, pedras, chaminé, porta e hera são recortes de `png/casa.png`,
sem redimensionar. Assim, o lado de dentro tem o mesmo traço, paleta e desgaste do lado
de fora. Só tecidos, papéis e objetos pequenos são desenhados aqui, com as cores da casa
e dos personagens.
"""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

b, c = m.base, m.base.c
CASA = Image.open(f"{m.SAIDA}/casa.png").convert("RGBA")
LINHA = c("#120b1c")
MAD = [c(x) for x in ("#1d1220", "#43262b", "#5c382f", "#754b38", "#8a5f41", "#a5754a")]
PEDRA = [c(x) for x in ("#2b2430", "#504650", "#6d645f", "#857b72", "#a89a88")]
LARG, ALT, PAREDE, LADO = 416, 288, 86, 12       # sala, altura da parede do fundo, espessura lateral

# recortes da casa: x0, y0, x1, y1
TABUAS = [(140, 179, 197, 186), (35, 179, 82, 186), (150, 124, 197, 131), (36, 124, 70, 131), (141, 172, 197, 179), (30, 172, 82, 179)]
PEDRAS = [(137, 186, 208, 200), (41, 186, 83, 200), (86, 196, 134, 209)]
VIGA, JANELA, PREGADA, PORTA, HERA = (84, 124, 90, 199), (35, 131, 74, 174), (146, 131, 186, 174), (96, 136, 124, 195), (8, 112, 36, 172)


def tela(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def rec(caixa):
    return CASA.crop(caixa)


def tom(im, f, contraste=1.0):
    """Clareia ou escurece e, se pedido, acalma o contraste em torno da média."""
    im = im.copy(); px = im.load()
    pts = [px[x, y][:3] for y in range(im.height) for x in range(im.width) if px[x, y][3]]
    med = [sum(p[i] for p in pts) / len(pts) for i in range(3)]
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3]:
                px[x, y] = tuple(max(0, min(255, int((med[i] + (p[i] - med[i]) * contraste) * f))) for i in range(3)) + (255,)
    return im


def fileira(w, fontes, r, emenda=True, alto=7):
    """Uma fileira de tábuas ou pedras, feita de recortes emendados."""
    o, x = tela(w, alto), 0
    while x < w:
        s = rec(r.choice(fontes)); s = s.crop((0, 0, s.width, min(alto, s.height)))
        if r.random() < .5:
            s = s.transpose(Image.FLIP_LEFT_RIGHT)
        o.paste(s, (x, 0)); x += s.width
        if emenda and x < w:
            b.ret(o, x - 1, 0, 1, alto, LINHA)
    return o


def madeira(w, h, sem, inicio=0):
    r, o, y = random.Random(sem), tela(w, h), inicio
    while y < h:
        f = fileira(w + 40, TABUAS, r); d = r.randrange(40); o.paste(tom(f.crop((d, 0, d + w, 7)), r.choice((.9, .97, 1.0, 1.04))), (0, y)); y += 7
    return o


def pedra(w, h, sem):
    r, o, y = random.Random(sem), tela(w, h), 0
    b.ret(o, 0, 0, w, h, LINHA)
    while y < h:
        fonte = r.choice(PEDRAS); f = fileira(w + 60, [fonte], r, False, 14); d = r.randrange(60); q = f.crop((d, 0, d + w, 14)); o.alpha_composite(q.crop((0, 0, w, min(14, h - y))), (0, y)); y += 13
    return o


def viga(alto, deitada=False):
    v, o, y = rec(VIGA), tela(6, alto), 0
    while y < alto:
        o.paste(v, (0, y)); y += v.height
    return o.rotate(90, expand=True) if deitada else o


def piso(w, h):
    """Mesmas tábuas, mais largas e calmas, para os personagens se destacarem."""
    r, o, y = random.Random(12), tela(w, h), 0
    while y < h:
        q = tela(w, 13)
        q.paste(fileira(w + 40, TABUAS, r, False).crop((20, 0, 20 + w, 7)), (0, 0)); q.paste(fileira(w + 40, TABUAS, r, False).crop((9, 1, 9 + w, 7)), (0, 7))
        q = tom(q, r.choice((.80, .85, .90)), .50)
        b.ret(q, 0, 12, w, 1, MAD[0]); b.ret(q, 0, 0, w, 1, tuple(int(v * .86) for v in MAD[3][:3]) + (255,))
        x = r.randrange(20, 110)
        while x < w:
            b.ret(q, x, 0, 1, 12, MAD[0]); b.ponto(q, x - 3, 3, MAD[0]); b.ponto(q, x + 3, 3, MAD[0]); x += r.randrange(70, 150)
        o.paste(q, (0, y)); y += 13
    return o


def fundo():
    im = tela(LARG, ALT); b.ret(im, 0, 0, LARG, ALT, LINHA)
    im.paste(madeira(LARG - 2 * LADO, PAREDE - 12, 4), (LADO, 6)); im.paste(piso(LARG - 2 * LADO, ALT - PAREDE - 10), (LADO, PAREDE))
    im.alpha_composite(pedra(LARG - 2 * LADO, 13, 3), (LADO, PAREDE - 13))
    r = random.Random(5)
    for x in range(LADO, LARG - LADO):                               # sombra em massa única, de borda irregular
        for y in range(7 + (x // 5 * 7 % 3)):
            p = im.getpixel((x, PAREDE + y)); im.putpixel((x, PAREDE + y), tuple(int(v * k) for v, k in zip(p[:3], (.50, .48, .60))) + (255,))
    for x in (LADO, 142, 246, LARG - LADO - 6):
        b.ret(im, x - 1, 6, 8, PAREDE - 7, LINHA); im.paste(viga(PAREDE - 8), (x, 6))
    b.ret(im, LADO, 4, LARG - 2 * LADO, 10, LINHA); im.paste(viga(LARG - 2 * LADO, True), (LADO, 5))
    for x in range(LADO, LARG - LADO, 1):                            # sombra do beiral, como do lado de fora
        for y in range(12, 15 + (x // 4 * 5 % 4)):
            p = im.getpixel((x, y)); im.putpixel((x, y), tuple(int(v * .5) for v in p[:3]) + (255,))
    for x in (0, LARG - LADO):
        b.ret(im, x, 0, LADO, ALT, LINHA); im.paste(tom(viga(ALT), .62), (x + 3, 0))
    b.ret(im, 0, ALT - 11, LARG, 11, LINHA); im.paste(tom(viga(LARG, True), .62), (0, ALT - 9))
    px = LARG // 2                                                  # saída: degrau de pedra e capacho
    b.ret(im, px - 25, ALT - 13, 50, 13, LINHA); im.alpha_composite(rec(PEDRAS[2]), (px - 24, ALT - 13))
    im.alpha_composite(capacho(), (px - 21, ALT - 33))
    im.alpha_composite(rec(JANELA), (58, 24)); im.alpha_composite(rec(PREGADA), (296, 24))
    hera(im, LADO + 6, 10)
    papeis(im)
    return im


def hera(im, x, y):
    """A hera de fora entrou pelo canto do telhado."""
    h = rec(HERA)
    for j in range(h.height):
        for i in range(h.width):
            r, g, bb, a = h.getpixel((i, j))
            if a and j < 46 - i * 1.4 + (i * 7 % 5) and (g > r + 8 or r + g + bb < 90):
                im.putpixel((x + i, y + j), (r, g, bb, 255))


def capacho():
    im, r = tela(42, 20), random.Random(3); b.ret(im, 0, 0, 42, 20, LINHA)
    for y in range(18):
        for x in range(r.randrange(0, 2), 40 - r.randrange(0, 2)):
            k = (y // 2 + (x // 3) % 2) % 3
            im.putpixel((x + 1, y + 1), c(("#6b5a3c", "#85714a", "#4c3f33")[k if r.random() > .12 else 2]))
    return im


def papeis(im):
    for x, y, cor, som in ((154, 32, "#d9cba9", "#a8967a"), (174, 41, "#c9b78f", "#94805f"), (193, 30, "#d9cba9", "#a8967a")):
        b.ret(im, x - 1, y - 1, 16, 19, LINHA); b.ret(im, x, y, 14, 17, c(cor)); b.ret(im, x, y + 14, 14, 3, c(som)); b.ret(im, x + 12, y + 3, 2, 12, c(som))
        b.ponto(im, x, y + 16, LINHA); b.ponto(im, x + 13, y, LINHA); b.ret(im, x + 6, y, 2, 2, c("#b8482f"))
    def p(x, y, w, h, k):
        b.ret(im, x, y, w, h, c(k))
    p(159, 38, 4, 3, "#4d8a3c"); p(158, 40, 6, 2, "#2f6a40"); p(160, 42, 2, 3, "#754b38")
    p(178, 48, 6, 4, "#8a5f41"); p(177, 47, 8, 1, "#8a3b30"); p(178, 46, 6, 1, "#b8482f"); p(180, 45, 2, 1, "#b8482f"); p(180, 50, 2, 2, "#43262b")
    p(196, 37, 2, 2, "#c4663a"); p(196, 39, 2, 4, "#3a6d80"); p(202, 39, 2, 2, "#c4663a"); p(202, 41, 2, 3, "#d9a441"); p(198, 41, 4, 1, "#c99a76")
    x, y = 216, 28                                                   # foto do pai, em moldura de madeira da casa
    b.ret(im, x - 1, y - 1, 28, 32, LINHA); q = madeira(26, 30, 2); im.paste(tom(q, 1.12), (x, y)); b.ret(im, x + 3, y + 3, 20, 24, LINHA)
    b.ret(im, x + 4, y + 4, 18, 13, c("#b39c74")); b.ret(im, x + 4, y + 17, 18, 9, c("#7c6a4e")); b.ret(im, x + 4, y + 4, 18, 3, c("#cbb68c"))
    b.ret(im, x + 5, y + 10, 9, 8, c("#5e4c40")); b.ret(im, x + 4, y + 8, 11, 3, c("#43363a")); b.ret(im, x + 8, y + 13, 3, 5, c("#2b2430"))
    b.ret(im, x + 16, y + 12, 4, 4, c("#a98867")); b.ret(im, x + 16, y + 10, 4, 3, c("#43363a")); b.ret(im, x + 15, y + 16, 6, 8, c("#43363a")); b.ret(im, x + 16, y + 17, 2, 4, c("#5e4c40"))


def pano(im, x0, y0, w, h, cores, sem):
    """Tecido com dobras em massas de borda dura, como o casaco dos personagens."""
    r = random.Random(sem)
    b.ret(im, x0, y0, w, h, cores[1])
    for _ in range(w * h // 95):                                    # dobras: traços inclinados que afinam
        x, y, comp, k = r.randrange(x0, x0 + w), r.randrange(y0 + 4, y0 + h), r.randrange(5, 14), r.choice((0, 2, 2))
        for i in range(comp):
            for j in range(3 if i < comp * .4 else 2 if i < comp * .75 else 1):
                xx, yy = x + i // 2 + j, y + i
                if x0 <= xx < x0 + w and y0 <= yy < y0 + h:
                    im.putpixel((xx, yy), cores[k])
    for y in range(y0, y0 + h):                                     # lados caídos
        n = 3 + (y * 5 // 4) % 3
        b.ret(im, x0 + w - n, y, n, 1, cores[2]); b.ret(im, x0 + w - 2, y, 2, 1, cores[3]); b.ret(im, x0, y, 1 + y % 3 // 2, 1, cores[2])
    for x in range(x0, x0 + w):
        n = 2 + (x * 3 // 5) % 3; b.ret(im, x, y0 + h - n, 1, n, cores[2]); b.ponto(im, x, y0 + h - 1, cores[3])


def cama(cores, retalhos, sem, boneca=False):
    """Cama de tábuas, travesseiro afundado e colcha de retalhos que escorrega pelos lados. 50x84."""
    im, r, n = tela(50, 84), random.Random(sem), b.ruido(sem + 20, 6)
    lencol, luz_l, som_l, esc_l = c("#d9cba9"), c("#efe3c2"), c("#a8967a"), c("#7a6a58")
    q = madeira(38, 26, sem + 7)                                      # cabeceira: tábuas serradas em curva, gastas em cima
    for x in range(38):
        topo = 4 + int(((x - 18.5) / 8) ** 2) + (1 if n(x, 3) > .62 else 0)
        b.ret(im, x + 6, topo - 1, 1, 30 - topo, LINHA)
        for y in range(topo, 28):
            p = q.getpixel((x, y - 2)); im.putpixel((x + 6, y), tuple(min(255, int(v * (1.22 if y == topo else 1))) for v in p[:3]) + (255,))
    def poste(x, y0, y1):
        b.ret(im, x - 1, y0 + 3, 8, y1 - y0 - 2, LINHA); im.paste(viga(y1 - y0 - 4), (x, y0 + 4))
        b.ret(im, x, y0 - 1, 6, 1, LINHA); b.ret(im, x - 1, y0, 8, 4, LINHA); b.ret(im, x, y0, 6, 4, MAD[3]); b.ret(im, x + 1, y0, 3, 1, MAD[5]); b.ret(im, x, y0 + 1, 2, 2, MAD[4]); b.ret(im, x, y0 + 3, 6, 1, MAD[1])
    poste(1, 6, 34); poste(43, 5, 34)
    b.ret(im, 4, 26, 42, 48, LINHA); b.ret(im, 5, 26, 40, 46, lencol); b.ret(im, 42, 26, 3, 46, som_l); b.ret(im, 5, 26, 40, 2, esc_l)
    linhas = {20: (13, 36), 21: (10, 39), 22: (9, 40), 23: (8, 41), 33: (8, 41), 34: (9, 40), 35: (11, 38), 36: (14, 31)}
    for y in range(20, 37):                                          # travesseiro fofo, com a marca da cabeça
        x0, x1 = linhas.get(y, (7, 42))
        b.ret(im, x0 - 1, y, x1 - x0 + 3, 1, LINHA)
        for x in range(x0, x1 + 1):
            fundo_ = math.hypot((x - 23) / 9.5, (y - 28) / 4.2); k = lencol
            if y < 24 or x < x0 + 3:
                k = luz_l
            if y > 32 or x > x1 - 3:
                k = som_l
            if fundo_ < 1:
                k = som_l if (x - 23) * .5 + (y - 28) < -1.2 else luz_l if (x - 23) * .3 + (y - 28) > 2 else lencol
            im.putpixel((x, y), k)
    b.ret(im, 14, 19, 22, 1, LINHA); b.ret(im, 14, 37, 18, 1, LINHA)
    for x, y, w in ((10, 25, 3), (11, 26, 2), (36, 30, 4), (35, 31, 2), (33, 24, 3)):
        b.ret(im, x, y, w, 1, som_l)
    esq = lambda y: 3 - (1 if n(y, 9) > .5 else 0) - (1 if 52 < y < 66 else 0)
    dir_ = lambda y: 46 + (1 if n(y, 31) > .45 else 0) + (1 if 44 < y < 57 else 0)
    topo = lambda x: 40 + round(1.6 * math.sin(x * .21 + sem)) + (2 if x > 34 else 0)
    barra = lambda x: 73 + round(1.5 * math.sin(x * .33 + sem * 2)) + (5 if 27 < x < 39 else 0) - (1 if x < 9 else 0)
    poste(1, 63, 83); poste(43, 62, 83)                              # pés: baixos, atrás do pano que cai
    b.ret(im, 7, 69, 36, 14, LINHA); im.paste(tom(madeira(36, 11, sem + 12), .92), (7, 71)); b.ret(im, 7, 70, 36, 1, MAD[5])
    cel = lambda x, y: ((x + round(2 * n(y, 2)) + sem) // 10, (y + round(3 * n(x, 5))) // 9)
    for x in range(0, 50):
        for y in range(36, 82):
            if not (esq(y) <= x <= dir_(y) and topo(x) <= y <= barra(x)):
                continue
            if (y >= 66) and (x < 7 or x > 42):                       # o pano passa por dentro dos postes
                continue
            a = cel(x, y); t = retalhos[(a[0] * 7 + a[1] * 5 + (a[0] ^ a[1])) % len(retalhos)]
            corpo_ = abs(x - 24) / 23                                 # o colchão arredonda o pano
            k = 1 if corpo_ < .82 else 2
            dobra = n(x * .55 + y * .5, y * .16)
            if dobra > .68 and corpo_ < .8:
                k = 0
            elif dobra < .30:
                k = 2
            if x >= dir_(y) - 1 or y >= barra(x) - 1 or corpo_ > .95 and x > 24:
                k = 3
            if y > 70 and k < 2:
                k = 2
            im.putpixel((x, y), t[k])
            if cel(x + 1, y) != a and (y + a[0]) % 3 and k < 3:         # costura à mão, com pontos falhados
                im.putpixel((x, y), t[3] if (x + y) % 2 else t[2])
            elif cel(x, y + 1) != a and (x + a[1]) % 3 and k < 3:
                im.putpixel((x, y), t[3] if (x + y) % 2 else t[2])
    px = im.load()
    for x in range(0, 50):                                           # contorno do pano, só onde ele termina
        y = barra(x) + 1
        if 7 <= x <= 42:
            px[x, y] = LINHA
    for y in range(41, 66):
        px[max(0, esq(y) - 1), y] = LINHA; px[min(49, dir_(y) + 1), y] = LINHA
    for x in range(4, 46):                                           # dobra do lençol por cima da colcha
        y0 = topo(x) - 2; h = 4 + (1 if n(x, 14) > .55 else 0)
        b.ret(im, x, y0 - 1, 1, 1, esc_l); b.ret(im, x, y0, 1, h, lencol); b.ponto(im, x, y0, luz_l); b.ponto(im, x, y0 + h - 1, som_l); b.ponto(im, x, y0 + h, cores[3])
        if x % 9 in (3, 4) and h > 4:
            b.ponto(im, x, y0 + 2, som_l)
    if boneca:                                                       # boneca de pano da Lina, encostada no travesseiro
        cab, pele, vest = c("#7a4a2c"), c("#d8b088"), c("#8a4338")
        b.ret(im, 32, 28, 8, 14, LINHA); b.ret(im, 31, 30, 10, 3, LINHA); b.ret(im, 33, 29, 6, 5, pele); b.ret(im, 32, 29, 7, 2, cab); b.ret(im, 32, 31, 1, 3, cab); b.ret(im, 39, 30, 1, 4, cab)
        b.ponto(im, 34, 32, LINHA); b.ponto(im, 37, 32, LINHA); b.ret(im, 33, 34, 6, 6, vest); b.ret(im, 34, 34, 2, 5, c("#b0604a")); b.ret(im, 31, 35, 2, 2, pele); b.ret(im, 39, 36, 2, 2, pele); b.ret(im, 33, 40, 2, 2, pele); b.ret(im, 37, 40, 2, 2, pele)
    return im


def fogao():
    """Chaminé e alicerce da casa, com a boca do fogo. 68x98."""
    im = tela(68, 98)
    b.ret(im, 15, 0, 38, 46, LINHA); im.alpha_composite(pedra(36, 46, 6), (16, 0))
    b.ret(im, 1, 44, 66, 54, LINHA); im.alpha_composite(pedra(64, 52, 8), (2, 45))
    b.ret(im, 0, 40, 68, 8, LINHA); im.paste(viga(66, True), (1, 41))
    arco = {58: 9, 59: 12, 60: 14, 61: 15, 62: 16, 63: 17}
    for y in range(56, 94):
        w = 0 if y < 58 else arco.get(y, 18)
        if w:
            b.ret(im, 34 - w - 2, y, 2 * w + 4, 1, PEDRA[1 if y % 6 else 0]); b.ret(im, 34 - w, y, 2 * w, 1, LINHA)
    for y in range(64, 92, 6):                                      # pedras do arco
        b.ret(im, 13, y, 3, 4, PEDRA[3]); b.ret(im, 13, y, 3, 1, PEDRA[4]); b.ret(im, 52, y, 3, 4, PEDRA[2])
    q = tom(viga(26, True), .8); im.paste(q.crop((0, 0, 26, 5)), (21, 87)); im.paste(q.crop((4, 0, 24, 5)), (24, 82))
    b.ret(im, 23, 27, 22, 14, LINHA); b.ret(im, 24, 28, 20, 12, PEDRA[0]); b.ret(im, 24, 28, 20, 2, PEDRA[2]); b.ret(im, 26, 31, 3, 6, PEDRA[1]); b.ret(im, 31, 25, 6, 3, PEDRA[1])
    b.ret(im, 20, 31, 3, 3, LINHA); b.ret(im, 45, 31, 3, 3, LINHA)
    return im


def fogos():
    """Fogo da oficina do PixelLab, em repetição, aparado pela boca de pedra. 16 quadros de 68x98."""
    import json
    folha = Image.open(f"{m.ORI}/efeitos/lareira.png").convert("RGBA"); o = []
    arco = {59: 11, 60: 13, 61: 14, 62: 15, 63: 16}
    for f in json.load(open(f"{m.ORI}/efeitos/lareira.json"))["frames"]:
        k = f["frame"]; q = folha.crop((k["x"], k["y"], k["x"] + k["w"], k["y"] + k["h"])); im = tela(68, 98); im.alpha_composite(q, (34 - 24, 87 - 43)); px = im.load()
        for y in range(98):
            for x in range(68):
                if px[x, y][3] and (y < 59 or abs(x + .5 - 34) > arco.get(y, 17)):
                    px[x, y] = (0, 0, 0, 0)
        o.append(im)
    return o


def fogo():
    return fogos()[0]


def mesa():
    im = tela(68, 50)
    for x in (4, 57):
        b.ret(im, x, 28, 8, 21, LINHA); im.paste(viga(19), (x + 1, 29))
    b.ret(im, 1, 2, 66, 35, LINHA)
    t = rec(PORTA).rotate(90, expand=True)                          # tampo: tábuas da porta, deitadas
    im.paste(t.crop((0, 1, 59, 28)), (2, 3)); im.paste(t.crop((4, 1, 9, 28)), (61, 3)); im.paste(tom(viga(64, True), .8), (2, 31))
    for x, y in ((12, 13), (46, 11)):
        b.ret(im, x + 1, y - 1, 10, 10, LINHA); b.ret(im, x, y, 12, 8, LINHA); b.ret(im, x + 1, y, 10, 8, PEDRA[3]); b.ret(im, x + 2, y, 8, 6, PEDRA[4]); b.ret(im, x + 4, y + 2, 4, 3, PEDRA[2])
    fl = CASA.crop((52, 153, 68, 167)); b.ret(im, 28, 13, 10, 11, LINHA); b.ret(im, 29, 14, 8, 9, c("#33586c")); b.ret(im, 30, 14, 2, 7, c("#4f8296")); b.ret(im, 35, 14, 2, 9, c("#1f3a40"))
    for j in range(13):                                             # flores da janela, em um pote
        for i in range(16):
            p = fl.getpixel((i, j))
            if p[3] and abs(i - 7.5) < 7.5 - abs(j - 6) * .5 and (p[0] > 150 or p[1] > p[2] + 14):
                im.putpixel((25 + i, 1 + j), p)
    return im


def cadeira():
    im = tela(24, 34); q = madeira(16, 12, 31)
    b.ret(im, 2, 0, 20, 33, LINHA); b.ret(im, 9, 27, 6, 7, (0, 0, 0, 0)); im.paste(q, (4, 2)); b.ret(im, 4, 7, 16, 2, LINHA)
    im.paste(viga(16).crop((0, 0, 3, 16)), (3, 1)); im.paste(viga(16).crop((3, 0, 6, 16)), (18, 1))
    b.ret(im, 1, 15, 22, 12, LINHA); im.paste(tom(madeira(20, 7, 33), 1.12), (2, 16)); im.paste(tom(viga(20, True), .7).crop((0, 0, 20, 3)), (2, 23))
    im.paste(viga(7).crop((0, 0, 4, 7)), (3, 26)); im.paste(viga(7).crop((0, 0, 4, 7)), (17, 26)); b.ret(im, 2, 33, 20, 1, (0, 0, 0, 0)); b.ret(im, 2, 32, 6, 1, LINHA); b.ret(im, 16, 32, 6, 1, LINHA)
    return im


def estante():
    im, r = tela(54, 74), random.Random(8); b.ret(im, 0, 0, 54, 74, LINHA)
    im.paste(viga(52, True), (1, 1)); im.paste(viga(66), (1, 7)); im.paste(viga(66), (47, 7))
    cores = (("#5e2f33", "#8a4338", "#b0604a"), ("#24493c", "#2f6a40", "#4d8a3c"), ("#2c4258", "#33586c", "#4f8296"), ("#6b4a2c", "#94703a", "#bd9650"), ("#43363a", "#5e4c50", "#7d6a68"))
    for y in (8, 29, 50):
        b.ret(im, 8, y, 38, 17, c("#1d1220")); im.paste(viga(38, True).crop((0, 0, 38, 4)), (8, y + 17))
        x = 9
        while x < 43:
            k = [c(v) for v in r.choice(cores)]
            if r.random() < .3 and x < 38:                          # pote de barro com tampa de pano
                b.ret(im, x, y + 9, 7, 8, k[1]); b.ret(im, x + 1, y + 10, 2, 4, k[2]); b.ret(im, x + 5, y + 9, 2, 8, k[0]); b.ret(im, x + 1, y + 6, 5, 3, c("#a8967a")); b.ret(im, x + 1, y + 6, 3, 1, c("#d9cba9")); x += 8; continue
            h, w = r.randrange(9, 15), r.randrange(3, 5)
            b.ret(im, x, y + 17 - h, w, h, k[1]); b.ret(im, x, y + 17 - h, 1, h, k[2]); b.ret(im, x + w - 1, y + 18 - h, 1, h - 1, k[0]); b.ret(im, x, y + 20 - h, w, 1, k[2]); b.ret(im, x, y + 14, w, 1, k[0]); x += w + (1 if r.random() < .5 else 3 if r.random() < .3 else 0)
    im.paste(tom(viga(52, True), .7).crop((0, 0, 52, 3)), (1, 71))
    return im


def bau():
    im = tela(38, 30); b.ret(im, 0, 1, 38, 29, LINHA); b.ret(im, 0, 1, 1, 1, (0, 0, 0, 0)); b.ret(im, 37, 1, 1, 1, (0, 0, 0, 0))
    im.paste(tom(madeira(36, 10, 41), 1.1), (1, 2)); im.paste(tom(madeira(36, 14, 43), .88), (1, 14))
    for x in (5, 28):
        b.ret(im, x - 1, 1, 7, 28, LINHA); b.ret(im, x, 2, 5, 26, PEDRA[1]); b.ret(im, x, 2, 2, 9, PEDRA[3]); b.ret(im, x, 15, 1, 12, PEDRA[2])
        for y in (4, 17, 25):
            b.ponto(im, x + 3, y, PEDRA[4])
    b.ret(im, 15, 9, 8, 10, LINHA); b.ret(im, 16, 10, 6, 7, c("#94703a")); b.ret(im, 16, 10, 5, 2, c("#d9a441")); b.ret(im, 18, 13, 2, 3, LINHA)
    return im


def tapete():
    """Tapete gasto: bordas desfiadas, cores queimadas e falhas na trama."""
    im, r = tela(124, 66), random.Random(6)
    esc, ver, cla, azu = c("#5a2c31"), c("#7d3f38"), c("#b08a56"), c("#33505c")
    for y in range(62):
        for x in range(r.choice((0, 0, 1)), 120 - r.choice((0, 0, 1))):
            d = min(x, 119 - x, y, 61 - y); lx, ly = abs((x % 30) - 15), abs(((y - 1) % 30) - 15); l = lx + ly
            k = esc if d < 2 else azu if d < 7 else cla if d == 7 else ver if l > 12 else cla if l > 10 else azu if l > 5 else ver if l > 2 else cla
            if d in (3, 4, 5) and (x + y) % 8 < 3:
                k = cla if d == 4 else azu
            im.putpixel((x + 2, y + 2), k)
    for _ in range(95):                                             # sujeira e desgaste, em manchas curtas
        x, y, w, f = r.randrange(4, 112), r.randrange(4, 62), r.randrange(2, 9), r.choice((.72, .8, 1.14))
        for i in range(w):
            p = im.getpixel((x + i, y))
            if p[3]:
                im.putpixel((x + i, y), tuple(min(255, int(v * f)) for v in p[:3]) + (255,))
    for y in range(0, 62, 2):
        if r.random() < .8:
            b.ret(im, 0, y + 2, 2, 1, cla); b.ret(im, 122, y + 2, 2, 1, cla)
    return im


AZUL = [c(x) for x in ("#4f8296", "#33586c", "#24405a", "#1a2740")]
AMARELO = [c(x) for x in ("#d9a441", "#b07c34", "#80552d", "#4f3129")]
MUSGO = [c(x) for x in ("#6f8a5c", "#4d6a4a", "#35503f", "#223430")]
CINZA = [c(x) for x in ("#94847c", "#75655f", "#584a4c", "#3a3038")]
TIJOLO = [c(x) for x in ("#b0604a", "#8a4338", "#5e2f33", "#3f2028")]
PECAS = {"interior_fundo": fundo, "cama_heroi": lambda: cama(AZUL, (AZUL, AZUL, MUSGO, AZUL, CINZA), 1), "cama_lina": lambda: cama(AMARELO, (AMARELO, AMARELO, TIJOLO, AMARELO, MUSGO), 4, True),
         "fogao": fogao, "mesa": mesa, "cadeira": cadeira, "estante": estante, "bau": bau, "tapete": tapete}
# nome, centro x e base y, em pixels da sala
POSICOES = [("tapete", 208, 210), ("cama_heroi", 42, 160), ("cama_lina", 118, 160), ("bau", 168, 116), ("fogao", 370, 118), ("estante", 270, 108), ("mesa", 312, 206), ("cadeira", 262, 200)]


def exportar(pasta):
    os.makedirs(pasta, exist_ok=True)
    for n, f in PECAS.items():
        f().save(f"{pasta}/{n}.png")
    for i, q in enumerate(fogos()):
        q.save(f"{pasta}/fogao_fogo_{i:02}.png")


def previa(arq):
    im = Image.new("RGBA", (LARG, ALT)); im.alpha_composite(fundo())
    for n, x, y in POSICOES:
        q = PECAS[n](); im.alpha_composite(q, (round(x - q.width / 2), y - q.height))
        if n == "fogao":
            im.alpha_composite(fogo(), (round(x - q.width / 2), y - q.height))
    for f, x, y, l in (("heroi", 214, 240, 0), ("lina", 176, 236, 0)):
        q = Image.open(f"{m.SAIDA}/{f}.png").crop((0, l * 80, 80, l * 80 + 80)); im.alpha_composite(q, (x - 40, y - 65))
    im.convert("RGB").resize((LARG * 3, ALT * 3), 0).save(arq)


if __name__ == "__main__":
    exportar(f"{m.SAIDA}/interior")
    if len(sys.argv) > 1:
        previa(sys.argv[1])
