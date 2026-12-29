"""As coisas que só existem no Bosque Dourado: o riacho e o que as pessoas deixaram em volta dele.

Mesmo traço de ruinas.py. FICHAS entra na lista de lá, com as mesmas colunas: desenho, quadros, colisões, onde cobre o herói e luz.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import agua  # noqa: E402
import objetos_vila as ov  # noqa: E402
import ruinas as ru  # noqa: E402
import vegetacao as veg  # noqa: E402
import vila as v  # noqa: E402
import vila_casas as vc  # noqa: E402
from ruinas import BREU, CARVAO, CLARO, FERRO, FOGO, LINHA, MUSGO, PALHA, PAU, PEDRA, VELHO, b, c, contorno, elipse, pau, pt, tela  # noqa: E402

CASCA = [c(x) for x in ("#9a7350", "#7a573f", "#5e4335", "#46322d", "#2f2226")]
CERNE = [c(x) for x in ("#e0b67c", "#c2925a", "#9c6f45", "#6e4b36")]
TERRA = [c(x) for x in ("#9a7a58", "#7c5f48", "#5f483b", "#473530", "#332729")]
CHAPEU = [c(x) for x in ("#e8b070", "#c47a48", "#8c4c38")]


def cogumelo(im, x, y, r_=4):
    b.ret(im, x - 1, y - 3, 3, 4, c("#e6d8bc")); elipse(im, x, y - 4, r_, r_ * .62, lambda i, j, e: CHAPEU[0 if i + j < x + y - 6 else 1 if j < y - 3 else 2])


def tronco_gigante():
    """Uma árvore que caiu há muito tempo, oca no meio: a trilha passa por dentro. 336x132."""
    w, h, base = 336, 132, 122; im = tela(w, h); t = tela(w, h); n, f, q = b.ruido(711, 9), b.ruido(712, 3), b.ruido(713, 22); cx = 172
    ponta = lambda x: 44 * (1 - math.sqrt(max(0, 1 - max(0, (40 - x) / 26, (x - 292) / 30) ** 2)))          # as duas pontas arredondam
    topo = lambda x: 26 + 5 * math.sin(x / 41) + (n(x, 3) - .5) * 8 - max(0, x - 262) * .10 + ponta(x) + (f(x * 2, 5) * 9 if x < 40 else 0)
    pe = lambda x: base - 3 + (n(x, 90) - .5) * 5 - ponta(x) * .55 - (f(x * 2, 50) * 5 if x < 34 else 0)
    for x in range(14, 322):
        a, z = topo(x), pe(x)
        for y in range(int(a), int(z)):
            k = (y - a) / (z - a); veio = math.sin((y + 6 * n(x / 3, y)) * .52 + 3 * q(x, y)); g = f(x / 3.2, y)
            tom = 0 if k < .10 else 1 if k < .36 else 2 if k < .72 else 3
            if veio > .72 or g > .80:
                tom += 1
            elif veio < -.80 and tom:
                tom -= 1
            pt(t, x, y, CASCA[min(4, tom)])
    for x0, y0, x1, y1, e_, z in ((300, 58, 332, 22, 17, 1), (304, 84, 334, 70, 15, 2), (300, 106, 333, 118, 16, 3), (296, 50, 312, 14, 12, 4)):      # raízes no ar
        pau(t, x0, y0, x1, y1, e_, CASCA, 720 + z, 3, .62)
    im.alpha_composite(contorno(t))
    for x, y, r_ in ((92, 70, 9), (244, 62, 8), (272, 92, 6)):                  # nós da madeira
        elipse(im, x, y, r_, r_ * .8, lambda i, j, e: CASCA[4] if e > .62 or e < .16 else CASCA[2])
    a0, alto = 31, 76                                                           # o oco: boca torta, com a beira do cerne clara
    boca = lambda y: a0 * math.sqrt(max(0, 1 - max(0, (base - alto + 34 - y) / 34) ** 2)) + (n(y, 40) - .5) * 5
    for y in range(base - alto, base - 1):
        m_ = boca(y)
        for x in range(int(cx - m_ - 5), int(cx + m_ + 6)):
            d = m_ - abs(x - cx)
            if d < -4:
                pt(im, x, y, LINHA)
            elif d < 0:
                pt(im, x, y, CERNE[0 if x < cx and y < base - 30 else 1 if d > -3 else 2])
            elif d < 1.5:
                pt(im, x, y, LINHA)
            else:                                                               # lá dentro, a luz do outro lado bate no chão
                fundo = (y - (base - alto)) / alto; luz = fundo > .80 and abs(x - cx) < 9 + (fundo - .8) * 60
                pt(im, x, y, TERRA[2 if luz and (x + y) % 3 else 3] if luz else CARVAO[3] if d < 6 or f(x, y * 2) > .7 else BREU)
    ru.musgo(im, 714, .34, .9)
    for x in range(20, 318):                                                    # musgo grosso e folhas em cima
        a = next((y for y in range(h) if im.getpixel((x, y))[3]), None)
        if a is not None and q(x, 60) > .40:
            for j in range(1, int(3 + 9 * n(x, 77))):
                pt(im, x, a + j, MUSGO[0 if j < 3 else 1 if j < 6 else 2])
    s = tela(w, h)
    for x, y, r_ in ((58, 108, 5), (68, 114, 4), (49, 115, 3), (226, 112, 5), (237, 117, 4), (118, 47, 4), (126, 50, 3), (286, 116, 4)):
        cogumelo(s, x, y, r_)
    im.alpha_composite(contorno(s)); return im, base


def fumaca(im, x0, y0, k, alto, sem, forca=130):
    """Rolos finos que sobem, abrem e somem. Oito quadros sem emenda."""
    for i in range(6):
        o = tela(im.width, im.height)
        t = ((i + k / 8) / 6) % 1; r_ = 3 + t * 9; x = x0 + math.sin(t * 5 + sem + i) * (2 + t * 6) + t * 8; y = y0 - t * alto; a = int(forca * (1 - t) ** .8)
        elipse(o, x, y, r_, r_ * .8, lambda u, z, e, a=a, x=x, y=y: ((226, 218, 210) if u + z < x + y - 2 else (178, 168, 170)) + (a if e < .7 or (u + z) % 2 else 0,)); im.alpha_composite(o)


def carvoeira(k):
    """Monte de lenha coberto de terra, queimando devagar por dentro. É assim que se faz carvão. 132x150."""
    w, h, base = 132, 150, 140; im = tela(w, h); t = tela(w, h); n, f = b.ruido(731, 7), b.ruido(732, 2.6)
    for i in range(13):                                                         # pontas da lenha embaixo
        x = 14 + i * 8.7; ov.tora(t, x, base - 6 - 5 * math.sin(i / 12 * math.pi) + (i % 2), 5.6, 740 + i)
    im.alpha_composite(contorno(t)); t = tela(w, h)
    for y in range(62, base - 8):
        g = (y - 62) / (base - 70); mw = 57 * math.sqrt(max(0, 1 - (1 - g) ** 2.1)) + (n(3, y) - .5) * 4
        for x in range(int(66 - mw), int(66 + mw) + 1):
            u = (x - 66) / (mw + .1); d = u * .55 + (g - .5) * .75 + (n(x, y) - .5) * .5
            pt(t, x, y, TERRA[0 if d < -.42 else 1 if d < .02 else 2 if d < .42 else 3])
            if f(x, y) > .80:
                pt(t, x, y, TERRA[3 if d < .3 else 4])
    im.alpha_composite(contorno(t))
    for x, y, r_ in ((36, 96, 9), (88, 84, 10), (58, 74, 7), (103, 112, 8), (24, 120, 6), (72, 104, 6)):       # torrões com grama
        elipse(im, x, y, r_, r_ * .55, lambda i, j, e, x=x, y=y: MUSGO[1 if i + j < x + y else 2] if e < .75 or (i + j) % 2 else None)
    for i, (x, y) in enumerate(((44, 112), (90, 116), (66, 90))):               # respiros, com brasa
        elipse(im, x, y, 4, 3, lambda i_, j, e: LINHA if e > .55 else FOGO[2] if (k + i) % 4 else FOGO[1])
    t = tela(w, h); pau(t, 108, base + 1, 122, base - 58, 4, PAU, 751); b.ret(t, 103, base - 5, 11, 10, FERRO[1]); b.ret(t, 103, base - 5, 11, 2, FERRO[0]); im.alpha_composite(contorno(t))
    fumaca(im, 65, 62, k, 54, 1); fumaca(im, 60, 58, (k + 4) % 8, 40, 4, 80); return im, base


def cabana_carvao():
    """Cabana de um cômodo de quem vigia o fogo: pequena, preta de fumaça, com a lenha empilhada do lado."""
    q, base = vc.empena(122, 74, 74, "ocre", "madeira", 141); q = ru.desbotar(q, .22, .90); vc.por_porta(q, 98, base, (126, 92, 66)); w0 = q.width; im = tela(w0 + 46, q.height); t = tela(im.width, im.height)
    b.ret(t, w0 - 4, base - 46, 42, 46, BREU)
    for l in range(5):
        for i in range(4):
            ov.tora(t, w0 + 2 + i * 10 + (l % 2) * 3 - 1, base - 6 - l * 9, 5.2, 760 + l * 5 + i)
    pau(t, w0 + 40, base + 1, w0 + 40, base - 58, 5, PAU, 771); pau(t, w0 - 10, base - 62, w0 + 46, base - 50, 7, VELHO, 772); im.alpha_composite(contorno(t)); im.alpha_composite(q)
    t = tela(im.width, im.height); x, y = 28, base - 66; b.ret(t, x, y, 36, 30, PAU[3]); b.ret(t, x + 3, y + 3, 30, 24, c("#33405a")); b.ret(t, x + 4, y + 4, 12, 9, c("#5d7391")); b.ret(t, x + 17, y + 3, 2, 24, PAU[2]); b.ret(t, x + 3, y + 14, 30, 2, PAU[2]); im.alpha_composite(contorno(t))
    t = tela(im.width, im.height); b.ret(t, x - 3, y + 31, 42, 5, PAU[1]); im.alpha_composite(contorno(t)); s = tela(im.width, im.height)
    for i, k in ((x + 4, "#d8a040"), (x + 13, "#c86a48"), (x + 23, "#d8a040"), (x + 31, "#e8d0a0")):               # flores no peitoril
        b.ret(s, i, y + 28, 2, 4, MUSGO[1]); elipse(s, i + 1, y + 26, 2.6, 2.4, lambda u, z, e, k=k: c(k))
    im.alpha_composite(contorno(s)); return ru.musgo(im, 773, .22), base


def cabana_noite():
    """Só o vidro aceso, para a noite."""
    im, base = cabana_carvao(); o = tela(im.width, im.height); x, y = 28, base - 66
    for j in range(3, 27):
        for i in range(3, 33):
            if not (17 <= i < 19 or 14 <= j < 16):
                o.putpixel((x + i, y + j), (255, 206, 120, 235) if i + j < 30 else (240, 160, 78, 235))
    return o, base


def posto_caca():
    """Plataforma alta de caçador, com escada na frente. 112x190."""
    w, h, base = 112, 190, 180; im = tela(w, h); t = tela(w, h)
    for x0, x1, z in ((30, 34, 1), (84, 80, 2)):                                # pernas de trás
        pau(t, x0, base - 14, x1, 74, 6, VELHO, 780 + z)
    pau(t, 22, base - 40, 92, 104, 5, VELHO, 783); pau(t, 92, base - 40, 22, 104, 5, VELHO, 784); im.alpha_composite(contorno(t)); t = tela(w, h)
    pau(t, 16, base, 22, 24, 8, PAU, 785); pau(t, 97, base, 91, 24, 8, PAU, 786); im.alpha_composite(contorno(t)); t = tela(w, h)
    b.ret(t, 20, 46, 73, 34, BREU); im.alpha_composite(t); t = tela(w, h)
    for i, y in enumerate((66, 76, 86)):                                       # parapeito
        pau(t, 14, y + i % 2, 99, y, 9, (PAU, VELHO)[i % 2], 787 + i)
    for i in range(9):
        pau(t, 10 + i * 11.5, 98, 11 + i * 11.5, 91, 11, CLARO if i % 3 else PAU, 792 + i)
    im.alpha_composite(contorno(t)); t = tela(w, h)
    for l in range(5):                                                         # telhado de palha
        for x in range(4 + (4 - l) * 5, 109 - (4 - l) * 5):
            for j in range(9):
                y = 14 + l * 7 + j + int(3 * abs(x - 56) / 56); z = (x * 7 + l * 13) % 5
                pt(t, x, y, PALHA[1 if z < 2 and j < 5 else 2 if j < 7 else 3])
    im.alpha_composite(contorno(t)); t = tela(w, h)
    pau(t, 45, base + 3, 47, 92, 5, CLARO, 811); pau(t, 67, base + 3, 65, 92, 5, CLARO, 812)
    for i, y in enumerate(range(102, base, 12)):
        pau(t, 44, y, 69, y + (i % 3 == 1), 4, PAU, 813 + i)
    im.alpha_composite(contorno(t)); return ru.musgo(im, 830, .20, .8), base


def ponte_riacho():
    q = agua.ponte(104); return q, 104


def ponte_caida():
    """A trilha acabava aqui: duas pontas de ponte, e o meio que a água levou. 158x74."""
    im = tela(158, 74); t = tela(158, 74)
    for y in (18, 54):
        pau(t, 2, y, 48, y + 3, 7, VELHO, 841 + y); pau(t, 156, y, 118, y + 5, 7, VELHO, 842 + y)
    im.alpha_composite(contorno(t)); t = tela(158, 74)
    for i, x in enumerate((8, 18, 28, 38, 49)):
        pau(t, x, 12 + (i == 4) * 7, x + (i == 4) * 5, 62 + i % 2 * 2, 9, (PAU, VELHO)[i % 2], 850 + i)
    for i, x in enumerate((150, 140, 130, 119)):
        pau(t, x, 12, x - (i == 3) * 6, 62 - (i == 3) * 8, 9, (VELHO, PAU)[i % 2], 860 + i)
    im.alpha_composite(contorno(t)); t = tela(158, 74)
    for x, y in ((6, 4), (6, 48), (148, 4), (148, 50)):
        pau(t, x, y + 22, x, y, 8, PAU, 870 + x + y)
    im.alpha_composite(contorno(t)); return ru.musgo(im, 875, .2), 40


def arvore_inclinada():
    """Morta, com metade da raiz de fora, pendendo para o riacho. 128x150."""
    im = tela(128, 150); t = tela(128, 150)
    for i, (a, z, d, e, w, q) in enumerate(((30, 140, 74, 48, 19, 4), (68, 60, 112, 14, 9, 4), (62, 76, 58, 30, 8, -4), (88, 40, 120, 40, 6, 2), (58, 44, 38, 20, 5, 1), (30, 136, 8, 146, 9, 2), (34, 138, 52, 147, 8, -2), (28, 128, 6, 126, 6, 3), (92, 34, 92, 8, 5, 2))):
        pau(t, a, z, d, e, w, CASCA, 880 + i, q, .5)
    im.alpha_composite(contorno(t)); return ru.musgo(im, 890, .26), 142


def tronco_ponte():
    """A mesma árvore, deitada de uma margem à outra. 180x52."""
    im = tela(180, 52); t = tela(180, 52); pau(t, 8, 27, 172, 25, 30, CASCA, 891, 2, .10)
    for a in ((40, 14, 30, 2, 6, 892), (128, 14, 142, 2, 6, 893), (100, 40, 108, 50, 5, 894), (10, 20, 2, 6, 8, 895), (10, 34, 2, 46, 8, 896)):
        pau(t, *a[:5], CASCA, a[5], 0, .5)
    im.alpha_composite(contorno(t))
    for x in range(24, 166):                                                    # em cima, a casca gasta deixa pisar
        for y in range(19, 31):
            if (x * 3 + y * 7) % 11 < 4:
                pt(im, x, y, CASCA[0])
    return ru.musgo(im, 897, .16), 26


def cedro_velho():
    """O maior do bosque. Ninguém cortou. 312x330."""
    w, h, base = 312, 330, 316; o = tela(w, h); t = tela(w, h); n, f = b.ruido(901, 8), b.ruido(902, 3); cx = 156
    for y in range(170, base):
        k = (y - 170) / (base - 170); mw = 25 + 5 * math.sin(y / 23) + 20 * max(0, k - .62) ** 1.5 * 4
        for x in range(int(cx - mw), int(cx + mw) + 1):
            u = (x - cx) / mw; veio = math.sin(x * .62 + 5 * n(x / 2, y / 5)); tom = 0 if u < -.66 else 1 if u < -.05 else 2 if u < .58 else 3
            pt(t, x, y, CASCA[min(4, tom + (1 if veio > .62 or f(x, y / 3) > .82 else 0))])
    for i, (x0, y0, x1, y1, e_) in enumerate(((128, 298, 84, 317, 17), (140, 306, 116, 324, 14), (172, 304, 196, 325, 14), (184, 298, 230, 314, 17), (140, 206, 92, 158, 17), (172, 202, 224, 150, 16))):
        pau(t, x0, y0, x1, y1, e_, CASCA, 910 + i, 3, .55)
    o.alpha_composite(contorno(t)); q = tela(w, h)                              # o oco, com o coração riscado do lado
    for x, y in ((0, 0), (1, 0), (3, 0), (4, 0), (-1, 1), (2, 1), (5, 1), (-1, 2), (5, 2), (0, 3), (4, 3), (1, 4), (3, 4), (2, 5)):
        b.ret(q, 150 + x * 2, 252 + y * 2, 2, 2, CERNE[0])
    o.alpha_composite(q)
    copa = veg.A2.crop((0, 0, veg.A2.width, 124)); q = copa.load(); L, A = copa.size
    for y in range(A):                                                          # só as folhas: o tronco da árvore copiada fica de fora
        for x in range(L):
            if q[x, y][3] and (y > 56 and abs(x - L // 2) < 34 and q[x, y][0] > q[x, y][1] + 6 and q[x, y][0] < 150 or y > 92 and abs(x - L // 2) < 30 or y > 106 + 8 * n(x, 9)):
                q[x, y] = (0, 0, 0, 0)
    for x, y, luz, vira in ((176, 58, .84, 0), (96, 88, .84, 0), (232, 100, .78, 0), (128, 66, .94, 0), (84, 136, .92, 0), (226, 146, .84, 0), (182, 96, .96, 0), (120, 118, 1.0, 0), (196, 158, .94, 0), (138, 162, 1.03, 0)):
        z = copa.transpose(0) if vira else copa; z = v.tom(z, luz) if luz != 1 else z; dx, dy = x - L // 2, y - A // 2
        o.alpha_composite(z.crop((max(0, -dx), max(0, -dy), L, A)), (max(0, dx), max(0, dy)))
    return o, base


def colmeias(k):
    """Três colmeias de palha em um banco, e quem mora nelas. 104x70."""
    im = tela(104, 70); base = 62; t = tela(104, 70); pau(t, 6, base - 14, 98, base - 13, 7, PAU, 941)
    for x in (16, 88):
        pau(t, x, base - 10, x - 2, base + 1, 6, PAU, 942 + x)
    im.alpha_composite(contorno(t)); t = tela(104, 70)
    for x, r_, y0 in ((22, 13, 0), (52, 15, -1), (82, 12, 0)):
        for j in range(int(r_ * 2.1)):
            g = j / (r_ * 2.1); mw = r_ * math.sqrt(max(0, 1 - (1 - g) ** 2.4))
            for i in range(int(-mw), int(mw) + 1):
                pt(t, x + i, base - 17 - int(r_ * 2.1) + j + y0, PALHA[min(4, (0 if i < -mw * .3 else 1 if i < mw * .5 else 2) + (2 if j % 5 == 4 else 0))])
        b.ret(t, x - 2, base - 23 + y0, 5, 5, BREU)
    im.alpha_composite(contorno(t))
    for i in range(9):
        a = (k / 8 + i / 9) * math.tau; x0 = (22, 52, 82)[i % 3]; x, y = x0 + (10 + i) * math.cos(a * (1 if i % 2 else -1) + i), 26 + 9 * math.sin(a * 2 + i); pt(im, x, y, LINHA); pt(im, x + 1, y, c("#f0c050")); pt(im, x, y - 1, (240, 240, 250, 190))
    return im, base


def fogueira():
    """Roda de pedras com cinza fria e a ponta de duas toras. 58x40."""
    im = tela(58, 40); base = 34; elipse(im, 29, 23, 19, 9, lambda i, j, e: CARVAO[2] if (i * 3 + j * 5) % 7 else c("#8d8488")); t = tela(58, 40); pau(t, 18, 27, 38, 18, 5, CARVAO, 951); pau(t, 20, 18, 39, 27, 5, CARVAO, 952); im.alpha_composite(contorno(t)); t = tela(58, 40)
    for i in range(11):
        a = i / 11 * math.tau + .3; x, y = 29 + 22 * math.cos(a), 23 + 11 * math.sin(a); r_ = 4.4 + (i * 7 % 3) * .7; elipse(t, x, y, r_, r_ * .8, lambda u, z, e, x=x, y=y: PEDRA[0 if u + z < x + y - 3 else 1 if u < x + 1 else 2])
    im.alpha_composite(contorno(t)); return im, base


def tora_assento():
    """Tora deitada, gasta de tanto sentarem. 70x30."""
    im = tela(70, 30); t = tela(70, 30); pau(t, 8, 17, 58, 17, 15, CASCA, 961); ov.tora(t, 59, 17, 7.6, 962); im.alpha_composite(contorno(t)); [pt(im, x, 11 + (x % 3 == 0), CERNE[1]) for x in range(18, 48) if x % 5]; return ru.musgo(im, 963, .16), 25


def nascente(k):
    """Pedras altas de onde o riacho sai. 136x104."""
    im = tela(136, 104); base = 92; t = tela(136, 104); n = b.ruido(971, 6)
    for x, y, rx, ry in ((34, 58, 28, 30), (102, 56, 27, 32), (68, 40, 32, 30), (18, 78, 17, 15), (118, 78, 17, 15), (50, 74, 14, 16), (88, 74, 14, 16)):
        s = tela(136, 104); elipse(s, x, y, rx, ry, lambda i, j, e, x=x, y=y, rx=rx, ry=ry: PEDRA[0 if (i - x) / rx + (j - y) / ry * 1.3 + (n(i, j) - .5) * .9 < -.75 else 1 if (i - x) / rx + (j - y) / ry + (n(i, j) - .5) * .8 < .25 else 2 if n(i + 30, j) < .7 else 3] if e < .9 + (n(i, j) - .5) * .2 else None); im.alpha_composite(contorno(s))
    ru.musgo(im, 972, .42, .5); s = tela(136, 104); A = (agua.ESPUMA, agua.CLARO, agua.RASO, agua.MEIO); f = b.ruido(973, 3); degrau = (34, 57, 79)
    for y in range(34, 98):                                                     # a água desce em três degraus, de beira torta
        d = max(q for q in degrau if q <= y); mw = (6, 10, 14)[degrau.index(d)] + (y - d) * .12
        for x in range(int(68 - mw - 3), int(68 + mw + 4)):
            if abs(x - 68) > mw + (f(x * 3, y / 3) - .5) * 5:
                continue
            z = (y - k * 4 + int(f(x * 2.3, 7) * 16)) % 16; beira = abs(x - 68) > mw - 2; s.putpixel((x, y), A[0 if y - d < 2 + (x * 7 % 3 == 0) or z < 2 else 1 if z < 5 or beira else 2 if z < 11 else 3])
    im.alpha_composite(s); t = tela(136, 104)
    for x, y, r_ in ((54, 60, 5), (83, 59, 4), (50, 83, 6), (88, 84, 6), (47, 95, 5), (92, 95, 6), (71, 80, 3)):      # pedras miúdas nas beiras
        elipse(t, x, y, r_, r_ * .8, lambda i, j, e, x=x, y=y: PEDRA[0 if i + j < x + y - 3 else 1 if i < x + 1 else 2])
    im.alpha_composite(contorno(t))
    for i in range(12):
        x = 68 + (i - 5.5) * 3.2; y = 96 + ((i * 3 + k) % 8 < 4); b.ret(im, x, y, 3, 2, agua.ESPUMA if (i + k) % 3 else agua.CLARO)
    return im, base


def roda_agua(k):
    """A roda da serraria, do lado de fora, com limo nas pás. 100x104."""
    im = tela(100, 104); base = 96; cx, cy, R = 50, 50, 40; t = tela(100, 104)
    for x in (12, 88):
        pau(t, x, base + 2, cx + (x - cx) * .12, cy, 8, PAU, 981 + x)
    im.alpha_composite(contorno(t)); t = tela(100, 104); a0 = k / 8 * math.tau / 8
    for i in range(4):
        a = a0 + i * math.pi / 4; pau(t, cx - R * math.cos(a), cy - R * math.sin(a), cx + R * math.cos(a), cy + R * math.sin(a), 5, VELHO, 985 + i)
    for y in range(-R - 4, R + 5):
        for x in range(-R - 4, R + 5):
            d = math.hypot(x, y)
            if R - 7 < d < R or R - 17 < d < R - 14:
                pt(t, cx + x, cy + y, VELHO[1 if x + y < -10 else 2 if x + y < 22 else 3])
    for i in range(8):
        a = a0 + i * math.tau / 8; x, y = cx + (R - 1) * math.cos(a), cy + (R - 1) * math.sin(a); pau(t, x - 7 * math.cos(a), y - 7 * math.sin(a), x + 6 * math.cos(a), y + 6 * math.sin(a), 9, PAU, 990 + i)
    elipse(t, cx, cy, 6, 6, lambda i, j, e: FERRO[1 if i + j < cx + cy else 2]); im.alpha_composite(contorno(t))
    for (x, y) in [(x, y) for x in range(100) for y in range(70, 100) if im.getpixel((x, y))[3] and (x * 3 + y * 5) % 9 < 3]:
        im.putpixel((x, y), MUSGO[2 if (x + y) % 2 else 1])
    return im, base


def pedras_vau():
    """Pedras chatas para passar sem molhar a bota. 40x84."""
    im = tela(40, 84); t = tela(40, 84)
    for i, (x, y, rx) in enumerate(((21, 10, 9), (15, 26, 10), (24, 42, 11), (17, 58, 9), (22, 74, 10))):
        elipse(t, x, y, rx, rx * .56, lambda u, z, e, x=x, y=y, i=i: PEDRA[0 if u + z * 2 < x + y * 2 - 6 else 1 if u + z < x + y + 4 else 2])
    im.alpha_composite(contorno(t)); return im, 44


def cesta_macas():
    im = tela(40, 34); ov.cesto(im, 20, 18, 24, ov.fruta(("#ff9a7a", "#c8382f", "#96283a"), 3.2, "#6f9a48")); return im, 28


_c = lambda w, h=12, d=0: [(-w // 2, d, w, h)]
FICHAS = {
    "tronco_gigante": (tronco_gigante, 0, [(-154, 2, 122, 44), (38, 2, 126, 44)], 40, None), "carvoeira": (carvoeira, 8, _c(112, 34, 2), 44, (0, 26, .55, 3.2)), "cabana_carvao": (cabana_carvao, 0, [(-80, 2, 120, 44), (40, 2, 42, 20)], 44, None),
    "posto_caca": (posto_caca, 0, [(-46, 2, 12, 12), (36, 2, 12, 12), (-14, 0, 28, 8)], 60, None), "ponte_riacho": (ponte_riacho, 0, [], 0, None), "ponte_caida": (ponte_caida, 0, [], 0, None),
    "cedro_velho": (cedro_velho, 0, _c(78, 26, 2), 70, None), "colmeias": (colmeias, 8, _c(92, 12), 0, None), "fogueira": (fogueira, 0, _c(48, 18, 2), 0, None), "tora_assento": (tora_assento, 0, _c(56, 8), 0, None),
    "nascente": (nascente, 8, _c(124, 30, 2), 40, None), "roda_agua": (roda_agua, 8, _c(84, 12), 30, None), "pedras_vau": (pedras_vau, 0, [], 0, None), "cesta_macas": (cesta_macas, 0, _c(22, 8), 0, None),
}
# usados pela montagem, mas não ficam soltos no mapa
SOLTOS = {"arvore_inclinada": arvore_inclinada, "tronco_ponte": tronco_ponte, "cabana_noite": cabana_noite}
ru.FICHAS.update(FICHAS)

if __name__ == "__main__":
    H = Image.open(f"{ru.m.SAIDA}/heroi.png").convert("RGBA").crop((14, 10, 66, 70)); s = Image.new("RGBA", (1180, 860), (200, 192, 112, 255)); x = y = 8; alto = 0
    for n, f in [(n, f[0] if not f[1] else (lambda g=f[0]: g(2))) for n, f in FICHAS.items()] + list(SOLTOS.items()):
        im = f()[0]
        if x + im.width > 1170:
            x, y, alto = 8, y + alto + 8, 0
        s.alpha_composite(im, (x, y)); x += im.width + 14; alto = max(alto, im.height)
    s.alpha_composite(H, (1110, 790)); s.convert("RGB").resize((1770, 1290), 0).save(sys.argv[1])
