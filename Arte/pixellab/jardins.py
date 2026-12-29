"""Os jardins de pedra, na Mata Calada (capítulo 5): três anéis, um dentro do outro, com portas que só abrem pelo lado de dentro.

Mesma gente das casas de cura: mármore, arco em folha e fio de cobre. Aqui tudo o que era planta virou pedra.
O caminho: entrada ao sul, volta inteira no anel de fora, fenda no sudoeste, volta inteira no anel do meio, sala do meio. Cada porta aberta por dentro encurta a volta.
"""
import json
import math
import os
import random
import sys
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
import casas_de_cura as cc  # noqa: E402
import caverna as cv  # noqa: E402
import montar as m  # noqa: E402
from capela import LINHA, MUSGO, VAZIO, tela  # noqa: E402
from casas_de_cura import AZUL, COBRE, LAJE, MARMORE, arco, bloco  # noqa: E402
from objetos_vila import contorno, elipse, pt  # noqa: E402
from ruinas import FERRO, pau  # noqa: E402

b, c = m.base, m.base.c
TAM = (1408, 1376); CX, CY = 704, 700
MEIO, ANEL_B, ANEL_A = 150, (232, 332), (424, 534)
PAREDE = 62
FALSO = (300, 332)                                                     # em graus, no anel do meio: o piso que cede, menos na beira de fora
FOLHA = "../../Jogo/Assets/_Project/Art/Fonts/Jersey10/Jersey10-Regular.ttf"


def polar(r, g):
    a = math.radians(g); return CX + r * math.cos(a), CY + r * math.sin(a)


def chao(x, y):
    dx, dy = x - CX, y - CY; r = math.hypot(dx, dy); g = math.degrees(math.atan2(dy, dx)) % 360
    if r < MEIO or 680 <= x < 728 and CY + 320 < y < CY + 430:          # sala do meio; vão da porta do sul
        return True
    if ANEL_B[0] < r < ANEL_B[1] and not 104 < g < 118 or ANEL_A[0] < r < ANEL_A[1] and not 101 < g < 112:
        return True
    if 636 <= x < 772 and CY + 520 < y < 1340:                         # entrada
        return True
    for g0, r0, r1, w in ((135, 320, 436, 23), (45, 138, 244, 25), (225, 524, 600, 30)):          # fenda, passagem para o meio, recanto do baú
        a = math.radians(g0); ao = dx * math.cos(a) + dy * math.sin(a); atr = abs(-dx * math.sin(a) + dy * math.cos(a))
        if r0 < ao < r1 and atr < w:
            return True
    return False


def fundo():
    L, A = TAM; n1, n2, n3 = b.ruido(1201, 30), b.ruido(1202, 9), b.ruido(1203, 3); im = Image.new("RGBA", TAM, VAZIO); px = im.load()
    dentro = bytearray(L * A)
    for y in range(A):
        for x in range(L):
            dentro[y * L + x] = chao(x, y)
    for x in range(1, L - 1):                                           # paredes: onde o piso começa, sobe a pedra
        for y0 in range(1, A):
            if not dentro[y0 * L + x] or dentro[(y0 - 1) * L + x]:
                continue
            g = math.degrees(math.atan2(y0 - CY, x - CX)) % 360; r = math.hypot(x - CX, y0 - CY); p = int(math.radians(g) * r) % 58; h = PAREDE
            for v in range(1, h + 1):
                y = y0 - v
                if y < 0 or dentro[y * L + x]:
                    break
                k = 1.7 + (h - v) / h * .9 + (n1(x * 1.3, y) - .5) * 1.5 + (n3(x, y) - .5) * .6; cor = None
                if v > h - 6:
                    k = .8 + (h - v) * .25 + (n3(x, y) - .5) * .5
                elif v in (h - 6, h - 7, 8):
                    k = 4.5
                elif v < 8:
                    k = 2.7 + (n3(x, y) - .5) * .5
                elif p in (0, 57):
                    k = 4.4
                elif p < 4 or p > 54:
                    k = 1 + (p if p < 4 else p - 53) * .5
                elif not arco(p - 28.5, v - 10, 18, h - 20):
                    k += .2
                elif not arco(p - 28.5, v - 10, 16.4, h - 21.6):
                    cor = COBRE[2 if n3(x, y) > .42 else 1] if n2(x + 50, y) > .3 else MARMORE[4]
                else:
                    k += .8
                px[x, y] = cor or MARMORE[max(0, min(5, int(k)))]
                if n1(x * 1.4 + 90, y0) > .60 and n3(x, y) > .3 and v > h - 8 - 34 * n2(x * 2.2, 5):
                    px[x, y] = MARMORE[1 if n3(x + 7, y) > .66 else 2 if n3(x, y) > .5 else 4]       # hera, também de pedra
            if y0 - h - 1 >= 0 and not dentro[(y0 - h - 1) * L + x]:
                px[x, y0 - h - 1] = LINHA
    for y in range(A):
        for x in range(L):
            if not dentro[y * L + x]:
                continue
            dx, dy = x - CX, y - CY; r = math.hypot(dx, dy); g = math.degrees(math.atan2(dy, dx)) % 360
            fila = int(r // 28); passo = max(24, 46 - fila) ; arcada = math.radians(g) * max(r, 1) + fila * 19; jr, jg = r % 28, arcada % passo; laje = int(arcada // passo) * 7 + fila * 13
            acima = next((k for k in range(1, 14) if y - k < 0 or not dentro[(y - k) * L + x]), 14); lado = min(next((k for k in range(1, 8) if not dentro[y * L + x - k]), 8), next((k for k in range(1, 8) if not dentro[y * L + x + k]), 8))
            k = 1.8 + (laje % 11 - 5) * .11 + (n1(x, y) - .5) * 1.5 + (n3(x, y) - .5) * .6 + (1.5 if acima < 6 else .7 if acima < 12 else 0) + (.7 if lado < 4 else 0); junta = jr < 1 or jg < 1; cor = LAJE[5 if n2(x, y) > .3 else 4] if junta else LAJE[max(0, min(5, int(k)))]
            for raio in (ANEL_A[0] + 55, (ANEL_B[0] + ANEL_B[1]) / 2, 96):               # o fio de cobre acompanha os anéis
                if abs(r - raio - 4 * math.sin(math.radians(g) * 14)) < 1.2 and n2(x, y) > .32:
                    cor = COBRE[1 if n3(x, y) > .55 else 2]
            if FALSO[0] < g < FALSO[1] and ANEL_B[0] < r < ANEL_B[1] - 34:               # o piso que cede: lajes soltas, com escuro nas frestas
                if jr < 2.6 or jg < 2.6 or abs(n1(x * 2.3 + 40, y * 2.3) - .5) < .016:
                    cor = VAZIO
                elif n3(x, y) > .6:
                    cor = LAJE[4]
            if n1(x + 60, y + 90) + (.12 if lado < 8 or acima < 14 or junta else 0) > .72 and n3(x, y) > .36:
                cor = MUSGO[2 if n3(x + 5, y) > .5 else 3]
            px[x, y] = cor
    for y in range(1, A - 6):                                           # a beira de baixo dos anéis: um topo claro de muro
        for x in range(1, L - 1):
            if not dentro[y * L + x] and px[x, y] == VAZIO and (dentro[(y - 1) * L + x] or dentro[y * L + x - 1] or dentro[y * L + x + 1]):
                for k in range(5):
                    if px[x, y + k] == VAZIO:
                        px[x, y + k] = MARMORE[2 if k == 0 else 3 if k < 3 else 5]
    x, y1 = CX, 1340
    for i in range(-30, 31):
        for j in range(9):
            px[x + i, y1 - 9 + j] = LINHA if abs(i) == 30 or j == 0 else MARMORE[1 if j < 4 else 2]
    return im, dentro


# ------------------------------------------------------------------ o jardim
def arvore(sem=1):
    """Árvore que virou pedra com as folhas. 92x116."""
    im = tela(92, 116); t = tela(92, 116); r = random.Random(sem * 31); M = MARMORE[1:]
    for i, a in enumerate(((46, 110, 45, 62, 12), (45, 74, 26, 46, 7), (46, 70, 68, 42, 7), (45, 64, 46, 30, 7), (42, 110, 28, 113, 7), (50, 110, 66, 112, 7))):
        pau(t, *a, M, 1210 + i + sem, 2, .4)
    im.alpha_composite(contorno(t)); n = b.ruido(1220 + sem, 4)
    for x, y, q in sorted(((24, 42, 17), (68, 40, 17), (46, 24, 20), (36, 52, 13), (58, 54, 13), (46, 42, 16)), key=lambda q: q[1]):
        t = tela(92, 116); elipse(t, x, y, q, q * .78, lambda i, j, e, x=x, y=y, q=q: MARMORE[max(0, min(5, int(1.6 + (i - x) / q * .9 + (j - y) / q * 1.3 + (n(i * 1.4, j * 1.4) - .5) * 2.6)))] if e < .86 + n(i, j) * .3 else None); im.alpha_composite(contorno(t))
    for _ in range(4):                                                  # folhas caídas, inteiras
        x, y = r.randrange(16, 78), r.randrange(104, 114); b.ret(im, x, y, 3, 1, MARMORE[1]); pt(im, x + 1, y - 1, MARMORE[0])
    return im


def flores(sem=1):
    """Canteiro com flores de pedra, abertas para sempre. 72x40."""
    im = tela(72, 40); r = random.Random(sem * 7)
    for i in range(9):
        x, h = 8 + i * 7 + r.randrange(-1, 2), r.randrange(12, 22); t = tela(72, 40); b.ret(t, x, 30 - h, 1, h, MARMORE[3]); pt(t, x - 1, 30 - h // 2, MARMORE[2]); pt(t, x + 1, 30 - h // 3, MARMORE[3])
        for a in range(6):
            pt(t, x + 2.2 * math.cos(a), 29 - h + 2.2 * math.sin(a), MARMORE[0 if a % 2 else 1])
        pt(t, x, 29 - h, COBRE[0]); im.alpha_composite(contorno(t))
    t = tela(72, 40); bloco(t, 3, 27, 69, 37, 1230 + sem); b.ret(t, 3, 27, 66, 2, MARMORE[0]); im.alpha_composite(contorno(t)); return im


def jardineiro():
    """Estátua de alguém ajoelhado, regando. O regador também é de pedra. 60x74."""
    im = tela(60, 74); t = tela(60, 74); n = b.ruido(1241, 4); tom = lambda i, j, x, q: MARMORE[max(0, min(5, int(1.7 + (i - x) / q + (n(i, j) - .5) * 1.6)))]
    for y in range(26, 62):                                             # manto
        mw = 8 + (y - 26) * .32
        for x in range(int(28 - mw), int(28 + mw) + 1):
            pt(t, x, y, MARMORE[4] if (x - 28 + (y - 26) // 6) % 7 == 0 and y > 36 else tom(x, y, 28, mw))
    elipse(t, 29, 19, 7, 8, lambda i, j, e: tom(i, j, 29, 7)); pau(t, 32, 32, 46, 42, 6, MARMORE[1:], 1242); im.alpha_composite(contorno(t)); t = tela(60, 74)
    bloco(t, 42, 40, 53, 50, 1243); pau(t, 52, 44, 58, 38, 3, MARMORE[1:], 1244); im.alpha_composite(contorno(t)); t = tela(60, 74); bloco(t, 6, 60, 54, 71, 1245); b.ret(t, 6, 60, 48, 2, MARMORE[0]); im.alpha_composite(contorno(t)); return im


def sino(aceso=False):
    """Sino élfico: cristal em uma armação de cobre, curva como dois caules. 48x82."""
    im = tela(48, 82); t = tela(48, 82)
    for s in (-1, 1):
        for i in range(64):
            f = i / 63; x = 24 + s * (17 - 17 * max(0, f - .62) ** 1.6 * 4.6); b.ret(t, int(x) - 1, int(74 - f * 64), 3, 2, COBRE[0 if s < 0 and i % 7 else 1 if i % 9 else 2])
    bloco(t, 4, 72, 14, 79, 1251); bloco(t, 34, 72, 44, 79, 1252); im.alpha_composite(contorno(t)); t = tela(48, 82); K = AZUL if aceso else [MARMORE[1], MARMORE[2], MARMORE[3], MARMORE[4], MARMORE[5]]
    for y in range(20, 50):
        f = (y - 20) / 30; mw = 3 + 5 * min(1, f * 2.2) + 5 * max(0, f - .62) ** 1.4 * 3
        for x in range(int(24 - mw), int(24 + mw) + 1):
            u = (x - 24) / mw; pt(t, x, y, K[0 if u < -.45 and f < .8 else 1 if u < .1 else 2 if u < .6 else 3])
    b.ret(t, 22, 50, 4, 4, K[3]); b.ret(t, 23, 13, 2, 8, COBRE[1]); im.alpha_composite(contorno(t))
    for x, y in ((18, 40), (30, 34), (27, 44)):
        pt(im, x, y, K[0])
    return im


def porta_fecho():
    """A porta seguinte: mármore, e um fecho de ferro do lado de cá, de quem está do lado de fora dela. 68x92."""
    q = cc.porta(False); im = tela(68, 92); im.alpha_composite(q, ((68 - q.width) // 2, 92 - q.height)); t = tela(68, 92); b.ret(t, 12, 50, 44, 8, FERRO[1]); b.ret(t, 12, 50, 44, 2, FERRO[0]); im.alpha_composite(contorno(t)); t = tela(68, 92)
    b.ret(t, 27, 44, 14, 20, FERRO[2]); b.ret(t, 27, 44, 14, 2, FERRO[0]); b.ret(t, 33, 51, 3, 6, LINHA); [pt(t, x, y, FERRO[0]) for x, y in ((29, 47), (38, 47), (29, 61), (38, 61))]; im.alpha_composite(contorno(t)); return im


def entulho(sem=1):
    im = tela(70, 44); r = random.Random(sem)
    for i in range(12):
        x, y, q = r.uniform(12, 58), 38 - r.random() ** 1.6 * 24, r.uniform(5, 10); t = tela(70, 44); elipse(t, x, y, q, q * .7, lambda i_, j, e, x=x, y=y: MARMORE[1 if i_ + j * 2 < x + y * 2 - 5 else 2 if i_ < x + 2 else 4]); im.alpha_composite(contorno(t))
    return im


def escada_no_circulo():
    """O que se abre no meio das pedras da mata: degraus que descem, com a pedra redonda encaixada na borda. 84x58."""
    im = tela(84, 58); t = tela(84, 58); elipse(t, 42, 29, 38, 25, lambda i, j, e: MARMORE[2 if i + j < 71 else 3] if e > .72 else VAZIO)
    for k in range(5):
        y = 14 + k * 6; mw = 26 * math.sqrt(max(0, 1 - ((y + 3 - 29) / 21) ** 2)); b.ret(t, int(42 - mw), y, int(2 * mw), 5, MARMORE[min(5, 1 + k)]); b.ret(t, int(42 - mw), y + 5, int(2 * mw), 1, LINHA)
    im.alpha_composite(contorno(t)); return im


def merenda():
    """Pano no chão com a lanterna e as duas marmitas da Hazel, uma maior que a outra. 78x46."""
    from ruinas import FOGO, PANO
    im = tela(78, 46); t = tela(78, 46)
    for y in range(18, 43):
        for x in range(5 + (y - 18) // 6, 73 - (42 - y) // 7):
            pt(t, x, y, c("#8a4a48") if (x // 6 + y // 5) % 2 else PANO[0] if (x + y) % 5 else PANO[1])
    im.alpha_composite(contorno(t))
    for x, y, w in ((16, 24, 17), (39, 27, 13)):
        t = tela(78, 46); b.ret(t, x, y, w, 9, FERRO[1]); b.ret(t, x, y, w, 2, FERRO[0]); b.ret(t, x, y + 4, w, 1, FERRO[2]); b.ret(t, x + w // 2 - 2, y - 2, 4, 2, FERRO[2]); im.alpha_composite(contorno(t))
    t = tela(78, 46); b.ret(t, 58, 30, 11, 3, FERRO[2]); b.ret(t, 59, 16, 9, 14, FOGO[1]); b.ret(t, 61, 19, 5, 9, FOGO[0]); b.ret(t, 58, 13, 11, 3, FERRO[1]); b.ret(t, 59, 16, 1, 14, FERRO[2]); b.ret(t, 67, 16, 1, 14, FERRO[2]); b.ret(t, 62, 9, 3, 4, FERRO[2]); im.alpha_composite(contorno(t)); return im


def damas_no_chao():
    """Tabuleiro riscado a carvão na laje, com pedrinhas claras e escuras. Fica lá. 54x40."""
    im = tela(54, 40); r = random.Random(12)
    for k in range(7):
        for i in range(48):
            if r.random() < .86:
                pt(im, 3 + i, 3 + round(k * 5.4) + (i // 17) % 2, (24, 20, 30, 210))
        for i in range(33):
            if r.random() < .86:
                pt(im, 3 + k * 8 - (i // 19) % 2, 3 + i, (24, 20, 30, 210))
    t = tela(54, 40)
    for i, j, k in ((0, 0, 0), (2, 1, 0), (4, 0, 0), (1, 4, 1), (3, 3, 1), (5, 4, 1), (4, 5, 1)):
        elipse(t, 7 + i * 8, 6 + j * 5.4, 2.6, 2, lambda x, y, e, k=k: MARMORE[0 if e < .5 else 1] if k == 0 else FERRO[2 if e < .5 else 3])
    im.alpha_composite(contorno(t)); return im


# ------------------------------------------------------------------ a tinta
FRASES = {"boa_tarde": "Boa tarde.", "fungo": "Há um fungo\ndepois da curva.\nPeço desculpas.", "piso": "O meio do piso cede.\nA beira de fora, não.", "porta": "Esta porta só abre por dentro.\nNão fui eu que fiz assim.", "fecho": "O senhor Garrick\nconhece este fecho."}
TINTA = (18, 20, 44)


def frase(texto, risco=True):
    """Tinta no chão: a letra do escrivão, inclinada, com um risco embaixo da última linha. Em volta, a laje fica clara, para se ler."""
    f = ImageFont.truetype(os.path.join(m.AQUI, FOLHA), 20); L = texto.split("\n"); w = max(int(f.getlength(l)) for l in L) + 14; h = 20 * len(L) + 8; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); r = random.Random(texto); P = set()
    for k, l in enumerate(L):
        q = Image.new("L", (w, 26), 0); d = ImageDraw.Draw(q); d.fontmode = "1"; d.text(((w - 8 - int(f.getlength(l))) // 2, 0), l, 255, font=f)
        P |= {(x + (24 - y) // 5, y + 20 * k + 1) for y in range(26) for x in range(w) if q.getpixel((x, y)) > 120}
    P |= ({(x, h - 3 + int(1.2 * math.sin(x / 13))) for x in range(6, w - 6) if x < w * .8 or x % 3} if risco else set()) | {(r.randrange(2, w - 2), r.randrange(3, h - 2)) for _ in range(w // 26)}
    P = {(x, y) for x, y in P if 0 <= x < w and 0 <= y < h}
    for x, y in P:
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if 0 <= x + i < w and 0 <= y + j < h and (x + i, y + j) not in P:
                    im.putpixel((x + i, y + j), (206, 216, 204, 190))
    for q in P:
        im.putpixel(q, TINTA + (255,))
    return im


PECAS = {"arvore1": arvore, "arvore2": lambda: arvore(2), "flores1": flores, "flores2": lambda: flores(3), "jardineiro": jardineiro, "sino": sino, "sino_aceso": lambda: sino(True), "porta": lambda: cc.porta(False), "porta_aberta": lambda: cc.porta(True), "porta_fecho": porta_fecho,
         "entulho1": entulho, "entulho2": lambda: entulho(5), "lampada": cc.lampada, "lampada_acesa": lambda: cc.lampada(True), "escada_no_circulo": escada_no_circulo, "merenda": merenda, "damas_no_chao": damas_no_chao, **{f"tinta_{n}": (lambda t=t: frase(t)) for n, t in FRASES.items()}}
em = lambda n, r, g, dy=0: (n, *(round(q + d) for q, d in zip(polar(r, g), (0, dy))))
OBJETOS = [em("entulho1", 478, 100, 12), em("entulho2", 480, 113, 14), em("entulho2", 282, 103, 12), em("entulho1", 284, 119, 14), em("arvore1", 512, 48), em("arvore2", 510, 8), em("jardineiro", 500, 318), em("arvore1", 446, 285, 16), em("flores1", 512, 262, 24),
           em("arvore2", 508, 200), em("arvore1", 506, 150), em("lampada", 512, 28), em("lampada", 512, 338), em("lampada", 436, 250, 20), em("lampada", 516, 172), em("lampada", 246, 205), em("arvore1", 252, 236, 26), em("flores2", 314, 72), em("lampada", 246, 350),
           em("flores1", 112, 200), em("flores2", 116, 345), em("lampada", 128, 235, 10), em("bau", 584, 225, 8), ("lampada", 652, 1268)]
MARCAS = [("entrada", CX, 1322), ("sino_entrada", 744, 1262), em("sino_meio", 40, 30), ("porta_sul", CX, CY + 428), ("abre_sul", CX, CY + 350), ("porta_fecho", CX, CY - 140), em("queda", 282, 284), em("fungo", 478, 20), em("fungo", 480, 300), em("fungo", 282, 60), em("fantasma", 280, 215), em("fantasma", 480, 210),
          ("tinta_boa_tarde", 694, 1238), em("tinta_fungo", 478, 66), em("tinta_piso", 284, 281, 6), ("tinta_porta", 716, CY + 462), ("tinta_fecho", 704, CY - 88), ("garrick", 676, 1290), ("merenda", 668, 748), ("damas", 716, 772)]


def exportar(pasta, dados):
    os.makedirs(pasta, exist_ok=True); im, dentro = fundo(); im.save(f"{pasta}/jardins_fundo.png"); [f().save(f"{pasta}/{n}.png") for n, f in PECAS.items()]; cv.PECAS["bau"]().save(f"{pasta}/bau.png")
    lista = lambda q: [{"name": n, "x": x, "baseY": y} for n, x, y in q]
    json.dump({"name": "jardins", "width": TAM[0], "height": TAM[1], "solids": [dict(zip(("x", "y", "width", "height"), k)) for k in cv.solidos({"tam": TAM}, dentro)], "objects": lista(OBJETOS), "marks": lista(MARCAS)}, open(dados, "w")); return im


def previa(pasta, saida):
    im = Image.open(f"{pasta}/jardins_fundo.png").convert("RGBA"); M = {n: (x, y) for n, x, y in MARCAS}
    for n, x, y in [(k, *M[k]) for k in M if k.startswith("tinta")]:
        q = Image.open(f"{pasta}/{n}.png"); im.alpha_composite(q, (int(x - q.width / 2), int(y - q.height / 2)))
    for n, x, y in sorted(OBJETOS + [("sino", *M["sino_entrada"]), ("sino_aceso", *M["sino_meio"]), ("porta", *M["porta_sul"]), ("porta_fecho", *M["porta_fecho"])], key=lambda o: o[2]):
        q = Image.open(f"{pasta}/{n}.png").convert("RGBA"); im.alpha_composite(q, (int(x - q.width // 2), int(y - q.height + 4)))
    im.alpha_composite(Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((14, 10, 66, 70)), (690, 1200)); im.convert("RGB").save(saida)


if __name__ == "__main__":
    exportar(sys.argv[1], sys.argv[2]); previa(sys.argv[1], sys.argv[3])
