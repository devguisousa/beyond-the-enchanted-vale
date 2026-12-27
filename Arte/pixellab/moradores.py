"""Moradores do vilarejo, a partir dos quadros aprovados do herói e da Morgana.

Só as cores e detalhes mudam (barba, avental, cabelo preso, óculos), quadro a quadro.
Traço, altura e passo continuam os do PixelLab. Podem ser trocados por versões próprias
quando houver saldo.
"""
import colorsys
import math
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import heroina as h  # noqa: E402

Q, LINHA = m.Q, h.LINHA


def rampa(v, tons):
    """Escolhe o tom pela luz do pixel original, sem degradê."""
    for lim, k in zip((132, 98, 70, 46), tons):
        if v > lim:
            return k + (255,)
    return tons[-1] + (255,)


def tipo(p, y, topo):
    """Que parte do herói é este pixel: cabelo, casaco, cachecol ou outra."""
    r, g, b, a = p
    if not a or r + g + b < 80:
        return None
    if b > r + 14 and b >= g - 6 and g > r:
        return "casaco"
    if y < topo + 9 and r > g * 1.2 and r - b > 26 and not (r > 235 and g > 185) or y < topo + 15 and r > g * 1.45 and r - b > 40 and not (r > 215 and g > 140):
        return "cabelo"
    if topo + 14 <= y < topo + 33 and r > (138 if y < topo + 20 else 172) and r > g * 1.5 and r - b > 70 or topo + 15 <= y < topo + 29 and r > 104 and r > g * 1.85 and r - b > 56:
        return "cachecol"
    return None


def vestir(q, topo, cores):
    antes, o, faixa = q, q.copy(), []
    px = o.load()
    for y in range(Q):
        for x in range(Q):
            t = tipo(px[x, y], y, topo)
            if t and t in cores:
                if t == "cachecol":
                    faixa.append((x, y))
                px[x, y] = rampa(sum(px[x, y][:3]) / 3 * (1.12 if t == "cabelo" else 1), cores[t])
    h.so_manchas_grandes(antes, o, faixa)
    return o


FERREIRO = {"cabelo": [(118, 98, 88), (88, 70, 66), (62, 48, 50), (44, 33, 40), (30, 22, 32)],
            "casaco": [(176, 92, 74), (142, 68, 60), (106, 50, 50), (72, 36, 42), (46, 24, 34)],
            "cachecol": [(206, 178, 136), (174, 144, 106), (134, 106, 82), (94, 72, 62), (60, 44, 46)]}
COMERCIANTE = {"cabelo": [(92, 72, 84), (66, 50, 66), (48, 36, 52), (36, 26, 42), (26, 18, 32)],
               "casaco": [(134, 172, 112), (98, 138, 88), (68, 104, 72), (46, 74, 60), (30, 48, 46)],
               "cachecol": [(246, 222, 164), (226, 190, 122), (184, 144, 88), (132, 98, 68), (84, 60, 52)]}


def garrick(q, d, i, a):
    """Barba cheia e avental de couro."""
    topo, x0, x1 = h.achar_cabeca(q); o = vestir(q, topo, FERREIRO); meio = (x0 + x1 + 1) // 2; tons = FERREIRO["cabelo"]
    if d < 3:                                                        # barba, acompanhando o rosto
        cx = meio + (0, 3, 5)[d]; larg = (11, 10, 8)[d]
        for j in range(7):
            w = larg - (0, 0, 0, 1, 3, 5, 8)[j]
            for x in range(cx - w // 2, cx - w // 2 + w):
                y = topo + 13 + j
                if j == 0 and abs(x - cx) < 3 or not o.getpixel((min(Q - 1, x), y))[3]:
                    continue
                o.putpixel((x, y), tons[1 if (x + j) % 3 == 0 and j < 4 else 2 if j < 5 else 3] + (255,))
    if d < 2:                                                        # avental: couro sobre a roupa clara e as calças
        for y in range(topo + 21, topo + 38):
            for x in range(meio - 5 + d * 2, meio + 6 + d):
                p = o.getpixel((x, y))
                if p[3] and sum(p[:3]) > 90:
                    e = abs(x - meio - d) / 6; k = (128, 84, 52) if e < .4 else (104, 66, 46) if e < .75 else (78, 48, 40)
                    if y == topo + 28:
                        k = (62, 38, 36)
                    o.putpixel((x, y), k + (255,))
    return o


def cecilia(q, d, i, a):
    """Cabelo escuro preso em um coque, com fita."""
    topo, x0, x1 = h.achar_cabeca(q); o = vestir(q, topo, COMERCIANTE); meio = (x0 + x1 + 1) // 2; tons = COMERCIANTE["cabelo"]
    cx, cy = ((meio, topo - 1), (meio - 4, topo), (x0 + 1, topo + 3), (meio - 3, topo + 2), (meio, topo + 3))[d]
    atras, px = Image.new("RGBA", o.size, (0, 0, 0, 0)), {}
    for y in range(-5, 6):
        for x in range(-5, 6):
            k = x * x + y * y * 1.15
            if k < 24:
                px[(cx + x, cy + y)] = LINHA if k > 15 else (tons[0 if x + y < -3 else 1 if x + y < 1 else 2] + (255,))
    for (x, y), k in px.items():
        if 0 <= x < Q and 0 <= y < Q:
            atras.putpixel((x, y), k)
    s = Image.new("RGBA", o.size, (0, 0, 0, 0))
    if d < 2:
        s.alpha_composite(atras); s.alpha_composite(o)
    else:
        s.alpha_composite(o); s.alpha_composite(atras)
        for x in range(-3, 4):
            s.putpixel((cx + x, cy + 4), (226, 190, 122, 255))
    if d < 2:                                                        # saia comprida no lugar das calças
        for y in range(topo + 32, topo + 43):
            for x in range(meio - 6, meio + 7 + d):
                p = s.getpixel((x, y))
                if p[3] and sum(p[:3]) > 90 and not (p[1] > p[0] and p[1] > p[2]):
                    s.putpixel((x, y), ((150, 92, 78) if (x - meio) % 4 else (112, 64, 62)) + (255,))
    return s


def dalva(q, d, i, a):
    """Cabelo branco, xale cor de areia e vestido azul-petróleo, com os olhos escuros."""
    o = q.copy(); px = o.load(); bb = q.getbbox(); topo = bb[1]
    for y in range(Q):
        for x in range(Q):
            r, g, b, al = px[x, y]
            if not al:
                continue
            hh, ss, vv = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255); v = (r + g + b) / 3
            if .68 < hh < .88 and ss > .24 and vv > .16 and y < topo + 30:
                px[x, y] = ((244, 238, 226) if v > 112 else (214, 206, 200) if v > 86 else (172, 162, 166) if v > 62 else (122, 112, 124) if v > 42 else (78, 70, 86)) + (255,)
            elif .5 < hh < .68 and ss > .35 and y < topo + 18:
                px[x, y] = (66, 52, 56, 255)
            elif g > r and g > b and y < topo + 32:
                px[x, y] = ((214, 180, 136) if v > 78 else (180, 142, 104) if v > 56 else (132, 98, 78) if v > 36 else (84, 60, 56)) + (255,)
            elif ss < .28 and 26 < v < 92 and y > topo + 15:
                px[x, y] = ((78, 122, 126) if v > 66 else (56, 94, 104) if v > 50 else (40, 70, 84) if v > 38 else (28, 48, 62)) + (255,)
    return o


CARPINTEIRO = {"cabelo": [(236, 200, 120), (206, 160, 84), (164, 118, 64), (116, 78, 52), (76, 50, 42)],
               "casaco": [(120, 146, 168), (88, 112, 140), (62, 82, 112), (44, 58, 86), (30, 38, 60)],
               "cachecol": [(196, 104, 74), (160, 76, 62), (120, 54, 52), (84, 38, 44), (54, 26, 36)]}
AGRICULTOR = {"cabelo": [(150, 104, 70), (118, 78, 56), (88, 56, 46), (62, 40, 40), (42, 28, 34)],
              "casaco": [(214, 176, 112), (180, 140, 84), (138, 102, 66), (98, 70, 54), (64, 46, 44)],
              "cachecol": [(142, 172, 104), (108, 140, 80), (76, 106, 66), (52, 76, 56), (34, 50, 44)]}
IDOSO = {"cabelo": [(238, 234, 226), (206, 200, 196), (166, 160, 164), (118, 112, 124), (78, 72, 86)],
         "casaco": [(128, 122, 122), (98, 92, 98), (70, 66, 76), (50, 46, 60), (34, 30, 44)],
         "cachecol": [(126, 72, 72), (100, 54, 60), (74, 40, 50), (54, 28, 42), (36, 20, 32)]}


def barba(o, tons, topo, cx, larg, alt):
    for j in range(alt):
        w = larg - max(0, round((j - alt * .4) * larg / alt))
        for x in range(cx - w // 2, cx - w // 2 + w):
            if (j > 0 or abs(x - cx) > 2) and o.getpixel((min(Q - 1, x), topo + 13 + j))[3]:
                o.putpixel((x, topo + 13 + j), tons[1 if (x + j) % 3 == 0 else 2 if x > cx + 2 else 1 if j < 3 else 2] + (255,))


def thorne(q, d, i, a):
    """Loiro, casaco azul-acinzentado, lápis atrás da orelha e avental claro."""
    topo, x0, x1 = h.achar_cabeca(q); o = vestir(q, topo, CARPINTEIRO); meio = (x0 + x1 + 1) // 2
    if d < 2:
        for y in range(topo + 23, topo + 40):
            for x in range(meio - 5 + d * 2, meio + 6 + d):
                p = o.getpixel((x, y))
                if p[3] and sum(p[:3]) > 90:
                    k = (206, 184, 144) if abs(x - meio - d) < 3 else (172, 146, 110)
                    o.putpixel((x, y), ((120, 92, 72) if y == topo + 30 else k) + (255,))
    if d in (1, 2):
        for k in range(4):
            o.putpixel((x0 + 5 + k, topo + 9 - k // 2), ((214, 92, 58) if k else (60, 40, 40)) + (255,))
    return o


def bento(q, d, i, a):
    """Chapéu de palha de aba larga e bigode."""
    topo, x0, x1 = h.achar_cabeca(q); o = vestir(q, topo, AGRICULTOR); meio = (x0 + x1 + 1) // 2; P = [(236, 204, 128), (208, 168, 88), (164, 122, 62), (112, 78, 48)]
    aba = 13 if d in (0, 4) else 12; cy = topo + 6
    for y in range(-9, 4):
        for x in range(-aba - 1, aba + 2):
            copa = (x / 8.4) ** 2 + ((y + 1) / 8.2) ** 2 if y < 0 else 9; ab = (x / (aba + .5)) ** 2 + ((y - .5) / 3) ** 2; e = min(copa, ab)
            if e < 1.12:
                k = LINHA[:3] if e > .93 else (74, 104, 74) if y in (-3, -2) and copa < .93 else P[0 if x < -3 and y < -3 else 3 if y > 1 else 2 if x > 4 else 1]
                if (x + y * 2) % 5 == 0 and k in P[:3]:
                    k = P[min(3, P.index(k) + 1)]
                o.putpixel((meio + x, cy + y), k + (255,))
    if d < 3:
        cx = meio + (0, 3, 6)[d]
        for x in range(-3, 4 if d < 2 else 2):
            o.putpixel((cx + x, topo + 14 + (abs(x) == 3)), AGRICULTOR["cabelo"][2] + (255,))
    return o


def ambrose(q, d, i, a):
    """Cabelo e barba brancos, casaco cinza."""
    topo, x0, x1 = h.achar_cabeca(q); o = vestir(q, topo, IDOSO); meio = (x0 + x1 + 1) // 2
    if d < 3:
        barba(o, IDOSO["cabelo"], topo, meio + (0, 3, 5)[d], (11, 10, 8)[d], 12)
    return o


LOIRO = [(226, 206, 160), (192, 166, 120), (150, 124, 92), (106, 84, 70), (70, 54, 54)]
MARINHO = [(112, 128, 168), (82, 96, 138), (58, 68, 106), (42, 48, 80), (28, 32, 56)]
ROSA = [(204, 112, 120), (170, 80, 96), (128, 56, 78), (90, 40, 62), (58, 28, 48)]


def eleanor(q, d, i, a):
    """Cabelo comprido castanho-claro, casaco azul-marinho, cachecol rosa-escuro."""
    topo, x0, x1 = h.achar_cabeca(q); o = q.copy(); px = o.load(); fios = {k: LOIRO[n] for n, k in enumerate(h.FIO)}
    for y in range(Q):
        for x in range(Q):
            r, g, b, al = px[x, y]
            if not al or r + g + b < 60:
                continue
            v = (r + g + b) / 3
            if (r, g, b) in fios:
                px[x, y] = fios[(r, g, b)] + (255,)
            elif y < topo + 9 and r > g * 1.2 and r - b > 26 and not (r > 235 and g > 185) or y < topo + 15 and r > g * 1.45 and r - b > 40 and not (r > 215 and g > 140):
                px[x, y] = rampa(v * 1.05, LOIRO)
            elif g > r * 1.25 and b > r * 1.2:
                px[x, y] = rampa(v * 1.1, ROSA)
            elif y > topo + 14 and r > g * 1.35 and b > g * 1.05:
                px[x, y] = rampa(v * 1.15, MARINHO)
    return o


QUEM = {"garrick": ("heroi", garrick), "cecilia": ("heroi", cecilia), "dalva": ("morgana", dalva), "thorne": ("heroi", thorne), "bento": ("heroi", bento), "ambrose": ("heroi", ambrose), "eleanor": ("heroina", eleanor)}


def folha(nome):
    """Parado e andando, nas cinco direções desenhadas."""
    fonte, f = QUEM[nome]
    im = Image.open(f"{m.SAIDA}/{fonte}.png").convert("RGBA"); o = Image.new("RGBA", (Q * 8, Q * 10), (0, 0, 0, 0))
    for l in range(10):
        for i in range(8):
            c = (i * Q, l * Q, i * Q + Q, l * Q + Q); o.paste(f(im.crop(c), l % 5, i, l // 5), c[:2])
    return o


if __name__ == "__main__":
    for n in QUEM:
        folha(n).save(f"{m.SAIDA}/{n}.png")
