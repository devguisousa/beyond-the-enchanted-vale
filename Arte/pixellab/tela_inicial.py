"""A tela inicial: a casa à noite, com a mata fechada atrás. Montada com as peças do vale e escurecida tom por tom.

A cena sai em camadas, e o jogo dá vida a elas: luz que treme, fumaça, neblina, vaga-lumes, mariposas e olhos.
A luz não é um círculo por cima: é o próprio desenho de dia, revelado de borda rasgada onde ela alcança.
"""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

b, c, TAU = m.base, m.base.c, 2 * math.pi
L, A = 640, 360
VALE = os.path.join(m.AQUI, "..", "..", "Jogo", "Assets", "_Project", "Art", "Environments", "Valley")
CASA = (176, 292)                                                    # centro da base
JANELA, LAMPIAO, PORTA = (CASA[0] - 55, CASA[1] - 50), (CASA[0] + 74, CASA[1] + 22), (CASA[0] + 1, CASA[1])
QUADROS_LUZ, CAIXA_LUZ = 6, (24, 176, 376, 360)                       # a luz treme em seis desenhos deste recorte


def peca(n):
    return Image.open(f"{VALE}/{n}.png").convert("RGBA")


# ------------------------------------------------------------------ noite
NOITE = [c(x) for x in ("#04060e", "#080c1a", "#0d1426", "#131d35", "#1b2945", "#263857", "#35496a", "#4b6080")]


def escurecer(im, fundo=0.):
    """Cada cor do dia tem uma só cor da noite. fundo: de 0, perto, a 1, perdido na mata."""
    im = im.copy(); px = im.load(); memo = {}
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if not p[3]:
                continue
            if p not in memo:
                v = (p[0] * .30 + p[1] * .50 + p[2] * .20) / 255; k = (v ** 1.15 * 7.2) * (1 - .62 * fundo); i = max(0, min(6, int(k))); f = k - i
                a = [NOITE[i][j] + (NOITE[i + 1][j] - NOITE[i][j]) * (0 if f < .34 else .5 if f < .67 else 1) for j in range(3)]; t = .34 * (1 - fundo)
                memo[p] = tuple(int(a[j] * (1 - t) + p[j] * (.30, .38, .56)[j] * t) for j in range(3)) + (p[3],)
            px[x, y] = memo[p]
    return im


def pousar(t, im, x, y):
    t.paste(im, (round(x - im.width / 2), round(y - im.height)), im)


def cenario():
    """Devolve (de dia, distância de cada peça). O mesmo desenho serve à noite e à luz."""
    r = random.Random(23); T = 32; ts = m.tileset(); liso = m.tile_liso(ts[(True,) * 4]); dia = Image.new("RGBA", (L, A)); n = b.ruido(31, 2.2)
    def terra(i, j):                                                   # a trilha sai da porta, desvia e some embaixo
        q = j - 9.0; meio = 5.55 + (.5 * q + .55 * math.sin(q * 1.3) if q > 0 else 0); return q > -.2 and abs(i - meio) < .95 + .18 * q + (n(i, j) - .5) * .5
    for j in range(12):
        for i in range(20):
            k = tuple(not terra(i + a, j + e) for a, e in ((0, 0), (1, 0), (0, 1), (1, 1))); dia.paste(liso if all(k) and r.random() < .6 else ts[k], (i * T, j * T))
    man = Image.open(f"{m.SAIDA}/manchas_grama.png"); q = Image.new("RGBA", (L, A), (0, 0, 0, 0)); q.paste(man, (0, 0)); q.paste(man, (man.width, 0)); dia = Image.alpha_composite(dia, q)
    noite = escurecer(dia); sombra = noite.load(); mancha = b.ruido(8, 26)
    for y in range(A):                                                  # o chão escurece para dentro da mata e para a borda
        for x in range(L):
            fora = max(0, (x - 300) / 340) * .8 + max(0, (190 - y) / 190) * 1.3 + max(0, (40 - x) / 90) + (mancha(x // 2, y // 2) - .5) * .5; g = 1 - .75 * min(1, max(0, round(fora * 6) / 6)); p = sombra[x, y]; sombra[x, y] = tuple(int(v * g) for v in p[:3]) + (255,)
    P = []
    def por(nome, x, y, fundo=0., vira=False):
        P.append((nome, x, y, fundo, vira))
    pinho, folha = ("arvore3", "arvore8"), ("arvore1", "arvore5", "arvore6", "arvore1")
    # três fileiras: a do fundo é quase só vulto; a da frente guarda o desenho
    for fila, (y0, fundo, passo, jogo) in enumerate(((96, .92, 40, 9), (138, .68, 52, 10), (186, .42, 74, 12))):
        x = -14 + fila * 17
        while x < L + 40:
            y = y0 + r.uniform(-jogo, jogo) + (22 * max(0, (x - 330) / 300) if fila else 0); perto_da_casa = abs(x - CASA[0]) < (112 if fila == 2 else 0)
            if not perto_da_casa and not (fila == 2 and 268 < x < 330):
                por(r.choice(pinho if r.random() < (.75 if fila < 2 else .5) else folha), x, y, fundo, r.random() < .5)
            x += passo * r.uniform(.72, 1.3)
    for nome, x, y, f, v in (("arvore3", 18, 236, .30, 0), ("arvore8", -8, 292, .16, 1), ("arvore1", 402, 232, .36, 1), ("arvore3", 470, 252, .34, 0), ("arvore5", 548, 262, .34, 1), ("arvore8", 612, 284, .28, 0), ("arvore3", 648, 330, .20, 1), ("arvore1", 520, 372, .22, 0), ("arvore8", 436, 330, .26, 1), ("arvore3", 580, 392, .16, 0)):
        por(nome, x, y, f, v)
    for nome, x, y, f in (("arbusto1", 326, 226, .25), ("arbusto2", 296, 206, .35), ("arbusto4", 62, 296, .05), ("arbusto2", 366, 268, .2), ("arbusto1", 34, 336, .05), ("arbusto2", 402, 300, .2), ("arbusto1", 372, 338, .1), ("pedra1", 346, 296, .05), ("pedra3", 366, 304, .05), ("pedra2", 100, 340, 0),
                          ("casa", *CASA, 0), ("barril", CASA[0] - 121, CASA[1] - 2, 0), ("toco", 304, 276, .05), ("cerca", 40, 316, .02), ("marco2", 332, 254, .25), ("muro", 420, 352, .1), ("cogumelos", 292, 322, 0), ("samambaia", 318, 300, .05), ("samambaia", 78, 318, 0), ("lampiao", *LAMPIAO, 0)):
        por(nome, x, y, f)
    for nome, x, y in (("flores1", 96, 306), ("flores4", 330, 326), ("flores4", 346, 336), ("flores1", 268, 340), ("capim1", 118, 332), ("capim2", 150, 344), ("capim1", 300, 346), ("capim2", 72, 350), ("capim1", 392, 322), ("capim2", 278, 298)):
        por(nome, x, y)
    for nome, x, y, fundo, vira in sorted(P, key=lambda p: p[2]):
        im = peca(nome); im = im.transpose(Image.FLIP_LEFT_RIGHT) if vira else im
        w = im.width * (.40 if nome.startswith("arvore") else .5); h = 11 if nome.startswith("arvore") else 13 if nome == "casa" else 4; sm = noite.load()
        if nome.startswith(("arvore", "casa", "lampiao", "toco", "barril", "arbusto", "marco", "muro", "pedra")):
            for yy in range(int(y - h), int(y + h) + 1):
                for xx in range(int(x - w), int(x + w) + 1):
                    if 0 <= xx < L and 0 <= yy < A and ((xx - x) / w) ** 2 + ((yy - y) / h) ** 2 + (n(xx / 6, yy / 6) - .5) * .5 < 1:
                        p = sm[xx, yy]; sm[xx, yy] = tuple(int(v * .55) for v in p[:3]) + (255,)
        pousar(dia, im, x, y); pousar(noite, escurecer(im, fundo), x, y)
    return dia, noite


# ------------------------------------------------------------------ luz
def alcance(x, y, sopro):
    """Quanta luz quente chega ao ponto. O lampião derrama no chão; a janela, um pedaço torto de claridade."""
    lx, ly = LAMPIAO; dx, dy = x - lx, y - (ly - 4); chao = 1.18 - math.hypot(dx / 92, dy / (50 if dy > 0 else 74)) if y > CASA[1] - 6 or x > CASA[0] + 104 else 1.02 - math.hypot(dx / 70, (y - ly + 44) / 66)
    lume = max(0, 1.5 - math.hypot(dx, y - ly + 50) / 9)
    jx, jy = JANELA; q = (y - jy) / 74; janela = 0
    if y > CASA[1] - 4:                                                 # o quadro da janela, projetado no gramado
        q = (y - CASA[1]) / 52; meio = jx - 5 - 16 * q; meia = 15 + 11 * q; janela = .72 * (1 - q) if abs(x - meio) < meia and q < 1 and abs(x - meio) > 1.6 + q else .16 * (1 - q) if q < 1 and abs(x - meio) < meia + 12 else 0
    elif abs(x - jx) < 40 and abs(y - jy) < 34:
        janela = .62 - math.hypot((x - jx) / 44, (y - jy) / 38) * .55
    return max(chao, 0) * (1 + sopro) + lume + max(0, janela) * (1 + sopro * .6)


QUENTE = ((.30, (.58, .39, .43)), (.52, (.90, .57, .40)), (.80, (1.15, .77, .47)), (1.12, (1.38, 1.02, .61)))


def luzes(dia, noite):
    """Seis quadros da luz, só onde ela chega. Quatro degraus de borda rasgada, em blocos de dois pixels."""
    n1, n2 = b.ruido(3, 7), b.ruido(4, 2); x0, y0, x1, y1 = CAIXA_LUZ; d, no, o = dia.load(), noite.load(), []
    acesa = peca("casa_janela_acesa"); vidro = Image.new("RGBA", (L, A), (0, 0, 0, 0)); pousar(vidro, acesa, *CASA); v = vidro.load(); lamp = Image.new("RGBA", (L, A), (0, 0, 0, 0)); pousar(lamp, peca("lampiao"), *LAMPIAO); lp = lamp.load()
    for i in range(QUADROS_LUZ):
        sopro = (0, .05, -.03, .08, -.06, .02)[i]; im = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); px = im.load()
        for y in range(y0, y1):
            for x in range(x0, x1):
                p = d[x, y]; u, w = x // 2, y // 2
                if v[x, y][3]:                                          # o vidro é a própria chama
                    k = v[x, y]; f = 1 + sopro * .7; px[x - x0, y - y0] = tuple(min(255, int(z * f)) for z in k[:3]) + (255,); continue
                if lp[x, y][3] and p[0] > 170 and p[2] < 110:
                    px[x - x0, y - y0] = p; continue
                g = alcance(u * 2 + 1, w * 2 + 1, sopro)
                if g <= .1:
                    continue
                g += (n1(u, w) - .5) * .34 + (n2(u, w) - .5) * .20; tom = None
                for lim, t in QUENTE:
                    if g > lim:
                        tom = t
                if tom:
                    s = no[x, y]; base = tuple(min(255, int(p[j] * tom[j] * .86 + s[j] * .22)) for j in range(3)); px[x - x0, y - y0] = base + (255,)
        o.append(im)
    return o


# ------------------------------------------------------------------ coisas que se mexem
def fumaca(n=20, w=64, h=112):
    """Sai da chaminé, entorta com o vento e se rasga. Fria em cima, morna na boca."""
    tons = [c(x) for x in ("#8a7a86", "#5d6684", "#46527a", "#36426a", "#28335a")]; r = random.Random(2); N = b.ruido(9, 4); F = [(k / 11, r.uniform(-1, 1), r.uniform(.8, 1.3)) for k in range(11)]; o = []
    for i in range(n):
        t = i / n; campo = {}; im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        for z, d, tam in F:
            q = (z + t) % 1; x = 7 + 15 * q ** 1.4 + 2.4 * math.sin(q * 7 + d * 2) + d * 2.5 * q; y = h / 2 - 3 - q * 49; R = (1.8 + 7.5 * q ** .8) * tam
            for yy in range(int(y - R), int(y + R) + 2):
                for xx in range(int(x - R), int(x + R) + 2):
                    e = 1 - math.hypot(xx + .5 - x, (yy + .5 - y) * 1.15) / R
                    if e > 0 and 0 <= xx < w // 2 and 0 <= yy < h // 2:
                        a = campo.get((xx, yy), (0, 0)); campo[xx, yy] = (a[0] + e, max(a[1], (1 - q)))
        for (x, y), (e, vida) in campo.items():
            g = e + (N(x, y + i * 2) - .5) * .9
            if g > .28 + (1 - vida) * .55:
                k = 0 if vida > .90 else 1 if g > .9 and vida > .4 else 2 if g > .62 else 3 if vida > .3 else 4; a = 205 if vida > .55 else 150 if vida > .25 else 95
                for u in range(2):
                    for v in range(2):
                        im.putpixel((x * 2 + u, y * 2 + v), tons[k][:3] + (a,))
        o.append(im)
    return o


def neblina(w=640, h=64, sem=5, densa=.55):
    """Faixa que emenda em si mesma: dá para deslizar sem fim. Dois degraus de transparência, em blocos."""
    r = random.Random(sem); W, H = w // 2, h // 2; O = [(k, r.uniform(0, TAU), r.uniform(.5, 1) / (1 + k * .22), r.uniform(-1.4, 1.4)) for k in (1, 2, 3, 4, 5, 7, 9, 13)]; soma = sum(a for _, _, a, _ in O); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); fino = [r.random() for _ in range(W * H)]
    for y in range(H):
        for x in range(W):
            v = sum(a * math.sin(TAU * k * x / W + f + g * y * .22) for k, f, a, g in O) / soma; q = y / H; forma = math.sin(math.pi * q) ** .8; e = (.5 + .5 * v) * forma + (fino[y * W + x] - .5) * .05
            a = 78 if e > densa + .16 else 46 if e > densa else 0
            if a:
                for u in range(2):
                    for s in range(2):
                        im.putpixel((x * 2 + u, y * 2 + s), (92, 112, 150, a))
    return im


def olhos():
    """Pares de olhos na mata, nenhum igual ao outro. Cada um: abrindo, aberto, para o lado e piscando."""
    TIPOS = (("#ffd060", 9, 2, 0), ("#e8f0b0", 7, 1, 1), ("#ff7a4a", 12, 2, -1), ("#b98cff", 8, 2, 0)); o = []
    for cor, vao, alto, torto in TIPOS:
        claro, medio = c(cor), tuple(int(z * .45) for z in c(cor)[:3]) + (255,)
        for q in range(4):
            im = Image.new("RGBA", (24, 12), (0, 0, 0, 0))
            for lado, x in ((0, 12 - vao // 2 - 1), (1, 12 + vao // 2 - 1)):
                y = 5 + (torto if lado else 0); d = 1 if q == 2 else 0
                if q == 0:
                    b.ret(im, x, y + 1, 2, 1, medio)
                elif q == 3:
                    b.ret(im, x, y + 1, 2, 1, claro)
                else:
                    b.ret(im, x - 1 + d, y, 3, alto, claro); b.ponto(im, x + d, y - 1, medio); b.ponto(im, x + d, y + alto, medio); b.ponto(im, x + d, y, c("#fffbe6"))
            o.append(im)
    return o


def vagalume():
    """Apagado, acendendo, aceso. O halo é uma cruz de blocos, sem degradê."""
    o = []
    for q in range(3):
        im = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
        if q:
            for x, y in ((2, 4), (6, 4), (4, 2), (4, 6)):
                b.ret(im, x, y, 2, 2, (150, 190, 70, 60 if q == 1 else 110))
        b.ret(im, 4, 4, 2, 2, ((78, 96, 52, 255), (196, 222, 96, 255), (250, 255, 190, 255))[q]); o.append(im)
    return o


def mariposa():
    o = []
    for l in (("x..x", ".xx."), (".xx.", ".xx."), (".xx.", "x..x")):
        im = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
        for y, z in enumerate(l):
            for x, k in enumerate(z):
                if k == "x":
                    im.putpixel((x, y + 1), c("#ffe6b0") if y == 0 else c("#b98a5e"))
        o.append(im)
    return o


# ------------------------------------------------------------------ o nome do jogo
def bez(P, n=26):
    o = []
    for i in range(n + 1):
        t = i / n; Q = list(P)
        while len(Q) > 1:
            Q = [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(Q, Q[1:])]
        o.append(Q[0])
    return o


# letras à pena, em unidades de um bloco: a linha de base é y = 0, e cada traço é uma curva
LETRAS = {
    "E": (13, [[(12.5, -13), (8, -17.5), (0, -15), (1, -8)], [(1, -8), (1, 0), (8, 2.5), (13, -3.2)], [(1.6, -8.4), (6, -8), (10, -9.4)]]),
    "V": (13.5, [[(-.6, -14), (2, -17), (3, -11), (6.4, -.6)], [(6.4, -.6), (9, -6), (13.5, -10), (11.2, -16.6)], [(11.2, -16.6), (9.8, -17.6), (8.8, -16)]]),
    "n": (10.4, [[(.2, -9.6), (1.8, -10.4), (1.6, -8), (1.6, 0)], [(1.8, -6.6), (4, -11.4), (8.2, -11.4), (7.8, -5)], [(7.8, -5), (7.6, -1), (8.2, .8), (10, -1)]]),
    "c": (8.8, [[(8, -8.2), (6, -11.4), (.6, -10.6), (.9, -5)], [(.9, -5), (1.2, 1), (6, 1.2), (8.6, -2)]]),
    "h": (10.4, [[(3.4, -17.6), (.8, -17), (1.6, -13), (1.6, 0)], [(1.8, -6.6), (4, -11.4), (8.2, -11.4), (7.8, -5)], [(7.8, -5), (7.4, 0), (6.6, 2.4), (4.6, 3)]]),
    "a": (10.2, [[(1.4, -9.4), (4, -11.6), (7, -10.6), (7.2, -6)], [(7.2, -6), (7.2, -1), (7.8, .8), (10, -1)], [(7.2, -6.4), (.4, -7), (-.6, .8), (3.4, .4)], [(3.4, .4), (5.4, .2), (6.8, -1.6), (7.2, -3)]]),
    "t": (8, [[(3.6, -14), (3.2, -9), (2.4, 1.6), (5.4, .5)], [(5.4, .5), (6.6, .2), (7.4, -1.2)], [(-.6, -9.4), (3, -10.6), (7.6, -9.8)]]),
    "e": (9.2, [[(1.2, -5.2), (5, -5.4), (8.6, -6.4), (6.6, -10)], [(6.6, -10), (4, -12), (.4, -9.6), (.9, -4.8)], [(.9, -4.8), (1.2, 1.2), (6, 1.2), (8.8, -2)]]),
    "d": (10.6, [[(-.8, -15.6), (2, -18.4), (6, -14), (8.4, -9)], [(8.4, -9), (10.6, -4), (7.4, .8), (4.2, .5)], [(4.2, .5), (.2, .2), (-.4, -7), (3.6, -9.6)], [(3.6, -9.6), (5.6, -10.6), (7.4, -10)]]),
    "l": (5.4, [[(2.6, -17.8), (.8, -17), (1.6, -13), (1.6, -4)], [(1.6, -4), (1.4, 1), (3.4, 1), (5.4, -1)]]),
    "B": (11, [[(.2, -14.6), (1.6, -15.6), (1.6, -12), (1.6, 0)], [(1.6, -14.6), (9.6, -17), (9.6, -8.6), (3, -8.4)], [(3, -8.4), (12, -9.4), (10.6, 1.4), (1.4, -.2)]]),
    "y": (10, [[(.2, -10), (2, -10.8), (1, -2), (4.6, -1.6)], [(4.6, -1.6), (6.4, -1.8), (7.6, -4), (7.8, -10)], [(7.8, -10), (8, -2), (7, 4.6), (1, 4)]]),
    "o": (9.4, [[(4.4, -10.4), (-.6, -9.6), (-.4, .6), (4.4, .4)], [(4.4, .4), (9.4, .4), (9.2, -10), (4.4, -10.4)]]),
}
ESPACO = 5


def escrever(texto, pena, ang=38, junta=1.2, escala=1.0):
    """Os blocos cobertos pela pena de ponta chata, e a largura total."""
    a = math.radians(ang); dx, dy = math.cos(a) * pena / 2, -math.sin(a) * pena / 2; T, x0 = set(), 0.
    for ch in texto:
        if ch == " ":
            x0 += ESPACO * escala; continue
        w, tracos = LETRAS[ch]
        for P in tracos:
            for x, y in bez(P, 60):
                for k in range(13):
                    f = k / 6 - 1; T.add((math.floor(x0 + x * escala + dx * f), math.floor(y * escala + dy * f))); T.add((math.floor(x0 + x * escala + dx * f), math.floor(y * escala + dy * f + .45)))
        x0 += (w + junta) * escala
    return T, x0


OSSO = [c(x) for x in ("#fffbe6", "#ffe9b4", "#f4c878", "#d89a52", "#a8683c")]
FOLHA = [c(x) for x in ("#a6d06a", "#5f9f5a", "#2f6b52", "#16343a")]


def titulo(w=296, h=112):
    """As letras têm a luz da janela em cima e a brasa embaixo. Uma hera sobe por onde quer."""
    W, H = w // 2, h // 2; g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); r = random.Random(3); n = b.ruido(12, 2)
    def linha(texto, x, y, pena, tons, alto, **k):
        T, larg = escrever(texto, pena, **k); T = {(int(x + a), int(y + e)) for a, e in T}
        for a, e in T:
            for u in (-1, 0, 1):
                for v in (-1, 0, 1, 2):
                    if 0 <= a + u < W and 0 <= e + v < H and (a + u, e + v) not in T:
                        g.putpixel((a + u, e + v), c("#0a0c18"))
        for a, e in T:
            q = (e - (y - alto)) / alto + (n(a, e) - .5) * .22; t = tons[max(0, min(len(tons) - 1, int(q * len(tons))))]
            if (a, e - 1) not in T and q > .2:
                t = tons[max(0, tons.index(t) - 1)]
            if (a, e + 1) not in T and (a + 1, e) not in T:
                t = tons[min(len(tons) - 1, tons.index(t) + 1)]
            if 0 <= a < W and 0 <= e < H:
                g.putpixel((a, e), t)
        return T, larg
    linha("Beyond the", 30, 14, 1.7, [c(x) for x in ("#e4ecff", "#b9c6ea", "#8496c4")], 12, escala=.72, junta=1.3)
    T1, _ = linha("Enchanted", 12, 36, 3.0, OSSO, 19)
    T2, _ = linha("Vale", 74, 53, 3.0, OSSO, 18)
    # a hera: sai de baixo do E, passa por trás das letras e se agarra no V
    rama = bez([(8, 44), (22, 38), (38, 50), (56, 43), (70, 50)], 90) + bez([(70, 50), (76, 54), (70, 38), (78, 36)], 40); letras = T1 | T2
    for k, (x, y) in enumerate(rama):
        x, y = int(x), int(y)
        if (x, y) not in letras:
            g.putpixel((x, y), c("#3e2c34") if k % 3 else c("#7f5d4a"))
            if (x, y + 1) not in letras and 0 <= y + 1 < H:
                g.putpixel((x, y + 1), c("#0a0c18"))
        if k % 8 == 3:                                                  # folhas de tamanhos diferentes, para o lado que der
            s = r.choice((-1, 1)); f = r.choice((("xx", "xx"), (".x", "xx", "x."), ("x.", "xx", ".x"), ("xxx", ".x.")))
            for j, l in enumerate(f):
                for i, z in enumerate(l):
                    X, Y = x + i - 1, y + s * (j + 1)
                    if z == "x" and 0 <= X < W and 0 <= Y < H and (X, Y) not in letras:
                        g.putpixel((X, Y), FOLHA[(0 if s < 0 else 1) if j == len(f) - 1 else 1 + (i > 0)])
    return g.resize((w, h), 0)


def exportar(pasta):
    os.makedirs(pasta, exist_ok=True); dia, noite = cenario(); noite.convert("RGB").save(f"{pasta}/noite.png"); titulo().save(f"{pasta}/titulo.png")
    for nome, L_ in (("luz", luzes(dia, noite)), ("fumaca", fumaca()), ("olhos", olhos()), ("vagalume", vagalume()), ("mariposa", mariposa()), ("neblina", [neblina(sem=5), neblina(sem=11, densa=.60)])):
        for i, q in enumerate(L_):
            q.save(f"{pasta}/{nome}_{i:02}.png")


def previa(pasta, i=0):
    a = lambda n: Image.open(f"{pasta}/{n}.png").convert("RGBA"); s = a("noite"); s.alpha_composite(a(f"luz_{i % 6:02}"), CAIXA_LUZ[:2]); s.alpha_composite(a(f"fumaca_{i % 20:02}"), (CASA[0] + 50, CASA[1] - 208 - 96)) if CASA[1] >= 304 else s.alpha_composite(a(f"fumaca_{i % 20:02}").crop((0, 304 - CASA[1], 64, 112)), (CASA[0] + 50, 0))
    s.alpha_composite(a("neblina_00"), (0, 150)); s.alpha_composite(a("neblina_01"), (0, 290)); s.alpha_composite(a("titulo"), (330, 14))
    for k, (x, y) in enumerate(((330, 180), (470, 200), (20, 160), (590, 220))):
        s.alpha_composite(a(f"olhos_{k * 4 + 1:02}"), (x, y))
    for x, y in ((280, 250), (350, 320), (90, 330), (420, 290)):
        s.alpha_composite(a("vagalume_02"), (x, y))
    return s.convert("RGB")


if __name__ == "__main__":
    exportar(sys.argv[1]); p = previa(sys.argv[1]); p.resize((1280, 720), 0).save(f"{sys.argv[1]}/previa.png")
