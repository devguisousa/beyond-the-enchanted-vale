"""As casas de cura dos Elfos Superiores, na Mata Calada (capítulo 4): átrio, corredor com cinco portas, quatro quartos, o quarto que muda
de lugar e o jardim de pedra clara.

Construção de outra gente: mármore liso, pilar fino, arco em folha e fio de cobre esverdeado. As juntas e o musgo são os da Capela.
"""
import json
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import capela as cp  # noqa: E402
import caverna as cv  # noqa: E402
import montar as m  # noqa: E402
import ruinas as ru  # noqa: E402
from capela import LINHA, MUSGO, VAZIO, tela  # noqa: E402
from objetos_vila import contorno, elipse, pt  # noqa: E402
from ruinas import pau  # noqa: E402

b, c, TAU = m.base, m.base.c, 2 * math.pi
MARMORE = [c(x) for x in ("#dfe3d6", "#bcc5bb", "#93a19d", "#6b7c80", "#4a5a66", "#2e3a47")]
LAJE = [c(x) for x in ("#aab3a6", "#8a9690", "#6c7976", "#536063", "#3d484f", "#293139")]
COBRE = [c(x) for x in ("#a4dcc0", "#62ac94", "#3a7468", "#264c4a")]
LENCOL = [c(x) for x in ("#eef0e2", "#cfd6cc", "#a3b0ae", "#74848a", "#4f5e6a")]
ERVA = [c(x) for x in ("#b6c878", "#7fa45c", "#4c7a50", "#2f5545", "#203a38")]
AZUL = [c(x) for x in ("#e6fbff", "#9fe4f0", "#58b0cc", "#2f6f92", "#1f4460")]
TERRA = [c(x) for x in ("#6e5444", "#4e3b34", "#342829")]

TAM = (3536, 1424)
# x0, y0, x1, y1 do chão, e a altura da parede do fundo. Os quartos ficam longe: a câmera não pode mostrar o vizinho
SALAS = {"atrio": (48, 416, 304, 640, 96), "corredor": (304, 512, 1424, 608, 96), "enfermaria": (48, 1136, 416, 1344, 88), "botica": (1088, 1136, 1376, 1328, 88), "banho": (2080, 432, 2400, 640, 88), "criancas": (2080, 1136, 2368, 1328, 88), "vazias": (3040, 432, 3408, 640, 88), "jardim": (3024, 1104, 3488, 1376, 96)}
PORTAS = (424, 624, 824, 1024, 1224)                                   # no corredor
SAIDAS = {"enfermaria": (232, 1336), "botica": (1232, 1320), "banho": (2240, 632), "criancas": (2224, 1320), "vazias": (3224, 632), "jardim": (3104, 1368)}


def arco(u, v, w, h):
    """Dentro de um arco em folha: lados retos, e a ponta se fecha em curva. u do meio, v de baixo para cima."""
    if v < 0 or v > h:
        return False
    q = max(0, v - h * .45) / (h * .55); return abs(u) < w * (1 - q ** 2.1)


def fundo():
    L, A = TAM; n1, n2, n3 = b.ruido(701, 30), b.ruido(702, 9), b.ruido(703, 3); im = Image.new("RGBA", (L, A), VAZIO); px = im.load(); dentro = bytearray(L * A)
    for x0, y0, x1, y1, _ in SALAS.values():
        for y in range(y0, y1):
            dentro[y * L + x0:y * L + x1] = b"\1" * (x1 - x0)
    # paredes: placas altas de mármore, fio de cobre a meia altura, e um arco cego em cada placa
    for nome, (x0, y0, x1, y1, h) in SALAS.items():
        for x in range(x0, x1):
            if dentro[(y0 - 1) * L + x]:
                continue
            p = (x - x0) % 64; placa = (x - x0) // 64; quebra = int(4 * n2(x, y0) - 2) if n1(x, y0) > .6 else 0
            for y in range(y0 - h - quebra, y0):
                v = y0 - y; k = 1.5 + (h - v) / h * .7 + (n1(x * 1.3, y) - .5) * 1.4 + (n3(x, y) - .5) * .55 + ((placa * 37) % 5 - 2) * .13; cor = None
                if v > h - 7:
                    k = .7 + (h - v) * .22 + (n3(x, y) - .5) * .5
                elif v > h - 9:
                    k = 4.4
                elif v < 9:
                    k = 2.6 + (9 - v) * .12 + (n3(x, y) - .5) * .5
                elif v == 9:
                    k = 4.6
                elif p in (0, 63):
                    k = 4.4
                elif p in (1, 2, 3, 60, 61, 62):                        # pilar fino, com luz da esquerda
                    k = (.6, .9, 1.5, 1.9, 2.6, 3.3)[(1, 2, 3, 60, 61, 62).index(p)] + (n3(x, y) - .5) * .5
                else:
                    u = p - 31.5; w, hh = 22, h - 24
                    if arco(u, v - 11, w, hh):
                        k += .75 + (.5 if u < -8 else 0)
                        if not arco(u, v - 11, w - 1.6, hh - 1.6):
                            cor = COBRE[2 if n3(x, y) > .42 else 1] if n2(x + 50, y) > .3 else MARMORE[4]
                racha = abs(n1(x * 1.7 + 300, y * 1.4) - .5) < .007 and n2(x, y) > .4
                px[x, y] = MARMORE[4] if racha else cor or MARMORE[max(0, min(5, int(k)))]
            if n1(x * 1.4 + 90, y0) > .56:                              # hera que entrou pelo alto
                for y in range(y0 - h, y0 - h + int(6 + 52 * n2(x * 2.2, 5) ** 2)):
                    if n3(x, y) > .24:
                        px[x, y] = ERVA[1 if n3(x + 7, y) > .66 else 2 if n3(x, y) > .45 else 3]
            px[x, y0 - h - quebra - 1] = LINHA
    # piso: lajes grandes em pé e deitadas, com um fio de cobre que corre pelo meio do corredor
    for y in range(A):
        for x in range(L):
            if not dentro[y * L + x]:
                continue
            acima = next((k for k in range(1, 14) if not dentro[(y - k) * L + x]), 14); lado = min(next((k for k in range(1, 9) if not dentro[y * L + x - k]), 9), next((k for k in range(1, 9) if not dentro[y * L + x + k]), 9))
            fila = y // 32; X = x + (fila % 2) * 24; laje = (X // 48 * 7 + fila * 13) % 11; jx, jy = X % 48, y % 32; k = 1.75 + (laje - 5) * .10 + (n1(x, y) - .5) * 1.5 + (n3(x, y) - .5) * .6 + (1.4 if acima < 6 else .7 if acima < 14 else 0) + (.7 if lado < 4 else 0)
            junta = jx == 0 or jy == 0; luz = jx == 1 or jy == 1; cor = LAJE[5 if n2(x, y) > .3 else 4] if junta else LAJE[max(0, min(5, int(k - (.5 if luz else 0))))]
            if abs(n1(x * 1.6 + 200, y * 1.6) - .5) < .006:
                cor = LAJE[5]
            if 512 <= y < 608 and 304 <= x < 1424 and abs(y - 560 - 7 * math.sin(x / 32)) < 1.2 and n2(x, y) > .3:
                cor = COBRE[1 if n3(x, y) > .55 else 2]
            verde = n1(x + 60, y + 90) + (.12 if lado < 9 or acima < 14 or junta else 0)
            if verde > .70 and n3(x, y) > .36:
                cor = MUSGO[1 if n3(x + 5, y) > .7 else 2 if n3(x + 5, y) > .45 else 3]
            px[x, y] = cor
    r = random.Random(71)
    for _ in range(1100):                                               # folhas e lascas
        x, y = r.randrange(60, L - 20), r.randrange(430, 1370)
        if dentro[y * L + x] and dentro[y * L + x + 8] and dentro[(y - 4) * L + x] and n1(x, y) > .45:
            w = r.randrange(2, 5); folha = r.random() < .55; K = ERVA if folha else MARMORE
            for i in range(w):
                px[x + i, y] = K[1 if i < w / 2 else 2]; px[x + i, y + 1] = LAJE[5]
    for y in range(1, A - 1):
        for x in range(1, L - 1):
            if not dentro[y * L + x] and px[x, y] == VAZIO and (dentro[(y - 1) * L + x] or dentro[y * L + x - 1] or dentro[y * L + x + 1]):
                px[x, y] = MARMORE[3]
                for k in range(1, 5):
                    if y + k < A and px[x, y + k] == VAZIO:
                        px[x, y + k] = MARMORE[4 if k < 3 else 5]
    for nome, (x, y) in SAIDAS.items():                                 # soleira: um degrau claro na beirada de baixo
        y1 = SALAS[nome][3]
        for i in range(-22, 23):
            for j in range(7):
                px[x + i, y1 - 7 + j] = LINHA if abs(i) == 22 or j == 0 else MARMORE[1 if j < 3 else 2]
    x, y1 = 168, SALAS["atrio"][3]
    for i in range(-30, 31):
        for j in range(9):
            px[x + i, y1 - 9 + j] = LINHA if abs(i) == 30 or j == 0 else MARMORE[0 if j < 3 else 1]
    return im, dentro


# ------------------------------------------------------------------ peças
def bloco(t, x0, y0, x1, y1, sem, tons=MARMORE, claro=0.0):
    """Pedra lisa: topo iluminado, frente que escurece para a direita."""
    n, n2 = b.ruido(sem, 7), b.ruido(sem + 1, 3)
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            pt(t, x, y, tons[max(0, min(len(tons) - 1, int(1.2 - claro + (x - x0) / (x1 - x0) * 1.3 + (y - y0) / (y1 - y0) * .9 + (n(x, y) - .5) * 1.1 + (n2(x, y) - .5) * .5)))])


def porta(aberta=False):
    """Duas folhas de pedra em um arco, com um ramo de cobre. Aberta, só o escuro. 56x92."""
    im = tela(56, 92); t = tela(56, 92); n = b.ruido(711, 4)
    for y in range(4, 90):
        for x in range(56):
            if arco(x - 27.5, 89 - y, 26, 85):
                pt(t, x, y, MARMORE[max(0, min(5, int(.8 + x / 56 * 2.2 + (n(x, y) - .5))))])
    im.alpha_composite(contorno(t)); t = tela(56, 92)
    for y in range(12, 90):
        for x in range(56):
            if arco(x - 27.5, 89 - y, 19, 76):
                if aberta:
                    pt(t, x, y, VAZIO if y > 22 or abs(x - 27) < 14 else LINHA)
                else:
                    k = 2.2 + (x % 28) / 28 * 1.2 + (n(x, y) - .5) * .9 + (89 - y < 6) * .8; pt(t, x, y, LINHA if x in (27, 28) else MARMORE[max(0, min(5, int(k)))])
    im.alpha_composite(contorno(t))
    if not aberta:                                                      # o ramo, metade em cada folha
        for lado in (-1, 1):
            for i in range(46):
                x, y = 27.5 + lado * (4 + 4.5 * math.sin(i / 46 * 3)), 80 - i; b.ponto(im, int(x), y, COBRE[1 if i % 7 else 0])
                if i % 9 == 4:
                    for q in range(6):
                        b.ponto(im, int(x + lado * q), y - q // 2, COBRE[1 if q < 4 else 2]); b.ponto(im, int(x + lado * q), y - q // 2 + 1, COBRE[2])
    return im


def porta_na_gruta():
    """O que a luz revela na gruta tapada da Mata: a porta de mármore no fundo da boca, sob a mesma sombra, com as pedras da frente por cima.

    Tem o tamanho da gruta e só traz o que muda nela: posta no mesmo ponto, encaixa sozinha.
    """
    def poe(t):
        L, A = cv.GRUTA; n = b.ruido(731, 4); n2 = b.ruido(732, 7); mx, chao = 71.5, 101; px = t.load(); t2 = {}
        for y in range(A):
            for x in range(L):
                if not cv.boca(x, y):
                    continue
                u, v = x - mx + (y - 74) * -.05, chao - y; fora = min(next((k for k in range(1, 9) if not cv.boca(x + dx * k, y + dy * k)), 9) for dx, dy in ((1, 0), (-1, 0), (0, -1)))
                if v < 0:                                               # soleira gasta, que sai da boca
                    t2[x, y] = MARMORE[min(5, int(1.6 + (n(x, y) - .5) * 1.4 + (1.4 if v == -1 else 0) + abs(u) * .05))] if v > -4 else LINHA if v == -4 else px[x, y]; continue
                if arco(u, v, 15.5, 52):
                    ramo = abs(abs(u) - 4.5 - 2.6 * math.sin(v / 40 * 3)) < .55 and 7 < v < 40 or v % 8 == 3 and 8 < v < 38 and 4 < abs(u) < 10 - v * .06
                    k = 2.7 + (.5 if u > 0 else 0) + (n(x, y) - .5) * 1.1 + (.9 if abs(u) < 1.6 else 0)
                    cor = LINHA if abs(u) < .6 else COBRE[1 if n(x + 9, y) > .55 else 2] if ramo and n2(x, y) > .22 else MARMORE[max(1, min(5, int(k)))]
                elif arco(u, v, 17, 53.5):
                    cor = LINHA
                elif arco(u, v, 21, 58):                                # ombreira
                    k = 1.7 + (u + 20) / 40 * 1.3 + (n(x, y) - .5) * 1.2 + (1.3 if v % 13 == 0 else 0); cor = MARMORE[max(0, min(5, int(k)))]
                else:
                    continue
                sombra = max(0, 1 - (y - 44) / 26) * .5 + (.38 if fora < 3 else .2 if fora < 5 else 0)      # a pedra de cima faz sombra na porta
                if n2(x + 40, y + 7) > .66 and (v < 16 or abs(u) > 13) and cor != LINHA:
                    cor = MUSGO[1 if n(x, y) > .5 else 2]
                t2[x, y] = tuple(int(j * (1 - min(.72, sombra))) for j in cor[:3]) + (255,)
        for q, k in t2.items():
            px[q] = k
    import regioes                                                     # as cores da Mata Calada
    inteira, antes = (regioes.recolorir(im, "sombra") for im in (cv.gruta(tapada=True, porta=poe), cv.gruta(tapada=True))); o = tela(*cv.GRUTA)
    for y in range(o.height):
        for x in range(o.width):
            if inteira.getpixel((x, y)) != antes.getpixel((x, y)):
                o.putpixel((x, y), inteira.getpixel((x, y)))
    return o


def cama(feita=True, pequena=False):
    """Cama de pedra com lençol. Feita: dobrada com cuidado, como se alguém viesse hoje. 44x74."""
    h = 56 if pequena else 74; im = tela(44, 74); y0 = 74 - h; t = tela(44, 74); bloco(t, 4, y0 + 2, 40, 70, 721 + pequena); im.alpha_composite(contorno(t)); t = tela(44, 74); n = b.ruido(723 + feita, 5)
    for y in range(y0 + 6, 66):
        f = (y - y0 - 6) / (60 - y0); beira = 0 if feita else 3 * math.sin(y * .4) + 4 * n(3, y) * f
        for x in range(int(7 + beira * .5), int(37 - beira)):
            prega = 0 if feita else math.sin(x * .5 + y * .22 + 5 * n(x * .3, y * .3)) * .9; k = .9 + (x - 7) / 30 * 1.1 + f * .4 + prega + (n(x, y) - .5) * .6; pt(t, x, y, LENCOL[max(0, min(4, int(k)))])
    im.alpha_composite(contorno(t)); t = tela(44, 74)
    for y in range(y0 + 5, y0 + 17):                                    # travesseiro
        for x in range(10, 35):
            if ((x - 22) / 12.5) ** 4 + ((y - y0 - 11) / 6) ** 4 < 1:
                pt(t, x, y, LENCOL[0 if x + y - y0 < 26 else 1 if x + y - y0 < 38 else 2])
    im.alpha_composite(contorno(t))
    if feita:                                                           # a dobra do lençol e um raminho em cima
        b.ret(im, 8, y0 + 22, 28, 1, LENCOL[3]); b.ret(im, 8, y0 + 23, 28, 3, LENCOL[0]); b.ret(im, 8, y0 + 26, 28, 1, LENCOL[2])
        for i in range(9):
            b.ponto(im, 18 + i, y0 + 34 - i // 3, ERVA[2]); b.ponto(im, 19 + i, y0 + 33 - i // 3 - i % 2, ERVA[1]) if i % 2 else None
    return im


def biombo():
    """Três folhas de pano em armação de cobre. 72x58."""
    im = tela(72, 58); n = b.ruido(731, 5)
    for k, (x0, x1, sobe) in enumerate(((3, 25, 2), (25, 47, 0), (47, 69, 3))):
        t = tela(72, 58)
        for x in range(x0, x1):
            d = (x - x0) / (x1 - x0) * 4 * (1 if k % 2 else -1)
            for y in range(int(6 + sobe + d), int(52 + d * .6)):
                rasgo = k == 2 and y > 34 and n(x * 2, y) > .60; pt(t, x, y, (0, 0, 0, 0) if rasgo else LENCOL[max(0, min(4, int(1.2 + k % 2 * .9 + .7 * math.sin(x * .9 + n(x, y) * 3) + (n(x, y) - .5) * .8 + (y > 46))))])
        im.alpha_composite(contorno(t))
    t = tela(72, 58)
    for x in (3, 25, 47, 69):
        b.ret(t, min(69, x), 3, 2, 52, COBRE[1]); b.ret(t, min(69, x) + 1, 3, 1, 52, COBRE[3])
    im.alpha_composite(contorno(t)); return im


def canteiro(sem=1, w=76):
    """Canteiro de mármore com ervas que ninguém colheu. 76x56."""
    im = tela(w, 56); t = tela(w, 56); bloco(t, 3, 34, w - 3, 53, 741 + sem); im.alpha_composite(contorno(t)); b.ret(im, 6, 35, w - 12, 5, TERRA[1]); b.ret(im, 6, 35, w - 12, 1, TERRA[2]); r = random.Random(sem); t = tela(w, 56)
    for k in range(15):
        x = r.randrange(9, w - 9); h = r.randrange(12, 30); a = r.uniform(-.3, .3); tipo = (k + sem) % 3
        for i in range(h):
            X = x + a * i + 1.4 * math.sin(i / 5 + k); pt(t, X, 39 - i, ERVA[3 if i < 5 else 2])
            if i > 4 and i % 4 == k % 4:
                for q in range(1, 5 if tipo else 4):
                    for s in (-1, 1):
                        pt(t, X + s * q, 39 - i - q // 2 - (tipo == 1), ERVA[(1 if s < 0 else 2) - (q == 1 and s < 0)]); pt(t, X + s * q, 40 - i - q // 2 - (tipo == 1), ERVA[3])
        if tipo == 2:
            for q, (dx, dy) in enumerate(((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1))):
                pt(t, X + dx, 38 - h + dy, AZUL[0 if q == 0 else 1])
    im.alpha_composite(contorno(t)); return im


def lampada(acesa=False):
    """Cristal preso em uma haste de cobre, curva como um caule. 24x66."""
    im = tela(24, 66); t = tela(24, 66)
    for i in range(44):
        x = 9 + 5 * math.sin(i / 44 * 2.6); b.ret(t, int(x), 60 - i, 2, 1, COBRE[1 if i % 9 else 0]); pt(t, x + 1, 60 - i, COBRE[3])
    bloco(t, 4, 59, 18, 64, 751); im.alpha_composite(contorno(t)); t = tela(24, 66); K = AZUL if acesa else [MARMORE[1], MARMORE[2], MARMORE[3], MARMORE[4], MARMORE[5]]
    for y in range(4, 22):
        w = 4.6 * math.sin(min(1, (y - 3) / 19) * math.pi) ** .7
        for x in range(int(13 - w), int(13 + w) + 1):
            pt(t, x, y, K[0 if x < 12 and y < 13 else 1 if x < 14 else 2 if y < 16 else 3])
    im.alpha_composite(contorno(t)); return im


def prateleira(cheia=True):
    """Prateleira da botica: frascos de vidro escuro, cada um com um nó de erva no gargalo. 104x92."""
    im = tela(104, 92); t = tela(104, 92); bloco(t, 3, 4, 101, 88, 761, claro=-.3); im.alpha_composite(contorno(t)); r = random.Random(5); K = [("#a8c890", "#5c8c60", "#345848"), ("#d8b070", "#9c7440", "#5c4030"), ("#9cc4d8", "#54849c", "#30506c"), ("#c89cb4", "#885c80", "#523a58")]
    for q, y in enumerate((32, 57, 82)):
        b.ret(im, 8, y - 21, 88, 21, MARMORE[5]); b.ret(im, 8, y - 21, 88, 2, LINHA); b.ret(im, 7, y, 90, 3, MARMORE[1]); b.ret(im, 7, y + 2, 90, 1, MARMORE[3]); x = 11
        while x < 88:
            w, h = r.randrange(6, 10), r.randrange(9, 16); falta = r.random() < (.18 if cheia else .82)
            if not falta:
                a, e, s = [c(v) for v in K[r.randrange(4)]]; t = tela(104, 92); b.ret(t, x, y - h, w, h, e); b.ret(t, x, y - h, 2, h, a); b.ret(t, x + w - 2, y - h, 2, h, s); b.ret(t, x + w // 2 - 1, y - h - 3, 3, 3, s); b.ret(t, x + w // 2 - 2, y - h - 2, 5, 1, ERVA[1]); im.alpha_composite(contorno(t))
            else:
                b.ret(im, x + 1, y - 1, w - 2, 1, MARMORE[3])            # a marca de onde ficava
            x += w + r.randrange(2, 5)
    return im


def mesa_botica():
    """Bancada com pilão, faca de cobre e um frasco trincado. 88x54."""
    im = tela(88, 54); t = tela(88, 54); bloco(t, 8, 26, 22, 50, 771); bloco(t, 66, 26, 80, 50, 772); im.alpha_composite(contorno(t)); t = tela(88, 54); bloco(t, 2, 16, 86, 29, 773, claro=.4); im.alpha_composite(contorno(t)); t = tela(88, 54)
    elipse(t, 20, 14, 8, 5, lambda i, j, e: MARMORE[1 if i + j < 32 else 3]); elipse(t, 20, 12, 5, 2, lambda i, j, e: ERVA[3]); pau(t, 22, 12, 29, 4, 3, COBRE, 774); b.ret(t, 38, 20, 13, 2, COBRE[0]); b.ret(t, 51, 19, 5, 3, TERRA[0]); im.alpha_composite(contorno(t)); return im


def frasco():
    """O frasco trincado: alguma coisa se mexe dentro, quase uma voz. 16x20."""
    im = tela(16, 20); t = tela(16, 20)
    for y in range(6, 18):
        w = 5 if y > 8 else 3
        for x in range(8 - w, 8 + w):
            pt(t, x, y, AZUL[2 if x < 6 else 3 if x < 11 else 4])
    b.ret(t, 6, 2, 4, 4, TERRA[0]); b.ret(t, 5, 5, 6, 1, ERVA[1]); im.alpha_composite(contorno(t))
    for x, y in ((9, 8), (8, 9), (9, 10), (10, 11), (9, 12), (10, 13), (6, 12), (7, 13), (6, 14)):
        b.ponto(im, x, y, AZUL[0])
    return im


def banheira(q=0):
    """Tanque raso de mármore, com água parada e pétalas. Quatro quadros. 144x84."""
    im = tela(144, 84); t = tela(144, 84); bloco(t, 3, 5, 141, 80, 781); im.alpha_composite(contorno(t)); n = b.ruido(783, 10)
    for y in range(14, 70):
        for x in range(12, 132):
            k = 2.2 + math.sin(x * .09 + y * .35 + 5 * n(x + q * 3, y) + q * TAU / 4) * .55 + (y < 20) * 1.2; im.putpixel((x, y), LINHA if y == 14 or x in (12, 131) else cp.AGUA[max(0, min(4, int(k)))])
    r = random.Random(4)
    for k in range(9):
        x, y = r.randrange(20, 122), r.randrange(24, 64); b.ret(im, x + (q in (1, 2)) * (k % 2), y, 3, 2, LENCOL[0]); b.ret(im, x, y + 1, 2, 1, LENCOL[2])
    return im


def bercinho():
    """Cavalinho de balanço, com a crina de erva seca. Alguém trouxe de fora. 44x44."""
    im = tela(44, 44); t = tela(44, 44)
    for i in range(37):
        y = 39 - 7 * ((i - 18) / 18) ** 2 * .6; b.ret(t, 4 + i, int(y), 1, 3, ru.VELHO[1 if i % 11 else 3])
    im.alpha_composite(contorno(t)); t = tela(44, 44); pau(t, 13, 37, 15, 25, 4, ru.VELHO, 791); pau(t, 30, 37, 28, 25, 4, ru.VELHO, 792); pau(t, 11, 22, 32, 22, 11, ru.VELHO, 793); pau(t, 12, 21, 8, 9, 7, ru.VELHO, 794); pau(t, 9, 9, 3, 12, 6, ru.VELHO, 795); im.alpha_composite(contorno(t))
    for i in range(12):
        b.ponto(im, 13 + i // 5, 7 + i, ERVA[1 if i % 3 else 3]); b.ponto(im, 14 + i // 5, 8 + i, ERVA[2])
    b.ponto(im, 7, 9, LINHA); return im


def parede_clara(acesa=False):
    """Pedra tão fina que deixa passar luz: dá para ver quem está do outro lado, e mais nada. 176x118."""
    im = tela(176, 118); t = tela(176, 118); n, n2 = b.ruido(801, 16), b.ruido(802, 4)
    for y in range(4, 114):
        for x in range(176):
            if arco(x - 87.5, 113 - y, 84, 108):
                pt(t, x, y, MARMORE[max(0, min(5, int(.8 + x / 176 * 2 + (n2(x, y) - .5) * .9)))])
    im.alpha_composite(contorno(t)); t = tela(176, 118)
    for y in range(12, 112):
        for x in range(176):
            if arco(x - 87.5, 113 - y, 74, 96):
                veio = abs(n(x, y) - .5) < .03; d = math.hypot((x - 88) / 60, (y - 70) / 56); k = (1.0 + d * 1.9 if acesa else 2.6 + d * .8) + (n2(x, y) - .5) * .8 - veio * .9; pt(t, x, y, AZUL[max(0, min(4, int(k)))])
    im.alpha_composite(contorno(t))
    for x in range(8, 168):                                             # ramo de cobre na moldura
        y = 113 - 108 * (1 - abs((x - 87.5) / 80) ** 2.1 * .55) + 5; b.ponto(im, x, int(y), COBRE[1]) if x % 5 else None
    return im


FOLGA = 14


def irma(q=0):
    """A irmã, vista através da pedra: o contorno contra a luz que ela mesma segura, o cabelo solto e o broche. Quatro quadros. 104x92, com folga para o clarão."""
    t = tela(76 + 2 * FOLGA, 92); s = math.sin(q / 4 * TAU); K = [c("#123048"), c("#1c4560"), c("#2f6f92"), c("#7fd0e4")]; lx, ly = 13, 40
    for y in range(92):                                                 # o clarão da mão, em anéis que tremem
        for x in range(-FOLGA, 76 + FOLGA):
            d = math.hypot(x - lx, (y - ly) * 1.05) + s * .8
            if d < 25:
                t.putpixel((x + FOLGA, y), AZUL[0 if d < 5 else 1 if d < 13 else 2])
    corpo = {}
    for y in range(26, 92):                                             # xale e saia, que abrem para baixo
        f = (y - 26) / 66; w = 4 + 10 * min(1, f * 4) + 9 * max(0, f - .25)
        for x in range(int(44 - w), int(44 + w * .92)):
            corpo[x, y] = 1
    for i in range(27):                                                 # braço esquerdo, estendido até a luz
        for g in range(-2, 4):
            corpo[int(36 - i * .82), int(37 + 3.2 * math.sin(i / 27 * math.pi) + i * .14 + g * (1 - i / 60))] = 1
    for y in range(6, 27):                                              # cabeça de perfil, virada para a luz, com o nariz
        w = 7.4 * math.sqrt(max(0, 1 - ((y - 15) / 10) ** 2))
        for x in range(int(42 - w - (y in (15, 16, 17)) * 2), int(43 + w)):
            corpo[x, y] = 1
    for i in range(52):                                                 # cabelo comprido, solto atrás
        la = 6 + 3 * math.sin(i / 52 * math.pi); cx = 48 + i * .10 + s * (i / 52) ** 2 * 4 + 1.5 * math.sin(i / 7)
        for x in range(int(cx - la * .6), int(cx + la)):
            corpo[x, 9 + i] = 2
    for (x, y), z in corpo.items():
        beira = (x - 1, y) not in corpo or (x, y - 1) not in corpo or (x - 1, y - 1) not in corpo; perto = math.hypot(x - lx, y - ly) < 34; t.putpixel((x + FOLGA, y), K[3 if beira and perto else 2 if beira else 1 if z == 2 and (x + int(3 * math.sin(y / 5))) % 4 == 0 else 0])
    for a in range(9):                                                  # o broche de lua, igual ao da outra
        b.ponto(t, FOLGA + 41 + int(2.6 * math.cos(a / 9 * 4 + 1)), 33 + int(2.6 * math.sin(a / 9 * 4 + 1)), AZUL[0])
    return t


def raizes(queimada=False):
    """Raízes grossas que fecham a saída do jardim. 104x74."""
    im = tela(104, 74); r = random.Random(9); K = [c(x) for x in ("#9a8468", "#6e5a4a", "#4a3b38", "#2e262c", "#1c1820")] if not queimada else ru.CARVAO
    for k in range(13 if not queimada else 6):
        t = tela(104, 74); x0, x1 = r.randrange(0, 100), r.randrange(4, 100); y1 = 8 + r.randrange(0, 24) if not queimada else 58; w = r.choice((5, 6, 8)); X, Y = x0, 72
        for i in range(1, 6):
            nx, ny = x0 + (x1 - x0) * i / 5 + r.randrange(-9, 10), 72 + (y1 - 72) * i / 5; pau(t, X, Y, nx, ny, max(3, w - i), K, 811 + k * 7 + i, 1); X, Y = nx, ny
        im.alpha_composite(contorno(t))
    return im


def marca(tipo):
    """O que só a luz mostra. folha: a porta certa; mao: mão de criança; seta: por aqui; nome: um nome raspado. 28x28."""
    t = tela(28, 28); K = (AZUL[0], AZUL[1], AZUL[2])
    if tipo == "folha":
        for i in range(20):
            w = 6.4 * math.sin(i / 20 * math.pi) ** .8
            for j in range(int(-w), int(w) + 1):
                if abs(j) > w - 1.6 or j == 0 or (i + abs(j)) % 5 == 0:
                    t.putpixel((14 + j + (i - 10) * .2, 4 + i), K[0 if j == 0 else 1])
    elif tipo == "mao":
        elipse(t, 14, 17, 5, 5, lambda i, j, e: K[1]); [b.ret(t, x, y, 2, h, K[1]) for x, y, h in ((9, 8, 7), (12, 5, 9), (15, 5, 9), (18, 8, 7))]; b.ret(t, 20, 15, 4, 2, K[1]); b.ret(t, 5, 15, 3, 2, K[2])
    elif tipo == "pegada":
        elipse(t, 10, 10, 3, 4, lambda i, j, e: K[2]); elipse(t, 18, 20, 3, 4, lambda i, j, e: K[2]); b.ret(t, 9, 15, 3, 2, K[2]); b.ret(t, 17, 25, 3, 2, K[2])
    return t


def recado():
    """Runas dos elfos e, por baixo, letra de criança: só com a luz. 88x30."""
    t = tela(88, 30); r = random.Random(6); x = 4
    while x < 80:
        for i in range(r.randrange(7, 12)):
            t.putpixel((x, 3 + i), AZUL[1])
        a = r.randrange(3); [t.putpixel((x + 1 + i, 4 + (i if a == 0 else 5 - i if a == 1 else 4)), AZUL[1]) for i in range(4)]; x += r.randrange(6, 9)
    for k in range(3):
        X = 14 + k * 20
        for i in range(14):
            t.putpixel((X + i, 22 + 2.6 * math.sin(i * 1.1 + k)), AZUL[2])
    return t


PECAS = {"porta": porta, "porta_na_gruta": porta_na_gruta, "porta_aberta": lambda: porta(True), "cama": cama, "cama_desfeita": lambda: cama(False), "caminha": lambda: cama(True, True), "biombo": biombo, "canteiro1": canteiro, "canteiro2": lambda: canteiro(2), "canteiro3": lambda: canteiro(5, 104), "lampada": lampada, "lampada_acesa": lambda: lampada(True), "prateleira": prateleira, "prateleira_vazia": lambda: prateleira(False), "mesa_botica": mesa_botica, "frasco": frasco,
         **{f"banheira_{q}": (lambda q=q: banheira(q)) for q in range(4)}, "cavalinho": bercinho, "parede_clara": parede_clara, "parede_clara_acesa": lambda: parede_clara(True), **{f"irma_{q}": (lambda q=q: irma(q)) for q in range(4)}, "raizes": raizes, "raizes_queimadas": lambda: raizes(True), "marca_folha": lambda: marca("folha"), "marca_mao": lambda: marca("mao"), "marca_pegada": lambda: marca("pegada"), "recado": recado}
OBJETOS = [("canteiro1", 92, 470), ("canteiro2", 260, 470), ("lampada", 64, 620), ("lampada", 288, 500), ("lampada", 524, 528), ("lampada", 924, 528), ("lampada", 1324, 528), ("canteiro2", 724, 532), ("canteiro1", 1124, 532),
           *[("cama", x, 1212) for x in (84, 144, 324)], ("cama_desfeita", 204, 1212), ("cama", 384, 1212), ("biombo", 264, 1206), ("lampada", 64, 1330), ("canteiro1", 372, 1334),
           ("prateleira", 1150, 1142), ("prateleira_vazia", 1310, 1142), ("mesa_botica", 1232, 1214), ("lampada", 1104, 1316), ("canteiro3", 1318, 1318),
           ("banheira", 2240, 548), ("biombo", 2124, 500), ("canteiro2", 2352, 480), ("bau", 2356, 580), ("lampada", 2096, 628), ("caminha", 2120, 1200), ("caminha", 2174, 1200), ("caminha", 2320, 1200), ("cavalinho", 2250, 1216), ("canteiro1", 2320, 1318), ("lampada", 2096, 1316),
           ("cama", 3080, 508), ("cama", 3140, 508), ("cama", 3308, 508), ("cama", 3368, 508), ("cama_desfeita", 3224, 508), ("lampada", 3056, 628), ("parede_clara", 3256, 1108), ("canteiro3", 3088, 1168), ("canteiro3", 3424, 1168), ("canteiro1", 3064, 1262), ("canteiro2", 3448, 1262), ("lampada", 3150, 1132), ("lampada", 3362, 1132), ("coluna1", 3120, 1330), ("coluna3", 3392, 1330)]
MARCAS = [("entrada", 168, 632), *[(f"porta{k + 1}", x, 512) for k, x in enumerate(PORTAS)], ("portao", 1396, 560), *[(f"saida_{n}", x, y) for n, (x, y) in SAIDAS.items()], ("frasco", 1252, 1196), ("irma", 3256, 1104), ("raizes", 3104, 1368), ("zeladora", 3224, 580), ("zeladora", 1120, 580), ("zeladora", 700, 580), ("leito", 204, 1232), ("mao", 2210, 1120), ("recado", 330, 1118), ("nome", 3224, 420), ("fungo", 2330, 600), ("fantasma", 2200, 1270)]


def solidos(dentro):
    return cv.solidos({"tam": TAM}, dentro)


def exportar(pasta, dados):
    os.makedirs(pasta, exist_ok=True); im, dentro = fundo(); im.save(f"{pasta}/casas_fundo.png"); [f().save(f"{pasta}/{n}.png") for n, f in PECAS.items()]
    for n in ("coluna1", "coluna3"):
        cp.fria(cv.PECAS[n]()).save(f"{pasta}/{n}.png")
    cv.PECAS["bau"]().save(f"{pasta}/bau.png")
    lista = lambda q: [{"name": n, "x": x, "baseY": y} for n, x, y in q]
    json.dump({"name": "casas", "width": TAM[0], "height": TAM[1], "solids": [dict(zip(("x", "y", "width", "height"), k)) for k in solidos(dentro)], "objects": lista(OBJETOS), "marks": lista(MARCAS)}, open(dados, "w")); return im


def previa(pasta, saida):
    im = Image.open(f"{pasta}/casas_fundo.png").convert("RGBA")
    for x in PORTAS:
        im.alpha_composite(Image.open(f"{pasta}/porta.png"), (x - 28, 512 - 88))
    im.alpha_composite(Image.open(f"{pasta}/marca_folha.png"), (PORTAS[2] - 14, 400))
    for n, x, y in sorted(OBJETOS + [("raizes", 3104, 1372), ("frasco", 1252, 1190)], key=lambda o: o[2]):
        q = Image.open(f"{pasta}/{n + ('_0' if n == 'banheira' else '')}.png"); im.alpha_composite(q, (x - q.width // 2, y - q.height + 4))
    im.alpha_composite(Image.open(f"{pasta}/irma_0.png"), (3218 - FOLGA, 1108 - 98))
    W = Image.new("RGBA", (1440, 1500), LINHA); W.paste(im.crop((0, 290, 1440, 660)), (0, 0)); W.paste(im.crop((30, 1020, 440, 1360)), (0, 380)); W.paste(im.crop((1070, 1020, 1400, 1360)), (430, 380)); W.paste(im.crop((2060, 1020, 2390, 1360)), (780, 380)); W.paste(im.crop((2060, 320, 2420, 660)), (0, 740)); W.paste(im.crop((3020, 320, 3430, 660)), (380, 740)); W.paste(im.crop((3000, 980, 3510, 1400)), (810, 740)); W.crop((0, 0, 1440, 1170)).convert("RGB").save(saida)


if __name__ == "__main__":
    exportar(sys.argv[1], sys.argv[1] + "/casas.json"); previa(sys.argv[1], sys.argv[2])
