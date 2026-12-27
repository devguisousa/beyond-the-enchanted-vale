"""Vegetação variada, com as folhas, troncos e cores das duas árvores aprovadas.

As copas usam a textura das árvores do PixelLab, recortada em formatos novos. Capim,
flores e plantas de água têm quatro quadros, para balançar de leve com o vento.
"""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

b, c = m.base, m.base.c
A1, A2 = (Image.open(f"{m.SAIDA}/{n}.png").convert("RGBA") for n in ("arvore1", "arvore2"))
LINHA = c("#0f2426")
VERDE = [c(x) for x in ("#1f4a44", "#2f6b52", "#4c8c58", "#74b061", "#a6d06a", "#d6e680")]
SECO = [c(x) for x in ("#5a4028", "#86602f", "#b48a40", "#d8b45c", "#f0d88a")]


def tela(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def cor(im, f):
    im = im.copy(); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3]:
                px[x, y] = tuple(max(0, min(255, int(v))) for v in f(*p[:3])) + (255,)
    return im


def folhas(fonte, x, y):
    """Pixel da copa: a região clara fica à esquerda, e a escura, à direita."""
    p = fonte.getpixel((max(8, min(fonte.width - 9, x)), max(8, min(86, y))))
    return p if p[3] else fonte.getpixel((60, 40))


def sem_soltos(im, minimo=14, diagonal=True):
    """Apaga grupos pequenos de pixels separados do desenho."""
    falta = {(x, y) for y in range(im.height) for x in range(im.width) if im.getpixel((x, y))[3]}
    while falta:
        fila, grupo = [falta.pop()], []
        while fila:
            x, y = fila.pop(); grupo.append((x, y))
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    if (x + i, y + j) in falta and (diagonal or not i or not j):
                        falta.discard((x + i, y + j)); fila.append((x + i, y + j))
        if len(grupo) < minimo:
            for p in grupo:
                im.putpixel(p, (0, 0, 0, 0))
    return im


def copa(o, fonte, bolas, sem=1):
    """Copa em massas, com luz em cima e sombra embaixo. A borda é lisa, com pontas de folha espaçadas."""
    n, g = b.ruido(sem * 17, 7), b.ruido(sem * 29, 5); px = {}
    x0, x1 = min(q[0] - q[2] for q in bolas), max(q[0] + q[2] for q in bolas); y0, y1 = min(q[1] - q[3] for q in bolas), max(q[1] + q[3] for q in bolas)
    for cx, cy, rx, ry in bolas:
        uc, vc = (cx - x0) / (x1 - x0), (cy - y0) / (y1 - y0)
        for y in range(max(0, int(cy - ry - 3)), min(o.height, int(cy + ry + 4))):
            for x in range(max(0, int(cx - rx - 3)), min(o.width, int(cx + rx + 4))):
                a = math.atan2((y - cy) / ry, (x - cx) / rx); ponta = .05 * abs(math.sin(a * (rx + ry) / 5.2 + sem))
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < .93 + ponta * 2 + (n(x, y) - .5) * .22:
                    # cada massa copia um pedaço da copa original em tamanho real, sem esticar
                    p = folhas(fonte, int(10 + uc * (fonte.width - 20) + x - cx), int(9 + vc * 78 + y - cy)); d = (x - cx) / rx * .5 + (y - cy) / ry + (g(x, y) - .5) * .3
                    k = 1.08 if d < -.75 else 1 if d < .42 else .84 if d < .82 else .68
                    px[(x, y)] = tuple(min(255, int(v * k)) for v in p[:3]) + (255,)
    for q in [q for q in px if sum((q[0] + i, q[1] + j) in px for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) < 2]:
        del px[q]
    for (x, y) in px:
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + i, y + j) not in px and 0 <= x + i < o.width and 0 <= y + j < o.height:
                o.putpixel((x + i, y + j), LINHA)
    for q, k in px.items():
        o.putpixel(q, k)
    return px


def tronco(o, x, base, topo, tipo=1, tinta=None):
    """Tronco e raízes da árvore aprovada, encurtados tirando fileiras do meio."""
    t = A1.crop((24, 92, 108, 162)); falta = t.height - (base - topo)
    if falta > 0:
        q = tela(t.width, t.height - falta); q.paste(t.crop((0, 0, t.width, 14)), (0, 0)); q.paste(t.crop((0, 14 + falta, t.width, t.height)), (0, 14)); t = q
    for y in range(t.height - 20):                                    # restos de copa e galhos soltos ao lado do tronco
        for i in range(t.width):
            p = t.getpixel((i, y))
            if p[3] and (abs(i - 39) > 17 or p[1] > p[0] + 6 and (y < 12 or abs(i - 39) > 11)):
                t.putpixel((i, y), (0, 0, 0, 0))
    if tinta:
        t = cor(t, tinta)
    o.alpha_composite(t, (x - 39, base - t.height))


def pinheiro(sem, alto=158):
    """Camadas de ramos em ponta, mais largas embaixo."""
    o = tela(96, alto); r, n = random.Random(sem), b.ruido(sem * 5, 3); tronco(o, 48, alto - 1, alto - 44); px = {}
    f = lambda R, G, B: (R * .62 + 4, G * .84 + 6, B * .98 + 14); fonte = cor(A1, f); camadas = 6
    for k in range(camadas - 1, -1, -1):
        cima = 2 + k * (alto - 46) / camadas; fundo = cima + 34 + k * 2; meia = 13 + k * 5.6
        for y in range(int(cima), int(fundo)):
            v = max(0, (y - cima) / (fundo - cima)); w = 1 + meia * v ** .86
            for x in range(int(48 - w - 4), int(48 + w + 5)):
                dente = 3.4 * abs(((x + k * 5) % 9) / 9 - .5) * 2 * v
                pe_ = fundo + (abs(x - 47.5) / (w + .1)) ** 2 - dente * 1.6      # barra recortada da camada
                if abs(x - 47.5) < w - dente * .4 + (n(x, 3) - .5) * 1.2 and y < pe_:
                    u = (x - 48) / (meia + 1); p = folhas(fonte, int(66 + u * 52), int(16 + v * 34 + k * 5)); falta = pe_ - y; q = .60 if falta < 3.5 else .78 if falta < 7 + 2 * n(x * 2, k) else 1.14 if u < .05 and v < .62 else .96
                    if v > .16 or k == 0:
                        px[(x, y)] = tuple(min(255, int(a * q)) for a in p[:3]) + (255,)
                    elif (x, y) in px:
                        px[(x, y)] = tuple(int(a * .55) for a in p[:3]) + (255,)
    for (x, y) in px:
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + i, y + j) not in px and 0 <= x + i < 96 and 0 <= y + j < alto:
                o.putpixel((x + i, y + j), LINHA)
    for q, k in px.items():
        if 0 <= q[0] < 96 and 0 <= q[1] < alto:
            o.putpixel(q, k)
    return o


def betula():
    """Tronco claro com marcas escuras e copa leve, verde-limão."""
    o = tela(100, 160)
    for y in range(66, 158):                                            # tronco fino
        w = 5 if y < 140 else 5 + (y - 140) // 5
        for x in range(50 - w - 1, 50 + w + 2):
            u = (x - 50) / (w + .5); k = (232, 226, 210) if u < -.3 else (206, 198, 188) if u < .4 else (156, 146, 148)
            if abs(x - 50) > w:
                k = LINHA[:3]
            elif (y * 7 + (x > 50) * 11) % 17 < 2 and (x + y) % 5 or (y * 5) % 23 == 0 and u > -.2:
                k = (66, 54, 60)
            o.putpixel((x, y), tuple(k) + (255,))
    for x in range(36, 66):
        if abs(x - 50) > 7:
            o.putpixel((x, 156 + (x % 3 == 0)), LINHA)
    for (x0, y0, dx) in ((49, 88, -1), (52, 80, 1)):
        for i in range(16):
            for j in range(2):
                o.putpixel((x0 + dx * i, y0 - i + j), (206, 198, 188, 255) if j == 0 else LINHA)
    f = lambda R, G, B: (R * 1.06 + 16, G * 1.02 + 16, B * .80 + 6)
    copa(o, cor(A1, f), [(30, 62, 22, 18), (70, 58, 23, 19), (50, 72, 26, 16), (38, 36, 25, 21), (64, 34, 24, 20), (50, 20, 21, 17)], sem=3)
    return o


def menor(im, colunas, linhas):
    """Encolhe sem redimensionar: retira colunas e linhas inteiras, espalhadas."""
    o = tela(im.width - len(colunas), im.height - len(linhas)); xs, ys = [x for x in range(im.width) if x not in colunas], [y for y in range(im.height) if y not in linhas]
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            o.putpixel((i, j), im.getpixel((x, y)))
    return o


ROSA = [c(x) for x in ("#3d1f3a", "#6b3354", "#a04f70", "#cf7a90", "#eda6ae", "#ffd3cf")]


def frutifera(tipo):
    """Macieira ou cerejeira, a partir da árvore aprovada, mais baixa e com tronco curto."""
    o = menor(A1, {9, 22, 35, 49, 70, 84, 98, 111, 124}, {14, 29, 43, 57, 71, *range(108, 130)}); r = random.Random(4); px = set()
    for y in range(o.height):
        for x in range(o.width):
            p = o.getpixel((x, y))
            if p[3] and y < 96 and p[1] >= p[0] - 2 and sum(p[:3]) > 90:
                px.add((x, y))
                if tipo != "maca":
                    v = p[0] * .3 + p[1] * .6 + p[2] * .1; o.putpixel((x, y), ROSA[0 if v < 52 else 1 if v < 80 else 2 if v < 112 else 3 if v < 150 else 4 if v < 188 else 5])
    cheio = lambda x, y, m_: all((x + i, y + j) in px for i in range(-1, m_) for j in range(-1, m_)); feitas = []
    if tipo == "maca":
        for _ in range(4000):
            x, y = r.randrange(6, o.width - 8), r.randrange(10, 86)
            if len(feitas) < 14 and cheio(x, y, 6) and all(math.hypot(x - i, y - j) > 13 for i, j in feitas):
                feitas.append((x, y))
                for j, l in enumerate(("..v..", ".kvk.", "krhrk", "krrrk", "kdrdk", ".kkk.")):
                    for i, k in enumerate(l):
                        if k != ".":
                            o.putpixel((x + i, y + j), {"k": c("#4a1c2a"), "v": c("#6f9a48"), "r": c("#c8382f"), "h": c("#ff9a7a"), "d": c("#96283a")}[k])
    else:
        for _ in range(3000):                                       # cachos de flor, em grupos de três
            x, y = r.randrange(4, o.width - 6), r.randrange(4, 90)
            if len(feitas) < 34 and cheio(x, y, 4) and all(math.hypot(x - i, y - j) > 8 for i, j in feitas):
                feitas.append((x, y))
                for i, j in ((0, 0), (1, 0), (0, 1), (2, 1), (1, 2)):
                    o.putpixel((x + i, y + j), c("#fff0ea") if i + j < 2 else c("#f7bfc4"))
    return o


def muda():
    """Árvore nova, pequena."""
    o = tela(64, 86); t = A1.crop((52, 98, 78, 150)); q = tela(12, 44)
    for y in range(44):
        for x in range(8):
            p = t.getpixel((4 + x * 2, y)); q.putpixel((2 + x, y), p if p[3] else c("#5a382f"))
        q.putpixel((1, y), LINHA); q.putpixel((10, y), LINHA)
    o.alpha_composite(q, (26, 41)); b.ret(o, 23, 84, 18, 1, LINHA); b.ret(o, 25, 83, 14, 1, c("#5a382f"))
    copa(o, A1, [(22, 40, 19, 15), (42, 38, 19, 16), (32, 22, 20, 17)], sem=8); return o


def moita(var):
    """Moitas de folhas largas, com sombra no pé. 4: flores; 5: frutinhas."""
    w, h = {1: (54, 38), 2: (42, 30), 3: (50, 35), 4: (56, 40), 5: (46, 34)}[var]; o = tela(w, h)
    fonte = {1: A1, 2: cor(A1, lambda R, G, B: (R * .66, G * .84, B * .92 + 8)), 3: A2, 4: A1, 5: cor(A1, lambda R, G, B: (R * .82, G * .92, B * .84))}[var]
    bolas = [(w * .24, h * .62, w * .21, h * .30), (w * .76, h * .62, w * .21, h * .30), (w * .5, h * .66, w * .27, h * .28), (w * .36, h * .36, w * .23, h * .28), (w * .64, h * .34, w * .22, h * .27)]
    px = copa(o, fonte, bolas, sem=10 + var); r = random.Random(var)
    for (x, y) in list(px):                                             # folhas soltas: três pixels em leque
        if r.random() < .055 and all(q in px for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y + 2))):
            p = px[(x, y)]; cl = tuple(min(255, int(v * 1.22 + 8)) for v in p[:3]) + (255,); es = tuple(int(v * .62) for v in p[:3]) + (255,)
            o.putpixel((x, y), cl); o.putpixel((x - 1, y), cl); o.putpixel((x, y + 1), es); o.putpixel((x + 1, y), es)
    feitas = []
    for _ in range(900):
        x, y = r.randrange(4, w - 5), r.randrange(4, h - 8)
        if var in (4, 5) and len(feitas) < (9 if var == 4 else 12) and all((x + i, y + j) in px for i in range(4) for j in range(4)) and all(math.hypot(x - i, y - j) > (8 if var == 4 else 6) for i, j in feitas):
            feitas.append((x, y))
            if var == 4:
                p, s = (c("#f2a6b4"), c("#c86a84")) if len(feitas) % 3 else (c("#fff0ea"), c("#e0b4b8"))
                for i, j in ((1, 0), (2, 0), (0, 1), (3, 1), (0, 2), (3, 2), (1, 3), (2, 3), (1, 1), (2, 2)):
                    o.putpixel((x + i, y + j), p if i + j < 4 else s)
                o.putpixel((x + 2, y + 1), c("#f0c050")); o.putpixel((x + 1, y + 2), c("#d08a34"))
            else:
                b.ret(o, x, y, 3, 3, c("#a8324a")); o.putpixel((x, y), c("#ff8a94")); o.putpixel((x + 2, y + 2), c("#5e2038"))
    return o


# --------------------------------------------------------------- plantas que balançam: quatro quadros
VENTO = [.5 - .5 * math.cos(k / 8 * 2 * math.pi) for k in range(8)]


def pe(o, x0, x1, y, sem, escuro=0):
    """Pé da touceira: tufos baixos de altura desigual, no lugar de uma linha reta."""
    r = random.Random(sem)
    for x in range(x0, x1):
        u = abs(x - (x0 + x1) / 2) / ((x1 - x0) / 2); h_ = r.randrange(1, 4) if u < .7 else r.randrange(0, 2)
        for j in range(h_):
            o.putpixel((x, min(o.height - 1, y - j + (1 if r.random() < .3 and u < .6 else 0))), VERDE[min(3, escuro + 1 + (1 if j else 0))])


def lamina(o, x, base, alt, curva, tons, vento, larg=2):
    """Uma folha de capim, que afina e pende para o lado."""
    for j in range(alt):
        f = j / alt; xx = x + (curva + vento * 1.8) * f ** 2; w = larg if f < .55 else 1; k = tons[0] if f < .22 else tons[1] if f < .5 else tons[2] if f < .84 else tons[3]
        for i in range(w):
            p = (int(round(xx)) + i, base - j)
            if 0 <= p[0] < o.width and 0 <= p[1] < o.height:
                o.putpixel(p, k if i == 0 else tons[max(0, tons.index(k) - 1)])


def capim(var, v):
    o = tela(28, 22); r = random.Random(20 + var); tons = VERDE[1:5] if var != 3 else [SECO[0], SECO[1], SECO[2], SECO[3]]
    pe(o, 6, 22, 20, var, 1)
    for k in range(13 if var == 1 else 9):
        x = 5 + k * (18 / (13 if var == 1 else 9)) + r.uniform(-.8, .8); lamina(o, x, 20, r.randrange(9, 19) - abs(int(x) - 14) // 2, (x - 14) * .5, tons, v, 1 + (k % 2))
    if var == 3:
        for x, y in ((9, 5), (15, 2), (20, 6)):
            for j in range(4):
                b.ret(o, int(x + v * 1.6), y + j, 2, 1, SECO[4 if j < 2 else 3])
    return o


def flor(var, v):
    """Touceiras de flores: margaridas, papoulas, lavanda e amarelas."""
    o = tela(34, 26); r = random.Random(30 + var); P = {1: ("#fff6e6", "#d8cbb8", "#f0b440"), 2: ("#f0c050", "#c08a30", "#8a5228"), 3: ("#e06a72", "#a83c52", "#3a2430"), 4: ("#a9a4e0", "#7470b8", "#d8d4f6")}[var]; p = [c(k) for k in P]
    pe(o, 7, 27, 24, 40 + var, 1)
    for k in range(9):
        lamina(o, 7 + k * 2.4, 24, r.randrange(5, 10), (k - 4) * .7, VERDE[1:5], v * .5, 1 + k % 2)
    for k, (x, a) in enumerate(((8, 13), (14, 18), (20, 15), (26, 11), (17, 10))):
        dx = int(round(v * 1.7 * a / 18)); y = 24 - a
        for j in range(a):
            o.putpixel((x + int(round(dx * (j / a) ** 2)), 24 - j), VERDE[2 if j < a // 2 else 3])
        x += dx
        if var == 4:
            for j in range(8):
                b.ret(o, x - (j % 2), y - 2 + j, 2 if j else 1, 1, p[2] if j % 3 == 0 else p[0] if x % 2 else p[1])
        else:
            for i, j in ((0, -2), (0, 2), (-2, 0), (2, 0), (-1, -1), (1, -1), (-1, 1), (1, 1)):
                o.putpixel((x + i, y + j), p[0] if i + j < 1 else p[1])
            for i, j in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                o.putpixel((x + i, y + j), p[0] if j < 1 else p[1])
            o.putpixel((x, y), p[2])
    return o


def samambaia(v):
    o = tela(36, 24)
    for k, (ang, comp) in enumerate(((168, 15), (12, 15), (145, 17), (35, 17), (118, 17), (62, 17), (92, 16))):
        a = math.radians(ang + v * 3)
        for i in range(comp):
            f = i / comp; x, y = 18 + math.cos(a) * i, 22 - math.sin(a) * i + 7 * f ** 2.2 * (1 if abs(ang - 90) > 20 else .4); w = 3.2 * (1 - f) + .6
            for j in range(-int(w), int(w) + 1):
                if (i + abs(j)) % 2 == 0 or j == 0:
                    q = (int(x - math.sin(a) * j), int(y - math.cos(a) * j))
                    if 0 <= q[0] < 36 and 0 <= q[1] < 24:
                        o.putpixel(q, VERDE[1 if j > 0 else 3 if f > .35 else 2] if j else VERDE[4 if f > .4 else 3])
    return o


def taboa(v):
    """Planta de beira de lago, com as espigas marrons."""
    o = tela(30, 44)
    for k, (x, a, cv) in enumerate(((5, 24, -4), (9, 32, -2), (13, 36, 0), (17, 34, 1), (21, 28, 3), (25, 20, 5), (15, 26, -2), (19, 22, 3))):
        lamina(o, x, 43, a, cv, VERDE[1:5], v, 2)
    for x, y in ((10, 6), (17, 3), (22, 10)):
        d = int(round(v * 1.8))
        for j in range(43 - y - 9):
            o.putpixel((x + int(round(d * (1 - j / 34) ** 2)), y + 9 + j), VERDE[2])
        b.ret(o, x + d - 1, y, 3, 9, c("#6b4030")); b.ret(o, x + d - 1, y, 1, 8, c("#a06a48")); b.ret(o, x + d + 1, y + 1, 1, 8, c("#43262b")); o.putpixel((x + d, y - 1), c("#d8b45c")); o.putpixel((x + d, y - 2), c("#d8b45c"))
    return o


def cogumelos():
    o = tela(24, 18)
    for x, y, w in ((3, 6, 9), (12, 2, 10), (9, 11, 6)):
        b.ret(o, x + w // 2 - 1, y + 4, 4 if w > 6 else 2, 18 - y - 5, c("#e6d8bc")); b.ret(o, x + w // 2 + (2 if w > 6 else 0), y + 4, 1, 18 - y - 5, c("#a8927d"))
        for j in range(5 if w > 6 else 3):
            l = min(w, 4 + j * 3); b.ret(o, x + (w - l) // 2, y + j, l, 1, c(("#e07a5a", "#c8503c", "#b03c34", "#8a2c30", "#5e2228")[j]))
        o.putpixel((x + w // 2 - 1, y + 1), c("#ffeedd")); o.putpixel((x + w // 2 + 2, y + 2), c("#ffeedd")); o.putpixel((x + 1, y + 3), c("#ffeedd")) if w > 6 else None
    return b.contornar(o, c("#2a1a20"))


ARVORES = {"arvore3": lambda: pinheiro(3), "arvore4": betula, "arvore5": lambda: frutifera("maca"), "arvore6": lambda: frutifera("flor"), "arvore7": muda, "arvore8": lambda: pinheiro(9, 134)}
FIXAS = {**ARVORES, **{f"arbusto{k}": (lambda k=k: moita(k)) for k in range(1, 6)}, "cogumelos": cogumelos}
VIVAS = {**{f"capim{k}": (lambda v, k=k: capim(k, v)) for k in (1, 2, 3)}, **{f"flores{k}": (lambda v, k=k: flor(k, v)) for k in (1, 2, 3, 4)}, "samambaia": samambaia, "taboa": taboa}


def arte(nome):
    """Caminho da imagem de um objeto do mapa: a versão nova das plantas, se houver."""
    p = f"{m.SAIDA}/plantas/{nome}.png"
    return p if os.path.exists(p) else f"{m.SAIDA}/{nome}.png"


def variar(objetos, sem):
    """Troca parte das árvores, moitas e flores por espécies novas, em grupos, sem mudar os lugares."""
    r, mata = random.Random(sem), b.ruido(sem + 3, 7); o = []
    for n, x, y in objetos:
        if n in ("arvore1", "arvore2"):
            s = r.random(); denso = mata(x, y)
            if n == "arvore1":
                n = ("arvore3" if s < .5 else "arvore8" if s < .8 else n) if denso > .60 else "arvore4" if s < .13 else "arvore5" if s < .19 else "arvore7" if s < .27 else "arvore6" if s < .295 else n
            else:
                n = "arvore4" if s < .12 else "arvore8" if s < .22 else n
        elif n == "arbusto1":
            n = r.choice(("arbusto1", "arbusto1", "arbusto4", "arbusto5"))
        elif n.startswith("flores"):
            n = r.choice(("flores1", "flores2", "flores3", "flores4"))
        o.append((n, x, y))
    return o


def semear(qtd, largura, altura, pode, sem):
    """Plantas baixas, sem colisão, em touceiras."""
    r, o = random.Random(sem), []
    while len(o) < qtd:
        x, y = r.uniform(1, largura - 1), r.uniform(1.8, altura - .8); n = r.choices(("capim1", "capim2", "capim3", "samambaia", "cogumelos"), (9, 8, 3, 5, 1))[0]
        for _ in range(r.randrange(1, 5) if n.startswith("capim") else r.randrange(1, 3) if n == "samambaia" else 1):
            a, c_ = x + r.gauss(0, .7), y + r.gauss(0, .45)
            if 0.6 < a < largura - .6 and 1.6 < c_ < altura - .5 and pode(a, c_):
                o.append((n, a, c_))
    return o


def exportar(pasta):
    os.makedirs(pasta, exist_ok=True)
    for n, f in FIXAS.items():
        im = f(); (sem_soltos(im) if n in ARVORES else im).save(f"{pasta}/{n}.png")
    for n, f in VIVAS.items():
        for k, v in enumerate(VENTO):
            f(v).save(f"{pasta}/{n}_{k}.png")
        f(0).save(f"{pasta}/{n}.png")


if __name__ == "__main__":
    exportar(f"{m.SAIDA}/plantas"); s, x = Image.new("RGBA", (800, 330), (140, 187, 115, 255)), 4
    for im in [A1] + [Image.open(f"{m.SAIDA}/plantas/{n}.png") for n in ARVORES]:
        s.alpha_composite(im, (x, 172 - im.height)); x += im.width + 6
    x = 6
    for n in [k for k in FIXAS if k not in ARVORES]:
        im = Image.open(f"{m.SAIDA}/plantas/{n}.png"); s.alpha_composite(im, (x, 226 - im.height)); x += im.width + 10
    s.alpha_composite(Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((15, 8, 65, 70)), (x, 170)); x = 6
    for n in VIVAS:
        for k in (0, 2):
            im = Image.open(f"{m.SAIDA}/plantas/{n}_{k}.png"); s.alpha_composite(im, (x, (276 if k == 0 else 324) - im.height))
        x += 44
    s.resize((2400, 990), 0).convert("RGB").save(sys.argv[1])
