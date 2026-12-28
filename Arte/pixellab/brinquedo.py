"""O cavalinho de madeira com o nome raspado: ícone, peça no chão da gruta e a ilustração da cena."""
import math
import os
import random
import sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

c = m.base.c
LINHA = c("#140c1c")
MAD = [c(x) for x in ("#f0c488", "#cf9458", "#a56a3e", "#774630", "#4c2b2a")]
P = {".": None, "k": LINHA, "a": MAD[0], "b": MAD[1], "d": MAD[2], "e": MAD[3], "r": c("#b8443c"), "R": c("#7c2834"), "c": c("#e6d3a4")}
ICONE = ("..........kk....", ".........kabk...", "........krabbk..", "........krbbbbk.", ".k......krbdkbk.", "kRk...kkkrbdkkk.", "kRkkkkbbbbbdk...", ".kRbaabbbbddk...", "..kbbbcdcbdek...", "..kbddddddek....", "..kbdkkkkbdk....", "..kbk...kbdk....", ".kkekkkkkkekk...", "kdkbdddddkbdk...", ".kkkkkkkkkkk....")


def desenho(l, largura=16, altura=16):
    im = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
    for y, lin in enumerate(l):
        for x, k in enumerate(lin):
            if P[k]:
                im.putpixel((x, y), P[k])
    return im


def cavalo():
    """O brinquedo de perto, 190x150: corpo entalhado a faca, crina pintada, rodinhas e o nome raspado na barriga."""
    F = 1; im = Image.new("L", (190, 150), 0); d = ImageDraw.Draw(im); r = random.Random(4); n = m.base.ruido(31, 7); g = m.base.ruido(32, 3)
    PARTES = [  # polígono e tom de base
        ("rabo", [(34, 54), (20, 60), (12, 80), (16, 98), (26, 92), (28, 76), (40, 66)], 5),
        ("tras", [(44, 82), (66, 86), (64, 104), (58, 124), (44, 124), (42, 104)], 3), ("frente", [(108, 84), (128, 78), (130, 100), (126, 124), (111, 124), (108, 104)], 3),
        ("corpo", [(36, 56), (50, 48), (80, 52), (104, 46), (126, 50), (134, 66), (130, 86), (110, 92), (70, 92), (44, 90), (34, 74)], 2),
        ("pescoco", [(102, 50), (112, 28), (126, 12), (142, 14), (140, 34), (134, 56), (124, 68)], 2),
        ("cabeca", [(122, 12), (136, 6), (148, 12), (168, 32), (172, 44), (162, 50), (146, 42), (134, 38), (126, 28)], 1),
        ("orelha", [(130, 10), (133, -1), (140, 9)], 2), ("crina", [(100, 50), (106, 26), (120, 6), (131, 3), (128, 14), (118, 30), (112, 52)], 5),
        ("sela", [(66, 49), (92, 48), (94, 66), (80, 72), (64, 66)], 6), ("base", [(30, 124), (142, 124), (146, 134), (26, 134)], 3)]
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); px = o.load(); VERM = [c(x) for x in ("#e08468", "#b8443c", "#8a2f38", "#5c1e30")]; AZUL = [c(x) for x in ("#7fa6a8", "#4f7a86", "#365664", "#263a4a")]
    for nome, pol, base in PARTES:
        t = Image.new("L", im.size, 0); ImageDraw.Draw(t).polygon(pol, fill=255); a = t.load(); xs, ys = [p[0] for p in pol], [p[1] for p in pol]
        for y in range(max(0, min(ys)), min(150, max(ys) + 1)):
            for x in range(min(xs), max(xs) + 1):
                if not a[x, y]:
                    continue
                borda = any(not (0 <= x + i < 190 and 0 <= y + j < 150 and a[x + i, y + j]) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if borda:
                    px[x, y] = LINHA; continue
                u, v = (x - min(xs)) / (max(xs) - min(xs) + 1), (y - min(ys)) / (max(ys) - min(ys) + 1); luz = 1.1 + (v - .35) * 2.3 + (u - .4) * .7 + (n(x * .5, y * 1.6) - .5) * 1.5      # facetas de faca
                veio = g(x * .35 + y * .1, y * 2.2) > .66
                if base < 5:
                    k = max(0, min(4, int(luz + (base - 2) * .7 + veio))); px[x, y] = MAD[k]
                elif base == 5:
                    px[x, y] = VERM[max(0, min(3, int(luz + (math.sin((x + y * .6) * .8) > .5))))] if n(x, y) < .74 else MAD[2]      # tinta que descascou
                else:
                    px[x, y] = AZUL[max(0, min(3, int(luz * .9)))] if n(x + 9, y) < .72 else MAD[1]
    d = ImageDraw.Draw(o)
    for cx in (48, 122):                                                # rodinhas
        for y in range(118, 146):
            for x in range(cx - 14, cx + 15):
                q = math.hypot(x - cx, y - 132)
                if q < 13:
                    px[x, y] = LINHA if q > 11.6 or q < 2 else MAD[max(0, min(4, int(1.2 + (y - 124) / 9 + (abs(x - cx) < 1.5 or abs(y - 132) < 1.5))))]
    d.rectangle((150, 24, 152, 27), fill=LINHA); px[150, 24] = c("#f7ecce"); d.line((160, 42, 168, 41), fill=LINHA); d.point((165, 36), LINHA)      # olho, boca e venta
    for x in range(66, 94, 7):                                          # franja da sela
        d.line((x, 67, x + 1, 73), fill=c("#d8b054"))
    for _ in range(46):                                                 # o nome, raspado com força
        x, y = r.randrange(62, 106), r.randrange(77, 88); k = r.randrange(5, 13); d.line((x, y, min(112, x + k), y - r.randrange(-1, 4)), fill=r.choice((MAD[0], c("#f7dcae"), MAD[1])))
    for x, y, f in ((64, 79, "l"), (74, 78, "v"), (99, 78, "l")):       # o que sobrou das letras
        d.line((x, y, x, y + 8), fill=MAD[4]); d.line((x, y + 8, x + 3, y + 8) if f == "l" else (x, y, x + 3, y + 3), fill=MAD[4])
    return o


def quadro(quadros=8, w=330, h=190):
    """O cavalinho entre as velas, no chão da gruta. A luz respira."""
    CAV = f"{m.base.PROJ if hasattr(m.base, 'PROJ') else '../../Jogo/Assets/_Project'}/Art/Environments/Cave"; n1, n2 = m.base.ruido(41, 16), m.base.ruido(42, 4); L = []; brin = cavalo(); r = random.Random(7)
    PEDRA = [c(x) for x in ("#caa878", "#96785e", "#6a5550", "#463a46", "#2c2636", "#191624")]
    juntas = {}
    for y in range(h):                                                  # lajes tortas
        f = (y + int(3 * math.sin(y * .1))) // 24
        for x in range(w):
            z = x + f * 31 + int(4 * math.sin(f * 2.1)); juntas[x, y] = (y + int(2 * n1(x, f * 9))) % 24 == 0 or (z + int(2 * n1(f * 9, y))) % 58 == 0
    for q in range(quadros):
        im = Image.new("RGBA", (w, h), PEDRA[5]); p = im.load(); vai = .05 * math.sin(q / quadros * 2 * math.pi) + .03 * math.sin(q * 2.3)
        for y in range(h):
            for x in range(w):
                luz = max(math.exp(-(((x - a) / 92) ** 2 + ((y - b) / 62) ** 2)) for a, b in ((52, 104), (286, 110))) + vai
                k = 4.7 - luz * 3.6 + (n2(x, y) - .5) * .9 + (n1(x, y) - .5) * 1.1 + (1.4 if juntas[x, y] else 0); p[x, y] = PEDRA[max(0, min(5, int(k)))]
        for x in range(76, 262):                                        # sombra no chão
            for y in range(158, 176):
                if ((x - 166) / 88) ** 2 + ((y - 167) / 8.5) ** 2 < 1:
                    p[x, y] = PEDRA[5] if ((x - 166) / 76) ** 2 + ((y - 167) / 6) ** 2 < 1 else PEDRA[4]
        im.alpha_composite(brin, (74, 22))
        for x, base, alto, s in ((30, 150, 44, 1), (52, 158, 28, 2), (276, 156, 36, 3), (298, 152, 52, 4), (284, 164, 20, 5)):      # velas derretidas
            d = ImageDraw.Draw(im)
            for y in range(base - alto, base + 1):
                g = 5 + (y > base - 5) * 3 + int(2 * n2(x, y))
                for i in range(-g, g + 1):
                    p[x + i, y] = LINHA if abs(i) == g or y == base else c("#f4e6c0") if i < -1 and y < base - alto + 16 else c("#dcc08c") if i < 2 else c("#a88460")
            t = base - alto; b = int(2 * math.sin(q * 1.6 + s)); d.line((x, t - 3, x, t), fill=LINHA)
            for j in range(12):
                g = max(0, int((1 - abs(j - 4) / 8) * 4)); dx = int(b * (j / 12) ** 2)
                for i in range(-g, g + 1):
                    p[x + i + dx, t - 2 - j] = c("#fff4cc") if abs(i) < g - 1 and j < 7 else c("#ffc24e") if abs(i) < g or j < 5 else c("#ee7a30")
        for x in range(w):
            for y in range(h):
                e = min(x, y, w - 1 - x, h - 1 - y)
                if e < 4:
                    p[x, y] = LINHA if e in (0, 3) else c("#6d5a72")
        L.append(im)
    return L


def exportar(proj):
    desenho(ICONE).save(f"{proj}/Art/Farming/icone_cavalinho.png"); desenho(ICONE).save(f"{proj}/Art/Farming/chao_cavalinho.png")
    for i, q in enumerate(quadro()):
        q.save(f"{proj}/Art/UI/Portraits/quadro_cavalinho_{i}.png")


if __name__ == "__main__":
    q = quadro(1)[0]; s = Image.new("RGB", (660 + 170, 380), (138, 186, 116)); s.paste(q.convert("RGB").resize((660, 380), 0), (0, 0)); i = desenho(ICONE).resize((160, 160), 0); s.paste(i, (665, 20), i); s.save(sys.argv[1])
