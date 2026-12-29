"""Água do jogo: lagos e rios, em oito quadros que se repetem sem emenda.

A forma vem de uma função (positiva dentro da água). O resto é igual para todos: barranco
de terra na margem de cima, sombra embaixo dele, faixas de profundidade de borda dura,
espuma que avança e recua na margem e reflexos que andam com a correnteza.
"""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

b, c = m.base, m.base.c
QUADROS = 8
FUNDO, MEIO, RASO, CLARO, ESPUMA = [c(x) for x in ("#2b6482", "#3a7f9b", "#54a0ac", "#8accca", "#e2f4ea")]
SOMBRA = c("#214a68")
TERRA = [c(x) for x in ("#c2a273", "#a07f58", "#7d5f48", "#58403a", "#33262e")]
GRAMA = [c(x) for x in ("#8cbb73", "#69a062", "#4f8a5a", "#2f6b52")]
AREIA = c("#c9b183")


def distancias(dentro, w, h):
    """Distância de cada pixel de água até a margem, e só para cima e para baixo."""
    D = [[0 if not dentro[y][x] else 999 for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if D[y][x]:
                a = min([D[y - 1][x] + 1 if y else 999, D[y][x - 1] + 1 if x else 999, D[y - 1][x - 1] + 1.4 if y and x else 999, D[y - 1][x + 1] + 1.4 if y and x < w - 1 else 999]); D[y][x] = min(D[y][x], a)
    for y in range(h - 1, -1, -1):
        for x in range(w - 1, -1, -1):
            if D[y][x]:
                a = min([D[y + 1][x] + 1 if y < h - 1 else 999, D[y][x + 1] + 1 if x < w - 1 else 999, D[y + 1][x + 1] + 1.4 if y < h - 1 and x < w - 1 else 999, D[y + 1][x - 1] + 1.4 if y < h - 1 and x else 999]); D[y][x] = min(D[y][x], a)
    cima = [[0] * w for _ in range(h)]; baixo = [[0] * w for _ in range(h)]
    for x in range(w):
        for y in range(h):
            cima[y][x] = (cima[y - 1][x] + 1 if y else 1) if dentro[y][x] else 0
        for y in range(h - 1, -1, -1):
            baixo[y][x] = (baixo[y + 1][x] + 1 if y < h - 1 else 1) if dentro[y][x] else 0
    return D, cima, baixo


def desenhar(w, h, forma, corrente=None, sem=1, pedras=(), barranco=7, fluxo=None, vau=None, passo_quadro=1):
    """fluxo(sorte, lado, t) devolve ponto e direção de um reflexo que segue o leito. vau(x, y) diz onde a água é rasa e dá pé.

    forma(x, y) > 0 é água. corrente(x, y) devolve a posição ao longo e através do rio; sem ela, é lago."""
    n, n2 = b.ruido(sem, 9), b.ruido(sem + 7, 3); r = random.Random(sem)
    dentro = [[forma(x, y) > 0 for x in range(w)] for y in range(h)]; D, cima, baixo = distancias(dentro, w, h)
    # reflexos: traços curtos, cada um com lugar e fase próprios; o período fecha em oito quadros
    tracos = []
    passo = 64 if corrente else 0
    for _ in range(sum(map(sum, dentro)) // 260 if fluxo else w * h // (150 if corrente else 210)):
        tracos.append((r.randrange(w), r.randrange(h), r.randrange(4, 13), r.randrange(QUADROS), r.random()))
    quadros = []
    for k in range(0, QUADROS, passo_quadro):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); px = im.load(); f = k / QUADROS * 2 * math.pi
        for y in range(h):
            for x in range(w):
                if not dentro[y][x]:
                    continue
                d, u, v = D[y][x], cima[y][x], baixo[y][x]; alto = barranco - (2 if n2(x * 1.3, 5) > .62 else 0)
                if vau and vau(x, y):                               # praia baixa, seixos no fundo e água pela canela
                    g = n2(x * .8, y * 1.1); px[x, y] = AREIA if d < 4 + 3 * n(x, y) else CLARO if d < 7 + 3 * n(x, y) + math.sin(f + x / 9) else AREIA if g > .82 else CLARO if g < .16 else RASO
                    continue
                if u <= alto:                                       # barranco: grama pendurada, terra e pé escuro
                    if u <= 2 + (x * 7 % 5 < 2):
                        px[x, y] = GRAMA[2 if u == 1 else 3]
                    else:
                        t = 0 if u == 3 else 1 if u < alto - 2 else 2
                        px[x, y] = TERRA[min(4, t + (1 if n2(x, y * 2) > .6 else 0) + (1 if u >= alto - 1 else 0))]
                    continue
                e = d + (n(x, y) - .5) * 9; onda = math.sin(f + x / 11 + y / 7)
                if u <= alto + 5 + (x // 3 * 5 % 3):
                    cor = SOMBRA
                elif d < 1.6:
                    cor = GRAMA[3] if v <= 1 and x * 5 % 7 < 3 else AREIA if v <= 2 else TERRA[2]
                elif d < 3.4 + .9 * onda:
                    cor = ESPUMA if d > 2.2 + .9 * onda else CLARO
                elif e < 9:
                    cor = RASO
                elif e < 19:
                    cor = MEIO
                else:
                    cor = FUNDO
                if d > 5 and d < 7.4 + .9 * onda and d > 6.2 + .9 * onda and (x + y * 3) % 23 < 15 and u > alto + 8:
                    cor = CLARO                                     # segunda linha de espuma, quebrada
                px[x, y] = cor
        for x, y, comp, fase, sorte in tracos:
            t = (k + fase) % QUADROS; vida = math.sin((t + .5) / QUADROS * math.pi); L = max(2, round(comp * vida))
            if fluxo:                                               # riacho que faz curva: o reflexo acompanha o leito
                x, y, ax, ay = fluxo(x / w, y / h, t / QUADROS)
                for i in range(L):
                    xx, yy = int(x + ax * i), int(y + ay * i)
                    if 0 <= xx < w and 0 <= yy < h and dentro[yy][xx] and D[yy][xx] > 4 and cima[yy][xx] > barranco + 6:
                        px[xx, yy] = ESPUMA if sorte > .9 else CLARO
                continue
            if corrente:
                x = (x + t * passo // QUADROS - passo // 2) % w; y = y + corrente(x) - corrente((x - t * passo // QUADROS + passo // 2) % w)
            else:
                x = x + round(1.5 * math.sin(f + sorte * 6))
            for i in range(L):
                xx, yy = int(x - L // 2 + i), int(round(y + (0 if 0 < i < L - 1 else 0)))
                if 0 <= xx < w and 0 <= yy < h and dentro[yy][xx] and D[yy][xx] > 8 and cima[yy][xx] > barranco + 9:
                    base = px[xx, yy]
                    px[xx, yy] = CLARO if sorte > .55 else RASO if base != RASO else CLARO
                    if yy + 1 < h and sorte > .8 and 1 < i < L - 2 and D[yy + 1][xx] > 8:
                        px[xx, yy + 1] = SOMBRA if base == FUNDO else FUNDO
            if sorte > .93 and t in (2, 3) and 1 < x < w - 2 and 1 < y < h - 2 and dentro[int(y)][int(x)] and D[int(y)][int(x)] > 9 and cima[int(y)][int(x)] > barranco + 9:
                for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if t == 2 else ((0, 0),):     # brilho
                    px[int(x) + i, int(y) + j] = ESPUMA
        for x0, y0, tam in pedras:
            pedra(im, x0, y0, tam, k, corrente is not None)
        quadros.append(im)
    return quadros


def pedra(im, x0, y0, tam, k, correnteza):
    """Pedra dentro da água, com espuma em volta que pulsa."""
    p = Image.open(f"{m.SAIDA}/pedra{tam}.png").convert("RGBA"); w, h = p.size; g = 1 if k % 4 < 2 else 0
    for i in range(-3 - g, w + 3 + g):
        for j in (h - 3, h - 2, h - 1, h):
            e = ((i - w / 2 + .5) / (w / 2 + 2.5 + g)) ** 2 + ((j - h + 3) / 3.2) ** 2
            if e < 1 and 0 <= x0 + i < im.width and 0 <= y0 + j < im.height:
                im.putpixel((x0 + i, y0 + j), ESPUMA if e > .52 else CLARO)
    if correnteza:                                                  # rastro, rio abaixo
        for t in range(4):
            i = w + 3 + (t * 6 + k * 3) % 26
            for q in range(5 - t // 2):
                if x0 + i + q < im.width:
                    im.putpixel((x0 + i + q, y0 + h - 4 + (t % 3) * 2 - 1), ESPUMA if t < 2 else CLARO)
    im.alpha_composite(p.crop((0, 0, w, h - 3)), (x0, y0))


def ninfeia(im, x, y, w, k, flor=False):
    """Vitória-régia que sobe e desce um pixel, com sombra na água."""
    y += 1 if (k + x) % 8 < 4 else 0; h = max(4, w // 2)
    for cor, dy, esc in ((SOMBRA, 2, 1), (c("#1f4a44"), 0, 1), (c("#4c8c58"), 0, .82)):
        for j in range(h):
            l = round(w / 2 * esc * math.sqrt(max(0, 1 - ((j - h / 2 + .5) / (h / 2 * esc + .01)) ** 2)))
            if l > 0:
                b.ret(im, x - l, y + j + dy, 2 * l, 1, cor)
    b.ret(im, x - w // 4, y + 1, w // 3, 1, c("#8cc46a")); b.ret(im, x, y + h // 2, w // 2, 1, SOMBRA); im.putpixel((x - 1, y + h // 2), c("#2f6b52"))
    if flor:
        for i, j, q in ((-3, -1, "#d88aa4"), (3, -1, "#c26a8c"), (-2, -3, "#f2b0c0"), (2, -3, "#e094ac"), (0, -4, "#ffdce0"), (-1, -1, "#ffc8d2"), (1, -1, "#f2a6b8"), (0, -2, "#fff0e8"), (0, 0, "#f0c050")):
            b.ret(im, x + i, y + j + 1, 1, 2, c(q))


def lago():
    """Lago do vilarejo, 176x112."""
    def fora(x, y):
        a = math.atan2((y - 57) / 50, (x - 88) / 84); r_ = math.hypot((x - 88) / 84, (y - 57) / 50)
        return .93 + .022 * math.sin(2 * a + 1.8) + .026 * math.sin(3 * a + .6) + .018 * math.sin(5 * a) - r_
    qs = desenhar(176, 112, fora, sem=5, pedras=((122, 40, 3), (28, 66, 2)))
    for k, im in enumerate(qs):
        for x, y, w, fl in ((52, 44, 14, True), (68, 53, 10, False), (47, 58, 9, False), (116, 78, 15, False), (133, 70, 11, True), (100, 88, 10, False)):
            ninfeia(im, x, y, w, k, fl)
        t = (k + 2) % QUADROS                                       # um peixe sobe: anel que abre
        if t < 6:
            for a in range(0, 360, 6):
                if (a // 6 + t) % 7 < 5:
                    x, y = 88 + (2 + t * 2.6) * math.cos(math.radians(a)), 62 + (1 + t * 1.3) * math.sin(math.radians(a)); im.putpixel((int(x), int(y)), ESPUMA if t < 3 else CLARO)
    return qs


def rio(largura, centro, meia, sem=3, pedras=()):
    """Rio que corre da esquerda para a direita. centro(x) e meia(x) em pixels. Devolve quadros e o topo da imagem."""
    y0 = int(min(centro(x) - meia(x) for x in range(largura))) - 8; y1 = int(max(centro(x) + meia(x) for x in range(largura))) + 8; n = b.ruido(sem + 40, 7)
    qs = desenhar(largura, y1 - y0, lambda x, y: meia(x) + (n(x, y) - .5) * 7 - abs(y + y0 - centro(x)), lambda x: centro(int(x)), sem, [(x, int(centro(x) + dy) - y0, t) for x, dy, t in pedras], 9)
    return qs, y0


def curva_suave(pontos, passo=3):
    """Catmull-Rom: a linha passa por todos os pontos, sem quina."""
    P = [pontos[0]] + list(pontos) + [pontos[-1]]; o = []
    for a, p, q, z in zip(P, P[1:], P[2:], P[3:]):
        for i in range(max(1, int(math.dist(p, q) / passo))):
            t = i / max(1, int(math.dist(p, q) / passo)); o.append(tuple(.5 * (2 * p[k] + (q[k] - a[k]) * t + (2 * a[k] - 5 * p[k] + 4 * q[k] - z[k]) * t * t + (3 * p[k] - a[k] - 3 * q[k] + z[k]) * t ** 3) for k in (0, 1)))
    return o + [tuple(pontos[-1])]


def riacho(linha, meia, sem=3, vaus=(), pedras=()):
    """Riacho que segue uma linha de pontos em pixels. meia(s): metade da largura a cada fração do caminho. vaus: (x, y, raio).

    Devolve os quadros e o canto de cima, à esquerda.
    """
    R = 66; x0, y0 = int(min(p[0] for p in linha)) - R, int(min(p[1] for p in linha)) - R; w, h = int(max(p[0] for p in linha)) + R - x0, int(max(p[1] for p in linha)) + R - y0; n = b.ruido(sem + 40, 6); d = {}
    for i, (a, z) in enumerate(linha):
        g = meia(i / len(linha))
        for y in range(int(z - y0) - R + 8, int(z - y0) + R - 8):
            for x in range(int(a - x0) - R + 8, int(a - x0) + R - 8):
                q = g - math.hypot(x + x0 - a, y + y0 - z)
                if q > d.get((x, y), -9):
                    d[x, y] = q
    def fluxo(sorte, lado, t):
        i = min(len(linha) - 2, int(sorte * (len(linha) - 24) + t * 20)); (a, z), (e, f) = linha[i], linha[i + 1]; L = math.dist((a, z), (e, f)) or 1; ax, ay = (e - a) / L, (f - z) / L; g = (lado * 2 - 1) * meia(i / len(linha)) * .8
        return a - x0 - ay * g, z - y0 + ax * g, ax, ay
    raso = (lambda x, y: any(abs(x + x0 - a) < q * (.74 + .62 * n(x * 1.4, y * 1.4)) + ((x + y) % 2) * 3 and abs(y + y0 - z) < 2 * q for a, z, q in vaus)) if vaus else None
    return desenhar(w, h, lambda x, y: d.get((x, y), -9) + (n(x, y) - .5) * 6, None, sem, [(int(x) - x0, int(y) - y0, t) for x, y, t in pedras], 7, fluxo, raso), x0, y0


def ponte(comp):
    """Ponte de tábuas para atravessar de cima para baixo. 84 de largura."""
    from vila import LINHA, MAD, madeira, tom, viga
    im = Image.new("RGBA", (84, comp), (0, 0, 0, 0)); r = random.Random(3)
    b.ret(im, 8, 4, 68, comp - 8, LINHA)
    for y in range(5, comp - 6, 8):
        d = r.randrange(-1, 2); q = tom(madeira(66, 7, 100 + y), r.choice((1.0, 1.08, 1.16)), .8); b.ret(im, 8 + d, y - 1, 68, 9, LINHA); im.paste(q, (9 + d, y))
        for x in (14, 68):
            b.ponto(im, x + d, y + 3, MAD[0])
    for x in (3, 74):                                               # corrimãos
        b.ret(im, x - 1, 0, 8, comp, LINHA); im.paste(viga(comp - 2), (x, 1))
        for y in range(2, comp - 14, 34):
            b.ret(im, x - 2, y - 2, 10, 14, LINHA); b.ret(im, x - 1, y - 1, 8, 5, MAD[5]); b.ret(im, x - 1, y + 4, 8, 7, MAD[3]); b.ret(im, x - 1, y + 4, 2, 7, MAD[4])
    return im


if __name__ == "__main__":
    ce = lambda x: 90 + 26 * math.sin(x / 120) + 9 * math.sin(x / 47 + 1); me = lambda x: 46 + 6 * math.sin(x / 80)
    qs, y0 = rio(420, ce, me, pedras=((120, -8, 1), (250, 14, 2), (330, -14, 1))); l = lago()
    s = Image.new("RGBA", (620, 380), (140, 187, 115, 255))
    for i, k in enumerate((0, 3)):
        s.alpha_composite(qs[k], (4, 4 + i * 190)); s.alpha_composite(l[k], (434, 8 + i * 130))
    s.alpha_composite(ponte(130), (180, 30)); s.alpha_composite(Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((0, 0, 80, 80)), (182, 50))
    s.resize((1860, 1140), 0).convert("RGB").save(sys.argv[1]); qs[0].crop((0, 0, 200, 150)).save(sys.argv[1] + ".q.png")
