"""O que as criaturas jogam, brotam e gritam. Mesma pele e mesmo contorno de cada uma: corpo.py e monstro_*.py.

Cada efeito é uma lista de quadros. CHAO diz a linha do chão, contada de baixo, nos que nascem dele.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import corpo as k  # noqa: E402
import corpo_efeitos as fx  # noqa: E402
from corpo import Cena, TAU  # noqa: E402
from monstro_fantasma import CARNE, MORTALHA, UNHA  # noqa: E402
from monstro_fungo import CHAPEU, ESPORO, FURO, TALO  # noqa: E402
from monstro_raiz import CASCA, CERNE, TERRA  # noqa: E402
from monstro_slime import LODO, OSSO  # noqa: E402
from monstro_troll import ROCHA  # noqa: E402

CHAO = {"broto": 8, "raiz": 8, "mao": 8, "gosma_chao": 14, "pedra_racha": 14}


def vazio(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def gosma(n=8):
    """Bola de lodo com um dente boiando. Estica, encolhe e pinga."""
    L = []
    for i in range(n):
        f = i / n; t = Cena(40, 40); a = 1.4 * math.sin(f * TAU * 2); g = f * TAU
        t.massa([[(20 + math.cos(g + j * 2.1) * (2.6 + a * .5), 19 + math.sin(g + j * 2.1) * (2.2 - a * .4), 5.2 - j * .7) for j in range(3)]], LODO, k.pele(19, 3.4), forca=.4, luz=.05, sem=21, cortes=(1.0, .7, .32, -.05, -.42))
        q = (f * 1.3) % 1; t.massa([[(17 + 2 * math.sin(g), 26 + 5 * q, 1.9 * (1 - q * .5)), (17 + 2 * math.sin(g), 28 + 8 * q, .8)]], LODO, luz=-.1, sem=22)
        x, y = 20 + 2.4 * math.cos(g), 19 + 2 * math.sin(g); t.pt(x, y, OSSO, 0); t.pt(x, y + 1, OSSO, 1); t.pt(x + 1, y, OSSO, 2); t.pt(16, 15, LODO, 0, True); t.pt(17, 14, LODO, 0, True); L.append(t.imagem())
    return L


def gosma_chao(n=12):
    """Espatifa, vira poça grudenta e seca pelas beiras."""
    L = []; r = random.Random(5); G = [(r.uniform(-1, 1), r.uniform(.5, 1.1), r.uniform(1.2, 2.6)) for _ in range(9)]
    for i in range(n):
        f = i / (n - 1); t = Cena(72, 48, 36); x, abre = 36, min(1, .55 + i * .22); seca = max(0, (f - .62) / .38); w = 21 * abre * (1 - .42 * seca)
        t.massa([[(x - w, 34, .9), (x - w * .55, 33, 2.2 - seca), (x, 32.6, 2.6 - 1.2 * seca), (x + w * .55, 33.2, 2 - .8 * seca), (x + w * 1.04, 34, .8)], [(x - w * .75, 35, 1), (x - w * .2, 35.4, 1.3), (x + w * .62, 35, 1.1)]], LODO, k.pele(23, 4), luz=-.34, sem=24)
        if i < 5:
            q = i / 4.5
            for v, a, z in G:                                           # coroa de respingos
                X, Y = x + v * (9 + 22 * q), 30 - a * 26 * q * (1 - q * .85) * 1.7; t.massa([[(X, Y, z * (1 - q * .5)), (X - v * 2, Y + 2, z * .5)]], LODO, sem=int(a * 90)) if Y < 32 else None
        for u in (-.5, .2, .55):                                        # bolhas que estouram na poça
            q = (f * 2.2 + u) % 1; t.pt(x + u * w, 33 - (q > .5), LODO, 0 if q > .5 else 1, True)
        t.pt(x - w * .4, 32, LODO, 0, True); t.pt(x - w * .4 + 1, 32, LODO, 0, True); t.pt(x + w * .2, 33, LODO, 1, True); L.append(t.imagem())
    return L


def esporo(n=8):
    """Bolinha acesa com cílios que remam."""
    L = []
    for i in range(n):
        f = i / n; t = Cena(32, 32); y = 16 + 1.2 * math.sin(f * TAU)
        for j in range(6):
            a = j / 6 * TAU + .5 * math.sin(f * TAU + j); t.fio([(16 + math.cos(a) * 4, y + math.sin(a) * 4), (16 + math.cos(a + .35) * 7.4, y + math.sin(a + .35) * 7.4)], ESPORO, (2, 3), 1, 1)
        t.massa([[(16, y, 4.8)]], CHAPEU, k.pele(33, 2.4), sem=33); [t.pt(16 + u, y + v, ESPORO, z) for u, v, z in ((-2, -1, 0), (1, -2, 1), (2, 1, 1), (-1, 2, 1), (0, 0, 0), (-2, 0, 1))]; im = t.imagem(); k.brilho(im, 16, y, ESPORO[0], 9, .34); L.append(im)
    return L


def esporo_some(n=6):
    L = []; r = random.Random(3); P = [(r.uniform(0, TAU), r.uniform(6, 15), r.choice((1, 2, 2))) for _ in range(18)]
    for i in range(n):
        im = vazio(40, 40); f = (i + 1) / n
        for a, d, l in P:
            if r.random() > f * .55:
                x, y = 20 + math.cos(a) * d * f ** .6, 20 + math.sin(a) * d * f ** .6 * .85 - 2 * f; [k.base.ponto(im, x + u, y + v, ESPORO[min(3, int(f * 3) + (u + v > 0))]) for u in range(l) for v in range(l)]
        L.append(im)
    return L


def terra_abre(t, x, y, f):
    """Montinho de terra que racha antes de algo sair."""
    if f > 0:
        t.massa([[(x - 9 * f, y, 1.6), (x - 3, y - 2.4 * f, 2.6 * f + .6), (x + 4, y - 1.8 * f, 2.4 * f + .6), (x + 10 * f, y, 1.4)]], ESC_TERRA, k.pele(51, 2.6), forca=.8, sem=51)


ESC_TERRA = k.Escala(("#ad8f6c", "#836750", "#5c4840", "#3c3034", "#251f28"), "#120f16")


def broto(n=14):
    """O chão racha, um cogumelo salta, incha, estoura e murcha."""
    A = (0, 0, 0, .35, .8, 1.12, 1, 1.04, 1, .92, .74, .5, .28, .1); L = []
    for i in range(n):
        t = Cena(48, 56, 47); h = A[i]; x = 24; terra_abre(t, x, 47, (.5, .8, 1, 1, 1, 1, 1, 1, .9, .8, .6, .5, .3, .2)[i])
        if h > .15:
            for dx, e, inc, sm in ((-9, .62, -3, 1), (9, .54, 3, 2), (0, 1, .6, 3)):
                a = 27 * h * e; topo = 46 - a; t.massa([[(x + dx, 47, 2.6 * e + .6), (x + dx + inc * .4, 47 - a * .5, 2.2 * e + .4), (x + dx + inc, topo + 3, 2.8 * e + .4)]], TALO, k.pele(9 + sm, 3), sem=60 + sm)
                w = 8.6 * e * (1.18 if i in (5, 6) else 1); t.massa([[(x + dx + inc - w * .55, topo + 1, w * .46), (x + dx + inc, topo - w * .20, w * .62), (x + dx + inc + w * .55, topo + 1.4, w * .42)]], CHAPEU, k.pele(31, 3), sem=64 + sm)
                for u, v in ((-.4, -.1), (.2, -.35), (.45, .1)):
                    t.pt(x + dx + inc + u * w, topo + v * w, ESPORO if 4 <= i <= 7 else FURO, 0)
        im = t.imagem()
        if 4 <= i <= 8:
            r = random.Random(7); q = (i - 3) / 6
            for _ in range(16):
                a, d = r.uniform(-math.pi, 0), r.uniform(12, 26) * q; [k.base.ponto(im, 24 + math.cos(a) * d + u, 28 + math.sin(a) * d * .9 + u, ESPORO[1 if q < .5 else 2]) for u in (0, 1)]
        L.append(im)
    return L


def raiz(n=14):
    """Raízes que furam o chão, torcem e tornam a afundar."""
    A = (0, 0, 0, .55, 1.08, 1, .97, 1, .98, .9, .7, .45, .22, .08); L = []
    for i in range(n):
        t = Cena(56, 72, 63); h = A[i]; x = 28; terra_abre(t, x, 63, (.5, .8, 1, 1.2, 1.2, 1.2, 1.2, 1.2, 1.1, 1, .8, .6, .4, .2)[i]); torce = 1.6 * math.sin(i * .9)
        if h > .1:
            for j, (d, alt, l, gr) in enumerate(((-11, 22, -7, 2.8), (10, 27, 8, 3), (-4, 38, -5, 3.6), (4, 46, 4, 4.2))):
                a = alt * h; t.massa([[(x + d, 64, gr), (x + d + l * .3 + torce * .4, 63 - a * .4, gr * .8), (x + d + l * .9 - torce * .6, 63 - a * .75, gr * .52), (x + d + l * .5 + torce, 63 - a, .5)]], CASCA, k.casca(200 + j, 9, 1.4), forca=.9, sem=200 + j)
                if h > .6:
                    b = 63 - a * .55; t.fio([(x + d + l * .5, b), (x + d + l * .5 + (6 if l > 0 else -6), b - 6)], CASCA, (2, 3), 2, 1); t.pt(x + d + l * .4, b + 4, CERNE, 1, True)
        im = t.imagem(); L.append(fx.poeira(im, x, 63, min(.95, (i - 2) / 6), 16, lascas=8, tons=TERRA, frente=0) if 3 <= i <= 7 else im)
    return L


def mao(n=14):
    """Mãos pálidas que saem do chão, agarram o ar e são puxadas de volta."""
    A = (0, 0, 0, .5, .9, 1.06, 1, 1, .98, .94, .76, .5, .24, .06); L = []
    for i in range(n):
        t = Cena(56, 64, 55); h = A[i]; x = 28
        if i < 13:                                                      # poça de sombra de onde elas vêm
            q = min(1, (i + 1) / 3) * (1 if i < 10 else (13 - i) / 4); t.massa([[(x - 15 * q, 55, 1.6), (x, 54, 3.4 * q + .4), (x + 15 * q, 55, 1.6)]], UNHA, k.pele(8, 4), sem=8)
        if h > .1:
            for j, (d, alt, l, vira) in enumerate(((-13, 24, -4, -1), (12, 21, 5, 1), (0, 35, 2, 1))):
                a = alt * h; treme = 1.3 * math.sin(i * .9 + j * 2); px, py = x + d + l + treme, 53 - a; abre = 1.0 if i < 6 else .30 + .12 * math.sin(i * 1.1 + j)
                t.massa([[(x + d, 56, 2.5), (x + d + l * .2, 55 - a * .45, 1.5), (px - vira * .6, py + 6, 1.7)]], CARNE, k.pele(61 + j, 4), sem=61 + j)      # antebraço seco
                t.massa([[(px - 1.6, py + 3.4, 2.4), (px + 1.4, py + 1.4, 2.9)]], CARNE, k.pele(66, 3), sem=66 + j, solda=[(px, py + 6, 2.6)])                  # palma
                t.ruga([(px - 2, py + 3), (px + 2, py + 3.6)])
                for u, c in ((-1.5, 7.5), (-.5, 10), (.5, 10.4), (1.5, 8.2)):  # dedos compridos, separados, com unha escura
                    b0 = (px + u * 1.9, py); b1 = (px + u * (2.2 + 1.5 * abre) + (1 - abre) * vira * 2.6, py - c * (.42 + .14 * abre)); b2 = (b1[0] + u * 1.3 * abre + (1 - abre) * vira * 3.4, b1[1] - c * (.50 * abre) + (1 - abre) * 3.2)
                    t.fio([b0, b1, b2], CARNE, (0, 1, 1, 2), 1.7, 1); t.pt(*b2, UNHA, 0); t.pt(b2[0] + .4 * u, b2[1] + (-1 if abre > .6 else 1), UNHA, 1)
                t.fio([(px - vira * 2.6, py + 2.4), (px - vira * 6, py - 1.4), (px - vira * 7, py - 4.4 * abre)], CARNE, (1, 1, 2), 1.7, 1)                     # polegar
        im = t.imagem()
        if h > .3:
            k.brilho(im, x, 40, MORTALHA[1], 13, .16)
        L.append(im)
    return L


def pedra(n=8):
    """A rocha do troll, girando no ar."""
    L = []
    for i in range(n):
        t = Cena(48, 48); g = i / n * TAU; P = [(24 + math.cos(g + a) * d, 24 + math.sin(g + a) * d, r) for a, d, r in ((0, 5, 6.4), (2.0, 4.6, 7), (4.1, 5.2, 5.8), (5.3, 4, 5.4))]
        t.massa([P[:2], P[1:3], P[2:]], ROCHA, k.casca(77, 6, 2.6), forca=.9, sem=77); [t.ruga([(24 + math.cos(g + a) * 7, 24 + math.sin(g + a) * 7), (24 + math.cos(g + a + .8) * 2, 24 + math.sin(g + a + .8) * 2), (24 + math.cos(g + a + 1.7) * 6, 24 + math.sin(g + a + 1.7) * 6)], 2) for a in (.4, 3.2)]; L.append(t.imagem())
    return L


def pedra_racha(n=11):
    """Bate, parte em pedaços e levanta pó."""
    L = []; r = random.Random(9); P = [(r.uniform(-1, 1), r.uniform(.4, 1.1), r.uniform(2, 5)) for _ in range(9)]
    for i in range(n):
        f = i / (n - 1); t = Cena(96, 72, 58); x = 48
        for j, (v, a, z) in enumerate(P):
            X = x + v * (8 + 30 * f ** .7); Y = min(57 - z * .5, 50 - a * 60 * f * (1 - f * 1.25)); q = z * (1 if f < .7 else 1 - (f - .7) / .3)
            if q > .8:
                t.massa([[(X - q * .4, Y, q), (X + q * .5, Y - q * .3, q * .8)]], ROCHA, k.casca(80 + j, 4, 2), forca=.8, sem=80 + j)
        L.append(fx.poeira(t.imagem(), x, 58, min(.98, .1 + f * .9), 26, lascas=5, frente=0))
    return L


def espinho(q, voltas=16):
    """Lasca de galho com ponta de brasa apagada. Um quadro por ângulo, no sentido do relógio."""
    a = q / voltas * TAU; ca, sa = math.cos(a), math.sin(a); t = Cena(40, 40); em = lambda u, v: (20 + u * ca - v * sa, 20 + u * sa + v * ca)
    t.massa([[(*em(-10, .5), 1.2), (*em(-3, 0), 2.5), (*em(4, 0), 1.8), (*em(12, 0), .4)]], CASCA, k.casca(91, 6, 1.4), forca=.9, sem=91); t.fio([em(-4, 1), em(-8, 5)], CASCA, (2, 3), 1.6, 1); t.fio([em(0, -1), em(-4, -4.6)], CASCA, (1, 3), 1.6, 1); t.pt(*em(3, 0), CERNE, 0, True); return t.imagem()


def anel(tons, n=12, w=256, h=184, sem=3, riscos=26):
    """Grito que se vê: arcos rasgados que abrem até a beira. Em cada quadro o raio é (i + 1) / n do todo."""
    L = []; ru = k.base.ruido(sem, 7); r2 = k.base.ruido(sem + 4, 2.4); r = random.Random(sem); R = [(r.uniform(0, TAU), r.uniform(.72, .96), r.uniform(5, 15)) for _ in range(riscos)]
    for i in range(n):
        im = vazio(w, h); px = im.load(); f = (i + 1) / n; raio = f * (w / 2 - 5); gr = 3.4 + 4.2 * math.sin(min(1, f * 1.15) * math.pi)
        for y in range(h):
            for x in range(w):
                dx, dy = x + .5 - w / 2, (y + .5 - h / 2) * w / h; d = math.hypot(dx, dy)
                if abs(d - raio) > gr + 3:
                    continue
                a = math.atan2(dy, dx); q = d - raio + (ru(x + i * 3, y) - .5) * 5; falha = r2(a * 9 + 60, i * .7 + 20) + .30 * r2(x, y)
                if -gr < q < gr * .55 and falha > .30 + .34 * max(0, f - .6):
                    u = (q + gr) / (gr * 1.55); px[x, y] = tons[0 if u > .74 else 1 if u > .45 else 2 if u > .2 else 3]
        for a, e, c in R:                                               # riscos que correm atrás da onda
            for j in range(int(c * (1 - f * .5))):
                d = raio * e - j; X, Y = w / 2 + math.cos(a) * d, h / 2 + math.sin(a) * d * h / w
                if d > 4 and 0 <= X < w and 0 <= Y < h:
                    px[int(X), int(Y)] = tons[1 if j < 3 else 2]
        L.append(im)
    return L


UIVO = [k.base.c(x) for x in ("#f4ead0", "#bdb2a0", "#7d7680", "#4a4658")]
LAMENTO = [k.base.c(x) for x in ("#eef6ee", "#a9cfd0", "#5f8fa6", "#33506e")]


def alvo(n=10):
    """Sombra que cresce no chão: é ali que vai cair ou brotar."""
    L = []; ru = k.base.ruido(6, 4)
    for i in range(n):
        im = vazio(64, 40); f = .35 + .65 * (i + 1) / n
        for y in range(40):
            for x in range(64):
                d = math.hypot((x - 31.5) / 27, (y - 19.5) / 14) / f + (ru(x, y) - .5) * .3
                if d < .84 or .92 < d < 1.02 and (int(math.atan2(y - 19.5, x - 31.5) * 6 + i) % 3):
                    im.putpixel((x, y), (14, 8, 20, 120 if d < .84 else 225))
        L.append(im)
    return L


def todos():
    import grao
    L = {"gosma": gosma(), "gosma_chao": gosma_chao(), "esporo": esporo(), "esporo_some": esporo_some(), "broto": broto(), "raiz": raiz(), "mao": mao(), "pedra": pedra(), "pedra_racha": pedra_racha(), "espinho": [espinho(q) for q in range(16)], "uivo": anel(UIVO), "lamento": anel(LAMENTO, sem=8), "alvo": alvo()}
    for n in ("uivo", "lamento"):
        L[n] = grao.assentar(L[n], linha=(18, 18, 32) if n == "uivo" else (14, 24, 40))
    return {"criatura_" + n: q for n, q in L.items()}


if __name__ == "__main__":
    L = todos(); s = Image.new("RGBA", (1560, 1500), (100, 126, 96, 255)); y = 4
    for n, q in L.items():
        e = 1 if n.endswith(("uivo", "lamento")) else 2; x = 4; passo = 2 if n.endswith(("uivo", "lamento")) else 1
        for im in q[::passo]:
            if x + im.width * e < 1556:
                s.alpha_composite(im.resize((im.width * e, im.height * e), 0), (x, y))
            x += im.width * e + 2
        y += q[0].height * e - (30 if e == 2 and q[0].height > 50 else 0) + 2
    s.convert("RGB").save(sys.argv[1])
