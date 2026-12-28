"""Colcha de memórias: um retalho de tecido por pessoa, quatro jeitos de costura e os bordados do que foi vivido."""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

c, T = m.base.c, 34
GENTE = {  # tecido: cores da roupa de cada pessoa e a estampa
    "lina": ("#d99a3e", "#c4582f", "#4f9aa8", "flores"), "dalva": ("#4e7a7e", "#d6b488", "#eee2cc", "folhas"), "morgana": ("#3a3546", "#5b7044", "#8a56b8", "luas"), "garrick": ("#96493e", "#7c5236", "#3e3642", "xadrez"), "hazel": ("#96485a", "#e0ceb2", "#5e2c40", "trama"),
    "rowan": ("#be483f", "#5c5466", "#2e2a34", "listras"), "marina": ("#84b8ac", "#eee0c0", "#4a7c78", "pontos"), "otavio": ("#5c7a80", "#e2dccc", "#705f48", "ondas"), "clara": ("#e8b85c", "#f4e8c8", "#c4582f", "flores"), "miguel": ("#70a4b0", "#9c7858", "#e8dcc0", "listras"),
    "cecilia": ("#7ca868", "#efe4c8", "#4c7048", "xadrez"), "vessa": ("#b2782e", "#686f84", "#b24e42", "listras"), "teresa": ("#70a098", "#e8dcc2", "#565c7a", "trama"), "caio": ("#e2dcc8", "#687e62", "#a46a3e", "xadrez"), "bento": ("#e8d6b0", "#6886a4", "#b88a48", "listras"), "rosa": ("#e48a6c", "#f0e4c8", "#a8543e", "pontos"),
    "tomas": ("#ce6c4c", "#6886a4", "#efe0bc", "xadrez"), "sebastiao": ("#e8e2d4", "#846c58", "#b8a07c", "trama"), "maelis": ("#ba6a70", "#f0e0be", "#70263a", "pontos"), "nyra": ("#e69a4a", "#5ab0ae", "#70483a", "luas"), "ysla": ("#8e80b0", "#e6a864", "#e8dcc6", "flores"), "thorne": ("#ba5646", "#5e2a30", "#d8a868", "xadrez"),
    "eleanor": ("#60709c", "#efe4c8", "#5c4a68", "livro"), "wren": ("#687aa4", "#f0dede", "#c4504e", "pontos"), "ambrose": ("#706870", "#7a3e42", "#cac0b4", "trama"), "edith": ("#8c8260", "#b85450", "#5a4a48", "pontos"), "orvell": ("#82965e", "#ceb278", "#4e5e3e", "folhas"), "livia": ("#a0a46c", "#e07a3e", "#efe4c8", "listras"),
    "jonas": ("#884250", "#ece2ca", "#685c58", "xadrez"), "naevra": ("#5c746c", "#cebe9e", "#8c2e3e", "luas"), "davi": ("#a87448", "#607064", "#ece0c4", "trama")}
ICONES = {
    "pao": ("...ooooo...", "..o#####o..", ".o#.#.#.#o.", "o#########o", "o#########o", ".ooooooooo."),
    "cavalo": ("......oo...", ".....o##o..", "....o###o..", "o..oo##....", "o#######...", ".#######...", ".#.....#...", "ooooooooo.."),
    "corda": (".o.......o.", "o#.......#o", ".#.......#.", ".#.......#.", "..#.....#..", "...#...#...", "....###...."),
    "flor": ("...oo.oo...", "..o##o##o..", "..o#ooo#o..", "...ooooo...", "..o#ooo#o..", "..o##o##o..", "...oo#oo...", ".....#.....", "...###....."),
    "roda": ("...#####...", "..#..#..#..", ".#...#...#.", ".#...#...#.", ".####o####.", ".#...#...#.", ".#...#...#.", "..#..#..#..", "...#####..."),
    "telhado": (".....#.....", "....###....", "...#####...", "..#######..", ".#########.", "..o.....o..", "..o..o..o..", "..ooooooo.."),
    "balanco": ("###########", "..o.....o..", "..o.....o..", "..o.....o..", "..o.....o..", "..o.....o..", ".#########.", ".#########."),
    "torta": (".....o.....", "...o.o.o...", "..#######..", ".#o#o#o#o#.", "###########", ".ooooooooo.", "..ooooooo.."),
    "neblina": ("..####.....", ".#....#....", "......#.##.", "..o..o#o..o", ".o.oo..o.o.", "...........", ".####...##.", "#....###..#"),
    "marco": ("....##.....", "...####....", "...#oo#....", "...####....", "..#####....", "..#oo##....", "..######...", ".########.."),
    "foto": ("###########", "#.........#", "#...oo....#", "#...oo..o.#", "#..oooo...#", "#..oooo...#", "#.........#", "###########"),
    "voz": (".#######...", "#.......#..", "#.o.o.o.#..", "#.......#..", ".#######...", "..##.......", "..#........"),
    "chave": ("..###......", ".#...#.....", ".#...######", ".#...#..#.#", "..###...#.#"),
    "fogo": (".....#.....", "....##.....", "....###.#..", "..#.####...", "..#######..", "..##ooo##..", "...#ooo#...", "..oooooooo."),
    "semente": ("....#......", "...#.#.##..", "...###.##..", ".....##....", ".....#.....", ".....#.....", "ooooooooooo", ".o.o.o.o.o."),
    "mao": ("...#.#.....", "..#.#.#.#..", "..#.#.#.#..", "..#######..", ".########..", "..######...", "...####....", "...oooo...."),
    "presente": ("...#..#....", "....##.....", "ooooooooooo", "o....#....o", "o....#....o", "o....#....o", "ooooooooooo")}


def retalho(nome):
    """34x34, com a borda cortada à mão e a trama do pano à vista."""
    a, b_, e, tipo = GENTE[nome]; A, B, E = c(a), c(b_), c(e); r = random.Random(nome); n = m.base.ruido(r.randrange(999), 5); im = Image.new("RGBA", (T, T), (0, 0, 0, 0)); f1, f2 = r.uniform(0, 6), r.uniform(0, 6)
    lado = [[1.2 + .9 * math.sin(k * .3 + f1 + q * 2) + .6 * math.sin(k * .83 + f2 + q) for k in range(T)] for q in range(4)]
    motivo = {(r.randrange(3, 31), r.randrange(3, 31)) for _ in range(40)}; escolhidos = []
    for p in sorted(motivo, key=lambda _: r.random()):
        if all(abs(p[0] - q[0]) + abs(p[1] - q[1]) > 9 for q in escolhidos):
            escolhidos.append(p)
    FORMA = {"flores": ("..E..", ".EBE.", "EBABE", ".EBE.", "..E.."), "folhas": ("..B.", ".BB.", "BEB.", "BB..", "E..."), "luas": (".BB.", "BB..", "BB..", ".BB."), "pontos": (".B.", "BBB", ".B."), "livro": ("BB.BB", "B.B.B", "BB.BB", ".EEE.")}
    for y in range(T):
        for x in range(T):
            if x < lado[0][y] or T - 1 - x < lado[1][y] or y < lado[2][x] or T - 1 - y < lado[3][x]:
                continue
            k = A
            if tipo == "xadrez":
                u, v = x % 10 < 4, y % 10 < 4; k = E if u and v else B if u or v else A
            elif tipo == "listras":
                k = B if (x + int(math.sin(y * .2))) % 8 < 3 else E if (x + 1) % 8 == 5 else A
            elif tipo == "trama":
                k = tuple(int(p * .68 + q * .32) for p, q in zip(A, B)) if (x // 3 + y // 3) % 2 else A if (x * 2 + y * 3) % 17 else E
            elif tipo == "ondas":
                z = (y + int(1.6 * math.sin(x * .55))) % 9; k = B if z < 2 else E if z == 5 else A
            luz = 1.06 if (x + y) % 2 == 0 and n(x, y) > .5 else .93 if n(x, y) < .32 else 1
            im.putpixel((x, y), tuple(min(255, int(v * luz)) for v in k[:3]) + (255,))
    if tipo in FORMA:
        for px, py in escolhidos:
            for j, l in enumerate(FORMA[tipo]):
                for i, k in enumerate(l):
                    p = (px + i - 2, py + j - 2)
                    if k != "." and 2 < p[0] < T - 3 and 2 < p[1] < T - 3:
                        im.putpixel(p, {"A": A, "B": B, "E": E}[k])
    q = im.copy()
    for y in range(T):                                                  # beira puída e sombra embaixo
        for x in range(T):
            if im.getpixel((x, y))[3] and any(not (0 <= x + i < T and 0 <= y + j < T) or not im.getpixel((x + i, y + j))[3] for i, j in ((1, 0), (0, 1), (-1, 0), (0, -1))):
                q.putpixel((x, y), tuple(int(v * .58) for v in im.getpixel((x, y))[:3]) + (255,))
    return q


def costura(tipo):
    """vazio: só o risco de giz. alinhavo: pontos largos e tortos. firme: costura bem feita. dourada: ponto de bordado."""
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0)); r = random.Random(tipo)
    volta = [(x, 4) for x in range(4, 30)] + [(29, y) for y in range(5, 30)] + [(x, 29) for x in range(28, 3, -1)] + [(4, y) for y in range(28, 4, -1)]
    for i, (x, y) in enumerate(volta):
        if tipo == "vazio" and i % 6 < 3:
            im.putpixel((x, y), (154, 122, 92, 255))
        elif tipo == "alinhavo" and i % 9 < 5:
            d = 1 if i % 27 < 13 else 0; im.putpixel((min(31, x + d), min(31, y + d)), c("#f6ecd2")); im.putpixel((min(31, x + d), min(32, y + d + 1)), (60, 34, 40, 150))
        elif tipo == "firme" and i % 4 < 2:
            im.putpixel((x, y), c("#f6ecd2")); im.putpixel((x, y + 1), (50, 28, 36, 170))
        elif tipo == "dourada":
            im.putpixel((x, y), c("#f4cc68") if i % 4 < 2 else c("#b8782e"))
            if i % 4 == 0:
                k = (1 if x < 17 else -1, 1 if y < 17 else -1); p = (x + (k[0] if x in (4, 29) else 0) * 2, y + (k[1] if y in (4, 29) else 0) * 2); im.putpixel(p, c("#ffe69a"))
    return im


def bordado(nome):
    """Ícone em linha, 13x13: claro onde o ponto pega luz, com sombra embaixo."""
    d = ICONES[nome]; im = Image.new("RGBA", (13, 13), (0, 0, 0, 0)); ox, oy = (13 - len(d[0])) // 2, (13 - len(d)) // 2
    for y, l in enumerate(d):
        for x, k in enumerate(l):
            if k != ".":
                im.putpixel((ox + x, oy + y), (c("#fff4d8") if (x + y) % 3 else c("#e6cfa0")) if k == "#" else (c("#f0b04c") if (x + y) % 3 else c("#c67c34")))
    s = im.copy()
    for y in range(13):
        for x in range(13):
            if im.getpixel((x, y))[3] and any(True for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + i < 13 and 0 <= y + j < 13 and not im.getpixel((x + i, y + j))[3]):
                for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if 0 <= x + i < 13 and 0 <= y + j < 13 and not im.getpixel((x + i, y + j))[3]:
                        s.putpixel((x + i, y + j), (52, 28, 38, 255))
    return s


def forro():
    """O pano de trás da colcha, 250x182, com a barra."""
    n, n2 = m.base.ruido(61, 9), m.base.ruido(62, 3); im = Image.new("RGBA", (250, 182), (0, 0, 0, 0)); A = [c(x) for x in ("#c9ad86", "#b89a74", "#a38562", "#7c5e4a")]; V = [c(x) for x in ("#9c4a48", "#7c3640", "#5a2634")]
    for y in range(182):
        for x in range(250):
            d = min(x, y, 249 - x, 181 - y) + (n2(x, y) - .5) * 1.2
            if d < 0:
                continue
            im.putpixel((x, y), c("#3a2028") if d < 1 else V[0 if (x + y) % 9 < 6 and d < 4 else 1 if d < 5 else 2] if d < 6 else A[max(0, min(3, int(.6 + (n(x, y) - .5) * 2.2 + ((x + y) % 2) * .35)))])
    return im


def exportar(proj):
    P = f"{proj}/Art/UI/Quilt"; os.makedirs(P, exist_ok=True)
    for n in GENTE:
        retalho(n).save(f"{P}/retalho_{n}.png")
    for n in ("vazio", "alinhavo", "firme", "dourada"):
        costura(n).save(f"{P}/costura_{n}.png")
    for n in ICONES:
        bordado(n).save(f"{P}/bordado_{n}.png")
    forro().save(f"{P}/forro.png")


if __name__ == "__main__":
    s = Image.new("RGBA", (450, 190), (222, 200, 160, 255)); s.alpha_composite(forro(), (4, 4)); r = random.Random(2)
    for i, n in enumerate(GENTE):
        x, y = 10 + i % 7 * 34, 9 + i // 7 * 34; e = r.choice(("vazio", "alinhavo", "firme", "dourada"))
        if e != "vazio":
            s.alpha_composite(retalho(n), (x, y))
        s.alpha_composite(costura(e), (x, y))
        if e != "vazio":
            s.alpha_composite(bordado(r.choice(list(ICONES))), (x + 10, y + 10))
    for i, n in enumerate(ICONES):
        s.alpha_composite(bordado(n), (266 + i % 8 * 20, 20 + i // 8 * 22))
    s.resize((1350, 570), 0).convert("RGB").save(sys.argv[1])
