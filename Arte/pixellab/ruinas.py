"""Construções das regiões: o que sobrou de lugares onde já morou gente, e coisas que não deviam estar ali.

Usa os mesmos recortes das casas do vilarejo (vila.py) e o traço de objetos_vila.py, e depois estraga: buraco no telhado com as
ripas à mostra, janela tampada, tábua solta, musgo e fuligem. FICHAS diz ao construtor da cena o que é sólido em cada peça.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import objetos_vila as ov  # noqa: E402
import vegetacao as veg  # noqa: E402
import vila as v  # noqa: E402
import vila_casas as vc  # noqa: E402

b, c, LINHA, tela, pt, elipse, contorno = m.base, m.base.c, v.LINHA, ov.tela, ov.pt, ov.elipse, ov.contorno
PAU, CLARO, PEDRA, CORDA, PALHA = ov.PAU, ov.CLARO, ov.PEDRA, ov.CORDA, ov.PALHA
VELHO = [c(x) for x in ("#8f8272", "#716558", "#574c46", "#40363a", "#2b2430")]      # madeira que tomou chuva
CARVAO = [c(x) for x in ("#6a5c5a", "#473d42", "#332b33", "#241d27", "#17121d")]
FERRO = [c(x) for x in ("#8b8790", "#66616e", "#494452", "#332e3c", "#211c2a")]
OSSO = [c(x) for x in ("#ece2c8", "#c9baa0", "#9c8a7a", "#6d5d5a")]
MUSGO = [c(x) for x in ("#8ba05a", "#647c48", "#465c3c", "#304234")]
PANO = [c(x) for x in ("#d2c3a0", "#ab9878", "#7f6d5c", "#584a48")]
VINHO = [c(x) for x in ("#a8504a", "#7f3638", "#5a262e", "#3b1a25")]
CERA = [c(x) for x in ("#f6ecd0", "#d8c49c", "#a98f72")]
FOGO = [c(x) for x in ("#fff3c0", "#ffc45a", "#ee7f34")]
BREU = c("#150e1a")


def pau(im, x0, y0, x1, y1, larg, tons=PAU, sem=1, curva=0.0, afina=0.0):
    tons = list(tons); ov.pau(im, x0, y0, x1, y1, larg, tons + tons[-1:] * (5 - len(tons)), int(sem), curva, afina)


# ------------------------------------------------------------------ estragar o que estava inteiro
def rasgo(im, cx, cy, rx, ry, sem, ripas=True):
    """Buraco de borda torta no telhado: escuro lá dentro, ripas quebradas e telhas soltas na beira."""
    n = b.ruido(sem, 4); P = set()
    for y in range(int(cy - ry - 5), int(cy + ry + 6)):
        for x in range(int(cx - rx - 5), int(cx + rx + 6)):
            if 0 <= x < im.width and 0 <= y < im.height and im.getpixel((x, y))[3] and ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < .72 + (n(x, y) - .5) * 1.5:
                P.add((x, y))
    for x, y in P:
        im.putpixel((x, y), BREU)
    if ripas:
        for k, x0 in enumerate(range(int(cx - rx) - 2, int(cx + rx) + 3, 11)):
            quebra = random.Random(sem + k).random(); fim = cy + ry + 4 if quebra > .4 else cy - ry * .1 + quebra * 8
            for y in range(int(cy - ry - 5), int(fim)):
                x = x0 + int((y - cy) * .10)
                for i in range(4):
                    if (x + i, y) in P:
                        im.putpixel((x + i, y), VELHO[1 if i == 0 else 2 if i < 3 else 4])
    for x, y in P:
        if any((x + i, y + j) not in P for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            im.putpixel((x, y), LINHA)
    return im


def desbotar(im, quanto=.45, escuro=.86, so_de=0):
    """Cor que o sol e a chuva levaram."""
    im = im.copy(); px = im.load()
    for y in range(so_de, im.height):
        for x in range(im.width):
            r, g, z, a = px[x, y]
            if a and r + g + z > 100:
                k = (r * 1.05 + g + z * .95) / 3; px[x, y] = tuple(int((u * (1 - quanto) + k * quanto) * escuro) for u in (r, g, z)) + (a,)
    return im


def musgo(im, sem, quanto=.42, alto=.7):
    """Musgo em manchas, mais perto do chão e nas beiras de cima."""
    n, f = b.ruido(sem, 7), b.ruido(sem + 1, 2.4); px = im.load(); orig = im.copy().load()
    for y in range(im.height):
        for x in range(im.width):
            p = orig[x, y]
            if not p[3] or sum(p[:3]) < 120:
                continue
            h = y / im.height; topo = y > 0 and not orig[x, y - 1][3] or y > 2 and not orig[x, y - 3][3]
            if n(x, y) + (h - .5) * .35 + (.2 if topo else 0) > 1.0 - quanto + (0 if h > alto else .06):
                k = f(x, y); px[x, y] = MUSGO[0 if k > .72 else 1 if k > .42 else 2 if sum(p[:3]) > 200 else 3]
    return im


def tapar(im, x, y, sem, w=34, h=26):
    """Janela tampada por dentro e por fora, às pressas."""
    r = random.Random(sem); b.ret(im, x + 2, y + 4, w - 4, h - 4, BREU); t = tela(im.width, im.height)
    pau(t, x - 3, y + 6 + r.randrange(4), x + w + 3, y + 5 + r.randrange(6), 7, VELHO, sem); pau(t, x - 4, y + 17 + r.randrange(3), x + w + 2, y + 21 - r.randrange(7), 7, VELHO, sem + 1)
    if r.random() > .3:
        pau(t, x + 3, y + h + 2, x + w - 5, y, 6, VELHO, sem + 2)
    for q in ((x, y + 9), (x + w - 2, y + 8), (x + 1, y + 20)):
        pt(t, *q, FERRO[0])
    im.alpha_composite(contorno(t)); return im


def breu_na_porta(im, cx, base, larg=26, alt=52, folha=True):
    """Porta entreaberta: não dá para ver nada lá dentro."""
    b.ret(im, cx - larg // 2, base - alt, larg, alt, LINHA); b.ret(im, cx - larg // 2 + 1, base - alt + 1, larg - 2, alt - 1, BREU)
    if folha:
        t = tela(im.width, im.height)
        for k in range(3):
            pau(t, cx + larg // 2 - 8 + k * 4, base - alt + 3 + k, cx + larg // 2 - 7 + k * 4, base - 1 + k, 5, VELHO, 31 + k)
        for y in (base - alt + 12, base - 14):
            b.ret(t, cx + larg // 2 - 9, y, 11, 2, FERRO[2])
        im.alpha_composite(contorno(t))
    return im


def entulho(im, x0, x1, base, sem, tons=PEDRA, q=9):
    r = random.Random(sem); t = tela(im.width, im.height)
    for _ in range(q):
        x, w = r.uniform(x0, x1), r.uniform(3, 7); y = base - r.uniform(0, 5); elipse(t, x, y, w, w * .62, lambda i, j, e, x=x, y=y: tons[0 if i + j * 2 < x + y * 2 - 4 else 1 if i < x + 1 else 2])
    im.alpha_composite(contorno(t)); return im


# ------------------------------------------------------------------ casas
def casa_tapada():
    im, base = vc.empena(140, 82, 84, "ardosia", "madeira", 61); im = desbotar(im); rasgo(im, 52, 48, 15, 13, 5); vc.por_porta(im, 112, base, (92, 84, 82)); tapar(im, 36, base - 64, 3); t = tela(im.width, im.height)
    pau(t, 94, base - 50, 131, base - 34, 7, VELHO, 8); pau(t, 95, base - 24, 131, base - 32, 7, VELHO, 9); im.alpha_composite(contorno(t)); tapar(im, 74, 42, 11, 18, 16); return musgo(im, 21, .40), base


def casa_queimada():
    """Só ficou de pé o que era pedra e duas paredes de carvão."""
    im = tela(176, 150); base = 140; r = random.Random(4); q = v.madeira(120, 130, 9); im.alpha_composite(v.chamine().resize((30, 45)), (122, 4)); p = desbotar(v.limpar(v.pedra(34, 96, 5)), .5, .62); b.ret(im, 119, 44, 36, 96, LINHA); im.paste(p, (120, 45)); b.ret(im, 126, 108, 22, 30, LINHA); b.ret(im, 128, 111, 18, 27, BREU)
    for x in range(12, 120):                                        # parede do fundo, comida pelo fogo
        alto = 46 + 20 * math.sin(x / 17) + 13 * math.sin(x / 6.1 + 1) + (18 if 50 < x < 74 else 0)
        for y in range(int(max(20, 96 - alto + 18)), base - 8):
            z = q.getpixel((x - 12, y - 20)); k = sum(z[:3]) / 3 / 150; im.putpixel((x, y), tuple(min(255, int(u * (.55 + k * .75))) for u in CARVAO[1][:3]) + (255,))
    for (x, y) in [(x, y) for x in range(12, 120) for y in range(18, base - 8) if im.getpixel((x, y))[3] and not im.getpixel((x, y - 1))[3]]:
        im.putpixel((x, y), LINHA); im.putpixel((x, y + 1), CARVAO[0])
    b.ret(im, 28, 92, 24, 40, BREU); t = tela(176, 150)
    for a in ((14, 138, 12, 34, 8), (66, 138, 68, 20, 8), (112, 138, 110, 52, 8), (12, 38, 70, 24, 6), (68, 26, 104, 62, 6), (20, 132, 62, 108, 6), (74, 139, 118, 122, 7)):
        pau(t, *a, CARVAO, a[0] + 3)
    im.alpha_composite(contorno(t)); entulho(im, 20, 150, base + 3, 6, CARVAO, 16)
    for _ in range(26):                                             # brasa que ainda não apagou
        x, y = r.randrange(16, 114), r.randrange(124, 142)
        if im.getpixel((x, y))[3]:
            im.putpixel((x, y), FOGO[2])
    return im, base


def casa_neve():
    im, base = vc.empena(150, 84, 84, "azul", "pedra", 87); im = desbotar(im, .35, .92); rasgo(im, 112, 52, 14, 11, 9); breu_na_porta(im, 86, base); tapar(im, 26, base - 66, 14); tapar(im, 112, base - 66, 17); return im, base


def celeiro_velho():
    im, _ = vc.celeiro(); base = im.height - 10; im = desbotar(im, .62, .82); rasgo(im, 56, 50, 19, 15, 12); rasgo(im, 150, 72, 12, 10, 13); b.ret(im, im.width // 2 - 34, base - 66, 32, 66, BREU); t = tela(im.width, im.height)
    pau(t, 66, base - 64, 52, base + 2, 9, VELHO, 41); pau(t, 74, base - 66, 62, base + 3, 9, VELHO, 42); im.alpha_composite(contorno(t)); return musgo(im, 23, .32), base


def serraria():
    """Galpão aberto, com a serra grande parada no meio de uma tora."""
    im, _ = v.predio(250, 92, 78, "ocre", "madeira", [], 214, 78, (92, 84, 78)); base = im.height - 10; im = desbotar(im, .5, .84); b.ret(im, 18, base - 80, 168, 80, LINHA); b.ret(im, 20, base - 76, 164, 76, BREU); f = v.tom(v.madeira(164, 44, 79), .34); im.paste(f, (20, base - 74))
    for x in (18, 98, 180):
        im.paste(v.viga(78), (x, base - 78))
    im.paste(v.viga(170, True), (18, base - 84)); s = tela(im.width, im.height); cx, cy = 66, base - 34
    for y in range(-31, 32):
        for x in range(-31, 32):
            d = math.hypot(x, y); a = math.atan2(y, x); dente = 27.5 + 3 * ((a * 24 / math.tau) % 1)
            if d < dente:
                k = FERRO[0 if -2.7 < a < -1.6 and d > 9 else 1 if (d // 6) % 2 else 2]
                pt(s, cx + x, cy + y, CARVAO[2] if d < 5 else c("#8a4a34") if (x * 7 + y * 5) % 23 < 3 and d > 12 else k)
    im.alpha_composite(contorno(s)); t = tela(im.width, im.height); ov.tora(t, 112, base - 18, 11, 5); pau(t, 74, base - 21, 168, base - 21, 20, PAU, 52); pau(t, 24, base - 8, 178, base - 8, 7, VELHO, 53)
    for x in (34, 92, 160):
        pau(t, x, base - 8, x, base + 2, 6, VELHO, x)
    im.alpha_composite(contorno(t)); rasgo(im, 88, 46, 22, 13, 15); rasgo(im, 206, 62, 11, 9, 16); entulho(im, 26, 60, base + 4, 8, PALHA[1:], 7); return musgo(im, 25, .36), base


def capela():
    """Capela de pedra com torre. O sino ainda está lá. A cruz caiu para um lado."""
    nave, bn = vc.empena(138, 92, 86, "ardosia", "pedra", 131); w = 214; h = 250; im = tela(w, h); base = h - 10; nave = desbotar(nave, .4, .84); T = desbotar(v.limpar(v.pedra(56, 176, 132)), .4, .84); b.ret(im, 151, 62, 58, 178, LINHA); im.paste(T, (152, 63))
    for y in range(63, 240):
        for x in list(range(152, 156)) + list(range(196, 208)):
            p = im.getpixel((x, y)); k = 1.12 if x < 156 else .74; im.putpixel((x, y), tuple(min(255, int(u * k)) for u in p[:3]) + (255,))
    te = desbotar(v.telhado(78, 78, 60, v.TELHADOS["ardosia"], 133), .4, .84)
    for y in range(54):
        mw = 3 + 34 * (y / 53)
        for x in range(78):
            d = mw - abs(x - 38.5)
            if d >= 0:
                q = te.getpixel((x, y + 5)); im.putpixel((141 + x if 141 + x < w else w - 1, 12 + y), LINHA if d < 1 or y == 53 or not q[3] else q)
    for y in range(76, 116):                                        # vão do sino
        mw = 15 if y > 90 else math.sqrt(max(0, 225 - (90 - y) ** 2))
        for x in range(180 - int(mw), 180 + int(mw)):
            im.putpixel((x, y), BREU)
    t = tela(w, h); pau(t, 165, 84, 195, 84, 5, VELHO, 61); LAT = [c(x) for x in ("#c9a45a", "#957239", "#64492d", "#402d26")]
    for y in range(20):
        mw = 4 + 6 * (y / 19) ** 1.8 + (1 if y > 16 else 0)
        for x in range(int(-mw), int(mw) + 1):
            pt(t, 180 + x, 88 + y, LAT[0 if x < -mw * .35 else 1 if x < mw * .4 else 2])
    b.ret(t, 179, 107, 3, 4, LAT[3]); im.alpha_composite(contorno(t)); im.alpha_composite(nave, (0, base - bn)); d0 = base - bn
    for y in range(-13, 14):                                        # rosácea escura, com um vidro que sobrou
        for x in range(-13, 14):
            d = math.hypot(x, y)
            if d < 13.5:
                a = math.atan2(y, x); im.putpixel((80 + x, d0 + 58 + y), LINHA if d > 12 or abs(a * 8 / math.tau % 1 - .5) > .43 and d > 3 else VINHO[1 if y < 0 else 2] if 0 < a < 1.5 else c("#33586c") if -2.4 < a < -1.7 else BREU)
    for x in (34, 126):                                             # janelas altas
        for y in range(38):
            mw = 7 if y > 7 else math.sqrt(max(0, 49 - (7 - y) ** 2))
            for i in range(int(-mw) - 1, int(mw) + 2):
                im.putpixel((x + i, base - 72 + y), LINHA if abs(i) >= mw or y in (0, 37) or i == 0 or y == 18 else BREU if (x + y) % 5 else c("#33586c"))
    b.ret(im, 62, base - 62, 36, 62, LINHA); b.ret(im, 64, base - 60, 32, 60, BREU); t = tela(w, h)
    for k in range(4):
        pau(t, 63 + k * 4, base - 58 + k, 63 + k * 4, base + 1, 4, VELHO, 71 + k)
    for y in (base - 48, base - 14):
        b.ret(t, 62, y, 16, 2, FERRO[1])
    pau(t, 82, d0 - 1, 90, d0 - 24 if d0 > 24 else 1, 5, VELHO, 75); pau(t, 78, d0 - 16, 97, d0 - 10, 4, VELHO, 76); im.alpha_composite(contorno(t)); rasgo(im, 34, d0 + 66, 11, 9, 17); entulho(im, 104, 146, base + 4, 9); return musgo(im, 27, .42), base


def cripta():
    im = tela(104, 116); base = 106; p = desbotar(v.limpar(v.pedra(84, 74, 141)), .5, .92); b.ret(im, 9, 31, 86, 76, LINHA); im.paste(p, (10, 32))
    for y in range(28):                                             # frontão
        mw = 6 + 42 * y / 27
        for x in range(int(52 - mw), int(52 + mw)):
            im.putpixel((x, 6 + y), LINHA if x in (int(52 - mw), int(52 + mw) - 1) or y in (0, 27) else PEDRA[1 if y > 22 or abs(x - 52) > mw - 5 else 2])
    elipse(im, 52, 23, 6, 6, lambda x, y, e: LINHA if e > .7 else BREU)
    for x in (16, 80):                                              # colunas
        b.ret(im, x - 1, 34, 11, 72, LINHA); [b.ret(im, x + i, 35, 1, 70, PEDRA[0 if i < 2 else 1 if i < 5 else 2 if i < 8 else 3]) for i in range(9)]
    b.ret(im, 34, 48, 36, 58, LINHA); b.ret(im, 36, 50, 32, 56, BREU); t = tela(104, 116); [b.ret(t, 53, 51 + j, 18 - j // 14, 1, PEDRA[1 if j % 13 else 3]) for j in range(54)]
    im.alpha_composite(contorno(t)); b.ret(im, 4, 104, 96, 8, LINHA); b.ret(im, 5, 105, 94, 3, PEDRA[0]); b.ret(im, 5, 108, 94, 3, PEDRA[2]); return musgo(im, 29, .44), base


def torre():
    """Torre redonda do forte. O alto desabou para um lado."""
    w, h = 128, 214; base = h - 10; im = tela(w, h); p = desbotar(v.limpar(v.pedra(w, h, 151)), .45, .9)
    for y in range(h - 10):
        for x in range(8, 120):
            u = (x - 64) / 56; alto = 30 + 34 * max(0, u + .1) + 9 * math.sin(x / 5.3) * (1 if u > 0 else .2)
            if u <= 0:
                alto = 14 if (x - 8) // 10 % 2 == 0 else 26
            if y < alto + 5 * (1 - math.sqrt(max(0, 1 - u * u))):
                continue
            k = 1.10 if -.75 < u < -.3 else .60 if u > .74 else .8 if u > .4 or u < -.9 else 1; q = p.getpixel((x, y)); im.putpixel((x, y), tuple(min(255, int(z * k)) for z in q[:3]) + (255,))
    im = contorno(im)
    for x, y in ((52, 62), (78, 104)):
        b.ret(im, x, y, 8, 24, LINHA); b.ret(im, x + 2, y + 2, 4, 20, BREU)
    breu_na_porta(im, 56, base, 30, 54); entulho(im, 84, 120, base + 4, 14, PEDRA, 14); return musgo(im, 31, .30), base


def muralha(rota=False):
    w, h = 160, 96; base = 88; im = tela(w, h); p = desbotar(v.limpar(v.pedra(w, h, 161 + rota)), .45, .9)
    for x in range(w):
        alto = 8 if x // 16 % 2 == 0 else 19
        if rota:
            alto = max(alto, 14 + 62 * math.exp(-((x - 96) / 30) ** 2) + 7 * math.sin(x / 4.1))
        for y in range(int(alto), base):
            q = p.getpixel((x, y)); k = 1.12 if y < alto + 4 else .8 if y > base - 16 else 1; im.putpixel((x, y), LINHA if y < alto + 1 or x in (0, w - 1) or y == base - 1 else tuple(min(255, int(z * k)) for z in q[:3]) + (255,))
    if rota:
        entulho(im, 66, 128, base + 2, 19, PEDRA, 20)
    return musgo(im, 33 + rota, .30), base


def portao_forte():
    w, h = 196, 142; base = 134; im = tela(w, h); p = desbotar(v.limpar(v.pedra(w, h, 171)), .45, .9)
    for x in range(w):
        lado = x < 58 or x >= 138; alto = (6 if x // 14 % 2 == 0 else 17) if lado else 34 + (0 if x // 12 % 2 == 0 else 8)
        for y in range(alto, base):
            q = p.getpixel((x, y)); k = 1.14 if y < alto + 4 else .74 if x in range(50, 58) or x in range(188, 196) else 1; im.putpixel((x, y), LINHA if y == alto or x in (0, 57, 138, w - 1) or y == base - 1 else tuple(min(255, int(z * k)) for z in q[:3]) + (255,))
    for y in range(58, base + 8):                                   # vão por onde se passa
        mw = 30 if y > 88 else math.sqrt(max(0, 900 - (88 - y) ** 2))
        for x in range(int(98 - mw), int(98 + mw)):
            im.putpixel((x, y), LINHA if abs(x - 98) > mw - 2 and y < base else (0, 0, 0, 0) if y > 112 else BREU)
    t = tela(w, h)
    for x in range(72, 126, 9):                                     # grade levantada, com uma barra faltando
        if x != 99:
            pau(t, x, 60, x, 84 + (x * 7 % 9), 3, FERRO, x)
    pau(t, 68, 70, 128, 70, 3, FERRO, 3); im.alpha_composite(contorno(t)); s = tela(w, h)
    for j in range(38):                                             # estandarte rasgado
        for i in range(18 - max(0, j - 26) * ((j * 5) % 3) // 2):
            pt(s, 20 + i + math.sin(j / 7) * 1.4, 30 + j, VINHO[0 if i < 4 else 1 if i < 12 else 2])
    im.alpha_composite(contorno(s)); return musgo(im, 35, .28), base


def boca_mina():
    """Entrada escorada por vigas, com trilho saindo. As tábuas foram arrancadas de dentro para fora."""
    w, h = 172, 132; base = 118; im = tela(w, h); n = b.ruido(181, 9); f = b.ruido(182, 3)
    for y in range(6, base):
        for x in range(4, 168):
            u = (x - 86) / 80; alto = 14 + 50 * u * u + (n(x, 7) - .5) * 26
            if y > alto:
                g = n(x * 1.3, y) + (f(x, y) - .5) * .5 - (x - 86) / 500; k = 0 if g > .74 else 1 if g > .54 else 2 if g > .34 else 3; im.putpixel((x, y), PEDRA[min(4, k + (1 if y > base - 12 else 0))])
    im = contorno(im); b.ret(im, 54, 46, 64, 72, LINHA); b.ret(im, 56, 48, 60, 70, BREU); t = tela(w, h)
    pau(t, 56, 119, 58, 42, 10, PAU, 183); pau(t, 116, 119, 113, 42, 10, PAU, 184); pau(t, 48, 42, 124, 40, 11, PAU, 185); pau(t, 62, 58, 74, 46, 5, VELHO, 186); pau(t, 110, 58, 98, 46, 5, VELHO, 187)
    pau(t, 58, 78, 84, 70, 7, VELHO, 188, 0, .3); pau(t, 114, 96, 92, 100, 7, VELHO, 189, 0, .3); im.alpha_composite(contorno(t)); q = tela(w, h)
    for y in range(110, 130, 7):
        pau(q, 72 - (y - 110) * .3, y, 100 + (y - 110) * .3, y, 4, VELHO, y)
    pau(q, 78, 104, 74, 131, 3, FERRO, 5); pau(q, 94, 104, 98, 131, 3, FERRO, 6); im.alpha_composite(contorno(q)); return musgo(im, 37, .22), base


# ------------------------------------------------------------------ cemitério
def lapide(k):
    im = tela(36, 46); base = 42; forma = (lambda y: 11 if y > 9 else math.sqrt(max(0, 121 - (11 - y) ** 2)) if y > 0 else 0, lambda y: 10, lambda y: 9 if y > 13 else 3.4 if y < 4 or y > 8 else 11)[k]; torto = (.10, -.13, .03)[k]; n = b.ruido(191 + k, 5); t = tela(36, 46)
    for y in range(34):
        mw = forma(y)
        for x in range(int(-mw), int(mw) + 1):
            if k == 1 and y < 8 + 5 * math.sin(x / 3) + x * .5:
                continue
            g = n(x + 20, y); pt(t, 18 + x + (17 - y) * torto, 8 + y, PEDRA[0 if x < -mw + 2 or y < 2 else 3 if x > mw - 2 else 1 if g > .45 else 2])
    if k != 2:
        for y, l in ((14, 10), (18, 13), (22, 8)):                   # nome raspado
            for x in range(l):
                if (x * 5 + y) % 7 > 1:
                    pt(t, 18 - l / 2 + x + (17 - y) * torto, 8 + y, PEDRA[4])
    im.alpha_composite(contorno(t)); entulho(im, 6, 30, base + 1, 195 + k, [MUSGO[1], MUSGO[2], c("#5c4436")], 6); return musgo(im, 39 + k, .34), base


def cova():
    """Aberta há pouco. A pá ficou."""
    im = tela(84, 50); T = [c(x) for x in ("#96704e", "#74533e", "#553b34", "#38272a")]; n = b.ruido(201, 4); elipse(im, 32, 31, 28, 14, lambda x, y, e: T[0 if e > .84 and y < 30 else 1 if e > .74 else 3 if e > .60 else 4 - 1] if e > .60 else BREU); t = tela(84, 50); elipse(t, 66, 30, 15, 12, lambda x, y, e: T[0 if x + y * 1.5 < 104 and n(x, y) > .4 else 1 if n(x, y) > .38 else 2]); im = contorno(im); im.alpha_composite(contorno(t)); s = tela(84, 50); pau(s, 68, 24, 77, 3, 3, CLARO, 203); pau(s, 73, 3, 80, 5, 3, CLARO, 204); b.ret(s, 64, 22, 7, 9, FERRO[1]); b.ret(s, 64, 22, 2, 9, FERRO[0]); im.alpha_composite(contorno(s)); return im, 44


def cerca_ferro():
    im = tela(112, 48); t = tela(112, 48); r = random.Random(5)
    for x in range(6, 110, 8):
        if x == 62:
            continue
        topo = 8 + (x // 8 % 2) * 3 + (9 if x == 70 else 0); pau(t, x, 45, x + r.uniform(-1.5, 1.5) + (5 if x == 70 else 0), topo, 2, FERRO, x); pt(t, x, topo - 2, FERRO[0]); pt(t, x, topo - 1, FERRO[1])
    pau(t, 4, 18, 110, 17, 2, FERRO, 3); pau(t, 4, 38, 110, 39, 2, FERRO, 4); im.alpha_composite(contorno(t)); return musgo(im, 43, .24), 45


def anjo(descoberto=False):
    """Estátua de mãos no rosto. Quando ninguém olha, ela baixa as mãos: não há rosto embaixo."""
    im = tela(64, 104); base = 98; b.ret(im, 12, 80, 40, 18, LINHA); [b.ret(im, 13, 81 + j, 38, 1, PEDRA[0 if j < 2 else 1 if j < 9 else 2]) for j in range(16)]; b.ret(im, 9, 92, 46, 7, LINHA); b.ret(im, 10, 93, 44, 5, PEDRA[2]); b.ret(im, 10, 93, 44, 1, PEDRA[0]); a = tela(64, 104); n = b.ruido(211, 5)
    for s in (-1, 1):                                               # asas
        for k in range(6):
            pau(a, 32 + s * 6, 34 + k * 3, 32 + s * (23 - k * 1.5 - (3 if s > 0 and k < 2 else 0)), 22 + k * 9, 6, PEDRA[1:] if s > 0 else PEDRA, 212 + k, 0, .4)
    im.alpha_composite(contorno(a)); t = tela(64, 104)
    for y in range(34, 82):                                         # manto
        mw = 8 + (y - 34) * .16 + (2 if y > 74 else 0)
        for x in range(int(-mw), int(mw) + 1):
            dobra = math.sin(x * 1.1 + y * .07) + n(x + 20, y) - .5; pt(t, 32 + x, y, PEDRA[0 if dobra > .75 else 1 if dobra > -.1 else 2 if x < mw - 2 else 3])
    elipse(t, 32, 25, 8, 9.5, lambda x, y, e: PEDRA[0 if x < 29 and y < 26 else 1 if x < 36 else 2]); 
    if descoberto:
        pau(t, 23, 42, 14, 60, 6, PEDRA, 218); pau(t, 41, 42, 50, 60, 6, PEDRA[1:], 219); elipse(t, 32, 26, 4.6, 6.2, lambda x, y, e: PEDRA[4] if e > .5 else BREU)
    else:
        pau(t, 22, 46, 28, 27, 6, PEDRA, 218); pau(t, 42, 46, 36, 27, 6, PEDRA[1:], 219); [b.ret(t, x, 21, 1, 7, PEDRA[3]) for x in (27, 29, 34, 36)]
    im.alpha_composite(contorno(t)); return musgo(im, 45, .36), base


# ------------------------------------------------------------------ coisas que não deviam estar ali
def forca(k):
    """A corda balança, mesmo sem vento. Oito quadros."""
    im = tela(110, 138); base = 128; t = tela(110, 138); s = math.sin(k / 8 * math.tau) * 3.4
    pau(t, 82, 112, 80, 10, 8, VELHO, 221); pau(t, 86, 14, 24, 12, 8, VELHO, 222); pau(t, 80, 38, 60, 16, 5, VELHO, 223)
    for x in range(10, 104, 11):
        pau(t, x, 110, x + 10, 110, 9, VELHO, 230 + x)
    for x in (16, 54, 94):
        pau(t, x, 114, x, 130, 6, VELHO, 240 + x)
    im.alpha_composite(contorno(t)); q = tela(110, 138)
    for j in range(34):
        f = j / 34; pt(q, 34 + s * f * f * 1.4, 16 + j, CORDA[0 if j % 4 < 2 else 2]); pt(q, 35 + s * f * f * 1.4, 16 + j, CORDA[1])
    cx, cy = 34.5 + s * 1.5, 58
    for a in range(48):
        g = a / 48 * math.tau
        for e in (0, 1):
            pt(q, cx + math.cos(g) * (6 + e), cy + math.sin(g) * (9 + e), CORDA[0 if a % 5 < 3 else 2])
    im.alpha_composite(contorno(q)); return im, base


def boneca(t, x, y, k, sem):
    """Bonequinha de pano pendurada pelo pescoço. x, y é onde a corda prende."""
    r = random.Random(sem); cor = (VINHO, PANO, [c(q) for q in ("#6b93a4", "#4b7488", "#33526a", "#22384c")], [c(q) for q in ("#d8b060", "#b08340", "#7c5a34", "#53382c")])[sem % 4]; l = 9 + sem * 5 % 13; s = math.sin(k / 8 * math.tau + sem * 1.7) * (1.4 + l * .07)
    for j in range(l):
        pt(t, x + s * (j / l) ** 1.5, y + j, CORDA[1 if j % 3 else 2])
    x += s; y += l; elipse(t, x, y + 3, 3.6, 3.6, lambda i, j, e: OSSO[0 if i < x + 1 else 1]); pt(t, x - 1.4, y + 3, LINHA); pt(t, x + 1.6, y + 3, LINHA)
    for j in range(8):
        w = 2 + j * .5; [pt(t, x + i + s * .12 * j, y + 7 + j, cor[0 if i < -w * .3 else 1 if i < w * .5 else 2]) for i in range(int(-w), int(w) + 1)]
    pt(t, x - 4, y + 9, OSSO[1]); pt(t, x + 4 + (sem % 2), y + 9 + sem % 3, OSSO[1]); pt(t, x - 1.5, y + 15, OSSO[2]); pt(t, x + 1.5, y + 16, OSSO[2])


def arvore_bonecas(k):
    """Árvore morta com bonecas penduradas. Uma delas está sem corda, sentada no galho."""
    im = tela(150, 176); base = 166; t = tela(150, 176); G = [(75, 170, 70, 92, 21, 0), (70, 100, 60, 40, 13, 3), (62, 46, 74, 8, 6, -2), (66, 80, 22, 52, 9, -4), (24, 54, 6, 28, 5, 2), (72, 96, 122, 58, 10, 5), (118, 62, 142, 34, 5, -2), (40, 60, 34, 34, 4, 0), (98, 74, 108, 36, 5, 2), (62, 44, 38, 20, 5, 1), (72, 166, 50, 172, 9, 0), (78, 166, 101, 173, 9, 0)]
    for i, (a, z, d, e, w, q) in enumerate(G):
        pau(t, a, z, d, e, w, VELHO, 250 + i, q, .5)
    elipse(t, 71, 118, 6, 10, lambda x, y, e: LINHA if e > .7 else BREU); im.alpha_composite(contorno(t)); s = tela(150, 176)
    for n, (x, y) in enumerate(((30, 60), (44, 68), (12, 40), (92, 80), (106, 70), (128, 54), (54, 34), (86, 82))):
        boneca(s, x, y, k, n + 3)
    im.alpha_composite(contorno(s)); return im, base


def porta_so(aberta=False):
    """Uma porta inteira, em pé, sem casa em volta."""
    im = tela(64, 92); base = 84; b.ret(im, 9, 6, 46, 79, LINHA); t = tela(64, 92); pau(t, 12, 85, 12, 8, 6, PAU, 261); pau(t, 51, 85, 51, 8, 6, PAU, 262); pau(t, 8, 8, 56, 8, 7, PAU, 263); b.ret(im, 15, 12, 33, 72, BREU)
    if aberta:
        for x, y in ((25, 38), (34, 38)):
            b.ret(im, x, y, 3, 2, c("#f2e6b0"))
        for k in range(3):
            pau(t, 45 + k * 4, 13 + k * 2, 45 + k * 4, 85 + k * 2, 5, [c(q) for q in ("#a85a4c", "#84403c", "#5e2c32", "#401f29", "#2a1520")], 264 + k)
    else:
        for k in range(6):
            pau(t, 18 + k * 5.4, 13, 18 + k * 5.4, 84, 6, [c(q) for q in ("#a85a4c", "#84403c", "#5e2c32", "#401f29", "#2a1520")], 264 + k)
        for y in (26, 66):
            b.ret(t, 15, y, 22, 3, FERRO[1]); b.ret(t, 15, y, 22, 1, FERRO[0])
        elipse(t, 43, 50, 2.6, 2.6, lambda x, y, e: c("#d8b060") if x + y < 93 else c("#86602f"))
    im.alpha_composite(contorno(t)); b.ret(im, 8, 83, 48, 6, LINHA); b.ret(im, 9, 84, 46, 2, PEDRA[0]); b.ret(im, 9, 86, 46, 2, PEDRA[2]); return im, base


def mesa(k, acesa=True):
    """Mesa posta para sete no meio do mato. As velas estão acesas."""
    im = tela(156, 74); base = 66; t = tela(156, 74)
    for x in (20, 48, 78, 106, 134):                                # cadeiras do fundo
        pau(t, x - 7, 32, x - 7, 8 + x % 5, 3, VELHO, 270 + x); pau(t, x + 7, 32, x + 7, 8 + x % 5, 3, VELHO, 271 + x); pau(t, x - 8, 11 + x % 5, x + 8, 11 + x % 5, 4, VELHO, 272 + x); pau(t, x - 7, 20, x + 7, 20, 3, VELHO, 273 + x)
    im.alpha_composite(contorno(t)); q = tela(156, 74); n = b.ruido(275, 6)
    for y in range(26, 58):                                         # toalha, com barra torta
        for x in range(8, 148):
            if y < 42 or y < 50 + 4 * math.sin(x / 7) + 3 * math.sin(x / 2.9):
                dobra = math.sin(x / 3.1) if y > 42 else -.2; pt(q, x, y, PANO[0 if y < 41 and n(x, y) > .3 or dobra > .55 else 1 if dobra > -.5 else 2])
    for x, y, l in ((58, 36, 6), (112, 33, 4), (62, 45, 3)):         # manchas de vinho
        elipse(q, x, y, l, l * .5, lambda i, j, e: VINHO[1])
    im.alpha_composite(contorno(q)); o = tela(156, 74)
    for x in (18, 42, 76, 102, 134):
        elipse(o, x, 32, 6, 2.6, lambda i, j, e: OSSO[2] if e > .6 else OSSO[0]); pt(o, x, 32, VINHO[2]) if x != 76 else None
    for i, x in enumerate((30, 66, 90, 120)):
        h = (9, 6, 11, 4)[i]; b.ret(o, x, 36 - h, 3, h, CERA[1]); b.ret(o, x, 36 - h, 1, h, CERA[0]); b.ret(o, x - 1, 35, 5, 2, FERRO[1])
    im.alpha_composite(contorno(o))
    for i, x in enumerate((30, 66, 90, 120) if acesa else ()):
        h = (9, 6, 11, 4)[i]; f = (k + i * 3) % 4; y = 34 - h; pt(im, x + 1, y, FOGO[1]); pt(im, x + 1, y - 1, FOGO[0]); pt(im, x + (0 if f == 1 else 1), y - 2, FOGO[0 if f % 2 else 1]); pt(im, x + (2 if f == 3 else 1), y - 3, FOGO[2]) if f != 2 else None
    p = tela(156, 74)
    for x in (32, 90, 126):                                         # cadeiras da frente; uma caiu
        if x == 126:
            pau(p, 118, 66, 140, 60, 4, VELHO, 281); pau(p, 120, 71, 142, 66, 4, VELHO, 282); pau(p, 120, 64, 121, 71, 3, VELHO, 283); continue
        pau(p, x - 7, 70, x - 7, 40, 3, VELHO, 284 + x); pau(p, x + 7, 70, x + 7, 40, 3, VELHO, 285 + x); pau(p, x - 8, 43, x + 8, 43, 4, VELHO, 286 + x); pau(p, x - 7, 58, x + 7, 58, 4, VELHO, 287 + x)
    im.alpha_composite(contorno(p)); return im, base


def plateia(completa=False):
    """Bonecos de palha sentados em um banco, em roupa de festa. O último lugar está vazio, até você ir embora e voltar."""
    im = tela(126, 78); base = 70; t = tela(126, 78); pau(t, 6, 54, 120, 54, 8, VELHO, 291); [pau(t, x, 56, x, 74, 5, VELHO, 292 + x) for x in (14, 62, 112)]; im.alpha_composite(contorno(t))
    for n, (x, cor) in enumerate(((22, VINHO), (52, [c(q) for q in ("#6b93a4", "#4b7488", "#33526a", "#22384c")]), (82, PANO)) + (((108, [c(q) for q in ("#5b98a0", "#3f7884", "#2b5768", "#1c3b4c")]),) if completa else ())):
        q = tela(126, 78); inc = (-2, 0, 3, -1)[n]
        for y in range(26, 56):
            w = 7 + (y - 26) * .12; [pt(q, x + i + inc * (55 - y) / 30, y, cor[0 if i < -w * .4 else 1 if i < w * .4 else 2]) for i in range(int(-w), int(w) + 1)]
        for s in (-1, 1):
            pau(q, x + s * 7 + inc * .8, 30, x + s * 5, 50, 4, cor, 300 + n); [pau(q, x + s * 5, 50, x + s * (6 + d), 54 + d, 1.4, PALHA, 301 + d) for d in range(3)]; pau(q, x + s * 4, 54, x + s * 5, 72, 4, PALHA[1:], 305 + n)
        cx = x + inc * 1.2; elipse(q, cx, 17, 7, 8, lambda i, j, e: PANO[0 if i < cx - 1 else 1 if i < cx + 4 else 2]); pau(q, cx - 9, 11, cx + 9, 10 + n % 2, 3, PALHA[1:], 309 + n)
        for y in range(3, 11):
            [pt(q, cx + i, y, PALHA[2 if i < 1 else 3]) for i in range(-4 + (3 if y < 5 else 0), 5 - (2 if y < 5 else 0))]
        [pt(q, cx + i, 16 + j, LINHA) for i in (-3, 3) for j in (-1, 0)]; [pt(q, cx + i, 21 + (abs(i) < 2), LINHA) for i in range(-3, 4)]
        if n == 3:                                                  # o cachecol é o seu
            E = [c(z) for z in ("#ce703f", "#b7512c", "#843f2f")]; [pt(q, cx + i, 25 + j, E[0 if j == 0 else 1]) for i in range(-6, 7) for j in range(4)]; [pt(q, cx + 3 + i, 28 + j, E[1 if i < 2 else 2]) for i in range(4) for j in range(14)]
        im.alpha_composite(contorno(q))
    return im, base


def gaiola(k):
    im = tela(72, 128); base = 120; t = tela(72, 128); s = math.sin(k / 8 * math.tau) * 2.2; pau(t, 14, 124, 16, 8, 8, VELHO, 311); pau(t, 12, 12, 54, 12, 6, VELHO, 312); pau(t, 16, 34, 34, 14, 4, VELHO, 313); im.alpha_composite(contorno(t)); q = tela(72, 128)
    for j in range(16):
        pt(q, 48 + s * j / 30, 15 + j, FERRO[0 if j % 3 else 3])
    cx = 48 + s * .7
    for i in range(-11, 12, 5):
        pau(q, cx + i * .4, 32, cx + i, 42, 2, FERRO, 314 + i); pau(q, cx + i, 42, cx + i + s * .3, 72, 2, FERRO, 330 + i)
    for y, w in ((42, 12), (57, 12), (72, 13)):
        pau(q, cx - w + s * .2, y, cx + w + s * .2, y, 2.6, FERRO, 350 + y)
    elipse(q, cx - 3, 67, 4, 3.6, lambda x, y, e: OSSO[0 if x < cx - 3 else 1]); pt(q, cx - 5, 67, LINHA); pt(q, cx - 2, 67, LINHA); pau(q, cx + 1, 70, cx + 9, 69, 2, OSSO, 361); im.alpha_composite(contorno(q)); return im, base


def poco_tapado():
    im = tela(70, 62); base = 56; p = v.limpar(v.pedra(60, 26, 321))
    for y in range(28, 56):
        for x in range(5, 65):
            u = (x - 35) / 30; fundo = 44 + 11 * math.sqrt(max(0, 1 - u * u)); topo = 30 - 6 * math.sqrt(max(0, 1 - u * u)) * -1 * 0
            if y < fundo:
                q = p.getpixel((x - 5, y - 28)) if y - 28 < 26 else PEDRA[2]; k = 1.1 if -.7 < u < -.2 else .7 if u > .6 else 1; im.putpixel((x, y), tuple(min(255, int(z * k)) for z in q[:3]) + (255,))
    im = contorno(im); t = tela(70, 62)
    for j, y in enumerate((20, 27, 34)):
        pau(t, 4 + j % 2 * 3, y, 65 - j, y + (j - 1), 8, VELHO, 322 + j)
    for i in range(12):                                             # corrente
        for q in range(2):
            pt(t, 14 + i * 3.6, 17 + i * 1.8 + q, FERRO[0 if i % 2 else 2]); pt(t, 15 + i * 3.6, 17 + i * 1.8 + q, FERRO[1])
    b.ret(t, 33, 26, 7, 8, c("#c9a45a")); b.ret(t, 33, 31, 7, 3, c("#957239")); pt(t, 36, 29, LINHA); im.alpha_composite(contorno(t)); return musgo(im, 47, .3), base


def altar(k):
    im = tela(96, 72); base = 62; elipse(im, 48, 56, 44, 13, lambda x, y, e: VINHO[2] if abs(e - .8) < .10 or abs((x - 48) * .30 - (y - 56)) < .9 and e < .8 or abs((x - 48) * .30 + (y - 56)) < .9 and e < .8 else None); t = tela(96, 72); p = desbotar(v.limpar(v.pedra(50, 18, 331)), .5, .9); b.ret(t, 23, 32, 50, 22, PEDRA[2]); t.paste(p, (23, 36)); b.ret(t, 19, 28, 58, 9, PEDRA[1]); b.ret(t, 19, 28, 58, 2, PEDRA[0]); im.alpha_composite(contorno(t)); o = tela(96, 72); elipse(o, 48, 23, 6, 6, lambda x, y, e: OSSO[0 if x < 48 else 1]); b.ret(o, 45, 27, 7, 4, OSSO[1]); pt(o, 46, 23, LINHA); pt(o, 50, 23, LINHA); pt(o, 48, 26, LINHA); V = ((26, 28, 7), (33, 28, 4), (64, 28, 8), (71, 28, 5), (10, 58, 5), (86, 57, 6), (30, 67, 4), (66, 67, 5))
    for x, y, h in V:
        b.ret(o, x, y - h, 3, h, CERA[1]); b.ret(o, x, y - h, 1, h, CERA[0]); pt(o, x + 2, y - 1, CERA[2])
    im.alpha_composite(contorno(o))
    for i, (x, y, h) in enumerate(V):
        f = (k + i * 3) % 4; y = y - h - 2; pt(im, x + 1, y, FOGO[1]); pt(im, x + 1, y - 1, FOGO[0]); pt(im, x + (0 if f == 1 else 2 if f == 3 else 1), y - 2, FOGO[2])
    return im, base


def carruagem():
    """Tombada de lado, com a porta para cima e aberta."""
    im = tela(132, 84); base = 76; t = tela(132, 84)
    def roda(cx, cy, r_, f=1.0):
        for a in range(int(r_ * 14)):
            g = a / (r_ * 14) * math.tau; [pt(t, cx + math.cos(g) * (r_ - e) * f, cy + math.sin(g) * (r_ - e), VELHO[1 if g > 3.3 and g < 5.4 else 2 + e // 2]) for e in range(4)]
        for a in range(7):
            if a != 3:
                g = a / 7 * math.tau + .3; pau(t, cx, cy, cx + math.cos(g) * (r_ - 2) * f, cy + math.sin(g) * (r_ - 2), 2.4, VELHO, 341 + a)
    AZ = [c(q) for q in ("#6e7f96", "#50607c", "#39455f", "#282f45", "#1c2032")]; roda(108, 26, 17, .8); im.alpha_composite(contorno(t)); t = tela(132, 84)
    for y in range(28, 74):
        a, z = 14 + (y - 28) * .12, 102 + (y - 28) * .05; [pt(t, x, y, AZ[0 if y < 31 else 1 if y < 54 else 2 if x < z - 4 else 3]) for x in range(int(a), int(z))]
    for x in (40, 72):
        b.ret(t, x, 30, 2, 43, AZ[3])
    b.ret(t, 20, 38, 15, 18, BREU); b.ret(t, 78, 38, 16, 18, BREU); pau(t, 14, 72, 104, 73, 4, VELHO, 345); pau(t, 13, 29, 104, 29, 4, c_ := [c(q) for q in ("#d8b060", "#a87a3c", "#7c5a34", "#53382c", "#3a2626")], 346); im.alpha_composite(contorno(t)); t = tela(132, 84); pau(t, 46, 28, 38, 6, 12, AZ, 347); b.ret(t, 40, 12, 5, 7, BREU); roda(112, 60, 16, .9); im.alpha_composite(contorno(t)); q = tela(132, 84)
    for i in range(11):
        for j in range(5 + (i * 3) % 4):
            pt(q, 52 + i, 27 + j, VINHO[0 if i < 4 else 1])
    im.alpha_composite(contorno(q)); entulho(im, 10, 60, base + 3, 348, VELHO, 7); return musgo(im, 49, .26), base


def tenda(sem=0):
    im = tela(98, 74); base = 68; t = tela(98, 74); n = b.ruido(351 + sem, 6); P = PANO if sem == 0 else [c(q) for q in ("#a8aa86", "#7f8468", "#5c6150", "#40443e")]
    for y in range(10, 68):
        f = (y - 10) / 58; mw = 3 + 41 * f ** .9
        for x in range(int(49 - mw), int(49 + mw)):
            u = (x - 49) / mw; furo = n(x, y) > .80 and f > .3
            if abs(u + .06) < .30 * f and f > .16:
                pt(t, x, y, BREU)
            elif not furo:
                pt(t, x, y, P[0 if u < -.55 else 1 if u < .2 else 2 if u < .75 else 3])
            else:
                pt(t, x, y, BREU)
    im.alpha_composite(contorno(t)); q = tela(98, 74); pau(q, 49, 14, 50, 2, 3, PAU, 353); pau(q, 6, 66, 1, 71, 3, PAU, 354); pau(q, 92, 66, 96, 71, 3, PAU, 355); im.alpha_composite(contorno(q)); return im, base


def vagonete():
    im = tela(64, 54); t = tela(64, 54); pau(t, 2, 48, 62, 48, 3, FERRO, 361)
    for y in range(14, 40):
        mw = 25 - (y - 14) * .28; [pt(t, 32 + x, y, FERRO[1 if y < 17 or x < -mw + 3 else 2 if x < mw * .5 else 3]) for x in range(int(-mw), int(mw) + 1)]
    for x, y in ((18, 13), (28, 10), (38, 12), (47, 14)):
        elipse(t, x, y, 6, 5, lambda i, j, e: PEDRA[1 if i + j < x + y else 2])
    [pt(t, x, y, c("#8a4a34")) for x, y in ((14, 24), (15, 25), (40, 30), (41, 30), (22, 35))]; im.alpha_composite(contorno(t)); q = tela(64, 54); [elipse(q, x, 43, 6, 6, lambda i, j, e, x=x: FERRO[3] if e > .55 or e < .12 else FERRO[1]) for x in (18, 46)]; im.alpha_composite(contorno(q)); return im, 48


def pegadas():
    """Marcas de pés descalços que vêm de longe e param de repente."""
    im = tela(42, 96)
    for k in range(7):
        x, y = (14 if k % 2 else 25) + int(2 * math.sin(k)), 88 - k * 12; elipse(im, x, y, 2.6, 4, lambda i, j, e: (24, 18, 32, 120)); [pt(im, x - 2 + i * 1.6, y - 6 - (i == 1), (24, 18, 32, 120)) for i in range(4)]
    return im, 2


def vulto(k):
    """Alguém parado, longe demais para ver o rosto. Dois quadros: respira."""
    im = tela(30, 66); T = [c(x) for x in ("#2a2236", "#1d1728", "#130e1b")]
    for y in range(4, 64):
        f = (y - 4) / 60; mw = 4.2 if y < 13 else 2.6 if y < 16 else 5.5 + min(1, (y - 16) / 8) * 3 - max(0, f - .6) * 7; [pt(im, 15 + x, y + (k if y < 40 else 0), T[0 if x < -mw + 1.4 else 1 if x < mw * .4 else 2]) for x in range(int(-mw), int(mw) + 1)]
    for s in (-1, 1):                                               # braços compridos demais
        pau(im, 15 + s * 8, 20 + k, 15 + s * 9, 50 + k, 3, T, 371 + s)
    return im, 62


# nome -> (desenho, quadros, colisões (x, y, larg, alt) a partir do centro da base, onde cobre o herói, luz (x, y, força, raio))
def _casa(l, prof=50):
    return [(-l // 2, 2, l, prof)]


FICHAS = {
    "casa_tapada": (casa_tapada, 0, _casa(142), 40, None), "casa_queimada": (casa_queimada, 0, _casa(146, 20), 0, (0, 14, .5, 2.2)), "casa_neve": (casa_neve, 0, _casa(152), 40, None), "celeiro_velho": (celeiro_velho, 0, _casa(178), 50, None),
    "serraria": (serraria, 0, _casa(252, 44), 40, None), "capela": (capela, 0, [(-97, 2, 196, 54)], 56, None), "cripta": (cripta, 0, _casa(90, 34), 32, None), "torre": (torre, 0, _casa(112, 44), 50, None), "muralha": (muralha, 0, _casa(158, 18), 18, None), "muralha_rota": (lambda: muralha(True), 0, _casa(158, 18), 18, None),
    "portao_forte": (portao_forte, 0, [(-98, 2, 66, 20), (32, 2, 66, 20)], 26, None), "boca_mina": (boca_mina, 0, _casa(156, 40), 0, None), "lapide1": (lambda: lapide(0), 0, [(-10, 0, 20, 7)], 0, None), "lapide2": (lambda: lapide(1), 0, [(-10, 0, 20, 7)], 0, None), "lapide3": (lambda: lapide(2), 0, [(-9, 0, 18, 7)], 0, None),
    "cova": (cova, 0, [(-34, 4, 52, 16)], 0, None), "cerca_ferro": (cerca_ferro, 0, [(-54, 0, 108, 8)], 0, None), "anjo": (anjo, 0, [(-21, 0, 42, 16)], 0, None), "forca": (forca, 8, [(-46, 0, 92, 20)], 0, None), "arvore_bonecas": (arvore_bonecas, 8, [(-15, 0, 30, 14)], 0, None),
    "porta_so": (porta_so, 0, [(-22, 0, 44, 8)], 0, None), "porta_aberta": (lambda: porta_so(True), 0, [(-22, 0, 44, 8)], 0, None), "mesa": (mesa, 4, [(-70, 4, 140, 30)], 0, (0, 40, .85, 3.0)), "plateia": (plateia, 0, [(-57, 0, 114, 16)], 0, None), "gaiola": (gaiola, 8, [(-26, 0, 12, 9)], 0, None),
    "poco_tapado": (poco_tapado, 0, [(-29, 0, 58, 24)], 0, None), "altar": (altar, 4, [(-29, 8, 58, 18)], 0, (0, 30, .9, 2.8)), "carruagem": (carruagem, 0, [(-54, 2, 112, 26)], 0, None), "tenda": (tenda, 0, [(-42, 2, 84, 22)], 0, None), "tenda2": (lambda: tenda(1), 0, [(-42, 2, 84, 22)], 0, None),
    "anjo2": (lambda: anjo(True), 0, [], 0, None), "plateia2": (lambda: plateia(True), 0, [], 0, None), "mesa_apagada": (lambda: mesa(0, False), 0, [], 0, None), "vulto": (vulto, 2, [], 0, None),
    "vagonete": (vagonete, 0, [(-26, 0, 52, 14)], 0, None), "pegadas": (pegadas, 0, [], 0, None),
}
# o que vira outra coisa quando ninguém está olhando, e o som que fica por perto
MUDA = {"porta_so": "porta_aberta", "anjo": "anjo2", "plateia": "plateia2"}
APAGA = {"mesa": "mesa_apagada"}
SOM = {"capela": "FarBell", "arvore_bonecas": "MusicBox", "forca": "FarCreak", "gaiola": "FarCreak", "altar": "Whisper", "cripta": "Breath", "porta_so": "Whisper", "torre": "FarCreak", "casa_tapada": "StepsBehind", "boca_mina": "FarCry"}
_feitos = {}


def desenhar(nome):
    """(quadros, linha da base contada de cima)."""
    if nome not in _feitos:
        f, q = FICHAS[nome][:2]; R = [f(k) for k in range(q)] if q else [f()]; _feitos[nome] = ([r[0] for r in R], R[0][1])
    return _feitos[nome]


if __name__ == "__main__":
    H = Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((14, 10, 66, 70)); x = y = 8; alt = 0; s = Image.new("RGBA", (1500, 1130), (124, 158, 104, 255))
    for n in FICHAS:
        im = desenhar(n)[0][-1 if FICHAS[n][1] else 0]
        if x + im.width > 1490:
            x, y, alt = 8, y + alt + 8, 0
        s.alpha_composite(im, (x, y)); x += im.width + 12; alt = max(alt, im.height)
    s.alpha_composite(H, (1430, 1060)); s.convert("RGB").save(sys.argv[1])
