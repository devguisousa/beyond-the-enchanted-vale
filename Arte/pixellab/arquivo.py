"""Papéis e peças do capítulo 5: a folha arrancada do caderno e a chave de pedra que o Ambrose quebrou em três."""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import retratos as ret  # noqa: E402

ARTE = f"{ret.PROJ}/Art"
LINHA = ret.LINHA
PAPEL, VELHO, PAUTA, CORTE = (236, 220, 182, 255), (218, 196, 152, 255), (196, 170, 126, 255), (252, 247, 232, 255)
TINTA = ((70, 52, 84, 255), (112, 54, 48, 255), (52, 62, 78, 255))      # as mesmas três penas do caderno
PEDRA = [m.base.c(x) for x in ("#dfe4d6", "#b9c2b8", "#8d9a98", "#64727a", "#43505e", "#2a3342")]


def rabisco(im, r, x, y, fim, c, alto=2, passo=2):
    """Uma linha escrita à mão: palavras, altos e espaços. Não se lê."""
    while x < fim - 4:
        for _ in range(r.randrange(2, 7)):
            a = r.choice((1, 1, 2, alto)); [im.putpixel((x, y - k), c) for k in range(a + 1) if x < fim]
            if r.random() < .5 and x + 1 < fim:
                im.putpixel((x + 1, y - a), c)
            x += passo
            if x >= fim:
                return
        x += r.randrange(3, 6)


def fendas(a, d):
    """De qual dos três pedaços é um ponto do disco. As quebras são tortas, como em pedra de verdade."""
    a = (a + 3.4 / (d + 6) * math.sin(d * .27) + .9 / (d + 6) * math.sin(d * .8 + 1)) % math.tau
    return 0 if a < 1.75 else 1 if a < 4.15 else 2


def folha():
    """Uma folha só, solta: rasgada à esquerda, amarela, com três letras e o desenho da pedra redonda em três pedaços."""
    w, h = 330, 190; im = Image.new("RGBA", (w, h)); r = random.Random(57); n = m.base.ruido(12, 14); x0, x1, y0, y1 = 84, 250, 5, 184
    rasgo = {}; t = 0.0
    for y in range(y0, y1):
        t = max(-4, min(5, t + r.uniform(-1.3, 1.3))); rasgo[y] = x0 + round(t + 2 * math.sin(y / 11))
    for y in range(y0, y1):
        for x in range(rasgo[y], x1):
            e = min(y - y0, x1 - 1 - x, y1 - 1 - y); d = x - rasgo[y]
            if e + (x1 - 1 - x) < 2 and e < 1:
                continue
            im.putpixel((x, y), LINHA if e == 0 or d == 0 else CORTE if d < 4 else VELHO if n(x, y) > .60 or e < 4 else PAPEL)
    for y in range(26, y1 - 10, 12):                                    # pauta
        for x in range(rasgo[y] + 8, x1 - 8):
            if r.random() < .92:
                im.putpixel((x, y + 2), PAUTA)
    for k, mao in ((0, 2), (1, 0), (2, 1), (10, 1), (11, 0), (12, 2)):
        rabisco(im, r, 104 + r.randrange(0, 6), 26 + k * 12, x1 - r.randrange(14, 54), TINTA[mao], 3 if mao == 1 else 2, 3 if mao == 2 else 2)
    cx, cy, R = 168, 97, 33                                             # a pedra, desenhada a pena, com os pedaços afastados
    for x in range(cx - 44, cx + 45):
        for y in range(cy - 42, cy + 43):
            for q, meio in enumerate((.88, 2.95, 5.2)):
                X, Y = x - cx - 5 * math.cos(meio), y - cy - 4 * math.sin(meio); d = math.hypot(X, Y)
                if d >= R + 1 or fendas(math.atan2(Y, X), d) != q:
                    continue
                viz = [(X + a, Y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; borda = any(math.hypot(*v) >= R + 1 or fendas(math.atan2(v[1], v[0]), math.hypot(*v)) != q for v in viz)
                anel = any(abs(d - g) < .55 for g in (12, 22)) and r.random() < .82; sombra = X + Y > R * .55 and (x + y) % 3 == 0
                if borda or anel or sombra:
                    im.putpixel((x, y), TINTA[1] if borda else (150, 104, 82, 255) if anel else (188, 150, 110, 255))
    for i in range(12):                                                 # canto dobrado
        for j in range(12 - i):
            im.putpixel((x1 - 1 - i, y1 - 1 - j), (0, 0, 0, 0))
        im.putpixel((x1 - 1 - i, y1 - 12 + i), LINHA); im.putpixel((x1 - 2 - i, y1 - 12 + i), VELHO) if i < 11 else None
    return im


def icone_pedaco():
    """Um terço do disco, com os dois sulcos. 16x16."""
    im = Image.new("RGBA", (16, 16)); C = (14.2, 14.2); dentro = {}
    for x in range(16):
        for y in range(16):
            X, Y = x - C[0], y - C[1]; d = math.hypot(X, Y); a = math.degrees(math.atan2(-Y, -X))
            if 1.2 < d < 13.1 and 1 + 5 * math.sin(d * .5) < a < 86 + 6 * math.sin(d * .45):
                dentro[x, y] = d
    for (x, y), d in dentro.items():
        borda = any((x + i, y + j) not in dentro for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        im.putpixel((x, y), LINHA if borda else PEDRA[4] if abs(d - 4.6) < .5 or abs(d - 8.6) < .5 else PEDRA[1] if x + y < 13 else PEDRA[2] if x + y < 19 else PEDRA[3])
    return im


def exportar():
    folha().save(f"{ARTE}/UI/Portraits/quadro_folha_0.png"); icone_pedaco().save(f"{ARTE}/Farming/icone_pedaco_chave.png")


if __name__ == "__main__":
    exportar(); W = Image.new("RGB", (990, 700), (28, 22, 38)); a = folha().resize((990, 570), 0); W.paste(a, (0, 0), a); b = icone_pedaco().resize((128, 128), 0); W.paste(b, (20, 566), b); b = icone_pedaco(); W.paste(b, (180, 600), b); W.save(sys.argv[1])
