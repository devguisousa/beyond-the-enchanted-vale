"""O arquivo dos Elfos Superiores, embaixo da Mata Calada (capítulo 5): o corredor sem som, a antessala do escrivão e o salão dos registros.

O salão também é a arena do Metrius: espaço livre no meio, três sinos em volta e estantes nas paredes.
"""
import json
import math
import os
import random
import sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
import casas_de_cura as cc  # noqa: E402
import caverna as cv  # noqa: E402
import jardins as jd  # noqa: E402
import montar as m  # noqa: E402
from capela import LINHA, VAZIO, tela  # noqa: E402
from casas_de_cura import COBRE, LAJE, MARMORE, arco, bloco  # noqa: E402
from objetos_vila import contorno, elipse, pt  # noqa: E402
from ruinas import CERA, FERRO, FOGO, PANO, VINHO, pau  # noqa: E402

b, c = m.base, m.base.c
TAM = (1376, 1808); CX = 688; PAREDE = 74
SALAO, VAO, ANTE, CORREDOR, CHEGADA = (208, 176, 1168, 720), (662, 716, 714, 832), (528, 828, 848, 992), (624, 988, 752, 1648), (592, 1644, 784, 1760)
NICHOS = [(576, 1180, 626, 1228), (750, 1330, 800, 1378), (576, 1480, 626, 1528)]
CENTRO = (688, 452)
TINTA = jd.TINTA
PAPEL = [c(x) for x in ("#f2e8cc", "#dccfa8", "#b7a47e", "#8a775c")]


def chao(x, y):
    return any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in (SALAO, VAO, ANTE, CORREDOR, CHEGADA, *NICHOS))


def fundo():
    L, A = TAM; n1, n2, n3 = b.ruido(1301, 30), b.ruido(1302, 9), b.ruido(1303, 3); im = Image.new("RGBA", TAM, VAZIO); px = im.load(); dentro = bytearray(L * A)
    for x0, y0, x1, y1 in (SALAO, VAO, ANTE, CORREDOR, CHEGADA, *NICHOS):
        for y in range(y0, y1):
            dentro[y * L + x0:y * L + x1] = b"\1" * (x1 - x0)
    for x in range(1, L - 1):
        for y0 in range(1, A):
            if not dentro[y0 * L + x] or dentro[(y0 - 1) * L + x]:
                continue
            h = PAREDE + (22 if y0 == SALAO[1] else 0); p = (x - 16) % 64
            for v in range(1, h + 1):
                y = y0 - v
                if y < 0 or dentro[y * L + x]:
                    break
                k = 2.1 + (h - v) / h * 1.1 + (n1(x * 1.3, y) - .5) * 1.2 + (n3(x, y) - .5) * .5; cor = None
                if v > h - 6: k = 1 + (h - v) * .3
                elif v in (h - 6, h - 7, 8): k = 4.6
                elif v < 8: k = 3
                elif p in (0, 63): k = 4.6
                elif p < 5 or p > 58: k = 1.4 + (p if p < 5 else p - 57) * .45
                elif arco(p - 31.5, v - 10, 24, h - 20):
                    k += .9
                    if not arco(p - 31.5, v - 10, 22.4, h - 21.6): cor = COBRE[2 if n3(x, y) > .4 else 1]
                px[x, y] = cor or MARMORE[max(0, min(5, int(k)))]
            if y0 - h - 1 >= 0 and not dentro[(y0 - h - 1) * L + x]:
                px[x, y0 - h - 1] = LINHA
    for y in range(A):
        for x in range(L):
            if not dentro[y * L + x]:
                continue
            acima = next((k for k in range(1, 14) if not dentro[(y - k) * L + x]), 14); lado = min(next((k for k in range(1, 8) if not dentro[y * L + x - k]), 8), next((k for k in range(1, 8) if not dentro[y * L + x + k]), 8)); jx, jy = (x - 16) % 32, (y - 16) % 32; claro = ((x - 16) // 32 + (y - 16) // 32) % 2; dx, dy = x - CENTRO[0], (y - CENTRO[1]) * 1.25; r = math.hypot(dx, dy)
            k = (1.5 if claro else 2.9) + (n1(x, y) - .5) * 1.0 + (n3(x, y) - .5) * .5 + (1.4 if acima < 6 else .7 if acima < 12 else 0) + (.6 if lado < 4 else 0); cor = LAJE[5 if n2(x, y) > .4 else 4] if jx == 0 or jy == 0 else LAJE[max(0, min(5, int(k)))]
            if y < SALAO[3] and r < 236:                                 # o disco do salão: escrita em volta, como um mostrador
                g = math.degrees(math.atan2(dy, dx)) % 360; cor = LAJE[max(0, min(5, int(1.4 + (n1(x, y) - .5) * 1.2 + (n3(x, y) - .5) * .5 + r / 260)))]
                if any(abs(r - q) < 1.3 for q in (234, 206, 120)): cor = COBRE[1 if n3(x, y) > .5 else 2]
                elif 210 < r < 230 and int(g * 2) % 9 < 5 and n3(x * 2, y * 2) > .46: cor = LAJE[5]
                elif r < 120 and abs((g + 22.5) % 45 - 22.5) < 90 / max(r, 8): cor = LAJE[4]
            if CORREDOR[1] < y < CORREDOR[3] and abs(x - CX - 5 * math.sin(y / 30)) < 1.2: cor = TINTA + (255,)          # um fio de tinta, no lugar do cobre
            px[x, y] = cor
    r = random.Random(131)
    for _ in range(46):                                                  # papéis pelo salão
        x, y, w, h = r.randrange(SALAO[0] + 20, SALAO[2] - 40), r.choice((r.randrange(SALAO[1] + 14, SALAO[1] + 90), r.randrange(SALAO[3] - 90, SALAO[3] - 24))), r.randrange(8, 15), r.randrange(6, 10)
        b.ret(im, x, y, w, h, PAPEL[r.randrange(3)]); b.ret(im, x, y + h, w, 1, LAJE[5]); [b.ret(im, x + 2, y + 2 + i * 2, w - 4 - r.randrange(3), 1, PAPEL[3]) for i in range((h - 2) // 2)]
    for y in range(1, A - 6):
        for x in range(1, L - 1):
            if not dentro[y * L + x] and px[x, y] == VAZIO and (dentro[(y - 1) * L + x] or dentro[y * L + x - 1] or dentro[y * L + x + 1]):
                for k in range(5):
                    if px[x, y + k] == VAZIO: px[x, y + k] = MARMORE[2 if k == 0 else 3 if k < 3 else 5]
    for i in range(-30, 31):
        for j in range(9):
            px[CX + i, CHEGADA[3] - 9 + j] = LINHA if abs(i) == 30 or j == 0 else MARMORE[1 if j < 4 else 2]
    return im, dentro


def estante(sem=1, vazia=False):
    """Estante alta de pedra, com rolos e livros grossos. Vazia, sobram as etiquetas. 92x116."""
    im = tela(92, 116); t = tela(92, 116); bloco(t, 3, 4, 89, 112, 1310 + sem); im.alpha_composite(contorno(t)); r = random.Random(sem * 17)
    for k in range(4):
        y = 12 + k * 25; b.ret(im, 9, y, 74, 21, LINHA); b.ret(im, 10, y + 1, 72, 19, c("#141a24")); x = 11
        while x < 78:
            if vazia and r.random() < .86:
                x += 9; continue
            if r.random() < .5:
                w, h = r.randrange(4, 8), r.randrange(12, 18); K = r.choice((VINHO, PANO, [c(q) for q in ("#5d7391", "#40536f", "#2c3b54", "#1c2638")])); b.ret(im, x, y + 20 - h, w, h, K[1]); b.ret(im, x, y + 20 - h, 1, h, K[0]); b.ret(im, x + w - 1, y + 20 - h, 1, h, K[2]); b.ret(im, x, y + 23 - h, w, 1, CERA[1]); x += w
            else:
                for j in range(r.randrange(1, 4)):
                    elipse(im, x + 3, y + 17 - j * 5, 3, 2.6, lambda i_, j_, e: PAPEL[0] if .2 < e < .7 else PAPEL[2])
                x += 7
        b.ret(im, 9, y + 21, 74, 2, MARMORE[1])
        for x in range(16, 80, 22): b.ret(im, x, y + 22, 8, 3, PAPEL[1])
    return im


def mesa():
    """A mesa do escrivão: pilhas de papel, tinteiro e uma pena em pé. 116x66."""
    im = tela(116, 66); t = tela(116, 66); bloco(t, 5, 24, 111, 60, 1330); b.ret(t, 3, 20, 110, 8, MARMORE[1]); b.ret(t, 3, 20, 110, 2, MARMORE[0]); im.alpha_composite(contorno(t)); r = random.Random(3)
    for x, n in ((10, 9), (30, 5), (86, 12)):
        for i in range(n): b.ret(im, x + r.randrange(-1, 2), 21 - i * 2, 16, 2, PAPEL[1 if i % 2 else 0]); b.ret(im, x, 22 - i * 2, 16, 1, PAPEL[2])
    b.ret(im, 50, 18, 26, 7, PAPEL[0]); [b.ret(im, 53, 19 + i * 2, 17 - i * 4, 1, TINTA + (255,)) for i in range(3)]
    t = tela(116, 66); b.ret(t, 79, 14, 6, 7, FERRO[2]); b.ret(t, 80, 14, 4, 1, TINTA + (255,)); im.alpha_composite(contorno(t)); return im


def pena(q=0):
    """A pena que escreve sozinha. 26x30, quatro quadros."""
    im = tela(26, 30); t = tela(26, 30); d = (0, 3, 6, 3)[q]; pau(t, 6 + d, 27, 14 + d, 6, 3, [c("#eef0e2"), c("#cfd6cc"), c("#a3b0ae"), c("#74848a")], 1340); [pt(t, 12 + d + i, 8 + i * 2, c("#cfd6cc")) for i in range(4)]; im.alpha_composite(contorno(t)); pt(im, 6 + d, 28, TINTA + (255,)); return im


def certidoes():
    """As duas folhas em cima de um pedestal. 48x54."""
    im = tela(48, 54); t = tela(48, 54); bloco(t, 12, 24, 36, 50, 1350); b.ret(t, 7, 18, 34, 7, MARMORE[1]); b.ret(t, 7, 18, 34, 2, MARMORE[0]); im.alpha_composite(contorno(t)); t = tela(48, 54); b.ret(t, 9, 10, 13, 11, PAPEL[0]); b.ret(t, 26, 10, 13, 11, PAPEL[0]); im.alpha_composite(contorno(t))
    [b.ret(im, x + 2, 12 + i * 2, 9 - i, 1, PAPEL[3]) for x in (9, 26) for i in range(4)]; return im


def cadeirinha():
    """Cadeira de criança, no meio de móveis de gente grande. 24x32."""
    im = tela(24, 32); t = tela(24, 32); [pau(t, x, 29, x, 17, 3, MARMORE[1:], 1360 + x) for x in (6, 18)]; b.ret(t, 4, 15, 17, 4, MARMORE[1]); b.ret(t, 5, 3, 15, 12, MARMORE[2]); b.ret(t, 5, 3, 15, 2, MARMORE[0]); im.alpha_composite(contorno(t)); return im


def poca(q):
    """A tinta que persegue: uma mancha viva, com três braços que procuram. 56x36, seis quadros."""
    im = tela(56, 36); f = q / 6 * math.tau; n = b.ruido(1371, 4); K = [TINTA + (255,), c("#262c5a"), c("#4a5590")]
    for y in range(36):
        for x in range(56):
            dx, dy = (x - 28) / 22, (y - 20) / 12; a = math.atan2(dy, dx); r = math.hypot(dx, dy); lim = .80 + .16 * math.sin(a * 3 + f) + .10 * math.sin(a * 5 - f * 2) + (n(x, y) - .5) * .2
            if r < lim: im.putpixel((x, y), K[1] if r > lim - .14 and dy < 0 else K[2] if .24 < math.hypot(dx + .3, dy + .35) < .32 else K[0])
    return im


def borda():
    """A tinta que fecha a beira da tela enquanto não há som. 640x360."""
    im = Image.new("RGBA", (640, 360), (0, 0, 0, 0)); px = im.load(); n1, n2 = b.ruido(1381, 26), b.ruido(1382, 7)
    for y in range(360):
        for x in range(640):
            d = min(x, 639 - x, (y) * 1.2, (359 - y) * 1.2) - 18 - 34 * n1(x, y) - 12 * n2(x, y)
            if d < 0: px[x, y] = TINTA + (255,)
            elif d < 16 and (x + y * 3) % 4 > d / 5: px[x, y] = TINTA + (230,)
    return im


def passo(q):
    """O anel no chão que mostra um passo que se ouve. 28x16, quatro quadros."""
    im = tela(28, 16); r = 4 + q * 3
    for y in range(16):
        for x in range(28):
            if abs(math.hypot((x - 13.5), (y - 7.5) * 1.8) - r) < .9: im.putpixel((x, y), (226, 236, 228, 210 - q * 48))
    return im


FRASES = {"entrada": "Aqui não se faz barulho.", "regra": "Quando não ouvir\no próprio passo,\nnão dê o próximo.", "espera": "Pode esperar aqui.\nNinguém tem pressa.", "obrigado": "Obrigado."}
LUTA = {"esquerda": "Vou riscar a metade esquerda.", "direita": "Vou riscar a metade direita.", "cima": "Vou riscar a metade de cima.", "baixo": "Vou riscar a metade de baixo.", "aqui": "Vou riscar onde você está.", "consta": "Já consta.", "comeco": "Por favor, se defenda.\nEu aviso antes.", "segunda": "Segunda tentativa.\nAnotado.", "outra": "Mais uma tentativa.\nAnotado.",
        "silencio": "Peço silêncio.", "apagar": "Vou apagar uma coisa sua.\nDesculpe.", "sino": "Esse som não.", "nada": "Isso não me alcança mais."}
MEMORIA = {"sopa": "A sopa ficou parecida.\nFaltou o assobio.\nEu lembrei da música.\nEla chorou comigo.", "gancho": "O gancho saiu torto.\nO pai ficou quieto.\nDepois ele falou.\nO filho olhou pro chão.", "hoje": "Ela fez nove anos.\nO bolo caiu em pé.\nA mãe dela riu.\nSessenta e dois passos."}


def aviso(texto):
    """A frase da luta: a mesma letra, em uma tira de papel, para ler correndo."""
    q = jd.frase(texto); w, h = q.width + 18, q.height + 10; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); n = b.ruido(len(texto) + 1470, 7)
    for y in range(h):
        for x in range(w):
            if 2 + n(x, y) * 3 < x < w - 2 - n(x + 60, y) * 3 and 1 + n(x, 9) * 3 < y < h - 1 - n(x, 40) * 3: im.putpixel((x, y), PAPEL[0] if n(x * .7, y * .7) < .66 else PAPEL[1])
    im = contorno(im); im.alpha_composite(q, (9, 4)); return im


def mancha():
    """Ladrilho de tinta para cobrir metade do salão. 32x32."""
    im = Image.new("RGBA", (32, 32), TINTA + (255,)); r = random.Random(4)
    for _ in range(26):
        x, y, w = r.randrange(32), r.randrange(32), r.randrange(2, 7); [im.putpixel(((x + i) % 32, y), c("#262c5a")) for i in range(w)]
    return im


def borrao():
    """O risco em cima do herói: um borrão redondo. 104x68."""
    im = tela(104, 68); n = b.ruido(1461, 6)
    for y in range(68):
        for x in range(104):
            r = math.hypot((x - 52) / 48, (y - 34) / 31)
            if r < .9 + (n(x, y) - .5) * .28: im.putpixel((x, y), c("#262c5a") if n(x * 1.6, y * 1.6) > .68 else TINTA + (255,))
    return im


def rachado(q):
    """Lascas da coroa que saltam a cada sino. 40x28, quatro quadros."""
    im = tela(40, 28); r = random.Random(6)
    for i in range(12):
        a, v = r.uniform(-math.pi, 0), r.uniform(2.5, 5); x, y = 20 + math.cos(a) * v * (q + 1), 20 + math.sin(a) * v * (q + 1) + q * q; b.ret(im, int(x), int(y), 2, 1, c("#b0b8b4") if i % 2 else c("#4a5852"))
    return im


PECAS = {"mancha": mancha, "borrao": borrao, **{f"lasca_{q}": (lambda q=q: rachado(q)) for q in range(4)}, **{f"luta_{n}": (lambda t=t: aviso(t)) for n, t in LUTA.items()}, **{f"memoria_{n}": (lambda t=t: jd.frase(t)) for n, t in MEMORIA.items()}, "metrius_mesa": lambda: __import__("criaturas").folha("metrius")[6],
         "estante1": estante, "estante2": lambda: estante(2), "estante_vazia": lambda: estante(5, True), "mesa": mesa, "certidoes": certidoes, "cadeirinha": cadeirinha, "borda": borda, "sino": jd.sino, "sino_aceso": lambda: jd.sino(True), "porta": lambda: cc.porta(False), "porta_aberta": lambda: cc.porta(True), "lampada": cc.lampada, "lampada_acesa": lambda: cc.lampada(True),
         **{f"pena_{q}": (lambda q=q: pena(q)) for q in range(4)}, **{f"poca_{q}": (lambda q=q: poca(q)) for q in range(6)}, **{f"passo_{q}": (lambda q=q: passo(q)) for q in range(4)}, **{f"tinta_{n}": (lambda t=t: jd.frase(t)) for n, t in FRASES.items()}}
OBJETOS = [*[("estante1" if i % 2 else "estante2", x, SALAO[1] + 14) for i, x in enumerate((270, 366, 462, 914, 1010, 1106))], ("estante_vazia", 578, SALAO[1] + 14), ("estante_vazia", 798, SALAO[1] + 14), ("mesa", 688, 250), ("cadeirinha", 776, 246), ("lampada", 232, 700), ("lampada", 1144, 700),
           ("lampada", 548, 978), ("lampada", 828, 978), ("lampada", 612, 1740), ("lampada", 764, 1740), ("estante1", 584, 842), ("estante2", 792, 842)]
MARCAS = [("entrada", CX, 1742), ("tinta_entrada", CX, 1620), ("tinta_regra", CX, 1540), ("tinta_espera", CX, 1260), ("tinta_obrigado", CX, 1010), ("mesa_ante", CX, 900), ("porta_salao", CX, 832), ("certidoes", 688, 330), ("metrius", 688, 236), ("centro", *CENTRO), ("sino_1", 330, 420), ("sino_2", 1046, 420), ("sino_3", 688, 660), ("nascimentos", 318, 200), ("partidas", 1058, 200), ("elfos", 798, 200), ("queda", CX, 1610)]


def quadro_metrius(livre=False):
    """O Metrius de perto: caveira de escrivão, capuz e a coroa de espinhos que fecha a boca. 330x190."""
    im = Image.new("RGBA", (330, 190), c("#0b0d18")); n, n2 = b.ruido(1391, 22), b.ruido(1392, 5); OSSO = [c(x) for x in ("#f0ead6", "#d2c8b0", "#a89c8c", "#786e70", "#4a4456", "#2a2638")]; MANTO = [c(x) for x in ("#4a5078", "#343a60", "#242846", "#171a30")]; ESP = [c(x) for x in ("#b0b8b4", "#76847c", "#4a5852", "#28322e")]
    for y in range(190):
        for x in range(330):
            v = n(x, y) + n2(x, y) * .12 - abs(x - 165) / 420; im.putpixel((x, y), c("#1c2038") if v > .52 else c("#12152a") if v > .36 else c("#0b0d18"))
    t = tela(330, 190)
    for y in range(8, 190):                                             # capuz e ombros
        f = (y - 8) / 182; mw = 62 * math.sqrt(min(1, f * 3.2)) + max(0, f - .52) * 170
        for x in range(int(165 - mw), int(165 + mw) + 1):
            u = (x - 165) / (mw + .1); d = math.sin(u * 9 + y * .05 + n(x, y) * 4); pt(t, x, y, MANTO[max(0, min(3, int(1.3 + u * 1.2 + d * .7 + (n2(x, y) - .5))))])
    im.alpha_composite(contorno(t)); t = tela(330, 190)
    elipse(t, 165, 78, 44, 54, lambda i, j, e: c("#0b0d18"))
    im.alpha_composite(t); t = tela(330, 190)
    for y in range(34, 136):                                            # crânio, maçã do rosto e queixo
        mw = 33 * math.sqrt(max(0, 1 - ((y - 68) / 36) ** 2)) if y < 78 else 32 - (y - 78) * .10 if y < 94 else 28 - (y - 94) * .34
        for x in range(int(165 - mw), int(165 + mw) + 1):
            u = (x - 165) / (mw + .1); pt(t, x, y, OSSO[max(0, min(5, int(1.0 + u * 1.5 + (y - 60) / 60 + (n2(x, y) - .5) * 1.1)))])
    im.alpha_composite(contorno(t))
    for s in (-1, 1):
        elipse(im, 165 + s * 14, 80, 9.5, 11, lambda i, j, e: OSSO[5] if e > .8 else c("#070812")); elipse(im, 165 + s * 13, 82, 2.2, 2.2, lambda i, j, e: c("#9fe4f0")); pt(im, 165 + s * 13, 81, c("#e6fbff"))
    for y in range(92, 104): b.ret(im, 165 - (y - 90) // 4, y, (y - 90) // 2, 1, c("#070812"))
    for i in range(9): b.ret(im, 147 + i * 4, 112, 3, 9, OSSO[1 if i < 5 else 2]); b.ret(im, 150 + i * 4, 112, 1, 9, OSSO[4])
    t = tela(330, 190); r = random.Random(8)                            # a coroa: um aro na testa e outro que desce e cruza os dentes
    for y0, curva, w in ((52, 9, 38), (48, 6, 36)) if livre else ((52, 9, 38), (48, 6, 36), (117, -7, 32), (113, -4, 32)):
        for k in range(-w, w + 1):
            x, y = 165 + k, y0 + curva * (1 - (k / w) ** 2) + 2 * math.sin(k * .5 + y0); b.ret(t, int(x), int(y), 2, 3, ESP[1 if k < 0 else 2]); pt(t, x, y, ESP[0 if k < 10 else 1])
            if k % 8 == 0: h = r.choice((-1, 1)); pau(t, x, y + 1, x + r.randrange(-4, 5), y + h * r.randrange(7, 12), 2.4, ESP, 1400 + k + y0, 0, .7)
    for s in (-1, 1): pau(t, 165 + s * 36, 54, 165 + s * (34 if livre else 31), 74 if livre else 114, 3, ESP, 1420 + s, s * 3)
    if livre: b.ret(im, 148, 121, 36, 6, c("#070812")); [b.ret(im, 149 + i * 4, 127, 3, 5, OSSO[2]) for i in range(8)]
    im.alpha_composite(contorno(t)); t = tela(330, 190)                 # a mão com a pena
    for i in range(4): pau(t, 226 + i * 6, 168, 214 + i * 5, 146 - i * 2, 4, OSSO, 1430 + i, 2, .2)
    pau(t, 206, 164, 252, 70, 5, [c("#eef0e2"), c("#cfd6cc"), c("#a3b0ae"), c("#74848a")], 1440, 5); im.alpha_composite(contorno(t)); return im


def quadro_certidoes():
    """Duas folhas do mesmo dia, com a mesma letra. O nome está raspado nas duas, e o carimbo de baixo é diferente. 330x190."""
    im = Image.new("RGBA", (330, 190), c("#1a1626")); n = b.ruido(1451, 5); r = random.Random(19)
    for k, x0 in enumerate((16, 172)):
        t = tela(330, 190); y0 = 12 + k * 4
        for y in range(166):
            for x in range(142):
                e = 1.5 * math.sin(y / 9 + k) + 1.2 * math.sin(x / 13)
                if x + e > 1 and y + e > 1 and x < 140 + e and y < 164 + e: pt(t, x0 + x, y0 + y, PAPEL[0 if n(x + k * 90, y) < .66 else 1])
        im.alpha_composite(contorno(t))
        for j in range(9):                                              # linhas escritas pela mesma mão
            y, x = y0 + 26 + j * 11, x0 + 14; fim = x0 + 126 - r.randrange(30) * (j % 3 == 2)
            while x < fim:
                w = r.randrange(5, 13)
                if j == 1 and x0 + 44 < x < x0 + 100: x += w; continue
                for i in range(w):
                    pt(im, x + i, y - (i * 5 + j) % 3, TINTA + (255,)); pt(im, x + i, y - (i * 3) % 4, TINTA + (255,)) if i % 3 == 0 else None
                x += w + 4
        for i in range(260):                                            # o nome, raspado
            a, z = x0 + 42 + r.randrange(60), y0 + 32 + r.randrange(9); b.ret(im, a, z, r.randrange(2, 7), 1, r.choice((PAPEL[2], PAPEL[1], c("#efe2c0"))))
        cx, cy = x0 + 106, y0 + 138; K = VINHO if k else [c("#5d7391"), c("#40536f")]
        for y in range(-15, 16):
            for x in range(-15, 16):
                d = math.hypot(x, y)
                if d < 15 and n(x + 40, y + 40) > .22: pt(im, cx + x, cy + y, K[0] if d > 12 or (abs(x) < 2 or abs(y) < 2 if not k else abs(abs(x) - abs(y)) < 2) and d < 9 else K[1] if d < 11 else PAPEL[1])
    return im


def icone_certidoes():
    im = tela(16, 16); t = tela(16, 16); b.ret(t, 2, 2, 9, 11, PAPEL[1]); im.alpha_composite(contorno(t)); t = tela(16, 16); b.ret(t, 5, 4, 9, 10, PAPEL[0]); im.alpha_composite(contorno(t)); [b.ret(im, 6, 6 + i * 2, 7 - i % 2 * 2, 1, PAPEL[3]) for i in range(3)]; b.ret(im, 11, 11, 2, 2, VINHO[0]); return im


def exportar(pasta, dados):
    os.makedirs(pasta, exist_ok=True); im, dentro = fundo(); im.save(f"{pasta}/arquivo_fundo.png"); [f().save(f"{pasta}/{n}.png") for n, f in PECAS.items()]; P = os.path.join(m.AQUI, "..", "..", "Jogo", "Assets", "_Project", "Art", "UI", "Portraits"); quadro_metrius().save(f"{P}/quadro_metrius_0.png"); quadro_metrius(True).save(f"{P}/quadro_livre_0.png"); quadro_certidoes().save(f"{P}/quadro_certidoes_0.png"); icone_certidoes().save(os.path.join(P, "..", "..", "Farming", "icone_certidoes.png"))
    lista = lambda q: [{"name": n, "x": x, "baseY": y} for n, x, y in q]
    json.dump({"name": "arquivo", "width": TAM[0], "height": TAM[1], "solids": [dict(zip(("x", "y", "width", "height"), k)) for k in cv.solidos({"tam": TAM}, dentro)], "objects": lista(OBJETOS), "marks": lista(MARCAS)}, open(dados, "w"))


def previa(pasta, saida):
    im = Image.open(f"{pasta}/arquivo_fundo.png").convert("RGBA"); M = {n: (x, y) for n, x, y in MARCAS}
    for n, (x, y) in M.items():
        if n.startswith("tinta"): q = Image.open(f"{pasta}/{n}.png"); im.alpha_composite(q, (int(x - q.width / 2), int(y - q.height / 2)))
    for n, x, y in sorted(OBJETOS + [("sino", *M[f"sino_{i}"]) for i in (1, 2, 3)] + [("porta", *M["porta_salao"]), ("mesa", *M["mesa_ante"]), ("certidoes", *M["certidoes"]), ("poca_2", CX, 1400)], key=lambda o: o[2]):
        q = Image.open(f"{pasta}/{n}.png").convert("RGBA"); im.alpha_composite(q, (int(x - q.width // 2), int(y - q.height + 4)))
    im.alpha_composite(Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((14, 10, 66, 70)), (662, 470)); W = Image.new("RGB", (1376 + 680, 1808)); W.paste(im.convert("RGB"), (0, 0)); W.paste(quadro_metrius().convert("RGB").resize((660, 380), 0), (1386, 20)); W.paste(quadro_certidoes().convert("RGB").resize((660, 380), 0), (1386, 420)); W.save(saida)


if __name__ == "__main__":
    exportar(sys.argv[1], sys.argv[2]); previa(sys.argv[1], sys.argv[3])
