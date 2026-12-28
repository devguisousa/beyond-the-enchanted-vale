"""Subida de nível: o Vale reconhece o protagonista.

Dois ramos de luz brotam do chão, sobem em espiral em volta do corpo e abrem folhas. Acima da cabeça, estouram,
e as folhas caem devagar. São duas camadas, uma atrás e outra na frente, para o corpo ficar sempre à vista.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import brasas as br  # noqa: E402
import grao  # noqa: E402

c, TAU = br.c, br.TAU
OURO = [c(x) for x in ("#3b1c10", "#7d4216", "#c27a24", "#f0b044", "#ffe08a", "#fffbe2")]
FOLHA = [c(x) for x in ("#22381c", "#4f7a2c", "#93b83e", "#dbe57a", "#fbffcf")]
LINHA = c("#24110f")
W, H, CX, PE, N, FPS = 144, 176, 72, 132, 30, 17                     # PE: a linha dos pés, de cima para baixo
BATE = 14                                                            # quadro em que os ramos chegam ao alto
ALTO = 84                                                            # até onde sobem, em pixels
# cada ramo: fase, voltas, largura no pé e no alto, atraso e o lado para onde gira
# na altura do rosto, os dois passam por trás
RAMOS = ((-.15, 1.22, 31, 17, 0, 1), (.35, 1.04, 27, 21, 2, -1))


def suave(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def ramo(q, r):
    """Um ponto do ramo, com q de 0 no chão a 1 na ponta. Devolve x, y e a profundidade (positivo: na frente)."""
    fase, voltas, pe, alto, _, lado = r; a = fase + voltas * TAU * q; R = pe + (alto - pe) * q + 2.2 * math.sin(q * 9 + fase); return CX + lado * R * math.cos(a), PE - 2 - ALTO * q ** .92 + R * .30 * math.sin(a), math.sin(a)


def folha(T, x, y, ang, tam, tons, tom=2):
    """Folha pontuda, com metade clara e metade escura."""
    a = math.radians(ang); dx, dy = math.cos(a), -math.sin(a)
    for i in range(int(tam * 2) + 1):
        u = i / 2; w = (.35 + tam * .27 * math.sin(math.pi * min(1, (u + .6) / (tam + .8)) ** .75)) * min(1, tam / 5)
        for j in range(-7, 8):
            v = j / 2
            if abs(v) <= w:
                T.ponto(x + dx * u - dy * v, y + dy * u + dx * v, tons[max(0, min(len(tons) - 1, tom + (1 if v < 0 else 0) - (1 if v > w - .8 and tam > 4 else 0)))])


def aro(T, raio, tom, falha, sem, grosso=2, giro=0.):
    """Anel no chão, gasto em pedaços."""
    r = random.Random(sem); cortes = [(r.uniform(0, TAU), r.uniform(.12, .5) * falha * 2) for _ in range(7)]; n = int(raio * 7)
    for i in range(n):
        a = i / n * TAU; b = (a + giro) % TAU
        if any((b - q) % TAU < w for q, w in cortes):
            continue
        for g in range(grosso):
            T.ponto(CX + math.cos(a) * (raio - g), PE + math.sin(a) * (raio - g) * .44, OURO[max(0, tom - g)])


def quadros():
    """Devolve as camadas de trás e da frente."""
    r = random.Random(12); atras, frente = [], []
    brotos = [(k, q, r.choice((-1, 1)), r.uniform(7, 11), r.random() < .4) for k in range(2) for q in (.07, .15, .24, .32, .41, .49, .58, .66, .75, .84, .92)]
    voa = [(r.uniform(0, TAU), r.uniform(20, 52), r.uniform(-14, 30), r.uniform(6, 9), r.uniform(0, TAU), r.random() < .45, r.uniform(.7, 1)) for _ in range(15)]
    fag = [(r.uniform(-34, 34), r.random(), r.uniform(40, 96), r.randrange(4)) for _ in range(16)]
    cap = [(r.uniform(0, TAU), r.uniform(.5, 1.08), r.uniform(4, 9)) for _ in range(17)]
    for i in range(N):
        T, F, raios = br.Tela(W, H, 3), br.Tela(W, H, 4), br.Tela(W, H, 5); apos = (i - BATE) / (N - BATE)
        # chão: um aro abre no começo, outro no estouro, e o capim de luz se levanta entre eles
        if i < 11:
            aro(T, 7 + 27 * (1 - math.exp(-i * .42)), 5 if i < 4 else 4 if i < 7 else 2, .25 + i * .06, 2)
        if i >= BATE:
            k = i - BATE; aro(T, 14 + 44 * (1 - math.exp(-k * .30)), 5 if k < 3 else 4 if k < 6 else 3 if k < 9 else 1, .2 + k * .06, 5, 3 if k < 5 else 2 if k < 9 else 1) if k < 13 else None
        for a, d, h in cap:
            x, y = CX + math.cos(a) * 30 * d, PE + math.sin(a) * 13 * d; q = suave((i - 2 - d * 4) / 5) * (1 - suave((i - 17 - d * 4) / 7)); t = F if math.sin(a) > .1 else T
            for j in range(int(h * q)):
                f = j / h; t.ponto(x + 2.4 * f * f * math.cos(a) + .8 * math.sin(i * .5 + a), y - j, OURO[2 if f < .3 else 3 if f < .7 else 5])
        # os ramos: a ponta sobe, e depois do estouro eles se desfazem de baixo para cima
        for k, ram in enumerate(RAMOS):
            ponta = suave((i + 1 - ram[4]) / (BATE - ram[4])) ; some = suave((i - BATE - 1) / 10) * 1.05; n = 190
            for z in range(n):
                q = z / n
                if not some < q < ponta:
                    continue
                x, y, f = ramo(q, ram); perto = max(0, 1 - (ponta - q) * 7) if i < BATE + 1 else 0; gasto = max(0, 1 - (q - some) * 8) if some else 0
                if gasto > .35 and r.random() < gasto * .55:
                    continue
                t = F if f > 0 else T; w = (1.5 - .7 * q) * min(1, (ponta - q) * 14 + .35); base = 3 if f > 0 else 2
                for u in range(-2, 3):
                    for v in range(-2, 3):
                        d = math.hypot(u, v)
                        if d <= w:
                            t.ponto(x + u, y + v, OURO[min(5, base + (1 if v < 0 or u < 0 and v == 0 else 0) + (2 if perto > .3 else 0))])
        for k, q, lado, tam, verde in brotos:
            ram = RAMOS[k]; ponta = suave((i + 1 - ram[4]) / (BATE - ram[4])); some = suave((i - BATE - 1) / 10) * 1.05
            if not some < q < ponta:
                continue
            x, y, f = ramo(q, ram); x2, y2, _ = ramo(min(1, q + .02), ram); ang = math.degrees(math.atan2(y - y2, x2 - x)) + 52 * lado; abre = suave((ponta - q) * 6)
            folha(F if f > 0 else T, x, y, ang + 6 * math.sin(i * .4 + q * 9), tam * abre, FOLHA if verde else OURO[1:], (2 if f > 0 else 1) + (abre < .8))
        # o estouro acima da cabeça
        if BATE <= i < BATE + 7:
            k = i - BATE; y = PE - ALTO - 2
            raios.agulhas(CX, y, 17, 10 + k * 6, 36 + k * 7, 3 + k // 2, 5 if k < 3 else 4 if k < 5 else 3, quente=OURO)
            R = (5, 13, 16, 13, 9, 6, 3)[k]
            for a in range(8):                                        # estrela de oito pontas desiguais
                for d in range(int(R * (1.8 if a % 4 == 2 else 1.3 if a % 4 == 0 else .75))):
                    b = a * TAU / 8; g = 3 if d < R * .3 else 2 if d < R * .55 else 1 if d < R else 0
                    for u in range(-g, g + 1):
                        T.ponto(CX + math.cos(b) * d - math.sin(b) * u, y - math.sin(b) * d - math.cos(b) * u, OURO[5 if d < R else 4])
        if i >= BATE:                                                 # folhas que voam e descem balançando
            for a, d, z, tam, fs, verde, vida in voa:
                q = apos / vida
                if q >= 1:
                    continue
                e = 1 - (1 - q) ** 3; x = CX + math.cos(a) * d * e + 5 * math.sin(fs + q * 7) * q; y = PE - ALTO + math.sin(a) * d * .55 * e - 10 * e + 58 * q * q + z * .2 * q
                folha(F if math.sin(a) > 0 else T, x, y, math.degrees(fs) + 150 * math.sin(fs + q * 5), tam * (1 if q < .75 else (1 - q) * 4), FOLHA if verde else OURO[1:], 3 if q < .25 else 2)
        for x, z, alto, k in fag:                                     # centelhas que sobem o tempo todo
            q = (i / N * 1.5 - z * .6)
            if 0 < q < 1:
                xx, yy = CX + x * (1 - .35 * q) + 2 * math.sin(q * 9 + z * 6), PE - 4 - alto * q; T.ponto(xx, yy, OURO[5 if q < .4 else 4 if q < .7 else 2]); (T.ponto(xx, yy + 1, OURO[3]), T.ponto(xx, yy + 2, OURO[2])) if k < 2 and q < .7 else None
        raios.im.alpha_composite(grao.contornar(T.im, LINHA)); atras.append(raios.im); frente.append(grao.contornar(F.im, LINHA))
    return atras, frente


def faixa():
    """A faixa que anuncia o nível: papel do caderno, com um ramo de louro de cada lado. Nenhum é espelho do outro. 236x62."""
    import interface
    im = Image.new("RGBA", (236, 62), (0, 0, 0, 0)); interface.folha_de_papel(im, 34, 6, 168, 50, 51); T = br.Tela(236, 62, 8)
    for lado, x0, r in ((-1, 34, random.Random(3)), (1, 202, random.Random(8))):
        P = []
        for i in range(61):                                             # o ramo abraça a ponta do papel, de baixo para cima
            q = i / 60; a = math.radians(-62 + 128 * q); P.append((x0 + lado * (20 * math.cos(a) - 6 + 1.4 * math.sin(q * 7 + lado)), 31 - math.sin(a) * 27))
        for x, y in P:
            for u in (0, 1):
                T.ponto(x + u, y, OURO[2 if u else 3])
        for i in range(4, 61, 8):
            for s in (-1, 1):
                x, y = P[i]; x2, y2 = P[min(60, i + 2)]; ang = math.degrees(math.atan2(y - y2, x2 - x)) if i < 59 else 90; folha(T, x, y, ang + s * r.uniform(38, 62), r.uniform(7.5, 10.5) * (1 - .25 * i / 60), OURO[1:] if (i // 8 + (s > 0)) % 3 else FOLHA, 2)
    im.alpha_composite(grao.contornar(T.im, LINHA)); return im
