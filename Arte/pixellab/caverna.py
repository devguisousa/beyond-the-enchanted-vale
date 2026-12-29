"""Grutas e ruínas: salões de uma civilização extinta, tomados pela pedra, com estátuas sem rosto.

Cada mapa é um conjunto de salões e passagens. A luz entra em feixes, quente, e o resto fica no azul-escuro.
"""
import json
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import objetos_vila as ov  # noqa: E402

b, c = m.base, m.base.c
LINHA, VAZIO, CEL = c("#0b0c16"), c("#07070f"), 16
LAJE = [c(x) for x in ("#c2a26a", "#927a58", "#675a50", "#494350", "#32303f", "#23222f")]
TERRA = [c(x) for x in ("#6a5642", "#4d4038", "#383034", "#26222b")]
ROCHA = [c(x) for x in ("#9b8a72", "#6f655c", "#4e4a50", "#363643", "#242532", "#161722")]
CALCARIO = [c(x) for x in ("#e4c88c", "#b59768", "#806c56", "#544a4c", "#35313d", "#211f2b")]
PALHA = [c(x) for x in ("#e8c46c", "#b8924a", "#7f6440", "#4f4238")]
MUSGO = [c(x) for x in ("#77804a", "#565f42", "#3a4238")]
AGUA = [c(x) for x in ("#4a6a78", "#2f4a5e", "#1f3348", "#152438")]

TAU = 2 * math.pi
MAPAS = {
    # perto do vilarejo: aprender a lutar e colher recursos
    "gruta": {
        "tam": (1088, 800), "sem": 0, "saida": (544, 712), "face": 58,
        "saloes": [(544, 706, 104, 46), (544, 486, 210, 116), (548, 560, 130, 80), (214, 420, 150, 104), (150, 480, 90, 70), (876, 430, 150, 112), (930, 360, 90, 80), (548, 190, 190, 82), (430, 160, 90, 56)],
        "passagens": [([(544, 700), (540, 600)], 32), ([(400, 470), (330, 452), (250, 440)], 30), ([(690, 480), (760, 470), (830, 440)], 30), ([(546, 400), (560, 330), (548, 230)], 30)],
        "poca": (928, 404, 58, 26), "feixes": [(560, 500, 120), (210, 440, 90), (548, 196, 110), (880, 350, 70)],
        "parede": [("coluna1", 452, 480), ("estatua1", 500, 480), ("estatua2", 636, 480), ("coluna2", 678, 480), ("coluna1", 150, 440), ("estatua3", 206, 440), ("coluna3", 262, 440), ("coluna1", 446, 200), ("estatua4", 492, 200), ("estatua1", 606, 200), ("coluna2", 652, 200), ("coluna3", 826, 430), ("estatua2", 884, 430)],
        "objetos": [("velas", 520, 420), ("velas", 616, 424), ("velas", 188, 366), ("velas", 230, 372), ("velas", 516, 156), ("velas", 582, 158), ("velas", 866, 372), ("estalagmite1", 372, 452), ("estalagmite2", 640, 578), ("estalagmite1", 440, 566), ("estalagmite2", 962, 494), ("coluna_caida", 460, 520), ("coluna_caida", 120, 500), ("bau", 548, 150),
                    ("minerio_pedra", 790, 500), ("minerio_cobre", 980, 470), ("minerio_cobre", 836, 520), ("minerio_pedra", 96, 440), ("minerio_cobre", 300, 480), ("minerio_pedra", 690, 190), ("minerio_ferro", 400, 190), ("escada", 700, 226)],
        # x e y pedidos: cada um vai para o ponto livre mais próximo. Morcegos sobem até a parede acima
        "vida": [("cogluz0", 462, 596), ("cogluz1", 112, 474), ("cogluz2", 668, 560), ("cogluz1", 978, 372), ("cogluz0", 866, 508), ("cogluz2", 588, 246), ("cogluz0", 404, 150), ("cogluz1", 296, 352),
                 ("morcego", 474, 440), ("morcego", 604, 440), ("morcego", 236, 380), ("morcego", 910, 390), ("morcego", 420, 150), ("morcego", 160, 420), ("goteira", 610, 560), ("goteira", 130, 400), ("goteira", 902, 402), ("goteira", 480, 214), ("goteira", 790, 452)],
        "monstros": [("slime", 470, 540), ("slime", 626, 500), ("slime", 836, 470), ("slime", 900, 474), ("fungo", 180, 430), ("fungo", 262, 420), ("fungo", 150, 500), ("fungo", 420, 180), ("slime", 640, 220)],
    },
    # abaixo dela, por enquanto só para testar as criaturas grandes e a magia
    "ruina": {
        "tam": (1280, 928), "sem": 40, "saida": (640, 838), "face": 66,
        "saloes": [(640, 820, 130, 60), (640, 520, 330, 170), (240, 470, 170, 130), (1040, 470, 170, 130), (640, 200, 250, 100)],
        "passagens": [([(640, 820), (640, 640)], 40), ([(400, 500), (300, 480)], 44), ([(880, 500), (980, 480)], 44), ([(640, 400), (640, 250)], 44)],
        "poca": None, "feixes": [(640, 540, 170), (640, 220, 130), (230, 480, 100), (1050, 480, 100)],
        "parede": [("coluna1", 440, 520), ("estatua1", 490, 520), ("coluna2", 540, 520), ("coluna1", 740, 520), ("estatua3", 790, 520), ("coluna3", 840, 520), ("coluna1", 470, 200), ("estatua2", 520, 200), ("coluna2", 570, 200), ("estatua4", 640, 200), ("coluna1", 710, 200), ("estatua1", 760, 200), ("coluna3", 812, 200), ("coluna2", 160, 470), ("estatua3", 214, 470), ("coluna1", 268, 470), ("coluna1", 1010, 470), ("estatua2", 1064, 470), ("coluna3", 1118, 470)],
        "objetos": [("velas", 506, 404), ("velas", 774, 404), ("velas", 624, 152), ("velas", 660, 156), ("velas", 230, 390), ("velas", 1048, 390), ("coluna_caida", 480, 600), ("coluna_caida", 820, 470), ("estalagmite1", 380, 560), ("estalagmite2", 900, 580), ("minerio_ferro", 130, 520), ("minerio_ferro", 1160, 520), ("minerio_cobre", 1130, 560)],
        "vida": [("cogluz0", 556, 812), ("cogluz1", 724, 806), ("cogluz2", 352, 470), ("cogluz1", 930, 460), ("cogluz0", 120, 440), ("cogluz2", 1150, 440), ("cogluz1", 440, 230), ("cogluz0", 840, 230),
                 ("morcego", 566, 430), ("morcego", 584, 430), ("morcego", 714, 430), ("morcego", 240, 400), ("morcego", 1090, 400), ("morcego", 660, 160), ("goteira", 560, 560), ("goteira", 760, 620), ("goteira", 180, 520), ("goteira", 1090, 540), ("goteira", 700, 250)],
        "monstros": [("troll", 640, 230), ("enraizado", 1050, 500), ("fantasma", 230, 500), ("lobisomem", 640, 520), ("slime", 500, 640), ("fungo", 830, 620)],
    },
}


def tela(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def _dist(mp, x, y):
    """Negativo dentro da gruta, em pixels aproximados."""
    d = 1e9
    for cx, cy, rx, ry in mp["saloes"]:
        d = min(d, (math.hypot((x - cx) / rx, (y - cy) / ry) - 1) * min(rx, ry))
    for pts, w in mp["passagens"]:
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            t = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
            d = min(d, math.hypot(x - ax - (bx - ax) * t, y - ay - (by - ay) * t) - w)
    return d


def pedras(sem, lx, ly):
    """Mosaico de pedras desiguais: devolve (tom da pedra, distância até a junta) de cada ponto."""
    memo = {}

    def centro(i, j):
        if (i, j) not in memo:
            r = random.Random(i * 7919 + j * 104729 + sem); memo[i, j] = ((i + r.uniform(.1, .9)) * lx, (j + r.uniform(.1, .9)) * ly, r.random())
        return memo[i, j]

    def em(x, y):
        i, j = int(x // lx), int(y // ly); d = sorted((math.hypot(x - px, (y - py) * lx / ly), t, px, py) for px, py, t in (centro(i + a, j + e) for a in (-1, 0, 1) for e in (-1, 0, 1)))
        return d[0][1], d[1][0] - d[0][0], x - d[0][2], y - d[0][3]
    return em


def fiadas(sem):
    """Lajes assentadas em fiadas desencontradas, de larguras diferentes: (tom, junta, luz da quina)."""
    linhas = {}

    def em(x, y):
        y += 1.5 * math.sin(x / 37 + sem); j = int(y // 15); r0 = random.Random(j * 31 + sem)
        if j not in linhas:
            xs, p = [], -40 - r0.uniform(0, 30)
            while p < 1500:
                xs.append(p); p += r0.uniform(20, 46)
            linhas[j] = xs
        xs = linhas[j]; i = max(k for k, v in enumerate(xs) if v <= x); fx, fy = x - xs[i], y - j * 15; lar = xs[i + 1] - xs[i]
        return random.Random(i * 977 + j * 131 + sem).random(), min(fx, lar - fx, fy, 15 - fy), (.35 if fy < 2.4 or fx < 2 else -.35 if fy > 13 or lar - fx < 2 else 0)
    return em


def luz_em(mp, x, y):
    """Quanto o feixe ilumina o chão, de 0 a 1."""
    return max([0] + [1 - math.hypot((x - fx) / r, (y - fy) / (r * .55)) for fx, fy, r in mp["feixes"]])


def perto_da_luz(mp, x, y):
    """Distância à poça de luz mais próxima, em que 1 é a volta limpa: terra marrom ali parece sujeira na luz."""
    return min([9] + [math.hypot((x - fx - 14) / (r * .95), (y - fy + 16) / (r * .80)) for fx, fy, r in mp["feixes"]])


def fundo(mp):
    L, A = mp["tam"]; z = mp["sem"]; n1, n2, n3 = b.ruido(101 + z, 26), b.ruido(102 + z, 9), b.ruido(103 + z, 3); im = Image.new("RGBA", (L, A), VAZIO); dentro = bytearray(L * A); FACE = mp["face"]
    for y in range(A):
        for x in range(L):
            if _dist(mp, x, y) + (n1(x, y) - .5) * 24 + (n2(x, y) - .5) * 10 < 0:
                dentro[y * L + x] = 1
    em, px, topo = pedras(5 + z, 25, 17), im.load(), {}
    for x in range(L):
        for y in range(1, A):
            if dentro[y * L + x] and not dentro[(y - 1) * L + x] and all(y + k < A and dentro[(y + k) * L + x] for k in range(24)):
                topo.setdefault(x, []).append(y)
    bloco = fiadas(77 + z)
    for x, ys in topo.items():
        for y0 in ys:
            h = FACE + int(7 * (n2(x, y0) - .5)); alto = y0 - h; lz = luz_em(mp, x, y0 + 30)
            for y in range(max(0, alto), y0):
                if dentro[y * L + x]:
                    continue
                f = (y - alto) / h; lavrada = f > .30 + .34 * n1(x * 1.4 + 9, y0 * .2)                   # em cima rocha, embaixo parede lavrada
                if lavrada:
                    t, junta, q = bloco(x, y); k = 2.5 + (t - .5) * 1.1 + f * .5 - q * 1.3 + (n3(x, y) - .5) * .8 - lz * 1.7 * f; px[x, y] = CALCARIO[5] if junta < .9 else CALCARIO[max(0, min(5, int(k)))]
                else:
                    t, junta, dx, dy = em(x, y); k = 2.7 + t * 1.2 - f * .5 + (dx + dy * 1.4) / 26 + (n3(x, y) - .5) * .9 - lz * .8; px[x, y] = ROCHA[5] if junta < 1.5 else ROCHA[max(1, min(5, int(k)))]
            if alto > 0 and not dentro[(alto - 1) * L + x]:
                px[x, alto - 1] = ROCHA[3]
            if n1(x * 1.7, y0 + 60) > .56:                             # raízes e musgo seco escorrendo do alto
                for y in range(max(0, alto), alto + int(6 + 26 * n2(x * 2, 3) ** 2)):
                    if 0 <= y < y0 and not dentro[y * L + x]:
                        px[x, y] = MUSGO[1 if y < alto + 3 else 2]
    laje = fiadas(9 + z)
    for y in range(A):
        for x in range(L):
            if not dentro[y * L + x]:
                continue
            acima = next((k for k in range(1, 15) if y - k < 0 or not dentro[(y - k) * L + x]), 15); lz = luz_em(mp, x, y); sombra = 1.7 if acima < 7 else .8 if acima < 15 else 0
            t, junta, q = laje(x, y); falta = (n1(x + 70, y * 1.6) > .60 or t > .965) and perto_da_luz(mp, x, y) > 1 + (n2(x, y) - .5) * .3
            if falta:                                                  # chão de terra onde a laje se foi
                k = 1.6 + (n2(x, y) - .5) * 1.6 + (n3(x, y) - .5) * .9 + sombra * .7 - lz * 1.3; px[x, y] = TERRA[max(0, min(3, int(k)))]
            else:
                k = 3.0 + (t - .5) * 1.0 + (n1(x, y) - .5) * 1.5 + (n3(x, y) - .5) * .7 - q + sombra - lz * 2.9; racha = abs(n1(x * 1.6 + 200, y * 1.6) - .5) < .010
                px[x, y] = LAJE[5] if junta < .9 and n2(x + 9, y) > .26 or racha else LAJE[max(0, min(5, int(k)))]
            if mp["poca"]:
                a, e, rx, ry = mp["poca"]; u = ((x - a) / rx) ** 2 + ((y - e) / ry) ** 2 + (n2(x, y) - .5) * .5
                if u < 1.12:
                    px[x, y] = LAJE[5] if u > 1 else AGUA[3 if y < e - ry * .5 else 2 if n2(x * .6, y * 2) < .55 else 1]
                    if u < .9 and n3(x * .35, y * 2.2) > .84:
                        px[x, y] = AGUA[0]
    r = random.Random(4 + z)
    livre = lambda x, y, k=6: 8 < x < L - 8 and 12 < y < A - 8 and all(dentro[(y + j) * L + x + i] for i in (-k, 0, k) for j in (-k, 0, 4)) and px[x, y] not in AGUA
    for _ in range(L * A // 2600):                                     # entulho
        x, y = r.randrange(9, L - 9), r.randrange(13, A - 9)
        if livre(x, y):
            w = r.randrange(2, 7); lz = luz_em(mp, x, y); tom = CALCARIO[(0 if lz > .55 else 1 if lz > .2 else 2):]
            for i in range(w):
                px[x + i, y] = tom[0 if i < w / 2 else 1]; px[x + i, y + 1] = LAJE[5]
                if w > 3 and 0 < i < w - 1:
                    px[x + i, y - 1] = tom[0]
    for _ in range(L * A // 1500):                                     # capim seco, mais onde bate luz
        x, y = r.randrange(9, L - 9), r.randrange(13, A - 9)
        if not livre(x, y, 4) or r.random() > .16 + luz_em(mp, x, y) * 1.1 and px[x, y] not in TERRA:
            continue
        lz = luz_em(mp, x, y); d = 0 if lz > .45 else 1 if lz > .1 else 2
        for i in range(r.randrange(4, 9)):
            dx = i - 4 + r.uniform(-.5, .5); h = r.randrange(4, 11)
            for k in range(h):
                xx, yy = int(x + dx + dx * k * .07), y - k
                if 0 <= xx < L and yy > 0 and dentro[yy * L + xx]:
                    px[xx, yy] = PALHA[min(3, d + (0 if k > h * .55 else 1))]
    for y in range(1, A - 1):                                          # beirada de baixo e dos lados
        for x in range(1, L - 1):
            if not dentro[y * L + x] and (dentro[(y - 1) * L + x] or dentro[y * L + x - 1] or dentro[y * L + x + 1]) and px[x, y] == VAZIO:
                px[x, y] = ROCHA[4]
                for k in range(1, 4):
                    if y + k < A and px[x, y + k] == VAZIO:
                        px[x, y + k] = ROCHA[5]
    return im, dentro


def solidos(mp, dentro):
    """Caixas que fecham tudo o que não é chão, juntas por linha."""
    o = []; L, A = mp["tam"]
    for j in range(A // CEL):
        ini = None
        for i in range(L // CEL + 1):
            cheio = i < L // CEL and not dentro[(j * CEL + CEL // 2) * L + i * CEL + CEL // 2]
            if cheio and ini is None:
                ini = i
            if not cheio and ini is not None:
                o.append((ini * CEL, j * CEL, (i - ini) * CEL, CEL)); ini = None
    return o


def rocha(t, cx, cy, rx, ry, sem, tons=ROCHA):
    n = b.ruido(sem, 4); r = random.Random(sem); ang = r.uniform(.2, .8)
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            u, v = (x - cx) / rx, (y - cy) / ry
            if abs(u) ** 2.6 + abs(v) ** 2.6 + (n(x, y) - .5) * .30 < 1 and 0 <= x < t.width and 0 <= y < t.height:
                k = 1.9 + u * 1.1 + v * 1.5 + (n(x * 1.5, y * 1.5) - .5) * 1.3; k += .8 if abs(u * ang + v * (1 - ang) - .12) < .07 else 0; t.putpixel((x, y), tons[max(0, min(4, int(k)))])


def estalagmite(sem, h):
    t = tela(34, h + 8); r = random.Random(sem)
    for dx, k, w in ((-7, .55, 5), (7, .42, 5), (0, 1, 7.5)):
        n = b.ruido(sem + dx, 4); topo = h * (1 - k) + 3
        for y in range(int(topo), h + 5):
            f = max(0, (y - topo) / (h + 5 - topo)); la = w * f ** .72 + .6 + (n(2, y) - .5) * 1.6; cx = 17 + dx + math.sin(f * 4 + sem) * .9
            for x in range(int(cx - la), int(cx + la) + 1):
                u = (x - cx) / (la + .1); t.putpixel((max(0, min(33, x)), y), ROCHA[max(0, min(4, int(1.5 + u * 1.5 + f * .7 + (n(x, y) - .5) * 1.2)))])
    return b.contornar(t, LINHA)


# ------------------------------------------------------------------ ruína
def coluna(tipo):
    """Coluna canelada, com capitel e base. O tipo 2 está rachado e o 3, quebrado no meio. 34x104."""
    t = tela(34, 104); n, n2 = b.ruido(21 + tipo, 4), b.ruido(31 + tipo, 9); alto = 46 if tipo == 3 else 14
    for y in range(alto - 6, 92):
        for x in range(8, 26):
            if tipo == 3 and y < alto + 9 * n2(x * 2.2, 3) - 3:
                continue
            u = (x - 16.5) / 8.6; k = 1.6 + u * 1.5 + (.8 if x % 3 == 0 else 0) + (n(x, y * .6) - .5) * 1.1 + (.9 if y < alto + 5 and tipo != 3 else 0) + (.5 if y > 84 else 0)
            if abs(u) <= 1:
                t.putpixel((x, y), CALCARIO[max(0, min(5, int(k)))])
    faixas = [(90, 98, 12), (97, 102, 14)] + ([] if tipo == 3 else [(3, 8, 14), (8, 13, 11), (13, 15, 9)])
    for y0, y1, w in faixas:
        for y in range(y0, y1):
            for x in range(17 - w, 17 + w):
                if n(x * 1.3, y) > .06:
                    k = 1.3 + (x - 17) / w * 1.4 + (y - y0) / (y1 - y0) * 1.2 + (n(x, y) - .5); t.putpixel((x, y), CALCARIO[max(0, min(5, int(k)))])
    if tipo == 2:
        x = 13
        for y in range(24, 74):
            x += (n(3, y * 2) > .5) - (n(9, y * 2) > .52); b.ponto(t, max(9, min(24, x)), y, CALCARIO[5]); b.ponto(t, max(9, min(24, x)) + 1, y, CALCARIO[1])
        for y in range(52, 66):
            for x in range(20, 27):
                if (x - 27) ** 2 + (y - 59) ** 2 < 34:
                    t.putpixel((x, y), (0, 0, 0, 0))
    r = random.Random(tipo)
    for k in range(3):                                                 # trepadeira seca
        x = r.randrange(9, 25)
        for y in range(98, 98 - r.randrange(18, 54), -1):
            x += r.choice((-1, 0, 0, 1)); x = max(8, min(25, x))
            if t.getpixel((x, y))[3]:
                b.ponto(t, x, y, PALHA[1 if y % 4 else 0]); b.ponto(t, x + 1, y - 1, PALHA[2]) if y % 5 == 0 else None
    return b.contornar(t, LINHA)


def coluna_caida():
    t = tela(76, 30); n = b.ruido(44, 4)
    for x0, x1, dy in ((4, 38, 0), (43, 70, 2)):
        for y in range(7, 25):
            for x in range(x0, x1):
                if (x0 + 4 * n(y, 3) < x < x1 - 4 * n(y, 8)):
                    u = (y - 15.5) / 8.8; k = 1.5 + u * 1.6 + (.8 if y % 3 == 0 else 0) + (n(x * .6, y) - .5); t.putpixel((x, y + dy), CALCARIO[max(0, min(5, int(k)))])
    return b.contornar(t, LINHA)


def estatua(tipo):
    """Figura encapuzada, sem rosto, sobre um pedestal gasto. 46x96. 1 reza, 2 estende a mão, 3 perdeu a cabeça, 4 guarda uma espada."""
    t = tela(46, 96); n, n2 = b.ruido(50 + tipo, 4), b.ruido(60 + tipo, 2.6); cx = 22 + (tipo == 2) * 1

    def massa(f, y0, y1, extra=0.0, sem=0):
        q = tela(46, 96)
        for y in range(y0, y1):
            v = (y - y0) / (y1 - y0); a, w = f(v)
            for x in range(int(a - w), int(a + w + 1)):
                u = (x - a) / (w + .1); dobra = math.sin((x - a) * 1.15 + sem + 2.2 * n(3, y * .5) + v * 1.5) * .75 * min(1, v * 3); k = 1.5 + u * 1.35 + dobra + (n2(x, y) - .5) * .8 + extra; q.putpixel((max(0, min(45, x)), y), CALCARIO[max(0, min(5, int(k)))])
        t.alpha_composite(b.contornar(q, LINHA))
    for y0, y1, w in ((84, 94, 17), (79, 85, 14)):                       # pedestal
        q = tela(46, 96)
        for y in range(y0, y1):
            for x in range(22 - w, 23 + w):
                if n(x * 1.4, y * 1.2) > .07:
                    q.putpixel((x, y), CALCARIO[max(0, min(5, int(1.4 + (x - 22) / w * 1.3 + (y - y0) / (y1 - y0) + (n(x, y) - .5))))])
        t.alpha_composite(b.contornar(q, LINHA))
    massa(lambda v: (cx + math.sin(v * 3) * .6 - 1.5 * v * v, 9 + 5.6 * v + .8 * math.sin(v * 9)), 26, 81, 0, tipo)
    if tipo == 4:                                                      # espada de pedra, ponta para baixo
        q = tela(46, 96); b.ret(q, cx - 1, 40, 4, 40, CALCARIO[1]); b.ret(q, cx + 1, 40, 2, 40, CALCARIO[3]); b.ret(q, cx - 7, 38, 16, 3, CALCARIO[1]); b.ret(q, cx - 7, 40, 16, 1, CALCARIO[3]); b.ret(q, cx, 30, 2, 8, CALCARIO[2]); t.alpha_composite(b.contornar(q, LINHA))
    massa(lambda v: (cx, 8.6 + 5.0 * math.sin(min(1, v * 1.15) * 2.2)), 26, 50, .15, tipo + 2)   # manto dos ombros
    if tipo == 1:
        massa(lambda v: (cx, 6 - 2 * v), 42, 52, .5, 1); b.ret(t, cx - 2, 38, 4, 6, CALCARIO[0]); b.ret(t, cx + 1, 38, 1, 6, CALCARIO[2])
    elif tipo == 2:
        q = tela(46, 96)
        for i in range(17):
            y = 36 - i * .25 + (i / 16) ** 2 * 3
            for j in range(int(-4 + i * .12), int(5 + 5 * math.sin(i / 16 * 2.4))):
                b.ponto(q, cx + 6 + i, y + j, CALCARIO[max(0, min(5, int(1.4 + j * .28 + (n2(i, j) - .5))))])
        t.alpha_composite(b.contornar(q, LINHA))
        for k in range(3):
            b.ret(t, cx + 22, 33 + k * 2, 2, 1, CALCARIO[0])
    if tipo != 3:                                                      # capuz com escuro dentro
        massa(lambda v: (cx + 1.6 - v * 2.0, 4.0 + 7.4 * min(1, v * 2.2) ** .55 + 1.6 * max(0, v - .5)), 7, 35, .1, 5)
        for y in range(12, 29):
            for x in range(cx - 7, cx + 9):
                u, v = (x - cx - 1.4) / (4.1 - .10 * abs(y - 21)), (y - 21.5) / 6.4
                if u * u + v * v < 1.5 and v < .95:
                    t.putpixel((x, y), c("#08070d") if u * u + v * v < 1 else CALCARIO[4 if u > 0 else 3])
        for k in range(6):                                             # dobra do pano na testa
            b.ponto(t, cx - 2 + k, 11 - (k in (2, 3)), CALCARIO[0]); b.ponto(t, cx - 5 - (k > 3), 14 + k * 2, CALCARIO[0])
    else:
        for x in range(cx - 5, cx + 6):
            for y in range(23 + int(3 * n(x * 3, 2)), 28):
                t.putpixel((x, y), CALCARIO[0 if x < cx else 2])
    r = random.Random(tipo * 3)
    for _ in range(5):                                                 # rachaduras e lascas
        x, y = r.randrange(cx - 8, cx + 9), r.randrange(30, 76)
        for k in range(r.randrange(4, 11)):
            if 0 <= x < 46 and y + k < 96 and t.getpixel((x, y + k))[3]:
                t.putpixel((x, y + k), CALCARIO[5]); x += r.choice((-1, 0, 1))
    for x in range(8, 38):                                             # capim aos pés
        if n(x * 2, 1) > .46:
            for k in range(int(3 + 7 * n(x, 5))):
                b.ponto(t, x + k * .15, 94 - k, PALHA[2 if k < 2 else 1 if x % 2 else 0])
    return t


def velas(i=0):
    """Velas derretidas, de alturas diferentes. Quatro quadros de chama."""
    t = tela(26, 24); CERA = [c(x) for x in ("#efe0b8", "#c6ad7e", "#86714f")]
    for x, h in ((4, 6), (9, 11), (14, 8), (19, 5)):
        b.ret(t, x, 22 - h, 3, h, CERA[1]); b.ret(t, x, 22 - h, 1, h, CERA[0]); b.ret(t, x + 2, 23 - h, 1, h, CERA[2]); b.ret(t, x - 1, 21, 5, 2, CERA[1 if x % 2 else 2])
    t = b.contornar(t, LINHA)
    for x, h in ((4, 6), (9, 11), (14, 8), (19, 5)):
        d = ((i + x) % 4 in (1, 2)); y = 20 - h; b.ret(t, x + 1, y - 3 - d, 1, 4 + d, c("#ffb648")); b.ponto(t, x + 1, y - 1, c("#fff2c0")); b.ponto(t, x + (0 if (i + x) % 2 else 2), y - 1, c("#e2762c"))
    return t


def minerio(tipo):
    """Bloco com veios que se quebra com pancadas. 34x30."""
    t = tela(34, 30); V = {"pedra": None, "cobre": [c("#f0a066"), c("#c06a3c")], "ferro": [c("#dfe3e2"), c("#8f9aa4")]}[tipo]; q = {"pedra": 3, "cobre": 5, "ferro": 9}[tipo]
    for x, y, rx, ry in ((12, 17, 9, 9), (22, 19, 9, 8), (17, 23, 13, 5)):
        p = tela(34, 30); rocha(p, x, y, rx, ry, q * 7 + x); t.alpha_composite(b.contornar(p, LINHA))
    r = random.Random(q)
    for _ in range(9 if V else 0):
        x, y = r.randrange(6, 28), r.randrange(11, 25)
        if t.getpixel((x, y))[3] and sum(t.getpixel((x, y))[:3]) > 80:
            b.ret(t, x, y, 3, 2, V[1]); b.ret(t, x, y, 2, 1, V[0]); b.ponto(t, x + 1, y - 1, V[0])
    return t


def escada():
    """Degraus que descem para o escuro. 60x44."""
    t = tela(60, 44); n = b.ruido(15, 4)
    for y in range(2, 42):
        for x in range(4, 56):
            borda = min(x - 4, 55 - x, y - 2, 41 - y); d = (y - 8) // 6
            if borda < 5:
                k = 1.8 + (x - 30) / 40 + (y - 20) / 40 + (n(x, y) - .5) * 1.4; t.putpixel((x, y), CALCARIO[max(0, min(5, int(k)))])
            else:
                k = 5 - d * .75 + (0 if (y - 8) % 6 < 2 else .9) + (n(x, y) - .5) * .7; t.putpixel((x, y), CALCARIO[max(1, min(5, int(k)))] if d > 0 else VAZIO)
    return b.contornar(t, LINHA)


FEIXE_W, FEIXE_H, POCA_X, POCA_Y = 232, 216, 80, 186                 # tela do feixe e onde fica a poça de luz dentro dela
INCLINA = .42                                                       # quanto o sol entra de lado


def poca_de_luz(raio):
    rx = min(54, raio * .5); return rx, rx * .46


def clarear_chao(im, dentro, L, fx, fy, raio, sem):
    """A luz bate no chão em três degraus de borda dura, sob os personagens."""
    rx, ry = poca_de_luz(raio); px, n = im.load(), b.ruido(200 + sem, 4)
    for y in range(int(fy - ry) - 2, int(fy + ry) + 3):
        for x in range(int(fx - rx) - 2, int(fx + rx) + 3):
            if 0 <= x < im.width and 0 <= y < im.height and dentro[y * L + x]:
                d = math.hypot((x - fx) / rx, (y - fy) / ry) + (n(x // 2, y // 2) - .5) * .16
                if d < 1:
                    k = 1.08 if d > .78 else 1.20 if d > .46 else 1.32; r, g, z, a = px[x, y]; px[x, y] = (min(255, int(r * k)), min(255, int(g * (k - .03))), min(255, int(z * (k - .16))), a)


def feixe(fundo_, fx, fy, raio, sem):
    """Raios de sol paralelos, que nascem sumindo no escuro e terminam na poça. Não aparecem sobre a rocha maciça."""
    t = tela(FEIXE_W, FEIXE_H); px, r, n = t.load(), random.Random(sem), b.ruido(210 + sem, 3); rx, ry = poca_de_luz(raio); soma = {}
    raios = [(-.78, 5, .62), (-.34, 14, 1.0), (.22, 6, .75), (.60, 11, .92)]
    for u, meia, forca in raios:
        u += r.uniform(-.06, .06); meia *= rx / 54; alto = r.uniform(118, 172) * (.72 + .28 * forca); pe = POCA_Y + ry * math.sqrt(max(0, 1 - u * u)) * r.uniform(-.25, .55)
        for y in range(FEIXE_H):
            h = pe - y
            if h < 0 or h > alto:
                continue
            f = 1 - h / alto; x0 = POCA_X + u * rx + INCLINA * h
            for x in range(int(x0 - meia), int(x0 + meia) + 1):
                if not 0 <= x < FEIXE_W:
                    continue
                X, Y = int(fx) - POCA_X + x, int(fy) - POCA_Y + y
                if not (0 <= X < fundo_.width and 0 <= Y < fundo_.height) or fundo_.getpixel((X, Y))[:3] == VAZIO[:3]:
                    continue
                degrau = math.ceil((f + (n(x // 2, y // 3) - .5) * .13) * 5) / 5                      # some em cinco degraus de borda quebrada
                if degrau > 0:
                    soma[x, y] = soma.get((x, y), 0) + 74 * forca * min(1, degrau) * (1 if abs(x + .5 - x0) < meia - 2 else .55)
    for (x, y), v in soma.items():
        px[x, y] = c("#ffd9a0" if v > 46 else "#ffc27a")[:3] + (min(96, int(v / 8) * 8),)
    return t


def poeira(k, n=12):
    """Grãos de pó que descem devagar dentro da luz. Acendem e apagam em uma volta."""
    t = tela(FEIXE_W, FEIXE_H); r = random.Random(44); px = t.load()
    for _ in range(20):
        u, h, fase = r.uniform(-.85, .85), r.uniform(8, 118), r.random(); q = (fase + k / n) % 1; x, y = POCA_X + u * 46 + INCLINA * h - 5 * q + 2 * math.sin(TAU * (q + fase)), POCA_Y - h + 11 * q; brilho = math.sin(math.pi * q)
        if brilho > .22:
            px[int(x), int(y)] = c("#fff0c8" if brilho > .7 else "#ffc97a")[:3] + (230 if brilho > .7 else 150 if brilho > .45 else 90,)
    return t


def bau(aberto):
    t = tela(34, 30); FERRO = [c(x) for x in ("#b9b5a4", "#7f8088", "#4d5264")]
    if aberto:
        ov.pau(t, 3, 7, 31, 6, 9, ov.PAU, 502, .5); b.ret(t, 5, 12, 25, 4, c("#1a1420"))
        for x, y in ((8, 14), (12, 13), (15, 14), (19, 13), (23, 14), (26, 13)):
            b.ret(t, x, y, 3, 2, c("#f0c050")); b.ponto(t, x, y, c("#fff0b0"))
    else:
        ov.pau(t, 3, 11, 31, 10, 10, ov.CLARO, 503, 1.2)
    ov.pau(t, 3, 19, 31, 19, 8, ov.PAU, 504); ov.pau(t, 3, 25, 31, 25, 6, ov.PAU, 505)
    for x in (6, 26):
        b.ret(t, x, 6 if not aberto else 15, 3, 22 if not aberto else 13, FERRO[1]); b.ret(t, x, 6 if not aberto else 15, 1, 22 if not aberto else 13, FERRO[0])
    b.ret(t, 15, 15, 5, 6, FERRO[1]); b.ret(t, 15, 15, 5, 1, FERRO[0]); b.ret(t, 17, 17, 1, 2, LINHA); return b.contornar(t, LINHA)


GRUTA = (148, 108)                             # a base fica na última linha, e a boca, um pouco à esquerda do meio
PEDRA = [c(x) for x in ("#c2c0ac", "#a09d92", "#7c7a7c", "#5a5764", "#3e3a4c", "#262235")]
# centro, meia largura e meia altura de cada bloco, de trás para a frente. Tamanhos bem diferentes, nenhum par igual
BLOCOS = ((60, 24, 34, 21), (98, 30, 27, 22), (29, 43, 23, 21), (122, 52, 20, 21), (76, 17, 23, 14), (42, 24, 15, 11), (126, 78, 19, 25), (19, 72, 18, 27), (104, 52, 17, 16), (37, 60, 14, 17))
FRENTE = ((20, 95, 17, 12), (39, 93, 11, 15), (112, 93, 16, 14), (135, 98, 11, 10), (98, 100, 7, 7), (5, 101, 6, 6), (48, 102, 5, 5))
CAIDAS = ((60, 98, 13, 9), (82, 97, 12, 10), (70, 86, 14, 10), (55, 84, 9, 9), (86, 82, 9, 9), (74, 73, 11, 8), (61, 71, 8, 7), (71, 101, 7, 6))


def boca(x, y):
    """Se o ponto está na abertura: mais larga embaixo, torta, com um dente de pedra no alto."""
    if not 44 <= y < 106:
        return False
    f = min(1, (y - 44) / 34); w = 23 * f ** .5 + 1.6 * math.sin(y * .31) + .9 * math.sin(y * .83 + 2); return -w - .5 < x - 71 - (y - 74) * .05 < w * .94


def bloco_de_pedra(t, cx, cy, rx, ry, sem, tons=PEDRA, escuro=0.0):
    """Pedra lascada: contorno em lados quase retos e três ou quatro faces, cada uma com a própria luz."""
    r = random.Random(sem); n = b.ruido(sem + 40, 3.5); k = r.randrange(7, 10); cantos = [(i + r.uniform(-.28, .28)) / k * TAU for i in range(k)]; raio = [r.uniform(.86, 1.06) for _ in cantos]
    P = [(cx + math.cos(a) * rx * q, cy + math.sin(a) * ry * q) for a, q in zip(cantos, raio)]; mx, my = cx + rx * r.uniform(-.05, .3), cy - ry * r.uniform(.05, .35); p = tela(*t.size)
    def dentro(x, y):
        o = False
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                o = not o
        return o
    face = [(i, .2 * r.uniform(-1, 1)) for i in range(k)]
    for y in range(max(0, int(cy - ry * 1.1)), min(t.height, int(cy + ry * 1.1) + 1)):
        for x in range(max(0, int(cx - rx * 1.1)), min(t.width, int(cx + rx * 1.1) + 1)):
            if not dentro(x, y):
                continue
            a = math.atan2((y - my) / ry, (x - mx) / rx); qual = min(range(k), key=lambda i: abs((a - (cantos[i] + .35) + math.pi) % TAU - math.pi)); meio = cantos[qual] + .35
            luz = 1.75 + .95 * math.cos(meio - .95) + face[qual][1] + (y - cy) / ry * .35 + (n(x, y) - .5) * .9 + escuro
            if n(x * .6 + 70, y * 2.2) > .80:                            # veio deitado, gasto pela chuva
                luz += .7
            p.putpixel((x, y), tons[max(0, min(5, int(luz)))])
    t.alpha_composite(b.contornar(p, LINHA)); return t


def mato(t, sem, chance=.5):
    """Capim no pé das pedras: três ou quatro folhas por touceira."""
    r = random.Random(sem); V = [c(x) for x in ("#8cbb73", "#69a062", "#4f8a5a", "#33604a")]; x = 3
    while x < t.width - 4:
        if r.random() < chance and not 46 < x < 96:
            for _ in range(r.randrange(3, 6)):
                a, h = r.uniform(-.5, .5), r.randrange(3, 8); x0 = x + r.randrange(-3, 4)
                for i in range(h):
                    b.ponto(t, x0 + a * i, t.height - 1 - i, V[3 if i == 0 else 2 if i < h * .5 else 1 if i < h - 1 else 0])
        x += r.randrange(5, 14)


def musgo_no_alto(t, sem, teto=66):
    """Musgo nas faces que olham para o céu, escorrido em alguns pontos."""
    n = b.ruido(sem, 6); px = t.load(); alvo = []
    for x in range(1, t.width - 1):
        for y in range(1, teto):
            if px[x, y][3] and sum(px[x, y][:3]) > 330 and (not px[x, y - 1][3] or px[x, y - 1] == LINHA) and n(x, y) > .47:
                alvo.append((x, y, int(1 + 6 * (n(x * 1.7, y) - .3))))
    for x, y, h in alvo:
        for k in range(max(1, h)):
            if px[x, y + k][3] and px[x, y + k] != LINHA and sum(px[x, y + k][:3]) < 700:
                px[x, y + k] = MUSGO[0 if k == 0 else 1 if k < h * .6 else 2]


def gruta(tapada=False, porta=None):
    """Boca da gruta em um monte de pedra. tapada: as pedras caíram lá dentro. porta: desenho que fica no fundo da boca, atrás de tudo o que está na frente."""
    t = tela(*GRUTA); L, A = GRUTA
    for i, (x, y, rx, ry) in enumerate(((44, 72, 20, 26), (99, 74, 19, 25), (46, 96, 15, 14), (98, 95, 14, 14), (72, 42, 25, 15))):
        bloco_de_pedra(t, x, y, rx, ry, 171 + i * 6, escuro=1.5)       # pedra de trás, na sombra: nenhum buraco entre as da frente
    for i, (x, y, rx, ry) in enumerate(BLOCOS):
        bloco_de_pedra(t, x, y, rx, ry, 11 + i * 7, escuro=.35 if i in (4, 5) else 0)
    for x in range(L):                                                  # nenhum vão entre as pedras
        for y in range(30, A - 4):
            if not t.getpixel((x, y))[3] and 22 < x < 124:
                t.putpixel((x, y), PEDRA[5])
    n = b.ruido(12, 5); px = t.load(); fundo = [c(x) for x in ("#080812", "#11111f", "#1c1b2a", "#2b2936")]
    for y in range(A):                                                  # a abertura: a pedra em volta escurece antes de virar breu
        for x in range(L):
            if boca(x, y):
                e = min(next((k for k in range(1, 7) if not boca(x + dx * k, y + dy * k)), 7) for dx, dy in ((1, 0), (-1, 0), (0, -1)))
                px[x, y] = LINHA if e == 1 else PEDRA[5] if e == 2 or e == 3 and n(x, y) > .5 else fundo[0 if y < 88 + 4 * n(x, 3) else 1 if y < 95 + 3 * n(x, 8) else 2 if y < 102 else 3]
            elif boca(x, y + 1) or boca(x, y + 2) or boca(x - 2, y) or boca(x + 2, y):
                px[x, y] = PEDRA[1 if y < 60 and n(x, y) > .4 else 3] if px[x, y] != LINHA else px[x, y]
    if porta:
        porta(t)
    if tapada and not porta:
        for i, (x, y, rx, ry) in enumerate(CAIDAS[::-1]):
            q = bloco_de_pedra(tela(L, A), x, y, rx, ry, 131 + i * 5, escuro=.9 if y < 90 else .4)
            for X in range(L):
                for Y in range(A):
                    k = q.getpixel((X, Y))
                    if k[3] and (boca(X, Y) or Y > 96):
                        px[X, Y] = k
    if porta:                                                          # restos do desmoronamento, na frente da soleira
        for i, (x, y, rx, ry) in enumerate(((53, 97, 8, 9), (92, 99, 8, 7), (60, 103, 5, 4))):
            bloco_de_pedra(t, x, y, rx, ry, 211 + i * 5, escuro=.5)
        px = t.load()
    # escora velha: um tronco de cada lado, encravado na pedra, e a trave que cedeu
    if not tapada and not porta:
        p = tela(L, A); ov.pau(p, 53, 103, 55, 58, 5, ov.PAU, 511, 1.0); ov.pau(p, 90, 104, 87, 57, 5, ov.PAU, 512, -1.2); ov.pau(p, 49, 58, 93, 55, 6, ov.PAU, 513, 1.6); q = b.contornar(p, LINHA)
        for X in range(L):
            for Y in range(A):
                k = q.getpixel((X, Y))
                if k[3]:
                    v = tuple(int(j * (.62 if Y > 60 and p.getpixel((X, Y))[3] else .8)) for j in k[:3]) + (255,) if k != LINHA else k; px[X, Y] = v
    for i, (x, y, rx, ry) in enumerate(FRENTE):
        bloco_de_pedra(t, x, y, rx, ry, 91 + i * 9)
    musgo_no_alto(t, 31); px = t.load(); r = random.Random(4)
    for x in (52, 56, 63, 79, 84, 88):                                 # raízes e hera que descem do alto da boca
        y = next(y for y in range(40, 70) if boca(x, y)); h = r.randrange(6, 17)
        for k in range(-3, h):
            X = int(x + math.sin(k * .6 + x) * 1.3)
            b.ponto(t, X, y + k, MUSGO[0 if k % 4 == 0 else 1 if k < h * .6 else 2])
            if k % 3 == 1:
                b.ponto(t, X + (1 if k % 2 else -1), y + k, MUSGO[1])
    mato(t, 8); return t


def entrada():
    """A gruta do vilarejo, aberta e escorada."""
    return gruta()


PECAS = {"estalagmite1": lambda: estalagmite(3, 34), "estalagmite2": lambda: estalagmite(8, 26), "bau": lambda: bau(False), "bau_aberto": lambda: bau(True), "coluna1": lambda: coluna(1), "coluna2": lambda: coluna(2), "coluna3": lambda: coluna(3), "coluna_caida": coluna_caida, "escada": escada,
         **{f"estatua{k}": (lambda k=k: estatua(k)) for k in (1, 2, 3, 4)}, **{f"velas_{k}": (lambda k=k: velas(k)) for k in range(4)}, **{f"poeira_{k:02}": (lambda k=k: poeira(k)) for k in range(12)}, **{f"minerio_{k}": (lambda k=k: minerio(k)) for k in ("pedra", "cobre", "ferro")}}


def exportar(pasta, dados):
    os.makedirs(pasta, exist_ok=True); saida = []
    for n, f in PECAS.items():
        f().save(f"{pasta}/{n}.png")
    for nome, mp in MAPAS.items():
        im, dentro = fundo(mp); L, A = mp["tam"]
        for i, (x, y, raio) in enumerate(mp["feixes"]):
            feixe(im, x, y, raio, mp["sem"] * 10 + i).save(f"{pasta}/feixe_{nome}_{i}.png")
        for i, (x, y, raio) in enumerate(mp["feixes"]):
            clarear_chao(im, dentro, L, x, y, raio, i)
        im.save(f"{pasta}/{nome}_fundo.png"); livre = lambda x, y: dentro[int(y) * L + int(x)]
        objs = list(mp["objetos"])
        for n, x, y in mp["parede"]:                                   # encosta na parede do fundo
            while livre(x, y - 1):
                y -= 1
            objs.append((n, x, y + 7))
        ruins = [o for o in objs + mp["monstros"] if not livre(o[1], o[2])]; assert not ruins, (nome, ruins)
        caixas = solidos(mp, dentro) + ([(mp["poca"][0] - 46, mp["poca"][1] - 16, 92, 30)] if mp["poca"] else [])
        vida = []
        for n, x, y in mp["vida"]:
            x, y = min(((x + i, y + j) for i in range(-60, 61, 4) for j in range(-60, 61, 4) if 20 < x + i < L - 20 and 20 < y + j < A - 20 and all(livre(x + i + u, y + j + v) for u in (-14, 0, 14) for v in (-6, 0, 6)) and im.getpixel((x + i, y + j)) not in AGUA or n == "goteira" and livre(x + i, y + j)), key=lambda q: math.hypot(q[0] - x, q[1] - y))
            if n == "morcego":
                while livre(x, y - 1):
                    y -= 1
                y -= mp["face"] - 12
            vida.append((n, x, y))
        vida += [("cintila", x + 2, y - 12) for n, x, y in mp["objetos"] if n in ("minerio_cobre", "minerio_ferro")] + ([("reflexo", mp["poca"][0], mp["poca"][1])] if mp["poca"] else [])
        mascara = Image.new("RGBA", (L, A), (0, 0, 0, 0)); mascara.putdata([(255, 255, 255, 255 if v else 0) for v in dentro]); mascara.save(f"{pasta}/{nome}_mascara.png")
        lista = lambda q: [{"name": n, "x": x, "baseY": y} for n, x, y in q]
        saida.append({"name": nome, "width": L, "height": A, "exitX": mp["saida"][0], "exitY": mp["saida"][1], "solids": [dict(zip(("x", "y", "width", "height"), k)) for k in caixas], "objects": lista(objs), "monsters": lista(mp["monstros"]), "life": lista(vida), "beams": [{"name": "feixe", "x": x, "baseY": y} for x, y, _ in mp["feixes"]]})
    json.dump({"caves": saida}, open(dados, "w")); return saida


if __name__ == "__main__":
    d = sys.argv[1]
    for mp in exportar(d + "/gruta", d + "/gruta.json"):
        im = Image.open(f"{d}/gruta/{mp['name']}_fundo.png").convert("RGBA")
        for o in sorted(mp["objects"], key=lambda o: o["baseY"]):
            q = Image.open(f"{d}/gruta/{o['name'] + ('_0' if o['name'] == 'velas' else '')}.png"); im.alpha_composite(q, (o["x"] - q.width // 2, max(0, o["baseY"] - q.height + 4)))
        for i, o in enumerate(mp["beams"]):
            im.alpha_composite(Image.open(f"{d}/gruta/feixe_{mp['name']}_{i}.png"), (max(0, o["x"] - POCA_X), max(0, o["baseY"] - POCA_Y)))
        im.convert("RGB").save(f"{d}/{mp['name']}.png")
