"""Sineiro: o monge que tocava o sino, com um sino enfiado até os ombros. É cego e caça pelo barulho. Célula 152x120.

Quieto, ajoelha e o sino encosta no chão: parece só mais um sino caído. Arrasta um badalo de ferro preso a uma corda.
"""
import math
import corpo as k
import corpo_efeitos as fx
from corpo import Cena, Escala, eixo, junta, muda, TAU

BRONZE = Escala(("#e8d490", "#b89c58", "#82784a", "#565c48", "#36423e", "#20292a"), "#0c1216", "#7fb0a0")
MANTO = Escala(("#7a6c74", "#584c5a", "#3e3646", "#2a2634", "#1c1a26", "#12111a"), "#090a10", "#5c7c88")
CARNE = Escala(("#c8c8b4", "#98a094", "#6c7a78", "#485860", "#2e3c48"), "#0c1218", "#7fa8a8")
CORDA = Escala(("#c4a878", "#8c7450", "#584836", "#362c28"), "#0c1016")
FERRO = Escala(("#a8b0b4", "#747e88", "#4c5664", "#303846", "#1c222e"), "#0a0e14", "#7f9cac")
VERDE = Escala(("#8fb890", "#5c8c74", "#3c6458"), "#0c1216")
VAZIO = Escala(("#1a1620", "#0a080e"), "#06060a")
CHAO = 113

BASE = dict(q=(0, 0), t=(0, 0), s=(0, 0, 0.0), m1=(88, 84), m2=(98, 74), p1=(60, 113), p2=(76, 113), b=(104, 108), f=0.0, bate=0.0, joelho=0.0)


def pano(sem, f):
    n = k.base.ruido(sem, 6); return lambda s, q: .46 * math.sin(q * .72 + 1.2 * math.sin(s * .06 - f * TAU) + n(s * .3 + 20, q * .3 + 20) * 4) + (n(s * .5 + 9, q + 40) - .5) * .35


def braco(t, ox, oy, mx, my, luz, sem, f, fecha=.6):
    jx, jy = junta(ox, oy, mx, my, 21, 22, 1); a = math.atan2(my - jy, mx - jx); e = eixo(mx, my, a)
    for i, v in enumerate((-1.8, -.6, .7, 1.9)):
        z = 9 * (1 - fecha * .5); t.fio([e(1, v), e(4 + z * .4, v * 1.6 + fecha * 2), e(3 + z, v * 1.4 + fecha * 5)], CARNE, (1, 2, 3), 2.2, 1)
    t.massa([[((ox + jx) / 2, (oy + jy) / 2, 4), (jx, jy, 3.6), ((jx + mx) / 2, (jy + my) / 2, 3.2), (mx, my, 3.6)]], CARNE, k.pele(sem), luz=luz, sem=sem)
    t.massa([[(ox, oy, 8), ((ox + jx) / 2, (oy + jy) / 2, 7.6), (jx, jy, 7.4), (jx + (mx - jx) * .3, jy + (my - jy) * .3 + 1.5, 6.2)]], MANTO, pano(sem + 2, f), luz=luz, sem=sem + 3)
    return e(2, 1)


def sino(t, cx, cy, ang, bate, f):
    """O sino, com a boca para baixo. bate: quanto ele vibra."""
    if bate:
        cx += 1.2 * math.sin(f * TAU * 2) * bate
    e = eixo(cx, cy, ang); n = k.base.ruido(41, 5)

    def forma(x, y):
        dx, dy = x - cx, y - cy; u, v = dx * math.cos(ang) + dy * math.sin(ang), -dx * math.sin(ang) + dy * math.cos(ang); return u, v
    m = {}
    for y in range(int(cy - 30), int(cy + 26)):
        for x in range(int(cx - 30), int(cx + 31)):
            u, v = forma(x, y)
            if not -23 <= v <= 17:
                continue
            z = (v + 23) / 40; la = 9.5 + 6.5 * z ** 1.8 + 4.5 * min(1, z * 3.2) + (2.4 if v > 13 else 0)
            if abs(u) > la:
                continue
            w = u / la; tom = 1.3 + w * 1.9 + (n(x, y) - .5) * 1.3 + (1.3 if int(v) in (-12, -11, 9, 10) else 0) - (1.5 if abs(w + .46) < .10 else 0) + (.6 if v > 13 else 0); m[(x, y)] = max(0, min(5, int(tom)))
    t.limpar(m); t.pousar(m, BRONZE)
    for (x, y), tom in m.items():                                       # zinabre que escorre
        u, v = forma(x, y)
        if n(x * 1.6 + 50, (y - x * .1) * .5) > .66 and tom < 5:
            t.pt(x, y, VERDE, min(2, max(0, tom - 1)))
    x, y = 6.0, 16.0                                                    # a rachadura, por onde se vê o escuro
    while y > -8:
        t.pt(*e(x, y), VAZIO, 1); t.pt(*e(x + 1, y), VAZIO, 0) if int(y) % 3 else None; y -= 1; x += .7 * math.sin(y * .9) + (.25 if y < 4 else -.1)
    t.fio([e(-4, -22), e(-3, -28), e(3, -28), e(4, -22)], BRONZE, (1, 2, 3), 3, 3)
    return e


def sineiro(p):
    t = Cena(152, 120, CHAO); f, j = p["f"], p["joelho"]; hx, hy = 66 + p["q"][0], 82 + p["q"][1] + 18 * j; tx, ty = hx + 6 + p["t"][0], 56 + p["t"][1] + p["q"][1] + 22 * j; sx, sy = tx + 5 + p["s"][0], ty - 15 + p["s"][1] + 10 * j
    m2 = braco(t, tx + 5, ty, *p["m2"], -.34, 60, f)
    # o manto cai reto e termina em farrapos
    barra = [(-19, 0, 5), (-9, 3, 5), (1, 1, 5), (12, 4, 5), (21, 0, 4)]; cad = [[(tx - 2, ty - 1, 13), ((tx + hx) / 2 - 1, (ty + hy) / 2, 14.5), (hx, hy, 15)]]
    for i, (u, c, r) in enumerate(barra):
        z = 2.2 * math.sin((f - i * .13) * TAU); pe = p["p1"][0] if i < 2 else p["p2"][0] if i > 2 else (p["p1"][0] + p["p2"][0]) / 2; ax = hx + u * .7 + (pe - 68) * .45
        cad.append([(hx + u * .5, hy, r + 4), (ax, (hy + CHAO) / 2, r + 2.4), (ax + u * .22 + z, CHAO - 3 - (4 - c), 1.6)])
    t.massa(cad, MANTO, pano(33, f), sem=33, luz=.02)
    t.fio([(hx - 13, hy - 8), (hx, hy - 4), (hx + 13, hy - 8)], CORDA, (1, 2, 1), 2.6, 2.6, linha=0); w = 2 * math.sin(f * TAU); t.fio([(hx + 7, hy - 5), (hx + 8 + w * .4, hy + 6), (hx + 7 + w, hy + 17)], CORDA, (0, 1, 2), 2.4, 1.4)
    t.massa([[(tx - 11, ty + 1, 8), (tx, ty - 3, 9), (tx + 11, ty + 2, 7)], [(tx - 9, ty + 4, 7), (tx - 13, ty + 13, 3)]], MANTO, pano(37, f), sem=37, luz=.10)
    sino(t, sx, sy, p["s"][2], p["bate"], f)
    # corda e badalo
    m1 = p["m1"]; bx, by = p["b"]; g = eixo(m1[0], m1[1], 0)(2, 2); folga = max(0, 34 - math.hypot(bx - g[0], by - g[1])) * .5
    t.fio([g, ((g[0] + bx) / 2, (g[1] + by) / 2 + folga), (bx, by - 5)], CORDA, (0, 1, 2), 2.2, 2.2)
    t.massa([[(bx, by - 5, 2.4), (bx + .5, by, 6.4)]], FERRO, k.pele(91, 3), sem=91)
    braco(t, tx - 5, ty + 2, *m1, .08, 63, f, .9)
    im = t.imagem()
    if p["bate"]:                                                       # o som se vê: arcos curtos em volta do sino
        q = im.load()
        for r in (27, 33):
            for a in range(0, 360, 4):
                if math.sin(math.radians(a * 2) + f * 9 + r) > .25:
                    x, y = int(sx + r * math.cos(math.radians(a))), int(sy + r * .9 * math.sin(math.radians(a)))
                    if 0 <= x < 152 and 0 <= y < 120 and not q[x, y][3]:
                        q[x, y] = BRONZE[0] if r == 27 else BRONZE[1]
    return im


def partes():
    B = BASE; s = lambda f, z=0.0: math.sin((f - z) * TAU); L = {}
    J = muda(B, joelho=1.0, q=(0, 3), t=(3, 8), s=(3, 15, .10), m1=(92, 107), m2=(98, 103), b=(110, 107))
    L["disfarce"] = [sineiro(muda(J, f=i * .5, t=(3, 8 + i * .7))) for i in (0, 1)]
    L["acordar"] = [sineiro(muda(J, joelho=1 - z, q=(0, 3 * (1 - z)), t=(3 * (1 - z), 8 * (1 - z)), s=(3 * (1 - z), 15 * (1 - z), .10 - .34 * math.sin(z * math.pi)), m1=(92 - 4 * z, 107 - 23 * z), m2=(98, 103 - 29 * z), f=z, bate=.8 if 0 < z < 1 else 0)) for z in (.1, .4, .7, 1)]
    # escuta: a cabeça pende para um lado e para o outro
    L["parado"] = [sineiro(muda(B, q=(.5 * s(f, .1), .8 * s(f)), t=(.6 * s(f, .1), .7 * s(f, .1)), s=(1.6 * s(f, .2), .6 * s(f, .2), .20 * s(f, .2)), m1=(88 + s(f, .2), 85 + s(f, .1)), m2=(97 + s(f, .3), 76 + s(f, .2)), b=(105 + 1.5 * s(f, .3), 108), f=f)) for f in (i / 8 for i in range(8))]

    def passo(f):
        a, z = s(f), s(f, .5); la, lz = max(0, s(f, .25)), max(0, s(f, .75))
        return muda(B, q=(2 + s(2 * f), 1.6 * abs(s(f))), t=(5 + s(f, .1), 1.2 * abs(s(f, .1))), s=(3 + s(f, .2), .8, .14 + .10 * s(f, .2)), p1=(68 + 13 * a, 113 - 3 * la), p2=(68 + 13 * z, 113 - 3 * lz), m1=(80 - 2 * z, 88 + a), m2=(108 + 2 * a, 62 + 2 * z), b=(54 - 3 * s(f, .3), 109), f=f)
    L["andar"] = [sineiro(passo(i / 8)) for i in range(8)]
    # golpe: gira o badalo por cima e desce com tudo
    a1 = muda(B, q=(-3, 1), t=(-5, -1), s=(-2, 0, -.18), m1=(60, 44), m2=(96, 62), b=(38, 36), p1=(52, 113), p2=(82, 113), f=.1)
    L["aviso"] = [sineiro(muda(a1, m1=(66, 62), b=(42, 70))), sineiro(a1), sineiro(muda(a1, m1=(62, 34), b=(46, 14), f=.3, s=(-3, 0, -.26))), sineiro(muda(a1, m1=(64, 32), b=(60, 8), f=.45, s=(-3, 0, -.30)))]
    g1 = muda(B, q=(5, 5), t=(12, 8), s=(6, 5, .34), m1=(112, 80), m2=(92, 86), b=(136, 107), p1=(50, 113), p2=(94, 113), f=.6)
    L["golpe"] = [sineiro(muda(g1, q=(2, 2), t=(6, 2), m1=(104, 46), b=(126, 34), s=(3, 1, .1))), sineiro(g1), sineiro(muda(g1, f=.7, t=(12, 9), s=(6, 6, .38))), sineiro(muda(g1, f=.85, q=(3, 4), t=(8, 6), m1=(106, 84), b=(132, 108), s=(4, 4, .28)))]
    w1 = muda(B, q=(2, 4), t=(7, 7), s=(5, 6, .36), m1=(98, 96), m2=(90, 94), b=(118, 108), f=.1); L["cansado"] = [sineiro(muda(w1, f=i / 3, t=(7, 7 + s(i / 3)))) for i in range(3)]
    d1 = muda(B, q=(-2, 2), t=(-4, 1), s=(-5, 1, -.50), m1=(74, 88), m2=(92, 76), bate=1, f=.2); L["tonto"] = [sineiro(d1), sineiro(muda(d1, q=(2, 3), t=(3, 2), s=(6, 3, .50), m1=(84, 90), m2=(100, 82), f=.7))]
    # morte: o corpo some dentro do manto e o sino cai sozinho
    n1 = muda(B, q=(-3, 0), t=(-6, -2), s=(-6, -2, -.6), m1=(56, 60), m2=(104, 50), b=(44, 100), bate=1, f=.1); n2 = muda(B, joelho=.6, q=(0, 5), t=(4, 6), s=(4, 8, .5), m1=(92, 104), m2=(102, 98), b=(112, 108), f=.3)
    L["morte"] = [sineiro(n1), sineiro(n2), sineiro(muda(J, s=(6, 18, .5), f=.5)), resto(0), resto(.3, 1), resto(.6), resto(.85), resto(1)]
    h1 = muda(B, q=(-4, 0), t=(-6, -1), s=(-5, -1, -.42), m1=(70, 76), m2=(90, 66), bate=1, f=.1); h2 = muda(h1, q=(-5, 2), s=(-3, 1, -.30), f=.3, bate=.6)
    L["dano"] = [fx.clarao(sineiro(h1)), sineiro(h2), sineiro(muda(B, q=(-4, 3), t=(-2, 2), s=(1, 2, .20), f=.55)), sineiro(muda(B, q=(-2, 1), s=(0, 1, .08), f=.8))]
    # toca o próprio sino: dá com o badalo na cabeça
    c1 = muda(B, q=(0, 0), t=(0, -1), s=(0, 0, .10), m1=(104, 58), m2=(94, 70), b=(122, 60), f=.1)
    L["aviso2"] = [sineiro(muda(c1, m1=(98, 72), b=(118, 88))), sineiro(c1), sineiro(muda(c1, m1=(110, 46), b=(130, 36), f=.4, s=(-1, 0, -.06)))]
    c2 = muda(B, t=(1, 0), s=(-3, 0, -.24), m1=(98, 48), m2=(92, 68), b=(98, 42), bate=1.4, f=.6); L["golpe2"] = [sineiro(c2), sineiro(muda(c2, f=.75, s=(2, 0, .16), b=(106, 48))), sineiro(muda(c2, f=.9, s=(-2, 0, -.14), b=(112, 58), bate=1))]
    # varre em volta: gira a corda rente ao chão
    o1 = muda(B, q=(-2, 5), t=(-2, 4), s=(0, 3, .06), m1=(52, 86), m2=(98, 80), b=(20, 100), p1=(50, 113), p2=(86, 113), f=.1)
    L["aviso3"] = [sineiro(muda(o1, m1=(66, 88), b=(38, 104))), sineiro(o1), sineiro(muda(o1, m1=(46, 82), b=(12, 94), f=.35))]
    L["golpe3"] = [sineiro(muda(o1, t=(3, 6), m1=(84, 94), b=(72, 111), s=(2, 4, .2), f=.5)), sineiro(muda(o1, q=(4, 5), t=(8, 6), m1=(112, 84), b=(142, 98), s=(5, 4, .3), f=.65)), sineiro(muda(o1, q=(2, 4), t=(2, 4), m1=(96, 76), b=(132, 74), s=(0, 3, .05), f=.8))]
    return L


def resto(some, bate=0):
    """Só o sino no chão, em cima do pano. No fim, até ele perde a cor e se desfaz."""
    t = Cena(152, 120, CHAO); x = 78
    if some < .8:
        t.massa([[(x - 30, 111, 3), (x - 14, 107, 6), (x + 4, 105, 8), (x + 20, 109, 5), (x + 34, 112, 2)]], MANTO, pano(34, some), sem=34, luz=.05)
    sino(t, x + 4, 95, .16 - .10 * min(1, some * 2), bate, some); im = t.imagem()
    if some > .5:
        n = k.base.ruido(8, 2); q = im.load(); f = (some - .5) * 1.5
        for y in range(120):
            for z in range(152):
                if q[z, y][3] and n(z * .9, y * .9) < f:
                    q[z, y] = (0, 0, 0, 0)
    return im
