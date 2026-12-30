"""As coisas que só existem na Mata Calada: a arcada dos encapuzados, a aldeia que a mata engoliu, o brejo, a toca e o sítio da Morgana.

Mesmo traço de ruinas.py. FICHAS entra na lista de lá, com as mesmas colunas: desenho, quadros, colisões, onde cobre o herói e luz.
A luz pode levar um quinto valor, a cor dela.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import caverna as cv  # noqa: E402
import lago as lg  # noqa: E402
import ruinas as ru  # noqa: E402
import vegetacao as veg  # noqa: E402
import vila as v  # noqa: E402
import vila_casas as vc  # noqa: E402
from ruinas import BREU, CERA, FERRO, FOGO, LINHA, MUSGO, OSSO, PANO, PAU, PEDRA, VELHO, VINHO, b, c, contorno, elipse, pau, pt, tela  # noqa: E402

CASCA = [c(x) for x in ("#8d7f6c", "#6b5d52", "#4e433f", "#372f33", "#231d25")]
CAL = cv.CALCARIO
ROXO = [c(x) for x in ("#f4d8ff", "#c98af0", "#8a4fc4", "#54307e", "#2f1d4c")]                 # reservado para a Morgana e a magia
CIANO = [c(x) for x in ("#e6fff4", "#8ff0d8", "#43b8b0", "#23737c", "#15424e")]
BREJO = [c(x) for x in ("#8aa88c", "#4f7a70", "#2f5654", "#1f3e42", "#142a31")]
VALE = f"{ru.m.AQUI}/../../Jogo/Assets/_Project/Art/Environments/Valley"
_arte = {}


def pronta(nome):
    """Uma planta que já existe no vale, para crescer em cima do que foi abandonado."""
    if nome not in _arte: _arte[nome] = Image.open(f"{VALE}/{nome}.png").convert("RGBA")
    return _arte[nome].copy()


FRIO = dict(zip(MUSGO, [c(x) for x in ("#6fa596", "#4a7d74", "#345c59", "#223f42")]))


def limo(im, sem, quanto=.24, so=None):
    """Musgo fino, só onde a água para: no alto, nas juntas e perto do chão. Já na cor fria da mata."""
    n, f = b.ruido(sem, 3.4), b.ruido(sem + 1, 11); P = im.copy().load(); q = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            k = P[x, y]
            if not k[3] or sum(k[:3]) < 130 or so and not so(x, y): continue
            topo = any(y - d < 0 or not P[x, y - d][3] or sum(P[x, y - d][:3]) < 110 for d in (1, 2, 3)); v_ = n(x, y) * .55 + f(x, y) * .45 + (.16 if topo else 0) + (.10 if y > h * .8 else 0)
            if v_ > .92 - quanto: q[x, y] = list(FRIO.values())[0 if topo and v_ > 1.0 - quanto else 1 if v_ > .97 - quanto else 2]
    return im


def raiz(t, pts, larg, sem, fim=2.0, tons=CASCA):
    """Raiz grossa que serpenteia e afina. pts: por onde ela passa."""
    n = b.ruido(sem, 3.2); q = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = max(1, int(math.dist((x0, y0), (x1, y1)))); q += [(x0 + (x1 - x0) * i / d, y0 + (y1 - y0) * i / d) for i in range(d)]
    s = [(sum(p[0] for p in q[max(0, i - 7):i + 8]) / len(q[max(0, i - 7):i + 8]), sum(p[1] for p in q[max(0, i - 7):i + 8]) / len(q[max(0, i - 7):i + 8])) for i in range(len(q))]; N = max(1, len(s) - 1)
    for i, (x, y) in enumerate(s):
        w = (larg + (fim - larg) * (i / N) ** .8) / 2 * (.86 + .3 * n(i * .5, 3)); a = s[min(N, i + 2)]; z = s[max(0, i - 2)]; dx, dy = a[0] - z[0], a[1] - z[1]; h = math.hypot(dx, dy) + .01; nx, ny = -dy / h, dx / h
        if nx + ny > 0: nx, ny = -nx, -ny                                    # o lado claro é sempre o de cima, à esquerda
        j = -w
        while j <= w:
            u = -j / (w + .1); k = 1.5 + u * 1.5 * -1 + (n(i * .35, j + 30) - .5) * 1.7 + (.8 if (i + int(j)) % 13 == 0 else 0); pt(t, x - nx * j * -1, y - ny * j * -1, tons[max(0, min(4, int(k)))]); j += .5


def hera(im, x, y, comp, sem, dens=.8):
    """Fio de hera que desce, com folhas dos dois lados."""
    r = random.Random(sem)
    for k in range(comp):
        X = x + math.sin(k * .35 + sem) * 1.6
        if r.random() < dens:
            F = list(FRIO.values()); pt(im, X, y + k, F[2]); L = r.choice((-2, -1, 1, 2)); pt(im, X + L, y + k, F[0 if L < 0 else 1]); pt(im, X + L, y + k + 1, F[1 if L < 0 else 2])


def blocos(im, x0, y0, x1, y1, sem, tons=CAL, fila=11):
    """Parede de cantaria élfica: fiadas desencontradas, quinas gastas."""
    n = b.ruido(sem, 4); f = b.ruido(sem + 1, 12); r = random.Random(sem)
    for j, y in enumerate(range(y0, y1, fila)):
        x = x0 - r.randrange(0, 18)
        while x < x1:
            L = r.randrange(18, 38); tom = r.uniform(-.5, .6)
            for yy in range(y, min(y1, y + fila)):
                for xx in range(max(x0, x), min(x1, x + L)):
                    u, w = xx - x, yy - y; k = 1.7 + tom + (n(xx, yy) - .5) * 1.3 + (f(xx, yy) - .5) * 1.1 + (1.8 if w == fila - 1 or u == L - 1 else -.8 if w == 0 or u == 0 else 0); pt(im, xx, yy, tons[max(0, min(5 if len(tons) > 5 else 4, int(k)))])
            x += L


# ------------------------------------------------------------------ a cidade que ficou por baixo
def colunata(voltou=False):
    """Arcada élfica com os encapuzados. Um pedestal está vazio, e é o único sem musgo. Quem volta depois encontra alguém nele. 470x214."""
    w, h, base = 470, 214, 198; im = tela(w, h); n = b.ruido(3001, 5); chao = base - 26; t = tela(w, h); blocos(t, 12, chao, 458, base, 3002, fila=13); [b.ret(t, 6, chao - 5, 458, 6, CAL[1])]; b.ret(t, 6, chao - 5, 458, 1, CAL[0]); b.ret(t, 8, base - 4, 454, 4, CAL[3])
    for x in range(6, 464):                                                     # beira gasta do degrau
        if n(x, 9) > .66:
            for y in range(chao - 5, chao - 5 + int(8 * (n(x, 9) - .6) * 2.4)): t.putpixel((x, y), (0, 0, 0, 0))
    im.alpha_composite(contorno(t)); fundo = tela(w, h)
    for i, tipo in enumerate((4, 1, 2, 2 if voltou else 0, 3, 1)):                               # entre as colunas, quem ficou de pé
        x = 40 + i * 66 + 33
        if tipo: s = cv.estatua(tipo); fundo.alpha_composite(s.transpose(Image.FLIP_LEFT_RIGHT) if i in (1, 4) else s, (x - 23, chao - 92))
        else: q = tela(w, h); blocos(q, x - 15, chao - 12, x + 16, chao - 3, 3010); b.ret(q, x - 18, chao - 15, 37, 4, CAL[0]); b.ret(q, x - 18, chao - 12, 37, 1, CAL[3]); fundo.alpha_composite(contorno(q))
    im.alpha_composite(fundo)
    for i in range(7):
        tipo = (1, 2, 1, 3, 2, 1, 3)[i]; im.alpha_composite(cv.coluna(tipo), (40 + i * 66 - 17, chao - 102 + (4 if i == 4 else 0)))
    for x0, x1, dy in ((14, 200, 0), (288, 392, 3)):                            # a verga, em dois pedaços; o do meio caiu
        t = tela(w, h); blocos(t, x0, chao - 116 + dy, x1, chao - 100 + dy, 3020 + x0, fila=16); b.ret(t, x0 - 3, chao - 120 + dy, x1 - x0 + 6, 5, CAL[0]); b.ret(t, x0 - 3, chao - 116 + dy, x1 - x0 + 6, 1, CAL[3])
        for x in range(x0, x1, 9): b.ret(t, x + 2, chao - 111 + dy, 4, 5, CAL[3]); b.ret(t, x + 2, chao - 111 + dy, 4, 1, CAL[4])
        im.alpha_composite(contorno(t))
        for x in range(x0 + 4, x1 - 4, 11):
            if n(x, 40) > .46: hera(im, x, chao - 114 + dy, int(16 + 42 * n(x, 60)), 3030 + x)
    for x, y, a, d in ((224, base - 1, 30, 14), (258, base + 7, 24, 12), (420, base + 4, 28, 13), (204, base + 9, 16, 9)):        # o que despencou
        cv.bloco_de_pedra(im, x, y, a / 2 + 3, d / 2 + 3, 3040 + x, CAL)
    limo(im, 3050, .26, lambda x, y: not (40 + 3 * 66 + 12 < x < 40 + 3 * 66 + 54 and y < chao))      # o musgo respeita o pedestal vazio
    t = tela(w, h); raiz(t, [(464, 204), (438, 176), (452, 130), (436, 92), (446, 58)], 15, 3051, 2); raiz(t, [(446, 132), (414, 112), (396, 88)], 8, 3052, 1.5); im.alpha_composite(contorno(t)); return im, base


def coluna_solta(tipo):
    im = tela(46, 116); im.alpha_composite(cv.coluna(tipo), (6, 6)); return limo(im, 3060 + tipo, .30), 106


def coluna_deitada():
    im = tela(88, 42); im.alpha_composite(cv.coluna_caida(), (6, 6)); return limo(im, 3064, .30), 34


def lajes(q):
    """Calçada élfica que aparece no meio do mato. Fica no chão."""
    w, h = ((150, 96), (110, 74), (190, 84))[q]; im = tela(w, h); n = b.ruido(3070 + q, 16); f = b.ruido(3073 + q, 3); em = cv.pedras(3076 + q, 26, 17)
    for y in range(h):
        for x in range(w):
            e = math.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)); tom, junta, dx, dy = em(x, y)
            if e + (n(x, y) - .5) * 1.1 > .78 + (tom - .5) * .5: continue
            if junta < 1.6: im.putpixel((x, y), CAL[5][:3] + (150,) if f(x, y) > .4 else (0, 0, 0, 0)); continue
            k = 2.0 + (tom - .5) * 1.5 + (f(x, y) - .5) * 1.1 + (.6 if dx + dy > 9 else -.5 if dx + dy < -9 else 0); im.putpixel((x, y), CAL[max(0, min(4, int(k)))][:3] + (225,))
    return limo(im, 3079 + q, .22), h // 2


def espelho_dagua(k):
    """Tanque élfico de água preta e parada, com degraus que descem. O céu dele tem estrelas mesmo de dia. 336x196."""
    w, h, base = 336, 196, 184; im = tela(w, h); n = b.ruido(3080, 9); t = tela(w, h); blocos(t, 10, 62, 326, base, 3081, fila=14); im.alpha_composite(contorno(t)); b.ret(im, 26, 78, 284, 84, LINHA)
    for y in range(80, 160):
        for x in range(28, 308):
            f = (y - 80) / 80; u = 3.4 - f * 1.3 + (n(x * .5, y * 2 + k * 2) - .5) * 1.2; im.putpixel((x, y), BREJO[max(2, min(4, int(u)))])
    r = random.Random(3082)
    for i in range(46):                                                         # estrelas no fundo
        x, y = r.randrange(34, 302), r.randrange(84, 156); z = (i + k) % 4
        if z: pt(im, x, y, CIANO[0 if z == 1 else 1 if z == 2 else 2]);
        if z == 1 and i % 5 == 0: [pt(im, x + a, y + d, CIANO[2]) for a, d in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    for y, a, z in ((92, 60, 118), (118, 200, 290), (140, 80, 150)):             # risco de luz que anda devagar
        for x in range(a + k * 3, z + k * 3):
            if (x + y) % 9 < 6: pt(im, x, y, BREJO[1])
    for i in range(4):                                                          # os degraus entram na água
        y = 158 - i * 9; m_ = 46 - i * 5; b.ret(im, 168 - m_, y, m_ * 2, 9, CAL[1 + min(3, i)]); b.ret(im, 168 - m_, y, m_ * 2, 2, CAL[0 + min(3, i)]); b.ret(im, 168 - m_, y + 8, m_ * 2, 1, CAL[4])
        for x in range(168 - m_, 168 + m_): im.putpixel((x, y + 4), CAL[2 + min(3, i)]) if n(x * 3, y) > .55 else None
    b.ret(im, 122, 162, 92, base - 162, CAL[1]); b.ret(im, 122, 162, 92, 2, CAL[0]); b.ret(im, 122, 173, 92, 1, CAL[4]); b.ret(im, 122, 175, 92, 2, CAL[0])
    for x, tipo in ((18, 1), (272, 2)): im.alpha_composite(cv.estatua(tipo).transpose(Image.FLIP_LEFT_RIGHT) if tipo == 2 else cv.estatua(tipo), (x, 0))
    molhado = lambda x, y: 28 <= x < 308 and 80 <= y < 160
    seca = ru.desbotar(im, .42, .74); [im.putpixel((x, y), seca.getpixel((x, y))) for y in range(h) for x in range(w) if not molhado(x, y)]; limo(im, 3083, .26, lambda x, y: not molhado(x, y))
    for x in (12, 40, 300, 318): hera(im, x, 66, int(30 + 40 * n(x, 5)), 3084 + x)
    return im, base


# ------------------------------------------------------------------ a aldeia que a mata engoliu
def casa_raiz(q):
    """Casas de gente, com uma árvore que nasceu dentro. Só a do meio ainda tem luz."""
    cor, par, l, alto, oit = (("ardosia", "pedra", 138, 78, 86), ("vinho", "reboco", 112, 122, 92), ("ocre", "madeira", 132, 70, 78))[q]; casa, cb = vc.empena(l, alto, oit, cor, par, 3100 + q); casa = ru.desbotar(casa, .50, .74); acima = (96, 74, 88)[q]; w, h = casa.width + 84, casa.height + acima; im = tela(w, h + 10); base = acima + cb; X = 42
    arv = pronta(("arvore1", "arvore3", "arvore1")[q]); ax = X + int(casa.width * (.30, .70, .64)[q]); im.alpha_composite(arv, (max(0, min(w - arv.width, ax - arv.width // 2)), max(0, acima + (56, 66, 52)[q] - arv.height)))
    if q == 0: ru.rasgo(casa, int(casa.width * .30), 58, 22, 20, 3104); ru.breu_na_porta(casa, 104, cb); ru.tapar(casa, 34, cb - 62, 3105)
    elif q == 1:
        ru.rasgo(casa, int(casa.width * .70), 60, 17, 16, 3106); vc.por_porta(casa, 38, cb, (92, 86, 90)); lg.janela_escura(casa, 76, cb - 58, 24, 22); lg.janela_acesa(casa, 34, cb - 112, 22, 20, 3107)
    else: ru.rasgo(casa, 48, 50, 30, 26, 3108); ru.rasgo(casa, 100, 58, 22, 18, 3109); ru.breu_na_porta(casa, 96, cb); ru.tapar(casa, 30, cb - 58, 3110)
    if q != 1: im.alpha_composite(casa, (X, acima))
    else: torta = lg.inclinar(casa, cb, .05); im.alpha_composite(torta, (X - 2, acima))
    luz = im.copy(); ru.musgo(im, 3111 + q, .40, .55); t = tela(w, h + 10)
    for i, pts in enumerate(((((ax, acima + 50), (ax - 26, acima + 84), (ax - 20, base - 40), (ax - 44, base + 2)), ((ax + 6, acima + 54), (ax + 34, acima + 92), (ax + 26, base - 34), (ax + 58, base + 3)), ((ax + 30, acima + 88), (ax + 66, acima + 104), (ax + 74, base - 20), (ax + 92, base + 4))),
                             (((ax, acima + 60), (ax + 16, acima + 100), (ax + 6, base - 70), (ax + 20, base + 3)), ((ax - 4, acima + 62), (ax - 34, acima + 86), (ax - 70, acima + 90), (ax - 80, base - 60), (ax - 92, base + 2))),
                             (((ax, acima + 46), (ax + 24, acima + 78), (ax + 18, base - 30), (ax + 44, base + 3)), ((ax - 6, acima + 50), (ax - 40, acima + 70), (ax - 62, base - 36), (ax - 84, base + 4)), ((ax - 20, acima + 60), (ax - 30, base - 30), (ax - 22, base + 2))))[q]): raiz(t, pts, (15, 13, 10)[min(2, i)], 3115 + i + q * 5, 5)
    im.alpha_composite(contorno(t))
    if q == 1:                                                                  # o vidro aceso não cria musgo
        for y in range(h):
            for x in range(w):
                p = luz.getpixel((x, y))
                if p in lg.AMBAR: im.putpixel((x, y), p)
    r = random.Random(3120 + q)
    for _ in range(12): x = r.randrange(X, X + casa.width - 4); y = next((y for y in range(acima, base) if im.getpixel((x, y))[3]), base); hera(im, x, y + 6, r.randrange(18, 60), 3121 + _)
    return im, base


def poco_raiz():
    im = tela(96, 84); p, pb = ru.poco_tapado(); im.alpha_composite(p, (14, 12)); t = tela(96, 84); raiz(t, [(6, 74), (20, 44), (50, 34), (82, 50), (90, 76)], 11, 3130, 5); im.alpha_composite(contorno(t)); return ru.musgo(im, 3131, .34), 12 + pb


def cadeira_na_porta():
    """Uma cadeira virada para a rua. O assento está limpo. 34x44."""
    im = tela(34, 46); t = tela(34, 46); [pau(t, x, 41, x, a, 4, VELHO, 3140 + x) for x, a in ((8, 8), (24, 9))]; [pau(t, x, 42, x, 26, 4, VELHO, 3142 + x) for x in (6, 27)]; b.ret(t, 5, 24, 24, 5, VELHO[0]); b.ret(t, 5, 28, 24, 2, VELHO[3]); [pau(t, 8, y, 25, y, 3, VELHO, 3144 + y) for y in (11, 17)]; im.alpha_composite(contorno(t)); return im, 42


# ------------------------------------------------------------------ o brejo
def charco(q):
    """Água parada, com folha boiando e a margem podre. Fica no chão."""
    w, h = ((250, 134), (176, 98), (320, 116))[q]; im = tela(w, h); n, f, g = b.ruido(3200 + q, 24), b.ruido(3203 + q, 6), b.ruido(3206 + q, 3)
    for y in range(h):
        for x in range(w):
            e = math.hypot((x - w / 2) / (w / 2 - 4), (y - h / 2) / (h / 2 - 4)) + (n(x, y) - .5) * .8 + (f(x, y) - .5) * .18
            if e > .84: continue
            if e > .78: im.putpixel((x, y), c("#4a4238") if g(x, y) > .4 else c("#352f2e")); continue
            if e > .74: im.putpixel((x, y), BREJO[1 if g(x, y) > .55 else 2]); continue
            k = 2 + (.9 if e < .60 else 0) + (1.0 if e < .36 else 0) + (f(x * .4, y * 2.2) - .5) * .9; im.putpixel((x, y), BREJO[max(2, min(4, int(k)))])
            if f(x * .35 + 40, y * 3.2) > .80 and e < .68: im.putpixel((x, y), BREJO[1])
    r = random.Random(3209 + q); P = im.load()
    for _ in range(9 + q * 3):                                                  # vitória-régia e folhas
        x, y = r.randrange(20, w - 20), r.randrange(14, h - 14)
        if P[x, y][3] and P[x, y] in BREJO[2:]: a = r.uniform(4, 8); elipse(im, x, y, a, a * .5, lambda i, j, z, x=x, y=y: None if i > x and abs(j - y) < 1 else list(FRIO.values())[0 if i + j < x + y - 2 else 1 if z < .7 else 2])
    return im, h // 2


def passarela(deitada, q=0):
    """Tábuas podres por cima da lama. Faltam algumas."""
    im = lg.trapiche(230 if deitada else 150, deitada, 3220 + q, (6, 17, 18) if deitada else (4, 11)); return ru.musgo(ru.desbotar(im, .5, .72), 3221 + q, .40, .2), im.height // 2


def casa_brejo():
    """Cabana sobre estacas, com um lampião que alguém reabastece. 150x176."""
    casa, cb = vc.empena(112, 66, 78, "verde", "madeira", 3230); casa = ru.desbotar(casa, .52, .72); vc.por_porta(casa, 86, cb, (104, 92, 78)); lg.janela_escura(casa, 30, cb - 56, 26, 22); im, novo = lg.estacas(casa, cb, 28, 86, 3231); im = ru.musgo(im, 3232, .44, .3); o = tela(im.width + 26, im.height); o.alpha_composite(im, (0, 0)); t = tela(o.width, o.height)
    pau(t, im.width - 16, cb - 40, im.width + 14, cb - 46, 4, VELHO, 3233); b.ret(t, im.width + 9, cb - 43, 1, 7, FERRO[2]); b.ret(t, im.width + 4, cb - 36, 11, 15, FERRO[2]); b.ret(t, im.width + 6, cb - 34, 7, 11, FOGO[1]); b.ret(t, im.width + 8, cb - 32, 3, 7, FOGO[0]); b.ret(t, im.width + 3, cb - 38, 13, 3, FERRO[1]); o.alpha_composite(contorno(t)); return o, novo


def sinos_mudos(k):
    """Cinco sinos em uma trave, nenhum com badalo. O vento passa, eles balançam, e não se ouve nada. 104x112."""
    w, h, base = 104, 112, 104; im = tela(w, h); t = tela(w, h); pau(t, 14, base, 18, 14, 7, VELHO, 3240, 1); pau(t, 90, base, 87, 16, 7, VELHO, 3241, -1); pau(t, 6, 20, 98, 17, 7, VELHO, 3242, 1); im.alpha_composite(contorno(t)); LAT = [c(x) for x in ("#b8a878", "#857a58", "#5a5444", "#37352f")]
    for i, (x, a, m_) in enumerate(((27, 16, 5), (39, 22, 7), (52, 14, 4.6), (64, 26, 8), (78, 18, 6))):
        d = 1.8 * math.sin((k / 6 + i * .17) * math.tau); t = tela(w, h); b.ret(t, x, 20, 1, 6, PANO[1])
        for y in range(int(a)):
            g = y / a; e = m_ * (.42 + .30 * g + .34 * g ** 5); X = x + d * (.3 + g)
            for i_ in range(int(-e), int(e) + 1): pt(t, X + i_, 26 + y, LAT[0 if i_ < -e * .4 else 1 if i_ < e * .35 else 2])
        elipse(t, x + d * 1.3, 26 + a, m_ * .98, 2.2, lambda u, z, q_: BREU); im.alpha_composite(contorno(t))
    return ru.musgo(im, 3249, .30, .8), base


# ------------------------------------------------------------------ bichos e caçadores
def toca_lobo():
    """Pedras amontoadas com um buraco no meio. O chão da frente está limpo de tanto passar. 196x140."""
    w, h, base = 196, 140, 128; im = tela(w, h)
    for i, (x, y, a, d) in enumerate(((60, 72, 40, 36), (134, 70, 42, 38), (98, 46, 44, 30), (28, 104, 24, 24), (168, 104, 24, 24), (70, 34, 26, 20), (128, 32, 24, 18))): cv.bloco_de_pedra(im, x, y, a, d, 3300 + i * 3, cv.PEDRA, .5 if i < 3 else .1)
    for y in range(62, base):
        m_ = 27 * math.sqrt(max(0, 1 - ((base - y) / 66) ** 2)) + 2 * math.sin(y * .4)
        for x in range(int(98 - m_), int(98 + m_)): pt(im, x, y, LINHA if abs(x - 98) > m_ - 2 else BREU)
    for x, a, d in ((58, 20, 14), (138, 21, 15), (40, 13, 9), (158, 12, 9)): cv.bloco_de_pedra(im, x, base - d * .6, a, d, 3320 + x)
    pt(im, 90, 96, c("#d8c25a")); pt(im, 91, 96, c("#8a7a34")); pt(im, 101, 96, c("#d8c25a")); pt(im, 102, 96, c("#8a7a34"))
    cv.musgo_no_alto(im, 3330, 90); t = tela(w, h); raiz(t, [(20, 130), (34, 98), (56, 72), (62, 36)], 10, 3331, 1.5); raiz(t, [(172, 128), (156, 92), (144, 58), (150, 30)], 9, 3332, 1.5); im.alpha_composite(contorno(t)); return im, base


def torre_caida():
    """Um posto de caça que veio abaixo. As pernas foram arranhadas até partir. 240x112."""
    w, h, base = 240, 112, 102; im = tela(w, h); t = tela(w, h)
    for i, (x0, y0, x1, y1, e) in enumerate(((10, 92, 120, 66, 8), (16, 100, 128, 92, 8), (30, 60, 122, 50, 7), (44, 94, 70, 56, 5), (84, 90, 108, 54, 5))): pau(t, x0, y0, x1, y1, e, VELHO, 3340 + i, 1)
    im.alpha_composite(contorno(t)); t = tela(w, h)
    for i in range(8): pau(t, 118 + i * 5, 34 + i * 3, 142 + i * 5, 96 - i, 7, (PAU, VELHO)[i % 2], 3350 + i)
    im.alpha_composite(contorno(t)); q = tela(w, h)
    for i in range(9): pau(q, 156 + i * 8, 98 - i * .8, 168 + i * 6.4, 40 + abs(i - 4) * 6, 8, VELHO, 3360 + i, .6)
    im.alpha_composite(contorno(q)); f = b.ruido(3370, 4)
    for x0, y0 in ((52, 78), (92, 70), (40, 66), (132, 60)):                    # garras
        for i in range(4):
            for j in range(13): pt(im, x0 + i * 4 + j * .4, y0 + j, CERA[1] if f(x0 + i, j) > .3 else CERA[2])
    t = tela(w, h); b.ret(t, 198, 88, 18, 11, VINHO[1]); b.ret(t, 198, 88, 18, 2, VINHO[0]); im.alpha_composite(contorno(t)); return ru.musgo(im, 3371, .24, .5), base


def ossos(q):
    im = tela(66, 38); t = tela(66, 38); r = random.Random(3380 + q)
    for i in range(6 + q * 2): x, y, a = r.randrange(12, 54), r.randrange(10, 30), r.uniform(0, 3.1); L = r.randrange(5, 11); pau(t, x - math.cos(a) * L, y - math.sin(a) * L * .6, x + math.cos(a) * L, y + math.sin(a) * L * .6, 3, OSSO, 3381 + i)
    if q: elipse(t, 40, 18, 7, 6, lambda x, y, e: OSSO[0 if x + y < 56 else 1]); [b.ret(t, x, 18, 2, 3, BREU) for x in (36, 42)]
    im.alpha_composite(contorno(t)); return im, 19


def torre_vigia():
    """Torre de quem guardava a mata, coberta de folha para ninguém ver. 150x262."""
    w, h, base = 150, 262, 250; im = tela(w, h); t = tela(w, h)
    for x0, x1, s in ((30, 44, 1), (120, 106, 2)): pau(t, x0 + (8 if x0 < 75 else -8), base - 10, x1 + (6 if x0 < 75 else -6), 118, 7, VELHO[1:], 3400 + s)
    im.alpha_composite(contorno(t)); t = tela(w, h)
    for x0, x1, s in ((22, 38, 3), (128, 112, 4)): pau(t, x0, base, x1, 112, 9, VELHO, 3400 + s, 1)
    for y0, y1, s in ((236, 186, 5), (186, 140, 6)): pau(t, 26, y0, 120, y1, 5, VELHO, 3400 + s); pau(t, 124, y0, 30, y1, 5, VELHO, 3410 + s)
    im.alpha_composite(contorno(t)); t = tela(w, h)                              # escada de mão
    for x in (66, 84): pau(t, x, base, x + 2, 116, 4, PAU, 3420 + x)
    for i, y in enumerate(range(126, base - 4, 11)):
        if i != 6: pau(t, 66, y, 87, y + (i % 2), 4, PAU, 3430 + i)
    im.alpha_composite(contorno(t)); t = tela(w, h)
    for i in range(15): pau(t, 18 + i * 8, 118 + (i % 3), 18 + i * 8, 106, 8, (VELHO, PAU, VELHO)[i % 3], 3440 + i)
    pau(t, 12, 119, 138, 118, 6, VELHO, 3455); im.alpha_composite(contorno(t)); b.ret(im, 32, 58, 86, 46, BREU); t = tela(w, h)
    for x in (28, 58, 92, 122): pau(t, x, 108, x, 52, 6, VELHO, 3460 + x)
    pau(t, 20, 88, 130, 86, 6, VELHO, 3465); pau(t, 20, 100, 130, 99, 5, VELHO, 3466); im.alpha_composite(contorno(t))
    for n_, x, y in (("arbusto1", 14, 36), ("arbusto2", 98, 34), ("arbusto5", 54, 14), ("arbusto1", 40, 28), ("arbusto2", 76, 22), ("arbusto5", 2, 62), ("arbusto1", 112, 60), ("arbusto2", 26, 6), ("arbusto1", 72, 2)):
        a = pronta(n_); im.alpha_composite(a, (max(0, min(w - a.width, x - 8)), y))
    for i, (x, y, L) in enumerate(((20, 112, 74), (34, 112, 46), (118, 114, 88), (130, 112, 52), (72, 112, 24), (98, 114, 34))): hera(im, x, y, L, 3470 + i, .9); hera(im, x + 3, y, L // 2, 3480 + i, .7)
    for x, y in ((10, 208), (108, 214)): a = pronta("arbusto5"); im.alpha_composite(a, (x - 6, y + 4 - max(0, y + 4 + a.height - h)))
    return ru.musgo(im, 3490, .26, .5), base


# ------------------------------------------------------------------ o sítio da Morgana
def estufa(k=0):
    """Vidro remendado, e um roxo que não é de lamparina. 176x150."""
    w, h, base = 176, 150, 140; im = tela(w, h); t = tela(w, h); topo = lambda x: 22 + 40 * (abs(x - 88) / 78) ** 2.1; n = b.ruido(3500, 5)
    for x in range(12, 165):
        for y in range(int(topo(x)), base - 20):
            g = (y - 22) / (base - 42); d = math.hypot((x - 88) / 70, (y - 104) / 60); u = 1.6 + d * 2.0 + (n(x, y) - .5) * 1.0; pt(t, x, y, ROXO[max(1, min(4, int(u)))])
    r = random.Random(3501)                                                      # as plantas lá dentro, de contra-luz
    for i in range(13):
        x, a = 20 + i * 11 + r.randrange(-3, 4), r.randrange(22, 62)
        for y in range(a): X = x + 3 * math.sin(y * .13 + i); pt(t, X, base - 21 - y, ROXO[4]); (y % 6 == 0) and [pt(t, X + s * q, base - 21 - y - q // 2, ROXO[4]) for s in (-1, 1) for q in range(1, 6)]
        elipse(t, x + 3 * math.sin(a * .13 + i), base - 22 - a, 3.4, 3.4, lambda i_, j, e: ROXO[0 if e < .4 else 1])
    im.alpha_composite(contorno(t)); f = tela(w, h)
    for x in range(12, 166, 17): b.ret(f, x, int(topo(min(164, max(12, x)))), 2, base - 20 - int(topo(min(164, max(12, x)))), FERRO[1]); b.ret(f, x + 1, int(topo(min(164, max(12, x)))), 1, base - 20 - int(topo(min(164, max(12, x)))), FERRO[3])
    for y in (62, 86, 104): [pt(f, x, y, FERRO[1]) or pt(f, x, y + 1, FERRO[3]) for x in range(12, 166) if topo(x) < y]
    [pt(f, x, topo(x) + j, FERRO[0 if j == 0 else 1 if j < 2 else 3]) for x in range(10, 168) for j in range(4)]; im.alpha_composite(f)
    for x, y in ((31, 70), (66, 40), (117, 48), (134, 90)): [pt(im, x + j, y + 11 - j, (255, 255, 255, 120)) for j in range(9)]
    t = tela(w, h); pau(t, 98, 68, 118, 80, 6, PAU, 3510); pau(t, 100, 80, 118, 66, 6, VELHO, 3511); im.alpha_composite(contorno(t)); t = tela(w, h); blocos(t, 8, base - 22, 170, base, 3512, PEDRA, 11); im.alpha_composite(contorno(t))
    t = tela(w, h); b.ret(t, 74, base - 58, 29, 58, PAU[2]); b.ret(t, 77, base - 54, 23, 30, ROXO[2]); b.ret(t, 88, base - 54, 2, 30, PAU[2]); b.ret(t, 77, base - 40, 23, 2, PAU[2]); [b.ret(t, 77 + i * 6, base - 21, 5, 20, PAU[1 if i % 2 else 2]) for i in range(4)]; b.ret(t, 97, base - 26, 3, 3, FERRO[0]); im.alpha_composite(contorno(t)); q = limo(im.copy(), 3513, .28)
    for y in range(h):                                                          # o vidro fica limpo: alguém passa pano nele
        for x in range(w): im.putpixel((x, y), q.getpixel((x, y))) if y > base - 24 or y < topo(x) + 5 else None
    return im, base


def secador():
    """Ervas de cabeça para baixo, cada maço amarrado de um jeito. 112x92."""
    w, h, base = 112, 92, 84; im = tela(w, h); t = tela(w, h); pau(t, 12, base, 18, 16, 6, PAU, 3520, 1); pau(t, 100, base, 95, 18, 6, PAU, 3521, -1); pau(t, 6, 22, 106, 20, 5, PAU, 3522, 2); pau(t, 14, 52, 98, 51, 4, PAU, 3523, 1); im.alpha_composite(contorno(t)); r = random.Random(3524)
    C = ([c(x) for x in ("#b9c98a", "#7f9a5c", "#55703f")], [c(x) for x in ("#c9b0e8", "#8d72b4", "#5e4a80")], [c(x) for x in ("#e8dfb8", "#b8a878", "#7f7350")], [c(x) for x in ("#e0a08a", "#a8685c", "#743f42")], [c(x) for x in ("#a8d0d0", "#68989c", "#42686e")])
    for y0, xs in ((23, range(20, 98, 13)), (53, range(27, 92, 15))):
        for i, x in enumerate(xs):
            L = r.randrange(16, 26); q = C[(i * 2 + (y0 > 40)) % 5]; t = tela(w, h); b.ret(t, x, y0, 1, 4, PANO[1])
            for f in range(7): a = (f - 3) * .16; [pt(t, x + a * j + math.sin(j * .5 + f) * .7, y0 + 4 + j, q[0 if (j + f) % 4 == 0 else 1 if f < 4 else 2]) for j in range(L - abs(f - 3) * 2)]
            b.ret(t, x - 2, y0 + 5, 5, 2, VINHO[0] if i % 2 else PANO[0]); im.alpha_composite(contorno(t))
    return im, base


def caldeirao(k):
    """Ferve sozinho. O cheiro é de alecrim. 76x98."""
    w, h, base = 76, 98, 88; im = tela(w, h); t = tela(w, h); [pau(t, 38 + s * 26, base - 2, 38 + s * 4, 14, 4, VELHO, 3530 + s) for s in (-1, 1)]; pau(t, 36, base - 14, 39, 12, 4, VELHO, 3533); im.alpha_composite(contorno(t)); t = tela(w, h); [pau(t, 24 + i * 7, base - 1, 34 + i * 3, base - 9, 5, PAU, 3535 + i) for i in range(5)]; im.alpha_composite(contorno(t))
    for i in range(9):
        x = 25 + i * 3.2; a = 9 + 5 * math.sin(k * .8 + i * 1.7)
        for y in range(int(a)): pt(im, x + math.sin(y * .5 + k) * 1.2, base - 7 - y, FOGO[2 if y > a * .6 else 1 if y > a * .25 else 0])
    t = tela(w, h); elipse(t, 38, base - 26, 19, 15, lambda x, y, e: FERRO[1 if x < 32 and y < base - 26 else 2 if x < 46 else 3]); b.ret(t, 17, base - 38, 42, 5, FERRO[1]); b.ret(t, 17, base - 38, 42, 1, FERRO[0]); im.alpha_composite(contorno(t)); elipse(im, 38, base - 37, 17, 3, lambda x, y, e: ROXO[1 if (int(x) + k) % 7 < 2 else 2]); b.ret(im, 37, 14, 1, base - 52, FERRO[2])
    for i in range(5):                                                          # vapor em volutas
        g = (k / 8 + i / 5) % 1; x, y, a = 38 + math.sin(g * 6 + i * 2) * 8, base - 42 - g * 40, 2.5 + g * 4
        elipse(im, x, y, a, a * .8, lambda u, z, e, g=g: ROXO[1][:3] + (int(170 * (1 - g)),) if e < .8 else ROXO[2][:3] + (int(120 * (1 - g)),))
    return im, base


def canteiro(q):
    """Ervas de remédio, com plaquinha. 108x56."""
    w, h, base = 108, 56, 48; im = tela(w, h); t = tela(w, h); b.ret(t, 6, 26, 96, 18, c("#4a3830")); n = b.ruido(3540 + q, 3); [pt(t, x, y, c("#5d473a") if n(x, y) > .6 else c("#382a28") if n(x, y) < .3 else c("#4a3830")) for x in range(6, 102) for y in range(26, 44)]
    for y in (24, 43): pau(t, 4, y, 104, y + 1, 5, PAU if y > 30 else VELHO, 3541 + y)
    for x in (6, 102): pau(t, x, 46, x, 22, 5, PAU, 3545 + x)
    im.alpha_composite(contorno(t)); r = random.Random(3546 + q); F = (("#dfe8ff", "#8fa8e8", "#5a6cb8"), ("#f4ecff", "#c9a0f0", "#8a5cc4"), ("#fffbe0", "#f0d890", "#b89a50"))[q]
    for fila in (30, 39):
        for x in range(14, 98, 8 if q != 1 else 10):
            a = r.randrange(8, 17); X = x + r.randrange(-1, 2); [pt(im, X + math.sin(j * .4 + x) * .8, fila - j, MUSGO[1 if j % 2 else 2]) for j in range(a)]; [pt(im, X + s * z, fila - 3 - z - j, MUSGO[0 if s < 0 else 1]) for s in (-1, 1) for z in range(1, 4) for j in (0, 4)]
            Y = fila - a
            if q == 0: [pt(im, X + i, Y + j, c(F[0 if i + j < 0 else 1 if abs(i) + abs(j) < 2 else 2])) for i in range(-2, 3) for j in range(-1, 2) if abs(i) + abs(j) < 3]
            elif q == 1: [pt(im, X + (j % 2) * (1 if j % 4 < 2 else -1), Y + j, c(F[min(2, j // 3)])) for j in range(-3, 6)]
            else: [pt(im, X + i, Y + 1 + abs(i) + j, c(F[0 if j == 0 else 1])) for i in range(-2, 3) for j in range(2)]
    t = tela(w, h); pau(t, 90, 46, 90, 30, 3, PAU, 3550); b.ret(t, 82, 25, 17, 9, PAU[0]); b.ret(t, 85, 28, 9, 1, LINHA); b.ret(t, 85, 31, 6, 1, LINHA); im.alpha_composite(contorno(t)); return im, base


def cerca_galho(q=0):
    """Cerca trançada, da altura do joelho. 104x40."""
    w, h, base = 104, 40, 34; im = tela(w, h); t = tela(w, h); r = random.Random(3560 + q)
    for i, y in enumerate((14, 18, 22, 26)): pau(t, 3, y + r.randrange(-1, 2), 101, y + r.randrange(-1, 2), 4, (PAU, VELHO)[i % 2], 3561 + i, r.uniform(-1.4, 1.4))
    for i, x in enumerate(range(7, 102, 15)): pau(t, x, base, x + r.randrange(-2, 3), r.randrange(3, 9), 5, VELHO, 3570 + i)
    im.alpha_composite(contorno(t)); return ru.musgo(im, 3575 + q, .22, .8), base


def totem(q):
    """Aviso da Morgana aos bichos: até aqui. 48x104."""
    w, h, base = 48, 104, 98; im = tela(w, h); t = tela(w, h); pau(t, 24, base, 23, 14, 6, VELHO, 3580 + q, (2, -2)[q]); pau(t, 8, 30 + q * 4, 40, 27, 4, VELHO, 3582 + q, 1); im.alpha_composite(contorno(t)); t = tela(w, h)
    elipse(t, 23, 14, 8, 8, lambda x, y, e: OSSO[0 if x + y < 35 else 1]); [b.ret(t, x, 14, 3, 3, BREU) for x in (18, 25)]; [pau(t, 23 + s * 6, 10, 23 + s * 13, 1, 3, OSSO, 3584, 0, .5) for s in (-1, 1)] if q else [pt(t, x, 21 + x % 2, BREU) for x in range(19, 28)]; im.alpha_composite(contorno(t)); r = random.Random(3586 + q)
    for i, x in enumerate((10, 16, 32, 38)):
        L = r.randrange(18, 36); cor = (VINHO, PANO, ROXO[1:], PANO)[i]; [pt(im, x + math.sin(j * .25 + i) * 1.6 + s, 31 + j, cor[0 if s == 0 else 1]) for j in range(L) for s in (0, 1)]
    for i in range(3): b.ret(im, 21, 46 + i * 12, 6, 3, VINHO[i % 2])
    return ru.musgo(im, 3588 + q, .20, .85), base


def santuario(k):
    """Nicho de pedra na beira do caminho. Sempre tem vela, e nunca se vê quem põe. 72x104."""
    w, h, base = 72, 104, 96; im = tela(w, h); t = tela(w, h); blocos(t, 14, 34, 58, base - 8, 3600, CAL, 12); b.ret(t, 8, base - 10, 56, 10, CAL[2]); b.ret(t, 8, base - 10, 56, 2, CAL[0])
    for y in range(22): m_ = 4 + 25 * y / 21; b.ret(t, int(36 - m_), 13 + y, int(m_ * 2), 1, CAL[1 if y > 17 else 2 if y % 6 else 3])
    im.alpha_composite(contorno(t))
    for y in range(44, 84): m_ = 13 if y > 56 else 13 * math.sqrt(max(0, 1 - ((56 - y) / 13) ** 2)); b.ret(im, int(36 - m_) - 1, y, int(m_ * 2) + 2, 1, LINHA); b.ret(im, int(36 - m_), y, int(m_ * 2), 1, c("#2a1c26"))
    elipse(im, 36, 66, 11, 14, lambda x, y, e: c("#6b3a2c") if e < .5 else c("#43262a")); s = tela(w, h)
    for y in range(52, 82): m_ = 3 + (y - 52) * .13; [pt(s, 36 + x, y, CAL[0 if x < 0 else 2]) for x in range(int(-m_), int(m_) + 1)]
    elipse(s, 36, 51, 3, 3.4, lambda x, y, e: CAL[1]); im.alpha_composite(contorno(s))
    for i, (x, y, a) in enumerate(((26, 84, 6), (31, 85, 4), (42, 85, 7), (47, 84, 4), (16, base + 2, 8), (56, base + 2, 6))):
        b.ret(im, x - 2, y - a - 1, 5, a + 2, LINHA); b.ret(im, x - 1, y - a, 3, a, CERA[1]); b.ret(im, x - 1, y - a, 1, a, CERA[0]); z = (k + i) % 4; b.ret(im, x, y - a - 5 + (z == 1), 1, 5 - (z == 1), FOGO[1]); pt(im, x, y - a - 2, FOGO[0]); pt(im, x + (z == 2) - (z == 3), y - a - 3, FOGO[2])
    q = limo(im.copy(), 3605, .30); [im.putpixel((x, y), q.getpixel((x, y))) for y in range(h) for x in range(w) if y < 42 or x < 20 or x > 52 and y < 90]; hera(im, 16, 30, 40, 3606); return im, base


# ------------------------------------------------------------------ a mata
def arvore_ancia(q):
    """Árvore de muitas vidas, com o tronco aberto. 300x316."""
    w, h, base = 300, 316, 300; im = tela(w, h); t = tela(w, h); r = random.Random(3700 + q); cx = 150
    for i, (dx, y1, e) in enumerate(((-86, 6, 17), (-48, 10, 20), (54, 9, 20), (92, 5, 16), (-16, 12, 15), (24, 12, 15))): raiz(t, [(cx + dx * .12, base - 74), (cx + dx * .42, base - 34), (cx + dx * .74, base - 12), (cx + dx, base + y1 - 4)], e, 3701 + i + q * 9, 4)
    raiz(t, [(cx, base - 10), (cx - 5 + q * 10, base - 90), (cx + 7 - q * 10, base - 160), (cx, 96)], 62, 3710 + q, 40)
    for i, (dx, y1) in enumerate(((-84, 92), (78, 84), (-46, 56), (50, 50))): raiz(t, [(cx, 150), (cx + dx * .5, 124), (cx + dx, y1)], 20, 3712 + i + q * 7, 7)
    im.alpha_composite(contorno(t)); n = b.ruido(3716 + q, 4)
    for y in range(base - 84, base - 14):                                        # o oco
        m_ = 14 * math.sin((y - base + 84) / 70 * math.pi) ** .7 + (n(y, 3) - .5) * 4
        for x in range(int(cx - m_), int(cx + m_)): pt(im, x + (3 if q else -3), y, LINHA if abs(x - cx) > m_ - 2 else BREU)
    B = [(cx + dx, y, a, d) for dx, y, a, d in ((-104, 104, 30, 24), (102, 100, 31, 24), (-82, 78, 34, 28), (80, 74, 34, 28), (-52, 54, 36, 29), (50, 50, 36, 29), (-20, 38, 36, 28), (18, 36, 35, 28), (-70, 112, 32, 23), (70, 108, 32, 23), (-34, 86, 36, 30), (36, 84, 36, 30), (0, 66, 38, 32), (-36, 118, 30, 20), (36, 116, 30, 20), (0, 104, 34, 26))]; veg.copa(im, veg.A1, B[::-1] if q else B, 11 + q)
    for i in range(20): x = r.randrange(34, 266); y = next((y for y in range(170, 60, -1) if im.getpixel((x, y))[3] and not im.getpixel((x, y + 2))[3]), None); y and hera(im, x, y - 2, r.randrange(14, 52), 3720 + i + q * 30, .7)
    return limo(im, 3750 + q, .16, lambda x, y: y > 130), base


def arco_raiz():
    """Duas raízes que se encontram por cima da trilha. 290x206."""
    w, h, base = 290, 206, 194; im = tela(w, h); t = tela(w, h)
    raiz(t, [(34, base + 4), (44, 130), (76, 66), (146, 40), (214, 62), (250, 128), (258, base + 4)], 34, 3800, 32); raiz(t, [(18, base + 2), (36, 150), (52, 92), (104, 46), (150, 28)], 15, 3801, 8); raiz(t, [(274, base + 2), (262, 160), (240, 96), (196, 48), (140, 26)], 16, 3802, 7)
    for i, P in enumerate((((40, base - 20), (12, base - 8), (4, base + 6)), ((52, base - 24), (76, base - 6), (86, base + 6)), ((252, base - 20), (230, base - 4), (216, base + 6)), ((262, base - 26), (282, base - 4), (286, base + 6)))): raiz(t, P, 14, 3803 + i, 4)
    im.alpha_composite(contorno(t)); r = random.Random(3810)
    for i in range(17): x = r.randrange(84, 214); y = next((y for y in range(30, 110) if im.getpixel((x, y))[3] and not im.getpixel((x, y + 2))[3]), None); y and hera(im, x, y - 3, r.randrange(12, 44), 3811 + i)
    im = limo(im, 3830, .30)
    for n_, x, y in (("arbusto1", 60, 26), ("arbusto2", 150, 8), ("arbusto5", 210, 34), ("arbusto2", 18, 96)): im.alpha_composite(pronta(n_), (x, y))
    return im, base


def tronco_musgo(q=0):
    """Tronco que caiu e virou canteiro de cogumelo. 140x62."""
    w, h, base = 140, 62, 52; im = tela(w, h); t = tela(w, h); raiz(t, [(12, 40), (50, 36), (96, 38), (126, 34)] if not q else [(128, 42), (90, 36), (46, 40), (14, 34)], 25, 3850 + q, 19); im.alpha_composite(contorno(t)); x = 126 if not q else 15; elipse(im, x, 34, 6, 10, lambda i, j, e: LINHA if e > .84 else CERA[2] if int(e * 6) % 2 else PAU[1]); im = ru.musgo(im, 3852 + q, .56, .3); s = tela(w, h)
    for x, y, a in ((34, 45, 4), (41, 48, 3), (76, 22, 4), (84, 24, 3), (104, 46, 5)): b.ret(s, x, y - 2, 2, 6, CERA[0]); elipse(s, x + 1, y - 3, a, a * .7, lambda i, j, e, y=y: c("#b8685a") if j < y - 3 else c("#7f4248"))
    im.alpha_composite(contorno(s)); return im, base


def rochedo(q):
    """Pedras grandes que ninguém tirou do lugar. 150x118."""
    im = tela(150, 122); P = (((58, 62, 40, 38), (104, 74, 34, 32), (30, 92, 22, 18), (82, 98, 26, 16)), ((78, 54, 46, 40), (32, 82, 26, 26), (118, 88, 24, 22), (72, 100, 28, 14)))[q]
    for i, (x, y, a, d) in enumerate(P): cv.bloco_de_pedra(im, x, y, a, d, 3860 + i * 5 + q * 40)
    cv.musgo_no_alto(im, 3880 + q, 100); return ru.musgo(im, 3882 + q, .30, .8), 112


def cogumelos_luz(q):
    """Brilham quando ninguém fala. Mostram o caminho para quem anda devagar. 54x46."""
    im = tela(54, 48); t = tela(54, 48)
    for i, (x, y, a) in enumerate((((16, 40, 7), (29, 42, 10), (41, 40, 6), (22, 44, 4)), ((14, 42, 5), (25, 40, 8), (38, 43, 9), (46, 40, 4)))[q]):
        alt = int(a * 1.7); [b.ret(t, x - 1, y - alt, 3, alt, CIANO[1]), b.ret(t, x + 1, y - alt, 1, alt, CIANO[2])]
        for j in range(int(a * .8)): m_ = a * math.sqrt(max(0, 1 - ((a * .8 - j) / (a * .8)) ** 2)); [pt(t, x + u, y - alt - int(a * .8) + j + 1, CIANO[0 if u < -m_ * .2 and j < a * .5 else 1 if u < m_ * .5 else 2]) for u in range(int(-m_), int(m_) + 1)]
        [pt(t, x + u, y - alt - 2, CIANO[0]) for u in (-a // 2, a // 3)]
    im.alpha_composite(contorno(t)); return im, 42


def raizes_chao(q):
    """Raízes que saem da terra e voltam. Ficam no chão."""
    w, h = ((150, 70), (116, 88), (180, 60))[q]; im = tela(w, h); t = tela(w, h); r = random.Random(3900 + q)
    for i in range(4 + q): a, z = r.uniform(.1, .4), r.uniform(.6, .95); y = r.uniform(.2, .8); raiz(t, [(w * a, h * y), (w * (a + z) / 2, h * (y + r.uniform(-.25, .25))), (w * z, h * min(.92, max(.1, y + r.uniform(-.3, .3))))], r.randrange(6, 11), 3901 + i + q * 7, 2)
    im.alpha_composite(contorno(t)); return limo(im, 3920 + q, .20), h // 2


def folhico(q):
    """Folha podre e terra úmida: o chão de quem mora embaixo de árvore. Fica no chão."""
    w, h = ((170, 104), (120, 80), (220, 90))[q]; im = tela(w, h); n, f, g = b.ruido(3930 + q, 20), b.ruido(3933 + q, 2.2), b.ruido(3936 + q, 7); F = [c(x) for x in ("#7a6248", "#5c4a3c", "#443833", "#33302f")]
    for y in range(h):
        for x in range(w):
            e = math.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) + (n(x, y) - .5) * .9
            if e < .82 and (e < .50 or f(x, y) > (e - .50) * 2.4): k = f(x * 1.3, y * 1.6) + (g(x, y) - .5) * .6; im.putpixel((x, y), F[0 if k > .82 else 1 if k > .55 else 2 if k > .28 else 3][:3] + (215,))
    return im, h // 2


def musgo_chao(q):
    """Mancha de musgo escuro que deixa ver o chão por baixo: tira a cara de tapete liso. Fica no chão."""
    w, h = ((300, 170), (210, 130), (360, 150))[q]; im = tela(w, h); n, f = b.ruido(3950 + q, 34), b.ruido(3953 + q, 3.2)
    for y in range(h):
        for x in range(w):
            e = math.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) + (n(x, y) - .5) * 1.1
            if e < .80 and (e < .62 or f(x, y) > (e - .62) * 4): im.putpixel((x, y), (24, 52, 54, 96 if e < .46 and f(x, y) > .30 else 62))
    return im, h // 2


_c = lambda w, h=12, d=0: [(-w // 2, d, w, h)]
FICHAS = {
    "colunata": (colunata, 0, [(-224, 2, 448, 26)], 34, None), "colunata2": (lambda: colunata(True), 0, [(-224, 2, 448, 26)], 34, None), "coluna_solta1": (lambda: coluna_solta(2), 0, _c(26, 12, 2), 0, None), "coluna_solta2": (lambda: coluna_solta(3), 0, _c(26, 12, 2), 0, None), "coluna_deitada": (coluna_deitada, 0, _c(72, 14, 2), 0, None),
    "lajes1": (lambda: lajes(0), 0, [], 0, None), "lajes2": (lambda: lajes(1), 0, [], 0, None), "lajes3": (lambda: lajes(2), 0, [], 0, None), "espelho_dagua": (espelho_dagua, 4, [(-160, 2, 114, 116), (46, 2, 114, 116), (-46, 30, 92, 88)], 0, (0, 60, .5, 5.0, "ciano")),
    "casa_raiz1": (lambda: casa_raiz(0), 0, _c(146, 50, 2), 50, None), "casa_raiz2": (lambda: casa_raiz(1), 0, _c(122, 50, 2), 50, (-18, 100, .85, 3.6)), "casa_raiz3": (lambda: casa_raiz(2), 0, _c(140, 48, 2), 48, None), "poco_raiz": (poco_raiz, 0, _c(66, 24), 0, None), "cadeira_na_porta": (cadeira_na_porta, 0, _c(24, 10), 0, None),
    "charco1": (lambda: charco(0), 0, [], 0, None), "charco2": (lambda: charco(1), 0, [], 0, None), "charco3": (lambda: charco(2), 0, [], 0, None), "passarela1": (lambda: passarela(True), 0, [], 0, None), "passarela2": (lambda: passarela(False, 9), 0, [], 0, None),
    "casa_brejo": (casa_brejo, 0, [(-72, 14, 118, 44)], 46, (52, 62, 1.0, 4.6)), "sinos_mudos": (sinos_mudos, 6, [(-42, 0, 12, 10), (32, 0, 12, 10)], 0, None), "toca_lobo": (toca_lobo, 0, [(-88, 2, 64, 40), (26, 2, 64, 40), (-26, 22, 54, 22)], 40, None), "torre_caida": (torre_caida, 0, _c(212, 22, 2), 0, None),
    "ossos1": (lambda: ossos(0), 0, [], 0, None), "ossos2": (lambda: ossos(1), 0, [], 0, None), "torre_vigia": (torre_vigia, 0, [(-58, 2, 14, 12), (46, 2, 14, 12), (-12, 0, 28, 8)], 60, None),
    "estufa": (estufa, 0, _c(164, 44, 2), 46, (0, 44, 1.1, 4.6, "roxo")), "secador": (secador, 0, _c(96, 8), 0, None), "caldeirao": (caldeirao, 8, _c(52, 16), 0, (0, 18, .9, 3.2)), "canteiro1": (lambda: canteiro(0), 0, _c(98, 20), 0, None), "canteiro2": (lambda: canteiro(1), 0, _c(98, 20), 0, None), "canteiro3": (lambda: canteiro(2), 0, _c(98, 20), 0, None),
    "cerca_galho": (cerca_galho, 0, _c(98, 7), 0, None), "totem1": (lambda: totem(0), 0, _c(10, 8), 0, None), "totem2": (lambda: totem(1), 0, _c(10, 8), 0, None), "santuario": (santuario, 4, _c(52, 16), 0, (0, 26, .9, 3.4)),
    "arvore_ancia1": (lambda: arvore_ancia(0), 0, _c(78, 24, 2), 96, None), "arvore_ancia2": (lambda: arvore_ancia(1), 0, _c(78, 24, 2), 96, None), "arco_raiz": (arco_raiz, 0, [(-142, 2, 58, 26), (78, 2, 62, 26)], 44, None), "tronco_musgo1": (tronco_musgo, 0, _c(116, 14, 2), 0, None), "tronco_musgo2": (lambda: tronco_musgo(1), 0, _c(116, 14, 2), 0, None),
    "rochedo1": (lambda: rochedo(0), 0, _c(118, 34, 2), 0, None), "rochedo2": (lambda: rochedo(1), 0, _c(118, 34, 2), 0, None), "cogumelos_luz1": (lambda: cogumelos_luz(0), 0, _c(20, 6), 0, (0, 14, .8, 2.6, "ciano")), "cogumelos_luz2": (lambda: cogumelos_luz(1), 0, _c(20, 6), 0, (0, 14, .8, 2.6, "ciano")),
    **{f"raizes{q + 1}": ((lambda q=q: raizes_chao(q)), 0, [], 0, None) for q in range(3)}, **{f"folhico{q + 1}": ((lambda q=q: folhico(q)), 0, [], 0, None) for q in range(3)}, **{f"musgo{q + 1}": ((lambda q=q: musgo_chao(q)), 0, [], 0, None) for q in range(3)},
}
PLANAS = tuple(n for n, f in FICHAS.items() if not f[2])
COM_COR = ("estufa", "caldeirao", "canteiro1", "canteiro2", "canteiro3", "cogumelos_luz1", "cogumelos_luz2", "espelho_dagua", "secador", "charco1", "charco2", "charco3", "musgo1", "musgo2", "musgo3")      # a tinta da região não muda a cor destas
ru.FICHAS.update(FICHAS); ru.MUDA["colunata"] = "colunata2"
ru.SOM.update({"colunata": "Whisper", "toca_lobo": "Breath", "sinos_mudos": "FarCreak", "torre_vigia": "FarCreak", "espelho_dagua": "Whisper"})

if __name__ == "__main__":
    import regioes as rg
    H = Image.open(f"{ru.m.SAIDA}/heroi.png").convert("RGBA").crop((14, 10, 66, 70)); s = Image.new("RGBA", (1960, 1900), (92, 132, 122, 255)); x = y = 8; alto = 0
    for n, f in sorted(FICHAS.items(), key=lambda q: -ru.desenhar(q[0])[0][0].height):
        im = ru.desenhar(n)[0][-1 if f[1] else 0]; im = im if n in COM_COR else rg.recolorir(im, "sombra")
        if x + im.width > 1950: x, y, alto = 8, y + alto + 8, 0
        s.alpha_composite(im, (x, y)); x += im.width + 12; alto = max(alto, im.height)
    s.alpha_composite(H, (1890, 1830)); s.crop((0, 0, 1960, min(1900, y + alto + 10))).convert("RGB").save(sys.argv[1]); print(y + alto)
