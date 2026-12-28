"""Troll: corcunda, braços compridos e um toco de árvore que arrasta pelo chão. Célula 152x120, pés em y=114."""
import math
import corpo as k
import corpo_efeitos as fx
from corpo import Cena, Escala, eixo, junta, muda, TAU

PELE = Escala(("#a3ac94", "#76877d", "#50666a", "#364a58", "#243246", "#182135"), "#0c1220", "#5d7f92")
VENTRE = Escala(("#c0bb9c", "#978f7c", "#6b6f6c", "#46525a", "#2a3848", "#182135"), "#0c1220")
COURO = Escala(("#9a7450", "#6e4c38", "#4b3330", "#33242a", "#211a24"), "#120f18")
PAU = Escala(("#a98a64", "#7b5c44", "#573f38", "#3c2c30", "#271f28", "#1a1620"), "#100d16")
OSSO = Escala(("#e6dcbc", "#b8a886", "#7f735f", "#4d4748"), "#14121c")
CRINA = Escala(("#5b5a50", "#3c3d3e", "#282a32", "#1a1b26", "#12131c"), "#0b0c16", "#46606e")
BOCA = Escala(("#8d3a3c", "#5a1f28", "#2c1018", "#1a0a12"), "#0c1220")
OLHO = Escala(("#ffd676", "#e8913a"), "#0c1220")

ROCHA = Escala(("#b9aa96", "#948a80", "#746b69", "#564e55", "#3a333e", "#26222e"), "#121018")

BASE = dict(q=(0, 0), t=(0, 0), c=(0, 0, 0.0), p1=(48, 0), p2=(80, 0), m1=(50, 91), a1=3.12, m2=(101, 96), boca=0.0, olho=1, crina=0.0, barriga=0.0, arma=None, mole=0.0, pedra=0.0)
C = .5


def perna(t, qx, qy, px, sobe, escala_luz, sem, solda):
    y = 111 - sobe; jx, jy = junta(qx, qy, px - 1, y - 5, 15, 14, -1); t.massa([[(qx, qy, 11), (jx, jy, 9.5), (px - 1, y - 6, 7.5)]], PELE, k.pele(sem), luz=escala_luz, solda=solda, sem=sem)
    t.massa([[(px - 5, y - 2, 4.6), (px + 3, y - 1, 4.4), (px + 9, y, 3.2)]], PELE, k.pele(sem + 1), luz=escala_luz - .05, solda=[(px - 1, y - 6, 7)], sem=sem + 1)
    for i, d in enumerate((3, 7, 11)):                                  # unhas grossas, uma lascada
        t.bloco(px + d, y + 1 + (i == 1) - (i == 2), 2 if i else 3, 2, OSSO, 1 if i < 2 else 2)
    t.ruga([(px - 4, y - 7), (px, y - 6), (px + 4, y - 7)])


def braco(t, ox, oy, mx, my, l1, l2, lado, luz, sem, solda, fecha=True):
    jx, jy = junta(ox, oy, mx, my, l1, l2, lado); t.massa([[(ox, oy, 11.5), ((ox + jx) / 2, (oy + jy) / 2, 9.5), (jx, jy, 7.2), ((jx * 1.2 + mx * .8) / 2, (jy * 1.2 + my * .8) / 2, 8.4), (mx, my, 5.6)]], PELE, k.pele(sem), luz=luz, solda=solda, sem=sem)
    a = math.atan2(my - jy, mx - jx); e = eixo(mx, my, a); return e, (jx, jy)


def mao(t, e, luz, sem, dedos=0.0):
    """Mão enorme. dedos: 0 fechada, 1 aberta."""
    t.massa([[(*e(0, 0), 5.8), (*e(5, .5), 6.4)]], PELE, k.pele(sem), luz=luz, solda=[(*e(-3, 0), 6)], sem=sem)
    for i, v in enumerate((-4.6, -1.2, 2.2, 5)):
        c = 4 + 5 * dedos - abs(i - 1.3); t.massa([[(*e(8, v), 2.4), (*e(8 + c, v + .6 * (1 - dedos)), 2)]], PELE, luz=luz - .05, sem=sem + i, sombra=False); b = e(9 + c, v); t.bloco(b[0], b[1], 2, 1, OSSO, 1 if i % 2 else 2)


def clava(t, mx, my, a):
    """Tronco arrancado, com ossos cravados e uma faixa de couro."""
    e = eixo(mx, my, a); t.massa([[(*e(-9, 0), 2.6), (*e(4, .4), 2.9), (*e(16, -.6), 4.6), (*e(25, .6), 6.6), (*e(33, -.4), 7.4)], [(*e(22, -3), 3), (*e(26, -9), 2.2)]], PAU, k.casca(131, 9, 1.8), forca=.9, sem=131)
    for u in (9, 12):
        t.ruga([e(u, -4), e(u + 1, 4)], 2)
    for u, v, c in ((21, -5, 5), (29, -6, 7), (35, -4, 6), (26, 6, 4), (33, 6, 5)):
        s = 1 if v > 0 else -1; t.fio([e(u, v * .8), e(u + 1.5, v + s * c * .5), e(u + 4, v + s * c)] if u < 39 else [e(u, v), e(u + 6, v - 1)], OSSO, (1, 0, 0), 2.6, 1)


def cabeca(t, x, y, a, boca, olho, crina):
    e = eixo(x, y, a); P = lambda u, v, r, *z: (*e(u, v), r, *z)
    # crânio pequeno e baixo, testa pesada, queixo enorme projetado para a frente
    t.massa([[P(-6, -3, 7), P(0, -6, 6.6), P(6, -4, 5)], [P(-3, 4, 7), P(3, 9 + boca * 4, 6.4), P(10, 10 + boca * 5, 4.6)]], PELE, k.pele(41, 3.4), solda=[(*e(-12, 4), 10)], sem=41, luz=-.06)
    o = eixo(*e(-7, 0), a + math.pi + .30 - boca * .25); t.massa([[(*o(0, 0), 3.8), (*o(7, 1.5), 2.8), (*o(14, -1), .8)]], PELE, k.pele(43), sem=43); t.ruga([o(1, 0), o(8, .8)], 2); t.pt(*o(8, 3), PELE, 5)
    abre = int(2 + boca * 6)                                            # boca: rasgo escuro que desce no canto
    for u in range(1, 15):
        for v in range(abre + (u > 3)):
            t.pt(*e(u, 6.5 + v + (u < 4) + (u > 11) * -.6), BOCA, 3 if v < 2 else 0 if v >= abre - 1 and 4 < u < 12 else 1 if v > 3 else 2, True)
    for u, v in ((5, 7), (8, 7), (10, 6.6)):                            # dentes tortos de cima
        t.pt(*e(u, v), OSSO, 2)
    for u in range(-1, 6):                                              # órbita funda
        for v in range(0, 5):
            if abs(u - 2.4) + abs(v - 1.6) * 1.3 < 3.8:
                t.pt(*e(u, v), PELE, 5, True)
    for u in (9, 10, 11, 12):
        for v in (0, 1, 2):
            if u < 12 or v == 1:
                t.pt(*e(u, v), PELE, 5, True)
    t.massa([[P(-3, -2.4, 2.4), P(3, -2.8, 3.1, .08), P(9, -2.2, 2.6), P(12, -1.4, 1.6)]], PELE, k.pele(45, 3), luz=.02, sem=45, sombra=False)          # sobrancelha
    if olho:
        for u, v, z in ((2, 1.6, 1), (3, 1.6, 0), (10.6, 1, 0)):
            t.pt(*e(u, v), OLHO, z)
        if olho > 1:
            t.pt(*e(3, .7), OLHO, 0); t.pt(*e(2, 2.4), OLHO, 1); t.pt(*e(10.6, 1.9), OLHO, 1)
    t.massa([[P(7, 0, 1.8), P(9, 3.6, 3)]], PELE, k.pele(46, 3), luz=.10, sem=46); t.pt(*e(8, 5.6), PELE, 5); t.pt(*e(10.6, 5.4), PELE, 5)     # nariz esborrachado
    t.ruga([e(4, 4.4), e(1.4, 6), e(.6, 9)]); t.ruga([e(-3, 5), e(-2, 9)])      # bochecha caída
    t.fio([e(3, 11 + boca * 5), e(2, 7 + boca * 3), e(3.4, 2.6 + boca * 2)], OSSO, (2, 1, 0), 3, 1); t.fio([e(12.4, 11 + boca * 6), e(14, 8 + boca * 5), e(13.4, 6 + boca * 4)], OSSO, (2, 1), 2, 1)      # presas: uma quebrada
    for u, c in ((-10, 21), (-7, 15), (-4, 20), (-1, 9)):               # fios sebosos que caem da cabeça
        p, q = e(u + 3, -10), e(u - 2, -6); t.fio([p, q, (q[0] - 2 + crina, q[1] + c * .5), (q[0] - 1 + crina * 2.2, q[1] + c)], CRINA, (1, 2, 2, 3), 3, 1)


def troll(p, desenho=True):
    t = Cena(152, 120, 114); qx, qy = 62 + p["q"][0], 85 + p["q"][1]; tx, ty = 66 + p["t"][0] + p["q"][0] * .5, 56 + p["t"][1] + p["q"][1]; cx, cy = 91 + p["c"][0] + p["t"][0], 47 + p["c"][1] + p["t"][1] + p["q"][1]; bg = p["barriga"]
    e2, _ = braco(t, tx + 15, ty + 3, *p["m2"], 22, 22, -1 if p["m2"][0] > tx + 14 else 1, -.34, 104, None); mao(t, e2, -.3, 105, p["mole"])
    perna(t, qx + 9, qy + 3, p["p2"][0], p["p2"][1], -.3, 101, None); perna(t, qx - 6, qy + 4, p["p1"][0], p["p1"][1], 0, 107, None)
    # tronco: quadril, barriga caída, peito e a corcova que passa da cabeça
    t.massa([[(qx, qy, 14), (tx - 2, ty + 6, 19), (tx - 3, ty - 9, 17)], [(tx + 1, ty - 8, 16), (cx - 8, cy + 1, 10)]], PELE, k.pele(110, 6), sem=110, passo=9)
    t.massa([[(qx + 7, qy - 3 + bg, 11.5), (tx + 10, ty + 11 + bg * .6, 12.5), (tx + 13, ty + 2, 8)]], VENTRE, k.pele(111, 5), luz=-.12, sem=111, solda=[(tx + 11, ty - 5, 11), (qx + 4, qy + 8, 9)], sombra=False)
    t.ruga([(tx + 4, ty + 6), (tx + 12, ty + 9), (tx + 20, ty + 5)]); t.ruga([(qx + 1, qy - 6 + bg), (qx + 9, qy - 2 + bg), (qx + 18, qy - 7 + bg)]); t.pt(qx + 12, qy - 9 + bg, PELE, 4)
    for u, v in ((-15, -14), (-9, -20), (-18, -3), (-12, 6), (3, -17), (-20, 8)):      # verrugas e cicatrizes nas costas
        if t.cheio(tx + u, ty + v):
            t.pt(tx + u, ty + v, PELE, 0); t.pt(tx + u + 1, ty + v, PELE, 1); t.pt(tx + u + 1, ty + v + 1, PELE, 4)
    # tanga de couro rasgada, presa com corda e um crânio pequeno
    pano = [[(qx - 12, qy + 5, 5), (qx, qy + 9, 6.5), (qx + 14, qy + 5, 5)], [(qx - 8, qy + 10, 5), (qx - 9, qy + 17, 3)], [(qx + 5, qy + 11, 6), (qx + 7 + p["crina"] * .6, qy + 20, 2.4)], [(qx + 13, qy + 8, 4), (qx + 14 + p["crina"] * .4, qy + 14, 1.6)]]
    t.massa(pano, COURO, k.casca(61, 14, 2.4), forca=.7, sem=61); t.ruga([(qx - 14, qy + 3), (qx, qy + 6), (qx + 17, qy + 2)], 2)
    x, y = qx + 6, qy + 6; t.massa([[(x, y, 3.4), (x + 1, y + 3, 2)]], OSSO, sem=5, luz=.1); t.pt(x - 1, y, OSSO, 3); t.pt(x + 2, y, OSSO, 3); t.pt(x + 1, y + 4, OSSO, 3)
    cabeca(t, cx, cy, p["c"][2], p["boca"], p["olho"], p["crina"])
    for i, (u, v, c) in enumerate(((-14, -19, 12), (-10, -23, 13), (-5, -24, 12), (0, -23, 11), (5, -21, 10), (-18, -14, 11), (-20, -8, 10))):   # crina rala na corcova
        a, z = tx + u, ty + v + 3; t.fio([(a, z), (a - 5 + p["crina"] * .4, z - 1 + c * .2), (a - 9 + p["crina"], z + c * .8)], CRINA, (1, 2, 2, 3), 3, 1, linha=1)
    if p["arma"]:
        clava(t, *p["arma"])
    e1, _ = braco(t, tx - 7, ty - 2, *p["m1"], 24, 23, 1 if p["m1"][1] > ty - 14 else -1, .06, 113, [(tx - 8, ty - 7, 13)])
    if not p["arma"]:
        clava(t, *e1(6, 0), p["a1"])
    if p["pedra"]:                                                      # rocha arrancada do chão, com terra ainda grudada
        x, y, r = p["m2"][0] + 1, p["m2"][1] - p["pedra"] * .8, p["pedra"]; t.massa([[(x - r * .5, y + r * .2, r * .74), (x + r * .1, y - r * .25, r * .86), (x + r * .6, y + r * .25, r * .64)]], ROCHA, k.casca(77, 6, 2.6), forca=.9, sem=77); t.ruga([(x - r * .6, y - r * .3), (x, y + r * .1), (x + r * .3, y + r * .6)], 2)
    j = _; f = eixo(*j, math.atan2(p["m1"][1] - j[1], p["m1"][0] - j[0]))                 # tira de couro no antebraço
    for u in (9, 12, 15):
        t.fio([f(u, -7), f(u + 1.5, 0), f(u, 7)], COURO, (0, 1, 2), 2 if u != 12 else 1, 2 if u != 12 else 1, linha=0)
    mao(t, e1, .06, 114, p["mole"]); im = t.imagem()
    if p["olho"]:
        e = eixo(cx, cy, p["c"][2]); k.brilho(im, *e(2.6, 1.6), OLHO[1], 3, .34); k.brilho(im, *e(10.6, 1), OLHO[1], 2, .3)
    return im


PEDRA = [k.base.c(x) for x in ("#c8bda6", "#9b907e", "#6f6962", "#444046", "#2f2e39", "#1c1c28")]
VENTO = [k.base.c(x) for x in ("#f0e6c8", "#b9ac90", "#7c7468")]


def partes():
    """Quadros de cada parte, na ordem da folha."""
    B = BASE; s = lambda f, z=0.0: math.sin((f - z) * TAU); L = {}
    # respira pela corcova; cabeça e barriga chegam atrasadas; pisca uma vez
    L["parado"] = [troll(muda(B, t=(.4 * s(f, .1), 1.5 * s(f)), c=(.7 * s(f, .22), 1.0 * s(f, .2), .03 * s(f, .25)), m1=(50 + .5 * s(f, .15), 91 + .7 * s(f, .1)), m2=(101, 96 + .6 * s(f, .15)), barriga=.9 * s(f, .2), crina=1.0 * s(f, .3), olho=0 if i == 5 else 1)) for i, f in enumerate(j / 8 for j in range(8))]

    def andar(f):
        a, z = fx.passo(f, 13, 9), fx.passo(f + .5, 13, 8); peso = 2.2 * math.cos((2 * f - .18) * TAU); atras = 1.6 * math.cos((2 * f - .36) * TAU)
        return troll(muda(B, q=(1 + s(f) * 1.2, peso), t=(4 + 1.4 * math.cos(f * TAU), 2 + atras * .4), c=(3, 3 + atras * .7, .10 + .05 * s(2 * f, .3)), p1=(51 + a[0], a[1]), p2=(79 + z[0], z[1]), m1=(52 - a[0] * .4, 91 + peso * .6), a1=3.12 + .05 * math.cos(2 * f * TAU), m2=(103 - z[0] * .9, 95 - max(0, z[0]) * .3 + peso * .5), barriga=atras * .9, crina=-2 - 1.6 * s(2 * f, .3)))
    L["andar"] = [andar(j / 8) for j in range(8)]
    # aviso: pesa para trás, sobe a clava, prende no alto e urra
    a1 = muda(B, q=(-3, 2), t=(-6, 3), c=(-2, 1, -.05), m1=(40, 84), a1=3.4, m2=(97, 92), crina=2, boca=.2)
    a2 = muda(B, q=(-2, 0), t=(-7, -1), c=(-3, -2, -.18), m1=(48, 40), a1=3.75, m2=(100, 82), crina=4, boca=.5, p2=(82, 2), barriga=1.5)
    a3 = muda(B, q=(-3, -1), t=(-9, -3), c=(-4, -4, -.28), m1=(63, 30), a1=-2.72, m2=(102, 76), crina=3, boca=1, olho=2, p2=(86, 5), mole=.8, barriga=-1)
    a4 = muda(a3, q=(-5, 0), t=(-11, -2), c=(-5, -3, -.34), m1=(58, 29), a1=-2.86, m2=(100, 74), crina=1, p2=(87, 7))
    L["aviso"] = [troll(p) for p in (a1, a2, a3, a4)]
    # golpe: o quadril vai antes, a clava chega depois; repique e pó
    g1 = muda(B, q=(5, 2), t=(9, 1), c=(5, 0, .12), m1=(104, 52), a1=-.75, m2=(96, 88), crina=-7, boca=1, olho=2, p2=(95, 0), barriga=2.5, mole=.5)
    g2 = muda(B, q=(8, 7), t=(15, 9), c=(6, 7, .30), m1=(101, 91), a1=.27, m2=(112, 99), crina=-5, boca=.8, olho=2, p2=(95, 0), barriga=4)
    g3 = muda(g2, q=(8, 5), t=(14, 7), c=(5, 4, .20), m1=(101, 87), a1=.12, crina=4, boca=.5, barriga=-1.5, olho=1); g4 = muda(g2, q=(7, 6), t=(13, 9), c=(4, 7, .24), m1=(100, 90), a1=.25, crina=2, boca=.3, barriga=1, olho=1)
    g5 = muda(g4, q=(6, 5), t=(11, 8), c=(3, 6, .2), crina=0, barriga=0)
    L["golpe"] = [fx.rastro(troll(g1), 88, 58, 60, 24, -2.55, -.55, VENTO)] + [fx.poeira(troll(p), 126, 113, f, 20, lascas=9, frente=-.4) for p, f in ((g2, .12), (g3, .38), (g4, .64), (g5, .88))]
    fx.rastro(L["golpe"][1], 92, 66, 56, 14, -.9, .5, VENTO)
    # cansado: apoiado na clava, as costas sobem e descem
    c0 = muda(B, q=(4, 5), t=(9, 8), c=(4, 8, .22), m1=(96, 91), a1=.30, m2=(107, 99), p2=(90, 0), boca=.6, crina=-1)
    L["cansado"] = [troll(c0), troll(muda(c0, t=(8, 5.4), c=(4, 7, .16), boca=.9, barriga=-1.2, crina=0)), troll(muda(c0, t=(9, 7), c=(4, 9, .26), boca=.4, barriga=1.2, crina=-1, olho=0))]
    d0 = muda(B, q=(-2, 4), t=(-3, 5), c=(-3, 6, -.30), m1=(47, 91), a1=3.1, m2=(100, 99), olho=0, boca=.55, crina=3, mole=.8); L["tonto"] = [troll(d0), troll(muda(d0, q=(1, 5), t=(3, 5), c=(3, 9, .22), crina=-3, m2=(105, 99)))]
    # morte: joelhos cedem, larga a clava, desaba de cara, vira pedra e esfarela
    m1 = muda(B, q=(-4, 3), t=(-9, 0), c=(-6, -4, -.42), m1=(44, 84), a1=3.2, m2=(92, 70), boca=1, olho=2, crina=5, mole=1, p2=(84, 3))
    m2 = muda(B, q=(0, 15), t=(0, 3), c=(0, 5, .05), p1=(42, 0), p2=(74, 0), m1=(54, 102), m2=(100, 106), arma=(48, 106, 3.1), boca=.7, crina=-2, mole=1, barriga=3)
    m3 = muda(B, q=(4, 17), t=(18, 17), c=(3, 9, .42), p1=(38, 0), p2=(70, 0), m1=(74, 109), m2=(122, 108), arma=(47, 107, 3.14), boca=.5, crina=-6, mole=1, barriga=4, olho=0)
    m4 = muda(B, q=(6, 19), t=(24, 22), c=(5, 11, .55), p1=(36, 0), p2=(66, 0), m1=(82, 111), m2=(130, 110), arma=(47, 107, 3.14), boca=.3, crina=2, mole=1, barriga=2, olho=0)
    cai = troll(m4); pedra = fx.recolorir(cai, PEDRA, 1.1, 8)
    L["morte"] = [troll(m1), troll(m2), fx.poeira(troll(m3), 100, 113, .15, 30, lascas=4), fx.poeira(fx.deslocar(cai, 0, -1), 100, 113, .5, 34, lascas=6), fx.recolorir(cai, PEDRA, .52, 8), fx.pedacos(pedra, .13, 114, 5, 8, 5), fx.poeira(fx.pedacos(pedra, .33, 114, 5, 8, 7), 88, 113, .45, 34, lascas=0), fx.pedacos(pedra, .6, 114, 5, 8, 9)]
    # dano: tranco no peito, a cabeça vai depois, o pé perde o chão e volta
    h1 = muda(B, q=(-3, 2), t=(-5, 0), c=(-5, 1, -.35), m1=(47, 86), a1=3.15, m2=(97, 88), boca=1, crina=4, mole=.6)
    h2 = muda(B, q=(-7, 4), t=(-10, 3), c=(-6, 3, -.45), m1=(44, 80), a1=3.3, m2=(88, 84), boca=.9, olho=0, crina=6, mole=.9, p2=(78, 3), barriga=-2)
    h3 = muda(B, q=(-5, 5), t=(-4, 6), c=(-1, 7, .12), m1=(46, 91), a1=3.08, m2=(98, 97), boca=.4, crina=-3, barriga=3, p2=(79, 0)); h4 = muda(B, q=(-2, 2), t=(-1, 2), c=(0, 2, .05), crina=-1, barriga=-1, boca=.1)
    L["dano"] = [fx.clarao(troll(h1)), troll(h2), troll(h3), troll(h4)]
    # pedrada: agacha, arranca um pedaço do chão, ergue acima da cabeça e lança
    r1 = muda(B, q=(4, 7), t=(9, 10), c=(4, 7, .26), m1=(50, 95), a1=3.1, m2=(114, 107), boca=.3, crina=-2, mole=1); r2 = muda(r1, q=(2, 6), t=(6, 7), c=(3, 5, .16), m2=(113, 98), pedra=8, boca=.6, olho=2, barriga=2)
    r3 = muda(B, q=(-3, 0), t=(-5, -2), c=(-4, 1, -.16), m1=(46, 88), a1=3.2, m2=(98, 25), pedra=10, boca=.8, olho=2, crina=3, p2=(82, 2), mole=1); r4 = muda(r3, q=(-5, 1), t=(-9, -1), c=(-5, 2, -.24), m2=(90, 23), crina=1, p2=(85, 5))
    L["aviso2"] = [troll(r1), fx.poeira(troll(r2), 114, 113, .3, 16, lascas=7), troll(r3), troll(r4)]
    f1 = muda(B, q=(6, 3), t=(12, 3), c=(6, 3, .20), m1=(44, 86), a1=3.3, m2=(127, 48), boca=1, olho=2, crina=-7, mole=1, p2=(94, 0), barriga=2.5); f2 = muda(f1, q=(6, 5), t=(13, 8), c=(5, 6, .26), m2=(121, 92), crina=-3, boca=.5, olho=1, barriga=-1)
    L["golpe2"] = [troll(f1), troll(f2), troll(muda(f2, t=(10, 7), c=(4, 6, .2), crina=0, barriga=.6, boca=.3))]
    # varrida: torce o corpo todo para trás e solta a clava rente ao chão, dando a volta
    v1 = muda(B, q=(-3, 3), t=(-6, 4), c=(-3, 3, -.06), m1=(38, 80), a1=2.75, m2=(98, 86), crina=3, boca=.3); v2 = muda(B, q=(-5, 5), t=(-10, 6), c=(-6, 4, -.16), m1=(33, 72), a1=2.55, m2=(92, 80), crina=4, boca=.8, olho=2, p2=(84, 2), barriga=-2)
    L["aviso3"] = [troll(v1), troll(v2), troll(muda(v2, q=(-6, 5), t=(-11, 6), crina=2, m1=(32, 73), boca=1))]
    h1 = muda(B, q=(3, 5), t=(6, 7), c=(4, 5, .14), m1=(80, 88), a1=.42, m2=(74, 78), boca=1, olho=2, crina=-7, p2=(90, 0), barriga=3); h2 = muda(B, q=(6, 5), t=(12, 6), c=(5, 4, .16), m1=(106, 74), a1=-.20, m2=(84, 90), boca=.9, olho=2, crina=-6, p2=(94, 0), barriga=2)
    L["golpe3"] = [fx.rastro(troll(h1), 76, 88, 64, 22, 3.05, .55, VENTO, achata=.36, atras=False), fx.poeira(fx.rastro(troll(h2), 76, 88, 66, 18, 1.5, -.5, VENTO, achata=.40), 118, 113, .3, 20, lascas=4), troll(muda(h2, q=(5, 5), t=(10, 7), c=(4, 6, .2), m1=(101, 86), a1=.1, crina=1, boca=.5, olho=1))]
    return L
