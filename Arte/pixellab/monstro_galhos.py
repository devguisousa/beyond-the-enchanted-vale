"""Fera de galhos: um bicho feito de sobras de lenha, com raízes no lugar das patas e dois galhos na testa. Célula 136x96, pés em y=89.

Parada, é um monte de lenha. Investe em linha reta, com a cabeça baixa, e se quebra um pouco quando bate na parede.
"""
import math
import random
import corpo as k
import corpo_efeitos as fx
from corpo import Cena, Escala, eixo, junta, muda, TAU

CASCA = Escala(("#b8a27c", "#86694f", "#5c463c", "#3f3036", "#2a222e", "#1b1822"), "#0d0c16", "#56707a")
CERNE = Escala(("#ecd09a", "#c49a62", "#8f6844", "#5a4234", "#36282a"), "#0d0c16")
SECA = Escala(("#e0a04a", "#b4703a", "#7c482e", "#4c2e2c"), "#0d0c16")
BRASA = Escala(("#fff3b4", "#ffb648", "#d9682a", "#7c2c20", "#2a1016"), "#0d0c16")
VAZIO = Escala(("#241820", "#120c14"), "#0a080e")
CHAO = 89

BASE = dict(q=(0, 0), t=(0, 0), c=(0, 0, .10), p1=(36, 0), p2=(47, 0), m1=(74, 0), m2=(84, 0), boca=0.0, olho=1, solto=0.0, f=0.0)


def perna(t, ox, oy, px, sobe, luz, sem, frente):
    """Dois paus amarrados por raiz: a junta aponta para trás na frente e para a frente atrás."""
    y = 88 - sobe; jx, jy = junta(ox, oy, px, y - 2, 15, 15, 1 if frente else -1)
    t.massa([[(ox, oy, 5.6), ((ox + jx) / 2 + 1, (oy + jy) / 2, 4.2), (jx, jy, 4.6)]], CASCA, k.casca(sem, 9, 1.6), forca=.95, luz=luz, sem=sem)
    t.massa([[(jx, jy, 4), (px, y - 3, 2.8)]], CASCA, k.casca(sem + 1, 8, 1.5), forca=.95, luz=luz, sem=sem + 1)
    t.fio([(jx - 3, jy - 2), (jx + 1, jy + 2), (jx + 4, jy - 1)], CERNE, (2, 3), 1.6, 1.2, linha=0)
    for a in (-4, 1, 6):
        t.fio([(px, y - 4), (px + a * .6, y - 1), (px + a, y + 1)], CASCA, (2, 3, 4), 2.6, 1)


def cabeca(t, p, cx, cy):
    a, b = p["c"][2], p["boca"]; e = eixo(cx, cy, a); P = lambda u, w, r: (*e(u, w), r)
    # galhos da testa: um comprido e bifurcado, o outro partido no meio
    for pts, w, luz in ((((-3, -5), (-9, -15), (-6, -26), (-12, -35)), 3.6, -.25), (((2, -6), (5, -14), (3, -20)), 3.4, .05)):
        t.massa([[P(u, v, w * (1 - .2 * i)) for i, (u, v) in enumerate(pts)]], CASCA, k.casca(90 + int(w * 3), 7, 1.4), forca=.9, luz=luz, sem=90 + len(pts))
    t.fio([e(-7, -18), e(-14, -21), e(-19, -28)], CASCA, (2, 3, 3), 2.6, 1); t.fio([e(-7, -26), e(-1, -31), e(0, -37)], CASCA, (2, 2, 3), 2.2, 1); t.fio([e(4, -16), e(10, -21)], CASCA, (1, 2), 2.4, 1); t.fio([e(1, -21), e(3, -23), e(5, -21)], CERNE, (0, 1), 2, 1)
    for u, w in ((-17, -29), (-2, -36), (9, -22)):                      # as folhas que ainda não caíram
        x, y = e(u, w); s = 1.2 * math.sin((p["f"] + u * .1) * TAU); t.pt(x + s, y, SECA, 0); t.pt(x + 1 + s, y + 1, SECA, 1); t.pt(x - 1 + s, y + 1, SECA, 2); t.pt(x + s, y + 2, SECA, 2)
    m = eixo(*e(-2, 4), a + b * .7); M = lambda u, w, r: (*m(u, w), r)
    if b > .1:
        t.massa([[M(3, -1, 4), M(12, -1, 3)]], VAZIO, luz=-.2, sem=92, linha=0)
    t.massa([[M(-2, 1, 4.4), M(7, 1.6, 3.4), M(17, 1, 2.2)]], CASCA, k.casca(93, 8, 1.5), forca=.9, luz=-.2, sem=93)
    t.massa([[P(-6, 0, 7.6), P(2, -2, 7.2), P(10, -1, 5)], [P(8, -.5, 4.6), P(20, .8, 3)]], CASCA, k.casca(94, 11, 1.7), forca=1.0, luz=.05, sem=94)
    for i in range(5):                                                  # farpas no lugar dos dentes
        u = 19 - i * 3.4; t.fio([e(u, 3), e(u - .6, 3 + (5 if i % 2 == 0 else 3) * (1 if b > .1 else .7))], CERNE, (0, 1), 1.6, 1, linha=0)
        if b > .1 and i < 4:
            t.fio([m(u - 4, -1), m(u - 4.4, -4.4)], CERNE, (1, 0), 1.4, 1, linha=0)
    for u, w in ((3, -3), (4, -3), (5, -3), (6, -3), (3, -2), (6, -2), (4, -1), (5, -1), (7, -2), (4, -4), (5, -4)):
        t.pt(*e(u, w), CASCA, 5, True)
    if p["olho"]:
        t.pt(*e(4, -2), BRASA, 1); t.pt(*e(5, -2), BRASA, 0); t.pt(*e(6, -2), BRASA, 2)
        if p["olho"] > 1:
            t.pt(*e(5, -3), BRASA, 1); t.pt(*e(4, -3), BRASA, 2); t.pt(*e(5, -1), BRASA, 2)
    return e


def fera(p):
    t = Cena(136, 96, CHAO); qx, qy = 44 + p["q"][0], 62 + p["q"][1]; tx, ty = 74 + p["q"][0] * .6 + p["t"][0], 54 + p["q"][1] * .6 + p["t"][1]; cx, cy = tx + 21 + p["c"][0], ty - 4 + p["c"][1]; f, z = p["f"], p["solto"]; r = random.Random(4)
    perna(t, qx + 5, qy + 2, p["p2"][0] + 6, p["p2"][1], -.36, 50, False); perna(t, tx + 6, ty + 5, p["m2"][0] + 6, p["m2"][1], -.36, 53, True)
    # rabo de vassoura
    for i, a in enumerate((-.5, -.15, .2, .55)):
        w = .25 * math.sin((f - i * .1) * TAU); t.fio([(qx - 8, qy - 4), (qx - 17 - i, qy - 6 + a * 14), (qx - 27 + abs(i - 1.5) * 2, qy - 8 + (a + w) * 30)], CASCA, (2, 3, 3), 2.8, 1)
    # corpo: achas de lenha amontoadas, cada uma no seu ângulo, com o corte claro à mostra
    achas = [(-6, 6, 30, 5, .10, 5.6, 1), (-2, -8, 34, -10, -.02, 6.4, 0), (4, 3, 36, 2, .02, 6.8, 1), (-4, -2, 26, -4, .06, 6.2, 0), (8, -12, 34, -15, .10, 5.2, 1)]
    for i, (x0, y0, x1, y1, luz, w, corte) in enumerate(achas):
        s = z * (3 + i * 1.4); a, b = (qx + x0 - s, qy + y0 + (i % 2) * s * .5 + .5 * math.sin((f - i * .15) * TAU)), (qx + (tx - qx) * (x1 / 32) + s * .7, qy + (ty - qy) * (x1 / 32) + y1 - s * .4)
        t.massa([[(*a, w), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 1.2, w * 1.05), (*b, w * .92)]], CASCA, k.casca(30 + i, 12, 1.8), forca=1.0, luz=luz, sem=30 + i)
        if corte:                                                       # o topo serrado, com os anéis
            x, y = a
            for v in range(-6, 7):
                for u in range(-3, 4):
                    d = (u / 2.8) ** 2 + (v / (w - .6)) ** 2
                    if d < 1:
                        t.pt(x + u - 1, y + v, CERNE, 0 if d < .16 else 2 if .34 < d < .56 else 1)
    for i in range(5):                                                  # gravetos espetados no lombo
        x, y = qx + 2 + i * 8, qy - 10 - (i % 2) * 2 + (ty - qy) * i / 5; h = 9 + r.randrange(8); a = -.5 + i * .16 + .06 * math.sin((f + i * .2) * TAU); t.fio([(x, y + 3), (x + h * .5 * a, y - h * .5), (x + h * a, y - h)], CASCA, (1, 2, 3), 2.8, 1)
    t.fio([(qx - 2, qy + 9), (qx + 10, qy - 12), (qx + 22, qy + 5)], CERNE, (2, 3, 2), 2, 2, linha=0); t.fio([(tx - 8, ty + 9), (tx - 1, ty - 11), (tx + 6, ty + 6)], CERNE, (2, 3, 2), 2, 2, linha=0)      # cipó que amarra tudo
    perna(t, qx - 2, qy + 4, *p["p1"], .02, 56, False)
    t.massa([[(tx + 4, ty - 2, 8), (cx - 7, cy + 2, 7)]], CASCA, k.casca(41, 10, 1.7), forca=.95, sem=41, luz=.03); e = cabeca(t, p, cx, cy)
    perna(t, tx - 1, ty + 6, *p["m1"], .06, 59, True); im = t.imagem()
    if p["olho"]:
        k.brilho(im, *e(5, -2), BRASA[1], 3 + (p["olho"] > 1), .42)
    return im


def monte(junto=1.0, f=0.0, some=0.0):
    """Um monte de lenha. junto: 1 é a fera deitada; perto de 0, a lenha espalhada de quem perdeu."""
    t = Cena(136, 96, CHAO); r = random.Random(9); d = 1 - junto
    for i, (x, y, l, a, w, corte) in enumerate(((40, 83, 36, .04, 6, 1), (66, 84, 38, -.05, 6, 0), (88, 82, 24, .12, 5, 1), (48, 74, 34, -.10, 6, 1), (70, 73, 34, .08, 5.6, 0), (58, 65, 30, -.03, 5.4, 1))):
        x += d * (x - 64) * .55; y += d * (85 - y) * .95; a += d * (r.random() - .5) * 1.1; e = eixo(x, y, a); t.massa([[(*e(-l / 2, 0), w), (*e(0, -.8), w * 1.05), (*e(l / 2, 0), w * .9)]], CASCA, k.casca(30 + i, 12, 1.8), forca=1.0, luz=.02 if i % 2 else -.06, sem=30 + i)
        if corte:
            for v in range(-6, 7):
                for u in range(-3, 4):
                    q = (u / 2.8) ** 2 + (v / (w - .6)) ** 2
                    if q < 1:
                        t.pt(*e(-l / 2 + u - 1, v), CERNE, 0 if q < .16 else 2 if .34 < q < .56 else 1)
    for i, (x, y, h, a) in enumerate(((52, 62, 18, -.5), (72, 66, 14, .4), (84, 74, 12, .8), (36, 76, 10, -.9))):
        y += d * 14; t.fio([(x, y + 3), (x + h * .5 * a + .4 * math.sin(f * TAU + i), y - h * .5 * junto), (x + h * a, y - h * junto)], CASCA, (1, 2, 3), 2.8, 1)
    if junto > .9:
        t.pt(82, 77, BRASA, 3); t.pt(83, 77, BRASA, 2 if f > .4 else 3)
    im = t.imagem()
    if some:
        n = k.base.ruido(12, 3); q = im.load()
        for y in range(96):
            for x in range(136):
                if q[x, y][3] and n(x, y) < some:
                    q[x, y] = (0, 0, 0, 0)
    return im


def partes():
    B = BASE; s = lambda f, z=0.0: math.sin((f - z) * TAU); L = {}
    L["disfarce"] = [monte(1, 0), monte(1, .5)]
    L["acordar"] = [monte(1, .5), fera(muda(B, q=(0, 14), t=(0, 16), c=(-6, 14, .35), p1=(32, 0), p2=(50, 0), m1=(80, 0), m2=(90, 0), solto=.5, f=.2)), fera(muda(B, q=(0, 6), t=(0, 8), c=(-3, 8, .25), solto=.25, f=.5, olho=2)), fera(muda(B, t=(-1, -3), c=(-3, -5, -.25), boca=.7, olho=2, f=.8))]
    L["parado"] = [fera(muda(B, q=(0, .7 * s(f, .1)), t=(.4 * s(f, .1), 1.0 * s(f)), c=(.8 * s(f, .2), 1 + 1.1 * s(f, .2), .12 + .05 * s(f, .25)), f=f, boca=.12 if i in (3, 4) else 0)) for i, f in enumerate(j / 8 for j in range(8))]

    def trote(f, corre=0.0):
        a, z = fx.passo(f, 12 + 5 * corre, 7 + 4 * corre, .5), fx.passo(f + .5, 12 + 5 * corre, 7 + 4 * corre, .5); return muda(B, q=(1, 1.2 * s(2 * f)), t=(2 + 2 * corre, 1.3 * s(2 * f, .1) + 3 * corre), c=(1 + corre * 3, 1.2 * s(2 * f, .2) + 6 * corre, .14 + .22 * corre), p1=(38 + a[0], a[1]), p2=(46 + z[0], z[1]), m1=(76 + z[0], z[1]), m2=(84 + a[0], a[1]), f=f)
    L["andar"] = [fera(trote(i / 8)) for i in range(8)]
    # investida: raspa o chão, abaixa a cabeça e vai
    a1 = muda(B, q=(-3, 3), t=(-4, 5), c=(-2, 8, .42), olho=2, m1=(70, 0), f=.1); L["aviso"] = [fera(a1), fera(muda(a1, q=(-6, 5), t=(-7, 7), c=(-3, 9, .52), m1=(62, 6), f=.3)), fera(muda(a1, q=(-7, 6), t=(-8, 8), c=(-3, 10, .56), m1=(58, 0), f=.45)), fera(muda(a1, q=(-8, 7), t=(-9, 9), c=(-3, 10, .58), m1=(60, 0), f=.6, solto=.12))]
    L["golpe"] = [fera(muda(trote(i / 4, 1), olho=2, boca=.15)) for i in range(4)]
    w1 = muda(B, q=(0, 6), t=(1, 9), c=(1, 11, .40), p1=(32, 0), p2=(50, 0), m1=(82, 0), m2=(92, 0), boca=.45, solto=.2); L["cansado"] = [fera(muda(w1, f=i / 3, t=(1, 9 + 1.6 * s(i / 3)), c=(1, 11 + 1.4 * s(i / 3, .1), .40))) for i in range(3)]
    d1 = muda(B, q=(-2, 5), t=(-3, 5), c=(-5, 2, -.35), olho=0, boca=.5, solto=.6, f=.2, p1=(30, 0), m2=(94, 0)); L["tonto"] = [fera(d1), fera(muda(d1, t=(2, 7), c=(3, 9, .45), f=.7, solto=.75))]
    n1 = muda(B, q=(-3, 0), t=(-4, -5), c=(-6, -8, -.75), boca=1, olho=2, solto=.4, f=.1, m1=(74, 8), m2=(86, 12)); n2 = muda(B, q=(0, 10), t=(0, 13), c=(2, 13, .4), solto=1.2, olho=1, boca=.4, p1=(28, 0), m2=(98, 0), f=.4)
    L["morte"] = [fera(n1), fera(n2), monte(.7), monte(.35), monte(0), monte(0, 0, .30), monte(0, 0, .52), monte(0, 0, .74)]
    h1 = muda(B, q=(-4, 1), t=(-5, -2), c=(-6, -4, -.5), boca=.8, olho=2, solto=.45, f=.1); L["dano"] = [fx.clarao(fera(h1)), fera(muda(h1, q=(-5, 3), t=(-5, 2), c=(-4, 1, -.3), solto=.65, olho=0, f=.3)), fera(muda(B, q=(-4, 4), t=(-2, 5), c=(-1, 6, .25), solto=.3, f=.55)), fera(muda(B, q=(-2, 1), solto=.1, f=.8))]
    # sacode o corpo e as farpas voam
    c1 = muda(B, q=(-1, 4), t=(-2, 5), c=(-3, 5, .20), olho=2, solto=.1, f=.1); L["aviso2"] = [fera(c1), fera(muda(c1, q=(1, 6), t=(1, 7), f=.35, solto=-.1)), fera(muda(c1, q=(-2, 7), t=(-2, 8), f=.6, solto=-.2, c=(-4, 7, .3)))]
    c2 = muda(B, q=(0, -2), t=(0, -4), c=(0, -5, -.2), olho=2, boca=.6, solto=1.0, f=.5); L["golpe2"] = [fera(c2), fera(muda(c2, solto=.7, f=.75, t=(0, -1)))]
    # empina e crava as patas: as raízes saem na frente
    o1 = muda(B, q=(-4, 3), t=(-4, -8), c=(-6, -10, -.45), m1=(72, 18), m2=(84, 24), olho=2, boca=.4, f=.1); L["aviso3"] = [fera(muda(o1, t=(-2, -3), c=(-4, -4, -.2), m1=(74, 7), m2=(85, 10))), fera(o1), fera(muda(o1, t=(-6, -12), c=(-8, -13, -.6), m1=(70, 24), m2=(82, 31), f=.4))]
    o2 = muda(B, q=(1, 2), t=(3, 9), c=(3, 10, .38), m1=(82, 0), m2=(94, 0), olho=2, boca=.6, solto=.3, f=.6); L["golpe3"] = [fera(o2), fera(muda(o2, f=.8, solto=.15, c=(3, 8, .3)))]
    return L
