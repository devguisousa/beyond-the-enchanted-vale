"""Slime: lodo de caverna que engoliu alguém. O crânio boia lá dentro, com luz nas órbitas. Célula 48x48, chão em y=43."""
import math
import random
import corpo as k
import corpo_efeitos as fx
from corpo import Cena, Escala, muda, TAU

LODO = Escala(("#cfe0a8", "#84a274", "#4c7565", "#315459", "#213a47", "#162834", "#0e1a26"), "#070c14", "#62a08c")
OSSO = Escala(("#e9e2c6", "#b9b594", "#7d8a74", "#4a5f5a"), "#080e16")
FUNDO = Escala(("#0e1820", "#0a1118"), "#080e16")
OLHO = Escala(("#ffe39a", "#f59a34", "#8a4a22"), "#080e16")
CHAO = 42
# crânio de três quartos, com a têmpora afundada e um dente a menos; a mandíbula vai à parte
CRANIO = ("..000001..", ".00000001.", "0000001112", "000kk01kk2", "10kkkk1kk2", "10kyyk1yk2", ".10kk0k112", "..100kk12.", "..1k1k1k..")
MANDIBULA = ("2.k.k.k2", "11212112", ".112122.")

BASE = dict(w=13.0, h=16.0, dx=0.0, sobe=0.0, cx=0.0, cy=0.0, boca=0, olho=1, f=0.0, abas=1.0, cauda=0.0, some=0.0, mao=0.0)


def ossada(t, x, y, boca, olho, fora=False, mand=True):
    """Desenha o crânio meio afogado: a parte de baixo e a da direita se perdem no lodo."""
    x, y = int(round(x)), int(round(y))
    if mand:
        for j, l in enumerate(MANDIBULA):
            for i, z in enumerate(l):
                if z != "." and (fora or t.cheio(x + 1 + i, y + 9 + boca + j)):
                    t.pt(x + 1 + i, y + 9 + boca + j, FUNDO if z == "k" else OSSO, 0 if z == "k" else int(z) + (0 if fora else 1))
        for j in range(boca):
            for i in range(2, 8):
                t.pt(x + i, y + 9 + j, FUNDO, 0, not fora)
    for j, l in enumerate(CRANIO):
        for i, z in enumerate(l):
            if z == "." or not fora and not t.cheio(x + i, y + j):
                continue
            if z == "k" or z == "y":
                t.pt(x + i, y + j, FUNDO, 0)
                if z == "y" and olho:
                    t.pt(x + i, y + j, OLHO, 2 if olho < 1 else 1 if i in (3, 8) else 0)
            else:
                t.pt(x + i, y + j, OSSO, min(3, int(z) + (0 if fora else 2 if j > 6 or i > 8 else 1 if i + j > 5 else 0)))


def slime(p):
    t = Cena(48, 48, CHAO); w, h, f = p["w"], p["h"], p["f"]; x, ch = 23.5, CHAO - p["sobe"]; on = lambda z, a: a * math.sin((f - z) * TAU); r = h * .42; topo = ch - h; dx = p["dx"]
    corpo = [[(x - w * .52, ch - r * .72, r * .84), (x - w * .04, ch - r * .95, r * 1.02), (x + w * .50, ch - r * .66, r * .78)], [(x + dx * .4 - .5, ch - r, r), (x + dx - w * .20 + on(.1, .5), topo + h * .36, h * .36)], [(x + dx * .7 + 1, ch - r, r), (x + dx + w * .26 + on(.2, .8), topo + h * .42, h * .27)], [(x - w * .5, ch - r, r * .7), (x - w * .60 + dx * .5 + on(.4, .6), ch - h * .50, h * .22)]]
    if p["sobe"] < 1:                                                   # abas que se arrastam no chão, cada uma no seu tempo
        a = p["abas"]; corpo += [[(x - w * .7, ch - 1.4, 2.6), (x - w * 1.04 * a - on(.15, 1), ch, 1.3)], [(x + w * .7, ch - 1.2, 2.4), (x + w * 1.02 * a + on(.35, 1), ch + .2, 1.2)], [(x + w * .15, ch - 1, 2.4), (x + w * .42 + on(.5, .8), ch + .6, 1.8)]]
    if p["cauda"]:                                                      # fio que estica quando ele se solta do chão
        c = p["cauda"]; corpo += [[(x - w * .3, ch - 3, 3.4), (x - w * .42 - 1, ch + c * .5, 1.8), (x - w * .5 - 1.6, ch + c, .7)], [(x + w * .24, ch - 3, 3), (x + w * .2 - .6, ch + c * .55, .8)]]
    t.massa(corpo, LODO, k.pele(19, 4.6), forca=.42, luz=.02, sem=19, cortes=(1.02, .74, .36, -.02, -.40), chapa=.95)
    for i, (u, v, c, z) in enumerate(((-.62, .62, 5, .0), (-.18, .86, 6, .3), (.52, .60, 6, .55), (.24, .42, 4, .8), (-.42, .34, 4, .15))):      # lodo que escorre em gotas grossas
        a, b = x + u * w + dx * v, ch - v * h + 1.5 * ((f + z) % 1); t.escurece([(a + 1, b + j) for j in range(1, int(c * h / 16) + 1)], 1); t.escurece([(a, b + j) for j in range(int(c * h / 16))], -1); t.escurece([(a, b + c * h / 16)], -1)
    if h > 6.5 and p["some"] < .3:
        ossada(t, x - 5 + dx * .55 + p["cx"], ch - h * .52 - 5.4 + p["cy"], p["boca"], p["olho"])
        a, b = x - w * .72 + 1 + p["cx"] * .5, ch - h * .20 + on(.4, .6)                                                                        # costela atravessada e um osso de dedo
        for i, (u, v) in enumerate(((0, 0), (1, -1), (2, -1), (3, -2), (4, -2))):
            t.pt(a + u, b + v, OSSO, 2 if i % 4 else 1, True)
        a, b = x + w * .60 + p["cx"] * .4, ch - h * .34 + on(.7, .7); [t.pt(a + u, b + v, OSSO, z, True) for u, v, z in ((0, 0, 1), (0, 1, 2), (1, 2, 2), (1, 3, 1))]
    if p["mao"]:                                                        # a mão do morto fura o lodo na hora do bote
        c = p["mao"]; a, b = x + w * .62 + dx * .4, ch - h * .46; e = (a + 5.5 * c, b - 2.4 * c); t.fio([(a - 2, b + 1), ((a + e[0]) / 2, (b + e[1]) / 2 + .6), e], OSSO, (3, 2, 1), 2, 2)
        for u, v in ((4.4, -2.4), (5, -.2), (3.8, 2)):
            t.fio([e, (e[0] + u * .5 * c, e[1] + v * .7 * c - .6), (e[0] + u * c, e[1] + v * c + .8)], OSSO, (1, 0, 1), 1, 1)
    # brilho molhado e bolhas que sobem
    a, b = x - w * .46 + dx * .55, topo + h * .24
    for u, v in ((0, 0), (1, 0), (2, -1), (3, -1), (-1, 1), (-1, 2)):
        t.pt(a + u, b + v, LODO, 0, True)
    for i, (u, v) in enumerate(((-.30, .2), (.34, .1), (.05, .0))):
        q = (f + i * .37 + v) % 1; a, b = x + u * w + on(i * .3, .6), ch - 1.5 - q * h * .62
        if q < .85 and t.cheio(a, b) and t.e[int(b) * 48 + int(a)] is LODO:
            t.pt(a, b, LODO, 1, True); t.pt(a + 1, b + 1, LODO, 5, True)
    im = t.imagem()
    if h > 6.5 and p["olho"] and p["some"] < .3:
        ex, ey = x - 5 + dx * .55 + p["cx"], ch - h * .52 - 5.4 + p["cy"]; k.brilho(im, ex + 4, ey + 5, OLHO[1], 3, .3 * min(1, p["olho"])); k.brilho(im, ex + 7, ey + 5, OLHO[1], 3, .25 * min(1, p["olho"]))
    return im


def respingos(im, f, sem=2, n=9, larg=15, y=40):
    """Gotas de lodo que saltam e caem."""
    r = random.Random(sem); px = im.load()
    for i in range(n):
        v = r.uniform(-1, 1); a = int(23.5 + v * (5 + larg * f)); z = int(y - r.uniform(12, 26) * f * (1 - f * .92) * (1.25 - abs(v) * .5) * 1.4)
        for u, w in ((0, 0), (1, 0), (0, 1), (1, 1))[:4 if i % 3 == 0 else 2 if i % 3 == 1 else 1]:
            if 0 <= a + u < 48 and 0 <= z + w <= CHAO and px[a + u, z + w][3] == 0:
                px[a + u, z + w] = LODO[1 if u + w == 0 else 3]
    return im


def restos(f, olho, rola):
    """O lodo escorre para as frestas e o crânio fica, até a luz apagar."""
    t = Cena(48, 48, CHAO); x = 23.5; w = 17.5 * (1 - .6 * f); r = random.Random(4)
    if f < 1:
        for i in range(5):
            a = x + (i - 2) * w * .46 + r.uniform(-1, 1); q = (2.8 - abs(i - 2) * .5) * (1 - .8 * f); t.massa([[(a - 3 * (1 - f), CHAO - q * .3, q), (a + 3 * (1 - f), CHAO, q * .8)]], LODO, k.pele(19, 4), luz=-.05, sem=19 + i) if q > .5 else None
        t.pt(x - 8 * (1 - f), CHAO - 2 + (f > .4), LODO, 0, True); t.pt(x - 7 * (1 - f), CHAO - 2 + (f > .4), LODO, 0, True)
    ossada(t, x - 5 + rola, CHAO - 9, 0, olho, True, False); return t.imagem()


def partes():
    B = BASE; s = lambda f, z=0.0: math.sin((f - z) * TAU); L = {}
    # respira em ondas; o crânio boia atrasado e olha em volta
    L["parado"] = [slime(muda(B, w=13.2 + .8 * s(f, .5), h=16 + 1.0 * s(f), dx=.9 * s(f, .2), cx=.9 * s(f, .35), cy=.8 * s(f, .3), f=f, olho=.5 if i == 6 else 1)) for i, f in enumerate(j / 8 for j in range(8))]
    # aviso: achata, treme e o crânio desce ao fundo, de boca aberta
    L["aviso"] = [slime(muda(B, w=15.4, h=12.5, f=.1, cy=.6, abas=.96)), slime(muda(B, w=17.6, h=9.6, f=.3, cy=.4, boca=0, olho=1.3, dx=-1.4, abas=.94)), slime(muda(B, w=17.0, h=9.8, f=.45, cy=.2, olho=1.3, dx=-2.4, cx=-.8, abas=.98))]
    L["salto"] = [slime(muda(B, w=8.6, h=22, dx=3.4, mao=.7, f=.5, cx=.8, cy=-2, boca=1, olho=1.3, abas=1.1)), slime(muda(B, w=9, h=20.5, dx=3, sobe=7, cauda=7, mao=1, f=.6, cx=.8, cy=-1, boca=2, olho=1.3)), slime(muda(B, w=11.4, h=17.5, dx=1.2, sobe=11, cauda=4, mao=1, f=.75, boca=2, olho=1.3)), slime(muda(B, w=10.2, h=19, dx=-1.8, sobe=5, cauda=0, mao=.8, f=.9, cx=.4, cy=1.6, boca=2, olho=1.3))]
    L["pouso"] = [respingos(slime(muda(B, w=18, h=8.6, f=.1, cy=.8, abas=1.02, olho=1)), .35), respingos(slime(muda(B, w=11.6, h=18.5, f=.35, cy=-1.4, boca=1, dx=.8)), .75), slime(muda(B, w=14.6, h=13.6, f=.6, cy=1, dx=-.6))]
    L["tonto"] = [slime(muda(B, w=15, h=12.6, dx=-3.4, cx=-2, cy=1, f=.2, olho=.5, boca=1)), slime(muda(B, w=15, h=12.6, dx=3.4, cx=2, cy=1, f=.7, olho=.5, boca=1))]
    # morte: estufa, estoura e o lodo foge pelas frestas; o crânio rola e apaga
    L["morte"] = [slime(muda(B, w=15, h=20, f=.2, cy=-2, boca=2, olho=1.3)), respingos(respingos(restos(0, 1.3, -1), .3, 5, 12, 18), .5, 8, 8, 20, 34), respingos(restos(.2, 1, 0), .85, 5, 9, 18), restos(.45, .5, 2), restos(.72, .5, 3), restos(1, 0, 3)]
    h1 = muda(B, w=12.6, h=16.5, dx=-3, cx=-1.4, boca=1, olho=1.3, f=.1); L["dano"] = [fx.clarao(slime(h1)), respingos(slime(muda(h1, w=10.4, h=19, dx=-6.5, cx=-3, f=.3, boca=2, olho=.5)), .45, 6, 5), slime(muda(B, w=16.4, h=11, dx=3, cx=1.6, f=.55, olho=.5, cy=.6)), slime(muda(B, w=12.4, h=17.2, dx=-1, cx=-.5, f=.8))]
    # cuspe: empina para trás, enche a boca e joga o corpo todo na cusparada
    L["aviso2"] = [slime(muda(B, w=14.8, h=13.8, dx=-2.2, cx=-1, boca=1, f=.1)), slime(muda(B, w=12.2, h=19.6, dx=-3.8, cx=-1.8, cy=-1.4, boca=2, olho=1.3, f=.3)), slime(muda(B, w=12.8, h=20.6, dx=-4.4, cx=-2, cy=-1.8, boca=1, olho=1.3, f=.42))]
    L["golpe2"] = [respingos(slime(muda(B, w=11.8, h=17, dx=5.4, cx=3.4, cy=-.6, boca=2, olho=1.3, f=.55)), .28, 9, 6, 20, 32), slime(muda(B, w=14.8, h=13.6, dx=2.6, cx=1.4, cy=.8, boca=1, f=.72))]
    # estouro: incha até quase rasgar, com o crânio apertado contra a pele, e desaba em gotas
    L["aviso3"] = [slime(muda(B, w=14.6, h=17.6, dx=.8, cy=-.8, f=.15)), slime(muda(B, w=16.4, h=21, dx=-1.2, cx=.8, cy=-2, boca=1, olho=1.3, f=.4)), slime(muda(B, w=17.6, h=23.4, dx=1, cx=-.8, cy=-3, boca=2, olho=1.3, f=.65))]
    L["golpe3"] = [respingos(respingos(slime(muda(B, w=18.4, h=7.8, cy=1, olho=1.3, f=.2)), .34, 13, 14, 20, 34), .2, 14, 8, 14, 30), respingos(slime(muda(B, w=16.8, h=10, cy=.6, olho=.5, f=.5)), .8, 13, 9, 20)]
    return L
