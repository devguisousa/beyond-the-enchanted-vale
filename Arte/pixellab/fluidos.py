"""Fogo e água simulados: partículas com peso, corrente e calor, fundidas em um corpo só e pintadas em poucos tons.

O mundo tem chão (x, y) e altura z. Na tela, a profundidade do chão achata para 0,62, como no resto do jogo.
Nos laços, tudo o que muda com o tempo se repete em um número inteiro de voltas: o último quadro emenda no primeiro.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

c, TAU, ACHATA = m.base.c, 2 * math.pi, .62
FOGO = [c(x) for x in ("#2a0a06", "#5c1408", "#94260a", "#c9420c", "#ee6a12", "#fd9722", "#ffc245", "#ffe07c", "#fff3c2", "#fffdf0")]
FUMO = [c(x) for x in ("#120c0c", "#1e1514", "#2e211e", "#43312b", "#5a4338")]
AGUA = [c(x) for x in ("#06182c", "#0a2c4c", "#0e4872", "#146a99", "#1f90bd", "#3db6d6", "#74d6e8", "#aeeef2", "#dffaf8", "#ffffff")]
VAZIO = [c(x) for x in ("#07030f", "#130726", "#260d49", "#431778", "#6b24b0", "#9a3fe0", "#c86cf5", "#eaa4ff", "#fbdcff", "#ffffff")]


class P:
    """Uma gota ou uma língua: r0 e r1 são o raio ao nascer e ao morrer."""
    __slots__ = ("x", "y", "z", "vx", "vy", "vz", "r0", "r1", "vida", "idade", "calor", "tipo", "ax", "az")

    def __init__(s, x, y, z, vx=0., vy=0., vz=0., r0=6., r1=2., vida=1., calor=1., tipo=0, idade=0.):
        s.x, s.y, s.z, s.vx, s.vy, s.vz, s.r0, s.r1, s.vida, s.calor, s.tipo, s.idade = x, y, z, vx, vy, vz, r0, r1, vida, calor, tipo, idade; s.ax = s.az = 0.

    @property
    def u(s):
        return s.idade / s.vida


class Corrente:
    """Turbulência sem fonte nem ralo: o ar só gira. `volta`: segundos até se repetir, para os laços."""
    def __init__(s, sem, escala=34., forca=60., volta=0., sobe=70.):
        r = random.Random(sem); s.o = []
        for i in range(7):
            k = TAU / (escala * r.uniform(.55, 1.7)); a = r.uniform(0, TAU); kx, kz = k * math.cos(a), k * math.sin(a); w = -kz * sobe
            if volta:
                w = round(w * volta / TAU) * TAU / volta
            s.o.append((kx, kz, w, r.uniform(0, TAU), forca / k / 2.4))

    def em(s, x, z, t):
        vx = vz = 0.
        for kx, kz, w, f, a in s.o:
            q = math.cos(kx * x + kz * z + w * t + f) * a; vx += q * kz; vz -= q * kx
        return vx, vz


def simular(quadros, fps, nascer, corrente=None, gravidade=0., empuxo=0., atrito=0., antes=0., passos=3, bate=None):
    """`nascer(t0, t1)` devolve as partículas novas do intervalo. Guarda uma cópia do bando a cada quadro."""
    dt = 1 / fps / passos; vivos, saida, t = [], [], -antes
    n = round(antes * fps) * passos + quadros * passos
    for i in range(n):
        if t >= -1e-9 and (i - round(antes * fps) * passos) % passos == 0:
            saida.append([(p.x, p.y, p.z, p.vx + p.ax, p.vy, p.vz + p.az, p.r0 + (p.r1 - p.r0) * p.u, p.u, p.calor, p.tipo) for p in vivos])
        vivos += nascer(t, t + dt)
        for p in vivos:
            p.idade += dt; p.vz += (empuxo * p.calor * (1 - p.u) - (gravidade if p.tipo != 9 else 0)) * dt
            if corrente:
                a, b_ = corrente.em(p.x, p.z - p.y * .3, t); g = min(1., p.idade * 7); p.ax, p.az = a * g, b_ * g; p.x += p.ax * dt; p.z += p.az * dt
            q = math.exp(-atrito * dt); p.vx *= q; p.vy *= q; p.vz *= q; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt
            if bate and p.z < 0:
                bate(p)
        vivos = [p for p in vivos if p.idade < p.vida]; t += dt
    return saida


def campo(bando, w, h, ox, oy, estica=.010, peso=lambda u, q: q, filtro=None, onde=None, teto=1.5):
    """Soma as partículas em dois mapas: matéria e calor. Quem corre se estica na direção em que vai."""
    D, H = [0.] * (w * h), [0.] * (w * h)
    for x, y, z, vx, vy, vz, r, u, q, tipo in bando:
        if r < .6 or filtro is not None and tipo not in filtro or onde and not onde(x, y, z):
            continue
        sx, sy, ax, ay = ox + x, oy + y * ACHATA - z, vx, vy * ACHATA - vz; v = math.hypot(ax, ay); e = 1 + min(teto, v * estica); ax, ay = (ax / v, ay / v) if v > 1 else (1., 0.); ra, rb = r * e, r / e ** .5; al = ra if ra > rb else rb; g = peso(u, q)
        for py in range(max(0, int(sy - al)), min(h, int(sy + al) + 2)):
            dy = py + .5 - sy; base = py * w
            for px in range(max(0, int(sx - al)), min(w, int(sx + al) + 2)):
                dx = px + .5 - sx; a, b_ = (dx * ax + dy * ay) / ra, (-dx * ay + dy * ax) / rb; d = 1 - a * a - b_ * b_
                if d > 0:
                    d *= d; D[base + px] += d; H[base + px] += d * g
    return D, H


def agua(D, H, w, h, tons=AGUA, corte=.34, fase=0., opaco=.8, espuma=1.0, tom=0., veio=.06):
    """Corpo de água: claro onde a luz pega de cima, espuma na borda alta, fundo escuro e transparente no meio."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); px = im.load(); n = len(tons) - 1
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            i = y * w + x; d = D[i]
            if d < corte:
                continue
            gx, gy = D[i + 1] - D[i - 1], D[i + w] - D[i - w]; g = math.hypot(gx, gy) + 1e-6; nx, ny = -gx / g, -gy / g; borda = 1 - min(1., (d - corte) / .5); luz = (-.45 * nx - .85 * ny)
            v = tom + .34 + .06 * min(2.2, d) - .05 * max(0., d - 2.4) + .34 * luz * min(1., g * 2.4) * (.35 + .65 * borda)
            v += veio * math.sin(d * 6 + x * .13 - y * .19 + fase)                            # veios da corrente
            if borda > .52 and luz > .1:
                v += .36 * espuma * borda
            elif borda > .7 and luz < -.25:
                v -= .16
            if d > .8 and luz > .72 and g > .16:
                v += .2
            v += .30 * (H[i] / d - .5); k = max(0, min(n, int(v * n + .5))); a = 255 if borda > .4 or k >= 6 else int(255 * (opaco + (1 - opaco) * min(1., max(0., d - 1) / 1.6)))
            px[x, y] = tons[k][:3] + (a,)
    return im


def fogo(D, H, w, h, tons=FOGO, corte=.20, forca=1.0):
    """O tom é o calor somado: branco onde as línguas se juntam, brasa escura na ponta."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); px = im.load(); n = len(tons) - 1
    for y in range(h):
        for x in range(w):
            v = H[y * w + x] * forca
            if v >= corte:
                px[x, y] = tons[max(0, min(n, int((1 - math.exp(-(v - corte) * .62)) * (n + .99))))]
    return im


def fumo(D, H, w, h, tons=FUMO, corte=.42, opaco=.86):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); px = im.load(); n = len(tons) - 1
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            i = y * w + x; d = D[i]
            if d >= corte:
                luz = (D[i + w] - D[i - w]) * .9 + (D[i + 1] - D[i - 1]) * .4; px[x, y] = tons[max(0, min(n, int((.34 + luz * .9 + .08 * d) * n + .5)))][:3] + (int(255 * opaco),)
    return im


def pingos(im, bando, ox, oy, tons, tipos=(5,), rastro=.022):
    """Fagulhas e respingos: um risco curto de pixels, na direção em que vão."""
    px = im.load()
    for x, y, z, vx, vy, vz, r, u, q, tipo in bando:
        if tipo not in tipos:
            continue
        ax, ay = vx * rastro, (vy * ACHATA - vz) * rastro; n = max(1, int(math.hypot(ax, ay))); k = tons[max(0, min(len(tons) - 1, int((1 - u * .75) * q * (len(tons) - 1))))]
        for j in range(n):
            a, b_ = int(ox + x - ax * j / n), int(oy + y * ACHATA - z - ay * j / n)
            if 0 <= a < im.width and 0 <= b_ < im.height:
                px[a, b_] = k if j < n * .6 else tons[max(0, int(len(tons) * (.45 if u > .3 else .75)))]
                if r > 1.6 and j == 0 and a + 1 < im.width:
                    px[a + 1, b_] = k
    return im


def ondas(im, cx, cy, aneis, tons, sem=1):
    """Anéis no chão, quebrados e de espessura desigual. Cada um: raio, força de 0 a 1."""
    px = im.load(); r = random.Random(sem); f = [r.uniform(0, TAU) for _ in range(6)]
    for raio, forca in aneis:
        if raio < 2 or forca <= 0:
            continue
        for i in range(int(raio * 9)):
            a = i / (raio * 9) * TAU; vivo = .5 + .28 * math.sin(a * 3 + f[0] + raio * .05) + .22 * math.sin(a * 7 + f[1] - raio * .09) + .12 * math.sin(a * 13 + f[2])
            if vivo < 1 - forca:
                continue
            q = raio * (1 + .035 * math.sin(a * 5 + f[3]) + .02 * math.sin(a * 9 + f[4])); esp = 1 + (vivo > 1.25 - forca) + (vivo > 1.55 - forca)
            for e in range(esp):
                x, y = int(cx + math.cos(a) * (q - e)), int(cy + math.sin(a) * (q - e) * ACHATA)
                if 0 <= x < im.width and 0 <= y < im.height:
                    px[x, y] = tons[max(0, min(len(tons) - 1, int((len(tons) - 1) * (.35 + .6 * forca * min(1, vivo)) - e)))]
    return im


def juntar(*camadas):
    im = camadas[0].copy()
    for q in camadas[1:]:
        im.alpha_composite(q)
    return im


# ------------------------------------------------------------------ explosões
def explosao_fogo(quadros=20, fps=20, lado=176, tam=1.0, sem=3, chao=112):
    r = random.Random(sem); cor = Corrente(sem, 27 * tam, 118 * tam)
    def nascer(t0, t1):
        o = []
        if t0 <= 0 < t1:
            for i in range(int(84 * tam)):                             # a bola: sai para todo lado, mais para cima
                a = r.uniform(0, TAU); e = math.asin(r.uniform(-.12, 1)); v = r.uniform(50, 215) * tam; o.append(P(math.cos(a) * 4, math.sin(a) * 4, 8 + r.uniform(-4, 6), math.cos(a) * math.cos(e) * v, math.sin(a) * math.cos(e) * v, math.sin(e) * v, r.uniform(8, 13) * tam, 3.5, r.uniform(.3, .86), r.uniform(.5, 1.0)))
            for i in range(46):
                a, e, v = r.uniform(0, TAU), r.uniform(-.1, 1.4), r.uniform(120, 330) * tam; o.append(P(0, 0, 8, math.cos(a) * math.cos(e) * v, math.sin(a) * math.cos(e) * v, math.sin(e) * v, r.choice((1, 1, 2)), 1, r.uniform(.3, .8), 1, 5))
        if 0 <= t0 < .34:                                              # línguas que continuam subindo do meio
            for _ in range(3):
                a, d = r.uniform(0, TAU), 34 * tam * r.random() ** .7; o.append(P(math.cos(a) * d, math.sin(a) * d, 2, 0, 0, r.uniform(40, 120) * tam, r.uniform(6, 10) * tam, 1.5, r.uniform(.3, .6), .8))
        if .10 <= t0 < .5:                        # a fumaça vem depois, e fica
            for _ in range(3):
                a, d = r.uniform(0, TAU), 40 * tam * r.random() ** .6; o.append(P(math.cos(a) * d, math.sin(a) * d, r.uniform(6, 52) * tam, 0, 0, r.uniform(16, 46), r.uniform(5, 9) * tam, r.uniform(1, 12) * tam, r.uniform(.3, .6), 0, 3))
        return o
    L = []
    for i, B in enumerate(simular(quadros, fps, nascer, cor, 0, 150 * tam, 4.6)):
        t = i / fps; ox, oy = lado // 2, chao; S = campo(B, lado, lado, ox, oy, .004, filtro=(3,)); F = campo(B, lado, lado, ox, oy, .013, lambda u, q: q * (1.3 - 1.05 * u), (0,), teto=2.2)
        im = Image.new("RGBA", (lado, lado), (0, 0, 0, 0)); ondas(im, ox, oy + 2, [((14 + 150 * (1 - math.exp(-t * 3.4)) * .62) * tam, 1.0 - t * 2.1)], FOGO, sem)
        im = juntar(im, fumo(*S, lado, lado), fogo(*F, lado, lado, forca=1.05)); L.append(pingos(im, B, ox, oy, FOGO))
    return L


def explosao_agua(quadros=20, fps=20, lado=176, tam=1.0, sem=5, chao=116):
    r = random.Random(sem); dedos = [(r.uniform(0, TAU), r.uniform(.75, 1.25)) for _ in range(9)]; cor = Corrente(sem, 40, 16)
    def cai(p):
        p.idade = p.vida if p.tipo == 5 or p.u > .2 else p.idade; p.z = 0
    def nascer(t0, t1):
        o = []
        if t0 <= 0 < t1:
            for i in range(54):
                a, e, v = r.uniform(0, TAU), r.uniform(.5, 1.35), r.uniform(120, 285) * tam ** .5; o.append(P(math.cos(a) * 14, math.sin(a) * 14, 4, math.cos(a) * math.cos(e) * v, math.sin(a) * math.cos(e) * v, math.sin(e) * v, r.choice((1, 2, 2)), 1, 1.2, 1, 5))
        if 0 <= t0 < .17:                                              # a coroa: uma lâmina que sobe sem parar, com dedos desiguais
            q = 1 - t0 / .17 * .78
            for i in range(58):
                a = i / 58 * TAU + r.uniform(-.06, .06); d = min(abs((a - k + math.pi) % TAU - math.pi) / .30 for k, _ in dedos); alto = 1 + .66 * math.exp(-d * d) * q + r.uniform(-.04, .04); v = 66 * tam * (.85 + .25 * alto) * (.35 + .65 * q); R = (13 + 60 * t0) * tam
                o.append(P(math.cos(a) * R, math.sin(a) * R, 0, math.cos(a) * v, math.sin(a) * v, 156 * alto * q * tam ** .5, 7.6 * tam, 3, r.uniform(.72, .95), .22 + .62 * q * min(1, alto - .35)))
        if .30 <= t0 < .42:                                            # o jato do meio, que volta depois da coroa
            for _ in range(2):
                o.append(P(r.uniform(-3, 3), r.uniform(-3, 3), 0, r.uniform(-9, 9), 0, r.uniform(110, 190) * tam ** .5, r.uniform(6, 8.5) * tam, 2.5, .7, .8))
        return o
    L = []
    for i, B in enumerate(simular(quadros, fps, nascer, cor, 430, 0, .5, bate=cai)):
        t = i / fps; ox, oy = lado // 2, chao; im = Image.new("RGBA", (lado, lado), (0, 0, 0, 0)); ondas(im, ox, oy, [((10 + 92 * (1 - math.exp(-t * 2.6))) * tam, 1.05 - t * 1.15), ((92 * (1 - math.exp(-max(0, t - .22) * 2.6))) * tam, 1.0 - t * 1.05), ((60 * (1 - math.exp(-max(0, t - .5) * 3))) * tam, 1.1 - t)], AGUA[3:], sem)
        tras, frente = (agua(*campo(B, lado, lado, ox, oy, .005, filtro=(0,), onde=q), lado, lado, fase=t * 9, tom=k, opaco=o) for q, k, o in ((lambda x, y, z: y < 0, -.12, .92), (lambda x, y, z: y >= 0, .04, .62))); im = juntar(im, tras, frente); L.append(pingos(im, B, ox, oy, AGUA[4:]))
    return L


def folha(nomes, arq, zoom=2, por=8):
    """Confere: alguns quadros de cada sequência, lado a lado."""
    W = max(L[0].width for L in nomes); H = [L[0].height for L in nomes]; s = Image.new("RGB", (W * por * zoom, sum(H) * zoom), (52, 46, 58)); y = 0
    for L, h in zip(nomes, H):
        for k in range(por):
            q = L[min(len(L) - 1, k * len(L) // por)]; q = q.resize((q.width * zoom, q.height * zoom), 0); s.paste(q, (k * W * zoom, y), q)
        y += h * zoom
    s.save(arq)


if __name__ == "__main__":
    folha([explosao_fogo(), explosao_agua()], sys.argv[1], 2, 8)
