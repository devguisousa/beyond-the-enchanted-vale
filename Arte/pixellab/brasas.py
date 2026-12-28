"""Fogo na mesma língua do feitiço arcano: corpo escuro rasgado, manchas vivas na beira, lâminas de ponta fina,
rachaduras, anel tracejado e cacos quadrados. Poucos tons chapados e borda dura, sem degradê.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

c, TAU = m.base.c, 2 * math.pi
CARVAO = [c(x) for x in ("#0e0405", "#1f0807", "#380d0a", "#58160c")]
CHAMA = [c(x) for x in ("#7d180d", "#c92f12", "#f5601c", "#ff9a34", "#ffd873", "#fffbe6")]
ROCHA = [c(x) for x in ("#0e0707", "#20100e", "#3a1d17", "#5c3224")]


class Tela:
    """Junta as chamas em um mapa de calor e só depois pinta: línguas que se tocam viram um corpo só, sem risco no meio."""
    trama = .5                                                         # o ruído vale por dois pixels, para a chama não ficar serrilhada

    def __init__(s, w, h, sem=1):
        s.w, s.h, s.im, s.calor = w, h, Image.new("RGBA", (w, h), (0, 0, 0, 0)), {}; s.px = s.im.load(); s.n1, s.n2, s.n3 = (m.base.ruido(sem * 7 + k, e) for k, e in ((1, 9), (2, 4), (3, 2)))

    def ponto(s, x, y, k):
        x, y = math.floor(x), math.floor(y)
        if 0 <= x < s.w and 0 <= y < s.h:
            s.px[x, y] = k

    def vulto(s, onde, area, gasto, desl=(0, 0), beira=.62, tons=CARVAO, quente=CHAMA, vivo=1.0):
        """Mancha escura de borda rasgada. onde(x, y): 0 no centro e 1 na beira. gasto: de 0, inteira, a 1, sumida."""
        x0, y0, x1, y1 = area
        for y in range(max(0, int(y0)), min(s.h, int(y1) + 1)):
            for x in range(max(0, int(x0)), min(s.w, int(x1) + 1)):
                d = onde(x, y)
                if d >= 1.15:
                    continue
                u, v = x + desl[0], y + desl[1]; n = .6 * s.n1(u, v) + .4 * s.n2(u, v)
                if n + (1 - d) * .8 < .42 + gasto * .95:
                    continue
                k = s.n1(u + 40, v + 17) * .65 + s.n2(u, v + 60) * .35
                if d > beira and k > .60 + .3 * (1 - vivo):                # brasas presas na beira
                    s.px[x, y] = quente[0 if k < .64 else 1 if k < .70 else 2 if k < .76 else 3]
                else:
                    s.px[x, y] = tons[0 if n + (1 - d) * .8 < .50 + gasto * .95 else 1 if k < .42 else 2 if k < .60 else 3]

    def lingua(s, x, y, ang, comp, larg, curva=0., onda=0., fase=0., calor=1.0):
        """Chama de ponta fina. ang em graus, 0 para a direita e 90 para cima."""
        if comp < 3:
            return
        a, n = math.radians(ang), max(6, int(comp / 1.6)); q = comp / n
        for i in range(n + 1):
            t = i / n; r = max(.55, larg * (1 - t) ** .75 * (1 if t > .12 else .72 + 2.3 * t)); g = calor * (1 - .52 * t)
            for yy in range(int(y - r), int(y + r) + 2):
                for xx in range(int(x - r), int(x + r) + 2):
                    d = math.hypot(xx + .5 - x, yy + .5 - y) / r
                    if d < 1 and 0 <= xx < s.w and 0 <= yy < s.h:
                        v = (1 - d ** 1.6) * g
                        if v > s.calor.get((xx, yy), 0):
                            s.calor[xx, yy] = v
            b = a + math.radians(curva) * t * t * 1.4 + math.radians(onda) * math.sin(t * 5 + fase) * t; x += math.cos(b) * q; y -= math.sin(b) * q

    def pintar(s, quente=CHAMA, gasto=0., desl=(0, 0)):
        """Cinco faixas de borda dura. O ruído morde a beira, e o gasto come a chama de fora para dentro."""
        for (x, y), v in s.calor.items():
            v += (s.n3(x + desl[0], y + desl[1]) - .5) * .16 - gasto
            if v > .03:
                s.px[x, y] = quente[0 if v < .13 else 1 if v < .32 else 2 if v < .54 else 3 if v < .72 else 4 if v < .88 else 5]
        s.calor = {}

    def fogueira(s, x, y, ang, larg, alt, dentes, quente=CHAMA, tons=6, bloco=1, fundo=.34, morde=.10, desl=0, gasto=0.):
        """Uma massa de fogo com dentes no topo. Cada tom é o mesmo contorno, encolhido para dentro do anterior.

        ang: para onde o fogo aponta. dentes: (posição de -1 a 1, meia largura, altura de 0 a 1, inclinação)."""
        a = math.radians(ang); fx, fy, lx, ly = math.cos(a), -math.sin(a), math.sin(a), math.cos(a); alcance = max(larg, alt) + 6
        def dentro(u, h):
            if h < 0:                                                   # o pé é uma tigela rasa
                return (u / .92) ** 2 + (h / fundo) ** 2 < 1
            for p, w, H, inc in dentes:
                if h < H and abs(u - p - inc * (h / H) ** 1.7) < w * (1 - h / H) ** .82:
                    return True
            return False
        escalas = ((1, 1), (.90, .87), (.76, .70), (.58, .52), (.40, .34), (.22, .19))[:tons]
        for by in range(int((y - alcance) // bloco), int((y + alcance) // bloco) + 1):
            for bx in range(int((x - alcance) // bloco), int((x + alcance) // bloco) + 1):
                px, py = (bx + .5) * bloco - x, (by + .5) * bloco - y; h, u = (px * fx + py * fy) / alt, (px * lx + py * ly) / larg
                if not (-fundo - .05 < h < 1.08 and -1.25 < u < 1.25):
                    continue
                e = 1 + (s.n3(bx * bloco * s.trama, by * bloco * s.trama + desl) - .5) * morde * 2 + gasto; k = -1
                for i, (g, q) in enumerate(escalas):
                    if dentro(u * e / g, h * e / q if h > 0 else h * e / g):
                        k = i
                    else:
                        break
                if k >= 0:
                    for j in range(bloco):
                        for i in range(bloco):
                            s.ponto(bx * bloco + i, by * bloco + j, quente[k])

    def raio(s, x, y, ang, comp, sem, tom=5, ramos=2, quente=CHAMA, grosso=True):
        """Rachadura: anda em trancos e se divide."""
        r = random.Random(sem); a = math.radians(ang); falta = comp
        while falta > 0:
            p = min(falta, r.uniform(5, 11)); b = a + r.uniform(-.75, .75)
            for i in range(int(p) + 1):
                X, Y = x + math.cos(b) * i, y - math.sin(b) * i; s.ponto(X, Y, quente[tom])
                if grosso and falta > comp * .4:
                    s.ponto(X, Y + 1, quente[max(0, tom - 1)])
            x += math.cos(b) * p; y -= math.sin(b) * p; falta -= p
            if ramos and r.random() < .45 and falta > 8:
                s.raio(x, y, math.degrees(a) + r.choice((-1, 1)) * r.uniform(30, 62), falta * .55, sem * 3 + ramos, max(0, tom - 1), ramos - 1, quente, False)

    def anel(s, cx, cy, raio, achata, tom, falhas=.45, sem=1, quente=CHAMA):
        r = random.Random(sem); n = max(8, int(raio * 1.15)); giro = r.uniform(0, 1)
        for i in range(n):
            if r.random() < falhas:
                continue
            a = (i + giro) / n * TAU; x, y = cx + math.cos(a) * raio, cy + math.sin(a) * raio * achata; dx = 3 if abs(math.sin(a)) > .5 else 2
            for u in range(dx):
                for v in range(5 - dx - (dx == 2)):
                    s.ponto(x + u, y + v, quente[tom])

    def agulhas(s, cx, cy, quantas, de, ate, sem, tom=3, abre=(0, 360), achata=1., quente=CHAMA):
        r = random.Random(sem)
        for _ in range(quantas):
            a = math.radians(r.uniform(*abre)); d0 = de + r.uniform(-.2, .35) * (ate - de); d1 = d0 + r.uniform(.25, .7) * (ate - de)
            for i in range(int(d0), int(d1)):
                s.ponto(cx + math.cos(a) * i, cy - math.sin(a) * i * achata, quente[tom if i < d1 - 3 else max(0, tom - 1)])

    def caco(s, x, y, k, quente=CHAMA, tom=4):
        """Brasinhas de forma própria, como as runas do arcano: gancho, cruz, losango e quadrado."""
        for j, l in enumerate((("xx.", "x..", ".x."), ("x.x", ".x.", "x.x"), (".x.", "x.x", ".x."), ("xx", "xx"))[k % 4]):
            for i, z in enumerate(l):
                if z == "x":
                    s.ponto(x + i - 1, y + j - 1, quente[tom])


def dentes(sem, quantos=7, t=0., voltas=0, solto=1.0, gordo=1.0):
    """Dentes de alturas sorteadas, mais altos no meio. t muda a dança; voltas inteiras fecham o laço."""
    r = random.Random(sem); o = []
    for k in range(quantos):
        p = -1 + 2 * (k + .5) / quantos + r.uniform(-.07, .07); alto = (1 - .62 * abs(p) ** 1.5) * r.uniform(.62, 1); fs, v = r.uniform(0, TAU), r.choice((1, 1, 2)) * max(1, voltas); f_ = TAU * v * t + fs if voltas else t + fs
        o.append((p * .80, (r.uniform(.20, .30) * 7 / quantos + .06) * gordo, min(1, alto * (.86 + .20 * solto * math.sin(f_))), .16 * solto * math.sin(f_ * 1.0 + 1.3) + .10 * p))
    return o


def espalhar(quantos, sem, forca, cima=0.):
    """Cacos que voam: (direção x, direção y, forma, até quando vive)."""
    r = random.Random(sem); o = []
    for _ in range(quantos):
        a, v = r.uniform(0, TAU), r.uniform(.35, 1) * forca; o.append((math.cos(a) * v, math.sin(a) * v - cima * r.random(), r.randrange(4), r.uniform(.45, 1)))
    return o


# ------------------------------------------------------------------ feitiços
def explosao(quadros=18, lado=176, tam=1.0, sem=4, chao=96, tons=CARVAO, quente=CHAMA):
    """O chão se abre em carvão, seis labaredas desiguais o rasgam, e fica a brasa."""
    r = random.Random(sem); L = []; cacos = espalhar(16, sem, 86 * tam, 34 * tam); cx, cy = lado // 2, chao
    for i in range(quadros):
        t = i / (quadros - 1); T = Tela(lado, lado, sem); abre = 1 - math.exp(-i * .75); R = (15 + 35 * abre) * tam; onde = lambda x, y: math.hypot((x - cx) / R, (y - cy - 1 * tam) / (R * .78))
        T.vulto(onde, (cx - R * 1.2, cy - R * 1.3, cx + R * 1.2, cy + R * 1.1), max(0, (t - .38) / .62) ** 1.1, (i * .4, i * 1.4), .52, tons, quente, 1 - t * .6)
        if i < 9:
            f = min(1, (i + 1) / 2.4) if i < 4 else 1 - (i - 4) * .11
            if i < 7:
                T.agulhas(cx, cy, 15, 30 * tam * abre, 74 * tam * abre, sem + i // 2, 3 if i < 4 else 2, quente=quente)
            vivo = 1 - max(0, i - 3) * .10; fim = 6 if i < 3 else 5 if i < 5 else 4 if i < 7 else 3
            for x, y, a, l, h, sm, menos in ((-19, 12, 113, 17, .70, 1, 1), (21, 13, 65, 17, .62, 2, 1), (1, 14, 91, 21, 1.06, 3, 0), (-35, 16, 138, 12, .44, 4, 1), (37, 17, 40, 12, .40, 5, 1), (-9, 20, 98, 15, .52, 6, 0), (13, 21, 80, 14, .44, 7, 0)):
                T.fogueira(cx + x * tam * (.3 + .7 * abre), cy + y * tam, a, l * tam * (.55 + .45 * f) * vivo, 106 * h * tam * (.35 + .65 * f) * (.94 + .10 * math.sin(i * 1.6 + sm)), dentes(sem + sm, 3, i * .9 + sm, 0, 1.3, .92), quente, max(2, fim - menos), fundo=.14, desl=i * 3 + sm * 5, gasto=max(0, i - 5) * .10)
        if 1 <= i < 8:
            for k, a in enumerate((8, 168, 262, 318)):
                T.raio(cx, cy + 8 * tam, a + 6 * math.sin(k + i), (30 + 34 * min(1, i / 3)) * tam, sem * 10 + k + (i // 2) * 7, 5 if i < 4 else 3 if i < 6 else 2, quente=quente)
        if 1 <= i < 13:
            T.anel(cx, cy + 6 * tam, (24 + 52 * (1 - math.exp(-i * .34))) * tam, .66, 4 if i < 4 else 3 if i < 7 else 1, .30 + i * .045, sem + 1, quente)
        for k, (vx, vy, fm, vida) in enumerate(cacos):
            q = i / quadros / vida
            if 0 < i and q < 1:
                e = 1 - (1 - q) ** 2; T.caco(cx + vx * e, cy + vy * e - 8 * q * tam, fm, quente, 5 if q < .3 else 3 if q < .65 else 1)
        L.append(T.im)
    return L


def sopro(ang, n=14, lado=208):
    """Leque de labaredas que sai das páginas. ang: para baixo da horizontal, em graus."""
    L = []; o = lado // 2; r = random.Random(3); ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); em = lambda u, v: (o + u * ca - v * sa, o + u * sa + v * ca); cacos = [(r.uniform(50, 110), r.uniform(-34, 34), r.randrange(4), r.uniform(.5, 1)) for _ in range(12)]
    for i in range(n):
        T = Tela(lado, lado, 6); f = min(1, (i + 1) / 4); alc = 24 + 50 * f; ini = 0 if i < 7 else (i - 6) * 9
        def onde(x, y):
            u, v = (x - o) * ca + (y - o) * sa - 12, -(x - o) * sa + (y - o) * ca; q = math.hypot(u, v) / alc
            return 9 if u < ini * .8 or q > 1.12 else max(abs(v) / (5 + u * .46), q * .98, (1 - (u - ini * .8) / 9) if u - ini * .8 < 9 else 0)
        T.vulto(onde, (0, 0, lado, lado), max(0, (i - 6) / 7.5), (-i * 5 * ca, -i * 5 * sa), .5, vivo=1 - max(0, i - 6) * .1)
        if i < 10:
            T.agulhas(*em(12, 0), 13, 18, alc + 8, 5 + i // 2, 3 if i < 6 else 2, (-ang - 30, -ang + 30))
            for z, g, l, sm, menos in ((-21, .66, 8, 1, 1), (21, .62, 8, 2, 1), (-9, .86, 9, 3, 1), (10, .90, 9, 4, 1), (0, 1.04, 10, 5, 0)):
                T.fogueira(*em(15 + ini, z * .12), -ang + z, l * (.6 + .4 * f) * (1 - max(0, i - 6) * .10), max(9, alc * g * (.95 + .09 * math.sin(i * 1.8 + sm)) - ini), dentes(sm + 3, 3, i * 1.1 + sm, 0, 1.2, .95), tons=max(2, (6 if i < 5 else 5 if i < 7 else 4) - menos), fundo=.08, desl=-i * 3 + sm * 4, gasto=max(0, i - 6) * .08)
        if 2 <= i < 8:
            T.raio(*em(16, 0), -ang + (9 if i % 4 < 2 else -11), alc * .98, 40 + i // 2, 5 if i < 5 else 3, 1)
        for u, v, k, vida in cacos:
            q = i / n / vida
            if .1 < q < 1:
                T.caco(*em(14 + u * q ** .7, v * q), k, tom=5 if q < .4 else 3 if q < .7 else 1)
        L.append(T.im)
    return L


def muralha(fase="fica", n=12, w=144, h=128):
    """Fila de labaredas que não para. Cada uma tem o próprio compasso, em voltas inteiras."""
    r = random.Random(8); L = []; ox, chao = w // 2, 106; brasas = [(r.uniform(-52, 52), r.random(), r.randrange(4), r.uniform(46, 92)) for _ in range(15)]
    for i in range(n):
        T = Tela(w, h, 9); t = i / 12; vida = min(1, (i + 1) / n) ** .7 if fase == "nasce" else 1 - (i + 1) / (n + 1) if fase == "apaga" else 1.0
        T.vulto(lambda x, y: math.hypot((x - ox) / 64, (y - chao - 1) / 14), (4, chao - 20, w - 4, chao + 18), .04 if fase != "apaga" else .5 * (1 - vida), beira=.55)
        T.vulto(lambda x, y: max(abs(x - ox) / (60 * (.6 + .4 * vida)), (chao - y) / ((38 + 13 * math.sin(x * .13) + 7 * math.sin(x * .31 + 2)) * vida + 4)) if y < chao else 9, (6, 20, w - 6, chao), .20 + .5 * (1 - vida), (0, 0), .34)
        for x, y, l, a, sm, qt, tn in ((-24, -4, 30, 60, 21, 6, 4), (24, -5, 32, 70, 22, 6, 4), (0, -1, 26, 50, 23, 6, 5), (-34, 5, 20, 38, 24, 5, 5), (34, 5, 21, 42, 25, 5, 5), (3, 8, 24, 32, 26, 5, 6)):
            T.fogueira(ox + x, chao + y, 90, l * (.55 + .45 * vida), a * vida + 3, dentes(sm, qt, t, 1), tons=tn, fundo=.16, desl=round(t * 12) * 5 % 60, morde=.08)
        for x, z, k, alto in brasas:
            q = (z + t) % 1
            if q < vida:
                T.caco(ox + x + 5 * math.sin(TAU * (q + z)), chao - 12 - alto * q, k, tom=5 if q < .35 else 3 if q < .7 else 1)
        L.append(T.im)
    return L


def rocha(T, cx, cy, raio, giro, sem=3):
    r = random.Random(sem); lados = [r.uniform(.76, 1.1) for _ in range(9)]; veias = [(r.uniform(0, TAU), r.uniform(-.45, .45)) for _ in range(3)]
    for y in range(int(cy - raio * 1.2), int(cy + raio * 1.2) + 1):
        for x in range(int(cx - raio * 1.2), int(cx + raio * 1.2) + 1):
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy) / raio; a = (math.atan2(dy, dx) + giro) % TAU; q = a / TAU * 9; i = int(q); lim = lados[i % 9] * (1 - (q - i)) + lados[(i + 1) % 9] * (q - i)
            if d <= lim:
                u, v = math.cos(a) * d, math.sin(a) * d; veia = min(abs(math.sin(k) * u + math.cos(k) * v + o + .12 * math.sin(u * 9 + k * 5)) for k, o in veias); luz = (-dx * .5 - dy * .7) / raio + .25 * math.sin(i * 2.7)
                T.ponto(x, y, CHAMA[5 if veia < .03 else 3] if veia < .075 else CARVAO[0] if d > lim - 1.6 / raio else ROCHA[max(0, min(3, int(1.7 + luz * 2)))])


def meteoro(tam=1.0, n=21, fps=20, w=216, h=232, cai=.4, chao=164, sem=6):
    ox = w // 2; x1, z1 = 84 * tam, chao - 14; bate = round(cai * fps); raio = 14 * tam; ang = math.degrees(math.atan2(z1, x1)); L = []; r = random.Random(sem); boom = explosao(n - bate, max(w, h), 1.12 * tam, sem + 2, chao); pedras = [(r.uniform(0, TAU), r.uniform(60, 165) * tam, r.uniform(90, 230) * tam ** .5, r.choice((2, 3, 4))) for _ in range(int(16 * tam))]
    for i in range(n):
        T = Tela(w, h, sem); t = i / fps
        if i < bate:
            s = t / cai; x, y = ox + x1 * (1 - s), chao - raio * .6 - z1 * (1 - s)
            for yy in range(-18, 19):                                   # a sombra avisa onde vai cair
                for xx in range(-56, 57):
                    if math.hypot(xx / ((6 + 22 * s) * tam), yy / ((3 + 6 * s) * tam)) < 1:
                        T.ponto(ox + xx, chao + yy, (10, 5, 8, 140))
            ca, sa = math.cos(math.radians(ang)), -math.sin(math.radians(ang)); cauda = (40 + 50 * min(1, s * 3)) * tam
            def onde(px, py):
                u, v = (px - x) * ca + (py - y) * sa, -(px - x) * sa + (py - y) * ca
                return 9 if u < -raio * 1.5 else max(abs(v) / (raio * 1.5 * max(.15, 1 - max(0, u) / cauda)), u / cauda)
            T.vulto(onde, (0, 0, w, h), .10, (-i * 9 * ca, -i * 9 * sa), .42)
            T.fogueira(x, y, ang, raio * 1.45, cauda * 1.05, dentes(sem, 5, i * 1.2, 0, 1.2), fundo=raio * 1.25 / max(1, cauda), desl=i * 4)
            rocha(T, x, y, raio, t * 7, sem)
            for k in range(7):
                q = ((i * .23 + k * .31) % 1); T.caco(x + ca * cauda * q + 13 * math.sin(k * 2.4) * tam, y + sa * cauda * q + 11 * math.cos(k * 3.1) * tam, k, tom=5 if q < .4 else 3)
            L.append(T.im); continue
        q = boom[i - bate]; T.im.alpha_composite(q.crop(((q.width - w) // 2, 0, (q.width - w) // 2 + w, h))); T.px = T.im.load(); k_ = t - cai
        for a, v, z, l in pedras:                                       # lascas da pedra
            X, Y, Z = math.cos(a) * v * k_, math.sin(a) * v * k_, z * k_ - 330 * k_ * k_
            if Z > 0 and k_ > .04:
                for u in range(l):
                    for g in range(l):
                        T.ponto(ox + X + u, chao + Y * .62 - Z + g, ROCHA[3 if g == 0 else 1])
        L.append(T.im)
    return L


def fenix(ang, n=8, lado=128):
    """Cada pena é uma lâmina de fogo. O peito é branco, e a cauda, três riscos que ondulam."""
    o = lado // 2; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); em = lambda u, v: (o + u * ca - v * sa, o + u * sa + v * ca); L = []
    for i in range(n):
        t = i / n; T = Tela(lado, lado, 11); b = math.sin(TAU * t)
        def asa(ombro, bate, tam, calor):
            for k in range(7):                                          # da pena mais aberta à mais recolhida
                q = k / 6; abre = bate * (76 - 40 * q) + (1 - abs(bate)) * 10; T.lingua(*em(ombro - q * 11, -bate * 3), -ang + 180 - abre - 14 * q * (1 if bate > 0 else -1) * .5, (45 - 19 * q) * tam, (5.2 - 1.6 * q) * tam, -26 * bate, 6, k, calor * (1 - .08 * q))
        asa(8, math.sin(TAU * t + .5), .80, .62); T.pintar(desl=(i * 5, 0))
        for k in (-1, 0, 1):                                            # fitas da cauda
            for j in range(46):
                s = j / 45; u, v = -13 - 41 * s, k * 9 * s + 6.5 * s * math.sin(TAU * (t - s * .9) + k * 1.4); x, y = em(u, v); q = 4 if s < .35 else 3 if s < .65 else 2
                T.ponto(x, y, CHAMA[q]); T.ponto(x, y + 1, CHAMA[max(0, q - 2)])
                if j == 45:
                    T.caco(x, y, 2, tom=5)
        T.lingua(*em(-20, 0), -ang, 48, 7.4, 0, 0, 0, 1.2); T.lingua(*em(6, 0), -ang + 180, 32, 6.4, 0, 8, i, 1.0); asa(6, b, 1.0, 1.06); T.pintar(desl=(i * 5, 3))
        for u, v, k in ((17, -4.5, 4), (15, -7, 3), (13, -9, 2), (18, -6, 3)):   # crista
            T.ponto(*em(u, v), CHAMA[k])
        T.ponto(*em(17, -1), CARVAO[0]); r = random.Random(5)
        for k in range(9):                                              # brasas que ficam para trás
            q = (r.random() + t) % 1; u, v = -8 - 48 * q, r.uniform(-20, 20) * (.5 + q); T.caco(*em(u, v), k, tom=4 if q < .4 else 2 if q < .75 else 0) if k % 3 else T.ponto(*em(u, v), CHAMA[4])
        L.append(T.im)
    return L


def clarao(n=7, lado=96):
    L = []; o = lado // 2; r = random.Random(2); cacos = espalhar(9, 4, 38, 8)
    for i in range(n):
        T = Tela(lado, lado, 3); R = 8 + 12 * (1 - math.exp(-i)); T.vulto(lambda x, y: math.hypot(x - o, y - o) / R, (o - 26, o - 26, o + 26, o + 26), i / n * .9, (0, i * 2), .45)
        if i < 5:
            T.agulhas(o, o, 8, 8, 30, i // 2 + 1, 3 if i < 3 else 2)
            for x, a, l, h, sm in ((-7, 118, 7, .62, 1), (7, 60, 7, .56, 2), (0, 90, 9, 1.0, 3)):
                T.fogueira(o + x, o + 9, a, l, (19 + 21 * min(1, i / 2)) * h, dentes(sm + 6, 3, i * 1.2 + sm, 0, 1.2, .95), tons=6 if i < 2 else 5 if i < 3 else 4, fundo=.16, desl=i * 2 + sm, gasto=max(0, i - 2) * .12)
        for vx, vy, k, vida in cacos:
            q = i / n / vida
            if 0 < i and q < 1:
                T.caco(o + vx * q ** .6, o + vy * q ** .6, k, tom=5 if q < .4 else 2)
        L.append(T.im)
    return L


def rastro(n=7, lado=32):
    L = []
    for i in range(n):
        T = Tela(lado, lado, 5); o = 16; g = 1 - i / n; T.vulto(lambda x, y: math.hypot(x - o, y - o) / 7, (6, 6, 26, 26), i / n * .85, (0, i * 2), .3)
        if i < 4:
            T.fogueira(o, o + 4 - i, 90, 5.5 * g + 1, 11 * g + 3, dentes(3, 3, i, 0, 1), tons=5 - i, desl=i)
        if i > 0:
            T.caco(o + 3 + i * .7, o - 2 - i, 3, tom=4 if i < 4 else 2); T.caco(o - 5 - i * .5, o - i * .7, 1, tom=3 if i < 4 else 1) if i < 6 else None
        L.append(T.im)
    return L


if __name__ == "__main__":
    import fluidos
    for nome, L in (("explosao", explosao()), ("sopro", sopro(0)), ("sopro45", sopro(45)), ("muralha", muralha()), ("meteoro", meteoro()), ("fenix", fenix(0)), ("fenix45", fenix(45)), ("clarao", clarao()), ("rastro", rastro())):
        fluidos.folha([L], f"{sys.argv[1]}/b_{nome}.png", 2, 8); print(nome, len(L), L[0].size)
