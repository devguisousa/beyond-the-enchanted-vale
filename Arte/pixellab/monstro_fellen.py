"""Fellen sem rosto emprestado: máscara de porcelana, cabelo prateado que arrasta no chão, chifres negros, couraça com pedras vermelhas e quatro asas.

De frente e flutuando, a partir da referência do diretor (30/12/2026). Na pele das asas estão os rostos que ela pegou. Célula 200x176.
"""
import math

import corpo as k
import corpo_efeitos as fx
from corpo import Cena, Escala, TAU, junta, muda
from PIL import Image

W, H, CHAO, CX = 200, 176, 168, 100
MASCARA = Escala(("#f4f7fa", "#d3dbe6", "#a9b4c6", "#7a86a2", "#4c5674"), "#0a0912", "#ffffff")
CABELO = Escala(("#f6f0d8", "#d6d3cc", "#a8a9b4", "#777a94", "#4d4f6a", "#33344a"), "#0d0b16", "#fffbe8")
COURO = Escala(("#667280", "#454f5b", "#2f3741", "#20262f", "#151920"), "#07070c", "#8fa0b4")
PRATA = Escala(("#eef1f5", "#b9bfcd", "#868da3", "#5a6079", "#3a3e54"), "#0a0912", "#ffffff")
CHIFRE = Escala(("#6e6078", "#443a4e", "#2a2333", "#17131e"), "#050408", "#a898b8")
GEMA = Escala(("#ff9a78", "#e8342a", "#a0161c", "#5a0c16"), "#140408", "#ffd0b8")
VAZIO = Escala(("#1a0a12", "#0a0508"), "#050308")
BRASA = Escala(("#ffd890", "#ff5a34"), "#3a0a08")
PELE_ASA = [(214, 62, 38, 255), (168, 30, 28, 255), (120, 18, 24, 255), (76, 10, 20, 255), (44, 6, 16, 255)]
OSSO_ASA = [(118, 104, 130, 255), (64, 54, 74, 255), (36, 29, 44, 255), (10, 7, 14, 255)]

ROSTO_H = Escala(("#f6e2dc", "#dcbcb8", "#b08c94", "#7a5c6c"), "#120a12", "#ffffff")
FACE = ("...0000000...", "..000000001..", ".00000000001.", ".10000000001.", ".1bb00000bb1.", ".10bbb0bbb12.", ".1000000001..", ".1lll000lll2.", ".10rR010Rr02.", ".1100010001t.", ".t100010011t.", ".t10012001.t.", "..100000011t.", "..10vVVv012..", "...10vv012...", "....10012....", ".....112.....")

# alto: abertura das asas (0 fechada, 1 aberta). olho: 0 fechado, 1 aberto em brasa. solto: quanto o cabelo levanta
BASE = dict(dy=0.0, tx=0.0, me=(74, 104), md=(126, 104), alto=.62, f=0.0, cab=0.0, olho=0.0, solto=0.0, racha=0.0, cai=0.0, garra=0.0)


# ------------------------------------------------------------------ asas
def no_poligono(P, x, y):
    c, j = False, len(P) - 1
    for i in range(len(P)):
        (xi, yi), (xj, yj) = P[i], P[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi:
            c = not c
        j = i
    return c


def rosto_preso(x, y, cx, cy, r):
    """Um rosto apertado por dentro da pele: testa e maçãs claras, olhos e boca fundos. Devolve quanto clareia, ou nada."""
    u, v = (x - cx) / r, (y - cy) / (r * 1.25)
    if u * u + v * v > 1:
        return 0
    if ((abs(u) - .42) / .23) ** 2 + ((v + .10) / .20) ** 2 < 1 or (u / .27) ** 2 + ((v - .58) / .19) ** 2 < 1:
        return 1.5
    return -1.1 if v < -.30 or .05 <= v < .38 and abs(u) > .25 else -.7


def asa(px, lado, raiz, cotovelo, ponta, dedos, sem, rostos):
    """Uma asa: braço de osso com garras e a pele esticada entre os dedos, rasgada na beira."""
    n, n2 = k.base.ruido(sem, 7), k.base.ruido(sem + 3, 2.6); X = lambda q: (CX + lado * q[0], q[1]); R, C, P, D = X(raiz), X(cotovelo), X(ponta), [X(d) for d in dedos]
    contorno = [R, C, P] + D; volta = [P] + D; furos = [((a[0] + z[0]) / 2, (a[1] + z[1]) / 2, math.dist(a, z) * .40) for a, z in zip(volta, volta[1:])]; pele = set()
    xs, ys = [q[0] for q in contorno], [q[1] for q in contorno]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        for x in range(max(0, int(min(xs))), min(W, int(max(xs)) + 1)):
            if no_poligono(contorno, x, y) and not any(math.hypot(x - a, (y - z - r * .42)) < r for a, z, r in furos) and not (n2(x, y) > .90 and n(x, y) > .62):
                pele.add((x, y))
    for x, y in pele:
        osso = min(abs((x - C[0]) * (d[1] - C[1]) - (y - C[1]) * (d[0] - C[0])) / (math.dist(d, C) + .1) for d in D); t = 1.4 + math.dist((x, y), C) / 42 + (n(x, y) - .5) * 1.9 + (.5 if lado > 0 else 0)
        for a, z, r in rostos:
            t += rosto_preso(x, y, CX + lado * a, z, r)
        cor = PELE_ASA[max(0, min(4, int(t)))] if osso > 1 else PELE_ASA[3]
        px[x, y] = OSSO_ASA[3] if any((x + i, y + j) not in pele for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) else cor

    def braco(a, z, r0, r1, curva=0.0):
        m = max(1, int(math.dist(a, z) * 1.5)); nx, ny = -(z[1] - a[1]) / (math.dist(a, z) + .1), (z[0] - a[0]) / (math.dist(a, z) + .1); L = []
        for i in range(m + 1):
            q = i / m; o = math.sin(q * math.pi) * curva; L.append((a[0] + (z[0] - a[0]) * q + nx * o, a[1] + (z[1] - a[1]) * q + ny * o, r0 + (r1 - r0) * q))
        for passo in (1.4, 0):
            for x, y, r in L:
                for j in range(int(-r - 3), int(r + 4)):
                    for i in range(int(-r - 3), int(r + 4)):
                        if math.hypot(i, j) <= r + passo and 0 <= x + i < W and 0 <= y + j < H:
                            px[int(x + i), int(y + j)] = OSSO_ASA[3] if passo else OSSO_ASA[0 if i + j < -r * .6 else 1 if i + j < r * .5 else 2]
    for d in D[:-1]:                                                    # os dedos seguram a pele: sem eles, a garra ficava solta no ar
        braco(C, d, 1.5, 1.1, -lado * 2)
    braco(R, C, 3.2, 3.4, -lado * 3); braco(C, P, 3.2, 1.8, -lado * 4)
    for q, (a, z) in enumerate(((C, (C[0] + lado * 3, C[1] - 11)), (P, (P[0] + lado * 1, P[1] + 13)))):      # esporão do cotovelo e garra da ponta
        braco(a, z, 2.6, .3, lado * (2 if q else -3))
    for d in D[:-1]:
        braco(d, (d[0] + lado * 1.5, d[1] + 8), 1.7, .2, lado * 1.5)


def asas(p):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); px = im.load(); a = p["alto"]; b_ = 2.4 * math.sin(p["f"] * TAU); y0 = p["dy"] + p["cai"] * 18; e = lambda fechada, aberta: (fechada[0] + (aberta[0] - fechada[0]) * a, fechada[1] + (aberta[1] - fechada[1]) * a + y0)
    for lado in (-1, 1):                                                # as de baixo primeiro
        asa(px, lado, (8, 84 + y0), e((36, 84 + b_), (52, 72 - b_)), e((52, 116), (82, 96 - b_)), [e((44, 128), (72, 128 - b_)), e((30, 122), (46, 124)), (10, 104 + y0)], 41 + lado, [(e((36, 0), (57, 0))[0], e((0, 102), (0, 97 - b_ * .7))[1], 11)])
        asa(px, lado, (9, 72 + y0), e((32, 54 - b_), (46, 38 - b_ * 1.6)), e((50, 76), (80, 56 - b_ * 1.6)), [e((38, 88), (56, 78 - b_)), (11, 86 + y0)], 47 + lado, [(e((28, 0), (42, 0))[0], e((0, 74), (0, 63 - b_))[1], 8.5)])
    return im


# ------------------------------------------------------------------ corpo
def mecha(sem):
    """Fios que correm o comprimento inteiro, em faixas de luz e sombra. Nada de tufo: é cabelo, e não pelo."""
    n, n2 = k.base.ruido(sem, 3.2), k.base.ruido(sem + 4, 9); return lambda s_, q: math.sin(q * 1.25 + 2.6 * n2(s_ * .10 + 20, 7) + 1.2 * n(q + 30, s_ * .05 + 11)) * .46 + (n(q * 1.6 + 30, s_ * .07 + 40) - .5) * .5


def fellen(p):
    im = asas(p); t = Cena(W, H, 999); f = p["f"]; X, y0 = CX + p["tx"], p["dy"] + p["cai"] * 18; s = lambda d, z=0.0: math.sin((f - d - z) * TAU); fio_ = mecha(61)
    hx, hy = X + p["cab"] * 5, 47 + y0 + abs(p["cab"]) * 2 + p["cai"] * 6
    # cabelo comprido, em mechas presas à cabeça do começo ao fim. Cai junto do corpo, afina e termina perto dos pés
    for i, (raiz, meio, ponta, fim_, g) in enumerate(((-6, -15, -19, 150, 6.4), (6, 15, 19, 150, 6.4), (-7, -19, -26, 136, 5.4), (7, 19, 26, 136, 5.4), (-3, -9, -11, 158, 6), (3, 9, 11, 158, 6))):
        lado = 1 if raiz > 0 else -1; o = p["solto"]; v = lambda q: (1.2 + i * .25) * s(q + i * .06) + lado * o * 7 * q; y1 = fim_ - o * 10 * (1 if i < 4 else .4)
        t.massa([[(hx + raiz, hy - 3, 6.4), (hx + raiz * 1.4, hy + 14, g), (X + meio + v(.2), 86 + y0, g), (X + (meio + ponta) / 2 + v(.45), 112 + y0 * .8, g * .92), (X + ponta + v(.7), y1 - 16 + y0 * .6, g * .62), (X + ponta * .96 + v(.95), min(CHAO - 1, y1 + y0 * .6), .4)]], CABELO, mecha(61 + i), forca=.95, luz=(.02, -.06, -.16, -.22, -.12, -.18)[i], farpa=.7, sem=61 + i)
    # pernas juntas, pés para baixo: ela não pisa
    for lado, luz in ((1, -.10), (-1, .06)):
        t.massa([[(X + lado * 5, 100 + y0, 7), (X + lado * 5.4, 118 + y0, 5.8), (X + lado * 4.8, 136 + y0, 4.6), (X + lado * 4.4, 150 + y0, 3.4), (X + lado * 4, 160 + y0, 1.8)]], COURO, k.pele(31), luz=luz, sem=31 + lado)
        t.massa([[(X + lado * 6, 102 + y0, 4.2), (X + lado * 6.4, 116 + y0, 3)]], PRATA, k.pele(33), luz=luz + .02, sem=33)       # placa da coxa
        t.massa([[(X + lado * 5.2, 122 + y0, 3.6), (X + lado * 5, 127 + y0, 1.4)]], PRATA, k.lisa, luz=luz, sem=35)              # joelheira
        for q in (134, 141, 148): t.fio([(X + lado * 1.4, q + y0 + 2), (X + lado * 5, q + y0 - 1), (X + lado * 8, q + y0 + 1)], COURO, (0, 1), 1.2, .8)
    # saiote de placas
    for u, q in ((-10, 9), (10, 9), (-4.4, 13), (4.4, 13)):
        t.massa([[(X + u * .8, 94 + y0, 4.6), (X + u * 1.2, 94 + q + y0, 3), (X + u * 1.25, 100 + q + y0, .8)]], COURO, k.pele(37), luz=.04 if u < 0 else -.08, sem=37 + int(u))
    # tronco: cintura fina e peitoral fechado
    t.massa([[(X, 70 + y0, 11), (X, 80 + y0, 8.4), (X, 92 + y0, 9)]], COURO, k.pele(39), sem=39)
    t.massa([[(X - 6.4, 67 + y0, 6), (X, 71 + y0, 6), (X + 6.4, 67 + y0, 6)]], PRATA, k.pele(43), luz=.02, sem=43)
    t.fio([(X, 62 + y0), (X, 76 + y0)], PRATA, (2, 3), 1.4, .8)
    for q in (80, 86): t.fio([(X - 8, q + y0 - 2), (X, q + y0 + 2), (X + 8, q + y0 - 2)], PRATA, (1, 2), 1.4, 1.2)
    # gola alta e pedras
    t.massa([[(X - 6, 58 + y0, 2.8), (X, 61 + y0, 3.6), (X + 6, 58 + y0, 2.8)]], COURO, k.lisa, luz=.10, sem=45)
    for x, y, r in ((X, 63 + y0, 2.8), (X - 9, 62 + y0, 1.9), (X + 9, 62 + y0, 1.9), (X, 92 + y0, 2.8), (X - 9.5, 86 + y0, 1.7), (X + 9.5, 86 + y0, 1.7)):
        t.massa([[(x, y, r)]], GEMA, k.lisa, luz=.12, sem=51, forca=0)
    # braços, manoplas e ombreiras com chifre
    for lado, m_, luz in ((1, p["md"], -.12), (-1, p["me"], .06)):
        ox, oy, mx, my = X + lado * 14, 66 + y0, m_[0] + p["tx"], m_[1] + y0; jx, jy = junta(ox, oy, mx, my, 21, 21, lado if my < oy else -lado); a = math.atan2(my - jy, mx - jx); e = k.eixo(mx, my, a)
        t.massa([[(ox, oy, 5), (jx, jy, 4.2), ((jx + mx) / 2, (jy + my) / 2, 4.4), (mx, my, 3.4)]], COURO, k.pele(53), luz=luz, sem=53)
        t.massa([[((jx * 2 + mx) / 3, (jy * 2 + my) / 3, 4), ((jx + mx * 3) / 4, (jy + my * 3) / 4, 3.6)]], PRATA, k.lisa, luz=luz - .06, sem=55)
        for v in (-2.6, -.9, .9, 2.6):                                  # dedos em garra
            g = 1 + p["garra"] * .9; t.fio([e(1, v), e(5, v * (1.2 + p["garra"] * .8)), e(8 * g, v * (1.1 + p["garra"] * 1.2) + 1)], CHIFRE, (0, 1, 2), 2, .7)
        t.massa([[(X + lado * 12, 61 + y0, 5.4), (X + lado * 17, 64 + y0, 5.6), (X + lado * 19, 69 + y0, 3)]], PRATA, k.pele(57), luz=luz + .10, sem=57)
        for d, h_ in ((0, 13), (5, 8)): t.massa([[(X + lado * (14 + d), 58 + y0 + d * .5, 2.6), (X + lado * (20 + d * 1.1), 54 + y0 + d * .4, 2), (X + lado * (19 + d * 1.4), 58 + y0 - h_ + d * .5, .5)]], CHIFRE, k.lisa, luz=.06, sem=59)
    cabeca(t, p, hx, hy); im.alpha_composite(t.imagem()); return im


def cabeca(t, p, x, y):
    f = p["f"]; a = p["cab"] * .16; e = k.eixo(x, y, a); P = lambda u, w, r: (*e(u, w), r)
    for lado in (-1, 1):                                                # chifres grossos, que sobem e fecham
        t.massa([[P(lado * 7, -8, 3.6), P(lado * 13, -10, 3.4), P(lado * 16, -16, 2.6), P(lado * 13, -23, .7)]], CHIFRE, k.casca(63), luz=.10 if lado < 0 else -.04, sem=63)
    t.massa([[P(0, -3, 9.2), P(0, 2, 8)]], CABELO, mecha(67), luz=-.12, sem=67)
    t.massa([[P(0, -2, 6.4), P(0, 4, 5.2), P(0, 9.4, 2.8)]], MASCARA, k.lisa, luz=.16, sem=69, forca=0)                     # a máscara, comprida e lisa
    for lado in (-1, 1):                                                # franja repartida ao meio, que cai na frente
        t.massa([[P(lado * 1.4, -10, 2.6), P(lado * 6, -7, 3.4), P(lado * 8.4, 1, 3.4), P(lado * 9.4, 12, 3), P(lado * (9.6 + .8 * math.sin(f * TAU)), 25, 1.2)]], CABELO, mecha(71), luz=.10 if lado < 0 else -.02, sem=71 + lado)
    LETRA = {"0": (ROSTO_H, 0), "1": (ROSTO_H, 1), "2": (ROSTO_H, 2), "3": (ROSTO_H, 3), "b": (CABELO, 4), "l": (VAZIO, 0), "r": (GEMA, 1), "R": (BRASA, 0), "w": (MASCARA, 0), "v": (GEMA, 3), "V": (GEMA, 2), "t": (VAZIO, 0)}
    for j, l in enumerate(FACE):                                        # um rosto de gente: sobrancelha, cílio, íris, nariz e boca
        for i, c in enumerate(l):
            if c in LETRA:
                q = LETRA[c]
                if c == "r" and p["olho"] > .5: q = (BRASA, 1)
                t.pt(*e(i - 6, j - 8), *q)
    if p["olho"] > .5:
        for lado in (-1, 1): t.pt(*e(lado * 3, 0), BRASA, 0, True)
    if p["racha"]:
        x_, w = 3.6, -6.0
        while w < 9: t.pt(*e(x_, w), VAZIO, 0, True); w += .8; x_ += .8 * math.sin(w * 1.7)


def desfaz(im, q, sem=9):
    n = k.base.ruido(sem, 4); p = im.copy().load(); o = im.copy(); z = o.load()
    for y in range(H):
        for x in range(W):
            if p[x, y][3] and n(x, y) + (y / H - .5) * .5 < q: z[x, y] = (0, 0, 0, 0)
    return o


def partes():
    import chefes
    B, s, F = BASE, chefes.s_, fellen; sai, entra = chefes.sai, chefes.entra; mix = lambda a, z, u: {n: tuple(p + (q - p) * u for p, q in zip(a[n], z[n])) if isinstance(a[n], tuple) else a[n] + (z[n] - a[n]) * u for n in a}
    fecha = muda(B, me=(76, 104), md=(124, 104), alto=.12, cab=.0); alto_ = muda(B, dy=-7, alto=1.0, me=(64, 46), md=(136, 46), garra=1, olho=1, solto=.9); recua = muda(B, dy=4, alto=.40, me=(66, 96), md=(134, 96), olho=.6, tx=-3); baixo = muda(B, dy=4, tx=6, alto=.72, me=(62, 112), md=(146, 98), garra=1.2, olho=1, cab=.6, solto=.6); L = {}
    flutua = lambda i, n, amp=1.8: dict(dy=amp * s(i / n), f=i / n)
    L["disfarce"] = [F(fecha), F(muda(fecha, f=.5))]; L["acordar"] = [F(muda(mix(fecha, muda(B, alto=1.0, olho=1, solto=.3), sai(i / 5)), f=i / 6)) for i in range(6)]
    L["parado"] = [F(muda(B, me=(70 + 2.6 * s(i / 12 + .2), 104 + 2.4 * s(i / 12 + .32)), md=(130 - 2.6 * s(i / 12 + .24), 104 + 2.4 * s(i / 12 + .38)), alto=.62 + .05 * s(i / 12 + .1), **flutua(i, 12))) for i in range(12)]
    L["andar"] = [F(muda(B, dy=-2 + 2 * s(i / 12), alto=.74 + .20 * s(i / 12 + .1), f=i / 12, cab=.35, tx=1.5 + s(i / 12), me=(64 + 3 * s(i / 12 + .1), 98 + 4 * s(i / 12 + .2)), md=(134 + 3 * s(i / 12 + .2), 94 + 4 * s(i / 12 + .35)), solto=.35, olho=1)) for i in range(12)]
    L["aviso"] = [F(muda(mix(B, recua, .9), f=.05)), F(muda(mix(recua, alto_, .28), f=.2))] + [F(muda(mix(recua, alto_, u), f=.3 + i * .12, tx=t)) for i, (u, t) in enumerate(((.72, -1), (1.06, 0), (1.0, .8), (1.02, -.8), (1.0, .8)))]
    L["golpe"] = [F(muda(mix(alto_, baixo, u), f=.1 + i / 7)) for i, u in enumerate((.24, .72, 1.12, 1.05, .97, 1.0, .9))]
    L["cansado"] = [F(muda(B, dy=4 + 1.6 * s(i / 8), alto=.34 + .03 * s(i / 8 + .2), cab=-.5, me=(71, 111 + 2 * s(i / 8 + .3)), md=(129, 112 + 2 * s(i / 8 + .4)), f=i / 8)) for i in range(8)]
    d = muda(B, dy=5, alto=.26, cab=-.9, racha=1, me=(88, 58), md=(112, 60), garra=.6, f=.2); L["tonto"] = [F(muda(d, cab=-.8 + .15 * s(i / 6), dy=5.5 + s(i / 6), f=i / 6)) for i in range(6)]
    cai = [F(muda(d, cai=.5 * entra(i / 5), alto=.26 - .12 * sai(i / 5), dy=5 + 3 * i / 5, f=.2 + i / 8)) for i in range(6)]; L["morte"] = cai + [desfaz(cai[-1], q) for q in (.28, .38, .50, .62, .74, .84)]
    h = muda(B, dy=2, tx=-5, alto=.5, cab=-.7, me=(62, 84), md=(136, 80), garra=.7, olho=1, f=.1); L["dano"] = [fx.clarao(F(h)), F(muda(h, tx=-4)), F(muda(mix(h, B, .5), f=.2)), F(muda(mix(h, B, 1.1), f=.3)), F(B)]
    return {n: [chefes.aura(q, chefes.SANGUE, i / len(l) + .1, 22, 61) for i, q in enumerate(l)] for n, l in L.items()}   # a mesma aura dos outros chefes
