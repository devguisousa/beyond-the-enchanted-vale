"""Construções e objetos do vilarejo, montados com recortes da casa aprovada.

O vilarejo é conservado: mesmas telhas, portas, janelas, chaminé e pedras da casa, sem
musgo nem buracos, com cores próprias em cada telhado. Nada é redimensionado.
"""
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
from interior import CASA, LINHA, MAD, PEDRA, PEDRAS, JANELA, madeira, pedra, fileira, tela, tom, viga  # noqa: E402

b, c = m.base, m.base.c
CLARAS = [(31, 50, 41, 57), (53, 41, 64, 47), (63, 31, 73, 38), (28, 76, 40, 83), (53, 76, 64, 83), (102, 76, 112, 83), (57, 50, 67, 57)]
ESCURAS = [(86, 32, 97, 40), (104, 50, 115, 57), (178, 58, 189, 65), (182, 68, 193, 73), (120, 58, 130, 66), (181, 102, 193, 110)]
CUMEEIRA = [(29, 21, 41, 28), (43, 22, 55, 29), (56, 23, 67, 29), (82, 25, 93, 31), (95, 25, 106, 31)]
TELHADOS = {"terracota": (196, 104, 70), "azul": (96, 124, 152), "verde": (112, 138, 88), "ocre": (204, 158, 88), "ardosia": (146, 136, 142), "vinho": (150, 78, 82)}


def pintar(im, cor, ref=150, mistura=.88, so=None):
    """Troca a cor e mantém o claro e escuro do recorte."""
    im = im.copy(); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3] and sum(p[:3]) > 110 and (so is None or so(p)):
                v = sum(p[:3]) / 3 / ref
                px[x, y] = tuple(max(0, min(255, int(k * v * mistura + q * (1 - mistura)))) for k, q in zip(cor, p[:3])) + (255,)
    return im


def limpar(im):
    """Tira musgo e hera das pedras."""
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, bb, a = px[x, y]
            if a and g > r + 4 and g > bb + 4 or a and g > bb + 34 and g > r * .94:
                v = max(38, (r + g + bb) // 3); px[x, y] = (v + 4, v - 2, v, 255)
    return im


def telhado(base, topo, alt, cor, sem):
    """Trapézio de telhas em fileiras desencontradas, mais claro à esquerda."""
    r, o = random.Random(sem), tela(base, alt)
    k = 0
    for y in range(8, alt, 9):
        dentro = round((base - topo) / 2 * (1 - y / alt)); x0, x1 = dentro, base - dentro
        b.ret(o, x0, y - 1, x1 - x0, min(10, alt - y + 1), LINHA)
        x = x0 + 1 - (k % 2) * 6
        while x < x1 - 1:
            f = (x - x0) / (x1 - x0)
            t = pintar(CASA.crop(r.choice(CLARAS if r.random() > f * 1.25 - .12 else ESCURAS)), cor)
            if r.random() < .4:
                t = t.transpose(Image.FLIP_LEFT_RIGHT)
            for j in range(min(8, alt - y)):
                for i in range(11):
                    if x0 < x + i < x1 - 1 and i < t.width:
                        o.putpixel((x + i, y + j), t.getpixel((i, min(j, t.height - 1))))
            x += 12
        k += 1
    x = (base - topo) // 2 - 3
    b.ret(o, x, 0, topo + 6, 9, LINHA)
    while x < (base + topo) // 2 + 2:
        t = pintar(CASA.crop(r.choice(CUMEEIRA)), cor); t = t.crop((0, 0, min(t.width, (base + topo) // 2 + 2 - x), 6)); o.paste(t, (x + 1, 1), t); x += 13
    return o


def reboco(w, h, sem):
    """Parede caiada, com manchas curtas de borda dura e vigas à mostra."""
    r, im = random.Random(sem), tela(w, h)
    b.ret(im, 0, 0, w, h, c("#c9b48c"))
    for _ in range(w * h // 38):
        x, y, l, k = r.randrange(w), r.randrange(h), r.randrange(3, 11), r.choice(("#d8c59d", "#d8c59d", "#b89f78", "#e2d2ad"))
        for i in range(l):
            for j in range(1 + (i > 1 and i < l - 2)):
                if x + i < w and y + j < h:
                    im.putpixel((x + i, y + j), c(k))
    for _ in range(w * h // 900):                                   # rachaduras pequenas
        x, y = r.randrange(4, w - 4), r.randrange(4, h - 8)
        for i in range(r.randrange(3, 7)):
            im.putpixel((min(w - 1, x + i // 2), min(h - 1, y + i)), c("#8f7658"))
    for y in range(0, h, 40):
        b.ret(im, 0, y - 1, w, 8, LINHA); im.paste(viga(w, True), (0, y))
    return im


def janela():
    """A janela da casa, com os vidros inteiros."""
    j = CASA.crop(JANELA)
    for y in range(6, 27):
        for x in range(5, 33):
            if sum(j.getpixel((x, y))[:3]) < 110 and y < 24:
                j.putpixel((x, y), c("#33586c") if (x + y) % 9 > 2 else c("#4f8296"))
    return j


def entrada(cor_telhado, porta=None):
    """Frontão, batente, porta e degrau, em uma peça só. A base da parede fica 10 px acima do fim."""
    o = tela(71, 123)
    for y in range(86, 209):
        for x in range(75, 146):
            dentro = abs(x - 110) <= y - 84 if y < 119 else 77 <= x <= 143 if y < 124 else 84 <= x <= 135
            p = CASA.getpixel((x, y))
            if dentro and p[3]:
                if y < 124 and p[1] > p[0] * .92 and p[1] > p[2] + 14:
                    v = sum(p[:3]) / 330; p = tuple(min(255, int(k * v)) for k in cor_telhado) + (255,)
                if porta and 96 <= x <= 123 and 135 <= y < 196 and sum(p[:3]) > 110 and not (117 <= x <= 122 and 162 <= y <= 167):
                    v = sum(p[:3]) / 270; p = tuple(min(255, int(k * v)) for k in porta) + (255,)
                o.putpixel((x - 75, y - 86), p)
    return o


def chamine():
    o = CASA.crop((158, 1, 188, 46))
    for y in range(9, 45):
        for x in list(range(3)) + list(range(27, 30)):
            o.putpixel((x, y), (0, 0, 0, 0))
    return pintar(o, (134, 122, 118), 118, .7)


ICONES = {
    "bigorna": ("............", "..########..", "##########..", ".#########..", "...#####....", "....###.....", "....###.....", "..#######...", "..#######..."),
    "livro": ("............", ".####..####.", "############", "#+++####+++#", "#+++#..#+++#", "#+++#..#+++#", "############", ".####..####.", "............"),
    "bolsa": ("....####....", ".....##.....", "....####....", "..########..", ".####++####.", ".###+##+###.", ".####++####.", ".##########.", "..########.."),
    "folha": (".......####.", ".....######.", "...#######..", "..###+####..", ".###+####...", ".##+####....", ".#+####.....", ".+###.......", "+..........."),
    "caneca": ("..++++++....", ".++++++++...", ".########.##", ".#+####+#..#", ".#+####+#..#", ".#+####+#.##", ".#+####+##..", ".########...", ".########..."),
    "serrote": ("............", "##..........", "####........", "#######.....", "##########..", "############", "+#+#+#+#++++", "........++++", "............"),
}


def tabuleta(icone, cor):
    """Placa de madeira clara, presa no frontão."""
    im = tela(22, 17); b.ret(im, 0, 0, 22, 17, LINHA); b.ret(im, 1, 1, 20, 15, c("#c79a62")); b.ret(im, 1, 1, 20, 1, c("#e2be86")); b.ret(im, 1, 14, 20, 2, MAD[5])
    for x, y, l in ((3, 4, 5), (14, 6, 5), (4, 12, 6)):
        b.ret(im, x, y, l, 1, c("#b0834f"))
    for j, l in enumerate(ICONES[icone]):
        for i, k in enumerate(l):
            if k != ".":
                b.ponto(im, 5 + i, 4 + j, c(cor) if k == "#" else c("#f4ead2"))
    return im


def toldo(w, cor):
    im = tela(w, 20)
    for x in range(w):
        faixa = (x // 7) % 2; alt = 15 + (2 if 1 < x % 7 < 5 else 0)
        for y in range(alt):
            k = c("#e2d2ad") if faixa else c(cor)
            f = 1.1 if y < 3 else .74 if y > 10 else .92 if (x * 3 + y) % 11 == 0 else 1
            im.putpixel((x, y), tuple(min(255, int(v * f)) for v in k[:3]) + (255,))
        im.putpixel((x, 0), LINHA); im.putpixel((x, alt), LINHA)
    b.ret(im, 0, 0, 1, 17, LINHA); b.ret(im, w - 1, 0, 1, 17, LINHA)
    return im


def paredes(tipo, w, h, sem):
    q = {"madeira": madeira, "reboco": reboco, "pedra": lambda *a: limpar(pedra(*a))}
    if tipo == "misto":                                             # pedra embaixo, caiado em cima
        o = reboco(w, h, sem); y = h - 66; o.paste(q["pedra"](w, 66, sem), (0, y)); b.ret(o, 0, y - 1, w, 8, LINHA); o.paste(viga(w, True), (0, y)); return o
    if tipo == "celeiro":                                           # tábuas em pé, pintadas
        return pintar(madeira(h, w, sem).rotate(90, expand=True), (150, 62, 54), 92, .85)
    return q[tipo](w, h, sem)


def predio(larg, alt_parede, alt_telhado, cor, parede, janelas, porta_x, sem, porta=None, chamine_x=None, placa=None, cor_toldo=None):
    """larg: parede. janelas: (x do centro, altura acima da base). Devolve a imagem e a lista das janelas."""
    rgb, aba = TELHADOS[cor], 9
    w = larg + 2 * aba
    folga = 26 if chamine_x is not None else 0
    y_par = folga + alt_telhado - 5; base = y_par + alt_parede
    im = tela(w, base + 10)
    q = paredes(parede, larg, alt_parede, sem)
    b.ret(im, aba - 1, y_par, larg + 2, alt_parede, LINHA); im.paste(q, (aba, y_par))
    for x in (aba, aba + larg - 6):
        b.ret(im, x - 1, y_par, 8, alt_parede, LINHA); im.paste(viga(alt_parede), (x, y_par))
    pd = fileira(larg, PEDRAS[:2], random.Random(sem), False, 14); b.ret(im, aba - 1, base - 14, larg + 2, 14, LINHA); im.alpha_composite(limpar(pd), (aba, base - 14))
    for x in range(aba, aba + larg):                                # sombra do beiral
        for y in range(5, 11 + (x // 4 * 5 % 4)):
            p = im.getpixel((x, y_par + y)); im.putpixel((x, y_par + y), tuple(int(v * k) for v, k in zip(p[:3], (.42, .38, .5))) + (255,))
    b.ret(im, 3, y_par, w - 6, 6, LINHA)
    for x in range(12, w - 14, 16):                                 # pontas dos caibros
        b.ret(im, x, y_par + 5, 4, 4, MAD[3]); b.ret(im, x, y_par + 5, 4, 1, MAD[4])
    im.alpha_composite(telhado(w, w - 34, alt_telhado, rgb, sem), (0, folga))
    if chamine_x is not None:
        im.alpha_composite(chamine(), (chamine_x, 0))
    vid = []
    for x, h in janelas:
        p = (aba + x - 20, base - h); im.alpha_composite(janela(), p); vid.append((p[0] + 5, p[1] + 6, p[0] + 33, p[1] + 24))
    if cor_toldo:
        t = toldo(56, cor_toldo); im.alpha_composite(t, (aba + janelas[0][0] - 28, base - 84))
    im.alpha_composite(entrada(rgb, porta), (aba + porta_x - 35, base - 113))
    if placa:
        im.alpha_composite(tabuleta(*placa), (aba + porta_x - 11, base - 97))
    return im, vid


PREDIOS = {
    "ferraria": lambda: predio(188, 84, 84, "ardosia", "pedra", [(38, 68)], 98, 21, (110, 62, 44), 142, ("bigorna", "#2b2430")),
    "biblioteca": lambda: predio(214, 132, 92, "azul", "reboco", [(36, 68), (178, 68), (36, 121), (178, 121)], 107, 22, (62, 92, 120), None, ("livro", "#7d3f38")),
    "loja": lambda: predio(182, 84, 80, "terracota", "madeira", [(36, 68), (152, 68)], 94, 23, (72, 108, 82), None, ("bolsa", "#8a4338"), "#b8482f"),
    "clinica": lambda: predio(186, 84, 82, "verde", "reboco", [(36, 68), (152, 68)], 94, 24, (168, 158, 140), 24, ("folha", "#2f6a40")),
    "moradia1": lambda: predio(168, 82, 76, "ocre", "madeira", [(134, 68)], 58, 25, (140, 66, 52), 122),
    "moradia2": lambda: predio(164, 82, 78, "vinho", "reboco", [(32, 68)], 110, 26, (84, 110, 128), 18),
}


# ------------------------------------------------------------------ objetos
def flores_da_janela(im, x, y, w=26):
    fl = CASA.crop((41, 154, 68, 167))
    for j in range(fl.height):
        for i in range(min(w, fl.width)):
            p = fl.getpixel((i, j))
            if p[0] > 150 or p[1] > p[2] + 10:
                im.putpixel((x + i, y + j), p)


def poco():
    im = tela(64, 92)
    for x in (9, 49):
        b.ret(im, x - 1, 24, 8, 48, LINHA); im.paste(viga(46), (x, 25))
    b.ret(im, 10, 40, 44, 5, LINHA); im.paste(tom(viga(42, True), .9).crop((0, 0, 42, 3)), (11, 41))
    b.ret(im, 31, 44, 2, 12, c("#a8967a")); b.ret(im, 26, 54, 12, 11, LINHA); b.ret(im, 27, 55, 10, 9, MAD[3]); b.ret(im, 27, 57, 10, 2, PEDRA[3]); b.ret(im, 27, 55, 3, 9, MAD[4])
    for y in range(60, 91):                                         # anel de pedra
        f = 30 if 66 < y < 86 else 28 if 63 < y < 89 else 24
        b.ret(im, 32 - f, y, 2 * f, 1, LINHA)
    b.ret(im, 9, 63, 46, 5, c("#1a2740")); b.ret(im, 13, 65, 30, 1, c("#33586c"))
    p = limpar(pedra(58, 22, 5))
    for y in range(22):
        f = 28 if y < 17 else 26 if y < 20 else 22
        im.alpha_composite(p.crop((29 - f, y, 29 + f, y + 1)), (32 - f, 68 + y))
    t = telhado(64, 34, 30, TELHADOS["terracota"], 9); im.alpha_composite(t, (0, 0)); b.ret(im, 2, 29, 60, 2, LINHA)
    return im


def banca(cor, itens, sem):
    im = tela(78, 72); r = random.Random(sem)
    for x in (4, 68):
        b.ret(im, x - 1, 14, 8, 57, LINHA); im.paste(viga(55), (x, 15))
    b.ret(im, 1, 38, 76, 26, LINHA); im.paste(tom(madeira(74, 14, sem), .85), (2, 49)); im.paste(tom(madeira(74, 9, sem + 1), 1.12), (2, 39))
    for k in range(3):                                              # caixas inclinadas com produtos
        x = 6 + k * 23; b.ret(im, x, 34, 21, 13, LINHA); b.ret(im, x + 1, 35, 19, 11, MAD[2]); cores = [c(v) for v in itens[k]]
        for _ in range(16):
            i, j = r.randrange(16), r.randrange(7); b.ret(im, x + 2 + i, 36 + j, 3, 3, cores[0]); b.ret(im, x + 2 + i, 36 + j, 2, 1, cores[1]); b.ponto(im, x + 4 + i, 38 + j, cores[2])
        b.ret(im, x, 45, 21, 1, MAD[4])
    im.alpha_composite(toldo(78, cor), (0, 0))
    return im


def banco():
    im = tela(48, 24)
    for x in (4, 38):
        b.ret(im, x - 1, 12, 8, 12, LINHA); im.paste(viga(10), (x, 13))
    for y, f in ((0, .92), (9, 1.12)):
        b.ret(im, 0, y, 48, 8, LINHA); im.paste(tom(viga(46, True), f), (1, y + 1))
    return im


def floreira():
    im = tela(32, 26); b.ret(im, 0, 11, 32, 15, LINHA); im.paste(madeira(30, 13, 51), (1, 12)); b.ret(im, 1, 12, 30, 2, MAD[5])
    b.ret(im, 3, 6, 26, 6, c("#1f3a40")); flores_da_janela(im, 3, 0)
    return im


def bigorna():
    im = tela(34, 30); b.ret(im, 9, 14, 17, 16, LINHA); im.paste(madeira(15, 14, 61), (10, 15)); b.ret(im, 9, 20, 17, 2, PEDRA[1])
    for y, x0, x1, k in ((1, 6, 30, 4), (2, 3, 31, 3), (3, 4, 31, 2), (4, 6, 31, 2), (5, 9, 30, 1), (6, 12, 26, 1), (7, 13, 25, 1), (8, 13, 25, 1), (9, 12, 26, 2), (10, 10, 28, 2), (11, 10, 28, 1)):
        b.ret(im, x0 - 1, y, x1 - x0 + 2, 1, LINHA); b.ret(im, x0, y, x1 - x0, 1, PEDRA[k])
    b.ret(im, 6, 0, 24, 1, LINHA); b.ret(im, 9, 12, 20, 2, LINHA)
    return im


def caixote():
    im = tela(28, 28); b.ret(im, 0, 0, 28, 28, LINHA); im.paste(tom(madeira(26, 9, 71), 1.15), (1, 1)); im.paste(tom(madeira(26, 16, 73), .9), (1, 11))
    for x in (1, 21):
        im.paste(viga(16), (x, 11)); b.ret(im, x + (6 if x == 1 else -1), 11, 1, 16, LINHA)
    return im


def calcada():
    """Pedras assentadas no chão da praça, com terra entre elas."""
    im, r = tela(256, 168), random.Random(31)
    fontes = [(140, 187, 145, 191), (161, 186, 172, 191), (176, 186, 187, 191), (190, 186, 199, 191), (143, 193, 153, 198), (155, 192, 166, 198), (185, 192, 198, 198)]
    y = 4
    while y < 160:
        x = r.randrange(0, 8)
        while x < 246:
            t = CASA.crop(r.choice(fontes)); u, v = (x + t.width / 2 - 128) / 124, (y + 3 - 84) / 80; d = u * u + v * v
            if d < 1 and r.random() > max(0, d - .62) * 2.1 and not (d < .055):
                t = tom(pintar(t, (188, 170, 142), 128, .8), 1, .62); b.ret(im, x, y + 1, t.width + 1, t.height, c("#8a6d50")); im.alpha_composite(t, (x, y))
            x += t.width + r.randrange(2, 4)
        y += 8
    return im


OBJETOS = {"poco": poco, "banca1": lambda: banca("#b8482f", (("#c4663a", "#e89a5a", "#80402c"), ("#4d8a3c", "#7cb25a", "#2f6a40"), ("#d9a441", "#f0cc78", "#94703a")), 41),
           "banca2": lambda: banca("#33586c", (("#8a4338", "#c4663a", "#5e2f33"), ("#d9cba9", "#efe3c2", "#a8967a"), ("#4f8296", "#86b4c0", "#33586c")), 43),
           "banco": banco, "floreira": floreira, "bigorna": bigorna, "caixote": caixote, "calcada": calcada}


def acesas(im, vidros):
    """Só os vidros, em cor de luz, para a noite."""
    o = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for x0, y0, x1, y1 in vidros:
        for y in range(y0, y1):
            for x in range(x0, x1):
                r, g, bb, a = im.getpixel((x, y))
                if a and bb > r + 14 and bb >= g - 4:
                    k = min(1, (r + g + bb) / 380); o.putpixel((x, y), (255, int(150 + 60 * k), int(60 + 60 * k), 255))
    return o


def exportar(pasta, predios=PREDIOS, objetos=OBJETOS):
    os.makedirs(pasta, exist_ok=True)
    for n, f in predios.items():
        im, v = f(); im.save(f"{pasta}/{n}.png"); acesas(im, v).save(f"{pasta}/{n}_janela_acesa.png")
    for n, f in objetos.items():
        f().save(f"{pasta}/{n}.png")
