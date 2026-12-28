"""Feitiços de água e o eclipse, pintados com o motor de fluidos.py. O fogo fica em brasas.py.

Laços: a emissão depende só da fase dentro da volta, então o último quadro emenda no primeiro.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import fluidos as f  # noqa: E402
from fluidos import P, TAU, ACHATA, AGUA, VAZIO  # noqa: E402

c = f.c


def vazio(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def girado(ang):
    """Vetor do plano da tela, com x para a frente e z para cima, virado `ang` graus para baixo."""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a); return lambda x, z: (x * ca + z * sa, z * ca - x * sa)


def sorte(t, volta, sem):
    """Sorteio que se repete a cada volta."""
    return random.Random(int((t % volta) * 3000 + .5) * 131 + sem)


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


def clarao(n=8, fps=22, lado=96):
    """Clarão na mão e estouro do toque: a mesma física da explosão, em miniatura."""
    r = random.Random(7)
    def nascer(t0, t1):
        if not t0 <= 0 < t1:
            return []
        o = []
        for i in range(44):
            a, v = r.uniform(0, TAU), r.uniform(20, 110); o.append(P(math.cos(a) * 3, 0, math.sin(a) * 3, math.cos(a) * v, 0, math.sin(a) * v + 34, r.uniform(4, 7), 1.4, r.uniform(.16, .36), r.uniform(.5, 1)))
        for i in range(24):
            a, v = r.uniform(0, TAU), r.uniform(90, 230); o.append(P(0, 0, 0, math.cos(a) * v, 0, math.sin(a) * v + 20, r.choice((1, 1, 2)), 1, r.uniform(.16, .36), 1, 5))
        return o
    m_ = lado // 2; L = [f.pingos(f.agua(*f.campo(B, lado, lado, m_, m_, .012, filtro=(0,)), lado, lado), B, m_, m_, AGUA[4:]) for B in f.simular(n, fps, nascer, f.Corrente(4, 16, 12), 260, 0, 1.5, antes=.02)]
    return [q for q in L if q.getbbox()]


def rastro(n=8, fps=18, lado=32):
    r = random.Random(5); o = [P(r.uniform(-3, 3), 0, r.uniform(-3, 3), r.uniform(-14, 14), 0, r.uniform(-10, 22), r.uniform(3, 5), .8, r.uniform(.2, .42), r.uniform(.5, .9)) for _ in range(9)] + [P(r.uniform(-4, 4), 0, 0, r.uniform(-30, 30), 0, r.uniform(-10, 46), 1, 1, r.uniform(.2, .42), 1, 5) for _ in range(4)]
    L = [f.pingos(f.agua(*f.campo(b, lado, lado, 16, 14, .012, filtro=(0,)), lado, lado), b, 16, 14, AGUA[4:]) for b in f.simular(n, fps, lambda a, b: o if a <= 0 < b else [], f.Corrente(2, 14, 8), 120, 0, 1)]
    return [q for q in L if q.getbbox()]


# ------------------------------------------------------------------ o eclipse
DISCO = [c(x) for x in ("#0b0416", "#22083f", "#4a1178", "#8a1f9c", "#cf3f8e", "#ff6f5e", "#ffa24d", "#ffd37a", "#fff2cf", "#ffffff")]


def eclipse(n=35, fps=18, w=288, h=272, cai=1.22):
    """Um sol negro: o disco gira mais claro do lado que vem, a luz do fundo dobra por cima, e tudo some em um ponto antes de explodir."""
    ox, oy = w // 2, h // 2; r = random.Random(12); quebra = round(cai * fps); L = []; puxa = [(r.uniform(0, TAU), r.random(), r.uniform(.7, 1.3)) for _ in range(70)]
    import brasas
    boom = brasas.explosao(n - quebra, w, 1.5, 17, oy + 26, [c(x) for x in ("#080310", "#130726", "#220c42", "#35145f")], VAZIO[3:9])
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
            q = boom[i - quebra]; T = t - cai; base = vazio(w, h); f.ondas(base, ox, oy + 30, [(20 + 150 * (1 - math.exp(-T * 4)), 1.1 - T * 1.2), (150 * (1 - math.exp(-max(0, T - .1) * 3)), 1 - T * 1.1)], VAZIO[2:], 4); o = vazio(w, h); o.paste(q, (0, 0))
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
TODOS = {"lua": lambda: lua(0), "bolha": bolha, "estouro": estouro, "redemoinho": redemoinho, "clarao": clarao, "rastro": rastro, "eclipse": eclipse}

if __name__ == "__main__":
    import time
    for n in sys.argv[2:] or TODOS:
        a = time.time(); L = TODOS[n](); f.folha([L], f"{sys.argv[1]}/{n}.png", 2 if L[0].width < 200 else 1, 8); print(n, len(L), L[0].size, f"{time.time() - a:.1f}s")
