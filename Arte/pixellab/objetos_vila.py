"""Objetos do vilarejo desenhados com irregularidade: madeira torta, peças desiguais e sinais de uso.

Substituem as primeiras versões, que eram retas e simétricas demais.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import vegetacao as veg  # noqa: E402
from vila import CASA, LINHA, limpar  # noqa: E402

b, c = m.base, m.base.c
PAU = [c(x) for x in ("#b5875a", "#94683f", "#754b35", "#573530", "#3b2328")]
CLARO = [c(x) for x in ("#d8ae76", "#b98a54", "#94683f", "#6f4a34", "#4a2d2c")]
PEDRA = [c(x) for x in ("#b9aa96", "#948a80", "#746b69", "#564e55", "#3a333e")]
CORDA = [c(x) for x in ("#dcc794", "#b39866", "#7d6446")]
PALHA = [c(x) for x in ("#f0d284", "#d6aa54", "#b0803a", "#825830", "#573a2a")]
SOMBRA = (12, 44, 44, 118)


def tela(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def pt(im, x, y, k):
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), k if len(k) == 4 else tuple(k) + (255,))


def pau(im, x0, y0, x1, y1, larg, tons=PAU, sem=1, curva=0.0, afina=0.0):
    """Pau ou tábua entre dois pontos, com largura que varia, veios e nós. Luz do alto, à esquerda."""
    n = b.ruido(sem * 13 + 5, 5); L = math.hypot(x1 - x0, y1 - y0); dx, dy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -dy, dx
    if ny > 0 or abs(ny) < .3 and nx > 0:
        lado = 1
    else:
        lado = -1
    no = random.Random(sem).uniform(.25, .75)
    for i in range(int(L * 2) + 1):
        t = i / 2 / L; w = larg * (1 - afina * t) * (.90 + .22 * n(i / 2, sem)); k = curva * math.sin(t * math.pi)
        for j in range(int(-w), int(w) + 1):
            u = j / 2
            if abs(u) > w / 2:
                continue
            v = u * lado / (w / 2 + .01); g = n(i / 7 + 40, u * 3.1 + 9)
            tom = (0 if v < -.62 else 1 if v < .1 else 2 if v < .68 else 3) + (1 if g > .66 else 0)
            if abs(t - no) * L < 1.6 and abs(v) < .4 and larg > 4:
                tom = 4
            pt(im, x0 + dx * i / 2 + nx * (u + k), y0 + dy * i / 2 + ny * (u + k), tons[min(4, tom)])


def contorno(im):
    return b.contornar(im, LINHA)


def elipse(im, cx, cy, rx, ry, f):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            e = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if e <= 1:
                k = f(x, y, e)
                if k:
                    pt(im, x, y, k)


# ------------------------------------------------------------------ balanço
def balanco(k):
    """Balanço pendurado na árvore aprovada: as cordas saem de dentro da copa. Dezesseis quadros de um vaivém lento."""
    arv = veg.A1; im = tela(arv.width, arv.height + 3); vai = 3.2 * math.sin(k / 16 * 2 * math.pi)
    elipse(im, 24 + vai * .5, 157, 14, 3.4, lambda x, y, e: SOMBRA if e < .92 else None); s = tela(im.width, im.height)
    for x, y, fim, d in ((15, 72, 139, 0), (34, 76, 141, 1)):              # cordas: uma foi emendada
        for j in range(fim - y):
            f = j / (fim - y); xx = x + vai * f ** 1.4 + .6 * math.sin(j / 11 + d); pt(s, xx, y + j, CORDA[0 if (j + d) % 4 < 2 else 1]); pt(s, xx + 1, y + j, CORDA[1 if (j + d) % 4 < 2 else 2])
        if d:
            q = int(x + vai * .5); b.ret(s, q - 1, y + 38, 4, 3, CORDA[0]); b.ret(s, q - 1, y + 40, 4, 1, CORDA[2]); pt(s, q + 3, y + 41, CORDA[1])
    pau(s, 10 + vai, 139, 41 + vai, 142, 5, CLARO, 9)
    for x, y in ((15, 141), (35, 143)):
        b.ret(s, int(x + vai), y, 2, 3, CORDA[1])
    im.alpha_composite(contorno(s)); im.alpha_composite(arv, (0, 3)); return im


# ------------------------------------------------------------------ varal
def pano(im, perfil, x, corda, tons, vento, sem):
    """perfil: lista de (deslocamento, largura) por linha. A barra balança mais que o alto."""
    n = b.ruido(sem, 4); h = len(perfil)
    for j, (d, w) in enumerate(perfil):
        f = j / h; s = vento * 2.2 * f * f + .8 * math.sin(j / 6 + sem)
        for i in range(w):
            g = n(i * 1.5 + s, j / 5) + .12 * math.sin((i + j * .3) / 2.1)
            pt(im, x + d + i + s, corda(max(x, min(x + perfil[0][1], x + d + i))) + 1 + j, tons[0 if g > .60 else 2 if g < .36 or j > h - 3 else 1])


def varal(k):
    v = .5 - .5 * math.cos(k / 8 * 2 * math.pi); im = tela(112, 66); r = random.Random(3)
    pau(im, 9, 64, 6, 10, 5, PAU, 21, 1.5); pau(im, 6, 14, 1, 4, 3, PAU, 22); pau(im, 6, 14, 12, 3, 3, PAU, 23); pau(im, 103, 65, 106, 13, 5, PAU, 24, -1); pau(im, 106, 16, 101, 7, 3, PAU, 25); pau(im, 60, 65, 57, 22, 3, CLARO, 26, 1)
    im = contorno(im); ro = tela(112, 66); alt = lambda x: 10 + (12 * math.sin((x - 7) / 50 * math.pi) if x < 57 else 9 * math.sin((x - 57) / 48 * math.pi) + 6 * (106 - x) / 49) + (6 * (x - 7) / 50 if x < 57 else 0)
    creme, azul, rosa, mos = [c(x) for x in ("#f2e8cf", "#dccdad", "#ab9b80")], [c(x) for x in ("#6b93a4", "#4b7488", "#33526a")], [c(x) for x in ("#e2a19a", "#c4766f", "#93504f")], [c(x) for x in ("#d8b060", "#b88a42", "#86602f")]
    lencol = [(0, 25 - (j > 24)) for j in range(27)]; camisa = [(-4 if 2 <= j <= 9 else 0, 21 if 2 <= j <= 9 else 13) for j in range(19)]
    vest = [(2, 3), (1, 8), (0, 10), (1, 8), (2, 6), (2, 6), (1, 8), (1, 9), (0, 10), (0, 11), (-1, 12), (-1, 13), (-2, 14), (-2, 14)]; meia = [(0, 4)] * 8 + [(0, 6), (1, 5)]
    for p, x, t, s in ((lencol, 13, creme, 3), (camisa, 41, azul, 5), (vest, 65, rosa, 7), (meia, 82, mos, 8), (meia, 90, mos, 9)):
        a = tela(112, 66); pano(a, p, x, alt, t, v, s); ro.alpha_composite(contorno(a))
    for x in range(7, 107):
        pt(ro, x, alt(x), CORDA[0 if x % 3 else 1]); pt(ro, x, alt(x) + 1, CORDA[2]) if x % 3 == 0 else None
    for x in (15, 34, 42, 51, 67, 72, 83, 91):
        b.ret(ro, x, int(alt(x)) - 1, 2, 4, CLARO[0]); pt(ro, x + 1, alt(x) + 2, CLARO[3])
    im.alpha_composite(ro); return im


# ------------------------------------------------------------------ madeira e palha
def quadro():
    im = tela(68, 70); pau(im, 10, 69, 8, 14, 6, PAU, 31, 1); pau(im, 57, 69, 59, 12, 6, PAU, 32, -1); pau(im, 58, 66, 50, 50, 3, PAU, 33); im = contorno(im); t = tela(68, 70); r = random.Random(4); x = 4
    for k, w in enumerate((9, 11, 8, 12, 10, 9)):                       # tábuas em pé, de alturas diferentes
        a, d = r.randrange(0, 4), r.randrange(0, 4); pau(t, x + w / 2, 15 + a, x + w / 2 + r.uniform(-.8, .8), 49 - d, w - .6, CLARO if k in (1, 4) else PAU, 34 + k); b.ret(t, x + w - 1, 17, 1, 30, LINHA); x += w
    im.alpha_composite(contorno(t)); t = tela(68, 70)
    pau(t, 0, 17, 35, 5, 6, PAU, 45, 1); pau(t, 67, 15, 33, 5, 6, CLARO, 46, 1); im.alpha_composite(contorno(t))
    for x, y, w, h, inc, cor, rasg in ((9, 23, 15, 17, .10, "#e4d6b2", False), (25, 20, 11, 14, -.12, "#d6c096", True), (37, 24, 16, 19, .05, "#ece0c2", False), (30, 33, 10, 9, .2, "#c9d0c0", False)):
        p = tela(68, 70); k = c(cor); es = tuple(int(v * .78) for v in k[:3])
        for j in range(h):
            for i in range(w):
                if rasg and i + j > w + h - 6 - (j * 3 % 4):
                    continue
                pt(p, x + i - j * inc, y + j + i * inc, es if j > h - 3 or i > w - 2 else k)
        for j in range(4, h - 3, 3):
            for i in range(2, w - 2 - (j * 7 % 5)):
                if (i * 5 + j) % 7:
                    pt(p, x + i - j * inc, y + j + i * inc, (112, 96, 98))
        im.alpha_composite(contorno(p)); b.ret(im, int(x + w / 2), y, 2, 2, c("#b8482f"))
    return im


def banco():
    """Meio tronco apoiado em dois tocos."""
    im = tela(54, 26); pau(im, 11, 25, 12, 13, 9, PAU, 51); pau(im, 42, 25, 41, 14, 7, PAU, 52); im = contorno(im); t = tela(54, 26)
    pau(t, 2, 11, 51, 9, 10, PAU, 53, .8); pau(t, 3, 8, 50, 6, 5, CLARO, 54, .8); elipse(t, 50, 9, 3, 5, lambda x, y, e: CLARO[1 if e < .3 else 2 if e < .7 else 1]); im.alpha_composite(contorno(t)); return im


def caixote():
    """Caixa aberta, com maçãs."""
    im = tela(36, 30); r = random.Random(6)
    for k, (y, d) in enumerate(((13, 0), (19, 1), (25, -1))):
        pau(im, 3 + d, y, 32 + d, y + (.8 if k == 1 else -.4), 5.4, CLARO if k == 1 else PAU, 61 + k)
    pau(im, 5, 28, 4, 9, 4, PAU, 65); pau(im, 31, 28, 32, 10, 4, PAU, 66); im = contorno(im); t = tela(36, 30)
    for x, y in ((8, 8), (14, 6), (20, 7), (26, 9), (11, 10), (17, 10), (23, 10), (17, 4)):
        g = r.random() < .25; elipse(t, x, y, 3.4, 3.2, lambda a, q, e, x=x, y=y, g=g: c(("#e8a04a" if g else "#f08a6a") if a < x - 1 and q < y else ("#c07a34" if g else "#b83a34") if e < .8 else "#7a2632"))
        pt(t, x, y - 3, PAU[3])
    im.paste(contorno(t).crop((0, 0, 36, 12)), (0, 0), contorno(t).crop((0, 0, 36, 12))); return im


def tora(im, x, y, r_, sem):
    q = random.Random(sem); ox, oy = q.uniform(-1.6, 1.6), q.uniform(-1.4, 1.4); a0 = q.uniform(0, 6.28); n = b.ruido(sem, 3)
    for j in range(-9, 10):
        for i in range(-9, 10):
            d = math.hypot(i, j * 1.05) + (n(i + 20, j + 20) - .5) * 1.4
            if d <= r_:
                e = math.hypot(i - ox, (j - oy) * 1.05); k = PAU[2 if i + j < 0 else 3] if d > r_ - 1.5 else CLARO[1 if (e * .8 + n(i, j)) % 2 < 1.05 else 0] if d < r_ - 1.5 else CLARO[2]
                if abs(math.atan2(j - oy, i - ox) - (a0 - math.pi)) < .16 and e > 1:
                    k = CLARO[3]
                pt(im, x + i, y + j, k)


def toras():
    im = tela(78, 44)
    for x, y, r_ in ((10, 36, 7.4), (25, 35, 8.4), (41, 36, 7), (54, 37, 6.2), (17, 23, 7.2), (33, 22, 7.8), (47, 25, 5.8), (26, 11, 6.4)):
        t = tela(78, 44); tora(t, x, y, r_, x + y); im.alpha_composite(contorno(t))
    t = tela(78, 44); pau(t, 58, 40, 75, 34, 7, PAU, 72); elipse(t, 74, 35, 3, 4, lambda x, y, e: CLARO[0 if e < .3 else 1 if e < .7 else 2]); im.alpha_composite(contorno(t))
    for x, y in ((63, 43), (68, 42), (5, 43), (48, 43)):
        b.ret(im, x, y, 3, 1, CLARO[0])
    return im


def feno():
    """Monte de feno com o forcado espetado."""
    im = tela(58, 54); r = random.Random(8); n = b.ruido(8, 5); t = tela(58, 54); pau(t, 47, 4, 36, 34, 3, CLARO, 81); im.alpha_composite(contorno(t)); t = tela(58, 54)
    for y in range(12, 54):
        f = (y - 12) / 41; w = 4 + 23 * f ** .62 + (n(3, y) - .5) * 4; cx = 27 + 2 * (1 - f)
        for x in range(int(cx - w), int(cx + w)):
            u = (x - cx) / w; pt(t, x, y, PALHA[max(0, min(4, int(1.4 + u * 1.2 + f * .8 + (n(x, y * 2) - .5) * 2)))])
    for _ in range(150):                                               # fios que caem do alto para os lados
        y = 13 + int(38 * r.random() ** .8); f = (y - 12) / 41; w = 4 + 21 * f ** .62; x = 27 + r.uniform(-w, w); d = (x - 27) / (w + 1); k = PALHA[r.choice((0, 0, 1, 2, 3))]
        for i in range(r.randrange(3, 8)):
            pt(t, x + d * i * .8, y + i, k)
    im.alpha_composite(contorno(t))
    for x, y in ((3, 52), (52, 51), (55, 53), (0, 50)):
        b.ret(im, x, y, 3, 1, PALHA[0]); pt(im, x + 3, y - 1, PALHA[1])
    return im


def carroca():
    """Carroça de mão, com feno amontoado."""
    im = tela(84, 54); t = tela(84, 54); n = b.ruido(17, 4); r = random.Random(17)
    for y in range(4, 30):
        f = (y - 4) / 25; w = 5 + 21 * f ** .7 + (n(2, y) - .5) * 4
        for x in range(int(31 - w), int(32 + w)):
            u = (x - 31) / w; pt(t, x, y, PALHA[max(0, min(4, int(1.3 + u * 1.2 + f * .6 + (n(x, y * 2) - .5) * 2)))])
    for _ in range(60):
        x, y = 31 + r.uniform(-20, 20), r.uniform(8, 26)
        for i in range(5):
            pt(t, x + i * (1 if x > 31 else -1) * .8, y + i * .8, PALHA[r.choice((0, 0, 1, 3))])
    im.alpha_composite(contorno(t)); t = tela(84, 54)
    pau(t, 3, 25, 60, 24, 6, CLARO, 171, .6); pau(t, 4, 31, 60, 30, 6, PAU, 172); pau(t, 5, 34, 3, 20, 4, PAU, 173); pau(t, 58, 34, 60, 19, 4, PAU, 174); pau(t, 60, 31, 82, 35, 3, CLARO, 175, 1); im.alpha_composite(contorno(t)); t = tela(84, 54)
    for y in range(-12, 13):                                         # roda de raios, um pouco gasta
        for x in range(-12, 13):
            d = math.hypot(x, y * 1.03) + (n(x + 30, y + 30) - .5) * .7; a = math.atan2(y, x)
            if 9 < d < 12:
                pt(t, 27 + x, 40 + y, PAU[1 if x + y < -3 else 2 if x + y < 8 else 3])
            elif d <= 9 and (abs(math.sin(a * 3 + .3)) * d < 1.1 or d < 2.8):
                pt(t, 27 + x, 40 + y, CLARO[2 if d > 2.8 else 0])
    im.alpha_composite(contorno(t)); return im


def calcada():
    """Pedras de rio assentadas na terra, de formas e tamanhos desiguais."""
    im = tela(264, 176); r = random.Random(31); pts = []
    dentro = lambda x, y, f=1.0: ((x - 132) / 126) ** 2 + ((y - 88) / 82) ** 2 < f
    for _ in range(9000):
        x, y = r.uniform(4, 260), r.uniform(4, 172); e = ((x - 132) / 126) ** 2 + ((y - 88) / 82) ** 2
        if e < 1 and r.random() > (e - .66) * 2.2 and all(((x - a) / 1.35) ** 2 + (y - q) ** 2 > (5.2 + t) ** 2 for a, q, t, _ in pts):
            pts.append((x, y, r.uniform(0, 1.6), r.choice((0, 0, 1, 1, 1, 2))))
    T = [c(k) for k in ("#c9b692", "#b7a281", "#a38d70", "#897460", "#6f5c50")]; grade = {}
    for p in pts:
        grade.setdefault((int(p[0] // 16), int(p[1] // 16)), []).append(p)
    n = b.ruido(5, 3)
    for y in range(176):
        for x in range(264):
            perto = sorted((math.hypot((x - a) / 1.35, y - q) + (n(x, y) - .5) * 1.1, a, q, k) for gx in (-1, 0, 1) for gy in (-1, 0, 1) for a, q, _, k in grade.get((x // 16 + gx, y // 16 + gy), ()))[:2]
            if not perto or perto[0][0] > 5.4:
                continue
            d, a, q, k = perto[0]; vao = perto[1][0] - d if len(perto) > 1 else 9
            if vao < 1.0:
                if dentro(x, y, .9):
                    pt(im, x, y, c("#94795a"))
                continue
            luz = (x - a) * .4 + (y - q); t = k + (-1 if luz < -2.6 else 1 if luz > 2.4 or vao < 2 and luz > 0 else 0); pt(im, x, y, T[max(0, min(4, t + (1 if n(x * 2, y * 2) > .78 else 0)))])
    return im


def floreira():
    """Meio barril velho com flores que passam da borda."""
    im = tela(38, 34); alturas = 14
    for y in range(18, 33):
        f = (y - 18) / alturas; w = 14.5 - 2.4 * f ** 2 + .6 * math.sin(y)
        for x in range(int(19 - w), int(19 + w) + 1):
            u = (x - 19) / w; ripa = int((u + 1) * 3.6 + .3 * math.sin(y / 5)); borda = abs((u + 1) * 3.6 - round((u + 1) * 3.6)) < .1
            pt(im, x, y, PAU[4] if borda else PEDRA[2 if u < .2 else 3] if y in (21, 22, 29) else PAU[min(4, (0 if ripa in (1, 3) else 1) + (1 if u > .45 else 0) + (1 if f > .75 else 0))])
    im = contorno(im); veg.copa(im, veg.A1, [(10, 17, 9, 6), (28, 18, 9, 6), (19, 13, 11, 8)], sem=31); r = random.Random(9); f = []
    while len(f) < 10:
        x, y = r.randrange(3, 33), r.randrange(6, 22)
        if im.getpixel((x, y))[3] and all(math.hypot(x - a, y - q) > 4.6 for a, q in f):
            f.append((x, y)); p, s = ((c("#e8707a"), c("#a83c52")), (c("#fff0e0"), c("#d8b8b0")), (c("#f0b850"), c("#b87a30")))[len(f) % 3]
            for i, j in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                pt(im, x + i, y + j, p if i + j < 1 else s)
            pt(im, x, y, c("#8a4a30"))
    return im


# ------------------------------------------------------------------ poço
def poco():
    im = tela(76, 100); t = tela(76, 100); pau(t, 14, 74, 16, 22, 6, PAU, 91, 1); im.alpha_composite(contorno(t)); t = tela(76, 100); pau(t, 61, 76, 59, 21, 6, PAU, 92, -1); im.alpha_composite(contorno(t))
    cx, cy = 38, 72; r = random.Random(12); mu = tela(76, 100)
    elipse(mu, cx, cy, 30, 11, lambda x, y, e: PEDRA[4]); b.ret(mu, 8, cy, 61, 14, PEDRA[4]); elipse(mu, cx, cy + 14, 30, 11, lambda x, y, e: PEDRA[4])
    def bloco(x, y, w, h, base):                                       # pedra solta, de canto arredondado
        for j in range(h):
            for i in range(w):
                if (i in (0, w - 1)) and (j in (0, h - 1)):
                    continue
                u = (x + i - cx) / 31; k = base + (0 if j == 0 else 1) + (1 if u > .45 else 0) + (1 if j == h - 1 else 0) + (1 if r.random() < .10 else 0); pt(mu, x + i, y + j, PEDRA[max(0, min(4, k))])
    for fila, dy in enumerate((3, 10, 17)):                             # parede curva
        x = 6 - fila * 3
        while x < 70:
            w = r.randrange(7, 13)
            for q in (x,):
                m_ = q + w / 2; u = (m_ - cx) / 31
                if abs(u) < .97:
                    bloco(int(q), int(cy + dy + 10.5 * math.sqrt(1 - u * u)) - 5, max(3, int(w - 1 - 3 * abs(u) ** 3)), 6, r.choice((0, 0, 1)))
            x += w
    for a in range(0, 360, 19):                                        # borda de cima
        t_ = math.radians(a + r.uniform(-3, 3)); x, y = cx + 27 * math.cos(t_), cy + 8.6 * math.sin(t_); w = 9 if abs(math.sin(t_)) > .5 else 6; bloco(int(x - w / 2), int(y - 3), w, 5, r.choice((-1, 0, 0)))
    elipse(mu, cx, cy, 21, 5.6, lambda x, y, e: c("#16233a") if y < cy + 1 else c("#24506a") if (x * 3 + y * 7) % 11 > 2 else c("#5a9cac")); im.alpha_composite(contorno(mu))
    for x, y, w in ((12, 92, 5), (50, 95, 6), (30, 82, 4)):             # musgo
        for i in range(w):
            pt(im, x + i, y - (i % 2), c("#5d7a3a")); pt(im, x + i, y + 1, c("#3f5a34"))
    t = tela(76, 100); pau(t, 12, 43, 64, 41, 6, CLARO, 93); im.alpha_composite(contorno(t))
    for i in range(9):                                                 # corda enrolada
        b.ret(im, 31 + i, 38 + (i % 2), 1, 8, CORDA[i % 3])
    t = tela(76, 100); pau(t, 63, 42, 69, 42, 3, PAU, 94); pau(t, 69, 42, 71, 51, 3, PAU, 95); pau(t, 71, 51, 75, 50, 3, CLARO, 96); im.alpha_composite(contorno(t))
    for j in range(16):
        pt(im, 38 + .5 * math.sin(j / 3), 46 + j, CORDA[j % 2])
    bd = tela(76, 100)                                                 # balde apoiado na borda
    for y in range(66, 78):
        w = 5.4 - (y - 66) * .13
        for x in range(int(50 - w), int(50 + w) + 1):
            pt(bd, x, y, PEDRA[2] if y in (68, 75) else CLARO[1 if x < 49 else 2 if x < 53 else 3])
    elipse(bd, 50, 66, 5, 1.8, lambda x, y, e: c("#24506a") if e < .6 else CLARO[0]); im.alpha_composite(contorno(bd)); te = tela(76, 100)
    for lado, tons in ((-1, CLARO), (1, PAU)):                          # telhado de ripas, um pouco cedido
        for k in range(5):
            f = k / 4; x0 = 38 + lado * (1 + 30 * f * .25); y0 = 3 + 24 * f * .25
            pau(te, 38 + lado * (2 + 7.4 * k), 6 + 4.6 * k + (1 if k == 3 else 0), 38 + lado * (11 + 7.4 * k), 11 + 4.6 * k + r.uniform(-.6, .8), 8, tons, 97 + k + lado)
    pau(te, 34, 5, 43, 4, 5, PAU, 109); im.alpha_composite(contorno(te))
    for x, y in ((18, 21), (20, 20), (23, 19), (47, 13), (50, 15)):
        b.ret(im, x, y, 3, 2, c("#6f8a40"))
    return im


# ------------------------------------------------------------------ bancas
def cesto(im, x, y, w, enche):
    """Cesto de vime com alguma coisa dentro."""
    t = tela(im.width, im.height); enche(t, x, y, w); im.alpha_composite(contorno(t)); t = tela(im.width, im.height)
    for j in range(8):
        l = w / 2 - j * .35
        for i in range(int(x - l), int(x + l) + 1):
            pt(t, i, y + j, PALHA[(1 if (i + j * 2) % 4 < 2 else 2) + (1 if i > x + l * .5 else 0) if j else 0])
    im.alpha_composite(contorno(t))


def fruta(cor, r_=2.6, folha=None):
    a, q, d = (c(k) for k in cor)

    def f(t, x, y, w):
        r = random.Random(int(x)); ps = [(x - w / 2 + 3 + i * (w - 6) / 4 + r.uniform(-.6, .6), y - 1 - (2 if i in (1, 3) else 0) - r.random()) for i in range(5)] + [(x - 3, y - 4.5), (x + 3, y - 4)]
        for px_, py in sorted(ps, key=lambda p: p[1]):
            elipse(t, px_, py, r_, r_, lambda i, j, e: a if i < px_ and j < py else q if e < .75 else d)
            if folha:
                pt(t, px_, py - r_, c(folha)); pt(t, px_ + 1, py - r_ - 1, c(folha))
    return f


def cenouras(t, x, y, w):
    for i in range(6):
        px_ = x - w / 2 + 3 + i * (w - 6) / 5; h = 6 + i * 3 % 4
        for j in range(h):
            b.ret(t, int(px_ + (j - h) * .3 * (1 if i % 2 else -1)), int(y - 1 - j), 2, 1, c("#f0934a") if j % 3 else c("#c4622e"))
        for d in (-1, 0, 1):
            for j in range(4):
                pt(t, px_ + d * j * .8 + 1, y - h - 1 - j, veg.VERDE[3 if d else 4])


def paes(t, x, y, w):
    for dx, dy, l in ((-6, -2, 6), (4, -1, 6), (-1, -5, 7)):
        elipse(t, x + dx, y + dy, l, 2.9, lambda i, j, e: PALHA[0 if j < y + dy - 1 else 1 if e < .7 else 3])
        for k in (-3, 0, 3):
            pt(t, x + dx + k, y + dy - 1, PALHA[3]); pt(t, x + dx + k + 1, y + dy - 2, PALHA[3])


def toldo(im, cor, sem, y0=3):
    """Pano listrado, esticado entre os paus e cedido no meio."""
    t = tela(im.width, im.height); w = im.width; r = random.Random(sem); bordas = [0.0]; n = b.ruido(sem, 6)
    while bordas[-1] < 1:
        bordas.append(bordas[-1] + r.uniform(.085, .118))
    for y in range(28):
        f = y / 27; x0 = 7 - 6 * f; x1 = w - 8 + 6 * f
        for x in range(int(x0), int(x1) + 1):
            u = (x - x0) / (x1 - x0); faixa = sum(1 for q in bordas if q <= u); cai = 3.2 * math.sin(u * math.pi) + .8 * math.sin(u * 9 + sem); onda = 2.4 * abs(math.sin(faixa * 1.7 + 1))
            if y > 20 + onda + (1.6 if abs(u * 10 % 1 - .5) < .3 else 0):
                continue
            k = c("#ece0c0") if faixa % 2 else c(cor); s = 1.08 if y < 4 else .76 if y > 17 else 1; s *= .88 if n(x, y / 3) > .66 else 1.05 if n(x, y / 3) < .3 else 1
            for q in (0, 1):
                pt(t, x, y0 + y + cai + q, tuple(min(255, int(v * s)) for v in k[:3]))
    im.alpha_composite(contorno(t))


def banca(cor, coisas, sem, frente):
    im = tela(96, 88); t = tela(96, 88); pau(t, 8, 86, 7, 12, 5, PAU, sem, 1); pau(t, 87, 87, 89, 12, 5, PAU, sem + 1, -1); pau(t, 10, 26, 86, 25, 3, PAU, sem + 2); im.alpha_composite(contorno(t))
    t = tela(96, 88)
    for k, (y, d) in enumerate(((62, 0), (69, 1), (76, -1))):
        pau(t, 5 + d, y, 91 + d, y + (.8 if k == 1 else -.5), 7, (PAU, CLARO, PAU)[k], sem + 5 + k)
    im.alpha_composite(contorno(t)); t = tela(96, 88); pau(t, 2, 57, 94, 56, 6, CLARO, sem + 9); im.alpha_composite(contorno(t))
    for x, w, f in coisas:
        cesto(im, x, 47, w, f)
    frente(im); toldo(im, cor, sem); return im


def frente1(im):
    t = tela(96, 88)                                                   # abóboras no chão e um pano na mesa
    for x, y, r_ in ((20, 80, 7), (31, 82, 5)):
        elipse(t, x, y, r_, r_ * .82, lambda i, j, e, x=x, y=y, r_=r_: c(("#f0a04a", "#d47a30", "#9c4c28")[0 if i < x - r_ * .2 and j < y else 2 if abs((i - x) % 4 - 2) < .6 or e > .8 else 1])); b.ret(t, x, int(y - r_ * .82) - 2, 2, 3, veg.VERDE[1])
    im.alpha_composite(contorno(t))


def frente2(im):
    for x, y, k in ((66, 86, "#cbb68c"), (78, 87, "#b89f78")):          # sacos de sal
        t = tela(96, 88); n = b.ruido(x, 4)
        for j in range(17):
            w = 3 + 5 * min(1, j / 5) ** .7 if j > 3 else 4 - j * .6
            for i in range(int(-w), int(w) + 1):
                q = c(k); s = 1.08 if i < -w * .3 else .74 if i > w * .5 else .94; s *= .86 if n(i + 9, j) > .64 else 1; pt(t, x + i, y - 17 + j, tuple(min(255, int(v * s)) for v in q[:3]))
        b.ret(t, x - 2, y - 14, 5, 1, CORDA[2]); im.alpha_composite(contorno(t))


def tecidos(t, x, y, w):
    for i, (k, h) in enumerate((("#4b7488", 11), ("#a8503f", 14), ("#d8b060", 9), ("#6f8a58", 12))):
        q = c(k); a = int(x - w / 2 + 2 + i * (w - 4) / 4)
        for j in range(h):
            for g in range(5):
                pt(t, a + g + (j // 6) * (1 if i % 2 else 0), y - j, tuple(min(255, int(v * (1.18 if g == 0 else .74 if g == 4 else 1))) for v in q[:3]))
        b.ret(t, a + 1, y - h, 3, 1, tuple(min(255, int(v * 1.35)) for v in q[:3]) + (255,)); pt(t, a + 2, y - h, PAU[3])


def potes(t, x, y, w):
    for i, (k, l) in enumerate((("#a8674a", 4), ("#cbb68c", 3), ("#7d5a6a", 3.6))):
        q = c(k); a = x - w / 2 + 5 + i * (w - 9) / 2
        for j in range(10 + i % 2 * 3):
            f = j / 9; e = l * (.7 + .4 * math.sin(min(1, f) * math.pi))
            for g in range(int(-e), int(e) + 1):
                pt(t, a + g, y - j, tuple(min(255, int(v * (1.16 if g < -e * .3 else .72 if g > e * .5 else 1))) for v in q[:3]))


# ------------------------------------------------------------------ plantação
def plantio(planta, sem):
    """Leiras curvas, terra irregular e pés em pontos diferentes do crescimento."""
    im = tela(136, 82); n, n2 = b.ruido(sem, 9), b.ruido(sem + 3, 3); T = [c(x) for x in ("#8a6048", "#6d4838", "#54352f", "#3c2529")]; r = random.Random(sem); pl = Image.open(f"{m.SAIDA}/horta/{planta}.png").convert("RGBA")
    dentro = lambda x, y: abs(x - 68) < 63 + (n(4, y) - .5) * 9 and abs(y - 45) < 34 + (n(x, 5) - .5) * 7 and ((x - 68) / 66) ** 8 + ((y - 45) / 36) ** 8 < 1
    leira = lambda x: 3.4 * math.sin(x / 31 + sem) + 1.2 * math.sin(x / 9)
    for y in range(82):
        for x in range(136):
            if dentro(x, y):
                f = ((y - leira(x)) % 17) / 17; k = 3 if f < .16 else 1 if f < .34 else 0 if f < .52 else 1 if f < .78 else 2; k = min(3, k + (1 if n2(x, y) > .68 else 0)); pt(im, x, y, T[k])
    im = contorno(im)
    for j in range(4):
        x = 8 + r.uniform(0, 6)
        while x < 116:
            y = 17 * j + 24 + leira(x + 8) + r.uniform(-1.5, 1.5)
            if r.random() > .10 and dentro(x + 8, y):
                k = r.choices((1, 2, 3), (1, 3, 6))[0]; q = pl.crop((k * 16, 0, k * 16 + 16, 16)); im.alpha_composite(q.transpose(Image.FLIP_LEFT_RIGHT) if r.random() < .5 else q, (int(x), int(y) - 13))
            x += r.uniform(12, 18)
    return im


OBJETOS = {"calcada": calcada, "carroca": carroca, "quadro": quadro, "banco": banco, "caixote": caixote, "toras": toras, "feno": feno, "floreira": floreira, "poco": poco,
           "banca1": lambda: banca("#b8482f", ((20, 20, cenouras), (43, 21, fruta(("#a6d06a", "#74b061", "#2f6b52"), 3.4)), (64, 18, fruta(("#f08a6a", "#c03a34", "#7a2632"), 2.6, "#4c8c58")), (82, 14, paes)), 141, frente1),
           "banca2": lambda: banca("#3f6a80", ((22, 24, tecidos), (47, 21, potes), (72, 24, paes)), 153, frente2),
           "plantio1": lambda: plantio("planta_cenoura", 5), "plantio2": lambda: plantio("planta_couve", 8)}
CORVO = (("..kkk.....", ".kBbkk....", "yykbbbkk..", "..kbBbbbk.", "..kkbbBbbk", "...kkbbbbk", "....kkkkbk", "....y.y.kk"),
         ("...kkk....", "..kbBkk...", "..kbbkbkk.", "..kybbbbk.", "..kybbBbbk", "...kkbbbbk", "....kkkkbk", "....y.y.kk"))


def espantalho(k):
    """Espantalho velho, meio torto: saco de juta costurado, paletó remendado e chapéu mole. O corvo não liga para ele."""
    v = .5 - .5 * math.cos(k / 8 * 2 * math.pi); W, H = 76, 84; im = tela(W, H); r = random.Random(17); n = b.ruido(91, 4)
    t = tela(W, H); pau(t, 38, 83, 35, 20, 5, PAU, 92, 1.4); pau(t, 7, 41, 70, 35, 4, PAU, 93, -1.2); im.alpha_composite(contorno(t))
    barra = lambda x: 41 - (x - 7) / 63 * 6
    pal = [c(x) for x in ("#9a6a5a", "#7c4c48", "#5f383c", "#452a32")]

    def feixe(x, y, dx, dy, q, comp):                                  # punhado de palha
        for _ in range(q):
            a, u = r.uniform(-.9, .9), r.uniform(.6, 1) * comp; kk = PALHA[r.choice((0, 0, 1, 1, 2, 3))]
            for i in range(int(u)):
                pt(t, x + dx * i - dy * a * i * .7 + r.uniform(-.2, .2), y + dy * i + dx * a * i * .7 + i * i * .02, kk)
    t = tela(W, H); feixe(11, 42, -1, .15, 16, 9); feixe(65, 37, 1, .25, 16, 9); feixe(30, 66, 0, 1, 12, 8); feixe(43, 66, .1, 1, 12, 8); im.alpha_composite(contorno(t))
    t = tela(W, H)                                                     # mangas penduradas na travessa
    for x in range(12, 65):
        perto = 1 - min(1, abs(x - 37) / 26); cai = 8 + 4 * perto + 1.6 * n(x, 2) + v * .9 * math.sin(x / 5)
        for y in range(int(barra(x)) - 4, int(barra(x) + cai)):
            g = n(x * .8, y * .8) + (y - barra(x)) / 26; pt(t, x, y, pal[0 if g < .42 else 1 if g < .74 else 2 if g < .98 else 3])
    for y in range(33, 69):                                            # corpo do paletó, barra puída
        f_ = (y - 33) / 35; w = 11 + 3.2 * f_ + .8 * math.sin(y / 5); s_ = v * 2.4 * f_ * f_
        for x in range(int(37 - w), int(38 + w)):
            if y > 63 + 4 * n(x * 1.7, 9) + (2 if x % 7 < 3 else 0):
                continue
            g = n(x * .7, y * .5) + (x - 37) / w * .30 + .16 * math.sin((x + y * .25) / 2.6); pt(t, x + s_, y, pal[0 if g < .34 else 1 if g < .66 else 2 if g < .92 else 3])
    for y in range(37, 65):                                            # abertura do paletó
        s_ = v * 2.4 * ((y - 33) / 35) ** 2; x = 38 + (y - 37) * .06 + s_; pt(t, x, y, pal[3]); pt(t, x + 1, y, pal[2]) if y % 4 else None
    im.alpha_composite(contorno(t)); t = tela(W, H)
    for (x, y, w, h, ton) in ((27, 53, 7, 7, ("#8aa07a", "#6c8264")), (42, 46, 6, 5, ("#d0a45c", "#a87c42")), (17, 42, 5, 5, ("#7f9aa6", "#5f7c8a"))):   # remendos com linha à mostra
        s_ = v * 2.4 * ((y - 33) / 35) ** 2 if x > 20 else 0
        for j in range(h):
            for i in range(w):
                if (i, j) in ((0, 0), (w - 1, h - 1)):
                    continue
                pt(t, x + i + s_ + (j > 3), y + j, c(ton[(i + j) % 3 == 0]))
        for i in range(-1, w + 1, 2):
            pt(t, x + i + s_, y - 1, CORDA[0]); pt(t, x + i + s_ + 1, y + h, CORDA[0])
    for y in (43, 50):
        b.ret(t, int(35 + v * .5), y, 2, 2, c("#e0c07a"))
    for x in range(26, 50):                                            # corda na cintura
        y = 57 + 1.2 * math.sin((x - 26) / 24 * math.pi); pt(t, x + v * 1.1, y, CORDA[x % 3 > 0]); pt(t, x + v * 1.1, y + 1, CORDA[2])
    for j in range(8):
        pt(t, 33 + v * 2 + (j > 4), 58 + j, CORDA[j % 2])
    im.alpha_composite(t); t = tela(W, H); feixe(33, 34, -.7, .7, 9, 7); feixe(41, 33, .7, .7, 9, 7); feixe(37, 34, 0, 1, 8, 6); im.alpha_composite(contorno(t))
    cab = tela(W, H); t = tela(W, H); juta = [c(x) for x in ("#e4cc98", "#cbab74", "#a88655", "#80623f")]  # cabeça de saco, caída para o lado
    for y in range(13, 35):
        for x in range(24, 50):
            u = (x - 36.4 - (y - 24) * .12) / (9.6 - (.8 if y > 29 else 0)); e = u * u + ((y - 24) / 10.2) ** 2 + (n(x, y) - .5) * .16
            if e < 1:
                g = u * .5 + (y - 24) / 30 + (n(x * 1.4, y * 1.4) - .5) * .5; pt(t, x, y, juta[max(0, min(3, int(1.15 + g * 1.7) + ((x + y * 2) % 7 == 0)))])
    cab.alpha_composite(contorno(t))
    for i, j in ((0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2)):
        pt(cab, 31 + i, 23 + j, c("#3c2a30"))
    pt(cab, 32, 24, c("#8c6a50"))                                      # um olho é botão, o outro é linha
    for i in range(4):
        pt(cab, 39 + i, 22 + i, c("#3c2a30")); pt(cab, 42 - i, 22 + i, c("#3c2a30"))
    for i in range(12):                                                # boca costurada
        y = 29.4 + 1.5 * math.sin(i / 11 * math.pi) - i * .12; pt(cab, 31 + i, y, c("#6b3338"))
        if i % 3 == 1:
            pt(cab, 31 + i, y - 1, c("#6b3338")); pt(cab, 31 + i, y + 1, c("#6b3338"))
    for y in range(18, 22):
        pt(cab, 45 - (y % 2), y, CORDA[0])
    t = tela(W, H); cha = [c(x) for x in ("#b89a62", "#94764a", "#6e5538", "#4e3b2e")]                    # chapéu mole, com a ponta tombada
    for y in range(1, 17):
        f_ = (y - 1) / 15; cx = 37 + 6.5 * (1 - f_) ** 1.7 + v * .8 * (1 - f_); w = 2.4 + 7 * f_ ** .7
        for x in range(int(cx - w), int(cx + w + 1)):
            g = (x - cx) / w * .8 + (n(x, y + 40) - .5) * 1.2; pt(t, x, y, cha[max(0, min(3, int(1.3 + g)))])
    for x in range(20, 54):
        u = (x - 37) / 17; meio = 17 - 1.5 * u + 3.4 * u * u * (1 if u < 0 else .55) + v * .6 * abs(u); g = 2.4 * (1 - u * u) ** .5 + .6
        for y in range(int(meio - g + .5), int(meio + g + 1)):
            if not (x in (25, 26) and y > meio):                       # rasgo na aba
                pt(t, x, y, cha[max(0, min(3, int(.7 + (y - meio + g) / (2 * g) * 2.2 + (n(x * 1.3, y) - .5) * 1.2)))])
    for x in range(29, 46):
        y = 13.4 - (x - 37) * .08; pt(t, x, y, c("#7d4a4a")); pt(t, x, y + 1, c("#5c343c"))
    cab.alpha_composite(contorno(t)); im.alpha_composite(cab)
    t = tela(W, H)
    for j, l in enumerate(CORVO[1 if k in (4, 5) else 0]):
        for i, q in enumerate(l):
            if q != ".":
                pt(t, 54 + i, 25 + j, {"k": c("#17131f"), "b": c("#34304a"), "B": c("#5c5a7c"), "y": c("#c98f3a")}[q])
    im.alpha_composite(t); return im


VIVOS = {"balanco": (balanco, 16), "varal": (varal, 8), "espantalho": (espantalho, 8)}


if __name__ == "__main__":
    s, x, y = Image.new("RGBA", (560, 366), (140, 187, 115, 255)), 4, 172
    for im in [balanco(1), varal(0), varal(2), poco()] + [f() for n, f in OBJETOS.items() if n != "poco"]:
        if x + im.width > 556:
            x, y = 4, y + 92
        s.alpha_composite(im, (x, y - im.height)); x += im.width + 5
    s.alpha_composite(Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((15, 8, 65, 70)), (400, 20)); s.resize((1960, 1281), 0).convert("RGB").save(sys.argv[1])
