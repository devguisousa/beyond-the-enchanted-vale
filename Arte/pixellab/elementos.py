"""Feitiços de fogo e água e os três especiais, pintados com o motor de fluidos.py.

Laços: a emissão depende só da fase dentro da volta, então o último quadro emenda no primeiro.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import fluidos as f  # noqa: E402
from fluidos import P, TAU, ACHATA, AGUA, FOGO, VAZIO  # noqa: E402

c = f.c


def vazio(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def girado(ang):
    """Vetor do plano da tela, com x para a frente e z para cima, virado `ang` graus para baixo."""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a); return lambda x, z: (x * ca + z * sa, z * ca - x * sa)


def sorte(t, volta, sem):
    """Sorteio que se repete a cada volta."""
    return random.Random(int((t % volta) * 3000 + .5) * 131 + sem)


# ------------------------------------------------------------------ fogo
def sopro(ang, n=14, fps=20, lado=208):
    v = girado(ang); r = random.Random(4); cor = f.Corrente(8, 26, 105)
    def nascer(t0, t1):
        o = []
        if t0 < .36:
            for _ in range(7):
                a = math.radians(r.gauss(0, 15)); q = r.uniform(170, 330); x, z = v(12, r.uniform(-3, 3)); vx, vz = v(math.cos(a) * q, math.sin(a) * q); o.append(P(x, 0, z, vx, 0, vz, r.uniform(4, 7), r.uniform(8, 13), r.uniform(.22, .46), r.uniform(.6, 1)))
            a, q = math.radians(r.gauss(0, 20)), r.uniform(240, 460); vx, vz = v(math.cos(a) * q, math.sin(a) * q); o.append(P(*[(p, 0, s) for p, s in [v(14, 0)]][0], vx, 0, vz, 1, 1, r.uniform(.25, .55), 1, 5))
        if .14 < t0 < .5:
            q = r.uniform(30, 84); x, z = v(q, r.uniform(-.34, .34) * q); vx, vz = v(60, 0); o.append(P(x, 0, z, vx, 0, vz + 26, r.uniform(5, 8), r.uniform(1, 9), r.uniform(.2, .36), 0, 3))
        return o
    L = []
    for B in f.simular(n, fps, nascer, cor, 0, 60, 3.2, antes=.05):
        S, F = f.campo(B, lado, lado, lado // 2, lado // 2, .004, filtro=(3,)), f.campo(B, lado, lado, lado // 2, lado // 2, .011, lambda u, q: q * (1.35 - 1.2 * u), (0,), teto=2)
        L.append(f.pingos(f.juntar(f.fumo(*S, lado, lado, opaco=.7), f.fogo(*F, lado, lado)), B, lado // 2, lado // 2, FOGO))
    return L


def muralha(fase="fica", n=12, fps=14, w=144, h=128):
    volta = 12 / fps; cor = f.Corrente(12, 30, 92, volta, 90); r0 = random.Random(2); bocas = [(-50 + 100 * (i + r0.uniform(-.3, .3)) / 12, r0.uniform(-7, 9), r0.uniform(.62, 1.25)) for i in range(13)]; ox, oy = w // 2, 106
    def nascer(t0, t1):
        if fase == "apaga" and t0 > 0:
            return []
        r = sorte(t0, volta, 9); o = []
        for i, (x, y, alto) in enumerate(bocas):
            alto *= 1 + .28 * math.sin(TAU * (t0 / volta) + i * 1.9)
            if r.random() < .62:
                o.append(P(x + r.uniform(-4, 4), y, 0, r.uniform(-10, 10), 0, r.uniform(66, 120) * alto, r.uniform(7, 10.5), 2.5, r.uniform(.42, .74) * alto ** .5, r.uniform(.55, .95)))
        if r.random() < .5:
            o.append(P(r.uniform(-50, 50), r.uniform(-5, 8), r.uniform(6, 30), r.uniform(-14, 14), 0, r.uniform(60, 130), 1, 1, r.uniform(.4, .8), 1, 5))
        if r.random() < .5:
            o.append(P(r.uniform(-40, 40), 0, r.uniform(46, 66), 6, 0, r.uniform(20, 40), r.uniform(5, 8), r.uniform(1, 5), r.uniform(.35, .6), 0, 3))
        return o
    B = f.simular(n, fps, nascer, cor, 0, 95, .8, antes=0 if fase == "nasce" else volta * 2); L = []; ruido = f.m.base.ruido(5, 6); tons = [c(x) for x in ("#0e0909", "#1a0f0c", "#2c150e", "#5c1c0a")]
    for i, b in enumerate(B):
        im = vazio(w, h); px = im.load()
        for y in range(oy - 14, oy + 15):                               # chão queimado, com brasa na beira
            for x in range(8, w - 8):
                d = math.hypot((x - ox) / 60, (y - oy - 1) / 12.5) + (ruido(x, y) - .5) * .5
                if d < .92:
                    px[x, y] = tons[0 if d < .5 else 1 if d < .72 else 3 if (x * 3 + y * 5 + i // 2) % 9 < 2 else 2]
        S, F = f.campo(b, w, h, ox, oy, .004, filtro=(3,)), f.campo(b, w, h, ox, oy, .012, lambda u, q: q * (1.3 - 1.12 * u), (0,), teto=1.9)
        L.append(f.pingos(f.juntar(im, f.fumo(*S, w, h, opaco=.55), f.fogo(*F, w, h, forca=.8)), b, ox, oy, FOGO))
    return L


ROCHA = [c(x) for x in ("#120a0a", "#22120f", "#3a1f18", "#563024", "#7c4a34")]


def rocha(im, cx, cy, raio, giro, sem=3):
    """Pedra lascada, com veias acesas."""
    r = random.Random(sem); lados = [r.uniform(.78, 1.12) for _ in range(11)]; veias = [(r.uniform(0, TAU), r.uniform(-.5, .5)) for _ in range(3)]; px = im.load()
    for y in range(int(cy - raio * 1.2), int(cy + raio * 1.2) + 1):
        for x in range(int(cx - raio * 1.2), int(cx + raio * 1.2) + 1):
            if not (0 <= x < im.width and 0 <= y < im.height):
                continue
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy) / raio; a = (math.atan2(dy, dx) + giro) % TAU; q = a / TAU * 11; i = int(q); lim = lados[i % 11] * (1 - (q - i)) + lados[(i + 1) % 11] * (q - i)
            if d > lim:
                continue
            u, v = math.cos(a) * d, math.sin(a) * d; veia = min(abs(math.sin(k) * u + math.cos(k) * v + o + .10 * math.sin(u * 9 + k * 5)) for k, o in veias); luz = (-dx * .5 - dy * .7) / raio + .22 * math.sin(i * 2.7)
            px[x, y] = FOGO[7 if veia < .026 else 5] if veia < .062 else ROCHA[max(0, min(4, int(2.1 + luz * 2.4)))]


def meteoro(tam=1.0, n=21, fps=20, w=216, h=232, cai=.4, chao=164, sem=6):
    ox = w // 2; r = random.Random(sem); x1, z1 = 84 * tam, (chao - 12) / 1.0; bate = round(cai * fps); cor = f.Corrente(sem, 24, 70); raio = 14 * tam
    onde = lambda t: (x1 * (1 - t / cai), z1 * (1 - t / cai) + raio * .6)
    def nascer(t0, t1):
        if t0 >= cai:
            return []
        x, z = onde(t0); o = []
        for _ in range(int(7 * tam) + 2):
            a = r.uniform(0, TAU); d = raio * r.uniform(.3, 1.1); o.append(P(x + math.cos(a) * d, 0, z + math.sin(a) * d, x1 / cai * .22, 0, z1 / cai * .22, r.uniform(6, 10) * tam, 1.5, r.uniform(.14, .34), r.uniform(.6, 1)))
        o.append(P(x, 0, z, r.uniform(-60, 90), 0, r.uniform(-20, 150), 1, 1, r.uniform(.2, .45), 1, 5)); return o
    B = f.simular(n, fps, nascer, cor, 0, 20, 1.5); boom = f.explosao_fogo(n - bate, fps, max(w, 176), 1.02 * tam, sem, h - (h - chao)); L = []; pedras = [(r.uniform(0, TAU), r.uniform(.5, 1.4), r.uniform(60, 190), r.choice((1, 2, 2, 3))) for _ in range(int(22 * tam))]
    for i, b in enumerate(B):
        im = vazio(w, h); t = i / fps
        if i < bate:
            s = t / cai; px = im.load()
            for y in range(-18, 19):                                    # a sombra avisa onde vai cair
                for x in range(-56, 57):
                    if math.hypot(x / (6 + 22 * s * tam), y / (3 + 6 * s * tam)) < 1 and 0 <= ox + x < w:
                        px[ox + x, chao + y] = (10, 6, 10, 130)
        F = f.campo(b, w, h, ox, chao, .009, lambda u, q: q * (1.3 - 1.1 * u), (0,), teto=2); im = f.juntar(im, f.fogo(*F, w, h, forca=1.0))
        if i < bate:
            x, z = onde(t); rocha(im, ox + x, chao - z, raio, t * 7, sem)
        else:
            q = boom[i - bate]; im = f.juntar(im, q.crop(((q.width - w) // 2, 0, (q.width - w) // 2 + w, min(q.height, h)))) if q.height >= h else f.juntar(im, colar(q, w, h, (w - q.width) // 2, 0)); T = t - cai; px = im.load()
            for a, e, v, l in pedras:
                X, Y, Z = math.cos(a) * math.cos(e) * v * T, math.sin(a) * math.cos(e) * v * T, max(0, math.sin(e) * v * T * 1.25 - 230 * T * T); k = 1 if T < .5 or (i + l) % 2 else 0
                if math.hypot(X, Y - Z) < 26 * tam:                     # as que ainda estão dentro do clarão não aparecem
                    continue
                for u in range(l * k):
                    for g in range(l):
                        a_, b_ = int(ox + X + u), int(chao + Y * ACHATA - Z + g)
                        if 0 <= a_ < w and 0 <= b_ < h:
                            px[a_, b_] = ROCHA[3 if g == 0 else 1] if T > .12 else FOGO[5]
        L.append(f.pingos(im, b, ox, chao, FOGO))
    return L


def colar(q, w, h, x, y):
    o = vazio(w, h); o.paste(q, (x, y)); return o


def fenix(ang, n=8, fps=16, lado=128):
    """O corpo é brasa quase branca. As asas batem e largam fogo, e a cauda são três fitas que ondulam."""
    volta = n / fps; v = girado(ang); cor = f.Corrente(21, 22, 40, volta, 30); meio = lado // 2
    def asa(t, lado_):
        """Pontos da asa, do ombro à ponta, e as penas que saem deles."""
        b = math.sin(TAU * t / volta + (.35 if lado_ else 0)); o = []
        for i in range(25):
            s = i / 24; alto = (30 if lado_ else 36) * s ** .85; x = 5 - 6 * s - 20 * s * s + (6 if lado_ else 0); z = alto * (b * .95 + .25) - 7 * math.sin(s * math.pi) * (b < 0); o.append((x, z, s))
        return o
    def nascer(t0, t1):
        r = sorte(t0, volta, 33); o = []
        for lado_ in (0, 1):
            for x, z, s in asa(t0, lado_):
                if r.random() < .13:
                    a, b_ = v(x + r.uniform(-3, 1), z); vx, vz = v(-r.uniform(70, 150), r.uniform(-12, 12)); o.append(P(a, 0, b_, vx, 0, vz, r.uniform(4, 6.4) * (1.1 - .35 * s), 1, r.uniform(.12, .26), .62 if lado_ else .85))
        if r.random() < .6:
            a, b_ = v(r.uniform(-30, 0), r.uniform(-14, 18)); vx, vz = v(-r.uniform(90, 190), r.uniform(-30, 30)); o.append(P(a, 0, b_, vx, 0, vz, 1, 1, r.uniform(.15, .32), 1, 5))
        return o
    L = []
    for i, B in enumerate(f.simular(n, fps, nascer, cor, antes=volta)):
        t = i / fps; corpo = []; tras = []
        for lado_, onde in ((1, tras), (0, corpo)):
            pts = asa(t, lado_)
            for j, (x, z, s) in enumerate(pts):                         # braço da asa e as penas, compridas para trás
                a, b_ = v(x, z); onde.append((a, 0, b_, 0, 0, 0, 4.6 - 2 * s, 0, .30 if lado_ else .46, 0)); pena = 8 + 13 * math.sin(math.pi * min(1, s * 1.12)) + (0, 3, 6, 2)[j % 4]
                for q in range(6):
                    a, b_ = v(x - pena * (q + 1) / 6, z - (2 + 6 * s) * (q + 1) / 6 * (1 if z > 0 else -1)); vx, vz = v(-120, -20); onde.append((a, 0, b_, vx, 0, vz, 3.9 - .42 * q, 0, ((.24 if lado_ else .36) - .035 * q) * (1.25 if j % 4 == 2 else .9), 0))
        for s, x, z, raio in ((0, 28, 2, 1.6), (0, 26.4, 2.3, 1.9), (0, 24.6, 2.7, 2.4), (0, 22.4, 3.1, 3.2), (0, 20, 3.2, 3.7), (0, 17, 2.6, 4.2), (0, 14, 1.8, 4.3), (0, 11, 1, 4.4), (0, 4, 0, 6), (0, -3, -.5, 6.2), (0, -10, 0, 4.8), (0, -16, .5, 3.4), (0, 16, 8, 1.8), (0, 13, 10, 1.4)):
            corpo.append((*v(x, z)[:1], 0, v(x, z)[1], 0, 0, 0, raio, 0, 1.25, 0))
        for k in (-1, 0, 1):
            for j in range(44):
                s = j / 43; a, b_ = v(-16 - 40 * s, k * 9 * s + 7 * s * math.sin(TAU * (t / volta - s * .9) + k * 1.3)); vx, vz = v(-90, 0); corpo.append((a, 0, b_, vx, 0, vz, 3.2 - 1.8 * s + (1.4 if j > 40 else 0), 0, .5 - .22 * s, 0))
        F = lambda b: f.fogo(*f.campo(b, lado, lado, meio, meio, .009, lambda u, q: q * (1.2 - u), (0,)), lado, lado, forca=1.3)
        im = f.juntar(F(tras), F(B), F(corpo)); x, z = v(20, 4.6); im.putpixel((int(meio + x), int(meio - z)), FOGO[0]); L.append(f.pingos(im, B, meio, meio, FOGO))
    return L


# ------------------------------------------------------------------ água
def lua(ang, n=8, fps=16, lado=96):
    """Uma lâmina curva: fio de espuma na frente, corpo fundo, e a água que ela puxa atrás."""
    volta = n / fps; v = girado(ang); meio = lado // 2
    def nascer(t0, t1):
        r = sorte(t0, volta, 5); o = []
        for _ in range(3):
            a = r.uniform(-1.05, 1.05); x, z = v(26 * math.cos(a) - 8, 33 * math.sin(a)); vx, vz = v(-r.uniform(60, 130), -math.sin(a) * 26); o.append(P(x, 0, z, vx, 0, vz, r.uniform(3.5, 6.5) * math.cos(a) + 1, .8, r.uniform(.16, .32), .35))
        if r.random() < .7:
            a = r.uniform(-1.2, 1.2); x, z = v(26 * math.cos(a) - 8, 34 * math.sin(a)); vx, vz = v(-r.uniform(90, 200), r.uniform(-40, 40)); o.append(P(x, 0, z, vx, 0, vz, r.choice((1, 2)), 1, r.uniform(.12, .3), 1, 5))
        return o
    L = []
    for i, B in enumerate(f.simular(n, fps, nascer, f.Corrente(3, 24, 22, volta, 20), 0, 0, .8, antes=volta)):
        t = i / n; corpo = []; fio = []
        for j in range(121):
            a = -1.32 + 2.64 * j / 120; g = math.cos(a * 1.16) ** .8 if abs(a) < 1.35 else 0; q = 1 + .018 * math.sin(a * 6 - t * TAU) + .012 * math.sin(a * 13 + t * TAU * 2)
            for k in range(3):
                x, z = v((28 - k * 5.4 * g) * math.cos(a) * q - 6, (35 - k * 4) * math.sin(a) * q); corpo.append((x, 0, z, 0, 0, 0, 4.4 * g + 1.2 - k * .6, 0, .62 - .22 * k, 0))
            x, z = v(31.5 * math.cos(a) * q - 6, 37.5 * math.sin(a) * q); fio.append((x, 0, z, 0, 0, 0, 1.2 + 1.4 * g, 0, 1.25, 0))
        im = f.juntar(f.agua(*f.campo(B, lado, lado, meio, meio, .011, filtro=(0,)), lado, lado, opaco=.55, tom=-.02, fase=t * TAU), f.agua(*f.campo(corpo, lado, lado, meio, meio), lado, lado, opaco=.86, fase=-t * TAU, veio=.09), f.agua(*f.campo(fio, lado, lado, meio, meio), lado, lado, tom=.34, espuma=.6)); L.append(f.pingos(im, B, meio, meio, AGUA[4:]))
    return L


def bolha(n=10, lado=88):
    """Vidro d'água: beira grossa, fundo quase invisível, reflexo da luz em cima e do chão embaixo."""
    r = random.Random(4); graos = [(r.uniform(-.55, .55), r.random(), r.choice((1, 1.6, 2.2))) for _ in range(9)]; L = []
    for i in range(n):
        t = i / n; im = vazio(lado, lado); px = im.load(); R = lambda a: 33 * (1 + .045 * math.sin(2 * a + TAU * t) + .028 * math.sin(3 * a - TAU * t + 1))
        for y in range(lado):
            for x in range(lado):
                dx, dy = x + .5 - lado / 2, y + .5 - lado / 2; a = math.atan2(dy, dx); d = math.hypot(dx, dy) / R(a)
                if d >= 1:
                    continue
                luz = -(dx * .5 + dy * .85) / 33; onda = math.sin(9 * d * d - TAU * t + 2.6 * a) + .6 * math.sin(6 * d + 3 * a + TAU * t * 2)   # corrente presa lá dentro
                if d > .925:
                    k, o = 6 + (luz > .35) * 2 + (luz > .7) - (luz < -.35) * 2, 255
                elif d > .84:
                    k, o = 3 + (luz > .3) * 2 - (luz < -.5), 225
                else:
                    k, o = 2 + (onda > .55) + (onda > 1.15) + (luz < -.45), 120 + int(60 * d) + (45 if onda > 1.15 else 0)
                if .60 < d < .80 and -2.62 < a < -1.86:
                    k, o = 9, 255
                elif .70 < d < .80 and .7 < a < 1.45:
                    k, o = 6, 210
                px[x, y] = AGUA[max(0, min(9, k))][:3] + (o,)
        for x, q, s in graos:                                           # bolhinhas que sobem
            z = ((q + t) % 1) * 2 - 1; X = x + .06 * math.sin(TAU * (t + q) * 2)
            if math.hypot(X, z) < .74:
                a, b = lado / 2 + X * 33, lado / 2 - z * 33
                for u, w in ((0, 0), (1, 0), (0, 1)) if s < 1.5 else ((0, -1), (1, -1), (-1, 0), (2, 0), (0, 1), (1, 1)):
                    px[int(a + u), int(b + w)] = AGUA[8 if w <= 0 else 6]
        L.append(im)
    return L


def estouro(n=14, fps=18, w=128, h=176):
    """A casca se rasga, vira lâminas e cai."""
    r = random.Random(8); ox, oy = w // 2, h // 2
    def nascer(t0, t1):
        o = []
        if t0 <= 0 < t1:
            for i in range(300):                                       # a casca vira fios que se esticam para fora
                k = i % 23; a = k / 23 * TAU + .16 * math.sin(k * 5.1) + r.uniform(-.05, .05); q = (.62 + .5 * abs(math.sin(k * 2.3 + 1))) * r.uniform(.25, 1); v = 172 * q; o.append(P(math.cos(a) * 26, 0, math.sin(a) * 26, math.cos(a) * v, 0, math.sin(a) * v + 34, r.uniform(4, 6.2) * (1.15 - .4 * q), 1.2, r.uniform(.3, .66), .4 + .5 * q))
            for _ in range(50):
                a, v = r.uniform(0, TAU), r.uniform(60, 220); o.append(P(math.cos(a) * 24, 0, math.sin(a) * 24, math.cos(a) * v, 0, math.sin(a) * v + 30, r.choice((1, 2)), 1, r.uniform(.4, .8), 1, 5))
            for _ in range(20):
                a, v = r.uniform(0, TAU), r.uniform(20, 90); o.append(P(math.cos(a) * 9, 0, math.sin(a) * 9, math.cos(a) * v, 0, math.sin(a) * v, r.uniform(7, 10), 2, r.uniform(.3, .5), .7))
        return o
    L = []
    for i, B in enumerate(f.simular(n, fps, nascer, f.Corrente(2, 30, 26), 250, 0, 1.4)):
        im = f.agua(*f.campo(B, w, h, ox, oy, .010, filtro=(0,)), w, h, fase=i); t = i / fps; f.ondas(im, ox, oy, [], AGUA); L.append(f.pingos(im, B, ox, oy, AGUA[4:]))
    return [q for q in L if q.getbbox()]


def redemoinho(cresce=lambda i: 1.0, n=12, w=192, h=144):
    """Cinco braços que descem para o ralo. Em uma volta giram um braço só, e o laço fecha."""
    L = []; ox, oy = w // 2, h - 68; r = random.Random(6); gotas = [(r.random(), r.uniform(0, TAU), r.uniform(.7, 1.3)) for _ in range(34)]
    for i in range(n):
        t = i / 12; q = cresce(i); fundo, braco, fio = [], [], []
        for j in range(150):                                            # a bacia: funda no meio
            a = j * 2.39996; s = math.sqrt((j + .5) / 150); fundo.append((math.cos(a) * 80 * s * q, math.sin(a) * 80 * s * q, -12 * (1 - s) ** 2, 0, 0, 0, 11 * q + 1, 0, .1 + .28 * s, 0))
        for k in range(5):
            for j in range(110):
                s = j / 109; R = (13 + 74 * s) * q; a = k * TAU / 5 - 2.9 * s ** .8 + t * TAU / 5 * 1.0; z = (-11 * (1 - s) ** 1.6 + 7 * math.sin(math.pi * s) + 2.4 * math.sin(s * 9 - t * TAU)) * q; x, y = math.cos(a) * R, math.sin(a) * R
                braco.append((x, y, z, 0, 0, 0, (2.6 + 4.4 * math.sin(math.pi * min(1, s * 1.05))) * q, 0, .42 + .3 * s, 0)); g = a - .17 - .10 * s; fio.append((math.cos(g) * R * 1.02, math.sin(g) * R * 1.02, z + 3 * q, 0, 0, 0, (1.0 + 1.5 * math.sin(math.pi * s)) * q, 0, 1.3, 0))
        C = lambda b: f.campo(b, w, h, ox, oy); im = vazio(w, h)
        f.ondas(im, ox, oy, [(88 * q, .72 + .1 * math.sin(TAU * t)), (93 * q, .45)], AGUA[4:], 3); im = f.juntar(im, f.agua(*C(fundo), w, h, tom=-.16, espuma=.5, opaco=.82, fase=-t * TAU), f.agua(*C(braco), w, h, opaco=.8, fase=t * TAU), f.agua(*C(fio), w, h, tom=.34, espuma=.5)); px = im.load()
        for y in range(-7, 8):                                          # o ralo
            for x in range(-13, 14):
                d = math.hypot(x / 12, y / 6.4) + .12 * math.sin(math.atan2(y, x) * 3 - t * TAU)
                if d < q:
                    px[ox + x, oy + y + 9] = AGUA[0 if d < .72 * q else 1]
        for s, a, g in gotas:                                           # respingos puxados para dentro
            u = (s - t) % 1; R = (18 + 82 * u) * q; b = a + (1 - u) * 3.4 * g; x, y = int(ox + math.cos(b) * R), int(oy + math.sin(b) * R * ACHATA - 9 * math.sin(math.pi * u) * g)
            if 0 <= x < w - 1 and 0 <= y < h:
                px[x, y] = AGUA[9]; px[x + 1, y] = AGUA[7]
        L.append(im)
    return L


def pequeno(quem, n=8, fps=22, lado=96):
    """Clarão na mão e estouro do toque: a mesma física, em miniatura."""
    r = random.Random(3 if quem == "fogo" else 7); fogo_ = quem == "fogo"; cor = f.Corrente(4, 16, 60 if fogo_ else 12)
    def nascer(t0, t1):
        if not t0 <= 0 < t1:
            return []
        o = []
        for i in range(44):
            a, v = r.uniform(0, TAU), r.uniform(20, 150 if fogo_ else 110); o.append(P(math.cos(a) * 3, 0, math.sin(a) * 3, math.cos(a) * v, 0, math.sin(a) * v + (20 if fogo_ else 34), r.uniform(4, 7), 1.4, r.uniform(.16, .36), r.uniform(.5, 1)))
        for i in range(24):
            a, v = r.uniform(0, TAU), r.uniform(90, 230); o.append(P(0, 0, 0, math.cos(a) * v, 0, math.sin(a) * v + 20, r.choice((1, 1, 2)), 1, r.uniform(.16, .36), 1, 5))
        return o
    L = []
    for B in f.simular(n, fps, nascer, cor, 0 if fogo_ else 260, 110 if fogo_ else 0, 4 if fogo_ else 1.5, antes=.02):
        C = f.campo(B, lado, lado, lado // 2, lado // 2, .012, (lambda u, q: q * (1.3 - 1.1 * u)) if fogo_ else (lambda u, q: q), (0,)); L.append(f.pingos(f.fogo(*C, lado, lado) if fogo_ else f.agua(*C, lado, lado), B, lado // 2, lado // 2, FOGO if fogo_ else AGUA[4:]))
    return [q for q in L if q.getbbox()]


def rastro(quem, n=8, fps=18, lado=32):
    r = random.Random(5); fogo_ = quem == "fogo"; o = [P(r.uniform(-3, 3), 0, r.uniform(-3, 3), r.uniform(-14, 14), 0, r.uniform(-6, 26) if fogo_ else r.uniform(-10, 22), r.uniform(3, 5), .8, r.uniform(.2, .42), r.uniform(.5, .9)) for _ in range(9)] + [P(r.uniform(-4, 4), 0, 0, r.uniform(-30, 30), 0, r.uniform(-10, 46), 1, 1, r.uniform(.2, .42), 1, 5) for _ in range(4)]
    B = f.simular(n, fps, lambda a, b: o if a <= 0 < b else [], f.Corrente(2, 14, 30 if fogo_ else 8), 0 if fogo_ else 120, 60 if fogo_ else 0, 1); L = []
    for b in B:
        C = f.campo(b, lado, lado, 16, 14, .012, (lambda u, q: q * (1.2 - u)) if fogo_ else (lambda u, q: q), (0,)); L.append(f.pingos(f.fogo(*C, lado, lado) if fogo_ else f.agua(*C, lado, lado), b, 16, 14, FOGO if fogo_ else AGUA[4:]))
    return [q for q in L if q.getbbox()]


# ------------------------------------------------------------------ o eclipse
DISCO = [c(x) for x in ("#0b0416", "#22083f", "#4a1178", "#8a1f9c", "#cf3f8e", "#ff6f5e", "#ffa24d", "#ffd37a", "#fff2cf", "#ffffff")]


def eclipse(n=35, fps=18, w=288, h=272, cai=1.22):
    """Um sol negro: o disco gira mais claro do lado que vem, a luz do fundo dobra por cima, e tudo some em um ponto antes de explodir."""
    ox, oy = w // 2, h // 2; r = random.Random(12); quebra = round(cai * fps); L = []; puxa = [(r.uniform(0, TAU), r.random(), r.uniform(.7, 1.3)) for _ in range(70)]
    boom = f.explosao_fogo(n - quebra, fps, w, 1.62, 17, oy + 30); troca = {a[:3]: b for a, b in zip(FOGO, VAZIO)}; fumo_ = {a[:3]: b for a, b in zip(f.FUMO, [c(x) for x in ("#0b0516", "#150a26", "#22103a", "#331a52", "#4a2870")])}
    for i in range(n):
        im = vazio(w, h); t = i / fps
        if i < quebra:
            s = t / cai; q = min(1, s / .3) ** .6 * (1 if s < .84 else max(.03, 1 - ((s - .84) / .16) ** 1.5)); giro = t * 5.2 + 7 * s ** 3; R = 27 * q; tras, frente = [], []
            for j in range(260):                                        # poeira que preenche o disco
                a = j * 2.39996 - giro * .8; e = math.sqrt((j + .5) / 260); raio = (32 + 74 * e) * q; x, y = math.cos(a) * raio, math.sin(a) * raio * .62; (tras if y < 0 else frente).append((x, y, 0, 0, 0, 0, 9 * q + .5, 0, (.17 - .10 * e) * (.62 + .5 * -math.cos(a)), 0))
            for k in range(3):                                          # três braços de matéria em espiral
                for j in range(230):
                    e = j / 229; raio = (34 + 78 * e) * q; a = k * TAU / 3 + e * 4.4 - giro * (1.5 - .5 * e); x, y = math.cos(a) * raio, math.sin(a) * raio * .62; claro = .62 + .5 * -math.cos(a); (tras if y < 0 else frente).append((x, y, 0, 0, 0, 0, (7.6 - 3.4 * e) * q + .5, 0, (.52 - .36 * e) * claro, 0))
            F = lambda b, g=1.0: f.fogo(*f.campo(b, w, h, ox, oy), w, h, DISCO, forca=g); im = F(tras, 1.25); px = im.load()
            for y in range(-60, 61):                                    # o buraco, o anel de luz e a luz que dobra por cima
                for x in range(-60, 61):
                    d = math.hypot(x, y); a = math.atan2(y, x)
                    if d < R:
                        px[ox + x, oy + y] = c("#04010a")
                    elif d < R + 2.2:
                        px[ox + x, oy + y] = DISCO[9 if d < R + 1.3 else 7]
                    elif d < R * 1.42 + 3 * math.sin(a * 4 + giro) and q > .25 and y < 4:
                        k = int(8 - (d - R) / (R * .42) * 5 + math.sin(a * 9 - giro * 2)); px[ox + x, oy + y] = DISCO[max(2, min(8, k))]
            im = f.juntar(im, F(frente, 1.25)); px = im.load()
            for a, e, g in puxa:                                        # tudo em volta é puxado em riscos
                u = (e + t * 1.35 * g) % 1; raio = 134 * (1 - u) ** .8 * min(1, .35 + s * 1.4) + R; b_ = a - 2.6 * u - giro * .25
                for j in range(int(3 + 9 * u * s) if u < .93 and raio > R + 6 else 0):
                    g2, r2 = b_ + j * .021, raio + j * 1.1; x, y = int(ox + math.cos(g2) * r2), int(oy + math.sin(g2) * r2 * ACHATA)
                    if 0 <= x < w and 0 <= y < h:
                        px[x, y] = VAZIO[8 if j < 2 else 6 if j < 5 else 4]
        else:
            q = boom[i - quebra]; T = t - cai; base = vazio(w, h); f.ondas(base, ox, oy + 30, [(20 + 150 * (1 - math.exp(-T * 4)), 1.1 - T * 1.2), (150 * (1 - math.exp(-max(0, T - .1) * 3)), 1 - T * 1.1)], VAZIO[2:], 4); o = vazio(w, h); a_, b_ = q.load(), o.load()
            for y in range(min(h, q.height)):
                for x in range(w):
                    p = a_[x, y]
                    if p[3]:
                        k = troca.get(p[:3]) or fumo_.get(p[:3]) or p; b_[x, y] = k[:3] + (p[3],)
            pilar = vazio(w, h); px = pilar.load(); larg = 23 * math.exp(-T * 4.6) * min(1, T / .06 + .3)                              # a coluna que fura o teto
            for y in range(0, oy + 34):
                for x in range(-40, 41):
                    base_ = 1 + .9 * max(0, (y - oy + 6) / 40) ** 2 + .16 * math.sin(y * .07 - T * 26) + .10 * math.sin(y * .23 + T * 40); v = abs(x + .5) / max(.1, larg * base_)
                    if v < 1 and larg > 1.3:
                        px[ox + x, y] = VAZIO[9 if v < .35 else 7 if v < .6 else 5 if v < .82 else 3]
            im = f.juntar(base, o, pilar); px = im.load()
            for a, e, g in puxa:                                        # estilhaços do sol negro
                v = 60 + 210 * e; X, Y = math.cos(a) * v * T, math.sin(a) * v * T * ACHATA - 60 * g * T + 130 * T * T; k = 3 if e > .6 else 2
                if T < .35 + .4 * e:
                    for u in range(k):
                        for z in range(k - (u % 2)):
                            x, y = int(ox + X + u), int(oy + 10 + Y + z)
                            if 0 <= x < w and 0 <= y < h:
                                px[x, y] = VAZIO[8 if z == 0 else 4]
        L.append(im)
    return L


# ------------------------------------------------------------------ conferência
TODOS = {
    "sopro": lambda: sopro(0), "muralha": muralha, "muralha_nasce": lambda: muralha("nasce", 5), "muralha_apaga": lambda: muralha("apaga", 6), "meteoro": meteoro, "gigante": lambda: meteoro(1.75, 25, 20, 320, 330, .55, 236, 9), "ave": lambda: fenix(0), "ave45": lambda: fenix(45),
    "lua": lambda: lua(0), "bolha": bolha, "estouro": estouro, "redemoinho": redemoinho, "clarao_fogo": lambda: pequeno("fogo"), "clarao_agua": lambda: pequeno("agua"), "rastro_fogo": lambda: rastro("fogo"), "rastro_agua": lambda: rastro("agua"), "eclipse": eclipse,
}

if __name__ == "__main__":
    import time
    for n in sys.argv[2:] or TODOS:
        a = time.time(); L = TODOS[n](); f.folha([L], f"{sys.argv[1]}/{n}.png", 2 if L[0].width < 200 else 1, 8); print(n, len(L), L[0].size, f"{time.time() - a:.1f}s")
