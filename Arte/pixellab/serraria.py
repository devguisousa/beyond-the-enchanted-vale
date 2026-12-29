"""A serraria do Bosque Dourado por dentro (capítulo 3): o salão da serra, a casa da roda, embaixo, e o sótão, em cima.

Paredes, vigas e piso são os da casa e da estalagem, gastos. A máquina segue uma serraria de verdade: a comporta solta a água, a água
gira a roda, a roda move a serra, e um carrinho sobre trilhos leva a tora até ela.
"""
import json
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import interior as it  # noqa: E402
import objetos_vila as ov  # noqa: E402
import ruinas as ru  # noqa: E402
import salas  # noqa: E402
import vila as v  # noqa: E402
from objetos_vila import CLARO, PALHA, PAU, PEDRA, contorno, elipse, pt, tela  # noqa: E402
from ruinas import BREU, CERA, FERRO, PANO, VELHO, VINHO, pau  # noqa: E402

b, c = m.base, m.base.c
LINHA, CEL, TAU = it.LINHA, 16, 2 * math.pi
AGUA = [c(x) for x in ("#b4d0c0", "#6c9c9c", "#477480", "#2f5266", "#1f384e")]
SERRAGEM = [c(x) for x in ("#e4c084", "#c49a5c", "#9a7444", "#6c5038")]
FOLHA = [c(x) for x in ("#d8a04c", "#b4743a", "#84502f")]
# onde cada andar fica no mapa: longe um do outro, para a câmera não mostrar o vizinho
SALAO, RODA, SOTAO = (0, 0, 832, 448), (1500, 0, 576, 416), (2750, 0, 512, 320)
TAM = (3262, 448)
FOSSO = (392, 100, 480)                                                # x0, x1 do vão da serra, e a linha em que a parede acaba
TRILHO = 286


def lixo(im, x0, y0, x1, y1, q, sem):
    """Serragem em montes baixos e folhas que o vento trouxe pela frente aberta."""
    r = random.Random(sem); n = b.ruido(sem, 6)
    for _ in range(q):
        x, y = r.randrange(x0, x1), r.randrange(y0, y1); rx, ry = r.randrange(9, 26), r.randrange(4, 9)
        for j in range(-ry, ry + 1):
            for i in range(-rx, rx + 1):
                d = (i / rx) ** 2 + (j / ry) ** 2 + (n(x + i, y + j) - .5) * .9
                if d < 1 and x0 <= x + i < x1 and y0 <= y + j < y1 and (d < .6 or (x + i * 3 + y + j) % 3):
                    im.putpixel((x + i, y + j), SERRAGEM[0 if j < -ry * .3 and i < 0 and d < .6 else 1 if d < .7 else 2])
    for _ in range(q * 5):
        x, y = r.randrange(x0, x1 - 4), r.randrange(y0, y1 - 3); k = r.choice(FOLHA); b.ret(im, x, y, 3, 1, k); b.ponto(im, x + 1, y - 1, k); b.ponto(im, x + 3, y + 1, FOLHA[2])


def furos(im, x0, y0, x1, y1, sem, q=2):
    """Tábuas que cederam: cada uma quebra em um ponto diferente, e a ponta que sobrou fica lascada e mais clara."""
    r = random.Random(sem)
    for _ in range(q):
        x, y = r.randrange(x0 + 10, x1 - 90), y0 + 13 * r.randrange(1, max(2, (y1 - y0) // 13 - 3)); fileiras = r.choice((2, 2, 3))
        for f in range(fileiras):
            a, z = x + r.randrange(-12, 14), x + r.randrange(30, 72)
            for j in range(13):
                e, d = a + r.randrange(0, 6), z - r.randrange(0, 7)
                for i in range(e, d):
                    im.putpixel((i, y + f * 13 + j), BREU)
                for i, k in ((e - 1, LINHA), (d, LINHA), (e - 2, PAU[1]), (d + 1, PAU[1])):
                    im.putpixel((i, y + f * 13 + j), k)
            for i in range(a, z):                                       # a trave que aparece embaixo
                if f == 0 and im.getpixel((i, y + 4)) == BREU:
                    im.putpixel((i, y + 5), VELHO[3]); im.putpixel((i, y + 6), VELHO[4])


def caixote():
    """Caixote vazio, com uma ripa solta. 44x38."""
    im = tela(44, 38); b.ret(im, 6, 10, 32, 24, BREU); t = tela(44, 38)
    for k, y in enumerate((14, 23, 32)):
        pau(t, 4, y + (k == 1), 40, y - (k == 1) * 2, 8, (PAU, VELHO)[k % 2], 501 + k)
    im.alpha_composite(contorno(t)); t = tela(44, 38); pau(t, 6, 36, 6, 8, 5, VELHO, 505); pau(t, 38, 36, 38, 9, 5, VELHO, 506); pau(t, 12, 9, 33, 4, 5, PAU, 507); im.alpha_composite(contorno(t)); return im


def salao():
    w, h = SALAO[2:]; im = salas.sala(w, h, "madeira", (116, 640), sem=31); P = it.PAREDE; [ru.tapar(im, x - 17, 26, 510 + x) for x in (116, 640)]
    im = ru.desbotar(im, .30, .92); furos(im, 30, P + 40, 370, h - 90, 5); furos(im, 500, P + 30, w - 30, h - 60, 6); lixo(im, 20, P + 18, 372, h - 22, 9, 7); lixo(im, 500, P + 18, w - 18, h - 22, 6, 8)
    x0, y0, x1 = FOSSO                                                  # o vão da serra corta o piso de cima a baixo
    for y in range(P + 2, h - 11):
        for x in range(x0 + int(2 * math.sin(y * .3)), x1 + int(2 * math.sin(y * .23 + 2))):
            f = (y - P) / (h - P); im.putpixel((x, y), LINHA if x < x0 + 3 or x > x1 - 4 else BREU)
    t = tela(w, h)
    for k, y in enumerate(range(P + 26, h - 30, 52)):                   # traves lá embaixo, no escuro
        pau(t, x0 + 3, y + 8, x1 - 3, y + 5 + k % 2 * 4, 7, ru.CARVAO, 310 + k)
    im.alpha_composite(contorno(t)); t = tela(w, h)
    for y in range(P + 4, h - 14, 1):                                   # beira de vigas dos dois lados
        pass
    pau(t, x0 - 3, P + 2, x0 - 4, h - 13, 8, VELHO, 321); pau(t, x1 + 3, P + 2, x1 + 4, h - 13, 8, VELHO, 322); im.alpha_composite(contorno(t)); t = tela(w, h)
    for y in (TRILHO - 13, TRILHO + 13):                                # trilhos do carrinho
        for a, z in ((60, x0 - 6), (x1 + 6, 640)):
            b.ret(t, a, y, z - a, 3, FERRO[1]); b.ret(t, a, y, z - a, 1, FERRO[0])
            for x in range(a, z, 34):
                b.ret(t, x, y - 1, 5, 5, FERRO[2])
    im.alpha_composite(contorno(t)); return im


def casa_da_roda():
    w, h = RODA[2:]; im = salas.sala(w, h, "pedra", (), sem=37); P, L = it.PAREDE, it.LADO; chao = v.limpar(it.pedra(w - 2 * L, h - P - 10, 41)); im.paste(it.tom(chao, .62, .62), (L, P)); im = ru.musgo(ru.desbotar(im, .35, .84), 43, .34)
    for x in range(L, w - L):
        for y in range(9):
            p = im.getpixel((x, P + y)); im.putpixel((x, P + y), tuple(int(k * .5) for k in p[:3]) + (255,))
    t = tela(w, h); b.ret(t, L, 236, w - 2 * L, 100, LINHA)              # a calha, funda, de parede a parede
    b.ret(t, L, 240, w - 2 * L, 92, c("#141c28")); im.alpha_composite(t); t = tela(w, h)
    pau(t, L, 235, w - L, 234, 8, VELHO, 331); pau(t, L, 338, w - L, 339, 8, VELHO, 332); im.alpha_composite(contorno(t)); return sem_saida(im)


def sem_saida(im):
    """Andar sem porta para fora: o piso ao lado cobre a soleira que a sala traz."""
    w, h = im.size; x = w // 2 - 28; im.paste(im.crop((x - 90, h - 37, x - 34, h - 11)), (x, h - 37)); im.paste(im.crop((x - 90, h - 13, x - 34, h)), (x, h - 13)); return im


def sotao():
    w, h = SOTAO[2:]; im = salas.sala(w, h, "madeira", (380,), sem=47); ru.tapar(im, 363, 26, 515); im = ru.desbotar(im, .22, .88); furos(im, 250, it.PAREDE + 60, w - 130, h - 40, 9, 1); lixo(im, 20, it.PAREDE + 20, w - 20, h - 24, 3, 11)
    # sem porta embaixo: a tábua fecha a saída que a sala traz
    px = w // 2; return sem_saida(im)


# ------------------------------------------------------------------ máquinas
def serra(q):
    """A lâmina, entre duas vigas que atravessam o vão. Quatro quadros de giro. 118x84."""
    im = tela(118, 84); t = tela(118, 84); pau(t, 2, 46, 116, 45, 9, VELHO, 340); im.alpha_composite(contorno(t)); t = tela(118, 84); cx, cy, g = 59, 40, q / 4 * TAU / 24 * 3
    for y in range(-33, 34):
        for x in range(-33, 34):
            d = math.hypot(x, y); a = math.atan2(y, x) + g; dente = 28.5 + 3.4 * ((a * 24 / TAU) % 1)
            if d < dente:
                k = FERRO[0 if -2.7 < math.atan2(y, x) < -1.6 and d > 10 else 1 if (d // 7) % 2 else 2]; raio = abs((a * 6 / TAU) % 1 - .5) < .06 and 8 < d < 24
                pt(t, cx + x, cy + y, FERRO[4] if d < 4 else FERRO[3] if d < 7 or raio else c("#8a4a34") if (int(x * 7 + y * 5) % 23 < 3 and d > 14) else k)
    im.alpha_composite(contorno(t)); t = tela(118, 84); pau(t, 2, 64, 116, 63, 13, VELHO, 341); b.ret(t, 48, 58, 22, 9, FERRO[2]); b.ret(t, 48, 58, 22, 1, FERRO[0]); im.alpha_composite(contorno(t)); return im


def carrinho():
    """A tora presa no carrinho, comprida o bastante para atravessar o vão. 156x54."""
    im = tela(156, 54); t = tela(156, 54)
    for x in (24, 60, 98, 132):
        elipse(t, x, 45, 7, 6.4, lambda i, j, e: FERRO[1 if e > .6 else 3 if e > .25 else 0])
    pau(t, 6, 38, 150, 38, 9, VELHO, 351); im.alpha_composite(contorno(t)); t = tela(156, 54); pau(t, 8, 20, 142, 21, 27, PAU, 352, .8)
    n = b.ruido(35, 5)
    for x in range(10, 142):                                            # a casca saiu em cima: é por ali que se anda
        for y in range(9, 21 + int(3 * n(x, 4))):
            if n(x * .4, y * 2) > .3:
                pt(t, x, y, CLARO[0 if y < 12 else 1 if n(x * .3, y * 3) > .46 else 2])
    ov.tora(t, 145, 20, 9, 7)
    for y in range(-9, 10):
        for x in range(-6, 1):
            pass
    im.alpha_composite(contorno(t)); t = tela(156, 54)
    for x in (30, 112):                                                 # os grampos que seguram a tora
        b.ret(t, x, 6, 4, 30, FERRO[2]); b.ret(t, x, 6, 1, 30, FERRO[0]); b.ret(t, x - 3, 5, 10, 4, FERRO[1])
    im.alpha_composite(contorno(t)); return im


def alavanca(baixa=False):
    im = tela(34, 50); t = tela(34, 50); pau(t, 8, 46, 26, 46, 7, VELHO, 361); pau(t, 11, 44, 12, 28, 7, VELHO, 362); pau(t, 23, 44, 22, 28, 7, VELHO, 363); im.alpha_composite(contorno(t)); t = tela(34, 50)
    ax, ay = (30, 12) if baixa else (6, 6); pau(t, 17, 36, ax, ay, 4, FERRO, 364); elipse(t, ax, ay, 4, 4, lambda i, j, e: VINHO[0 if i + j < ax + ay - 2 else 1 if e < .7 else 2]); b.ret(t, 14, 33, 7, 5, FERRO[2]); im.alpha_composite(contorno(t)); return im


def roda_dagua(q):
    """A roda de cubos, vista de lado, meio dentro da calha. Oito quadros. 150x150."""
    im = tela(150, 150); cx, cy, g = 75, 74, q / 8 * TAU / 12; t = tela(150, 150)
    for k in range(12):
        a = g + k / 12 * TAU; x, y = cx + 58 * math.cos(a), cy + 58 * math.sin(a); u = a + math.pi / 2; pau(t, x - 9 * math.cos(u) + 6 * math.cos(a), y - 9 * math.sin(u) + 6 * math.sin(a), x + 8 * math.cos(u) - 3 * math.cos(a), y + 8 * math.sin(u) - 3 * math.sin(a), 6, VELHO, 371 + k)
    im.alpha_composite(contorno(t)); t = tela(150, 150); n = b.ruido(37, 5)
    for y in range(150):
        for x in range(150):
            d = math.hypot(x - cx, y - cy)
            if 45 < d < 55:
                a = math.atan2(y - cy, x - cx); emenda = abs(((a - g) * 6 / TAU) % 1 - .5) < .02; pt(t, x, y, VELHO[4] if emenda else VELHO[max(0, min(3, int(1.2 + (x + y - 150) / 60 + (n(x, y) - .5) * 1.8 + (d > 52))))])
    im.alpha_composite(contorno(t)); t = tela(150, 150)
    for k in range(3):
        a = g + k / 6 * TAU; pau(t, cx - 50 * math.cos(a), cy - 50 * math.sin(a), cx + 50 * math.cos(a), cy + 50 * math.sin(a), 7, VELHO, 391 + k)
    im.alpha_composite(contorno(t)); t = tela(150, 150); elipse(t, cx, cy, 11, 11, lambda i, j, e: PAU[1 if i + j < cx + cy - 6 else 2 if e < .7 else 3]); elipse(t, cx, cy, 4, 4, lambda i, j, e: FERRO[1]); im.alpha_composite(contorno(t))
    r = random.Random(3)
    for k in range(5):                                                  # limo nos cubos
        a = g + (k * 2.4) % 12 / 12 * TAU
        for _ in range(14):
            x, y = cx + r.uniform(52, 63) * math.cos(a + r.uniform(-.12, .12)), cy + r.uniform(52, 63) * math.sin(a + r.uniform(-.12, .12))
            if im.getpixel((int(x), int(y)))[3]:
                pt(im, x, y, ru.MUSGO[r.randrange(1, 3)])
    return im


def calha(q, cheia=True):
    """A água que corre na calha. Seca, sobra só um fio. 548x92."""
    im = tela(548, 92); n, n2 = b.ruido(381, 12), b.ruido(382, 4)
    for y in range(92):
        for x in range(548):
            X = x - q * 14; onda = math.sin(X * .06 + y * .5 + 6 * n(X, y * 2)); borda = min(y, 91 - y)
            if cheia:
                k = 2.4 - onda * .6 + (n2(X * .4, y * 1.6) - .5) + (.8 if borda < 6 else 0); im.putpixel((x, y), AGUA[0 if onda > .9 and n2(X * .2, y * 2) > .5 else max(1, min(4, int(k)))])
            elif abs(y - 60 - 5 * math.sin(x / 40)) < 4 + 5 * n(x, 3):
                im.putpixel((x, y), AGUA[3 if onda < .5 else 2])
    return im


def comporta(aberta=False):
    """Tábua que corre em dois esteios, com um eixo de manivela em cima. 70x96."""
    im = tela(70, 96); t = tela(70, 96); pau(t, 9, 94, 9, 10, 9, VELHO, 401); pau(t, 61, 94, 61, 10, 9, VELHO, 402); pau(t, 3, 12, 67, 11, 9, VELHO, 403); im.alpha_composite(contorno(t)); t = tela(70, 96); y0 = 18 if aberta else 46
    for k in range(4):
        pau(t, 15, y0 + 6 + k * 11, 55, y0 + 5 + k * 11 + k % 2, 11, PAU, 404 + k)
    im.alpha_composite(contorno(t)); t = tela(70, 96); pau(t, 24, 16, 24, y0 + 4, 3, FERRO, 411); pau(t, 46, 16, 46, y0 + 4, 3, FERRO, 412); elipse(t, 35, 12, 6, 6, lambda i, j, e: FERRO[0 if e > .6 else 4]); im.alpha_composite(contorno(t))
    if aberta:
        t = tela(70, 96); pau(t, 35, 12, 50, 3, 4, FERRO, 413); pau(t, 50, 3, 51, 10, 4, CLARO, 414); im.alpha_composite(contorno(t))
    return im


def manivela():
    t = tela(20, 18); pau(t, 3, 14, 11, 6, 3, FERRO, 421); pau(t, 11, 6, 17, 9, 3, CLARO, 422); return contorno(t)


# ------------------------------------------------------------------ gente que passou por aqui
def casaco():
    """Casaco de gente grande, em um prego, com o papel saindo do bolso. 40x58."""
    im = tela(40, 58); t = tela(40, 58); n = b.ruido(43, 5); COR = [c(x) for x in ("#7d8a74", "#5b6a5c", "#434e48", "#303838", "#22272c")]
    for y in range(8, 54):
        f = (y - 8) / 46; la = 7 + 9 * min(1, f * 3.4) + 2 * f + (n(1, y) - .5) * 2; cx = 20 + 1.4 * math.sin(f * 3)
        for x in range(int(cx - la), int(cx + la)):
            u = (x - cx) / la; prega = .8 * math.sin(u * 7 + f * 2 + 3 * n(x * .2, y * .1)); pt(t, x, y, COR[max(0, min(4, int(1.5 + u * 1.2 + prega + (n(x, y) - .5) * .8)))])
    for y in range(12, 52):
        pt(t, 20 + int(1.4 * math.sin(y / 14)), y, COR[4])
    im.alpha_composite(contorno(t)); t = tela(40, 58); pau(t, 8, 15, 5, 44, 7, COR, 431); pau(t, 32, 15, 35, 43, 7, COR, 432); im.alpha_composite(contorno(t))
    b.ret(im, 25, 34, 8, 2, COR[4]); b.ret(im, 27, 30, 5, 5, CERA[0]); b.ret(im, 28, 32, 3, 1, CERA[2]); b.ret(im, 19, 4, 3, 5, FERRO[1]); return im


def saco_de_dormir():
    im = tela(92, 44); t = tela(92, 44); n = b.ruido(47, 5)
    for y in range(8, 40):
        la = 40 - max(0, 14 - y) * .8 + (n(y, 2) - .5) * 4
        for x in range(int(46 - la), int(46 + la)):
            k = 1 + (y - 8) / 18 + .9 * math.sin(x * .22 + n(x * .3, y * .3) * 5) * .6 + (n(x, y) - .5); pt(t, x, y, (VINHO if (x // 9 + y // 8) % 2 else PANO)[max(0, min(3, int(k)))])
    im.alpha_composite(contorno(t)); t = tela(92, 44)
    for y in range(6, 24):
        for x in range(4, 27):
            if ((x - 15) / 12) ** 2 + ((y - 15) / 9) ** 2 < 1:
                pt(t, x, y, CERA[0 if x + y < 26 else 1 if x + y < 36 else 2])
    im.alpha_composite(contorno(t)); return im


def mapa_na_parede():
    """O mapa do pai: a mata, pedras em pé ligadas por um fio vermelho, e um xis na capela. 84x58."""
    im = tela(84, 58); t = tela(84, 58); n = b.ruido(51, 6)
    for y in range(3, 55):
        for x in range(3 + int(2 * n(2, y)), 81 - int(2 * n(9, y))):
            k = c("#dcc898") if n(x, y) < .62 else c("#c6ae7c"); mata = n(x * .8 + 30, y * .8) > .60 and x < 60; rio = abs(x - 62 - 5 * math.sin(y / 9)) < 1.4; pt(t, x, y, c("#7f9068") if mata and (x + y) % 2 else c("#7c98a0") if rio else k)
    im.alpha_composite(contorno(t)); P = [(70, 46), (56, 41), (47, 32), (35, 30), (27, 20), (16, 14)]
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        for i in range(24):
            pt(im, x0 + (x1 - x0) * i / 24, y0 + (y1 - y0) * i / 24 + 1.5 * math.sin(i / 24 * math.pi), VINHO[0])
    for x, y in P[1:-1]:
        b.ret(im, x - 1, y - 4, 3, 5, PEDRA[1]); b.ret(im, x - 1, y - 4, 1, 5, PEDRA[0])
    for i in range(-3, 4):
        pt(im, 16 + i, 14 + i, VINHO[1]); pt(im, 16 + i, 14 - i, VINHO[1])
    for x, y in ((5, 5), (78, 5), (6, 52), (77, 51)):
        b.ret(im, x, y, 2, 2, FERRO[0])
    return im


def mesa_do_pai():
    """Caixote que virou mesa: caneca, toco de vela, lápis e folhas presas com uma pedra. 72x54."""
    im = tela(72, 54); t = tela(72, 54)
    for k, x in enumerate(range(9, 66, 11)):
        pau(t, x, 50, x + k % 2, 24, 11, (PAU, VELHO)[k % 2], 441 + k)
    im.alpha_composite(contorno(t)); t = tela(72, 54); pau(t, 2, 20, 70, 19, 14, VELHO, 451, .5); im.alpha_composite(contorno(t)); t = tela(72, 54)
    for x, y, w, h in ((22, 13, 17, 11), (30, 10, 18, 12)):
        b.ret(t, x, y, w, h, CERA[0]); [b.ret(t, x + 2, y + 2 + i * 2, w - 5 - i * 3 % 5, 1, CERA[2]) for i in range((h - 3) // 2)]
    elipse(t, 47, 13, 5, 4, lambda i, j, e: PEDRA[0 if i + j < 58 else 1]); salas.caneca(t, 58, 18); b.ret(t, 12, 15, 4, 5, CERA[1]); b.ret(t, 13, 13, 1, 2, LINHA); b.ret(t, 24, 25, 11, 2, c("#c8963c")); im.alpha_composite(contorno(t)); return im


def bancada():
    """Bancada de ferramentas, com a gaveta aberta. 96x62."""
    im = tela(96, 62); t = tela(96, 62); pau(t, 8, 58, 9, 26, 8, VELHO, 461); pau(t, 88, 58, 87, 26, 8, VELHO, 462); pau(t, 10, 48, 86, 49, 6, VELHO, 463); im.alpha_composite(contorno(t)); t = tela(96, 62); b.ret(t, 34, 28, 32, 13, BREU); pau(t, 32, 39, 68, 39, 9, PAU, 464); b.ret(t, 48, 38, 5, 2, FERRO[0]); im.alpha_composite(contorno(t)); t = tela(96, 62); pau(t, 2, 22, 94, 21, 13, PAU, 465, .6); im.alpha_composite(contorno(t)); t = tela(96, 62)
    pau(t, 14, 18, 30, 11, 3, CLARO, 466); b.ret(t, 28, 7, 8, 6, FERRO[1]); b.ret(t, 28, 7, 8, 1, FERRO[0]); b.ret(t, 52, 16, 22, 3, FERRO[1]); pau(t, 74, 17, 82, 15, 4, PAU, 467)
    for x in range(52, 74, 3):
        pt(t, x, 19, FERRO[0])
    im.alpha_composite(contorno(t)); return im


def tabuas():
    """Pilha de tábuas serradas, a de cima torta. 104x48."""
    im = tela(104, 48)
    for k in range(5):
        t = tela(104, 48); pau(t, 5 + k * 3 % 7, 42 - k * 7, 98 - k * 5 % 9, 42 - k * 7 + (k == 4) * 4, 7, (PAU, CLARO, VELHO)[k % 3], 471 + k); im.alpha_composite(contorno(t))
    return im


def escada_de_mao():
    im = tela(34, 104); t = tela(34, 104); pau(t, 6, 102, 9, 3, 5, VELHO, 481); pau(t, 28, 102, 26, 3, 5, VELHO, 482)
    for k in range(8):
        pau(t, 7 + k * .3, 94 - k * 12, 27 - k * .2, 93 - k * 12 + (k == 4) * 3, 4, CLARO if k % 3 else VELHO, 483 + k)
    return contorno(t) if im else im


def alcapao(sobe=False):
    """Boca no assoalho, com a ponta de uma escada. 56x44."""
    im = tela(56, 44); b.ret(im, 3, 4, 50, 38, LINHA); b.ret(im, 6, 8, 44, 32, BREU); t = tela(56, 44); pau(t, 4, 5, 52, 5, 6, VELHO, 491); pau(t, 4, 5, 4, 41, 6, VELHO, 492); pau(t, 52, 5, 52, 41, 6, VELHO, 493); im.alpha_composite(contorno(t)); t = tela(56, 44)
    pau(t, 17, 40, 18, 10, 4, CLARO, 494); pau(t, 38, 40, 37, 10, 4, CLARO, 495); [pau(t, 18, y, 37, y, 3, CLARO, 496 + y) for y in (16, 25, 34)]; im.alpha_composite(contorno(t)); return im


def corda_na_janela():
    t = tela(26, 40)
    for y in range(4, 38):
        x = 12 + 2.4 * math.sin(y / 7); b.ret(t, int(x), y, 3, 1, PANO[0 if y % 4 < 2 else 2])
    elipse(t, 13, 5, 6, 4, lambda i, j, e: PANO[1] if e > .4 else None); return contorno(t)


def caderno_do_pai():
    """O caderno do pai aberto: uma letra só, apertada, e o desenho das pedras em pé até o xis da capela. 330x190."""
    import coreto
    TINTA, CLARA, SOMBRA = c("#3a364a"), c("#c4baa4"), c("#8f8574"); im = coreto.caderno(); px = im.load(); r = random.Random(8); n = b.ruido(12, 14)
    for y in range(16, 176):
        for x in (*range(18, 158), *range(172, 312)):
            px[x, y] = c("#dac498") if n(x, y) > .62 else c("#ecdcb6")
    for lado, x0, x1 in ((0, 26, 152), (1, 178, 304)):
        for k in range(12):
            y = 32 + k * 12
            if lado == 0 or k < 5:
                for x in range(x0, x1):
                    if r.random() < .93:
                        px[x, y + 2] = c("#c4aa7e")
            if lado == 1 and k > 3 or lado == 0 and k == 5:
                continue
            x, fim = x0 + r.randrange(0, 5), x1 - r.randrange(4, 50)
            while x < fim:
                for _ in range(r.randrange(2, 7)):
                    for j in range(r.choice((1, 1, 2, 3))):
                        px[x - j // 2, y - j] = TINTA
                    x += 2
                x += r.randrange(3, 6)
    P = [(188, 164), (209, 154), (231, 149), (251, 137), (272, 130), (293, 113)]
    for (x0, y0), (x1, y1) in zip(P, P[1:]):                            # o caminho, a traço de lápis
        for i in range(22):
            if i % 5 < 3:
                px[int(x0 + (x1 - x0) * i / 22), int(y0 + (y1 - y0) * i / 22 + 1.6 * math.sin(i / 7))] = VINHO[1]
    for i, (x, y) in enumerate(P[:-1]):                                 # cada pedra com a sua largura, tombo e rachadura
        la, al, tomba = (4, 5, 4, 5, 4)[i], (17, 14, 19, 15, 18)[i], (-.10, .06, .02, .14, -.05)[i]
        for j in range(al + 1):
            t = la - max(0, j - al + 3) ** 2 * .45 + (n(i * 9, j * 3) - .5) * 1.2; cx = x + tomba * j
            for u in range(int(cx - t), int(cx + t) + 1):
                borda = u <= int(cx - t) or u >= int(cx + t) or j in (0, al); px[u, y - j] = TINTA if borda else SOMBRA if u > cx + t * .25 else CLARA
        for j in range(4, 9):
            px[int(x - 1 + tomba * j + (j % 3 == 0)), y - j - i % 3] = TINTA
        for u in (-la - 2, -la - 1, la + 1, la + 3):                    # capim no pé
            px[x + u, y] = TINTA; px[x + u + (u > 0), y - 1 - (u % 2)] = TINTA
    x, y = P[-1]
    for i in range(-5, 6):
        for q in (0, 1):
            px[x + i + q, y + i] = px[x + i + q, y - i] = VINHO[1]
    return im


PECAS = {**{f"serra_{q}": (lambda q=q: serra(q)) for q in range(4)}, **{f"roda_dagua_{q}": (lambda q=q: roda_dagua(q)) for q in range(8)}, **{f"calha_cheia_{q}": (lambda q=q: calha(q)) for q in range(4)}, "calha_seca": lambda: calha(0, False),
         "carrinho": carrinho, "alavanca": alavanca, "alavanca_baixa": lambda: alavanca(True), "comporta": comporta, "comporta_aberta": lambda: comporta(True), "chao_manivela": manivela, "vazio": lambda: tela(4, 4), "casaco": casaco, "saco_de_dormir": saco_de_dormir, "mapa_na_parede": mapa_na_parede,
         "mesa_do_pai": mesa_do_pai, "bancada": bancada, "tabuas": tabuas, "toras": ov.toras, "escada_de_mao": escada_de_mao, "alcapao": alcapao, "corda_na_janela": corda_na_janela, "caixote": caixote}
S, R, T = SALAO[0], RODA[0], SOTAO[0]
OBJETOS = [("serra", S + 436, 232), ("bancada", S + 232, 118), ("tabuas", S + 92, 210), ("toras", S + 70, 404), ("toras", S + 584, 408), ("tabuas", S + 700, 210), ("caixote", S + 336, 126), ("caixote", S + 780, 420), ("caixote", S + 746, 426), ("casaco", S + 566, 84), ("escada_de_mao", S + 770, 128), ("alcapao", S + 316, 408),
           ("comporta", R + 96, 246), ("roda_dagua", R + 330, 330), ("caixote", R + 500, 128), ("toras", R + 60, 136), ("alcapao", R + 280, 150), ("mesa_do_pai", T + 214, 132), ("saco_de_dormir", T + 92, 164), ("mapa_na_parede", T + 212, 74), ("caixote", T + 462, 118), ("alcapao", T + 420, 262)]
MARCAS = [("entrada", S + 416 - 200, 424), ("alcapao_salao", S + 316, 392), ("alcapao_roda", R + 280, 138), ("escada_salao", S + 770, 134), ("alcapao_sotao", T + 420, 246), ("alavanca", S + 352, 150), ("carrinho", S + 236, TRILHO + 22), ("carrinho_fim", S + 436, TRILHO + 22), ("vao", S + 436, (it.PAREDE + 448) // 2), ("comporta", R + 96, 252), ("calha", R + 288, 286), ("manivela", S + 150, 330),
          ("janela", T + 380, 96), ("fera", S + 150, 356), ("fera", S + 640, 330), ("fera", S + 690, 270)]


def solidos():
    """Paredes de cada andar, e a calha."""
    o = []
    for x, y, w, h in (SALAO, RODA, SOTAO):
        o += [(x, y, w, it.PAREDE + 2), (x, y, 14, h), (x + w - 14, y, 14, h), (x, y + h - 12, w, 12)]
    return o + [(RODA[0], 236, RODA[2], 104)]


def fundo():
    im = Image.new("RGBA", TAM, LINHA)
    for f, (x, y, _, _) in ((salao, SALAO), (casa_da_roda, RODA), (sotao, SOTAO)):
        im.paste(f(), (x, y))
    # a entrada fica à esquerda do meio: a soleira do modelo cairia no vão
    s = ru.desbotar(salas.sala(200, 200, "madeira", (), sem=31), .30, .92).crop((74, 164, 126, 200)); im.paste(im.crop((60, 436, 112, 448)), (SALAO[2] // 2 - 26, 436)); im.paste(s, (216 - 26, 448 - 36)); return im


def exportar(pasta, dados):
    os.makedirs(pasta, exist_ok=True); im = fundo(); im.save(f"{pasta}/serraria_fundo.png"); [f().save(f"{pasta}/{n}.png") for n, f in PECAS.items()]
    lista = lambda q: [{"name": n, "x": x, "baseY": y} for n, x, y in q]
    json.dump({"name": "serraria", "width": TAM[0], "height": TAM[1], "solids": [dict(zip(("x", "y", "width", "height"), k)) for k in solidos()], "objects": lista(OBJETOS), "marks": lista(MARCAS)}, open(dados, "w")); return im


def previa(pasta, saida):
    im = Image.open(f"{pasta}/serraria_fundo.png").convert("RGBA"); im.alpha_composite(Image.open(f"{pasta}/calha_cheia_0.png"), (RODA[0] + 14, 240))
    for n, x, y in sorted(OBJETOS + [("carrinho", SALAO[0] + 236, TRILHO + 22), ("alavanca", SALAO[0] + 352, 150)], key=lambda o: (o[0] != "alcapao", o[2])):
        q = Image.open(f"{pasta}/{n + ('_0' if n in ('serra', 'roda_dagua') else '')}.png"); im.alpha_composite(q, (x - q.width // 2, max(0, y - q.height + 4)))
    W = Image.new("RGBA", (1664, 900), LINHA); W.paste(im.crop((0, 0, 832, 448)).resize((1664, 896), 0), (0, 0)); W.convert("RGB").save(saida)
    W = Image.new("RGBA", (1120, 420), LINHA); W.paste(im.crop((1500, 0, 2076, 416)), (0, 0)); W.paste(im.crop((2750, 0, 3262, 320)), (596, 0)); W.resize((1680, 630), 0).convert("RGB").save(saida.replace(".png", "_b.png"))


if __name__ == "__main__":
    exportar(sys.argv[1], sys.argv[1] + "/serraria.json"); previa(sys.argv[1], sys.argv[2])
