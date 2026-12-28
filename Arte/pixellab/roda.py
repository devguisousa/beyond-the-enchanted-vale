"""Feitiços que só existem na roda: espinhos de pedra, casca de árvore, passo de névoa, seiva morna, roda de sálvia
e sono emprestado. Tudo no pixel do jogo, em tons chapados e com contorno escuro (grao.py).

O que envolve o corpo sai em duas camadas, atrás e na frente, e deixa o rosto livre.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import brasas as br  # noqa: E402
import grao  # noqa: E402
import nivel  # noqa: E402
from nivel import folha, suave  # noqa: E402

c, TAU = br.c, br.TAU
PEDRA = [c(x) for x in ("#1b1824", "#35313f", "#565060", "#7f7678", "#aea394", "#ded2b4")]
MUSGO = [c(x) for x in ("#2c3a24", "#4c6234", "#7a8f48", "#aebf6a")]
CASCA = [c(x) for x in ("#21130f", "#452a20", "#6b4430", "#956644", "#c39664", "#e8c690")]
NEVOA = [c(x) for x in ("#2a2a42", "#50547a", "#858cb0", "#bcc3da", "#e6e9f3", "#ffffff")]
SEIVA = [c(x) for x in ("#331406", "#86400e", "#cf7a1a", "#f6b23c", "#ffe08a", "#fffbe2")]
SALVIA = [c(x) for x in ("#182a22", "#35563f", "#668e62", "#a2c088", "#dbecb2")]
FLOR = [c(x) for x in ("#4b3470", "#8463b8", "#bb9ce6", "#efe2ff")]
SONO = [c(x) for x in ("#0b1030", "#1d2a5e", "#3c549a", "#7f9ad6", "#c8d8f6", "#fffdf0")]


def pintar(T, linha):
    return grao.contornar(T.im, linha[:3])


# ------------------------------------------------------------------ espinhos de pedra
PE_ESP = 60                                                          # a linha do chão, de cima para baixo


def lamina(T, x, y, alto, larg, torto, sem, musgo):
    """Lasca de rocha: face clara à esquerda, sombra à direita e a ponta quebrada."""
    r = random.Random(sem); quebra = r.uniform(.90, .97); veio = r.uniform(-.2, .3); n = max(1, int(alto))
    for j in range(n):
        f = j / alto; w = larg * (1 - f) ** .72 * (1 + .10 * math.sin(f * 11 + sem)); cx = x + torto * f * f * alto
        if f > quebra:
            w *= .6
        for i in range(int(-w - 1), int(w + 2)):
            u = i / max(.6, w)
            if abs(u) > 1:
                continue
            tom = 4 if u < -.35 else 3 if u < veio + .10 * math.sin(f * 14) else 2 if u < .62 else 1
            if f > .72 and u < .2:
                tom = 5
            if (int(f * 9 + u * 1.4 + sem) % 5) == 0 and T.n3(cx + i, y - j) > .62:
                tom -= 1
            k = PEDRA[max(1, tom)]
            if musgo and f < .34 and T.n2(cx + i + 9, y - j) > .5 + f:
                k = MUSGO[2 if u < 0 else 1]
            T.ponto(cx + i, y - j, k)


def espinhos():
    """Três desenhos de espinho, 14 quadros cada: o chão estufa, a pedra rasga, fica e se desfaz em cacos."""
    L = []
    for v in range(3):
        r = random.Random(70 + v); pedras = [(0, 0, (46, 40, 50)[v], (7, 8, 6.4)[v], (.05, -.10, .14)[v], 0)] + [(s * r.uniform(8, 12), r.uniform(-1, 4), r.uniform(17, 29), r.uniform(4, 5.6), s * r.uniform(.18, .36), k + 1) for k, s in enumerate((-1, 1))] + [((-1) ** v * r.uniform(3, 6), 6, r.uniform(9, 14), 3.4, (-1) ** v * .3, 3)]
        voa = [(r.uniform(-30, 30), r.uniform(18, 52), r.uniform(-3, 6), r.choice((2, 2, 3))) for _ in range(12)]; cai = [(r.uniform(-15, 15), r.uniform(4, 40), r.choice((2, 3, 3, 4)), r.uniform(-12, 12)) for _ in range(16)]
        for i in range(14):
            T = br.Tela(80, 80, 20 + v); cx = 40; sobe = (.12, .62, 1.10, 1.02, 1, 1, 1, 1, 1)[i] if i < 9 else 0
            R = 9 + 9 * min(1, i / 2); fim = max(0, i - 8) / 5.5                 # terra revirada em volta
            T.vulto(lambda x, y: math.hypot((x - cx) / (R + 4), (y - PE_ESP - 1) / (R * .42 + 1)), (8, PE_ESP - 14, 72, PE_ESP + 14), .06 + .75 * fim, (0, 0), 2, [c("#231a1c"), c("#392a28"), c("#533d33"), c("#6d5342")])
            if i < 9:
                for x, y, alto, larg, torto, k in sorted(pedras, key=lambda q: q[1]):
                    s = sobe * (1 if k == 0 else min(1, sobe * (1.1 - .12 * k))); lamina(T, cx + x * min(1, .5 + sobe * .5), PE_ESP + y, alto * s, larg * min(1, .5 + .5 * s), torto, 30 + v * 5 + k, k != 2)
            else:
                q = (i - 8) / 5.5
                for x, h, tam, dx in cai:
                    y = h * (1 - q * q * 1.25)
                    if y > -2 and tam * (1 - q * .5) >= 1:
                        t = max(1, round(tam * (1 - q * .45)))
                        for a in range(t):
                            for b in range(t):
                                T.ponto(cx + x + dx * q + a, PE_ESP - y + b, PEDRA[4 if a + b == 0 else 3 if b == 0 or a == 0 else 2])
            if 1 <= i < 8:
                for x, h, y, tam in voa:
                    q = (i - .5) / 7; z = h * 4 * q * (1 - q)
                    for a in range(tam):
                        for b in range(tam):
                            T.ponto(cx + x * q + a, PE_ESP + y - z + b, PEDRA[4 if b == 0 else 2])
            L.append(pintar(T, PEDRA[0]))
    return L


# ------------------------------------------------------------------ casca de árvore
LADO, PE = 96, 80


def placa(T, x, y, giro, sem, luz):
    """Pedaço de casca, comprido e curvo. giro: -1 a 1, o quanto está de perfil. luz: 1 na frente, 0 atrás."""
    r = random.Random(sem); alto = 15 + sem % 3 * 2; larg = 2.2 + 5.2 * (1 - abs(giro)); borda = [r.uniform(-1.2, 1.2) for _ in range(40)]
    for j in range(-alto, alto + 1):
        f = j / alto; w = larg * (1 - abs(f) ** 3.2) ** .5 + borda[j + alto] * .5; cur = 2.6 * giro * (1 - f * f)
        for i in range(int(-w), int(w) + 1):
            sulco = math.sin(i * 1.9 + 1.3 * math.sin(j * .33 + sem)) > .45; u = i / max(1, w); tom = 3 + (1 if u * (1 if giro <= 0 else -1) > .3 else 0) - (2 if sulco else 0) - (0 if luz else 1)
            if abs(i) >= w - 1 and u > 0:
                tom -= 1
            T.ponto(x + i + cur, y + j, CASCA[max(1, min(5, tom))])
    for k in range(2):
        s = -1 if (sem + k) % 2 else 1; folha(T, x + cur + s * larg * .6, y - alto * (.5 - .8 * k), 60 + 40 * s + k * 90 * s, 6 - k, MUSGO, 2 if luz else 1)


def casca(n=24):
    """Uma, duas e três placas que giram em volta do corpo: quantas pancadas ainda aguenta. Camadas de trás e da frente."""
    atras, frente = [], []
    for quantas in (1, 2, 3):
        for i in range(n):
            T, F = br.Tela(LADO, LADO, 31), br.Tela(LADO, LADO, 32); t = i / n
            for k in range(quantas):
                a = TAU * t + k * TAU / 3 + (.25 if k == 1 else 0); s = math.sin(a); x, y = LADO / 2 + 25 * math.cos(a), PE - 19 + 7 * s + (k - 1) * 3 + 1.5 * math.sin(TAU * t * 2 + k * 2); placa(F if s > 0 else T, x, y, math.cos(a), 41 + k, s > 0)
            atras.append(pintar(T, CASCA[0])); frente.append(pintar(F, CASCA[0]))
    return atras, frente


def lascas(n=11):
    """Uma placa que se parte."""
    r = random.Random(6); P = [(r.uniform(0, TAU), r.uniform(16, 42), r.uniform(4, 11), r.uniform(0, 180), r.uniform(-90, 90), r.random() < .3) for _ in range(15)]; L = []
    for i in range(n):
        T = br.Tela(LADO, LADO, 33); q = (i + 1) / n; e = 1 - (1 - q) ** 2.2
        for a, d, tam, g, v, verde in P:
            x, y = LADO / 2 + math.cos(a) * d * e, PE - 22 + math.sin(a) * d * .7 * e + 26 * q * q; t = tam * (1 if q < .6 else (1 - q) * 2.5); b = math.radians(g + v * q * 2)
            if verde:
                folha(T, x, y, g + v * q * 3, t, MUSGO, 2); continue
            for j in range(int(t * 2)):
                for w in (0, 1, 2):
                    if w * 2.4 < t * .55:
                        T.ponto(x + math.cos(b) * j * .5 - math.sin(b) * w, y - math.sin(b) * j * .5 - math.cos(b) * w, CASCA[4 - w])
        L.append(pintar(T, CASCA[0]))
    return L


# ------------------------------------------------------------------ passo de névoa
def nevoa(n=13):
    """Rolos de névoa que se abrem de onde o corpo estava e se rasgam."""
    r = random.Random(17); B = [(r.uniform(-9, 9), r.uniform(-30, 6), r.uniform(-20, 20), r.uniform(-12, 5), r.uniform(6, 11), r.uniform(0, .28)) for _ in range(17)]; L = []
    for i in range(n):
        T = br.Tela(LADO, LADO, 34); q = i / (n - 1); alt = {}
        for x, y, dx, dy, R, ini in B:
            v = max(0, (q - ini) / (1 - ini)); e = 1 - (1 - v) ** 2; rr = R * (.55 + .75 * min(1, v * 2.6)) * (1 - max(0, v - .45) * 1.25)
            if rr < 1 or q < ini * .6:
                continue
            cx, cy = LADO / 2 + x + dx * e, PE - 14 + y * .9 + dy * e
            for yy in range(int(cy - rr), int(cy + rr) + 1):
                for xx in range(int(cx - rr), int(cx + rr) + 1):
                    d = math.hypot(xx - cx, (yy - cy) * 1.12) / rr
                    if d < 1:
                        z = (1 - d * d) ** .5; h = z * rr - (yy - cy) * .55 - (xx - cx) * .3
                        if h > alt.get((xx, yy), (-99, 0))[0]:
                            alt[xx, yy] = (h, z)
        for (x, y), (h, z) in alt.items():
            m = T.n1(x + i * 1.5, y + i * 2) * .6 + T.n2(x, y + i) * .4
            if m < max(0, q - .38) * 1.25:
                continue
            k = h / 11 + (m - .5) * .5; T.ponto(x, y, NEVOA[1 if k < .10 else 2 if k < .42 else 3 if k < .80 else 4 if k < 1.15 else 5])
        L.append(pintar(T, NEVOA[0]))
    return L


# ------------------------------------------------------------------ seiva morna
def gota(T, x, y, tam):
    """Gota de âmbar, com brilho."""
    for j in range(int(-tam * 1.7), int(tam) + 1):
        w = tam * (1 - (j / tam) ** 2) ** .5 if j >= 0 else tam * (1 + j / (tam * 1.75)) ** .8
        for i in range(int(-w), int(w) + 1):
            T.ponto(x + i, y + j, SEIVA[2 if i > w * .35 or j > tam * .5 else 3 if i > -w * .3 else 4])
    if tam >= 2:
        T.ponto(x - 1, y - 1, SEIVA[5])


def seiva(n=20):
    """Em laço: gotas de seiva sobem devagar em volta do corpo, e uma poça morna pulsa nos pés."""
    r = random.Random(23); G = [(r.uniform(0, TAU), k / 11 + r.uniform(-.03, .03), r.uniform(1.4, 3.4), r.uniform(17, 24), r.choice((-1, 1))) for k in range(11)]; atras, frente = [], []
    for i in range(n):
        T, F = br.Tela(LADO, LADO, 35), br.Tela(LADO, LADO, 36); t = i / n
        for x in range(LADO):                                           # poça, em anéis tortos
            for y in range(PE - 12, PE + 13):
                d = math.hypot((x - LADO / 2) / 23, (y - PE - 1) / 9.5) + .10 * math.sin(math.atan2(y - PE, x - LADO / 2) * 3 + 1) + (T.n1(x, y) - .5) * .22
                if d < 1:
                    o = (d * 2 - t * 2) % 1; T.ponto(x, y, SEIVA[1 if d > .86 else 3 if o < .20 else 2])
        for a, z, tam, R, s in G:
            q = (z + t) % 1; b = a + s * q * 2.6; x, y = LADO / 2 + R * (1 - .2 * q) * math.cos(b), PE - 3 - 52 * q + 5 * math.sin(b); m = tam * min(1, q * 6) * min(1, (1 - q) * 4)
            if m >= .9:
                gota(F if math.sin(b) > 0 else T, x, y, m)
        atras.append(pintar(T, SEIVA[0])); frente.append(pintar(F, SEIVA[0]))
    return atras, frente


# ------------------------------------------------------------------ roda de sálvia
RW, RH, RPE = 144, 96, 56


def salvia(fase="fica", n=16):
    """Coroa de sálvia deitada no chão, com florzinhas roxas. nasce: as folhas correm em volta. apaga: secam."""
    r = random.Random(29); P = [(k / 46 * TAU + r.uniform(-.05, .05), r.uniform(.93, 1.05), r.uniform(8, 12.5), r.uniform(26, 58) * (1 if k % 2 else -1), r.random()) for k in range(46)]; flores = [(r.uniform(0, TAU), r.uniform(.90, 1.06), r.uniform(0, 1)) for _ in range(11)]; soltas = [(r.uniform(0, TAU), r.uniform(.2, .8), r.random(), r.uniform(4, 6.5)) for _ in range(9)]; L = []
    for i in range(n):
        T = br.Tela(RW, RH, 37); t = i / n; cresce = (i + 1) / n if fase == "nasce" else 1; seca = (i + 1) / (n + 1) if fase == "apaga" else 0
        for x in range(RW):                                             # luz verde no chão, só em pontos
            for y in range(RH):
                d = math.hypot((x - RW / 2) / 56, (y - RPE) / 30)
                if d < .88 * cresce and T.n1(x, y) * .6 + T.n2(x, y) * .4 > .70 + .05 * math.sin(TAU * t + x * .1) + seca * .3 - .10 * d:
                    T.ponto(x, y, SALVIA[2] if (x + y) % 2 else SALVIA[3])
        for a, d, tam, inc, z in sorted(P, key=lambda q: math.sin(q[0])):
            if a / TAU > cresce * 1.05 or z < seca * 1.1:
                continue
            x, y = RW / 2 + math.cos(a) * 58 * d, RPE + math.sin(a) * 31 * d; ang = math.degrees(math.atan2(-math.cos(a) * 31, -math.sin(a) * 58)) + inc + 5 * math.sin(TAU * t + z * 6)
            folha(T, x, y, ang, tam * min(1, (cresce * 1.05 - a / TAU) * 9 + .3) * (1 - seca * .5), SALVIA[1:], 1 + (math.sin(a) < 0) - (seca > .5))
        for a, d, z in flores:
            if a / TAU > cresce or z < seca:
                continue
            x, y = RW / 2 + math.cos(a) * 57 * d, RPE + math.sin(a) * 30 * d - 3; vivo = math.sin(TAU * (t + z)) > .3
            for u, v, k in ((0, -2, 2), (-2, 0, 1), (2, 0, 1), (0, 2, 1), (-1, -1, 2), (1, -1, 2), (-1, 1, 1), (1, 1, 1), (0, -1, 2), (-1, 0, 2), (1, 0, 2), (0, 1, 2), (0, 0, 3)):
                T.ponto(x + u, y + v, FLOR[min(3, k + vivo)])
        for a, d, z, tam in soltas:                                     # folhas que sobem de dentro da roda
            q = (z + t) % 1
            if cresce > .7 and not seca:
                x, y = RW / 2 + math.cos(a) * 50 * d + 4 * math.sin(TAU * q + z * 9), RPE + math.sin(a) * 26 * d - 34 * q; folha(T, x, y, 200 * q + a * 57, tam * min(1, q * 6, (1 - q) * 5), SALVIA[1:], 2)
        L.append(pintar(T, SALVIA[0]))
    return L


# ------------------------------------------------------------------ sono emprestado
def sono(n=22):
    """Uma lua minguante desce sobre a cabeça e fecha como uma pálpebra. O pó dela cai em volta."""
    r = random.Random(37); po = [(r.uniform(-30, 30), r.uniform(0, .6), r.uniform(24, 60), r.randrange(3)) for _ in range(26)]; L = []
    for i in range(n):
        T = br.Tela(LADO, 112, 38); q = i / (n - 1); y0 = 18 + 14 * suave(q * 1.8); R = 13 * min(1, (i + 1) / 4) * (1 if q < .8 else (1 - q) * 5); fecha = suave((q - .35) / .4)
        for y in range(int(y0 - R - 1), int(y0 + R + 2)):
            for x in range(int(LADO / 2 - R - 1), int(LADO / 2 + R + 2)):
                u, v = (x - LADO / 2) / max(1, R), (y - y0) / max(1, R)
                if u * u + v * v < 1 and math.hypot(u - .42, v + .30) > .92 - .5 * fecha * (v < .1) * 0:
                    T.ponto(x, y, SONO[5 if u + v < -.35 else 4 if T.n2(x, y) > .4 else 3])
        for x, ini, d, k in po:
            f = (q - ini) / .5
            if 0 < f < 1:
                a, b = LADO / 2 + x * (.4 + .6 * f) + 2 * math.sin(f * 6 + x), y0 + 8 + d * f; tom = 5 if f < .3 else 4 if f < .65 else 3; T.ponto(a, b, SONO[tom])
                if k == 0 and f < .7:
                    [T.ponto(a + u, b + v, SONO[tom - 1]) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        L.append(pintar(T, SONO[0]))
    return L


def todas():
    o = {"espinho": espinhos(), "lascas": lascas(), "nevoa": nevoa(), "salvia_nasce": salvia("nasce", 9), "salvia": salvia(), "salvia_apaga": salvia("apaga", 7), "sono": sono()}
    o["casca_atras"], o["casca_frente"] = casca(); o["seiva_atras"], o["seiva_frente"] = seiva(); return o
