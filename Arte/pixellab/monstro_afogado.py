"""Afogado: alguém que ficou tempo demais na água da cripta. Inchado, de camisa encharcada, com algas no cabelo. Célula 128x96.

Parado na água, só se vê o alto da cabeça e os olhos. Fora dela, anda devagar e puxa quem alcança.
"""
import math
import corpo as k
import corpo_efeitos as fx
from corpo import Cena, Escala, eixo, junta, muda, TAU

CARNE = Escala(("#cfdcbc", "#9cb8a0", "#6f9488", "#4b7070", "#305058", "#1e3640"), "#0d1820", "#7fc0b4")
CAMISA = Escala(("#8a8c80", "#626a68", "#465054", "#323c44", "#222a34", "#161c26"), "#0d141c", "#5c8c90")
ALGA = Escala(("#a8bc5c", "#6c9048", "#446c40", "#2c4c38", "#1c3430"), "#0d1820", "#7fae6c")
CABELO = Escala(("#4c5a58", "#323e42", "#222c32", "#161e26"), "#0a1018", "#4c7c80")
OLHO = Escala(("#f4fff0", "#b8f0dc", "#5caca0"), "#0d1820")
BOCA = Escala(("#3a4a4c", "#1a262e", "#0c141c"), "#0d1820")
CHAO = 90

BASE = dict(q=(0, 0), t=(0, 0), c=(0, 0, 0.0), m1=(74, 72), m2=(80, 66), p1=(54, 90), p2=(66, 90), boca=0.0, olho=1, f=0.0, fundo=0.0)


def ensopado(sem, f):
    n = k.base.ruido(sem, 5); return lambda s, q: .38 * math.sin(q * .8 + n(s * .3 + 20, q * .3 + 20) * 5) + (n(s * .5 + 9, q + 40) - .5) * .4


def perna(t, ox, oy, px, py, luz, sem):
    jx, jy = junta(ox, oy, px, py - 3, 13, 14, -1)
    t.massa([[(ox, oy, 6), (jx, jy, 4.8), (px - 1, py - 6, 3.8)]], CAMISA, ensopado(sem, 0), luz=luz, sem=sem)
    t.massa([[(px - 1, py - 6, 3.4), (px, py - 2, 3.4), (px + 6, py - 1.4, 2.2)]], CARNE, k.pele(sem), luz=luz, sem=sem + 1)


def braco(t, ox, oy, mx, my, luz, sem, f):
    jx, jy = junta(ox, oy, mx, my, 15, 15, 1); a = math.atan2(my - jy, mx - jx); e = eixo(mx, my, a)
    for i, v in enumerate((-1.7, -.5, .7, 1.8)):                        # dedos inchados, com pele entre eles
        t.fio([e(1, v), e(5, v * 1.7), e(8.4 - abs(v), v * 1.9 + 1.4)], CARNE, (2, 3), 2.2, 1.2)
    t.massa([[(ox, oy, 5.6), (jx, jy, 4.6), (mx, my, 4.0)]], CARNE, k.pele(sem), luz=luz, sem=sem)
    t.massa([[(ox - 1, oy - 1, 6.6), ((ox + jx) / 2, (oy + jy) / 2, 6.0), (jx, jy, 5.0)]], CAMISA, ensopado(sem + 3, f), luz=luz, sem=sem + 4)
    x, y = (jx + mx) / 2, (jy + my) / 2; w = 2 * math.sin((f + sem * .1) * TAU); t.fio([(x, y + 2), (x + w * .5, y + 8), (x + w, y + 14)], ALGA, (1, 2, 3), 2, 1)


def afogado(p):
    d = p["fundo"]; t = Cena(128, 96, CHAO); f = p["f"]; hx, hy = 58 + p["q"][0], 63 + p["q"][1] + d; tx, ty = hx + 8 + p["t"][0], 42 + p["q"][1] + p["t"][1] + d; cx, cy = tx + 8 + p["c"][0], ty - 11 + p["c"][1]
    m1, m2 = (p["m1"][0], p["m1"][1] + d), (p["m2"][0], p["m2"][1] + d)
    braco(t, tx + 3, ty - 1, *m2, -.34, 60, f)
    perna(t, hx + 3, hy, p["p2"][0], p["p2"][1] + d, -.30, 50)
    perna(t, hx - 2, hy, p["p1"][0], p["p1"][1] + d, .02, 53)
    # tronco pesado, com a barriga cheia de água
    t.massa([[(tx - 1, ty - 3, 9.6), ((tx + hx) / 2 + 2, (ty + hy) / 2, 12.4 + .6 * math.sin(f * TAU)), (hx + 1, hy, 9)]], CAMISA, ensopado(33, f), sem=33, luz=.02)
    t.massa([[((tx + hx) / 2 + 8, (ty + hy) / 2 + 1, 4.6), (hx + 8, hy - 3, 4.2)]], CARNE, k.pele(36), luz=.04, sem=36)      # a camisa abriu na barriga
    for i, (a, z, n) in enumerate(((-7, -4, 21), (2, -7, 17), (9, 4, 13))):                                             # algas pelo corpo
        w = 1.8 * math.sin((f - i * .2) * TAU); t.fio([(tx + a, ty + z), (tx + a - 2 + w * .5, ty + z + n * .5), (tx + a - 3 + w, ty + z + n)], ALGA, (0, 1, 2, 3), 2.6, 1)
    e = eixo(cx, cy, p["c"][2]); P = lambda u, w, r: (*e(u, w), r); b = p["boca"]
    t.massa([[P(-3, 9, 5), (tx + 1, ty - 4, 6)]], CARNE, luz=-.3, sem=80)
    t.massa([[P(-1, -1, 8.6), P(1, 3, 8.2), P(3, 8 + b * 3, 5.2)]], CARNE, k.pele(81, 3), luz=.02, sem=81)
    for u, w in ((1, -1), (2, -1), (1, 0), (2, 0), (3, 0), (6, -1), (7, -1), (6, 0), (7, 0)):
        t.pt(*e(u, w), CARNE, 5, True)
    if p["olho"]:
        t.pt(*e(2, 0), OLHO, 0); t.pt(*e(1, 0), OLHO, 1); t.pt(*e(6, 0), OLHO, 0); t.pt(*e(2, -1), OLHO, 1)
        if p["olho"] > 1:
            t.pt(*e(1, -1), OLHO, 1); t.pt(*e(7, 0), OLHO, 0); t.pt(*e(6, -1), OLHO, 1)
    for w in range(int(2 + b * 6)):
        for u in range(0 if w else 1, 6 if w < 1 + b * 5 else 5):
            t.pt(*e(1.5 + u, 6 + w), BOCA, 1 if w < 1 + b * 4 else 2, True)
    # cabelo colado na testa, com algas que descem pelo rosto
    t.massa([[P(-6, -3, 5), P(-2, -8, 5), P(4, -8, 3.6), P(7, -5, 1.8)], [P(-6, -3, 5), P(-8, 5, 4), P(-8, 12, 2)]], CABELO, k.pelo(71), forca=.7, sem=71)
    for i, (u, w, n) in enumerate(((-3, -7, 17), (4, -8, 9), (-8, -2, 22))):
        v = 1.6 * math.sin((f - .1 * i) * TAU); t.fio([P(u, w, 0)[:2], P(u + v * .4 - .5, w + n * .5, 0)[:2], P(u + v - 1, w + n, 0)[:2]], ALGA, (0, 1, 2), 2.4, 1)
    braco(t, tx - 3, ty + 1, *m1, .06, 63, f)
    im = t.imagem()
    if p["olho"]:
        k.brilho(im, *e(2, 0), OLHO[1], 3 + (p["olho"] > 1), .4)
    q = im.load(); r = k.base.ruido(9, 1)                               # pinga o tempo todo
    if d < 6:
        for i in range(6):
            x, y0 = int(hx - 10 + i * 5.3), int(ty + 8 + i % 3 * 7); y = y0 + int(((f * 1.0 + r(i, 3)) % 1) * (CHAO - y0))
            if 0 <= x < 128 and 0 <= y < 95 and not q[x, y][3]:
                q[x, y] = OLHO[1]; q[x, y + 1] = CARNE[3]
    if d > 0:
        ondas(im, hx + 4, f, 1 if d > 30 else 1.4)
    return im


def ondas(im, x, f, larga=1.0):
    """Anéis na água em volta de quem está dentro dela."""
    q = im.load()
    for i in range(2):
        z = (f + i * .5) % 1; rx, ry = (12 + 16 * z) * larga, (3 + 4 * z) * larga
        for a in range(0, 360, 3):
            if math.sin(math.radians(a * 3) + i * 2 + z * 4) > -.35 + z * .7:
                X, Y = int(x + rx * math.cos(math.radians(a))), int(CHAO - 1 + ry * math.sin(math.radians(a)))
                if 0 <= X < 128 and 0 <= Y < 96 and not q[X, Y][3]:
                    q[X, Y] = OLHO[1] if z < .4 else OLHO[2]


def partes():
    B = BASE; s = lambda f, z=0.0: math.sin((f - z) * TAU); L = {}
    L["disfarce"] = [afogado(muda(B, fundo=47 + i, f=i * .5, c=(-2, 0, -.05), m1=(60, 80), m2=(74, 80), olho=1 - i * 0)) for i in (0, 1)]
    L["acordar"] = [afogado(muda(B, fundo=d, f=.2 * i, c=(-1, 0, -.12 + .1 * i), m1=(76, 60 - 2 * i), m2=(84, 52), olho=2, boca=.2 * i, t=(i, 0))) for i, d in enumerate((38, 26, 14, 4))]
    L["parado"] = [afogado(muda(B, q=(.7 * s(f, .1), 1.0 * s(f)), t=(1 * s(f, .15), .8 * s(f, .1)), c=(1.2 * s(f, .25), .8 * s(f, .2), .10 + .06 * s(f, .3)), m1=(72 + s(f, .2), 73 + s(f, .1)), m2=(79 + s(f, .3), 68 + s(f, .2)), f=f)) for f in (i / 8 for i in range(8))]

    def passo(f):
        a, z = s(f), s(f, .5); la, lz = max(0, s(f, .25)), max(0, s(f, .75))
        return muda(B, q=(2 + 1.0 * s(2 * f), 1.4 * abs(s(f))), t=(4 + s(f, .1), 1.2 * abs(s(f, .1))), c=(2 + 1.4 * s(f, .2), 1, .16 + .08 * s(f, .2)), p1=(58 + 10 * a, 90 - 3 * la), p2=(60 + 10 * z, 90 - 3 * lz), m1=(82 + 2 * z, 60 + 2 * a), m2=(88 + 2 * a, 54 + 2 * z), f=f, boca=.15)
    L["andar"] = [afogado(passo(i / 8)) for i in range(8)]
    # agarrar: recolhe os braços e se joga com as duas mãos
    a1 = muda(B, q=(-3, 1), t=(-5, 0), c=(-3, 0, -.22), m1=(56, 50), m2=(66, 44), p1=(48, 90), p2=(66, 90), olho=2, boca=.4, f=.1)
    L["aviso"] = [afogado(a1), afogado(muda(a1, q=(-5, 2), t=(-6, 0), m1=(50, 47), m2=(60, 40), c=(-4, -1, -.34), boca=.7, f=.3)), afogado(muda(a1, q=(-5, 3), t=(-6, 1), m1=(48, 48), m2=(58, 40), c=(-4, -1, -.38), boca=.9, f=.45))]
    g1 = muda(B, q=(8, 3), t=(10, 5), c=(5, 3, .26), m1=(106, 56), m2=(108, 50), p1=(50, 90), p2=(82, 90), olho=2, boca=1, f=.55)
    L["golpe"] = [afogado(muda(g1, q=(4, 1), t=(6, 2), m1=(94, 48), m2=(98, 42), f=.5)), afogado(g1), afogado(muda(g1, q=(4, 4), t=(4, 6), m1=(92, 66), m2=(94, 60), c=(4, 4, .36), f=.7)), afogado(muda(g1, q=(0, 3), t=(1, 5), m1=(80, 72), m2=(84, 66), c=(3, 4, .30), f=.85, boca=.5))]
    w1 = muda(B, q=(0, 4), t=(4, 8), c=(3, 6, .50), m1=(74, 84), m2=(80, 80), f=.1, boca=.4)
    L["cansado"] = [afogado(muda(w1, f=i / 3, q=(0, 4 + s(i / 3)), t=(4, 8 + s(i / 3, .1)))) for i in range(3)]
    d1 = muda(B, q=(-2, 2), t=(-4, 2), c=(-5, 2, -.5), m1=(56, 74), m2=(74, 66), olho=0, boca=.6, f=.2); L["tonto"] = [afogado(d1), afogado(muda(d1, q=(2, 3), t=(3, 3), c=(5, 5, .5), m1=(68, 78), m2=(82, 70), f=.7))]
    # morte: cai de joelhos e se desfaz em água
    n1 = muda(B, q=(-4, 1), t=(-6, -1), c=(-5, -2, -.55), m1=(48, 52), m2=(76, 44), olho=2, boca=1, f=.1); n2 = muda(B, q=(0, 12), t=(4, 14), c=(3, 6, .4), m1=(70, 86), m2=(82, 84), p1=(46, 90), p2=(74, 90), olho=1, boca=.6, f=.3)
    q3 = afogado(muda(n2, q=(2, 20), t=(8, 22), c=(6, 10, .8), olho=0, f=.5)); L["morte"] = [afogado(n1), afogado(n2), q3, escorre(q3, .35), escorre(q3, .65), poca(.2), poca(.6), poca(1)]
    h1 = muda(B, q=(-4, 0), t=(-6, -1), c=(-5, -1, -.5), m1=(58, 58), m2=(72, 52), olho=2, boca=.8, f=.1); h2 = muda(h1, q=(-6, 2), t=(-6, 1), m1=(54, 66), m2=(68, 60), f=.3, olho=0)
    L["dano"] = [fx.clarao(afogado(h1)), afogado(h2), afogado(muda(B, q=(-5, 3), t=(-2, 3), c=(-1, 3, .15), f=.55)), afogado(muda(B, q=(-2, 1), c=(0, 1, .1), f=.8))]
    # cospe água do fundo do peito
    c1 = muda(B, q=(-2, 0), t=(-4, -1), c=(-3, -2, -.42), m1=(58, 66), m2=(70, 60), olho=1, boca=.1, f=.1)
    L["aviso2"] = [afogado(c1), afogado(muda(c1, t=(-6, -2), c=(-4, -4, -.62), f=.3)), afogado(muda(c1, t=(-7, -2), c=(-4, -5, -.70), f=.45, olho=2))]
    c2 = muda(B, q=(2, 1), t=(8, 3), c=(7, 2, .22), m1=(76, 68), m2=(84, 62), olho=2, boca=1, f=.6); L["golpe2"] = [afogado(c2), afogado(muda(c2, f=.75, c=(8, 3, .28))), afogado(muda(c2, f=.9, t=(6, 4), boca=.6))]
    # bate as mãos no chão e chama as outras
    o1 = muda(B, q=(0, 2), t=(-1, -2), c=(0, -2, -.2), m1=(72, 34), m2=(84, 30), olho=2, boca=.4, f=.1)
    L["aviso3"] = [afogado(muda(o1, m1=(70, 48), m2=(82, 44))), afogado(o1), afogado(muda(o1, m1=(70, 28), m2=(82, 24), t=(-3, -3), f=.4, boca=.7))]
    o2 = muda(B, q=(3, 8), t=(10, 14), c=(5, 6, .4), m1=(92, 86), m2=(98, 83), olho=2, boca=.9, f=.6); L["golpe3"] = [afogado(o2), afogado(muda(o2, f=.75, q=(3, 9))), afogado(muda(o2, f=.9, t=(8, 12), boca=.4))]
    return L


def escorre(im, f):
    """O corpo perde a forma e desce como água."""
    n = k.base.ruido(5, 2); o = k.Image.new("RGBA", im.size, (0, 0, 0, 0)); a, z = im.load(), o.load(); x0, y0, x1, y1 = im.getbbox()
    for x in range(x0, x1):
        for y in range(y1 - 1, y0 - 1, -1):
            if a[x, y][3] and n(x * .8, y * .4) > f * .55:
                Y = int(CHAO - (CHAO - y) * (1 - f * (.75 + .3 * n(x, 9)))); z[x, max(0, min(CHAO, Y))] = a[x, y]
    return o


def poca(f):
    o = k.Image.new("RGBA", (128, 96), (0, 0, 0, 0)); z = o.load(); n = k.base.ruido(15, 5); rx, ry = 20 + 10 * f, 4 + 1.6 * f
    for y in range(78, 96):
        for x in range(20, 112):
            u = ((x - 66) / rx) ** 2 + ((y - 88) / ry) ** 2 + (n(x, y) - .5) * .7
            if u < 1 and n(x + 30, y * 2) > f * .5 - .1:
                z[x, y] = CARNE[3 if u < .7 else 2][:3] + (int(220 - 130 * f),)
    if f < .5:
        for x, y in ((58, 87), (66, 85), (75, 88)):
            for i in range(5):
                z[x + i, y] = ALGA[1 + i % 2]
    return o
