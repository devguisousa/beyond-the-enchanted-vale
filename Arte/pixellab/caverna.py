"""Primeira gruta: salões ligados por passagens, com pedra irregular. Também a entrada, vista de fora."""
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
LINHA, L, A, FACE, CEL = c("#0d0f1c"), 1088, 800, 46, 16
CHAO = [c(x) for x in ("#7f8a86", "#6e7a7a", "#5e6a70", "#4e5963", "#3f4856")]
ROCHA = [c(x) for x in ("#a3a79e", "#848b8a", "#666f77", "#4b5465", "#343a50", "#22263a")]
MUSGO = [c(x) for x in ("#8fae62", "#6a8f54", "#48704e")]
AGUA = [c(x) for x in ("#5fa0ac", "#3f7a90", "#2c5a76", "#21455f")]
CRISTAL = [c(x) for x in ("#eafcf6", "#a6e6dc", "#62b8c0", "#3a7f98", "#27546e")]

# salões (centro, raios) e passagens (pontos, meia largura), em pixels
SALOES = [(544, 706, 104, 46), (544, 486, 210, 116), (548, 560, 130, 80), (214, 420, 150, 104), (150, 480, 90, 70), (876, 430, 150, 112), (930, 360, 90, 80), (548, 190, 190, 82), (430, 160, 90, 56)]
PASSAGENS = [([(544, 700), (540, 600)], 32), ([(400, 470), (330, 452), (250, 440)], 30), ([(690, 480), (760, 470), (830, 440)], 30), ([(546, 400), (560, 330), (548, 230)], 30)]
POCA = (928, 404, 58, 26)


def tela(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def _dist(x, y):
    """Negativo dentro da gruta, em pixels aproximados."""
    d = 1e9
    for cx, cy, rx, ry in SALOES:
        d = min(d, (math.hypot((x - cx) / rx, (y - cy) / ry) - 1) * min(rx, ry))
    for pts, w in PASSAGENS:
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


def fundo():
    n1, n2, n3 = b.ruido(101, 26), b.ruido(102, 9), b.ruido(103, 3); im = Image.new("RGBA", (L, A), c("#0b0c18")); dentro = bytearray(L * A)
    for y in range(A):
        for x in range(L):
            if _dist(x, y) + (n1(x, y) - .5) * 26 + (n2(x, y) - .5) * 11 < 0:
                dentro[y * L + x] = 1
    em, px = pedras(5, 21, 15), im.load(); topo = {}
    for x in range(L):
        for y in range(1, A):
            if dentro[y * L + x] and not dentro[(y - 1) * L + x] and all(y + k < A and dentro[(y + k) * L + x] for k in range(20)):
                topo.setdefault(x, []).append(y)
    for x, ys in topo.items():                                         # paredão ao fundo de cada salão
        for y0 in ys:
            h = FACE + int(6 * (n2(x, y0) - .5)); alto = y0 - h
            for y in range(max(0, alto), y0):
                if dentro[y * L + x]:
                    continue
                t, junta, dx, dy = em(x, y); f = (y - alto) / h; k = 1.1 + t * 1.3 + f * .9 + (dx + dy * 1.4) / 26 + (n3(x, y) - .5) * .9
                px[x, y] = ROCHA[5] if junta < 1.5 else ROCHA[max(0, min(5, int(k)))]
            for y in range(max(0, alto - 3), alto):
                if not dentro[y * L + x]:
                    px[x, y] = ROCHA[0 if n3(x, 5) > .4 else 1] if y == alto - 1 else LINHA
            if n1(x * 1.7, y0 + 60) > .60:                             # musgo que escorre do alto
                for y in range(alto, alto + int(4 + 12 * n2(x * 2, 3))):
                    if 0 <= y < y0 and not dentro[y * L + x]:
                        px[x, y] = MUSGO[0 if y < alto + 2 else 1 if n3(x, y) > .45 else 2]
    lajes = pedras(9, 44, 30)
    for y in range(A):
        for x in range(L):
            if not dentro[y * L + x]:
                continue
            acima = next((k for k in range(1, 9) if y - k < 0 or not dentro[(y - k) * L + x]), 9); t, junta, dx, dy = lajes(x, y)
            k = 1.3 + (n1(x, y) - .5) * 2.4 + (n2(x, y) - .5) * 1.1 + (t - .5) * .7 + (1.4 if acima < 5 else .7 if acima < 9 else 0); px[x, y] = CHAO[max(0, min(4, int(k)))]
            if junta < 1.2 and n2(x + 40, y) > .5:
                px[x, y] = CHAO[4 if acima < 9 or n3(x, y) > .3 else 3]
            u = ((x - POCA[0]) / POCA[2]) ** 2 + ((y - POCA[1]) / POCA[3]) ** 2 + (n2(x, y) - .5) * .5
            if u < 1.12:
                px[x, y] = CHAO[4] if u > 1 else AGUA[3 if y < POCA[1] - POCA[3] * .5 else 2 if n2(x * .6, y * 2) < .55 else 1]
                if u < .9 and n3(x * .35, y * 2.2) > .82:
                    px[x, y] = AGUA[0]
    r = random.Random(4)
    for _ in range(420):                                               # pedrinhas e lascas
        x, y = r.randrange(8, L - 8), r.randrange(8, A - 8)
        if all(dentro[(y + j) * L + x + i] for i in (-6, 0, 6) for j in (-6, 0, 4)) and px[x, y] not in AGUA:
            w = r.randrange(2, 6)
            for i in range(w):
                px[x + i, y] = ROCHA[1 if i < w / 2 else 2]; px[x + i, y + 1] = CHAO[4]
            if w > 3:
                px[x + 1, y - 1] = ROCHA[0]; px[x + 2, y - 1] = ROCHA[1]
    for y in range(1, A - 1):                                          # beirada de baixo e dos lados
        for x in range(1, L - 1):
            if not dentro[y * L + x] and (dentro[(y - 1) * L + x] or dentro[y * L + x - 1] or dentro[y * L + x + 1]) and px[x, y] == c("#0b0c18"):
                px[x, y] = ROCHA[3]
                for k in range(1, 4):
                    if y + k < A and px[x, y + k] == c("#0b0c18"):
                        px[x, y + k] = ROCHA[4 if k < 3 else 5]
    return im, dentro


def solidos(dentro):
    """Caixas que fecham tudo o que não é chão, juntas por linha."""
    o = []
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


def cristal():
    t = tela(34, 40); r = random.Random(6)
    for x0, y0, ang, comp, w in ((12, 35, -112, 17, 3), (23, 36, -62, 15, 3), (17, 36, -88, 30, 4), (27, 37, -40, 9, 2)):
        a = math.radians(ang); dx, dy = math.cos(a), math.sin(a)
        for i in range(comp * 2):
            k = i / 2; la = w if k < comp - 6 else w * (comp - k) / 6
            for j in range(int(-la * 2), int(la * 2) + 1):
                u = j / 2; b.ponto(t, x0 + dx * k - dy * u, y0 + dy * k + dx * u, CRISTAL[(0 if u < -la * .5 else 1 if u < 0 else 2 if u < la * .55 else 3)])
    t = b.contornar(t, c("#173040")); rocha(t, 16, 37, 13, 3, 41); return b.contornar(t, LINHA)


def cogumelos_luz():
    t = tela(30, 24)
    for x, y, w, h in ((8, 13, 6, 9), (19, 8, 7.5, 14), (25, 16, 4, 6)):
        b.ret(t, x - 1, y, 3, h, c("#d8e4cc")); b.ret(t, x + 1, y, 1, h, c("#9fb4a4")); ov.elipse(t, x, y, w, w * .62, lambda i, j, e: None if j > y + 1 else (c("#e8fbd8") if i + j < x + y - 4 else c("#a4dfb0") if i + j < x + y + 2 else c("#5ca893")))
    return b.contornar(t, c("#16323a"))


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


def entrada():
    """Boca da gruta no meio das pedras, escorada com troncos velhos. 124x92."""
    t = tela(124, 92); r = random.Random(3); LUZ = [c(x) for x in ("#b4b3a4", "#918f88", "#6e6c72", "#504d5c", "#383347", "#241f33")]
    for x, y, rx, ry in ((62, 24, 34, 18), (34, 34, 24, 18), (92, 36, 24, 19), (46, 20, 18, 12), (80, 18, 17, 12), (18, 56, 18, 20), (106, 58, 17, 19), (30, 70, 17, 18), (96, 72, 17, 16), (10, 78, 11, 11), (114, 79, 10, 10), (62, 40, 28, 14)):
        p = tela(124, 92); rocha(p, x, y, rx, ry, int(x * 3 + y), LUZ); t.alpha_composite(b.contornar(p, LINHA))
    n = b.ruido(12, 5)
    for y in range(38, 92):                                            # escuro lá dentro
        for x in range(36, 90):
            u = (x - 62) / (19 + 3 * n(1, y)); v = max(0, (60 - y) / 22)
            if u * u + v * v < 1:
                t.putpixel((x, y), c("#080812") if y < 80 or abs(u) > .8 else c("#1c1b2a") if y < 87 else c("#3a3844"))
    p = tela(124, 92); ov.pau(p, 42, 90, 45, 44, 7, ov.PAU, 511, 1.4); ov.pau(p, 82, 91, 80, 45, 7, ov.PAU, 512, -1.4); ov.pau(p, 37, 45, 88, 41, 8, ov.CLARO, 513, -1.2); t.alpha_composite(b.contornar(p, LINHA))
    for x, y0 in ((52, 47), (58, 46), (70, 45), (74, 45), (49, 47)):   # raízes e hera penduradas
        for k in range(r.randrange(5, 15)):
            b.ponto(t, x + math.sin(k * .7 + x) * 1.2, y0 + k, MUSGO[1 if k % 3 else 0])
    for x in range(124):                                               # musgo no alto
        y = next((y for y in range(92) if t.getpixel((x, y))[3]), None)
        if y is not None and y < 60 and n(x * .8, 9) > .42:
            for k in range(1, int(2 + 5 * n(x * 1.6, 4))):
                b.ponto(t, x, y + k, MUSGO[0 if k < 2 else 1 if n(x, k * 3) > .4 else 2])
    return t


# (nome, x, y da base) e onde ficam os monstros
OBJETOS = [("estalagmite1", 372, 452), ("estalagmite2", 706, 430), ("estalagmite1", 640, 578), ("estalagmite2", 440, 566), ("estalagmite2", 118, 384), ("estalagmite1", 300, 366), ("estalagmite1", 800, 352), ("estalagmite2", 962, 494), ("estalagmite1", 398, 208), ("estalagmite2", 690, 176),
           ("cristal", 876, 340), ("cristal", 996, 440), ("cristal", 486, 142), ("cristal", 640, 416), ("cogumelos_luz", 110, 452), ("cogumelos_luz", 236, 344), ("cogumelos_luz", 176, 520), ("cogumelos_luz", 466, 420), ("cogumelos_luz", 470, 716), ("bau", 548, 146)]
MONSTROS = [("slime", 470, 500), ("slime", 616, 470), ("slime", 836, 470), ("slime", 900, 474), ("slime", 806, 410), ("fungo", 180, 420), ("fungo", 262, 420), ("fungo", 150, 500), ("fungo", 420, 180), ("slime", 640, 220), ("slime", 500, 240)]


def exportar(pasta, dados):
    os.makedirs(pasta, exist_ok=True); im, dentro = fundo(); im.save(f"{pasta}/gruta_fundo.png")
    for n, q in {"estalagmite1": estalagmite(3, 34), "estalagmite2": estalagmite(8, 26), "cristal": cristal(), "cogumelos_luz": cogumelos_luz(), "bau": bau(False), "bau_aberto": bau(True)}.items():
        q.save(f"{pasta}/{n}.png")
    livre = lambda x, y: dentro[int(y) * L + int(x)]
    assert all(livre(x, y) for _, x, y in OBJETOS + MONSTROS), [o for o in OBJETOS + MONSTROS if not livre(o[1], o[2])]
    caixas = solidos(dentro) + [(POCA[0] - 46, POCA[1] - 16, 92, 30)]
    json.dump({"width": L, "height": A, "solids": [dict(zip(("x", "y", "width", "height"), k)) for k in caixas], "objects": [{"name": n, "x": x, "baseY": y} for n, x, y in OBJETOS], "monsters": [{"name": n, "x": x, "baseY": y} for n, x, y in MONSTROS]}, open(dados, "w"))
    return im


if __name__ == "__main__":
    d = sys.argv[1]; im = exportar(d + "/gruta", d + "/gruta.json")
    for n, x, y in sorted(OBJETOS, key=lambda o: o[2]):
        q = Image.open(f"{d}/gruta/{n}.png"); im.alpha_composite(q, (x - q.width // 2, y - q.height + 4))
    s = Image.new("RGBA", (L + 260, A), (140, 187, 115, 255)); s.paste(im, (0, 0)); s.alpha_composite(entrada().resize((248, 184), 0), (L + 6, 20)); s.alpha_composite(bau(True).resize((102, 90), 0), (L + 20, 240)); s.convert("RGB").save(d + "/gruta.png")
