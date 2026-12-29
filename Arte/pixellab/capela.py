"""A Capela Afundada por dentro (Mata Calada): nave, sacristia, torre, cripta alagada e a sala que ninguém devia achar.

Pedra, juntas e colunas vêm de caverna.py, com as cores da fachada que já existe em ruinas.py. Medidas em pixels do mapa.
"""
import json
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import caverna as cv  # noqa: E402
import montar as m  # noqa: E402
import objetos_vila as ov  # noqa: E402

b, c = m.base, m.base.c
LINHA, VAZIO, CEL = c("#0b0e14"), c("#06080c"), 16
PAREDE = [c(x) for x in ("#a3ab98", "#7f8a7e", "#5e6b66", "#445154", "#2f3a41", "#1e262d")]
PISO = [c(x) for x in ("#8f9484", "#70776d", "#565f5b", "#414a4b", "#30383c", "#22292f")]
TAPETE = [c(x) for x in ("#94484a", "#743842", "#562b38", "#3c212d")]
MUSGO = [c(x) for x in ("#7f9a5c", "#58764e", "#3b5745", "#2a4039")]
AGUA = [c(x) for x in ("#86b8a8", "#4f8a86", "#346468", "#234650", "#172f3a")]
OURO = [c(x) for x in ("#f2cf7a", "#c4923f", "#84592e", "#4c3527")]
CORES = {"trigo": [c(x) for x in ("#fff0b0", "#f0bc4c", "#b87830", "#6e4228")], "agua": [c(x) for x in ("#c8f0f4", "#5fb0d4", "#3470a4", "#22426c")], "fogo": [c(x) for x in ("#ffc8a4", "#e2664c", "#a2343e", "#5c2034")]}
TAU = 2 * math.pi

TAM = (2352, 1376)                                                   # a cripta fica longe: da torre, a câmera não pode mostrá-la
SALAS = {"nave": (352, 800, 928, 1280, 98), "sacristia": (352, 548, 576, 690, 66), "torre": (736, 516, 928, 690, 72), "cripta": (1360, 520, 2000, 976, 74), "sala": (2080, 580, 2256, 740, 60)}
PASSAGENS = [(448, 680, 496, 810), (816, 680, 864, 810), (1992, 628, 2088, 672)]
FOSSO = (1482, 610, 1896, 860)                                         # a parte funda da cripta
ILHA = (1664, 700, 1740, 764)
ENTRADA, DESCIDA, CHEGADA = (640, 1262), (640, 826), (1412, 936)


def tela(w, h):
    """Tela vazia em que desenhar fora da borda não dá erro."""
    t = Image.new("RGBA", (w, h), (0, 0, 0, 0)); poe = t.putpixel
    t.putpixel = lambda p, k: poe((int(p[0]), int(p[1])), k) if 0 <= p[0] < w and 0 <= p[1] < h else None
    return t


def no_fosso(x, y, folga=0.0):
    x0, y0, x1, y1 = FOSSO; u = max((x0 - x), (x - x1), (y0 - y), (y - y1)); quina = min(x - x0, x1 - x) + min(y - y0, y1 - y) - 26
    ix0, iy0, ix1, iy1 = ILHA; fora_ilha = max(ix0 - x, x - ix1, iy0 - y, y - iy1)
    return max(u, -quina, -fora_ilha) + folga


def fundo():
    L, A = TAM; n1, n2, n3 = b.ruido(301, 26), b.ruido(302, 9), b.ruido(303, 3); im = Image.new("RGBA", (L, A), VAZIO); px = im.load(); dentro = bytearray(L * A)
    for x0, y0, x1, y1, _ in SALAS.values():
        for y in range(y0, y1):
            for x in range(x0, x1):
                dentro[y * L + x] = 1
    for x0, y0, x1, y1 in PASSAGENS:
        for y in range(y0, y1):
            for x in range(x0, x1):
                dentro[y * L + x] = 1
    parede_, chao_ = cv.fiadas(377), cv.fiadas(309); bloco = lambda x, y: parede_(x % 1400, y); laje = lambda x, y: chao_(x % 1400, y); face = {}   # o padrão de caverna.py vai até 1.500 pixels
    for nome, (x0, y0, x1, y1, h) in SALAS.items():
        for x in range(x0, x1):
            face[x, y0] = h
    face.update({(x, 628): 52 for x in range(2000, 2080)})
    # paredes do fundo: rodapé, fiadas e uma moldura no alto
    for (x, y0), h in face.items():
        if dentro[(y0 - 1) * L + x]:
            continue
        alto = y0 - h + int(3 * (n2(x, y0) - .5))
        for y in range(alto, y0):
            if dentro[y * L + x]:
                continue
            f = (y - alto) / h; t, junta, q = bloco(x, y); k = 2.0 + (t - .5) * 1.2 + f * .9 - q * 1.2 + (n3(x, y) - .5) * .8
            if y - alto < 7:
                k = 1.0 + (y - alto) * .34 + (n3(x, y) - .5) * .5; junta = 9
            elif y - alto < 9 or y0 - y in (9, 8):
                k, junta = 5, 9
            elif y0 - y < 8:
                k, junta = 1.9 + (8 - (y0 - y)) * .22 + (n3(x, y) - .5) * .6, 9 if (x + int(9 * n1(x, 5))) % 41 else .5
            px[x, y] = PAREDE[5] if junta < .9 else PAREDE[max(0, min(5, int(k)))]
        if n1(x * 1.5, y0 + 9) > .52:                                   # musgo que desce da beirada
            for y in range(alto, alto + int(8 + 40 * n2(x * 2, 5) ** 2)):
                if y < y0 and not dentro[y * L + x]:
                    px[x, y] = MUSGO[1 if y < alto + 4 else 2 if n3(x, y) > .4 else 3]
        px[x, alto - 1] = LINHA
    # colunas embutidas, para a parede ter ritmo
    for xs, y0, h in ((range(376, 929, 88), 800, 98), (range(1384, 2001, 100), 520, 74)):
        for x in xs:
            for i in range(-7, 8):
                for y in range(y0 - h + 1, y0 + 3):
                    if 352 <= x + i < L and not (dentro[(y0 - 20) * L + x + i]):
                        k = 1.1 + (i + 7) / 14 * 2.4 + (n3(x + i, y) - .5) * .7 + (1.2 if y > y0 - 1 else 0); px[x + i, y] = LINHA if abs(i) == 7 else PAREDE[max(0, min(5, int(k)))]
    for y in range(A):
        for x in range(L):
            if not dentro[y * L + x]:
                continue
            acima = next((k for k in range(1, 14) if not dentro[(y - k) * L + x]), 14); lado = min(next((k for k in range(1, 9) if not dentro[y * L + x - k]), 9), next((k for k in range(1, 9) if not dentro[y * L + x + k]), 9))
            sombra = (1.5 if acima < 6 else .7 if acima < 14 else 0) + (.7 if lado < 4 else 0); t, junta, q = laje(x, y); racha = abs(n1(x * 1.6 + 200, y * 1.6) - .5) < .008
            k = 1.9 + (t - .5) * 1.1 + (n1(x, y) - .5) * 1.7 + (n3(x, y) - .5) * .7 - q * .9 + sombra; cor = PISO[5] if junta < .9 and n2(x + 9, y) > .22 or racha else PISO[max(0, min(5, int(k)))]
            verde = n1(x + 60, y + 90) + (.10 if lado < 9 or acima < 14 else 0)
            if verde > .66 and n3(x, y) > .34:
                cor = MUSGO[2 if n3(x + 5, y) > .5 else 3]
            if 604 <= x < 676 and 850 < y < 1276 and 352 <= x < 928 and n2(x * 1.4, y) > .26:      # passadeira apodrecida
                borda = min(x - 604, 675 - x); k = (0 if borda in (3, 4) else 1.5) + (n1(x, y * .7) - .5) * 1.6 + (n3(x, y) - .5) + sombra * .5; cor = OURO[2] if borda in (3, 4) and n3(x, y) > .3 else TAPETE[max(0, min(3, int(k)))]
            d = no_fosso(x, y) if 1360 <= x < 2000 and 520 <= y < 976 else 9
            if d < 0:                                                   # degraus do fosso, cada um mais escuro
                deg = min(3, int(-d // 9)); k = 2.6 + deg * .75 + (n3(x, y) - .5) * .8 + (t - .5); cor = PISO[5] if (-d) % 9 < 1.2 else PISO[max(0, min(5, int(k)))]
            px[x, y] = cor
    r = random.Random(12)
    for _ in range(900):                                                # entulho e folhas
        x, y = r.randrange(360, L - 20), r.randrange(530, 1270)
        if dentro[y * L + x] and dentro[y * L + x + 8] and dentro[(y - 4) * L + x]:
            w = r.randrange(2, 6)
            for i in range(w):
                px[x + i, y] = PAREDE[1 if i < w / 2 else 2]; px[x + i, y + 1] = PISO[5]
                if w > 3 and 0 < i < w - 1:
                    px[x + i, y - 1] = PAREDE[0]
    for y in range(1, A - 1):                                           # a beirada de baixo e dos lados
        for x in range(1, L - 1):
            if not dentro[y * L + x] and px[x, y] == VAZIO and (dentro[(y - 1) * L + x] or dentro[y * L + x - 1] or dentro[y * L + x + 1]):
                px[x, y] = PAREDE[3]
                for k in range(1, 5):
                    if y + k < A and px[x, y + k] == VAZIO:
                        px[x, y + k] = PAREDE[4 if k < 3 else 5]
    return im, dentro


def agua(q, alta=True):
    """A água da cripta, em quatro quadros. Alta, cobre o fosso e transborda; baixa, só empoça no fundo."""
    x0, y0, x1, y1 = FOSSO; mg = 34; w, h = x1 - x0 + mg * 2, y1 - y0 + mg * 2; o = tela(w, h); px = o.load(); n, n2 = b.ruido(331, 11), b.ruido(332, 4)
    for y in range(h):
        for x in range(w):
            X, Y = x + x0 - mg, y + y0 - mg; d = no_fosso(X, Y) + (n(X, Y) - .5) * 16 + (-16 if alta else 30)
            if d > 0:
                continue
            if alta and ILHA[0] + 8 < X < ILHA[2] - 8 and ILHA[1] + 8 < Y < ILHA[3] - 8:
                continue
            onda = math.sin(X * .05 + Y * .16 + 2.4 * n(X, Y * 2) * 3 + q / 4 * TAU); k = 2.2 + min(1.4, -d / 26) - onda * .45 + (n2(X * .5, Y * 1.7) - .5) * .7
            cor = AGUA[0 if d > -1.6 else max(1, min(4, int(k)))]
            if onda > .93 and n2(X * .3 + q, Y * 2) > .56:
                cor = AGUA[0]
            px[x, y] = cor[:3] + (228 if d < -8 else 190,)
    return o


# ------------------------------------------------------------------ peças
def pedra(t, x0, y0, x1, y1, sem, tons=PAREDE, claro=0.0):
    n = b.ruido(sem, 4)
    for y in range(y0, y1):
        for x in range(x0, x1):
            k = 1.4 + (x - x0) / max(1, x1 - x0) * 1.3 + (y - y0) / max(1, y1 - y0) * .9 + (n(x, y) - .5) * 1.3 - claro; t.putpixel((x, y), tons[max(0, min(len(tons) - 1, int(k)))])


def vitral(cor, aberto):
    """Janela em arco com chumbo. Fechada, tábuas pregadas; aberta, o vidro aceso. 44x78."""
    t = tela(44, 78); T = CORES[cor]; n = b.ruido({"trigo": 5, "agua": 6, "fogo": 7}[cor], 5); arco = lambda x: 20 - math.sqrt(max(0, 17 ** 2 - (x - 21.5) ** 2))
    for y in range(78):
        for x in range(44):
            topo = arco(x) if 4 <= x <= 39 else 99
            if 4 <= x <= 39 and y >= topo - 0 and y < 74:
                e = min(x - 4, 39 - x, y - topo, 73 - y); t.putpixel((x, y), PAREDE[1 if x < 22 else 2] if e < 4 else LINHA if e < 5 else (T[3] if not aberto else T[1]))
    dentro_ = lambda x, y: 9 <= x <= 34 and arco(x) + 5 <= y <= 68
    for y in range(78):
        for x in range(44):
            if not dentro_(x, y):
                continue
            r = math.hypot(x - 21.5, (y - 28)); a = math.atan2(y - 28, x - 21.5); fig = {"trigo": abs((x - 21.5) + 3 * math.sin(y * .4)) < 3.4 and y > 24 or r < 9 and int(a * 5) % 2 == 0, "agua": math.sin(x * .5 + math.sin(y * .22) * 3) > .35, "fogo": abs(x - 21.5) < (y - 14) * .24 * (1 + .4 * math.sin(y * .5)) and y > 18}[cor]
            chumbo = x in (15, 28) or y in (34, 51) or abs(r - 11) < .7
            k = (0 if fig else 1.4) + (n(x, y) - .5) * 1.2 + (0 if aberto else 2.0); t.putpixel((x, y), LINHA if chumbo else T[max(0, min(3, int(k)))])
    if not aberto:                                                      # tábuas
        for y, dy in ((26, 2), (40, -2), (55, 1)):
            ov.pau(t, 5, y, 38, y + dy, 8, ov.PAU, 600 + y, .6)
        for x, y in ((9, 27), (34, 29), (9, 41), (34, 39), (9, 56), (34, 57)):
            b.ponto(t, x, y, PAREDE[0])
    return b.contornar(t, LINHA)


def mancha(cor):
    """A luz do vitral no chão, em pedaços, sobre a laje. 92x70, meio transparente."""
    t = tela(92, 70); T = CORES[cor]; n = b.ruido(17, 6)
    for y in range(70):
        for x in range(92):
            X = x - y * .30 - 8; u, v = (X - 32) / 26, (y - 34) / 32
            if u * u + v * v < 1 + (n(x, y) - .5) * .3 and int(X) % 14 not in (0, 1) and y % 23 not in (0, 1):
                t.putpixel((x, y), T[0 if n(x + 9, y) > .55 else 1][:3] + (118 if u * u + v * v < .6 else 78,))
    return t


def banco(sem=1, quebrado=False):
    """Banco comprido, virado para a porta: vê-se o assento e o encosto atrás. 78x40."""
    t = tela(78, 40)
    ov.pau(t, 3, 11, 74, 11, 9, ov.PAU, 610 + sem, .8); ov.pau(t, 3, 18, 74, 18, 5, ov.PAU, 620 + sem, .4)
    ov.pau(t, 2, 26, 75, 26, 8, ov.CLARO, 630 + sem, .8)
    for x in (6, 38, 71):
        ov.pau(t, x, 8, x, 36, 5, ov.PAU, 640 + sem + x)
    if quebrado:
        for y in range(40):
            for x in range(46 + (y * 7 % 5), 78):
                if y < 24 + (x - 46) * .3:
                    t.putpixel((x, y), (0, 0, 0, 0))
    return b.contornar(t, LINHA)


def altar(aberto=False):
    """Mesa de pedra com toalha podre e três marcas de cor. 104x56."""
    t = tela(104, 56); pedra(t, 8, 22, 96, 52, 41); pedra(t, 3, 14, 101, 24, 42, claro=.7)
    for x in range(20, 84):
        for y in range(13, 34 + int(6 * math.sin(x * .3) + 3 * math.sin(x * .9))):
            t.putpixel((x, y), [c("#cfc6ac"), c("#a59c86"), c("#756e64")][min(2, int((x % 9) / 4 + (y > 24)))])
    for i, k in enumerate(("trigo", "agua", "fogo")):
        x = 34 + i * 18
        for j in range(-3, 4):
            for q in range(-3, 4):
                if abs(j) + abs(q) < 4:
                    t.putpixel((x + j, 21 + q), CORES[k][1 if j + q < 0 else 2])
    for x, h in ((10, 9), (15, 6), (90, 8)):
        b.ret(t, x, 14 - h, 3, h, c("#d8cba4")); b.ret(t, x + 2, 14 - h, 1, h, c("#8c7c5c"))
    return b.contornar(t, LINHA)


def pia():
    """Pia de batismo, com água parada. 44x50."""
    t = tela(44, 50); pedra(t, 16, 22, 28, 44, 51); pedra(t, 10, 42, 34, 48, 52)
    for y in range(6, 25):
        for x in range(3, 41):
            u, v = (x - 21.5) / 19, (y - 13) / (7 if y < 13 else 11)
            if u * u + v * v < 1:
                w = ((x - 21.5) / 15) ** 2 + ((y - 12) / 4.6) ** 2; t.putpixel((x, y), AGUA[2 if y < 11 else 1 if x % 7 else 0] if w < 1 else LINHA if w < 1.2 else PAREDE[max(0, min(5, int(1.4 + u * 1.2 + (y - 10) / 12)))])
    return b.contornar(t, LINHA)


def livro():
    """O livro de batismos, aberto na estante de leitura. 38x52."""
    t = tela(38, 52); ov.pau(t, 19, 24, 19, 46, 6, ov.PAU, 661); ov.pau(t, 9, 47, 29, 47, 5, ov.PAU, 662); ov.pau(t, 4, 23, 34, 23, 6, ov.PAU, 663)
    for y in range(9, 22):
        for x in range(4, 34):
            t.putpixel((x, y), LINHA if x == 19 else c("#e6d8b2") if x < 19 and y > 9 else c("#cdbb92"))
    for y in range(11, 21, 2):
        for x in range(7, 32):
            if x not in (17, 18, 19, 20, 21) and (x * 7 + y * 3) % 5:
                t.putpixel((x, y), c("#7a6248") if y not in (13, 17) else c("#f4ecd2"))   # os nomes raspados ficam mais claros
    return b.contornar(t, LINHA)


def armario():
    """Armário de paramentos, uma porta aberta. 62x84."""
    t = tela(62, 84); ov.pau(t, 31, 8, 31, 80, 54, ov.PAU, 671)
    for x0, esc in ((7, False), (33, True)):
        for y in range(14, 76):
            for x in range(x0, x0 + 22):
                t.putpixel((x, y), c("#120e14") if esc else ov.PAU[1 if (x - x0) % 7 else 3])
        for i in range(22):
            for y in (14, 75):
                t.putpixel((x0 + i, y), LINHA)
    for x, k in ((37, "#6a4a5e"), (43, "#8a8272"), (49, "#4a5a56")):       # roupas penduradas
        for y in range(20, 60 + x % 5):
            for i in range(5):
                t.putpixel((x + i, y), tuple(int(v * (1 - i * .1)) for v in c(k)[:3]) + (255,))
    b.ret(t, 26, 44, 2, 5, OURO[1]); return b.contornar(t, LINHA)


def sino():
    """O sino caído da torre, rachado, do tamanho de uma pessoa. 70x72."""
    t = tela(70, 72); n = b.ruido(61, 5); B = [c(x) for x in ("#d8c07c", "#a08848", "#6c6440", "#4a4e40", "#2f3634", "#1e2428")]
    for y in range(8, 66):
        f = (y - 8) / 58; la = 13 + 15 * f ** 2.2 + 5 * min(1, f * 4) + (3 if y > 60 else 0)
        for x in range(int(35 - la), int(36 + la)):
            u = (x - 35) / la; k = 1.5 + u * 1.8 + (n(x, y) - .5) * 1.4 + (1.2 if y in (18, 19, 54, 55) else 0) - (1.0 if abs(u + .45) < .10 else 0); t.putpixel((x, y), B[max(0, min(5, int(k)))] if n(x * .8 + 40, y) < .70 else MUSGO[1 if u < 0 else 2])
    x = 44
    for y in range(66, 34, -1):
        x += (y % 3 == 0) * (1 if n(3, y) > .5 else -1); b.ret(t, x, y, 2, 1, LINHA)
    b.ret(t, 31, 3, 8, 6, B[2]); b.ret(t, 33, 5, 4, 3, (0, 0, 0, 0)); return b.contornar(t, LINHA)


def roda(girada=False):
    """A roda da comporta, em um pilar baixo. 42x52."""
    t = tela(42, 52); pedra(t, 12, 28, 30, 50, 71); F = [c(x) for x in ("#c48a5c", "#8c5a44", "#5a3c38")]; g = .4 if girada else 0
    for k in range(120):
        a = k / 120 * TAU
        for r in (15, 16, 17):
            b.ponto(t, 21 + r * math.cos(a), 19 + r * .92 * math.sin(a), F[0 if a > math.pi and r == 17 else 1 if r > 15 else 2])
    for k in range(6):
        a = g + k / 6 * TAU
        for r in range(0, 21):
            b.ponto(t, 21 + r * math.cos(a), 19 + r * .92 * math.sin(a), F[1]); b.ponto(t, 22 + r * math.cos(a), 19 + r * .92 * math.sin(a), F[2])
    b.ret(t, 19, 17, 5, 5, F[0]); return b.contornar(t, LINHA)


def braseiro(q):
    """Taça de ferro com fogo baixo, em quatro quadros. 40x58."""
    t = tela(40, 58); F = [c(x) for x in ("#7c7a7c", "#545460", "#363848", "#22242f")]
    for y in range(28, 56):
        la = 15 - (y - 28) * 1.1 if y < 38 else 3 if y < 50 else 9
        for x in range(int(20 - la), int(21 + la)):
            t.putpixel((x, y), F[max(0, min(3, int(1 + (x - 20) / la * 1.4 + (y > 44) * .4)))])
    t = b.contornar(t, LINHA); r = random.Random(q); n = b.ruido(80 + q, 3)
    for x in range(8, 33):
        h = (12 + 12 * math.sin((x - 8) / 24 * math.pi)) * (.6 + .7 * n(x, q * 3))
        for k in range(int(h)):
            y = 28 - k; f = k / h; t.putpixel((x, y), c("#fff0b0") if f < .28 and 12 < x < 28 else c("#ffb648") if f < .6 else c("#e2682c") if f < .86 else c("#8c2f2c"))
    return t


def porta(aberta=False):
    """Porta de tábuas com ferragem, na boca de uma passagem de 48 pixels. 52x82."""
    t = tela(52, 82)
    if aberta:
        for y in range(12, 80):
            for x in range(1, 10):
                t.putpixel((x, y), ov.PAU[2 if x < 5 else 3])
        return b.contornar(t, LINHA)
    arco = lambda x: 24 - math.sqrt(max(0, 24 ** 2 - (x - 25.5) ** 2)) * .8
    for x in range(2, 50):
        for y in range(int(arco(x)) + 2, 80):
            k = 1.2 + (x % 12) / 7 + (b.ruido(90, 5)(x, y * .3) - .5) * 1.6 + (1.5 if x % 12 == 0 else 0); t.putpixel((x, y), ov.PAU[max(0, min(len(ov.PAU) - 1, int(k)))])
    for y in (28, 60):
        b.ret(t, 3, y, 46, 4, PAREDE[3]); b.ret(t, 3, y, 46, 1, PAREDE[1])
    b.ret(t, 38, 43, 7, 9, OURO[2]); b.ret(t, 38, 43, 7, 1, OURO[0]); b.ret(t, 41, 46, 1, 4, LINHA); return b.contornar(t, LINHA)


def nichos():
    """Dezenove velas em prateleiras de pedra. Só a última está acesa. 118x86."""
    t = tela(118, 86); pedra(t, 2, 4, 116, 82, 95)
    for l in range(3):
        y = 12 + l * 24
        for x in range(8, 110):
            for j in range(18):
                t.putpixel((x, y + j), c("#0e1116") if j < 15 else PAREDE[0 if j == 15 else 2])
    k = 0
    for l, qt in enumerate((7, 6, 6)):
        for i in range(qt):
            k += 1; x, y = 14 + i * (14 if qt == 7 else 16) + (4 if qt == 6 else 0), 12 + l * 24 + 15; h = 4 + (k * 5) % 6; b.ret(t, x, y - h, 3, h, c("#c9bb94")); b.ret(t, x + 2, y - h, 1, h, c("#7e7056"))
            if k == 19:
                b.ret(t, x + 1, y - h - 4, 1, 4, c("#ffb648")); b.ponto(t, x + 1, y - h - 1, c("#fff2c0"))
    return b.contornar(t, LINHA)


def escada():
    return cv.escada()


def chave():
    t = tela(16, 16)
    for x, y, k in [(4 + i, 11 - i, 1) for i in range(1, 8)] + [(4, 12, 1), (3, 11, 1), (3, 13, 2), (2, 12, 0), (5, 13, 2), (4, 14, 2), (12, 5, 1), (13, 6, 2), (10, 7, 1), (11, 8, 2)]:
        t.putpixel((x, y), OURO[k])
    return b.contornar(t, LINHA)


def fresta():
    """Buraco na parede da torre, do tamanho de quem passa agachado. 40x46."""
    t = tela(40, 46); n = b.ruido(66, 5)
    for y in range(2, 44):
        for x in range(2, 38):
            u = math.hypot((x - 20) / 15, (y - 26) / 19) + (n(x, y) - .5) * .5
            if u < 1:
                t.putpixel((x, y), c("#07090d") if u < .80 else PAREDE[4 if n(x + 9, y) > .5 else 3])
    r = random.Random(3)
    for x, y, w in ((5, 41, 8), (14, 43, 6), (27, 42, 9), (22, 44, 5)):
        for i in range(w):
            for j in range(-3, 2):
                if abs(i - w / 2) / (w / 2) + abs(j) / 4 < 1.1:
                    t.putpixel((x + i, y + j), PAREDE[1 if j < -1 else 2 if i < w * .6 else 3])
    return b.contornar(t, LINHA)


def agua_corredor(q):
    """A água que fecha a passagem para a sala escondida. 96x52."""
    o = tela(96, 52); n, n2 = b.ruido(341, 11), b.ruido(342, 4)
    for y in range(52):
        for x in range(96):
            onda = math.sin(x * .07 + y * .18 + 6 * n(x, y * 2) + q / 4 * TAU); d = min(x, 95 - x) + (n(x, y) - .5) * 14
            if d > 3 and 4 <= y < 48:
                o.putpixel((x, y), AGUA[0 if d < 5 or onda > .94 else max(1, min(4, int(2.4 - onda * .5 + (n2(x * .5, y * 1.7) - .5))))][:3] + (226,))
    return o


PECAS = {**{f"vitral_{k}": (lambda k=k: vitral(k, False)) for k in CORES}, **{f"vitral_{k}_aceso": (lambda k=k: vitral(k, True)) for k in CORES}, **{f"mancha_{k}": (lambda k=k: mancha(k)) for k in CORES},
         "banco1": lambda: banco(1), "banco2": lambda: banco(2), "banco3": lambda: banco(3, True), "altar": altar, "pia": pia, "livro": livro, "armario": armario, "sino": sino, "roda": roda, "roda_girada": lambda: roda(True),
         **{f"braseiro_{q}": (lambda q=q: braseiro(q)) for q in range(4)}, "porta": porta, "porta_aberta": lambda: porta(True), "nichos": nichos, "escada": escada, "chao_chave": chave, "fresta": fresta, "vazio": lambda: tela(4, 4)}
# nome, x, base. Os bancos estão virados para a porta
OBJETOS = [("banco1", 470, 960), ("banco2", 810, 960), ("banco3", 470, 1030), ("banco1", 810, 1030), ("banco2", 470, 1100), ("banco1", 810, 1100), ("banco1", 470, 1170), ("banco3", 810, 1170), ("altar", 640, 846), ("pia", 396, 1240), ("coluna1", 384, 960), ("coluna2", 896, 960), ("coluna1", 384, 1110), ("coluna3", 896, 1110), ("estatua1", 396, 814), ("estatua3", 902, 814),
           ("livro", 512, 612), ("armario", 400, 560), ("sino", 800, 600), ("coluna_caida", 880, 650), ("roda", 1408, 560), ("braseiro", 1452, 560), ("braseiro", 1932, 560), ("braseiro", 1392, 880), ("coluna2", 1512, 546), ("coluna1", 1602, 546), ("coluna3", 1792, 546), ("coluna1", 1872, 546), ("estatua2", 1700, 540), ("coluna1", 1432, 780), ("coluna2", 1952, 800), ("coluna1", 1572, 930), ("coluna3", 1832, 930), ("nichos", 2168, 594), ("velas", 2122, 640), ("bau", 1702, 742), ("escada", 640, 846), ("escada", 1412, 966)]


VITRAIS = {"fogo": 548, "trigo": 640, "agua": 732}
CORTE = (320, 420, 2288, 1312)                                         # o vazio em volta fica de fora


def fria(im):
    """As colunas da gruta são de calcário amarelo; aqui, a mesma pedra é cinza, úmida e esverdeada."""
    o = im.copy(); px = o.load(); n = b.ruido(77, 6)
    for y in range(o.height):
        for x in range(o.width):
            r, g, z, a = px[x, y]
            if a and r + g + z > 70:
                v = r * .35 + g * .45 + z * .2; k = .86 if n(x, y) < .62 else .72; px[x, y] = (int(v * k * .97), int(v * k * 1.03), int(v * k * .95), a) if k > .8 else (int(v * .55), int(v * .74), int(v * .56), a)
    return o


def exportar(pasta, dados):
    os.makedirs(pasta, exist_ok=True); im, dentro = fundo(); cx, cy = CORTE[:2]; im = im.crop(CORTE); im.save(f"{pasta}/capela_fundo.png")
    for n, f in PECAS.items():
        f().save(f"{pasta}/{n}.png")
    for n in ("coluna1", "coluna2", "coluna3", "coluna_caida", "estatua1", "estatua2", "estatua3", "bau", "bau_aberto") + tuple(f"velas_{q}" for q in range(4)):
        q = cv.PECAS[n](); (fria(q) if n[:4] in ("colu", "esta") else q).save(f"{pasta}/{n}.png")
    for q in range(4):
        agua_corredor(q).save(f"{pasta}/agua_corredor_{q}.png"); agua(q).save(f"{pasta}/agua_alta_{q}.png"); agua(q, False).save(f"{pasta}/agua_baixa_{q}.png")
    caixas = cv.solidos({"tam": TAM}, dentro); lista = lambda q: [{"name": n, "x": x - cx, "baseY": y - cy} for n, x, y in q]
    pontos = [("entrada", *ENTRADA), ("descida", *DESCIDA), ("chegada", *CHEGADA), ("fosso", (FOSSO[0] + FOSSO[2]) // 2, (FOSSO[1] + FOSSO[3]) // 2), ("porta_sacristia", 472, 806), ("porta_torre", 840, 806), ("chave", 872, 628), ("atalho", 896, 522), ("corredor", 2040, 652), *[(f"vitral_{k}", x, 790) for k, x in VITRAIS.items()], *[("afogado", x, y) for x, y in ((1562, 690), (1812, 780), (1602, 830))], ("sineiro", 772, 652)]
    dentro_corte = [(max(x, cx) - cx, y - cy, min(x + w, CORTE[2]) - max(x, cx), h) for x, y, w, h in caixas if x + w > cx and x < CORTE[2] and cy <= y < CORTE[3]]
    json.dump({"name": "capela", "width": CORTE[2] - cx, "height": CORTE[3] - cy, "solids": [dict(zip(("x", "y", "width", "height"), k)) for k in dentro_corte], "objects": lista(OBJETOS), "marks": lista(pontos)}, open(dados, "w")); return im


def previa(pasta, saida):
    im = Image.new("RGBA", TAM, VAZIO); im.paste(Image.open(f"{pasta}/capela_fundo.png"), CORTE[:2]); a = Image.open(f"{pasta}/agua_alta_0.png"); im.alpha_composite(a, (FOSSO[0] - 34, FOSSO[1] - 34))
    for k, x in VITRAIS.items():
        q = Image.open(f"{pasta}/vitral_{k}_aceso.png"); im.alpha_composite(q, (x - 22, 800 - 90)); im.alpha_composite(Image.open(f"{pasta}/mancha_{k}.png"), (x - 40, 850))
    im.alpha_composite(Image.open(f"{pasta}/porta.png"), (472 - 26, 806 - 82)); im.alpha_composite(Image.open(f"{pasta}/porta_aberta.png"), (840 - 26, 806 - 82))
    for n, x, y in sorted(OBJETOS, key=lambda o: o[2]):
        q = Image.open(f"{pasta}/{n + ('_0' if n in ('velas', 'braseiro') else '')}.png"); im.alpha_composite(q, (x - q.width // 2, y - q.height + 4))
    im.crop(CORTE).convert("RGB").save(saida)


if __name__ == "__main__":
    exportar(sys.argv[1], sys.argv[1] + "/capela.json"); previa(sys.argv[1], sys.argv[2])
