"""O porto afundado do Lago Fundo: um salão só, com três alturas de chão, e a água que sobe e desce entre elas.

Alturas: 3 é o patamar que nunca molha, 2 é a arcada e o armazém, 1 é o chão do porto. Com a água alta só o 3 fica de fora; com ela
média, o 2 aparece; com ela baixa, tudo. As jangadas ligam dois patamares da mesma altura, e só quando a água está no nível deles.
"""
import json
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import capela as cp  # noqa: E402
import caverna as cv  # noqa: E402
import lago as lg  # noqa: E402
import montar as m  # noqa: E402
from ruinas import BREU, CORDA, FERRO, LINHA, PAU, VELHO, b, c, contorno, elipse, pau, pt, tela  # noqa: E402

W, H, CEL, TAU = 1152, 1296, 8, 2 * math.pi      # embaixo da câmara sobra vazio, para a câmera não bater no fim do mapa
VAZIO = c("#04070c")
PAREDE = [c(x) for x in ("#86a9b4", "#5f8492", "#446372", "#304956", "#213541", "#14232d")]
PISO = {3: [c(x) for x in ("#7795a0", "#5a7884", "#455f6c", "#334955", "#253742", "#182730")], 2: [c(x) for x in ("#5e7c88", "#46626f", "#354d5a", "#273b47", "#1b2c37", "#111e27")], 1: [c(x) for x in ("#465f68", "#34494f", "#27393f", "#1c2b31", "#132025", "#0c161a")]}
LIMO = [c(x) for x in ("#5f8a72", "#41685a", "#2b4a44", "#1c3433")]
AGUA = [c(x) for x in ("#9fd0d0", "#3f7f8c", "#265a6a", "#183f50", "#0e2836")]
LUME = [c(x) for x in ("#f0ffff", "#9deaf4", "#4cb4d4", "#2a6f9c")]

SALAO, CORREDOR, CAMARA = (72, 150, 1080, 900), (540, 900, 612, 984), (392, 984, 760, 1112)
PATAMARES = {"entrada": (440, 150, 712, 300, 3), "leste": (880, 150, 1080, 380, 3), "arcada": (72, 392, 440, 560, 2), "armazem": (700, 470, 1080, 620, 2)}
ESCADAS = [(372, 226, 442, 400, 3, 2), (204, 552, 280, 650, 2, 1)]        # x0, y0, x1, y1, de cima, de baixo
JANGADAS = {"jangada1": (712, 200, 880, 252, 2), "jangada2": (440, 486, 700, 538, 1)}       # o último: em que nível da água ela serve
FACE = {(3, 1): 58, (3, 2): 30, (2, 1): 34}
GRADE = (576, 904)


def na(q, x, y):
    return q[0] <= x < q[2] and q[1] <= y < q[3]


def escada(x, y):
    return next((e for e in ESCADAS if na(e, x, y)), None)


def altura(x, y):
    """0 é parede. Na escada, a altura muda no meio."""
    e = escada(x, y)
    if e:
        return e[4] if y < (e[1] + e[3]) / 2 else e[5]
    for q in PATAMARES.values():
        if na(q, x, y):
            return q[4]
    return 1 if na(SALAO, x, y) or na(CORREDOR, x, y) or na(CAMARA, x, y) else 0


Z = None


def mapa():
    global Z
    if Z is None:
        Z = [bytes(altura(x, y) for x in range(W)) for y in range(H)]
    return Z


def face(x, y):
    """Este ponto do chão está na frente do paredão de um patamar mais alto? Devolve quanto desceu e a altura dele."""
    z = mapa(); a = z[y][x]
    if not a or escada(x, y):
        return None
    for k in range(1, 59):
        if y - k < 0:
            return None
        o = z[y - k][x]
        if o > a:
            return (k, FACE[o, a]) if k <= FACE[o, a] and not escada(x, y - k) else None
        if o == 0:
            return None
    return None


def fundo():
    z = mapa(); im = Image.new("RGBA", (W, H), VAZIO); px = im.load(); n1, n2, n3 = b.ruido(901, 26), b.ruido(902, 9), b.ruido(903, 3); bloco, laje = cv.fiadas(377), cv.fiadas(309)
    for q, alto in ((SALAO, 96), (CAMARA, 74)):                               # paredão do fundo de cada sala
        for x in range(q[0], q[2]):
            topo = q[1] - alto + int(4 * (n2(x, q[1]) - .5))
            for y in range(topo, q[1]):
                if z[y][x]:
                    continue
                f = (y - topo) / alto; t, junta, u = bloco(x, y); k = 2.1 + (t - .5) * 1.2 + f * 1.1 - u * 1.2 + (n3(x, y) - .5) * .8
                k, junta = (1.0 + (y - topo) * .3, 9) if y - topo < 7 else (5, 9) if y - topo < 9 else (k, junta); px[x, y] = PAREDE[5] if junta < .9 else PAREDE[max(0, min(5, int(k)))]
                if n1(x * 1.4, 7) > .5 and y - topo < 10 + 44 * n2(x * 2, 5) ** 2: px[x, y] = LIMO[1 if y - topo < 4 else 2 if n3(x, y) > .4 else 3]
            px[x, topo - 1] = LINHA
    for y in range(H):
        for x in range(W):
            a = z[y][x]
            if not a:
                continue
            f = face(x, y)
            if f:                                                       # paredão do patamar, com a marca da água
                k, alto = f; t, junta, u = bloco(x, y + 40); v = 1.9 + (t - .5) * 1.1 + k / alto * 1.6 + (n3(x, y) - .5) * .7; cor = PAREDE[0 if k < 3 else 5 if k < 5 or junta < .9 else max(1, min(5, int(v)))]
                if k > 6 and n1(x + 90, y * 2) + k / alto * .3 > .74: cor = LIMO[2 if n3(x, y) > .4 else 3]
                px[x, y] = cor; continue
            e = escada(x, y)
            if e:                                                       # degraus
                d = (y - e[1]) % 14; q = (y - e[1]) / (e[3] - e[1]); T = PISO[e[4] if q < .5 else e[5]]; v = (0 if d < 2 else 1.6 if d < 9 else 3.6) + q * .6 + (n3(x, y) - .5) * .8; px[x, y] = LINHA if x - e[0] < 2 or e[2] - x < 3 else T[max(0, min(5, int(v)))]; continue
            acima = next((k for k in range(1, 14) if z[y - k][x] == 0), 14); t, junta, u = laje(x, y + a * 90); v = 1.8 + (t - .5) * 1.1 + (n1(x, y) - .5) * 1.8 + (n3(x, y) - .5) * .7 - u * .9 + (1.4 if acima < 6 else .6 if acima < 14 else 0)
            cor = PISO[a][5] if junta < .9 or abs(n1(x * 1.6 + 200, y * 1.6) - .5) < .007 else PISO[a][max(0, min(5, int(v)))]
            if n1(x + 60, y + 90) + (3 - a) * .07 > .68 and n3(x, y) > .36: cor = LIMO[2 if n3(x + 5, y) > .5 else 3]
            borda = min((k for k in range(1, 6) for u, w in ((k, 0), (-k, 0), (0, k)) if 0 <= x + u < W and y + w < H and 0 < z[y + w][x + u] < a), default=9)
            if borda < 6 and a > 1: cor = PAREDE[0 if borda < 3 else 1] if borda != 1 else LINHA       # beira gasta
            px[x, y] = cor
    r = random.Random(33)
    for _ in range(420):                                                # conchas, ossos de peixe e cascalho
        x, y = r.randrange(80, 1070), r.randrange(160, 1100); q = r.randrange(2, 6)
        if all(0 <= x + i < W and z[y][x + i] and not face(x + i, y) for i in (0, q)):
            for i in range(q): px[x + i, y] = PAREDE[1 if i < q / 2 else 2]; px[x + i, y + 1] = PISO[1][5]
    for y in range(1, H - 8):
        for x in range(1, W - 1):
            if not z[y][x] and px[x, y] == VAZIO and (z[y - 1][x] or z[y][x - 1] or z[y][x + 1]):
                px[x, y] = PAREDE[3]
                for k in range(1, 6):
                    if px[x, y + k] == VAZIO and not z[y + k][x]: px[x, y + k] = PAREDE[4 if k < 3 else 5]
    return im


def agua(q, nivel):
    """A água por cima do que ela cobre, em quatro quadros. nivel 2 é alta, 1 é média, 0 são as poças que ficaram."""
    z = mapa(); im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); px = im.load(); n, n2 = b.ruido(931, 13), b.ruido(932, 4)
    for y in range(150, 1112):
        for x in range(72, 1080):
            a = z[y][x]
            if not a or a > nivel and nivel or not nivel and (a > 1 or n(x * .55, y * .8) < .70): continue
            if y >= 900 and nivel: continue                              # a grade segura a água fora da câmara
            f = face(x, y); molha = 9 * n(x, y)
            if f and nivel and f[0] < f[1] * (.34 if z[y - f[0]][x] - nivel == 1 else .60): continue        # o alto do paredão fica de fora
            beira = min((k for k in range(1, 7) for u, w in ((k, 0), (-k, 0), (0, -k)) if 0 <= x + u < W and (z[y + w][x + u] == 0 or z[y + w][x + u] > max(1, nivel))), default=9)
            onda = math.sin(x * .045 + y * .15 + 7 * n(x, y * 2) + q / 4 * TAU); k = 2.5 + (nivel - a) * .55 - onda * .45 + (n2(x * .5, y * 1.7) - .5) * .7
            cor = AGUA[0 if beira == 1 or onda > .955 and n2(x * .3 + q, y * 2) > .55 else 1 if beira < 4 + molha * .2 else max(1, min(4, int(k)))]; px[x, y] = cor[:3] + ((236 if a == 1 and nivel == 2 else 220) if nivel else 170,)
    return im


# ------------------------------------------------------------------ peças
def jangada(comp):
    """Porta velha amarrada em barris: é nisto que se atravessa."""
    im = tela(comp, 62); t = tela(comp, 62)
    for x in range(22, comp - 8, 62): elipse(t, x, 48, 15, 9, lambda i, j, e: VELHO[1 if j < 46 else 2]); b.ret(t, x - 5, 40, 2, 17, FERRO[1]); b.ret(t, x + 5, 40, 2, 17, FERRO[1])
    im.alpha_composite(contorno(t)); t = tela(comp, 62); r = random.Random(comp)
    for i, x in enumerate(range(4, comp - 4, 10)): pau(t, x + 4, 4 + r.randrange(4), x + 4, 50 + r.randrange(5), 9, (VELHO, PAU, VELHO)[r.randrange(3)], 940 + i)
    for y in (12, 42): pau(t, 2, y, comp - 3, y + 1, 4, CORDA if len(CORDA) > 2 else PAU, 960 + y)
    im.alpha_composite(contorno(t)); return im


def roda(k=0):
    """Volante de ferro da comporta, em um pedestal. 52x66."""
    im = tela(56, 70); t = tela(56, 70); b.ret(t, 20, 40, 16, 26, PAREDE[2]); b.ret(t, 20, 40, 4, 26, PAREDE[1]); b.ret(t, 14, 60, 28, 7, PAREDE[3]); im.alpha_composite(contorno(t)); t = tela(56, 70)
    for y in range(4, 50):
        for x in range(4, 52):
            d = math.hypot(x - 28, y - 27)
            if 17 < d < 22: pt(t, x, y, FERRO[0 if x + y < 48 else 1 if x + y < 64 else 2])
    for i in range(4): a = i * math.pi / 4 + k * math.pi / 8; pau(t, 28 - 18 * math.cos(a), 27 - 18 * math.sin(a), 28 + 18 * math.cos(a), 27 + 18 * math.sin(a), 3, FERRO, 970 + i)
    elipse(t, 28, 27, 5, 5, lambda i, j, e: c("#a8643c") if i + j < 55 else c("#7a4430")); im.alpha_composite(contorno(t)); return im


def roda_nua():
    """Sem a manivela: só o eixo quadrado."""
    im = tela(56, 70); t = tela(56, 70); b.ret(t, 20, 40, 16, 26, PAREDE[2]); b.ret(t, 20, 40, 4, 26, PAREDE[1]); b.ret(t, 14, 60, 28, 7, PAREDE[3]); b.ret(t, 23, 26, 10, 15, FERRO[2]); b.ret(t, 25, 21, 6, 6, c("#a8643c")); im.alpha_composite(contorno(t)); return im


def manivela():
    im = tela(30, 26); t = tela(30, 26); pau(t, 5, 20, 20, 10, 4, FERRO, 981); pau(t, 20, 10, 26, 15, 4, FERRO, 982); b.ret(t, 3, 17, 6, 6, c("#a8643c")); im.alpha_composite(contorno(t)); return im


def alavanca(baixa=False):
    im = tela(38, 58); t = tela(38, 58); b.ret(t, 8, 42, 22, 13, PAREDE[2]); b.ret(t, 8, 42, 22, 3, PAREDE[0]); pau(t, 19, 46, 30 if baixa else 12, 32 if baixa else 12, 5, FERRO, 983); elipse(t, 30 if baixa else 12, 31 if baixa else 11, 4, 4, lambda i, j, e: c("#a8643c")); im.alpha_composite(contorno(t)); return im


def grade(aberta=False):
    """Aberta, ela desce para dentro do chão: na soleira ficam só as pontas."""
    im = tela(84, 86); t = tela(84, 86); topo = 73 if aberta else 2
    for x in range(8, 80, 11): b.ret(t, x, topo, 5, 80 - topo, FERRO[1]); b.ret(t, x, topo, 1, 80 - topo, FERRO[0])
    for y in (() if aberta else (16, 42, 66)): b.ret(t, 5, y, 74, 5, FERRO[2])
    im.alpha_composite(contorno(t)); return im


def prateleira():
    """Frascos da Morgana em fila, cada um com uma voz pequena acesa dentro. Uns já estão vazios. 118x84."""
    im = tela(118, 84); t = tela(118, 84); [pau(t, x, 80, x, 6, 6, VELHO, 990 + x) for x in (8, 109)]
    for y in (28, 52, 76): b.ret(t, 5, y, 108, 5, VELHO[1]); b.ret(t, 5, y, 108, 1, VELHO[0])
    im.alpha_composite(contorno(t)); r = random.Random(44)
    for y in (28, 52, 76):
        x = 14
        while x < 100:
            t = tela(118, 84); cheio = r.random() < .5; h = r.randrange(11, 17); b.ret(t, x, y - h, 9, h, c("#5d8a94") if not cheio else LUME[2]); b.ret(t, x + 1, y - h + 1, 2, h - 3, c("#a9d4da")); b.ret(t, x + 2, y - h - 3, 5, 3, c("#8a5c40")); im.alpha_composite(contorno(t))
            if cheio: elipse(im, x + 5, y - h / 2 + 1, 2.4, 3, lambda i, j, e: LUME[0 if e < .5 else 1])
            x += r.randrange(12, 19)
    return im


def lume(q):
    """Lamparina de fogo azul: marca por onde alguém passou antes. 26x52."""
    im = tela(26, 52); t = tela(26, 52); pau(t, 13, 49, 13, 24, 4, FERRO, 995); b.ret(t, 6, 47, 14, 3, FERRO[2]); b.ret(t, 7, 21, 12, 5, FERRO[1]); im.alpha_composite(contorno(t)); f = q / 4 * TAU
    for y in range(17):
        mw = 4.6 * (1 - y / 17) ** .7 * (1 if y > 2 else .8); dx = 1.6 * math.sin(f + y / 4) * y / 17
        for u in range(-int(mw), int(mw) + 1): pt(im, 13 + u + dx, 21 - y, LUME[0 if abs(u) < mw * .4 and y < 10 else 1 if abs(u) < mw * .8 else 2])
    return im


def espelho():
    """De frente, e inteiro: os únicos da região que não estão virados. 44x70."""
    im = tela(48, 74); t = tela(48, 74); elipse(t, 24, 36, 19, 32, lambda i, j, e: VELHO[0 if i + j < 50 else 2] if e > .76 else AGUA[2 if (int(i) + int(j)) % 19 < 4 else 3 if e < .5 else 4]); im.alpha_composite(contorno(t)); [pt(im, 15 + k, 30 - k, AGUA[0]) for k in range(9)]; [pt(im, 18 + k, 34 - k, AGUA[1]) for k in range(9)]; return im


def azular(im):
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r_, g, z_, a = p[x, y]
            if a: k = (r_ + g + z_) / 3; p[x, y] = (int(k * .62), int(k * .84), int(min(255, k * .96)), a)
    return im


PECAS = {"jangada1": lambda: jangada(176), "jangada2": lambda: jangada(268), "roda": roda, "roda_girada": lambda: roda(1), "roda_nua": roda_nua, "chao_manivela": manivela, "alavanca": alavanca, "alavanca_baixa": lambda: alavanca(True), "grade": grade, "grade_aberta": lambda: grade(True), "prateleira": prateleira, "espelho": espelho, "vazio": lambda: tela(4, 4), "barco": lambda: lg.barco_virado()[0], **{f"lume_{q}": (lambda q=q: lume(q)) for q in range(4)}}
OBJETOS = [("prateleira", 150, 442), ("lume", 462, 184), ("lume", 690, 184), ("lume", 1056, 196), ("lume", 96, 470), ("lume", 420, 440), ("lume", 1056, 520), ("lume", 724, 510), ("lume", 516, 884), ("lume", 636, 884), ("lume", 420, 1030), ("lume", 732, 1030), ("barco", 200, 300), ("barco", 960, 760), ("coluna1", 320, 760), ("coluna2", 540, 690), ("coluna3", 800, 740), ("coluna1", 640, 420), ("bau", 110, 250), ("bau", 1036, 872), ("espelho", 440, 1006), ("espelho", 512, 1000), ("espelho", 640, 1000), ("espelho", 712, 1006)]
MARCAS = [("entrada", 576, 176), ("roda1", 510, 196), ("manivela", 1010, 240), ("roda2", 270, 440), ("alavanca", 1000, 520), ("grade", *GRADE), ("mulher", 576, 1040), ("saida_camara", 576, 1092), ("prateleira", 150, 460), ("jangada1", 796, 252), ("jangada2", 570, 538), ("afogado", 330, 830), ("afogado", 600, 780), ("afogado", 880, 850), ("fantasma", 760, 640)]


def caixas():
    """Paredes e beiras, que nunca saem; a água sobre a arcada; a água sobre o chão; e as pontas das jangadas."""
    from regioes import Regiao
    z = mapa(); C, L = W // CEL, H // CEL; q = lambda i, j: (i * CEL + CEL // 2, j * CEL + CEL // 2); solido = [[False] * C for _ in range(L)]; meio = [[False] * C for _ in range(L)]; chao = [[False] * C for _ in range(L)]; alt = lambda i, j: z[q(i, j)[1]][q(i, j)[0]] if 0 <= i < C and 0 <= j < L else 0
    ponta = lambda x, y: any(j[1] <= y < j[3] and (abs(x - j[0]) < 14 or abs(x - j[2]) < 14) for j in JANGADAS.values())
    for j in range(L):
        for i in range(C):
            x, y = q(i, j); a = alt(i, j)
            if not a or face(x, y): solido[j][i] = True; continue
            if not escada(x, y) and any(alt(i + u, j + v) > a and not (escada(*q(i + u, j + v)) and v) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))) and not ponta(x, y): solido[j][i] = True; continue
            e = escada(x, y)
            if e and (x - e[0] < 6 and not alt(i - 1, j) == a or e[2] - x < 6 and not alt(i + 1, j) == e[4]): solido[j][i] = True; continue
            if a == 2: meio[j][i] = True
            if a == 1 and y < 900 and not any(na(k, x, y) for k in JANGADAS.values()): chao[j][i] = True
    f = lambda B: [dict(zip(("x", "y", "width", "height"), k)) for k in Regiao.juntar(B, CEL)]
    pontas = {n: [{"x": x - 8, "y": k[1] - 6, "width": 16, "height": k[3] - k[1] + 12} for x in (k[0], k[2])] for n, k in JANGADAS.items()}
    return {"solids": f(solido), "mid": f(meio), "floor": f(chao), "raft1": pontas["jangada1"], "raft2": pontas["jangada2"]}, solido, meio, chao


def conferir(solido, meio, chao):
    """Anda como o jogador, em cada nível da água, e confere a ordem do enigma."""
    from collections import deque
    C, L = W // CEL, H // CEL; P = {n: (x // CEL, (y + 10) // CEL) for n, x, y in MARCAS}; P["grade"] = (576 // CEL, 878 // CEL)
    def alcanca(nivel, grade_aberta, de="entrada"):
        def pode(i, j):
            x, y = i * CEL + 4, j * CEL + 4
            if not (0 <= i < C and 0 <= j < L) or solido[j][i] or nivel == 2 and meio[j][i] or nivel >= 1 and chao[j][i] or not grade_aberta and 896 <= y < 912 and 540 <= x < 612: return False
            return not any(k[1] - 6 <= y < k[3] + 6 and (abs(x - k[0]) < 8 or abs(x - k[2]) < 8) and nivel != k[4] for k in JANGADAS.values())
        v = {P[de]}; f = deque(v)
        while f:
            i, j = f.popleft()
            for u in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if u not in v and pode(*u): v.add(u); f.append(u)
        return {n for n, p in P.items() if any((p[0] + u, p[1] + w) in v for u in (-2, -1, 0, 1, 2) for w in (-1, 0, 1, 2))}
    alta, media, baixa, fim = alcanca(2, False), alcanca(1, False), alcanca(0, False), alcanca(0, True)
    assert {"roda1", "manivela"} <= alta and not {"roda2", "alavanca", "mulher", "afogado"} & alta, ("alta", alta)
    assert {"roda1", "roda2", "alavanca"} <= media and not {"manivela", "mulher", "afogado"} & media, ("média", media)
    assert {"roda1", "roda2", "afogado", "grade"} <= baixa and not {"mulher", "alavanca", "manivela"} & baixa, ("baixa", baixa)
    assert "mulher" in fim, ("fim", fim); print("porto: o enigma fecha")


def exportar(pasta, dados):
    os.makedirs(pasta, exist_ok=True); fundo().save(f"{pasta}/porto_fundo.png"); [f().save(f"{pasta}/{n}.png") for n, f in PECAS.items()]
    for n in ("coluna1", "coluna2", "coluna3", "bau", "bau_aberto"): azular(cv.PECAS[n]()).save(f"{pasta}/{n}.png") if n[:3] == "col" else cv.PECAS[n]().save(f"{pasta}/{n}.png")
    for q in range(4): agua(q, 2).save(f"{pasta}/agua_alta_{q}.png"); agua(q, 1).save(f"{pasta}/agua_media_{q}.png")
    agua(0, 0).save(f"{pasta}/agua_baixa.png"); k, *grades = caixas(); conferir(*grades); lista = lambda q: [{"name": n, "x": x, "baseY": y} for n, x, y in q]
    json.dump({"name": "porto", "width": W, "height": H, **k, "objects": lista(OBJETOS), "marks": lista(MARCAS)}, open(dados, "w"))


def previa(pasta, saida):
    s = Image.new("RGB", (W * 3 // 2, H // 2)); f = Image.open(f"{pasta}/porto_fundo.png")
    for i, n in enumerate(("agua_alta_0", "agua_media_0", "agua_baixa")):
        im = f.copy(); im.alpha_composite(Image.open(f"{pasta}/{n}.png"))
        for k, (nome, q) in enumerate(JANGADAS.items()): p = Image.open(f"{pasta}/{nome}.png"); im.alpha_composite(p, (q[0] - 4, q[1] - 2 + (0 if 2 - i == q[4] else 26)))
        for nome, x, y in sorted(OBJETOS + [("roda", 510, 196), ("roda", 270, 440), ("alavanca", 1000, 520), ("grade", 576, 904), ("chao_manivela", 1010, 240)], key=lambda o: o[2]):
            p = Image.open(f"{pasta}/{nome + ('_0' if nome == 'lume' else '')}.png"); im.alpha_composite(p, (x - p.width // 2, y - p.height + 4))
        im.alpha_composite(Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((14, 10, 66, 70)), (560, 200)); s.paste(im.convert("RGB").resize((W // 2, H // 2), Image.LANCZOS), (i * W // 2, 0))
    s.save(saida); im.convert("RGB").save(saida.replace(".png", "_1.png"))


if __name__ == "__main__":
    exportar(sys.argv[1], sys.argv[2]); previa(sys.argv[1], sys.argv[3])
