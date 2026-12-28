"""O que dá vida ao lado de fora: passarinhos, borboletas, folhas ao vento, sombra de nuvem e raios de sol entre as copas."""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import brasas as br  # noqa: E402
import grao  # noqa: E402

c, TAU = br.c, br.TAU
K = "#1a1626"
# passarinhos de 16x14: dorso, sombra, barriga, detalhe e bico
AVES = {"pardal": ("#a97a52", "#6e4a3a", "#e6d2ae", "#4a3230", "#d8a048"), "azulao": ("#5a86b4", "#36557e", "#d8a27a", "#2a3a58", "#e0b04c"), "coleiro": ("#7d8a58", "#525e40", "#e8dca0", "#38402e", "#d8904a")}
POSES = (
    # parado
    ("................", "................", ".......kkkk.....", "......kaaaak....", ".....kaakaaBB...", ".....kaaabbk....", "....kaaabbbk....", "...kaAaabbbk....", "..kaAAAabbbk....", ".kdAAAabbbk.....", "kddkkabbbk......", ".kk..kkkk.......", "......k.k.......", "................"),
    # atento: pescoço esticado
    (".......kkkk.....", "......kaaaak....", "......kakaaBB...", "......kaabbk....", ".....kaabbbk....", "....kaaabbbk....", "....kaAabbbk....", "...kaAAabbbk....", "..kaAAAabbk.....", ".kdAAAabbbk.....", "kddkkabbbk......", ".kk..kkkk.......", "......k.k.......", "................"),
    # bicando
    ("................", "................", "................", "................", "................", ".....kkkkk......", "...kkaaaaak.....", "..kaAAaaabbkk...", ".kdAAAabbbaaak..", "kddkkabbbkaakak.", ".kk..kkkkbkaabB.", "......k.k..kkkB.", "......k.k.......", "................"),
)
VOO = (
    ("....kk..........", "...kaak.........", "...kaaak........", "....kaaak.......", "....kAaaakkkk...", ".....kAaaaakak..", "kkkk.kAAaaaaaBB.", "kddkkkaaaabbbk..", ".kddaaaabbbbk...", "..kkkkkbbbkk....", "......kkkk......", "................", "................", "................"),
    ("................", "................", "................", "..........kkk...", "...kkkkkkkaakk..", "..kaaaaaaaaakak.", "kkkAAAAAAaaaaaBB", "kddkkkaaaabbbk..", ".kddaaaabbbbk...", "..kkkkkbbbkk....", "......kkkk......", "................", "................", "................"),
    ("................", "................", "................", "..........kkkk..", ".........kaaaak.", "kkkkkkkkkaaakak.", "kddaaaaaaaaaaaBB", ".kkkaaaaaabbbk..", "...kAaaabbbbk...", "...kAAakbbkk....", "...kAAk.kk......", "...kAk..........", "....k...........", "................"),
)
ASAS = {"laranja": ("#f0a040", "#c25a2a", "#ffe0a0"), "azul": ("#7fb8e0", "#3f6fae", "#e0f4ff"), "creme": ("#f0e2b8", "#c2a070", "#fffbe8")}


def ave(nome, linhas):
    a, A, bb, d, bico = (c(x) for x in AVES[nome]); cores = {"a": a, "A": A, "b": bb, "d": d, "B": bico, "k": c(K)}; im = Image.new("RGBA", (16, 14), (0, 0, 0, 0))
    for y, l in enumerate(linhas):
        for x, z in enumerate(l):
            if z != ".":
                im.putpixel((x, y), cores[z])
    return im


def borboleta(cor, i):
    """Quatro quadros: aberta, meio, fechada, meio. 12x10."""
    a, A, l = (c(x) for x in ASAS[cor]); w = (4, 3, 1, 3)[i]; im = Image.new("RGBA", (12, 10), (0, 0, 0, 0)); px = im.load()
    for s in (-1, 1):
        for k in range(1, w + 1):
            for y in range(-3, 4):
                cima = y < 0; larg = w if cima else w - 1
                if k <= larg and abs(y + (.5 if cima else -1.2)) < (3.2 if cima else 2.1) * (1 - (k / (larg + 1.6)) ** 3):
                    x = 6 + s * k - (s < 0); px[x, 4 + y] = l if cima and k == larg - 1 and y == -2 else A if k == larg or y in (-3, 3) else a
    for y in range(2, 8):
        px[6 if w > 1 else 5, y] = c(K)
    return im


def folha_solta(k, i):
    """Folha que gira no ar, em seis quadros. 10x10."""
    import nivel
    tons = [[c(x) for x in p] for p in (("#5c7a34", "#8aa84a", "#bccf6c"), ("#a8662c", "#d8963e", "#f0c468"), ("#7a8c3a", "#a8b850", "#d6d878"))][k]; T = br.Tela(12, 12, 1); a = i / 6 * TAU; nivel.folha(T, 6 - math.cos(a) * 3, 6 + math.sin(a) * 3, math.degrees(a), 5.5 * (.55 + .45 * abs(math.cos(a * .5 + .4))), tons, 1); return T.im


def nuvem(sem, w=352, h=208):
    """Sombra de nuvem em dois degraus, com a borda bem recortada."""
    r = random.Random(sem); B = [(w / 2 + r.uniform(-.30, .30) * w, h / 2 + r.uniform(-.2, .2) * h, r.uniform(.14, .26) * w, r.uniform(.18, .28) * h) for _ in range(9)]; n1, n2 = br.m.base.ruido(sem, 14), br.m.base.ruido(sem + 1, 5); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); px = im.load()
    for y in range(h):
        for x in range(w):
            v = max(1 - ((x - a) / rx) ** 2 - ((y - b) / ry) ** 2 for a, b, rx, ry in B) + (n1(x, y) - .5) * .7 + (n2(x, y) - .5) * .28
            if v > .12:
                px[x, y] = (18, 34, 62, 44 if v > .34 else 24)
    return im


def raio_de_sol(sem, w=150, h=170):
    """Três ou quatro faixas de luz que descem de lado e somem em degraus nas duas pontas."""
    r = random.Random(sem); n = br.m.base.ruido(sem, 3); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); px = im.load(); F = [(28 + k * r.uniform(17, 24), r.uniform(4, 10), r.uniform(.6, 1), r.uniform(.72, 1)) for k in range(4)]
    for y in range(h):
        for x in range(w):
            v = 0
            for x0, meia, forca, fim in F:
                q = y / h; d = abs(x - (x0 + .44 * (h - y)) + 14)
                if d < meia and q < fim:
                    f = min(1, q * 3.4) * min(1, (fim - q) * 3.6) + (n(x // 2, y // 3) - .5) * .16; v += forca * max(0, math.ceil(f * 4) / 4) * (1 if d < meia - 2 else .55)
            if v > .12:
                px[x, y] = c("#fff0b8" if v > .7 else "#ffe39a")[:3] + (min(64, int(v * 46) // 6 * 6),)
    return im


def grao_no_ar(tons, n=3):
    """Floco de neve ou fuligem, em três tamanhos."""
    L = []
    for i in range(n):
        im = Image.new("RGBA", (6, 6), (0, 0, 0, 0)); [im.putpixel((2 + u, 2 + v), c(tons[(u + v) % len(tons)])) for u, v in (((0, 0),), ((0, 0), (1, 0), (0, 1), (1, 1)), ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)))[i]]; L.append(im)
    return L


def exportar(pasta):
    os.makedirs(pasta, exist_ok=True); o = {}
    o["neve"], o["fuligem"] = grao_no_ar(("#ffffff", "#dbe8f6")), grao_no_ar(("#3c3632", "#6a5e54"))
    for n in AVES:
        o[f"ave_{n}"] = [ave(n, l) for l in POSES]; o[f"ave_{n}_voo"] = [ave(n, VOO[i]) for i in (0, 1, 2, 1)]
    o["borboleta"] = [borboleta(k, i) for k in ASAS for i in range(4)]; o["folha"] = [folha_solta(k, i) for k in range(3) for i in range(6)]; o["nuvem"] = [nuvem(s) for s in (3, 11, 19)]; o["raio"] = [raio_de_sol(s) for s in (2, 7, 13)]
    for nome, L in o.items():
        for i, q in enumerate(L):
            q.save(f"{pasta}/{nome}_{i:02}.png")
    return o
