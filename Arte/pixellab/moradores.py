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


QUEM = {"garrick": ("heroi", garrick), "cecilia": ("heroi", cecilia), "dalva": ("morgana", dalva)}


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
