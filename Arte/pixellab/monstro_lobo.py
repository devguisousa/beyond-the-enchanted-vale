"""Lobisomem: magro, ombros altos, pelo em tufos e braços compridos demais. Célula 128x96, pés em y=89."""
import math
import corpo as k
import corpo_efeitos as fx
from corpo import Cena, Escala, eixo, junta, muda, TAU

PELO = Escala(("#a39b90", "#5a5661", "#383645", "#252432", "#191825", "#100f19"), "#07070f", "#5c7c9c")
JUBA = Escala(("#cabda8", "#8d8079", "#51495a", "#312e3e", "#1e1b2a", "#12111c"), "#07070f", "#5c7c9c")
COURO = Escala(("#957d74", "#665258", "#45394a", "#2c2635", "#1c1927"), "#07070f")
OSSO = Escala(("#efe6cc", "#bdb094", "#7f7466", "#4a4448"), "#0d0c16")
BOCA = Escala(("#b8484a", "#7a2430", "#40141f", "#1c0a12"), "#0a0a14")
OLHO = Escala(("#fff0a0", "#f0a832", "#a8541e"), "#0a0a14")

BASE = dict(q=(0, 0), t=(5, 5), c=(3, 6, .10), p1=(36, 0, 0.0), p2=(52, 0, 0.0), m1=(55, 77), m2=(74, 74), boca=0.0, olho=1, pelo=0.0, cauda=(0, 0), abre=.35, orelha=0.0)


def perna(t, qx, qy, pe, luz, sem):
    """Pata de cão: coxa larga, jarrete para trás e o peso nos dedos."""
    px, sobe, dobra = pe; y = 87 - sobe; ax, ay = px - 7 - dobra * 3, y - 11 + dobra * 5; jx, jy = junta(qx, qy, ax, ay, 15, 13, -1)
    t.massa([[(ax, ay, 3.4), (px - 4, y - 5, 2.9), (px, y - 1, 3)], [(px - 1, y - 1, 3), (px + 5, y, 2.4)]], PELO, k.pelo(sem + 1, 6, 2), luz=luz - .05, sem=sem + 1)
    t.massa([[(qx, qy, 8.6), ((qx + jx) / 2 + 1, (qy + jy) / 2, 8), (jx, jy, 5.2), (ax, ay, 3)]], PELO, k.pelo(sem, 8, 2.3), luz=luz, farpa=2.6, passo=6.5, sem=sem)
    for i, d in enumerate((2, 5, 8)):
        t.fio([(px + d, y + (i == 1)), (px + d + 2.4, y + 1)], OSSO, (1, 0) if i else (2, 1), 1, 1, linha=0)


def braco(t, ox, oy, mx, my, luz, sem, abre, solda=None, lado=1):
    jx, jy = junta(ox, oy, mx, my, 18, 18, lado); e = eixo(mx, my, math.atan2(my - jy, mx - jx))
    t.massa([[(ox, oy, 7.6), ((ox + jx) / 2, (oy + jy) / 2, 6.2), (jx, jy, 4.4), ((jx + mx) / 2, (jy + my) / 2, 4.9), (mx, my, 3.2)]], PELO, k.pelo(sem, 8, 2.2), luz=luz, farpa=2.7, passo=7, solda=solda, sem=sem)
    t.massa([[(*e(0, 0), 3.4), (*e(4, 0), 3.6)]], COURO, k.pele(sem), luz=luz, sem=sem + 2, solda=[(*e(-2, 0), 4)])
    for i, v in enumerate((-1.5, -.5, .5, 1.5)):                        # dedos e garras que se abrem
        a = v * abre; d = e(4 + 2 * math.cos(a), v * 1.6); z = e(8.6 - abs(v) * .8, v * 1.7 + 5 * math.sin(a)); g = e(13.5 - abs(v), v * 1.5 + 8.5 * math.sin(a) + 1.2)
        t.fio([d, z], COURO, (1, 2), 2, 2, solda=[(*e(4, 0), 4.5)]); t.fio([z, ((z[0] + g[0]) / 2 + .4, (z[1] + g[1]) / 2 - .4), g], OSSO, (1, 0, 0), 1.6, 1)
    return jx, jy


def cabeca(t, x, y, a, boca, olho, orelha, pelo):
    e = eixo(x, y, a); P = lambda u, v, r, *z: (*e(u, v), r, *z)
    o = eixo(*e(-1, -7), a - 1.05 - orelha); t.massa([[(*o(-1, 0), 2.8), (*o(5, .3), 2.2), (*o(11, 0), .5)]], PELO, k.pelo(91, 6, 2), luz=-.35, sem=91)
    m = eixo(*e(3, 3.4), a + boca * .62); M = lambda u, v, r, *z: (*m(u, v), r, *z)       # mandíbula com dobradiça
    if boca > .15:
        t.massa([[M(1, -1, 3), M(9, -2, 2.4)]], BOCA, luz=-.5, sem=92, linha=0)
    t.massa([[M(-2, 1, 3.6), M(5, 1.2, 2.8), M(13, .4, 1.7)]], PELO, k.pelo(93, 5, 2), luz=-.22, farpa=.8, sem=93)
    if boca > .15:
        t.fio([m(3, -1), m(8, -1.6), m(11, -1.4)], BOCA, (0, 0, 0), 2, 1, linha=0)
        for u, c in ((13, 4), (10, 2), (7, 2.4), (4, 1.6)):
            t.fio([m(u, -.6), m(u - .3, -.6 - c)], OSSO, (1, 0), 1, 1, linha=0)
    # crânio achatado, focinho comprido com ruga de rosnado
    t.massa([[P(-6, -1, 7.4), P(1, -3, 6.6), P(7, -2.4, 4.4)], [P(5, -.6, 4.2), P(12, -.4, 3.1), P(18, .2, 2.5)]], PELO, k.pelo(94, 5.5, 2), solda=[(*e(-12, 5), 9)], sem=94, luz=.04)
    t.fio([e(17.6, -2.4), e(20.6, -1.4)], PELO, (5, 5), 2.6, 2, linha=0); t.pt(*e(17.6, -2.8), PELO, 1)
    for u in (8, 11, 14):
        t.ruga([e(u, -3.4), e(u + 1.4, -1)])
    n = 5 if boca > .15 else 4
    for i in range(n):                                                  # dentes de cima, desiguais
        u = 17 - i * 2.9; t.fio([e(u, 2), e(u - .4, 2 + (4.4 if i == 0 else 3 if i == 2 else 1.6) * (1 if boca > .15 else .62))], OSSO, (0, 1), 1.4 if i in (0, 2) else 1, 1, linha=0)
    if boca <= .15:
        t.ruga([e(4, 3.6), e(10, 2.8), e(18, 2.8)], 2)
    for u, v in ((3, -3), (4, -3), (5, -3), (6, -2), (4, -2), (5, -2), (3, -4), (2, -4), (5, -1), (4, -1)):      # olho afundado sob a testa
        t.pt(*e(u, v + 1), PELO, 5, True)
    if olho:
        t.pt(*e(4, -1), OLHO, 1); t.pt(*e(5, -1), OLHO, 0); t.pt(*e(3, -2), OLHO, 2) if olho > 1 else None; t.pt(*e(5, 0), OLHO, 1) if olho > 1 else None
    t.massa([[P(0, -5.2, 1.6), P(4, -4.4, 1.8), P(7, -3.2, 1.2)]], PELO, luz=.22, sem=95, sombra=False)
    o = eixo(*e(-4, -6), a - 1.62 - orelha); t.massa([[(*o(-1, 0), 3.6), (*o(6, .5), 2.8), (*o(14, -.6), .5)]], PELO, k.pelo(96, 6, 2), sem=96); t.fio([o(1, .6), o(8, .4)], COURO, (3, 4), 2, 1, linha=0); t.pt(*o(7, 2.4), PELO, 5)
    for i, (u, v, c) in enumerate(((-5, 3, 9), (-2, 6, 8), (-8, 0, 9), (1, 7, 6))):       # barba que escorre pela garganta
        p = e(u, v); t.fio([p, (p[0] - 2 + pelo * .5, p[1] + c * .6), (p[0] - 3 + pelo, p[1] + c)], JUBA, (1, 2, 3), 3, 1, solda=[(*p, 4)])


def lobo(p):
    t = Cena(128, 96, 89); D = 16; (dq, eq), (dt, et), (dc, ec, ac) = p["q"], p["t"], p["c"]; qx, qy = D + 36 + dq, 56 + eq; tx, ty = D + 48 + dq * .6 + dt, 36 + eq + et; cx, cy = D + 62 + dq * .5 + dt + dc, 24 + eq + et + ec; f = p["pelo"]; r, z = p["cauda"]
    t.massa([[(qx - 4, qy, 3.6), (qx - 11, qy + 4 + z * .3, 4.4), (qx - 18 + r * .4, qy + 1 + z * .7, 4.2), (qx - 25 + r, qy - 6 + z, 1)]], PELO, k.pelo(31, 7, 2), luz=-.2, farpa=2.4, passo=5, sem=31)
    perna(t, qx + 5, qy + 3, (p["p2"][0] + D, *p["p2"][1:]), -.42, 51); braco(t, tx + 9, ty + 3, p["m2"][0] + D, p["m2"][1], -.40, 61, p["abre"], lado=1)
    # cintura funda, costelas e o dorso arqueado
    t.massa([[(qx, qy, 8.6), (qx + 5, qy - 9, 6.8), (tx, ty + 3, 11.4), (tx + 3, ty - 5, 9)], [(tx + 3, ty - 3, 8.5), (cx - 6, cy + 4, 7)]], PELO, k.pelo(71, 8, 2.4), luz=-.07, farpa=3.0, passo=7, sem=71)
    t.massa([[(tx + 8, ty + 1, 5.6), (tx + 6, ty + 9, 5), ((qx + tx) / 2 + 6, qy - 7, 3.4)]], COURO, k.pele(72), luz=-.06, sem=72, linha=0, sombra=False)
    for i in range(4):
        t.ruga([(tx + 2 - i * .8, ty + 4 + i * 3.2), (tx + 7 - i * .6, ty + 5.4 + i * 3), (tx + 12 - i * 1.4, ty + 3.4 + i * 3)], 2 if i % 2 else 1)
    perna(t, qx - 1, qy + 3, (p["p1"][0] + D, *p["p1"][1:]), -.07, 54)
    dorso = ((-3, -9, 10), (-7, -5, 11), (-10, 0, 10), (-11, 5, 9), (1, -11, 9), (5, -12, 8))
    for i, (u, v, c) in enumerate(dorso):                               # espinhaço eriçado
        a, b = tx + u, ty + v; t.fio([(a + 2, b + 2), (a - c * .5 + f * .4, b - 2.4 + (i % 2)), (a - c + f, b - 1 + c * .3)], JUBA, (1, 2, 3), 3.4, 1, solda=[(a + 2, b + 3, 5)])
    cabeca(t, cx, cy, ac, p["boca"], p["olho"], p["orelha"], f)
    t.massa([[(cx - 8, cy - 1, 5.6), (tx + 4, ty - 5, 7), (tx + 5, ty + 2, 4)]], JUBA, k.pelo(75, 7, 2.6), luz=-.02, farpa=3.2, passo=5, sem=75, solda=[(tx - 3, ty - 6, 9)])
    braco(t, tx - 3, ty, p["m1"][0] + D, p["m1"][1], .06, 64, p["abre"], [(tx - 4, ty - 6, 10)], lado=1); im = t.imagem()
    if p["olho"]:
        e = eixo(cx, cy, ac); k.brilho(im, *e(4.6, -1), OLHO[1], 2 + (p["olho"] > 1), .4)
    return im


GARRA = [k.base.c(x) for x in ("#fbf4e0", "#c4beb4", "#7e8290")]


def riscos(im, cx, cy, raio, a0, a1):
    """Quatro cortes no ar, um por garra."""
    for i, d in enumerate((0, 4, 8, 12)):
        fx.rastro(im, cx, cy + i, raio - d, 2.6 - i * .3, a0 + i * .06, a1 - i * .1, GARRA, 5 + i, .95, False)
    return im


def partes():
    B = BASE; s = lambda f, z=0.0: math.sin((f - z) * TAU); L = {}
    # ofega curvado; a orelha treme uma vez, a cauda e o pelo chegam atrasados
    L["parado"] = [lobo(muda(B, q=(0, .6 * s(f, .05)), t=(5 + .5 * s(f, .08), 5 + 1.3 * s(f)), c=(3 + .8 * s(f, .2), 6 + .9 * s(f, .2), .10 + .05 * s(f, .22)), m1=(55 + .5 * s(f, .2), 77 + 1.1 * s(f, .12)), m2=(74 + .4 * s(f, .3), 74 + .9 * s(f, .18)), pelo=1.4 * s(f, .3), cauda=(1.6 * s(f, .1), 2.4 * s(f, .25)), orelha=.35 if i == 5 else 0, boca=.2 if i in (2, 3) else 0)) for i, f in enumerate(j / 8 for j in range(8))]

    def correr(f):
        """Corrida baixa: as costas dobram e esticam, as mãos quase tocam o chão."""
        a, z = fx.passo(f, 15, 11, .5), fx.passo(f + .42, 15, 11, .5); q = math.cos((f - .1) * TAU); e = s(f, .1)
        d = lambda p: .9 * min(1, p[1] / 8)
        return lobo(muda(B, q=(1 + 2 * e, 3 + 1.8 * math.cos((2 * f - .15) * TAU)), t=(9 + 2.4 * q, 9 + 1.6 * math.cos((2 * f - .3) * TAU)), c=(3 + 1.6 * math.cos((f - .25) * TAU), 6 - 1.2 * q, .16 + .08 * math.cos((f - .3) * TAU)), p1=(36 + a[0], a[1], d(a)), p2=(46 + z[0], z[1], d(z)), m1=(68 - a[0] * .95, 77 - 6 * max(0, s(f, .30))), m2=(76 - z[0] * .9, 76 - 6 * max(0, s(f + .42, .30))), boca=.28 + .14 * q, pelo=-3 - 2 * e, cauda=(-1.5 - 1.5 * q, 3.5 * s(f, .3) - 1), abre=.28, orelha=.5))
    L["andar"] = [correr(j / 8) for j in range(8)]
    # aviso: encolhe até quase deitar, garras abertas, e treme de força
    a1 = muda(B, q=(-3, 6), t=(-1, 7), c=(-2, 5, .02), m1=(52, 76), m2=(66, 76), boca=.2, pelo=2, cauda=(2, -4), orelha=.6, p1=(33, 0, .3), p2=(52, 0, .3))
    a2 = muda(a1, q=(-6, 12), t=(-3, 10), c=(-1, 6, .06), m1=(43, 80), m2=(62, 82), boca=.45, pelo=3, cauda=(4, -9), olho=2, abre=.55, orelha=.9)
    a3 = muda(a2, q=(-8, 14), t=(-4, 11), c=(-1, 6, -.04), m1=(38, 80), m2=(58, 83), boca=.75, pelo=1, cauda=(5, -12), abre=.65); a4 = muda(a3, q=(-7, 14), t=(-5, 11), c=(-2, 7, 0), pelo=3, cauda=(4, -10), m1=(39, 81), boca=.6)
    L["aviso"] = [lobo(p) for p in (a1, a2, a3, a4)]
    # golpe: estica inteiro no ar, rasga de cima para baixo e pisa
    g1 = muda(B, q=(1, 0), t=(12, -1), c=(4, 2, .02), m1=(66, 19), m2=(87, 32), p1=(20, 4, .9), p2=(34, 9, .9), boca=.9, olho=2, pelo=-6, cauda=(-3, 9), abre=.6, orelha=1.0)
    g2 = muda(B, q=(4, -6), t=(15, 1), c=(4, 3, .10), m1=(84, 30), m2=(88, 48), p1=(25, 13, 1.0), p2=(42, 17, .9), boca=1, olho=2, pelo=-7, cauda=(-4, 12), abre=.6, orelha=1.0)
    g3 = muda(B, q=(6, 0), t=(15, 9), c=(3, 7, .24), m1=(84, 66), m2=(76, 72), p1=(35, 5, .5), p2=(58, 2, .2), boca=.8, olho=2, pelo=-3, cauda=(-2, 8), abre=.5, orelha=.8)
    g4 = muda(B, q=(5, 9), t=(13, 14), c=(2, 9, .30), m1=(72, 82), m2=(80, 82), p1=(36, 0, .1), p2=(59, 0, 0), boca=.4, pelo=4, cauda=(1, -4), abre=.4, orelha=.4)
    L["golpe"] = [lobo(g1), riscos(lobo(g2), 82, 42, 36, -1.9, -.1), riscos(lobo(g3), 82, 46, 36, -.75, .85), fx.poeira(lobo(g4), 80, 88, .3, 26, lascas=3)]
    # cansado: uma mão no chão, a língua de fora, o peito bombeando
    c0 = muda(B, q=(2, 7), t=(7, 10), c=(1, 7, .20), m1=(66, 83), m2=(74, 80), p1=(35, 0, 0), p2=(55, 0, 0), boca=.45, cauda=(0, 6), orelha=.7)
    L["cansado"] = [lobo(c0), lobo(muda(c0, t=(6, 7.6), c=(1, 6, .12), boca=.62, pelo=1, cauda=(1, 7))), lobo(muda(c0, t=(7, 9), c=(1, 8, .24), boca=.35, pelo=-1, cauda=(0, 5)))]
    d0 = muda(B, q=(-3, 5), t=(-3, 6), c=(-4, 5, -.38), m1=(52, 78), m2=(66, 76), olho=0, boca=.5, pelo=2, orelha=1.0, cauda=(2, 8), p1=(32, 0, 0), p2=(53, 0, .2)); L["tonto"] = [lobo(d0), lobo(muda(d0, q=(0, 6), t=(4, 7), c=(3, 9, .30), m1=(60, 80), m2=(70, 78), pelo=-3, cauda=(-1, 6)))]
    # morte: uiva para o alto, dobra, tomba de lado e o pelo apaga até virar cinza
    m1 = muda(B, q=(-4, 3), t=(-5, -1), c=(-6, 1, -.95), m1=(36, 62), m2=(66, 58), boca=.9, olho=2, pelo=5, cauda=(3, -4), abre=.7, orelha=1.1, p2=(54, 2, .3))
    m2 = muda(B, q=(-1, 11), t=(-1, 9), c=(-2, 6, -.50), m1=(46, 82), m2=(66, 82), boca=.6, olho=1, pelo=4, cauda=(0, 6), orelha=1.1, p1=(38, 0, 1.2), p2=(50, 0, 1.2))
    m3 = muda(B, q=(-2, 19), t=(10, 20), c=(3, 9, .30), m1=(62, 87), m2=(86, 86), boca=.4, olho=0, pelo=-4, cauda=(-1, 9), orelha=.8, p1=(34, 0, 1.4), p2=(46, 0, 1.4))
    m4 = muda(B, q=(-4, 24), t=(11, 25), c=(5, 7, .10), m1=(66, 88), m2=(92, 87), boca=.3, olho=0, pelo=1, cauda=(-3, 9), orelha=1.2, p1=(30, 0, 1.6), p2=(42, 0, 1.6), abre=.2)
    cai = lobo(m4); cinza = fx.recolorir(cai, CINZA, 1.1, 5)
    L["morte"] = [lobo(m1), lobo(m2), fx.poeira(lobo(m3), 82, 88, .25, 26, lascas=0), cai, fx.recolorir(cai, CINZA, .5, 5), soprar(cinza, .22), soprar(cinza, .48), soprar(cinza, .74)]
    h1 = muda(B, q=(-3, 2), t=(-5, 1), c=(-5, 0, -.45), m1=(50, 66), m2=(66, 62), boca=.7, pelo=4, orelha=1.0, cauda=(3, -3), abre=.6)
    h2 = muda(B, q=(-7, 5), t=(-9, 5), c=(-6, 3, -.55), m1=(38, 66), m2=(58, 60), boca=.6, olho=0, pelo=6, orelha=1.2, cauda=(5, -6), abre=.7, p1=(29, 0, .2), p2=(46, 4, .6))
    h3 = muda(B, q=(-5, 7), t=(-4, 9), c=(-1, 7, .20), m1=(54, 80), m2=(68, 79), boca=.3, pelo=-3, orelha=.8, cauda=(1, 6), p1=(31, 0, 0), p2=(50, 0, .2)); h4 = muda(B, q=(-2, 2), t=(3, 7), c=(2, 7, .14), m1=(53, 79), m2=(73, 76), pelo=-1, orelha=.3, cauda=(0, 3), p1=(34, 0, 0), boca=.15)
    L["dano"] = [fx.clarao(lobo(h1)), lobo(h2), lobo(h3), lobo(h4)]
    # garras: uma mão depois da outra, avançando
    j1 = muda(B, q=(0, 3), t=(3, 4), c=(1, 5, .04), m1=(46, 46), m2=(76, 70), boca=.6, olho=2, abre=.6, pelo=2, orelha=.9, cauda=(2, -4), p2=(54, 0, .2)); j2 = muda(j1, q=(-2, 4), t=(0, 4), m1=(41, 36), boca=.8, pelo=3, abre=.7)
    L["aviso2"] = [lobo(j1), lobo(j2)]
    n1 = muda(B, q=(5, 2), t=(13, 7), c=(3, 6, .20), m1=(86, 64), m2=(66, 44), p1=(33, 3, .4), p2=(58, 0, .1), boca=.9, olho=2, pelo=-5, abre=.6, orelha=1.0, cauda=(-2, 7)); n2 = muda(B, q=(4, 1), t=(11, 3), c=(3, 3, .08), m1=(66, 70), m2=(74, 26), p1=(40, 0, .2), p2=(56, 4, .5), boca=.7, olho=2, pelo=-2, abre=.7, orelha=.9, cauda=(-1, 5))
    n3 = muda(B, q=(7, 3), t=(15, 8), c=(3, 7, .24), m1=(60, 66), m2=(92, 66), p1=(36, 4, .5), p2=(62, 0, 0), boca=1, olho=2, pelo=-6, abre=.6, orelha=1.0, cauda=(-3, 9)); n4 = muda(B, q=(5, 6), t=(12, 11), c=(2, 8, .24), m1=(70, 80), m2=(84, 80), p1=(36, 0, .1), p2=(58, 0, 0), boca=.4, pelo=3, abre=.4, orelha=.5, cauda=(1, 0))
    L["golpe2"] = [riscos(lobo(n1), 80, 44, 34, -1.7, .5), lobo(n2), riscos(lobo(n3), 84, 46, 34, -1.5, .7), lobo(n4)]
    # uivo: puxa o ar com a cabeça baixa e joga o focinho para o céu
    w1 = muda(B, q=(-1, 5), t=(2, 7), c=(0, 8, .34), m1=(52, 80), m2=(68, 78), boca=.1, pelo=2, orelha=.8, cauda=(1, 2)); w2 = muda(B, q=(-3, 3), t=(-3, 2), c=(-5, 0, -.62), m1=(44, 70), m2=(66, 66), boca=.3, pelo=4, orelha=1.0, cauda=(3, -4), abre=.5)
    L["aviso3"] = [lobo(w1), lobo(w2)]; w3 = muda(B, q=(-4, 2), t=(-5, -1), c=(-6, 0, -1.02), m1=(38, 64), m2=(68, 58), boca=.95, olho=2, pelo=5, orelha=1.2, cauda=(4, -7), abre=.75, p2=(52, 0, 0))
    L["golpe3"] = [lobo(w3), lobo(muda(w3, t=(-6, -2), c=(-6, -1, -1.10), boca=1, pelo=3, m1=(37, 62))), lobo(muda(w3, t=(-4, 0), boca=.8, pelo=6, m2=(69, 60)))]
    return L


CINZA = [k.base.c(x) for x in ("#b9b2a8", "#8c8786", "#646268", "#45454f", "#2e2e3a", "#1a1a26")]


def soprar(im, f, sem=12):
    """O corpo vira cinza e o vento leva: some por cima e solta flocos para a esquerda."""
    n = k.base.ruido(sem, 4.5); n2 = k.base.ruido(sem + 3, 1); o = fx.deslocar(im, 0, 0); px, q = o.load(), im.load(); x0, y0, x1, y1 = im.getbbox()
    for y in range(y0, y1):
        for x in range(x0, x1):
            h = (y - y0) / (y1 - y0) * .55 + n(x, y) * .45
            if q[x, y][3] and h < f * 1.15:
                px[x, y] = (0, 0, 0, 0)
                v = (f * 1.15 - h); a, z = int(x - 26 * v - 10 * n(y, x) * v), int(y - 34 * v)
                if n2(x, y) > .93 and v < .55 and 0 <= a < im.width and 0 <= z < im.height and not q[a, z][3]:
                    px[a, z] = CINZA[1 if n2(y, x) > .5 else 2]
    return o


if __name__ == "__main__":
    import sys
    sys.path.insert(0, sys.argv[1]); import ver
    P = partes(); ver.prancha([lobo(BASE), P["andar"][1], P["aviso"][2], P["golpe"][0], P["morte"][3], P["morte"][0]], "t.png", 5, 3, False)
