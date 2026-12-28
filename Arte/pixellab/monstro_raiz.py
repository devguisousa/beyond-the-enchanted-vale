"""Enraizado: quieto, é uma árvore morta. Acordado, curva o tronco e anda sobre as raízes. Célula 128x112, pés em y=106."""
import math
import random
import corpo as k
import corpo_efeitos as fx
from corpo import Cena, Escala, eixo, entre, junta, muda, suave, TAU

CASCA = Escala(("#b3a283", "#7d6853", "#55453f", "#3a3038", "#27232e", "#191822"), "#0d0c16", "#4f6f78")
CERNE = Escala(("#d8c49a", "#a88d6a", "#75604f", "#4a3e3e", "#2c2730"), "#0d0c16")
MUSGO = Escala(("#98a862", "#667c48", "#435a3e", "#2c4036", "#1d2c2c"), "#0d1216")
SECA = Escala(("#b8743c", "#83482e", "#542f2c", "#36232a"), "#0d0c16")
BRASA = Escala(("#fff3b4", "#ffb648", "#d9682a", "#7c2c20", "#2a1016"), "#0d0c16")
TERRA = [k.base.c(x) for x in ("#8a7358", "#5f4f45", "#40383c", "#2a262e")]

PES = ((27, 0), (40, 0), (54, 0), (68, 0))
BASE = dict(q=(0, 0), t=(0, 0), m1=(26, 82), m2=(76, 80), l1=1, l2=-1, pes=PES, olho=1.0, boca=.12, galho=0.0, dedos=.5, pes_alto=0.0)
DORME = dict(q=(0, 0), t=(-6, -7), m1=(20, 12), m2=(78, 13), l1=1, l2=-1, pes=PES, olho=0.0, boca=0.0, galho=0.0, dedos=.8, pes_alto=0.0)
D, A = 16, 8                                                             # folga à esquerda e no alto da célula


def braco(t, ox, oy, mx, my, lado, luz, sem, dedos, solda=None):
    """Galho que serve de braço: cotovelo com um toco quebrado e dedos de raiz."""
    jx, jy = junta(ox, oy, mx, my, 21, 21, lado); e = eixo(mx, my, math.atan2(my - jy, mx - jx)); s = math.atan2(jy - oy, jx - ox)
    t.fio([(jx, jy), (jx + 6 * math.cos(s + .5), jy + 6 * math.sin(s + .5)), (jx + 11 * math.cos(s + .2), jy + 11 * math.sin(s + .2))], CASCA, (1, 2, 3), 4, 1)
    t.massa([[(ox, oy, 6.6), ((ox + jx) / 2, (oy + jy) / 2, 4.6), (jx, jy, 5), ((jx + mx) / 2 + 1, (jy + my) / 2, 3.6), (mx, my, 4)]], CASCA, k.casca(sem, 10, 1.6), forca=.95, luz=luz, solda=solda, sem=sem)
    for i, v in enumerate((-1.6, -.6, .5, 1.5)):
        a = v * (.25 + .5 * dedos); c = 15 - abs(v) * 2.4 + (i == 1) * 2; p = [e(2, v * 1.4), e(2 + c * .45, v * 2.2 + c * .5 * math.sin(a)), e(c, v * 1.8 + c * .62 * math.sin(a) + 1.6)]
        t.fio(p, CERNE, (2, 1, 1, 0) if luz > -.2 else (3, 2, 2, 1), 3, 1, solda=[(mx, my, 5)])


def tronco_pontos(p):
    qx, qy = D + 47 + p["q"][0], A + 80 + p["q"][1]; tx, ty = D + 54 + p["t"][0] + p["q"][0] * .6, A + 43 + p["t"][1] + p["q"][1]
    return qx, qy, tx, ty, (qx * .62 + tx * .38 - 6, qy * .62 + ty * .38), (qx * .25 + tx * .75 - 5, qy * .25 + ty * .75)


def raiz(p):
    t = Cena(128, 112, 106); r = random.Random(5); qx, qy, tx, ty, m1, m2 = tronco_pontos(p); g = p["galho"]; dorme = p["olho"] <= 0
    ombro2, ombro1 = (tx + 9, ty + 12), (m2[0] - 7, m2[1] + 2)

    def pe(i, luz):                                                     # raízes que servem de pernas
        x, sobe = p["pes"][i]; x += D; y = 105 - sobe; l = -1 if i < 2 else 1; meio = (qx * .45 + x * .55 + l * 2, min(qy + 2, 96) - 2 + (i in (1, 2)) * 5 - sobe * .6)
        t.massa([[(qx + (i - 1.5) * 4.5, qy - 2, 6.4), (*meio, 5.2), (x, y - 4, 3.6), (x + l * 5, y - .6, 2)]], CASCA, k.casca(60 + i, 9, 1.6), forca=.9, luz=luz, sem=60 + i, solda=[(qx, qy - 6, 10)])
        for a, c in ((-1, 6), (1, 5), (.2, 8)):
            t.fio([(x, y - 3), (x + a * c * .6 + l, y - 1), (x + a * c + l * 2, y + 1)], CASCA, (2, 3, 3), 3, 1, solda=[(x, y - 3, 4)])
    braco(t, *ombro2, p["m2"][0] + D, p["m2"][1] + A, p["l2"], -.36, 84, p["dedos"])
    pe(0, -.3); pe(3, -.25)
    # galhada torta: um lado comprido, o outro partido
    for sem, pts, w in ((1, ((1, 3), (-6, -9), (-6, -20), (-13, -33)), 5), (2, ((4, 2), (9, -8), (15, -15), (17, -30)), 5), (3, ((2, 0), (3, -11), (6, -19)), 4)):
        z = [(tx + u + g * (i / 3) ** 1.5 * 1.6, ty + v) for i, (u, v) in enumerate(pts)]; t.massa([[(a, b, w * (.62 - .13 * i)) for i, (a, b) in enumerate(z)]], CASCA, k.casca(90 + sem, 8, 1.4), forca=.9, luz=-.08 if sem == 2 else 0, sem=90 + sem)
        for i, (a, b) in enumerate(z[1:], 1):
            for l in ((-1) ** (i + sem), -((-1) ** (i + sem))):
                c = r.uniform(6, 10) if l == (-1) ** (i + sem) else 3.4; f = (a + l * c * .8 + g * .8, b - c * r.uniform(.6, 1.2)); t.fio([(a, b + 1), (a + l * c * .45, b - c * .3), f], CASCA, (2, 2, 3), 2.2, 1)
                if r.random() < .5:                                    # folhas secas que sobraram, em cacho torto
                    for _ in range(r.randrange(2, 5)):
                        u, v = f[0] + r.uniform(-3, 3) + g * .5, f[1] + r.uniform(-2, 4); h = r.randrange(3); t.pt(u, v, SECA, h); t.pt(u + 1, v, SECA, min(3, h + 1)); t.pt(u + (h == 0), v + 1, SECA, min(3, h + 1))
    # tronco em três feixes torcidos
    t.massa([[(qx, qy, 11.5), (*m1, 11), (*m2, 12.5), (tx, ty + 2, 9.5)], [(m2[0] + 8, m2[1] + 5, 8), (tx + 5, ty + 5, 7)]], CASCA, k.casca(44, 13, 1.9), forca=1.0, sem=44, luz=.02)
    t.massa([[(qx + 9, qy + 2, 5), (m1[0] + 11, m1[1] + 6, 4.6), (m2[0] + 4, m2[1] + 14, 3.6), (m2[0] - 6, m2[1] + 5, 2.4)]], CASCA, k.casca(45, 12, 1.5), forca=.9, luz=-.10, sem=45, linha=0)
    t.massa([[(qx - 8, qy + 3, 4.6), (m1[0] - 6, m1[1] - 1, 4.2), (m2[0] - 2, m2[1] - 6, 3.6), (tx - 3, ty - 4, 2.6)]], CASCA, k.casca(46, 12, 1.5), forca=.9, luz=.12, sem=46, linha=0)
    pe(1, .02); pe(2, -.04); ang = math.atan2(ty - m2[1], tx - m2[0]) + math.pi / 2; e = eixo(tx + 1, ty + 9, ang * .55)
    if dorme:                                                           # só um oco e uma rachadura na madeira
        for u, v in ((3, -1), (4, -1), (5, 0), (3, 0), (4, 0), (4, 1), (5, 1)):
            t.pt(*e(u, v), CASCA, 5, True)
        t.ruga([e(2, 10), e(6, 13), e(4, 18), e(7, 24)], 2); t.ruga([e(-3, 0), e(-4, 6)], 2)
    else:
        o = p["olho"]                                                   # oco do olho: fundo, torto, com a brasa solta lá dentro
        for v in range(-7, 8):
            for u in range(-6, 8):
                q = ((u - v * .18) / 5.2) ** 2 + (v / 6.4) ** 2 + (.24 if (u * 3 + v * 5) % 7 == 0 else 0)
                if q < .35 + .65 * o:
                    t.pt(*e(4 + u, v), BRASA if q < .42 * o else CASCA, (0 if q < .09 else 1 if q < .24 else 2) if q < .42 * o else 5 if q < .75 else 4, True)
        for v in range(-2, 3):
            t.pt(*e(4.4 + v * .2, v), BRASA, 4, True) if o > .6 else None
        for u, v, z in ((-6, -2, 3), (-6, -1, 2), (-7, -1, 4), (-6, 0, 4), (-5, -2, 4)):      # olho menor, quase apagado
            t.pt(*e(u, v), BRASA, z, True)
        b = p["boca"]                                                   # a boca é uma rachadura que abre de través, com farpas
        for i in range(-10, 11):
            h = (1.2 + 9 * b) * (1 - (i / 10.8) ** 2) ** .6 + (i % 3 == 0) * .8; c = e(3 + i * .9, 11.5 + i * .30)
            for v in range(int(-h * .45), int(h * .75) + 1):
                t.pt(c[0], c[1] + v, BRASA, 4 if v < h * .25 or b < .3 else 3 if v < h * .5 else 2, True)
            if i % 3 == 1:
                n = 1 + int(b * 4 + (i % 2)); [t.pt(c[0], c[1] - h * .45 + v, CERNE, 0 if v < n - 1 else 1, True) for v in range(n)]
            elif i % 3 == 2 and b > .3:
                n = 1 + int(b * 3); [t.pt(c[0], c[1] + h * .75 - v, CERNE, 1, True) for v in range(n)]
        t.fio([e(-1, 19 + b * 7), e(1, 25 + b * 6), e(-1, 31 + b * 4)], BRASA, (2, 3, 4), 1, 1, linha=0)           # fissura acesa que desce
    for i in range(11):                                                 # musgo: mantos no alto e barbas penduradas
        a, b = [(m2[0] - 10, m2[1] - 4), (m2[0] - 7, m2[1] - 9), (tx - 8, ty + 1), (m1[0] - 10, m1[1]), (m1[0] - 8, m1[1] + 7), (qx - 9, qy - 3), (tx - 4, ty - 5), (m2[0] - 11, m2[1] + 3), (tx + 9, ty + 1), (qx + 10, qy - 6), (m2[0] - 4, m2[1] - 11)][i]
        if t.cheio(a, b):
            c = r.uniform(5, 13); t.fio([(a, b), (a + .6, b + c * .5), (a + g * .7, b + c)], MUSGO, (0, 1, 2, 3), 3.4 if i % 3 else 2.4, 1, linha=0)
    antes = list(zip(t.e, t.t)); braco(t, *ombro1, p["m1"][0] + D, p["m1"][1] + A, p["l1"], .05, 81, p["dedos"], [(ombro1[0] + 2, ombro1[1] - 2, 9)]); im = t.imagem()
    if not dorme:
        so = lambda x, y: antes[y * 128 + x][0] is t.e[y * 128 + x] and antes[y * 128 + x][1] == t.t[y * 128 + x]; k.brilho(im, *e(4, 0), BRASA[1], 9, .42 * p["olho"], so); k.brilho(im, *e(3, 13), BRASA[2], 8, .4 * p["boca"], so)
    return im


def espinhos(im, x, f):
    """Raízes que furam o chão onde as mãos bateram e tornam a afundar."""
    t = Cena(im.width, im.height, 106)
    for i, (d, h, l) in enumerate(((-15, 10, -3), (-6, 19, -2), (3, 14, 4), (12, 21, 5), (20, 9, 6))):
        a = h * f; t.massa([[(x + d, 107, 3.2 * f), (x + d + l * .4 * f, 106 - a * .55, 2.2 * f), (x + d + l * f, 106 - a, .4)]], CASCA, k.casca(200 + i, 8, 1.3), forca=.9, sem=200 + i) if a > 3 else None
    im.alpha_composite(t.imagem()); return im


def folhas(im, f, x=70, y=42, sem=6, n=9):
    """Folhas secas soltas que descem balançando."""
    r = random.Random(sem)
    for i in range(n):
        v = r.uniform(.6, 1.2); a = x + r.uniform(-26, 26) + 4 * math.sin(f * 7 * v + i * 2); b = y + r.uniform(-14, 12) + 62 * f * v
        if b < 105 and f * v < 1.05:
            for u, w, z in ((0, 0, 0), (1, 0, 1), (1 if i % 2 else 0, 1, 2)):
                k.base.ponto(im, a + u, b + w, SECA[min(3, z + i % 2)])
    return im


def partes():
    B = BASE; s = lambda f, z=0.0: math.sin((f - z) * TAU); L = {}
    L["disfarce"] = [raiz(DORME), raiz(muda(DORME, galho=1.2, m1=(20.6, 13)))]
    # acorda: o olho acende antes, o tronco se dobra e os galhos descem rangendo
    a1 = muda(DORME, olho=.35, boca=0, galho=-1.5, t=(-5, -6)); a2 = muda(entre(a1, B, .35), olho=.6, m1=(9, 34), m2=(88, 32), galho=-3, dedos=1); a3 = muda(entre(a1, B, .8), olho=.8, m1=(16, 72), m2=(83, 66), galho=3, boca=.5, dedos=.9); a4 = muda(B, t=(3, 4), olho=1.15, boca=.75, m1=(24, 85), m2=(79, 83), galho=2.5)
    L["acordar"] = [raiz(a1), folhas(raiz(a2), .12), folhas(raiz(a3), .4), folhas(raiz(a4), .7)]
    L["parado"] = [raiz(muda(B, t=(1.1 * s(f, .05), 1.4 * s(f)), m1=(26 + .8 * s(f, .2), 82 + 1.1 * s(f, .15)), m2=(76 + 1.2 * s(f, .3), 80 + 1.2 * s(f, .22)), galho=1.6 * s(f, .3), boca=.12 + .10 * max(0, s(f, .1)), olho=[1, 1, 1.08, 1.12, 1, .9, .55, .9][i], dedos=.5 + .12 * s(f, .4))) for i, f in enumerate(j / 8 for j in range(8))]

    def andar(f):
        """As raízes andam em pares cruzados; o tronco tomba para o lado que pisa e os galhos vêm depois."""
        P = [fx.passo(f + d, 8, 7, .62) for d in (0, .5, .06, .56)]; b = math.cos((2 * f - .15) * TAU)
        return raiz(muda(B, q=(1.6 * s(f, .05), 1.2 * b), t=(6 + 3.0 * s(f, .12), 3 + 1.2 * math.cos((2 * f - .3) * TAU)), pes=tuple((x + d[0] + 1, d[1]) for (x, _), d in zip(PES, P)), m1=(28 + 6 * s(f, .02), 81 - 2.4 * abs(s(f, .1))), m2=(80 - 6 * s(f, .02), 79 - 2 * abs(s(f, .35))), galho=-2.6 * math.cos((f - .2) * TAU) - .5, boca=.2 + .08 * b))
    L["andar"] = [andar(j / 8) for j in range(8)]
    # aviso: puxa os braços para o alto, o tronco verga para trás e a rachadura se abre em brasa
    v1 = muda(B, q=(-1, 2), t=(-3, 5), m1=(16, 74), m2=(66, 84), galho=2, boca=.3, dedos=.2); v2 = muda(B, q=(-2, 0), t=(-7, -2), m1=(14, 40), m2=(80, 42), galho=4, boca=.6, dedos=.7, olho=1.15)
    v3 = muda(B, q=(-3, -1), t=(-11, -4), m1=(28, 17), m2=(74, 17), l1=1, galho=3, boca=1, dedos=1, olho=1.3); v4 = muda(v3, t=(-13, -3), m1=(25, 18), m2=(71, 17), galho=1, boca=.95)
    L["aviso"] = [raiz(v1), raiz(v2), folhas(raiz(v3), .1), folhas(raiz(v4), .3)]
    g1 = muda(B, q=(3, 1), t=(10, 2), m1=(70, 38), m2=(94, 40), l1=-1, galho=-6, boca=1, olho=1.3, dedos=.8); g2 = muda(B, q=(0, 5), t=(14, 13), m1=(70, 90), m2=(87, 87), l1=1, l2=-1, galho=-4, boca=.8, olho=1.2, dedos=.9)
    g3 = muda(g2, t=(13, 11), galho=5, boca=.6, m1=(69, 88), m2=(87, 86)); g4 = muda(g2, t=(12, 12), galho=2, boca=.4, olho=1); g5 = muda(g2, q=(0, 4), t=(11, 11), galho=-1, boca=.3, olho=1, m1=(67, 89), m2=(89, 87))
    L["golpe"] = [folhas(raiz(g1), .45), espinhos(fx.poeira(raiz(g2), 96, 106, .12, 16, lascas=8, tons=TERRA, frente=-.3), 98, .55), folhas(espinhos(fx.poeira(raiz(g3), 96, 106, .4, 16, lascas=8, tons=TERRA, frente=-.3), 98, 1.15), .25), folhas(fx.poeira(espinhos(raiz(g4), 98, .95), 96, 106, .7, 18, lascas=8, tons=TERRA, frente=-.3), .5), espinhos(raiz(g5), 95, .5)]
    c0 = muda(B, q=(3, 4), t=(11, 10), m1=(60, 89), m2=(85, 87), l1=1, galho=0, boca=.45, olho=.7); L["cansado"] = [raiz(c0), raiz(muda(c0, t=(10, 7.6), galho=1.5, boca=.6, olho=.8)), raiz(muda(c0, t=(11, 9), galho=-1, boca=.3, olho=.55))]
    d0 = muda(B, q=(-2, 3), t=(-10, 6), m1=(18, 84), m2=(70, 84), galho=4, boca=.4, olho=.4, dedos=.2); L["tonto"] = [raiz(d0), raiz(muda(d0, q=(1, 4), t=(8, 7), galho=-4, m1=(24, 86), m2=(80, 85)))]
    # morte: a brasa estala e apaga, e a terra puxa o corpo de volta; as mãos são as últimas a sumir
    m1 = muda(B, q=(-2, 2), t=(-12, -1), m1=(14, 56), m2=(80, 48), galho=5, boca=1, olho=1.4, dedos=1); m2 = muda(B, q=(0, 12), t=(-2, 6), m1=(20, 84), m2=(78, 82), galho=-4, boca=.8, olho=.8, dedos=1)
    m3 = muda(B, q=(0, 26), t=(5, 4), m1=(24, 89), m2=(80, 88), galho=4, boca=.5, olho=.5, dedos=.9); m4 = muda(B, q=(1, 41), t=(3, 4), m1=(27, 90), m2=(78, 90), galho=-3, boca=.3, olho=.3, dedos=.8)
    m5 = muda(B, q=(1, 57), t=(0, 4), m1=(28, 92), m2=(76, 92), galho=3, boca=0, olho=.1, dedos=.6); m6 = muda(B, q=(0, 76), t=(0, 4), m1=(29, 96), m2=(75, 95), galho=-1, boca=0, olho=.1, dedos=.4)
    terra = lambda im, f, sem=4: fx.poeira(im, 64, 106, f, 34, sem, 7, TERRA, 0)
    L["morte"] = [folhas(raiz(m1), .15), terra(folhas(raiz(m2), .35), .15), terra(folhas(raiz(m3), .55), .3, 7), terra(folhas(raiz(m4), .75), .3, 9), terra(raiz(m5), .35, 11), terra(raiz(m6), .4, 13), terra(muda_vazia(), .55, 13), terra(muda_vazia(), .85, 13)]
    h1 = muda(B, q=(-2, 1), t=(-8, 0), m1=(20, 74), m2=(72, 70), galho=5, boca=.7, olho=1.2, dedos=1); h2 = muda(B, q=(-5, 3), t=(-14, 4), m1=(10, 72), m2=(64, 64), galho=7, boca=.6, olho=.3, dedos=1)
    h3 = muda(B, q=(-3, 4), t=(-3, 7), m1=(20, 86), m2=(73, 84), galho=-5, boca=.3, olho=.7, dedos=.3); h4 = muda(B, q=(-1, 1), t=(-1, 2), galho=2, boca=.2)
    L["dano"] = [fx.clarao(raiz(h1)), folhas(raiz(h2), .12), folhas(raiz(h3), .4), folhas(raiz(h4), .65)]
    # raízes: enterra as duas mãos, e a brasa desce pelos braços até o chão
    e1 = muda(B, q=(0, 3), t=(7, 8), m1=(44, 88), m2=(84, 87), galho=2, boca=.4, olho=1.1, dedos=.8); e2 = muda(B, q=(0, 6), t=(9, 14), m1=(46, 94), m2=(86, 93), galho=-2, boca=.9, olho=1.3, dedos=1)
    L["aviso2"] = [raiz(e1), fx.poeira(raiz(e2), 66, 106, .2, 26, lascas=5, tons=TERRA, frente=0), fx.poeira(folhas(raiz(muda(e2, t=(8, 13), galho=2, olho=1.4)), .3), 66, 106, .45, 28, 6, 5, TERRA, 0)]
    L["golpe2"] = [folhas(raiz(muda(e2, q=(0, 7), t=(10, 16), galho=-6, boca=1, olho=1.4)), .15), folhas(raiz(muda(e2, t=(9, 13), galho=4, boca=.7, olho=1.2)), .45)]
    # espinhos: verga a copa toda para trás e a solta como um chicote
    u1 = muda(B, q=(-1, 1), t=(-8, 1), m1=(16, 72), m2=(68, 74), galho=5, boca=.3); u2 = muda(B, q=(-3, 1), t=(-14, 0), m1=(12, 64), m2=(62, 68), galho=8, boca=.7, olho=1.3, dedos=1)
    L["aviso3"] = [raiz(u1), raiz(u2), folhas(raiz(muda(u2, t=(-15, 1), galho=6)), .1)]
    L["golpe3"] = [folhas(raiz(muda(B, q=(3, 2), t=(16, 6), m1=(36, 72), m2=(90, 72), galho=-9, boca=1, olho=1.3, dedos=1)), .2, 88, 34, 9, 14), folhas(raiz(muda(B, q=(2, 3), t=(11, 7), m1=(34, 80), m2=(86, 80), galho=5, boca=.5, olho=1.1)), .5, 88, 34, 9, 14)]
    return L


def muda_vazia():
    return Cena(128, 112).imagem()
