"""Fungo vivo: dormindo, é um cogumelo podre qualquer. Acordado, o talo tem um rosto. Célula 48x48, chão em y=43."""
import math
import random
import corpo as k
import corpo_efeitos as fx
from corpo import Cena, Escala, eixo, muda, TAU

CHAPEU = Escala(("#d8b79a", "#9a6c60", "#69454c", "#462d3b", "#2d1d2e", "#1d1522"), "#120d17", "#5d6f8c")
LAMELA = Escala(("#8d7462", "#5f4a48", "#3f3038", "#29202b", "#1c1622"), "#120d17")
TALO = Escala(("#e4dcc0", "#b8ab94", "#877b74", "#5b5359", "#3c3843", "#27242f"), "#120d17", "#5d6f8c")
FURO = Escala(("#3a2230", "#1b111b", "#120b14"), "#120d17")
ESPORO = Escala(("#f0eba6", "#c3bd6a", "#7f8248", "#4d5538"), "#120d17")
OLHO = Escala(("#ffdf7a", "#e08a2e"), "#120d17")
TINTA = Escala(("#5a5668", "#34313f", "#211f2b", "#16141f", "#0f0e17"), "#0a0910")
CHAO = 42

BASE = dict(alt=13, dx=0.0, w=1.0, h=1.0, ang=-.10, olho=1, boca=.35, p1=(19, 0), p2=(27, 0), incha=0.0, gota=1.0, baixa=0.0, derrete=0.0, rosto=0.0, braco=0.0)
DORME = muda(BASE, alt=11, w=1.0, h=1.0, ang=-.13, olho=-1, boca=0, p1=None, p2=None, gota=.35)


def chapeu(t, x, y, p, tinta):
    """Chapéu torto: lamelas por baixo, buracos podres e gosma pingando da aba."""
    w, h, e = 12.6 * p["w"], 9.6 * p["h"], eixo(x, y, p["ang"]); s, c = math.sin(p["ang"]), math.cos(p["ang"]); r = random.Random(11); esc = TINTA if tinta else CHAPEU
    t.massa([[(*e(-w * .78, 1), 2.2), (*e(0, 2.4), 3.4), (*e(w * .8, .8), 2)]], TINTA if tinta else LAMELA, lambda a, q: .5 if int(a * .55) % 2 else -.35, forca=.6, luz=-.25, sem=3)

    def aba(a, z):
        u, v = (a - x) * c + (z - y) * s, (z - y) * c - (a - x) * s; return v < 1.6 + .9 * math.sin(u * .9 + 2) - (u / w) ** 2 * .8
    t.massa([[(*e(-w * .74, -.6), 3.4), (*e(-w * .42, -h * .36), h * .40), (*e(-w * .02, -h * .52), h * .50), (*e(w * .40, -h * .36), h * .42), (*e(w * .78, .2), 3)], [(*e(-w * .1, -h * .62), h * .40), (*e(w * .16, -h * .82), h * .24)]], esc, k.pele(31, 4.2), luz=.02, sem=31, mascara=aba, cortes=(.86, .46, .02, -.42))
    for i, (u, v, q) in enumerate(((-.58, .30, 2), (-.12, .74, 1.7), (.34, .46, 2.5), (-.20, .32, 1.4), (.66, .16, 1.4), (.18, 1.02, 1))):      # poros: apodrecem e, cheios, acendem
        a, z = e(u * w, -v * h); q *= 1 + .35 * p["incha"]; m = {}
        for l in range(-4, 5):
            for j in range(-4, 5):
                d = (l / q) ** 2 + (j / (q * .8)) ** 2 + (.3 if (l * 3 + j * 5 + i) % 5 == 0 else 0)
                if d < 1:
                    m[int(round(a + l)), int(round(z + j))] = d
        for (l, j), d in m.items():
            if t.cheio(l, j):
                cheio = p["incha"] > .3 and d < .3 + .6 * p["incha"]; t.pt(l, j, ESPORO if cheio else FURO, (0 if d < .25 and p["incha"] > .7 else 1 if d < .5 else 2) if cheio else 1 if l + j < a + z else 0, True)
        t.pt(a + q * .9, z + q * .5, esc, 0 if q > 1.5 else 1, True)
    for i, u in enumerate((-.86, -.5, -.16, .26, .58, .88)):            # gosma da aba
        a, z = e(u * w, 1.4); q = (r.uniform(2, 6) + 7 * p["derrete"]) * p["gota"]
        if q > 1.4 and (p["olho"] < 0 or p["derrete"] or abs(u) > .3):
            t.fio([(a, z), (a + .2, z + q * .6), (a - .1, min(CHAO, z + q))], TINTA if tinta or p["derrete"] else CHAPEU, (2, 2, 1) if not p["derrete"] else (1, 2, 0), 2 if i in (1, 4) else 1, 1 if i != 4 else 2, linha=1)


def fungo(p, tinta=False):
    t = Cena(48, 48, CHAO); x, acordado = 23.5, p["olho"] >= 0; base = CHAO - (5 if acordado and not p["derrete"] else 0) + p["baixa"]; dx = p["dx"]; topo = base - p["alt"] - (2 if acordado and not p["derrete"] else 0); esc = TINTA if tinta else TALO
    if p["p1"]:                                                         # raízes finas: duas pisam, as outras se arrastam
        for (px, sobe), luz in ((p["p2"], -.35), (p["p1"], 0)):
            z = CHAO - sobe; t.massa([[(x + (px - x) * .55, base - 1, 2.4), (px, z - 2.6, 1.7), (px + .8, z, 1.3)]], esc, k.pele(5, 3), luz=luz - .1, sem=int(px) % 5 + 5)
            for a in (-3.4, 3.8, 1.4):
                t.fio([(px, z - 1.4), (px + a * .6, z - .8), (px + a, z + .4)], esc, (2, 3), 1, 1, linha=0)
    if acordado and p["braco"]:                                         # bracinhos de micélio que se retorcem
        for l in (1, -1):
            a, z = x + dx * .6 + l * 4, topo + 9; b = p["braco"]; t.fio([(a, z), (a + l * 4, z + 2 - 3 * b), (a + l * 6.5, z - 1 - 5 * b)], esc, (2, 2, 3) if l > 0 else (1, 2, 3), 2.4, 1); t.fio([(a + l * 4, z + 2 - 3 * b), (a + l * 7, z + 2 - 2 * b)], esc, (3,), 1, 1)
    m = 1 if acordado else 1.25; t.massa([[(x + dx * .9, topo, 3.6 * m), (x + dx * .7 - .8, topo + p["alt"] * .45, 4.5 * m), (x + dx * .3 + .5, base - 5, 3.9 * m), (x + .3, base - .6, 4.1 * m)], [(x - 3.2, base, 1.9), (x + 3.8, base + .6, 1.7)]], esc, k.casca(37, 9, 1.8), forca=.75, luz=-.04, sem=37)
    if acordado:
        fx_, fy = x + dx * .7 + p["rosto"], topo + 7.4 - (3 if p["derrete"] else 0); o = p["olho"]
        for i, (u, v, a, b) in enumerate(((-4, 0, 3, 3), (2, -1, 2, 3))):          # órbitas desiguais, uma escorrida
            if o == 0:
                t.bloco(fx_ + u, fy + v + 1, a, 1, FURO, 2, True)
                continue
            t.bloco(fx_ + u, fy + v, a, b, FURO, 2, True); t.pt(fx_ + u + 1 - i, fy + v + b, FURO, 1, True)
            t.pt(fx_ + u + 1, fy + v + 1, OLHO, 0 if o > 1 or not i else 1, True)
            if o > 1:
                t.pt(fx_ + u + 1 - i, fy + v, OLHO, 1, True)
        b = p["boca"]; h = 1 + int(round(4 * b)); L = 3 if b < .7 else 4       # boca rasgada na carne do talo
        for u in range(-L, L + 1):
            for v in range(h - (abs(u) >= L) * (h > 1) - (u == -L + 1 and h > 3)):
                t.pt(fx_ + u, fy + 4 + v + (abs(u) == L), FURO, 2 if v < h - 1 or h < 3 else 0, True)
        if h > 1:
            for u, v in ((-2, 0), (1, 0), (3, 0)) + (((-1, h - 1), (2, h - 1)) if h > 3 else ()):
                t.pt(fx_ + u, fy + 4 + v, esc, 0, True)
    chapeu(t, x + dx, topo + 1 + (0 if acordado else 1), p, tinta); im = t.imagem()
    if p["incha"] > .4:
        e = eixo(x + dx, topo + 1, p["ang"]); [k.brilho(im, *e(u * 11.5 * p["w"], -v * 11 * p["h"]), ESPORO[0], 4, .30 * p["incha"]) for u, v in ((-.58, .30), (.34, .46), (-.12, .74))]
    return im


def bafo(im, f, sem=3):
    """Esporos soltos saindo dos poros."""
    r = random.Random(sem); px = im.load()
    for i in range(26):
        a = r.uniform(-math.pi, 0); d = r.uniform(6, 20) * (.35 + f); x, y = int(23 + math.cos(a) * d * 1.1), int(20 + math.sin(a) * d * .8 + 6 * f * f)
        for u, v in ((0, 0), (1, 0)) if i % 3 else ((0, 0), (1, 0), (0, 1), (1, 1)):
            if 0 <= x + u < 48 and 0 <= y + v < 42 and r.random() > f * .5:
                px[x + u, y + v] = ESPORO[(i + u + v) % 3]
    return im


def poca(f, broto=0):
    """O que sobra: tinta preta no chão, com pedaços do chapéu e um broto novo."""
    t = Cena(48, 48, CHAO); w = 15 * (1 - .55 * f); x = 23; t.massa([[(x - w, 41.6, 1.4), (x - w * .4, 41, 2.6 - f), (x + w * .3, 41.4, 2.4 - f), (x + w * 1.05, 42, 1)]], TINTA, k.pele(9, 3), sem=9)
    t.pt(x - 5 * (1 - f), 40, TINTA, 0, True); t.pt(x - 4 * (1 - f), 40, TINTA, 0, True)
    if f < .3:
        t.massa([[(x - 6, 38.6, 2.4), (x, 36.6, 3.2), (x + 6, 39.4, 2)]], CHAPEU, k.pele(31, 3), luz=-.15, sem=12); t.pt(x - 1, 37, FURO, 1); t.pt(x + 3, 38, FURO, 1); t.pt(x + 4, 38, FURO, 0)
    if broto:
        a = x + 3; t.bloco(a, CHAO - broto, 1, broto, TALO, 1); t.bloco(a - 1, CHAO - broto - 1, 3, 1, CHAPEU, 1); t.pt(a + 1, CHAO - broto - 1, CHAPEU, 2); t.pt(a, CHAO - broto - 2, CHAPEU, 0) if broto > 1 else None
    return t.imagem()


def partes():
    B = BASE; s = lambda f, z=0.0: math.sin((f - z) * TAU); L = {}
    L["disfarce"] = [fungo(DORME), fungo(muda(DORME, h=1.03, w=.99, dx=.3))]
    # acorda: o talo cresce, os olhos abrem um depois do outro e a cabeça se firma
    L["acordar"] = [fungo(muda(B, alt=9, h=.9, w=1.06, ang=-.2, olho=0, boca=0, dx=-.6)), fungo(muda(B, alt=15, h=1.12, w=.93, ang=.06, olho=0, boca=.1, dx=.8)), fungo(muda(B, alt=14, ang=.16, olho=1, boca=.3, dx=1.4)), fungo(muda(B, alt=13, h=.96, w=1.03, ang=-.18, olho=2, boca=.8, dx=-1, braco=.8))]
    L["parado"] = [fungo(muda(B, alt=13 + .8 * s(f), h=1 - .03 * s(f, .15), w=1 + .03 * s(f, .15), ang=-.10 + .07 * s(f, .2), dx=.8 * s(f, .1), boca=.3 + .12 * s(f, .3), braco=.35 + .3 * s(f, .25), olho=0 if i == 4 else 1)) for i, f in enumerate(j / 6 for j in range(6))]

    def andar(f):
        """Manca: um passo comprido e um curto, com o chapéu pesado tombando atrasado."""
        a, z = fx.passo(f, 4.6, 4), fx.passo(f + .54, 3.6, 3); m = math.cos((2 * f - .12) * TAU)
        return fungo(muda(B, alt=13 - 1.1 * m, dx=1.2 + 1.8 * s(f, .1), ang=.02 + .20 * s(f, .26), h=1 + .05 * m, w=1 - .04 * m, p1=(19.5 + a[0], a[1]), p2=(27.5 + z[0], z[1]), rosto=.8, boca=.35 + .1 * m, braco=.5 + .4 * s(f, .4)))
    L["andar"] = [andar(j / 8) for j in range(8)]
    # aviso: agacha, puxa o ar, o chapéu incha e os poros acendem
    L["aviso"] = [fungo(muda(B, alt=9, w=1.1, h=.84, ang=0, olho=1, boca=.05, incha=.2, braco=.1)), fungo(muda(B, alt=11, w=1.12, h=1.08, ang=-.12, olho=2, boca=.1, incha=.5, dx=-.6, braco=.3)), fungo(muda(B, alt=11, w=1.24, h=1.28, ang=.08, olho=2, boca=.05, incha=.8, dx=.6, braco=.7)), fungo(muda(B, alt=10, w=1.36, h=1.42, ang=-.05, olho=2, boca=0, incha=1, braco=1))]
    L["golpe"] = [bafo(fungo(muda(B, alt=8, w=1.42, h=.66, ang=.02, olho=0, boca=1, incha=.6, braco=1)), .25), bafo(fungo(muda(B, alt=15, w=.88, h=.95, ang=-.10, olho=2, boca=1, braco=.8, incha=.2)), .7)]
    c0 = muda(B, alt=9, w=1.05, h=.76, ang=.18, olho=0, boca=.6, dx=1.4, braco=.05, gota=1.4); L["cansado"] = [fungo(c0), fungo(muda(c0, alt=10.4, h=.82, boca=.85, ang=.12)), fungo(muda(c0, alt=9.6, h=.78, boca=.5, ang=.22, dx=1.8))]
    d0 = muda(B, alt=12, ang=-.42, dx=-3, olho=0, boca=.6, braco=.6, h=.95); L["tonto"] = [fungo(d0), fungo(muda(d0, ang=.40, dx=3.4, boca=.4))]
    # morte: o chapéu cede, vira tinta e escorre; no fim, um broto novo sai da poça
    L["morte"] = [bafo(fungo(muda(B, alt=15, w=.86, h=1.15, ang=-.34, dx=-2.4, olho=2, boca=1, braco=1)), .3), fungo(muda(B, alt=9, w=1.12, h=.7, ang=.24, dx=2, olho=0, boca=.8, derrete=.5, gota=1.3)), fungo(muda(B, alt=6, w=1.2, h=.55, ang=.12, dx=1, olho=0, boca=.2, derrete=.9, gota=1.3, p1=(17, 0), p2=(29, 0))), poca(0), poca(.35), poca(.62, 2), poca(.95, 3)]
    h1 = muda(B, alt=13, ang=-.30, dx=-2, olho=2, boca=.9, w=.95, h=1.05, braco=.9); L["dano"] = [fx.clarao(fungo(h1)), fungo(muda(h1, alt=14.5, ang=-.48, dx=-5, w=.86, h=1.12, olho=0, p2=(26, 3))), fungo(muda(B, alt=10, ang=.26, dx=1.5, w=1.12, h=.82, olho=0, boca=.4, gota=1.4)), fungo(muda(B, alt=13.6, ang=-.16, dx=-.6, h=1.04, w=.97))]
    # sacode a cabeça: joga o chapéu para trás e estala para a frente, soltando esporos vivos
    L["aviso2"] = [fungo(muda(B, alt=12, ang=-.24, dx=-1.8, olho=1, boca=.3, incha=.3, braco=.3)), fungo(muda(B, alt=14, ang=-.44, dx=-3.4, h=1.1, w=1.04, olho=2, boca=.6, incha=.7, braco=.8)), fungo(muda(B, alt=13.4, ang=-.50, dx=-3.8, h=1.14, w=1.06, olho=2, boca=.5, incha=.9, braco=1))]
    L["golpe2"] = [bafo(fungo(muda(B, alt=10.6, ang=.36, dx=3.4, h=.84, w=1.12, olho=2, boca=1, braco=1, incha=.3)), .3, 5), fungo(muda(B, alt=12, ang=.18, dx=1.8, boca=.6, braco=.5))]
    # finca o talo na terra: os brotos saem longe dali
    L["aviso3"] = [fungo(muda(B, alt=8.6, w=1.06, h=.88, ang=.06, olho=1, boca=.2, braco=.1)), fungo(muda(B, alt=5.6, w=1.16, h=.80, ang=-.06, olho=2, boca=.6, braco=0, dx=-.6)), fungo(muda(B, alt=5, w=1.20, h=.78, ang=.05, olho=2, boca=.8, braco=0, dx=.7))]
    L["golpe3"] = [fungo(muda(B, alt=4.4, w=1.30, h=.64, olho=0, boca=1, braco=1, incha=.5)), fungo(muda(B, alt=7.4, w=1.10, h=.82, ang=.08, olho=1, boca=.4, braco=.4))]
    return L
