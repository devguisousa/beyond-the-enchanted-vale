"""Personagem de teste, adulto de 48 px: esqueleto articulado desenhado direto na grade de pixels.

As poses são escritas em um corpo de 56 px e reduzidas por X() e Y(). Vistas: frente 3/4, lado e costas 3/4. O outro lado é espelhado.
Animações com 8 quadros: parado, andar e correr.
O corpo é feito de peças com 5 tons por material; a cabeça é desenhada à mão.
"""
import math
import os
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "png")
T = 64
CHAO = 60
LUZ = (-.55, -.66, .51)
EX, EY, ER = .97, .80, .90       # redução do corpo; a cabeça é desenhada no tamanho final


def X(x):
    return 32 + (x - 32) * EX


def Y(y):
    return CHAO - (CHAO - y) * EY

# material: 5 tons do claro ao escuro + contorno
BASE = {
    "casaco": ("#86b3ab", "#4f8288", "#34606d", "#244556", "#182f41", "#0f1c2b"),
    "forro": ("#6d5a5c", "#574449", "#43323a", "#33252f", "#251a25", "#170f19"),
    "camisa": ("#fdf5de", "#e9dab8", "#c5ad8d", "#947a6c", "#604b4c", "#33262e"),
    "cachecol": ("#f3aa62", "#d3743d", "#a94c31", "#77312d", "#4b2029", "#2a121c"),
    "couro": ("#d3a56c", "#a37145", "#774c36", "#52332c", "#352026", "#211319"),
    "calca": ("#a8967c", "#7c6d5f", "#5b4f4a", "#3f363b", "#2a232c", "#19141d"),
    "bota": ("#b9825a", "#85573c", "#5e3b30", "#402829", "#29191f", "#180e15"),
    "metal": ("#fbe6a2", "#dcb25a", "#a5773a", "#6e4a2d", "#46302a", "#2a1c1c"),
    "pele": ("#fcdfc0", "#eab894", "#c6866c", "#8f554b", "#653a3b", "#43242b"),
    "cabelo": ("#dba063", "#ad6d3f", "#7f4931", "#572f29", "#381d22", "#201019"),
    "olho": ("#fbf4e6", "#5f8a96", "#23161f", "#23161f", "#23161f", "#23161f"),
}
CABELO = {"a": 0, "b": 1, "c": 2, "d": 3, "e": 4}
PELE = {"1": 0, "2": 1, "3": 2, "4": 3}
OLHO = {"W": 0, "I": 1, "K": 2}

CAB_FRENTE = """
........bbb......c....
......baabbbcc.cc.....
....bbaabbbbcccccd.c..
...baaabbbabbccccccd..
..baaabbbaabbcccccddd.
.cbabbbaabbbccccddcdd.
.cbbbcbabbccbccdccddd.
.cbcb2cbbc1ccbcddccd..
..cbc21cb111ccbddcdde.
...cdd1111ddd1cddcdd..
...21K1111WK12c3d2de..
...21K1112WK122c323d..
....121121111223342...
....1112211122233d....
.....1113321222334....
......111122223344....
........22333344......
.........333444.......
""".split()
CAB_LADO = """
.........bbb..........
....c..baabbbbc.......
...cccbaabbbbbbbb.....
..c.cbaabbbabbbbbbc...
...cbaabbbaabbbbbbbc..
..dcbbbbabbbcbbcbb1b..
.d.cbbcbbbccbcb1c11...
..dccbcbbccdcb111c1...
.dddccbcc3dc111ddd....
...ddcdc323c111WK1....
...dddcd2332111WK1....
....dddd33321111112...
.....ddd.3322111111...
.........433221332....
.........4433222211...
........4443333222....
........44433333......
.........444333.......
""".split()
CAB_COSTAS = """
.........bbb.....c....
.....c.baabbbcc.cc....
....bbbaabbbbccccccd..
...baaabbbbbbccccccdd.
..baaabbbabbbbccccccd.
.bbabbbaabbbbccccddcd.
.cbbbbbabbbcbcccdccddd
.cbbbcbbbbbcbccccdccd.
..cbbcbbbbccbccdccddd.
.22cbccbbbccccdcddcd..
.232cbbcbbcccdccdddd..
..33dcbccbccdccdcdde..
....ddccdccddcdddd....
.....dd.ddcdd.ddd.....
.......d33d33d........
.......333344.........
.......333444.........
""".split()


def lerp(a, b, t):
    return a + (b - a) * t


def mix(p, q, t):
    return (lerp(p[0], q[0], t), lerp(p[1], q[1], t))


def tom_de(v):
    return 0 if v > .9 else 1 if v > .66 else 2 if v > .22 else 3 if v > -.22 else 4


class Tela:
    def __init__(self):
        self.p = {}

    def peca(self, pts, halo=2):
        """Aplica uma peça e escurece o que fica encostado atrás dela."""
        if halo:
            for (x, y) in pts:
                for i, j in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                    q = (x + i, y + j)
                    if q in self.p and q not in pts:
                        m, t = self.p[q]
                        if m != "olho":
                            self.p[q] = (m, min(4, max(t, 2) + (halo if i + j > 0 else halo - 1)))
        self.p.update(pts)

    def imagem(self, paleta):
        im = Image.new("RGBA", (T, T), (0, 0, 0, 0))
        for (x, y), (m, t) in self.p.items():
            if 0 <= x < T and 0 <= y < T:
                im.putpixel((x, y), paleta[m][t])
        for (x, y), (m, t) in self.p.items():
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + i, y + j)
                if q not in self.p and 0 <= q[0] < T and 0 <= q[1] < T:
                    im.putpixel(q, paleta[m][5])
        return im


def capsula(a, ra, b, rb, mat, ajuste=0.0, faixa=None):
    """Membro cônico entre dois pontos. faixa(t) pode trocar material/tom ao longo do eixo."""
    a, b, ra, rb = (X(a[0]), Y(a[1])), (X(b[0]), Y(b[1])), ra * ER, rb * ER
    pts = {}
    rm = max(ra, rb) + 1
    dx, dy = b[0] - a[0], b[1] - a[1]
    c2 = dx * dx + dy * dy or 1e-6
    for y in range(int(min(a[1], b[1]) - rm), int(max(a[1], b[1]) + rm) + 2):
        for x in range(int(min(a[0], b[0]) - rm), int(max(a[0], b[0]) + rm) + 2):
            t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / c2))
            cx, cy, r = a[0] + dx * t, a[1] + dy * t, lerp(ra, rb, t)
            nx, ny = (x - cx) / r, (y - cy) / r
            d = nx * nx + ny * ny
            if d <= 1.0 and y <= CHAO:
                v = nx * LUZ[0] + ny * LUZ[1] + math.sqrt(1 - d) * LUZ[2] + ajuste
                m, k = mat, tom_de(v * 1.12)
                if faixa:
                    f = faixa(t, nx, k)
                    if f:
                        m, k = f
                pts[(x, y)] = (m, k)
    return pts


def painel(topo_e, topo_d, base_e, base_d, mat, tom, curva=0.0):
    """Pano entre duas bordas; tom(u, v) devolve um tom ou (material, tom)."""
    topo_e, topo_d, base_e, base_d = ((X(p[0]), Y(p[1])) for p in (topo_e, topo_d, base_e, base_d))
    pts = {}
    y0 = min(topo_e[1], topo_d[1])
    y1 = max(base_e[1], base_d[1])
    for y in range(round(y0), round(y1) + 1):
        ve = (y - topo_e[1]) / max(1e-6, base_e[1] - topo_e[1])
        vd = (y - topo_d[1]) / max(1e-6, base_d[1] - topo_d[1])
        if ve < -.05 and vd < -.05:
            continue
        ce, cd = max(0, min(1, ve)), max(0, min(1, vd))
        xe = lerp(topo_e[0], base_e[0], ce) - curva * math.sin(ce * math.pi)
        xd = lerp(topo_d[0], base_d[0], cd) + curva * math.sin(cd * math.pi)
        for x in range(round(xe), round(xd) + 1):
            u = (x - xe) / max(1e-6, xd - xe)
            v = ve * (1 - u) + vd * u
            if v > 1.04 or v < -.04:
                continue
            k = tom(max(0, min(1, u)), max(0, min(1, v)))
            pts[(x, y)] = k if isinstance(k, tuple) else (mat, k)
    return pts


def dobras(claro=.18, freq=2.4, fase=0.0, base=2, forca=.62):
    """Pano iluminado da esquerda, com dobras verticais que abrem para baixo."""
    def f(u, v):
        s = .85 - 1.35 * abs(u - claro) + forca * math.sin((u * freq + fase) * 2 * math.pi) * (.25 + .75 * v) - .12 * v
        return tom_de(s)
    return f


def cabeca(t, linhas, x, y, pisca=False, solto=0):
    pts = {}
    for j, l in enumerate(linhas):
        for i, c in enumerate(l):
            if c == ".":
                continue
            if c in CABELO:
                m = ("cabelo", CABELO[c])
            elif c in PELE:
                m = ("pele", PELE[c])
            else:
                m = ("olho", OLHO[c])
                if pisca:
                    m = ("pele", 1) if j == PISCA_LINHA[id(linhas)] else ("pele", 3)
            xx, yy = x + i, y + j
            if solto and j < 3 and c in "cd" and i > 13:      # mecha solta acompanha o passo
                yy += solto
            pts[(xx, yy)] = m
    t.peca(pts, 2)


PISCA_LINHA = {id(CAB_FRENTE): 11, id(CAB_LADO): 10, id(CAB_COSTAS): -1}


def joelho(h, a, l1, l2, lado):
    dx, dy = a[0] - h[0], a[1] - h[1]
    d = min(math.hypot(dx, dy), l1 + l2 - .01)
    k = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    al = math.sqrt(max(0, l1 * l1 - k * k))
    ux, uy = dx / d, dy / d
    return (h[0] + ux * k + uy * al * lado, h[1] + uy * k - ux * al * lado)


def passada(f, correr):
    """Posição do pé no ciclo: avanço (-1 a 1), altura (0 a 1) e inclinação."""
    f %= 1
    apoio = .36 if correr else .56
    if f < apoio:
        u = f / apoio
        s = 1 - 2 * u
        return s, 0.0, (.35 * (1 - u * 5) if u < .2 else -.75 * (u - .7) / .3 if u > .7 else 0)
    u = (f - apoio) / (1 - apoio)
    s = -math.cos(math.pi * (u ** .9))
    alt = math.sin(math.pi * u ** .8)
    return s, alt, (-.9 * (1 - u * 2) if u < .5 else .35 * (u - .5) * 2)


def bota_faixa(t, nx, k):
    if t > .40:
        if t < .52:
            return ("couro", max(0, k - 1))
        return ("bota", k)


def perna(t, quadril, tornozelo, joel, pe, escuro=0.0):
    t.peca(capsula(quadril, 3.5, joel, 2.9, "calca", -escuro), 1)
    t.peca(capsula(joel, 2.9, tornozelo, 2.3, "calca", -escuro, bota_faixa), 0)
    alto = capsula(mix(joel, tornozelo, .46), 3.15, mix(joel, tornozelo, .56), 3.05, "couro", -escuro + .1)
    t.peca(alto, 0)
    t.peca(capsula(tornozelo, 2.35, pe, 2.0, "bota", -escuro + .08), 0)


def braco(t, ombro, cotovelo, mao, escuro=0.0):
    def manga(tt, nx, k):
        if .30 < tt < .42 and k < 3:
            return ("casaco", k + 1)
    t.peca(capsula(ombro, 3.0, cotovelo, 2.6, "casaco", -escuro + .05, manga), 2)
    def punho(tt, nx, k):
        if tt > .74:
            return ("casaco", max(0, k - 1))
        if .58 < tt <= .74:
            return ("casaco", min(4, k + 1))
    t.peca(capsula(cotovelo, 2.6, mix(cotovelo, mao, .74), 3.2, "casaco", -escuro + .05, punho), 1)
    d = math.hypot(mao[0] - cotovelo[0], mao[1] - cotovelo[1]) or 1
    u = ((mao[0] - cotovelo[0]) / d, (mao[1] - cotovelo[1]) / d)
    p = (mao[0] + u[0] * .9, mao[1] + u[1] * .9)
    t.peca(capsula(p, 2.15, (p[0] + u[0] * 1.7, p[1] + u[1] * 1.7), 2.25, "pele", -escuro + .1), 1)


def cachecol_ponta(t, raiz, fase, vento, lado, comp=11):
    """Ponta do cachecol: corrente de pontos que atrasa em relação ao corpo."""
    p = raiz
    pts = {}
    for i in range(comp):
        f = i / comp
        ang = lerp(.25, vento, min(1, f * 1.6)) + .42 * math.sin(fase - f * 4.2) * (.25 + f) * (0.45 + vento)
        q = (p[0] + lado * math.sin(ang), p[1] + math.cos(ang))
        r = 1.5 + .8 * f if i < comp - 1 else 1.6
        for k, v in capsula(p, r, q, r, "cachecol", .1 * math.cos(fase - f * 4.2)).items():
            pts[k] = v if i < comp - 2 else ("cachecol", min(4, v[1] + (k[0] + k[1]) % 2 * 2))
        p = q
    t.peca(pts, 1)


def bolsa(t, x, y, bal, lado=False):
    x, y = round(X(x + bal)), round(Y(y))
    w, h = (8, 7) if lado else (7, 7)
    pts = {}
    for j in range(h):
        for i in range(w):
            if (i in (0, w - 1)) and j in (0, h - 1):
                continue
            k = 1 if i < 2 else 2 if i < w - 2 else 3
            if j == 0:
                k = 0 if i < w - 3 else 1
            if j == 4:
                k = 4
            if j > 4:
                k = min(4, k + 1)
            pts[(x + i, y + j)] = ("couro", k)
    pts[(x + w // 2, y + 4)] = ("metal", 0)
    pts[(x + w // 2, y + 5)] = ("metal", 2)
    t.peca(pts, 2)


def linha(t, a, b, mat, tons, larg=2):
    a, b = (X(a[0]), Y(a[1])), (X(b[0]), Y(b[1]))
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) * 2 + 1
    pts = {}
    for i in range(n + 1):
        x, y = mix(a, b, i / n)
        for k in range(larg):
            q = (round(x) + k, round(y))
            if q in t.p:
                pts[q] = (mat, tons[k])
    t.p.update(pts)


# ------------------------------------------------------------------ poses
def ciclo(anim, i):
    f = i / 8
    if anim == "parado":
        r = math.sin(f * 2 * math.pi)
        return dict(f=0, corr=False, parado=True, bob=0, resp=1 if r > .35 else 0, fase=f * 2 * math.pi, vento=.22, pisca=i == 6)
    corr = anim == "correr"
    b = math.cos(f * 4 * math.pi + (1.1 if corr else .35))
    return dict(f=f, corr=corr, parado=False, bob=(1.7 if corr else 1.0) * b, resp=0,
                fase=f * 4 * math.pi, vento=1.45 if corr else .75, pisca=False)


def frente(c):
    t = Tela()
    bob = c["bob"]
    corr, par = c["corr"], c["parado"]
    amp = 0 if par else 1.55 if corr else 1.0
    py, ny = 40.5 + bob, 24 + bob - c["resp"]
    incl = 1.5 if corr else 0
    sn, an, _ = passada(c["f"], corr)
    sf, af, _ = passada(c["f"] + .5, corr)
    gira = 0 if par else (sn - sf) * .5 * (.8 if corr else .55)
    # ponta do cachecol atrás do ombro
    cachecol_ponta(t, (37.5, ny + 1), c["fase"] - 1, .35 + c["vento"] * .55, 1, 13 if not par else 12)
    # braço de trás (à esquerda de quem olha)
    of = (25.6 - incl * .4 - gira * .4, ny + 3.6)
    bf = -sf * amp if not par else 0
    mf = (21.2 - bf * 2.0 - (1 if corr else 0), ny + (12.5 if corr else 16.4) + bf * (2.6 if corr else 1.5))
    cf = (21.4 - bf * .4 - (1 if corr else 0), ny + 9.8 + abs(bf) * .3)
    # pernas
    if par:
        qf, tf, qn, tn = (28.8, py + .5), (26.6, CHAO - 2.8), (35.0, py + .5), (37.2, CHAO - 2.2)
        jf, jn = (27.0, 49.5), (36.8, 49.8)
        pf, pn = (25.2, CHAO - 1.9), (36.4, CHAO - 1.4)
    else:
        L = 5.2 if corr else 3.6
        def pe(x, s, a):
            return (x - s * 2.1 * amp, CHAO - 3.4 + s * 1.9 * amp - a * L - (0 if s > 0 else 0))
        qf, qn = (28.8 + gira * .3, py + .5), (35.2 + gira * .3, py + .5)
        tf, tn = pe(27.6, sf, af), pe(35.8, sn, an)
        def jo(q, a, alto):
            m = mix(q, a, .5)
            return (m[0] - .5 - alto * 1.0, m[1] - .2 + alto * (.8 if corr else .3))
        jf, jn = jo(qf, tf, af), jo(qn, tn, an)
        pf = (tf[0] - 1.3, tf[1] + 1.5 - af * .6)
        pn = (tn[0] - 1.0, tn[1] + 1.6 - an * .6)
    # forro do casaco atrás das pernas
    bal = 0 if par else -gira * 1.6
    ab = 1.2 if corr else .5 if not par else 0
    t.peca(painel((27, py - 2), (37, py - 2), (24.4 + bal - ab, py + 10.5), (40 + bal + ab, py + 11), "forro", lambda u, v: 3 if .2 < u < .45 else 4), 0)
    braco(t, of, cf, mf, .16)
    ordem = [(qf, tf, jf, pf, .16), (qn, tn, jn, pn, 0)]
    if sf > sn:
        ordem.reverse()
    for q in ordem:
        perna(t, *q)
    # tronco: camisa no meio, casaco dos lados
    x0, x1 = 25.6 - incl * .4, 38.6 - incl * .4
    t.peca(painel((x0 + 1.4, ny + 1.6), (x1 - .8, ny + 1.6), (27.2, py - 1), (37.6, py - 1), "camisa",
                  lambda u, v: 0 if .18 < u < .30 else 1 if u < .44 else 2 if u < .52 else 3, .3), 0)
    for k in range(3):
        t.p[(round(X(29.6 - incl * .3)), round(Y(ny + 7 + k * 3.6)))] = ("couro", 2)
    # abas do casaco
    def aba_e(u, v):
        return 3 if u > .82 else tom_de(.55 + .5 * math.sin(u * 5 + v * 2.4) - .35 * v)
    t.peca(painel((x0 - .4, ny + 2), (28.0 - incl * .3, ny + 1.4), (26.0, py - 1), (28.4, py - 1), "casaco", aba_e), 1)
    def aba_d(u, v):
        if u < .13:
            return 1 if v < .8 else 2                       # lapela iluminada
        if u < .24:
            return 4
        return tom_de(.66 - .75 * u + .34 * math.sin(u * 7 - v * 5) - .1 * v)
    t.peca(painel((31.6 - incl * .3, ny + 1.6), (x1 + .4, ny + 2), (32.0, py - 1), (38.0, py - 1), "casaco", aba_d, .3), 1)
    # cinto
    t.peca(painel((26.0, py - 2.4), (38.0, py - 2.4), (26.0, py - .6), (38.0, py - .6), "couro", lambda u, v: (1 if u < .3 else 2 if u < .7 else 3) + (1 if v > .5 else 0)), 1)
    for i, j, k in ((0, 0, 0), (1, 0, 0), (2, 0, 1), (0, 1, 1), (2, 1, 2), (1, 1, 3)):
        t.p[(29 + i, round(Y(py - 2.4)) + j)] = ("metal", k)
    # saia do casaco, aberta na frente
    hem = py + 10.2
    t.peca(painel((25.4, py), (28.0, py), (22.9 + bal - ab, hem), (26.7 + bal * .6 - ab * .8, hem + .8), "casaco", dobras(.25, 1.1, .1)), 1)
    t.peca(painel((32.6, py), (38.4, py), (33.6 + bal * .6 + ab * .3, hem + 1.2), (41.6 + bal + ab, hem), "casaco", dobras(.12, 1.7, .12 + bal * .06)), 1)
    # alça e bolsa
    linha(t, (36.4 - incl * .4, ny + 2), (26.6, py - 3), "couro", (1, 3))
    bolsa(t, 21.4, py + .6, bal * .8 + (0 if par else .4 * math.sin(c["fase"])))
    # cabeça e cachecol
    cx, cy = round(20.8 - incl * .9), round(Y(ny)) - 16
    cabeca(t, CAB_FRENTE, cx, cy, c["pisca"], 1 if bob > .6 else 0)
    t.peca(capsula((27.6 - incl * .6, ny + 2.0), 2.3, (36.6 - incl * .6, ny + 1.2), 2.7, "cachecol", .02), 1)
    t.peca(capsula((27.8 - incl * .6, ny + 3.0), 1.7, (34.4 - incl * .6, ny + 3.6), 1.9, "cachecol", .12), 1)
    # braço da frente
    on = (39.0 - incl * .3 + gira * .3, ny + 4.0)
    bn = -sn * amp if not par else 0
    mn = (43.2 - bn * 2.2 - (3 if corr else 0), ny + (12.5 if corr else 16.8) + bn * (2.6 if corr else 1.6))
    cn = (43.4 - bn * .5, ny + 10.2 + abs(bn) * .2)
    braco(t, on, cn, mn)
    return t


def costas(c):
    t = Tela()
    bob = c["bob"]
    corr, par = c["corr"], c["parado"]
    amp = 0 if par else 1.55 if corr else 1.0
    py, ny = 40.5 + bob, 24 + bob - c["resp"]
    sn, an, _ = passada(c["f"], corr)
    sf, af, _ = passada(c["f"] + .5, corr)
    gira = 0 if par else (sn - sf) * .5 * (.8 if corr else .55)
    bal = 0 if par else -gira * 1.6
    ab = 1.2 if corr else .5 if not par else 0
    # perto = esquerda de quem olha
    if par:
        qn, tn, qf, tf = (28.8, py + .5), (26.8, CHAO - 2.4), (35.0, py + .5), (37.0, CHAO - 3.0)
        jn, jf, pn, pf = (27.2, 49.6), (36.6, 49.4), (26.4, CHAO - 1.8), (37.0, CHAO - 2.4)
    else:
        L = 5.2 if corr else 3.6
        def pe(x, s, a):
            return (x - s * 1.7 * amp, CHAO - 3.4 - s * 1.7 * amp - a * L)
        qn, qf = (28.8 + gira * .3, py + .5), (35.2 + gira * .3, py + .5)
        tn, tf = pe(28.0, sn, an), pe(36.2, sf, af)
        jn = (mix(qn, tn, .5)[0] - .2, mix(qn, tn, .5)[1] + an * .5)
        jf = (mix(qf, tf, .5)[0] - .2, mix(qf, tf, .5)[1] + af * .5)
        pn, pf = (tn[0] - .6, tn[1] + 1.3 + an * .8), (tf[0] - .6, tf[1] + 1.3 + af * .8)
    bf = -sf * amp if not par else 0
    of = (38.6 + gira * .3, ny + 3.8)
    cf = (42.6 - bf * .4, ny + 9.8)
    mf = (42.6 - bf * 1.6 - (2.4 if corr else 0), ny + (11.5 if corr else 16.0) - bf * (2.4 if corr else 1.4))
    braco(t, of, cf, mf, .2)
    ordem = [(qf, tf, jf, pf, .16), (qn, tn, jn, pn, 0)]
    if sf < sn:
        ordem.reverse()
    for q in ordem:
        perna(t, *q)
    x0, x1 = 25.4, 38.8
    def costa(u, v):
        if .43 < u < .50:
            return 4 if v > .25 else 3
        return tom_de(.86 - 1.1 * abs(u - .2) + .28 * math.sin(u * 9 + v * 4) - .12 * v)
    t.peca(painel((x0, ny + 1.6), (x1, ny + 1.6), (26.2, py - 1), (38.0, py - 1), "casaco", costa, .3), 1)
    hem = py + 10.4
    # saia com fenda atrás
    t.peca(painel((32.4, py), (38.4, py), (33.4 + bal * .7 + ab * .4, hem + .6), (41.4 + bal + ab, hem), "casaco", dobras(.1, 1.6, .15 + bal * .06)), 1)
    t.peca(painel((25.8, py), (32.2, py), (22.8 + bal - ab, hem), (32.2 + bal * .7 - ab * .4, hem + 1), "casaco", dobras(.24, 1.6, .02 + bal * .06)), 1)
    t.peca(painel((26.0, py - 2.4), (38.2, py - 2.4), (26.0, py - .8), (38.2, py - .8), "couro", lambda u, v: (1 if u < .35 else 2 if u < .7 else 3) + (1 if v > .5 else 0)), 1)
    linha(t, (28.4, ny + 2), (38.0, py - 3), "couro", (1, 3))
    bolsa(t, 37.6, py + .4, bal * .8 + (0 if par else .4 * math.sin(c["fase"])))
    on = (25.4 + gira * .3, ny + 4.0)
    bn = -sn * amp if not par else 0
    cn = (21.2 - bn * .5, ny + 10.0)
    mn = (21.0 - bn * 1.8 + (2.4 if corr else 0), ny + (11.5 if corr else 16.6) - bn * (2.4 if corr else 1.5))
    braco(t, on, cn, mn)
    cx, cy = 21, round(Y(ny)) - 15
    cabeca(t, CAB_COSTAS, cx, cy, False, 1 if bob > .6 else 0)
    t.peca(capsula((28.0, ny + 1.2), 2.4, (36.4, ny + 1.2), 2.6, "cachecol", .04), 1)
    cachecol_ponta(t, (35.4, ny + 2.4), c["fase"] - 1, .10 + c["vento"] * .6, 1, 13)
    return t


def lado(c):
    t = Tela()
    bob = c["bob"]
    corr, par = c["corr"], c["parado"]
    py, ny = 40.5 + bob, 24 + bob - c["resp"]
    incl = 4.0 if corr else 1.0 if not par else 0
    quad = (31.0, py + .5)
    pes = (31.6, ny)
    sn, an, gn = passada(c["f"], corr)
    sf, af, gf = passada(c["f"] + .5, corr)
    if par:
        sn, an, gn, sf, af, gf = -.18, 0, 0, .30, 0, 0
    A = 9.6 if corr else 7.0
    L = 8.0 if corr else 4.0
    def membro(s, a, g, atras):
        tor = (quad[0] + s * A + (.8 if atras else 0), CHAO - 3.2 - a * L - max(0, -g) * 1.8)
        if corr and a > 0:                                   # calcanhar sobe atrás na corrida
            tor = (tor[0] - a * 2.0 * (1 if s < .2 else 0), tor[1])
        j = joelho((quad[0] + (.8 if atras else 0), quad[1]), tor, 8.3, 8.3, 1)
        ponta = (tor[0] + 3.6 * math.cos(g), tor[1] + 1.4 - 3.6 * math.sin(g))
        return (quad[0] + (.8 if atras else 0), quad[1]), tor, j, ponta
    # cachecol voando para trás
    cachecol_ponta(t, (28.5 + incl * .7, ny + 1.6), c["fase"] - .8, .15 + c["vento"] * .95, -1, 14)
    # braço e perna de trás
    def bra(s, dx, escuro):
        a = (0.10 if par else -s * (1.0 if corr else .62)) + .05
        dob = 1.45 if corr else .32 + max(0, -s) * .25 if not par else .28
        om = (31.4 + incl * .75 + dx, ny + 4.0)
        co = (om[0] + 7.2 * math.sin(a), om[1] + 7.2 * math.cos(a))
        mm = (co[0] + 6.4 * math.sin(a + dob), co[1] + 6.4 * math.cos(a + dob))
        braco(t, om, co, mm, escuro)
    bra(sf, 1.6, .26)
    t.peca(painel((27.8, py - 2), (34.4, py - 2), (25.6 - incl * .4, py + 10), (35.6, py + 10.4), "forro", lambda u, v: 4), 0)
    perna(t, *membro(sf, af, gf, True), .24)
    perna(t, *membro(sn, an, gn, False))
    # tronco inclinado
    def tronco(u, v):
        if u > .86:
            return ("camisa", 1 if u < .95 else 2)
        if u > .74:
            return 1 if v < .85 else 2
        if u > .66:
            return 4
        return tom_de(.74 - .9 * abs(u - .26) + .26 * math.sin(u * 8 + v * 5) - .1 * v)
    t.peca(painel((27.0 + incl * .75, ny + 1.8), (36.2 + incl * .75, ny + 1.8), (27.2, py - 1), (35.6, py - 1), "casaco", tronco, .5), 1)
    # saia do casaco: atrasa em relação às pernas
    ab = (2.6 if corr else 1.0) if not par else 0
    os_ = 0 if par else math.sin(c["fase"] + .6)
    hem = py + 10.2
    frente_x = 36.6 + (max(sn, sf) * (2.4 if corr else 1.6) if not par else 0)
    t.peca(painel((27.0, py), (35.8, py), (24.8 - ab * 1.5 - os_ * .8, hem - (1.6 if corr else 0) - os_ * .5), (frente_x, hem + .4), "casaco",
                  dobras(.2, 2.0, .1 + os_ * .08)), 1)
    t.peca(painel((27.0, py - 2.4), (35.8, py - 2.4), (27.0, py - .8), (35.8, py - .8), "couro", lambda u, v: (1 if u < .4 else 2 if u < .8 else ("metal", 0)) if v < .5 else (2 if u < .4 else 3 if u < .8 else ("metal", 2))), 1)
    linha(t, (32.6 + incl * .7, ny + 2.4), (29.4, py - 3), "couro", (1, 3))
    bolsa(t, 26.0 - (1 if corr else 0), py + 1.0, 0 if par else .9 * os_, True)
    cx, cy = round(20.4 + incl), round(Y(ny)) - 15
    cabeca(t, CAB_LADO, cx, cy, c["pisca"], 0)
    t.peca(capsula((28.2 + incl * .8, ny + 1.6), 2.6, (34.6 + incl * .8, ny + 1.8), 2.5, "cachecol", .05), 1)
    bra(sn, 0, 0)
    return t


VISTAS = {"frente": frente, "lado": lado, "costas": costas}
ANIMS = ("parado", "andar", "correr")
VARIACOES = {
    "1": {},
    "2": {"cabelo": ("#6e6a80", "#474357", "#2f2b3b", "#1f1b29", "#14101c", "#0b0811"),
          "pele": ("#cf9a72", "#a86f50", "#7c4b3c", "#55322f", "#3a2126", "#26141b"),
          "casaco": ("#dcb873", "#af8145", "#7e5836", "#563a2d", "#382426", "#201419"),
          "cachecol": ("#9cc7a4", "#5f927d", "#40695f", "#2c4a49", "#1d3136", "#111d23")},
    "3": {"cabelo": ("#f8e3a2", "#dbb368", "#ab7f48", "#775338", "#4c332c", "#2c1c1d"),
          "pele": ("#fde6d0", "#f0c4a6", "#cf9179", "#985d55", "#6b3f42", "#46272f"),
          "casaco": ("#c98476", "#96504f", "#6b343f", "#4a2433", "#311827", "#1c0d18"),
          "cachecol": ("#f7ecd0", "#d9c5a0", "#ab9274", "#776257", "#4c3e40", "#2a2226")},
    "4": {"cabelo": ("#eceae2", "#bdbab8", "#8b8890", "#5e5a69", "#3d394a", "#232030"),
          "pele": ("#a8714f", "#80503b", "#5c372f", "#3f2627", "#2b191f", "#1a0e14"),
          "casaco": ("#9cbd7e", "#64895a", "#456548", "#2f473b", "#1f302d", "#121d1d"),
          "cachecol": ("#f4d377", "#cb9a41", "#94692f", "#644529", "#412c26", "#26191a")},
}


def paleta(var):
    p = dict(BASE)
    p.update(var)
    return {m: [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for h in tons] for m, tons in p.items()}


def folha(var):
    """8 colunas; linhas: parado, andar e correr, cada um em frente, lado e costas."""
    im = Image.new("RGBA", (T * 8, T * 9), (0, 0, 0, 0))
    pal = paleta(var)
    for a, anim in enumerate(ANIMS):
        for v, vista in enumerate(("frente", "lado", "costas")):
            for i in range(8):
                im.paste(VISTAS[vista](ciclo(anim, i)).imagem(pal), (i * T, (a * 3 + v) * T))
    return im


if __name__ == "__main__":
    os.makedirs(SAIDA, exist_ok=True)
    for n, v in VARIACOES.items():
        folha(v).save(os.path.join(SAIDA, f"heroi_{n}.png"))
    bb = VISTAS["frente"](ciclo("parado", 0)).imagem(paleta({})).getbbox()
    print("altura", bb[3] - bb[1], "largura", bb[2] - bb[0])
