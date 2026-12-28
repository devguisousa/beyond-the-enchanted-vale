"""Mulher fantasma: mortalha rasgada, cabelo que cobre o rosto e dedos compridos demais. Célula 128x96, barra em y=90."""
import math
import corpo as k
import corpo_efeitos as fx
from corpo import Cena, Escala, eixo, junta, muda, TAU

MORTALHA = Escala(("#e9e8dc", "#b7c0c2", "#8492a0", "#566579", "#364459", "#222c40"), "#111728", "#7fa0b4")
CABELO = Escala(("#5a5a6e", "#373748", "#232331", "#161622", "#0e0e17"), "#07070f", "#4d6480")
CARNE = Escala(("#d3dccf", "#9dafab", "#6b7f85", "#455665", "#2b3648"), "#111728")
UNHA = Escala(("#4a4656", "#2a2636", "#191624"), "#111728")
BOCA = Escala(("#5a1c26", "#2c0d16", "#12060c"), "#111728")
OLHO = Escala(("#ffd9c0", "#ff5a44", "#a01f28"), "#111728")
D = 12

BASE = dict(q=(0, 0), c=(0, 0, 0.0), m1=(47, 68), m2=(60, 64), boca=0.0, olho=1, f=0.0, vento=0.0, ergue=0.0, dedos=.3, magra=0.0)


def pano(sem, f):
    """Pregas compridas que correm com o vento."""
    n = k.base.ruido(sem, 5); return lambda s, q: .42 * math.sin(q * .95 + 1.3 * math.sin(s * .07 - f * TAU) + n(s * .3 + 20, q * .3 + 20) * 4) + (n(s * .5 + 9, q + 40) - .5) * .35


def fios(sem):
    n = k.base.ruido(sem, 1); return lambda s, q: (n(s / 17 + 20, q / 1.5 + 30) - .5) * 1.25


def onda(f, u, amp):
    return amp * math.sin((f - u * .55) * TAU) * u


def braco(t, ox, oy, mx, my, lado, luz, sem, dedos, f, solda=None):
    jx, jy = junta(ox, oy, mx, my, 15, 15, lado); a = math.atan2(my - jy, mx - jx); e = eixo(mx, my, a); w = onda(f, .7, 2.4)
    t.massa([[(mx - 2 * math.cos(a), my - 2 * math.sin(a), 2.2), (*e(1.5, 0), 2.4)]], CARNE, k.pele(sem), luz=luz, sem=sem)
    for i, v in enumerate((-1.4, -.5, .4, 1.3)):                        # dedos com um nó no meio e unha escura
        z = v * (.20 + .55 * dedos); c = 13 - abs(v) * 2 + (i == 1); p = [e(2.5, v * 1.2), e(2 + c * .5, v * 1.8 + c * .45 * math.sin(z) - 1.2), e(1 + c, v * 1.4 + c * .75 * math.sin(z) + 1.8)]
        t.fio(p, CARNE, (1, 0, 1, 2) if luz > -.2 else (2, 2, 3, 3), 2, 1, solda=[(mx, my, 3.4)]); t.pt(*p[-1], UNHA, 1); t.pt(p[-1][0] + .6, p[-1][1] + 1, UNHA, 2)
    t.massa([[(ox, oy, 5.2), ((ox + jx) / 2, (oy + jy) / 2, 4.4), (jx, jy, 4.6), ((jx + mx) / 2, (jy + my) / 2, 4.2), (mx - 2.5 * math.cos(a), my - 2.5 * math.sin(a), 3.4)], [(jx, jy + 1, 4), ((jx + mx) / 2 - 1 + w * .5, (jy + my) / 2 + 8, 2.8), ((jx + mx) / 2 - 3 + w, (jy + my) / 2 + 15, .7)], [((jx + mx) / 2 + 1, (jy + my) / 2 + 1, 3.2), (mx - 3 + w * .8, my + 7, 1.8), (mx - 5 + w * 1.3, my + 12, .5)]], MORTALHA, pano(sem, f), luz=luz, solda=solda, sem=sem)


def fantasma(p, rosto=True):
    t = Cena(128, 96, 91); f, v, g = p["f"], p["vento"], p["ergue"]; x0, y0 = D + 46 + p["q"][0], 20 + p["q"][1]; cx, cy = x0 + 2 + p["c"][0], y0 + 3 + p["c"][1]; tx, ty = x0 - 3, y0 + 21; m = 1 - .35 * p["magra"]
    def mecha(u, w, comp, lado, r, atraso=0.0):
        """Uma mecha grossa: pende, balança com atraso e se ergue quando ela ataca."""
        sobe = g * (.7 + .5 * abs(u)); o = []
        for i in range(5):
            z = i / 4; ang = math.pi / 2 - (lado * 1.95 - .5 * math.sin(u * 5)) * min(.76, sobe) * z ** .55; a = comp * z * (1 - .38 * min(1, sobe))
            o.append((cx + u * 8 + math.cos(ang) * a * (1 if sobe else 0) + v * z * z * 9 * (1 - .5 * sobe) + onda(f - atraso, z, 2.6 + 1.5 * sobe), cy - 5 + w + math.sin(ang) * a + onda(f - atraso + .25, z, 2.4 * sobe), r * (1 - .35 * min(1, sobe)) * (1 - z * z * .92)))
        return o
    # cabelo de trás, que passa da cintura
    t.massa([[(cx - 3, cy - 3, 8.5), (cx - 6, cy + 9, 8.4), (tx - 5 + v * 2, ty + 6, 7)], mecha(-.95, 1, 56, -1, 5.2), mecha(-.6, 3, 62, -1, 5.4, .1), mecha(-1.25, 4, 47, -1, 4, .16), mecha(-.25, 6, 55, -1, 4.6, .05)], CABELO, fios(70), forca=.8, luz=-.12, sem=70)
    braco(t, tx + 6, ty + 2, p["m2"][0] + D, p["m2"][1], 1, -.36, 60, p["dedos"], f + .1)
    # mortalha: peito fundo, cintura presa e a saia em tiras que terminam no nada
    barra = [(-14, 63, 3.6), (-7, 71, 4.2), (-1, 66, 3.4), (5, 72, 3.8), (11, 61, 3)]; cad = [[(tx, ty - 2, 7.6 * m), (tx - 1, ty + 10, 6.4 * m), (tx - 2 + v, ty + 20, 7.6 * m), (tx - 3 + v * 2, ty + 29, 8.6 * m)]]
    for i, (u, comp, r) in enumerate(barra):
        z = y0 + comp - 1.8 * p["q"][1]; cad.append([(tx + u * .5 + v * 1.4, ty + 20, r + 1), (tx + u * .8 + v * 3 + onda(f - i * .11, .6, 2), ty + 33, r), (tx + u + v * 7 + onda(f - i * .11, 1, 3.4), z - 6, r * .62), (tx + u - 2 + v * 11 + onda(f - .1 - i * .11, 1.2, 4), z, .5)])
    t.massa(cad, MORTALHA, pano(33, f), sem=33, luz=.02)
    for i, (a, b, c) in enumerate(((-7, 30, 6), (3, 34, 8), (8, 28, 5), (-2, 41, 6))):       # rasgos por onde se vê o vazio
        a += tx + v * 2.4; b += ty; t.fio([(a, b), (a + .8 + onda(f, .5, 1), b + c * .5), (a - .4 + v + onda(f, .8, 1.4), b + c)], MORTALHA, (4, 4, 3), 1, 1, linha=0)
    t.fio([(tx - 6, ty + 11), (tx, ty + 13), (tx + 6, ty + 11)], CARNE, (3, 2, 3), 2, 2, linha=0); t.fio([(tx + 3, ty + 13), (tx + 4 + v * 2, ty + 19), (tx + 3 + v * 4 + onda(f, 1, 1.6), ty + 27)], CARNE, (2, 3, 3), 2, 1, linha=1)          # corda da cintura
    # cabeça: rosto comido pela sombra, um olho aceso e a boca que desce demais
    e = eixo(cx, cy, p["c"][2]); b = p["boca"]; P = lambda u, w, r, *z: (*e(u, w), r, *z)
    t.massa([[P(0, 8, 3.4), (tx + 2, ty - 3, 3.6)]], CARNE, luz=-.5, sem=80)
    t.massa([[P(-1, -2, 7.4), P(1.5, 2, 6), P(3, 7 + b * 5, 3.6)]], CARNE, k.pele(81, 3), luz=-.10, sem=81)
    for u, w in [(u, w) for u in range(1, 5) for w in range(-2, 3) if (u - 2.6) ** 2 / 4 + (w - .2) ** 2 / 5 < 1] + [(6, -1), (6, 0), (6, 1), (7, 0)]:
        t.pt(*e(u, w), CARNE, 4, True)
    if p["olho"]:
        t.pt(*e(3, 0), OLHO, 1); t.pt(*e(3, -1), OLHO, 2 if p["olho"] < 2 else 1); t.pt(*e(2, 0), OLHO, 2)
        if p["olho"] > 1:
            t.pt(*e(3, 0), OLHO, 0); t.pt(*e(4, 0), OLHO, 1); t.pt(*e(6, 0), OLHO, 1); t.pt(*e(3, 1), OLHO, 1)
    for w in range(int(1 + b * 8)):                                     # a boca abre para baixo, sem dentes
        for u in range(-1 if 0 < w < b * 7 else 0, 3 if 0 < w < b * 7 else 2):
            t.pt(*e(3.4 + u, 5 + w), BOCA, 2 if w < b * 6 else 1, True)
    if b > .4:
        t.ruga([e(1, 4), e(.4, 8), e(1.4, 12)], 1)
    # cabelo da frente: cortina rasgada; quando ela ataca, as mechas sobem e o rosto aparece
    sa, ca = math.sin(p["c"][2]), math.cos(p["c"][2])

    def fresta(x, y):
        """O cabelo se abre numa fenda torta por onde o olho espia."""
        u, w = (x - cx) * ca + (y - cy) * sa, (y - cy) * ca - (x - cx) * sa; return not (.6 + .22 * w * (w < 0) < u - .12 * w < 5.4 + 1.4 * b - .25 * abs(w - 1) + (int(y) % 3 == 0) and -3.4 < w < 8 + 7 * b)
    t.massa([[P(-6, 0, 5), P(-3, -6, 5.6), P(3, -7, 4.6), P(6, -4, 2.6)], [P(-6, -2, 5.6), P(-7, 8, 5), (cx - 8 + v * 3, cy + 17, 4.4)], mecha(-.9, 6, 42, -1, 4.2, .08), mecha(-.5, 8, 35, -1, 3.2, .02)], CABELO, fios(71), forca=.8, luz=.04, sem=71, mascara=fresta)
    for i, (u, w, comp, r) in enumerate(((.05, -1, 30, 2.7), (.78, 1, 38, 2.8), (.98, 3, 27, 1.8))):
        if i or g < .3:
            t.massa([mecha(u, w - 1, comp * (1 - .35 * g), 1, r, .04 * i)], CABELO, fios(72 + i), forca=.7, luz=.06 - .1 * i, sem=72 + i, mascara=fresta)
    braco(t, tx + 1, ty + 1, p["m1"][0] + D, p["m1"][1], 1, .08, 62, p["dedos"], f, [(tx + 1, ty - 2, 6)])
    t.massa([mecha(-.72, 9, 30, -1, 3.4, .12)], CABELO, fios(76), forca=.8, sem=76, solda=[(cx - 7, cy + 4, 7)])                 # uma mecha por cima do ombro
    im = t.imagem()
    if p["olho"]:
        k.brilho(im, *e(3, 0), OLHO[1], 3 + (p["olho"] > 1), .42)
    return im


def esvair(im, f, sem=8, sobe=16):
    """Some como fumaça de vela: fiapos verticais que sobem e se soltam, começando pela barra."""
    n, h = k.base.ruido(sem, 1), k.base.ruido(sem + 5, 1); o = k.Image.new("RGBA", im.size, (0, 0, 0, 0)); px, q = im.load(), o.load(); x0, y0, x1, y1 = im.getbbox() or (0, 0, 1, 1)
    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[x, y][3]:
                u = (y - y0) / max(1, y1 - y0); a = n(x / 1.9, y / 9) * .72 + (1 - u) * .28
                if a > f:
                    z = y - int(max(0, f - .12) * sobe * h(x // 3 + 4, y // 14 + 2) * (.4 + u)); q[x, max(0, z)] = px[x, y]
    return o


def monte(f, some=0.0):
    """A mortalha vazia no chão, com o cabelo por cima."""
    t = Cena(128, 96, 90); x = D + 44; h = 1 - f
    t.massa([[(x - 24, 88, 2.6), (x - 13, 87 - 4 * h, 4 + 2 * h), (x - 3, 85 - 11 * h, 5 + 5 * h), (x + 9, 87 - 6 * h, 4.4), (x + 17, 86 - 2 * h, 3.6), (x + 29, 89, 1.6)], [(x - 16, 89, 3), (x - 33, 90, .6)], [(x + 4, 88, 4), (x + 20, 91, 1)], [(x - 6, 89, 4), (x - 18, 92, 1)]], MORTALHA, pano(34, .3 + f * .3), forca=1.15, sem=34, luz=.05)
    t.fio([(x - 12, 83), (x - 6, 87), (x - 8, 90)], MORTALHA, (4, 5), 2, 1, linha=0); t.fio([(x + 14, 84), (x + 11, 88), (x + 14, 90)], MORTALHA, (4, 5), 2, 1, linha=0)
    t.massa([[(x + 5, 85 - 12 * h, 4.4 + 2.4 * h), (x - 2, 86 - 5 * h, 3.6), (x - 9, 89, 2.4), (x - 19, 90, .6)], [(x + 6, 85 - 9 * h, 4), (x + 14, 88, 2.6), (x + 25, 90, .6)], [(x + 2, 86 - 6 * h, 3), (x + 1, 90, 1.4)]], CABELO, fios(77), forca=.9, sem=77); im = t.imagem(); return esvair(im, some, 9, 26) if some else im


def partes():
    B = BASE; s = lambda f, z=0.0: math.sin((f - z) * TAU); L = {}
    # paira de cabeça baixa; de vez em quando a cabeça tomba depressa demais
    tombo = (0, 0, 0, .05, .34, .30, .12, .02)
    L["parado"] = [fantasma(muda(B, q=(.6 * s(f, .1), 1.7 * s(f)), c=(.8 * s(f, .1) + tombo[i] * 5, 1 + .5 * s(f, .2) + tombo[i] * 4, .06 + tombo[i]), m1=(47 + .8 * s(f, .2), 68 + 1.8 * s(f, .12)), m2=(60 + .8 * s(f, .3), 64 + 1.8 * s(f, .18)), f=f, dedos=.25 + .15 * s(f, .3), olho=0 if i == 2 else 1)) for i, f in enumerate(j / 8 for j in range(8))]
    # avança inclinada, os braços procurando e o pano arrastado para trás
    L["andar"] = [fantasma(muda(B, q=(4 + .8 * s(f, .15), 1 + 1.5 * s(f)), c=(4 + .6 * s(f, .3), 3 + .6 * s(f, .2), .20 + .05 * s(f, .3)), m1=(74 + 1.6 * s(f, .1), 50 + 2.4 * s(f, .22)), m2=(77 - 1.6 * s(f, .1), 45 + 2.4 * s(f, .45)), f=f, vento=-1.0 + .12 * s(f, .2), dedos=.5 + .25 * s(f, .35), boca=.12)) for f in (j / 8 for j in range(8))]
    # some: abre a boca, o corpo afina e vira fiapos
    x1 = muda(B, q=(-2, 0), c=(-1, 0, -.12), m1=(52, 58), m2=(58, 55), f=.1, olho=2, boca=.35, magra=.2, vento=.2)
    L["sumir"] = [fantasma(x1), esvair(fantasma(muda(x1, f=.25, magra=.5, m1=(51, 60), ergue=.2)), .30), esvair(fantasma(muda(x1, f=.4, magra=.8, ergue=.3)), .50), esvair(fantasma(muda(x1, f=.55, magra=1, ergue=.4)), .68)]
    # aviso: volta aos pedaços, encolhida, com o cabelo se erguendo e as garras recolhidas
    y1 = muda(B, q=(-3, 3), c=(-2, 3, .10), m1=(38, 52), m2=(66, 46), f=.6, olho=2, boca=.3, ergue=.35, dedos=.7, vento=.4)
    L["aviso"] = [esvair(fantasma(y1), .46), esvair(fantasma(muda(y1, f=.72, ergue=.6, boca=.5, m1=(36, 50), m2=(66, 43))), .20), fantasma(muda(y1, q=(-5, 2), c=(-3, 2, -.10), f=.84, ergue=.9, boca=.85, m1=(33, 48), m2=(64, 40), dedos=1))]
    z1 = muda(B, q=(6, -1), c=(7, 2, .16), m1=(88, 42), m2=(86, 35), f=.95, olho=2, boca=1, ergue=1.0, dedos=1, vento=-1.3)
    L["golpe"] = [fantasma(z1), fantasma(muda(z1, q=(8, 0), c=(8, 3, .22), m1=(93, 46), m2=(90, 41), f=1.08, dedos=.55, ergue=.85, vento=-1.5)), fantasma(muda(z1, q=(7, 1), c=(7, 5, .26), m1=(90, 53), m2=(87, 48), f=1.2, dedos=.1, ergue=.55, boca=.7, vento=-1.0))]
    w1 = muda(B, q=(3, 3), c=(4, 6, .34), m1=(70, 64), m2=(74, 60), f=.2, ergue=.2, boca=.25, vento=-.2, dedos=.2)
    L["cansado"] = [fantasma(w1), esvair(fantasma(muda(w1, f=.45, ergue=0, c=(3, 7, .38), m1=(66, 67), m2=(70, 64))), .16), esvair(fantasma(muda(w1, f=.7, ergue=0, c=(3, 6, .30), m1=(64, 66), m2=(69, 63))), .24)]
    d1 = muda(B, q=(-2, 3), c=(-5, 2, -.50), m1=(46, 62), m2=(66, 56), f=.3, olho=0, boca=.5, vento=.3, ergue=.25, dedos=.8); L["tonto"] = [fantasma(d1), fantasma(muda(d1, q=(1, 4), c=(5, 6, .48), f=.8, m1=(52, 66), m2=(68, 60), vento=-.3))]
    # morte: grita com o cabelo no ar, o corpo se esvazia e só o pano cai no chão
    n1 = muda(B, q=(-3, -3), c=(-3, -2, -.42), m1=(38, 48), m2=(74, 40), f=.2, olho=2, boca=1, ergue=1.1, dedos=1, vento=.3); n2 = muda(n1, q=(-1, 4), c=(0, 3, .10), m1=(48, 64), m2=(66, 62), f=.45, ergue=.5, boca=.8, magra=.8, olho=1, vento=0)
    n3 = muda(B, q=(0, 14), c=(2, 7, .46), m1=(50, 80), m2=(60, 78), f=.7, ergue=.15, magra=1.2, olho=0, dedos=.2, vento=.1)
    L["morte"] = [fantasma(n1), fantasma(n2), fantasma(n3), monte(-.45), monte(.35), monte(.95), monte(1, .40), monte(1, .64)]
    h1 = muda(B, q=(-3, 0), c=(-5, -1, -.45), m1=(50, 50), m2=(66, 46), f=.1, boca=.7, olho=2, vento=.5, ergue=.35, dedos=1); h2 = muda(h1, q=(-5, 2), c=(-4, 1, -.55), m1=(46, 54), m2=(62, 48), f=.3, vento=.9, ergue=.5, olho=0)
    h3 = muda(B, q=(-6, 3), c=(-1, 5, .18), m1=(47, 64), m2=(58, 60), f=.55, vento=.3, ergue=.15, boca=.3, dedos=.4)
    L["dano"] = [fx.clarao(fantasma(h1)), esvair(fantasma(h2), .20), esvair(fantasma(h3), .10), fantasma(muda(B, q=(-2, 1), c=(0, 2, .10), f=.8, vento=.1))]
    # lamento: recolhe os braços no peito, o cabelo se levanta inteiro e a boca se abre além do queixo
    k1 = muda(B, q=(-1, 1), c=(-1, 3, .24), m1=(52, 60), m2=(60, 56), f=.1, ergue=.2, boca=.15, dedos=.3); k2 = muda(B, q=(-3, -1), c=(-3, 0, -.20), m1=(42, 52), m2=(70, 46), f=.3, ergue=.7, boca=.5, olho=2, dedos=.8); k3 = muda(k2, c=(-4, -1, -.32), f=.45, ergue=.95, boca=.75, m1=(39, 49), m2=(73, 42))
    L["aviso2"] = [fantasma(k1), fantasma(k2), fantasma(k3)]; k4 = muda(B, q=(-3, -3), c=(-4, -2, -.44), m1=(35, 46), m2=(78, 38), f=.6, olho=2, boca=1, ergue=1.15, dedos=1, vento=.2)
    L["golpe2"] = [fantasma(k4), fantasma(muda(k4, f=.75, ergue=1.0, m1=(36, 48), vento=.35)), fantasma(muda(k4, f=.9, ergue=1.1, m2=(77, 40), vento=.1))]
    # mãos: desce os braços até quase tocar o chão e depois os ergue, puxando algo de baixo
    o1 = muda(B, q=(0, 3), c=(2, 5, .28), m1=(54, 78), m2=(70, 75), f=.2, dedos=.5, boca=.1); o2 = muda(B, q=(0, 5), c=(3, 7, .38), m1=(56, 84), m2=(74, 81), f=.4, dedos=1, boca=.3, olho=2, ergue=.2)
    L["aviso3"] = [fantasma(o1), fantasma(o2), fantasma(muda(o2, f=.55, m1=(57, 83), ergue=.3))]
    L["golpe3"] = [fantasma(muda(B, q=(-1, -2), c=(-2, -1, -.18), m1=(42, 42), m2=(76, 37), f=.7, olho=2, boca=.8, ergue=.7, dedos=1)), fantasma(muda(B, q=(-1, 0), c=(-1, 1, -.05), m1=(42, 50), m2=(74, 45), f=.85, olho=2, boca=.5, ergue=.4, dedos=.7))]
    return L
