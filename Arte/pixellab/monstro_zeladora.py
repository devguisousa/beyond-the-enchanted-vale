"""Zeladora: a curandeira de pedra das casas de cura. Não ataca: alcança, segura e põe de volta na cama. Célula 104x120.

Na luz, é uma estátua de mãos juntas. No escuro, desliza sem mexer os pés, com os braços abertos e a cabeça de lado, como quem
encontra uma criança fora da cama. O rosto é liso: só a dobra do véu e uma rachadura.
"""
import math
import corpo as k
import corpo_efeitos as fx
from corpo import Cena, Escala, eixo, junta, muda, TAU

MARMORE = Escala(("#e6eadc", "#c0c9be", "#94a29e", "#687a80", "#465664", "#2c3846"), "#0c1018", "#8fc4c0")
PELE = Escala(("#f0f2e6", "#ccd4c8", "#9caaa6", "#6e8086", "#4a5a68"), "#0c1018", "#8fc4c0")
COBRE = Escala(("#a4dcc0", "#62ac94", "#3a7468", "#264c4a"), "#0c1018")
ERVA = Escala(("#b6c878", "#6c9858", "#3f6a4c", "#284840"), "#0c1018")
VAZIO = Escala(("#1c2430", "#0e131c"), "#080a10")
CHAO = 112

BASE = dict(q=(0, 0), t=(0, 0), c=(0, 0, 0.0), m1=(62, 70), m2=(64, 68), abre=0.0, f=0.0, vira=0.0, racha=0.0)


def dobras(sem, f, forte=.62):
    n = k.base.ruido(sem, 6); return lambda s, q: forte * math.sin(q * .85 + 1.1 * math.sin(s * .05 - f * TAU) + n(s * .2 + 20, q * .3 + 20) * 3) + (n(s * .5 + 9, q + 40) - .5) * .3


def braco(t, ox, oy, mx, my, luz, sem, f, abre):
    jx, jy = junta(ox, oy, mx, my, 18, 19, 1); a = math.atan2(my - jy, mx - jx); e = eixo(mx, my, a)
    for v, comp in ((-2.0, 8), (-.7, 10), (.7, 10), (2.0, 8)):          # dedos compridos, juntos ou abertos
        t.fio([e(1, v), e(comp * .55, v * (1.2 + abre)), e(comp, v * (1.3 + abre * 1.6) + abre)], PELE, (0, 1, 2), 2.0, 1)
    t.fio([e(0, 2.4), e(3, 4 + abre), e(5, 4.6 + abre * 2)], PELE, (1, 2), 2, 1)
    t.massa([[((jx + mx) / 2, (jy + my) / 2, 3.0), (mx, my, 3.0)]], PELE, k.pele(sem), luz=luz, sem=sem)
    # manga larga que pende
    pende = 7 + 3 * math.sin((f + sem * .1) * TAU) * .5; t.massa([[(ox, oy, 6.6), (jx, jy, 6.2), ((jx + mx) / 2, (jy + my) / 2 + 1, 5.8)], [(jx, jy + 2, 5), ((jx + mx) / 2 - 1, (jy + my) / 2 + pende, 3)]], MARMORE, dobras(sem + 2, f), luz=luz, sem=sem + 3)


def cabeca(t, p, cx, cy):
    a = p["c"][2]; e = eixo(cx, cy, a); P = lambda u, w, r: (*e(u, w), r); f = p["f"]
    # véu que cai atrás
    t.massa([[P(-3, -4, 9), P(-7, 6, 8), P(-9, 18 + math.sin(f * TAU), 6), P(-11, 29 + 1.5 * math.sin((f - .1) * TAU), 3)]], MARMORE, dobras(71, f), luz=-.18, sem=71)
    t.massa([[P(1, -5, 6.4), P(2, 1, 6.0), P(3.4, 6, 4.0)]], PELE, k.pele(72), luz=.16, sem=72)          # rosto liso
    t.massa([[P(-6, 3, 5), P(-5, -6, 6.6), P(0, -11, 6), P(5, -10, 4)]], MARMORE, dobras(73, f, .4), luz=.06, sem=73)
    # onde estariam os olhos, só a sombra da testa e uma dobra
    for u in range(1, 8):
        t.pt(*e(u, -4 + (u in (1, 7))), PELE, 3 if u in (2, 3, 5, 6) else 2, True)
    t.pt(*e(6, 0), PELE, 2, True); t.pt(*e(7, 1), PELE, 3, True)
    x, y = 3.0, -9.0                                                    # rachadura do alto da testa ao queixo
    while y < 5 + p["racha"] * 3:
        t.pt(*e(x, y), VAZIO, 0, True); y += 1; x += .8 * math.sin(y * 1.3 + 1)
        if p["racha"] and int(y) % 2:
            t.pt(*e(x + 1, y), VAZIO, 1, True)
    for i in range(7):                                                  # coroa de folhas de cobre
        u = -7 + i * 2.1; w = -9.5 - 3.4 * math.sin(i / 6 * math.pi); t.pt(*e(u, w), COBRE, 1); t.pt(*e(u, w - 1), COBRE, 0 if i % 2 else 1); t.pt(*e(u + 1, w), COBRE, 2)
    return e


def zeladora(p):
    t = Cena(104, 120, CHAO); f = p["f"]; hx, hy = 46 + p["q"][0], 74 + p["q"][1]; tx, ty = hx + 2 + p["t"][0], 45 + p["t"][1] + p["q"][1]; cx, cy = tx + 3 + p["c"][0], ty - 17 + p["c"][1]
    braco(t, tx + 6, ty - 3, *p["m2"], -.30, 60, f, p["abre"])
    cad = [[(tx - 1, ty - 1, 9.4), ((tx + hx) / 2, (ty + hy) / 2, 8.4), (hx, hy, 11)]]
    for i, (u, r) in enumerate(((-15, 6), (-7, 7), (2, 7), (10, 7), (17, 6))):          # saia comprida, que arrasta
        z = 1.8 * math.sin((f - i * .12) * TAU); cad.append([(hx + u * .4, hy, r + 3), (hx + u * .8 - p["vira"] * 3, 94, r + 3), (hx + u * 1.1 - p["vira"] * 8 + z, CHAO - 3, 3.4)])
    t.massa(cad, MARMORE, dobras(33, f), sem=33, luz=.02)
    # avental de linho gravado e faixa de cobre
    t.fio([(hx - 9, hy - 9), (hx + 1, hy - 6), (hx + 11, hy - 9)], COBRE, (0, 1, 2), 2.2, 2.2, linha=0)
    for i in range(22):
        t.pt(hx + 5 + math.sin(i / 4) * 1.2 - p["vira"] * i * .12, hy - 4 + i, COBRE, 1 if i % 5 else 0, True)
        if i % 5 == 2:
            for q in range(1, 4):
                t.pt(hx + 5 + q - p["vira"] * i * .12, hy - 4 + i - q // 2, COBRE, 2, True); t.pt(hx + 5 - q - p["vira"] * i * .12, hy - 5 + i - q // 2, COBRE, 1, True)
    n = k.base.ruido(9, 5)
    for x in range(20, 84):                                             # musgo na barra: faz tempo que ela não passa por aqui
        for y in range(98, 113):
            if n(x, y) > .60 + (112 - y) * .02:
                t.pt(x, y, ERVA, 1 if n(x + 4, y) > .55 else 2, True)
    t.massa([[(tx - 8, ty - 3, 6), (tx, ty - 7, 7), (tx + 8, ty - 3, 5.4)]], MARMORE, dobras(37, f), sem=37, luz=.12)
    cabeca(t, p, cx, cy); braco(t, tx - 3, ty - 1, *p["m1"], .08, 63, f, p["abre"]); return t.imagem()


def ruina(f, some=0.0):
    """O que sobra dela: pedaços de mármore e a coroa."""
    t = Cena(104, 120, CHAO)
    for i, (x, y, r, a) in enumerate(((30, 107, 6, .2), (44, 105, 8, -.3), (60, 107, 6.5, .5), (72, 109, 4, 0), (50, 98 + 6 * f, 6, .8), (38, 99 + 5 * f, 4, -.6))):
        e = eixo(x, y, a); t.massa([[(*e(-r * .7, 0), r * .8), (*e(r * .7, 0), r * .7)]], MARMORE, k.pele(90 + i), luz=.05 - i * .03, sem=90 + i, farpa=.4)
    for i in range(6):
        t.pt(62 + i * 2, 100 + 2 * f + abs(i - 2.5), COBRE, i % 2)
    im = t.imagem()
    if some:
        n = k.base.ruido(12, 3); q = im.load()
        for y in range(120):
            for x in range(104):
                if q[x, y][3] and n(x, y) < some:
                    q[x, y] = (0, 0, 0, 0)
    return im


def partes():
    B = BASE; s = lambda f, z=0.0: math.sin((f - z) * TAU); L = {}
    reza = muda(B, m1=(58, 52), m2=(60, 50), c=(1, 2, .24)); L["disfarce"] = [zeladora(reza), zeladora(reza)]
    L["acordar"] = [zeladora(reza), zeladora(muda(reza, c=(0, 1, .05), m1=(60, 58), m2=(63, 56), f=.2)), zeladora(muda(B, c=(0, 0, -.16), m1=(63, 62), m2=(68, 58), abre=.4, f=.4)), zeladora(muda(B, c=(1, 0, -.30), m1=(68, 58), m2=(76, 52), abre=.8, f=.6))]
    L["parado"] = [zeladora(muda(B, c=(0, .5 * s(i / 6), .10 + .03 * s(i / 6)), m1=(60, 66 + s(i / 6)), m2=(63, 64 + s(i / 6)), f=i / 6)) for i in range(6)]
    # desliza: os pés não aparecem, só o pano fica para trás
    L["andar"] = [zeladora(muda(B, q=(2, .8 * s(i / 8)), t=(4, .6 * s(i / 8, .1)), c=(3, 0, -.22 + .05 * s(i / 8)), m1=(74, 56 + 1.5 * s(i / 8, .2)), m2=(82, 50 + 1.5 * s(i / 8, .3)), abre=.8, vira=1.0, f=i / 8)) for i in range(8)]
    a1 = muda(B, q=(0, 0), t=(1, -2), c=(1, -1, -.34), m1=(68, 40), m2=(78, 34), abre=1.2, f=.1); L["aviso"] = [zeladora(a1), zeladora(muda(a1, m1=(66, 34), m2=(76, 28), f=.3)), zeladora(muda(a1, t=(0, -3), m1=(64, 31), m2=(74, 25), f=.5))]
    g1 = muda(B, q=(5, 2), t=(9, 3), c=(5, 5, .16), m1=(84, 66), m2=(88, 58), abre=.5, vira=1.3, f=.7); L["golpe"] = [zeladora(g1), zeladora(muda(g1, t=(8, 5), c=(4, 7, .30), m1=(80, 74), m2=(83, 68), abre=.1, f=.85)), zeladora(muda(g1, t=(6, 4), c=(3, 6, .32), m1=(76, 74), m2=(78, 70), abre=0, vira=.6, f=1))]
    L["cansado"] = [zeladora(muda(B, c=(1, 3, .34 + .03 * s(i / 3)), t=(1, 2), m1=(58, 76), m2=(61, 75), f=i / 3)) for i in range(3)]
    d = muda(B, t=(-3, 1), c=(-3, 0, -.45), m1=(58, 44), m2=(64, 38), abre=1.4, racha=1, f=.2); L["tonto"] = [zeladora(d), zeladora(muda(d, c=(-2, 1, -.35), f=.6))]
    L["morte"] = [zeladora(muda(d, racha=2)), zeladora(muda(d, q=(0, 9), t=(2, 6), c=(2, 6, .5), m1=(60, 90), m2=(66, 88), racha=2)), ruina(0), ruina(.6), ruina(1), ruina(1, .3), ruina(1, .52), ruina(1, .74)]
    h = muda(B, q=(-2, 0), t=(-4, -1), c=(-3, 0, -.4), m1=(60, 56), m2=(68, 50), abre=1, racha=1, f=.1); L["dano"] = [fx.clarao(zeladora(h)), zeladora(muda(h, t=(-3, 1), f=.3)), zeladora(muda(B, t=(-1, 1), c=(-1, 1, -.1), f=.55)), zeladora(muda(B, f=.8))]
    return L
