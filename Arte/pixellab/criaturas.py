"""Criaturas sombrias do vale: enraizado, lobisomem, mulher fantasma e troll.

Cada uma é montada por membros com pose, para o movimento sair do corpo e não de deformar a imagem.
Folha de 24 quadros, seis por linha: parado, andar, ataque (dois de aviso) e apanhar com queda.
"""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import objetos_vila as ov  # noqa: E402

b, c = m.base, m.base.c
LINHA = c("#0b0c16")
tau = 2 * math.pi


def T(*x):
    return [c(k) for k in x]


def tela(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def curva(pts, passo=1.0):
    """Curva suave que passa por todos os pontos (x, y, raio)."""
    p = [pts[0]] + list(pts) + [pts[-1]]; o = []
    for i in range(1, len(p) - 2):
        a, q, r, s = p[i - 1:i + 3]; n = max(2, int(math.hypot(r[0] - q[0], r[1] - q[1]) / passo))
        for k in range(n):
            t = k / n; o.append(tuple(.5 * (2 * q[j] + (r[j] - a[j]) * t + (2 * a[j] - 5 * q[j] + 4 * r[j] - s[j]) * t * t + (3 * q[j] - a[j] - 3 * r[j] + s[j]) * t ** 3) for j in range(3)))
    return o + [tuple(pts[-1])]


def membro(t, pts, tons, sem=1, rugoso=.28, sombra=0.0, contorno=LINHA):
    """Massa de músculo ou carne ao longo de uma curva, com luz do alto à esquerda."""
    cs = curva(pts); n, n2 = b.ruido(sem, 4), b.ruido(sem + 50, 2.2); q = tela(*t.size)
    x0, x1 = int(min(x - r for x, _, r in cs)) - 2, int(max(x + r for x, _, r in cs)) + 3; y0, y1 = int(min(y - r for _, y, r in cs)) - 2, int(max(y + r for _, y, r in cs)) + 3
    for y in range(max(0, y0), min(t.height, y1)):
        for x in range(max(0, x0), min(t.width, x1)):
            d, cx, cy, r = min(((math.hypot(x - px, y - py) - pr, px, py, pr) for px, py, pr in cs), key=lambda k: k[0])
            if d + (n(x, y) - .5) * r * rugoso * 1.6 > 0:
                continue
            u, v = (x - cx) / max(1, r), (y - cy) / max(1, r); k = 1.75 + u * .95 + v * 1.0 + (n(x * 1.3, y * 1.3) - .5) * 1.1 + (n2(x, y) - .5) * .6 + sombra; q.putpixel((x, y), tons[max(0, min(len(tons) - 1, int(k)))])
    t.alpha_composite(b.contornar(q, contorno) if contorno else q)


def pelos(t, pts, tons, sem, comp=5, dens=1.0, queda=.7):
    """Tufos na beirada da curva, caindo com o peso."""
    r_ = random.Random(sem); cs = curva(pts, 2.2)
    for i, (x, y, r) in enumerate(cs[1:-1], 1):
        ax, ay, _ = cs[i - 1]; dx, dy = x - ax, y - ay; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        for s in (-1, 1):
            if r_.random() > dens:
                continue
            px, py = x + nx * s * r * .8, y + ny * s * r * .8; vx, vy = nx * s * .7 - dx / L * .3, ny * s * .7 + queda * .6; k = tons[r_.choice((0, 1, 1, 2)) if s * (nx + ny) < 0 else r_.choice((1, 2, 2, 3))]; n = r_.randrange(max(2, comp - 2), comp + 2)
            for j in range(n):
                b.ponto(t, px + vx * j, py + vy * j + j * j * .03, k); b.ponto(t, px + vx * j + 1, py + vy * j, LINHA) if j == n - 1 else None


def garras(t, x, y, ang, tons, comp=6, abre=.45, n=3):
    for i in range(n):
        a = ang + (i - (n - 1) / 2) * abre
        for k in range(comp):
            px, py = x + math.cos(a) * k, y + math.sin(a) * k + k * k * .05; b.ponto(t, px, py, tons[0 if k > comp - 3 else 1]); b.ponto(t, px, py + 1, LINHA)


def mascara(t, linhas, x, y, cor):
    for j, l in enumerate(linhas):
        for i, k in enumerate(l):
            if k not in ". ":
                b.ponto(t, x + i, y + j, cor[k])


def brilho(t, x, y, k, raio=2):
    """Luz fraca em volta de um olho aceso."""
    for j in range(-raio, raio + 1):
        for i in range(-raio, raio + 1):
            if 0 < i * i + j * j <= raio * raio + 1 and 0 <= x + i < t.width and 0 <= y + j < t.height:
                p = t.getpixel((int(x + i), int(y + j)))
                if p[3]:
                    t.putpixel((int(x + i), int(y + j)), tuple(int(a * .62 + e * .38) for a, e in zip(p[:3], k[:3])) + (255,))


def clarao(im):
    """O instante da pancada: o corpo todo clareia, só o contorno continua escuro."""
    o = im.copy(); px = o.load()
    for y in range(o.height):
        for x in range(o.width):
            r, g, z, a = px[x, y]
            if a > 100 and r + g + z > 110:
                px[x, y] = tuple(int(v + (w - v) * .72) for v, w in zip((r, g, z), (255, 240, 214))) + (a,)
    return o


def desfazer(im, f, sem=3, afunda=0):
    """Desmancha a criatura: some aos pedaços enquanto afunda."""
    n = b.ruido(sem, 3.2); o = tela(*im.size)
    for y in range(im.height):
        for x in range(im.width):
            p = im.getpixel((x, y))
            if p[3] and n(x, y) > f and y + afunda < im.height:
                o.putpixel((x, y + afunda), p)
    return o


# ------------------------------------------------------------------ lobisomem (96x96, pés em y=89)
LOBO = T("#8d8a92", "#5b5966", "#3a3846", "#252331", "#15131e")
OSSO = T("#e8dfc4", "#b9ab8c", "#7c6f5e")
CAB_LOBO = {
    "k": LINHA, "0": LOBO[0], "1": LOBO[1], "2": LOBO[2], "3": LOBO[3], "y": c("#ffd24a"), "Y": c("#fff3b0"), "w": OSSO[0], "W": OSSO[1], "r": c("#6e1f2a"), "R": c("#a33a3c"), "n": c("#15131c")}
LOBO_ABERTO = ("...k.........k...............", "..k0k.......k1k..............", "..k01k.....k012k.............", "..k012k...k0122k.............", "...k0122kkk01223k............", "..k0011111111222k............", ".k001111111111222kkk.........", ".k00111kkkk1112222110kkk.....", "k001112kkYyk12211111000kkk...", "k0011222kkk1222221111100nnk..", "k001122222222223332211110nnk.", ".k0112222kkwkkwkkwkkwk3221kk.", ".k01122kkrrwrrrrrrrrrwkkkk...", "k001122kRRRRrrrrrrrrrk.......", "k0011223kRRRRRrrrrrrk........", ".k0112233kwRRwRRrrwk.........", "..k11223333kwkkwkkwkk........", "...k1223332222222233k........", "....k22333333333333k.........", ".....kk3333kkkkkkkk..........", ".......kkkk..................")
LOBO_FECHADO = ("...k.........k...............", "..k0k.......k1k..............", "..k01k.....k012k.............", "..k012k...k0122k.............", "...k0122kkk01223k............", "..k0011111111222k............", ".k001111111111222kkk.........", ".k00111kkkk1112222110kkk.....", "k001112kkYyk12211111000kkk...", "k0011222kkk1222221111100nnk..", "k001122222222223332211110nnk.", ".k0112222kkwkkkwkkkwkkwkkkk..", ".k01122333w333w3333w333k.....", "k001122333333333333333k......", "k00112233kkkkkkkkkkkkk.......", ".k0112233k...................", "..k11223k....................", "...kkkkk.....................")


def lobo(fase=0.0, corre=0.0, baixa=0, garra=0.0, boca=False, inclina=0.0, dor=0):
    """corre: amplitude do passo; garra: -1 armado, 1 golpe à frente."""
    t = tela(96, 96); s = math.sin(fase); k = math.cos(fase); bx, by = 38 + inclina * .3 - dor * 2, 58 + baixa + abs(s) * corre * 2; px, py = 53 + inclina - dor * 3, 39 + baixa * 1.3 + abs(k) * corre * 1.4 + dor * 2
    cauda = [(bx - 3, by, 4), (bx - 13, by + 5 + s * 2, 4.4), (bx - 22, by - 1 + s * 3, 3.6), (bx - 28, by - 9 + s * 4, 1.4)]; membro(t, cauda, LOBO, 3, sombra=.7); pelos(t, cauda, LOBO, 4, 4, .8)

    def perna(f, x, sem, som):
        p = math.sin(f) * corre; y = max(0, math.cos(f)) * corre * 6; membro(t, [(x, by + 2, 8), (x + 9 + p * 8, by + 13 - y * .5, 6), (x + 1 + p * 13, by + 22 - y, 3.4), (x + 3 + p * 14, 86 - y, 3)], LOBO, sem, sombra=som); pelos(t, [(x, by + 2, 8), (x + 9 + p * 8, by + 13 - y * .5, 6)], LOBO, sem, 5, .6); membro(t, [(x + 2 + p * 14, 87 - y, 3), (x + 9 + p * 14, 88 - y, 2.4)], LOBO, sem + 1, sombra=som); garras(t, x + 11 + p * 14, 87 - y, .3, OSSO, 3, .5)
    alcance = max(0, garra); arma = max(0, -garra)

    def braco(f, x, y, sem, som, forca):
        p = math.sin(f) * corre * (1 - alcance); cx, cy = x + 5 + p * 5 + forca * 10 - arma * 6, y + 15 - forca * 9 - arma * 10; mx, my = x + 13 + p * 9 + forca * 17 - arma * 4, y + 27 - forca * 20 - arma * 30; membro(t, [(x, y, 7), (cx, cy, 5), (mx, my, 4)], LOBO, sem, sombra=som); pelos(t, [(x, y, 7), (cx, cy, 5)], LOBO, sem, 4, .55); garras(t, mx + 2, my + 1, .7 - forca * .8 - arma * 1.8, OSSO, 7, .42, 4)
    perna(fase + math.pi, bx + 3, 11, .9); braco(fase, px + 4, py + 2, 21, .9, alcance * .6)
    tronco = [(bx, by, 9.5), (bx + 5, by - 9, 9), (px - 3, py + 1, 13), (px + 5, py - 5, 9)]; membro(t, tronco, LOBO, 7); pelos(t, tronco, LOBO, 8, 7, 1); pelos(t, [(bx - 4, by - 6, 3), (px - 8, py - 6, 5)], LOBO, 13, 7, 1, -.2)
    for i in range(4):                                                  # costelas marcadas
        for j in range(5):
            b.ponto(t, px + 1 + i * 1.2 + j, py + 7 + i * 3 + j * .5 - i, LOBO[3 if j < 4 else 1])
    perna(fase, bx - 2, 14, 0)
    juba = [(px - 6, py - 7, 7), (px + 4, py - 10, 7.5), (px + 11, py - 8, 5)]; membro(t, juba, LOBO, 9); pelos(t, juba, LOBO, 10, 7, 1, .9)
    q = tela(96, 96); mascara(q, LOBO_ABERTO if boca else LOBO_FECHADO, int(px + 2 + dor * 1), int(py - 23 + dor * 3), CAB_LOBO); t.alpha_composite(q); brilho(t, int(px + 11 + dor), int(py - 15 + dor * 3), CAB_LOBO["y"], 1); pelos(t, [(px - 3, py - 12, 6), (px + 3, py - 5, 6), (px + 7, py - 1, 4)], LOBO, 12, 6, 1, 1.0); braco(fase + math.pi, px - 4, py + 3, 24, 0, alcance)
    return t


def rastro_garra(t, cx, cy, r, a0, a1):
    """Três riscos de ar no golpe."""
    for d in (0, 5, 10):
        for i in range(60):
            u = i / 59; a = a0 + (a1 - a0) * u
            for w in range(int(1 + 1.8 * math.sin(u * math.pi))):
                b.ponto(t, cx + math.cos(a) * (r - d + w), cy + math.sin(a) * (r - d + w) * .9, c("#fffdf0") if u > .4 else c("#bccfca"))
    return t


def folha_lobo():
    L = [lobo(i / 6 * tau, .05, .8 * math.sin(i / 6 * tau) + 1) for i in range(6)] + [lobo(i / 6 * tau, 1, 5, inclina=5, boca=i % 3 == 0) for i in range(6)]
    L += [lobo(0, .1, 5, -.6, inclina=-3), lobo(0, .1, 8, -1, True, -5), rastro_garra(lobo(1, .8, 3, .7, True, 7), 58, 48, 34, -1.3, .1), rastro_garra(lobo(1, .8, 5, 1, True, 9), 58, 50, 35, -.5, 1.0), lobo(1, .5, 6, .4, True, 5), lobo(0, .1, 3, 0, False, 1)]
    ferido = lobo(0, .2, 6, -.2, True, -6, 1); q = lobo(0, .1, 14, .1, True, 3, 1); return L + [ferido, q, desfazer(q, .22, 3, 4), desfazer(q, .42, 3, 8), desfazer(q, .58, 3, 11), desfazer(q, .74, 3, 14)]


# ------------------------------------------------------------------ enraizado (96x104, pés em y=98)
CASCA = T("#8a7f6c", "#665b50", "#4a4140", "#322c34", "#1f1c28")
MUSGO = T("#7f9a58", "#56744a", "#34503f")
BRASA = T("#fff2b8", "#ffb244", "#c05a24")
FOLHA = T("#7fb0a4", "#4c7f80", "#2f5562")


def raiz(fase=0.0, anda=0.0, dorme=False, braco=0.0, inclina=0.0, dor=0):
    """Parado e com o olho fechado, é só uma árvore seca. braco: -1 ergue, 1 desce à frente."""
    t = tela(96, 104); s = math.sin(fase); W = 96; r = random.Random(5); bx = 46 + inclina - dor * 3; topo = 34 + (2 if dor else 0) + abs(s) * anda * 1.6; q = tela(W, 104)
    for i, (x, comp, g) in enumerate(((-20, 15, 5), (19, 14, 5), (-9, 9, 6.5), (10, 9, 6.5))):       # raízes que servem de pernas
        p = math.sin(fase + i * 1.7) * anda; ov.pau(q, bx * .5 + 23 + x * .35, 78, 46 + x + p * 4, 97 - max(0, math.cos(fase + i * 1.7)) * anda * 5, g + 2, CASCA, 60 + i, 2 if x < 0 else -2, .45)
        for k in (-1, 1):
            ov.pau(q, 46 + x + p * 4, 95 - max(0, math.cos(fase + i * 1.7)) * anda * 5, 46 + x + p * 4 + k * 6 + (3 if x > 0 else -3), 99, 3, CASCA, 70 + i + k, 0, .6)
    t.alpha_composite(b.contornar(q, LINHA))

    def galho(lado, sem):
        g = tela(W, 104); a = braco if not dorme else -.25 * lado; ox, oy = bx + lado * 11, topo + 16; cx, cy = bx + lado * (25 - 4 * abs(a)) + max(0, a) * 6, topo + 22 - 22 * max(0, -a) + 2 * s * (1 - abs(a)) - (14 if dorme else 0); mx, my = cx + lado * (4 + 5 * max(0, a)) + max(0, a) * 7, cy + 26 - 44 * max(0, -a) + 6 * max(0, a) - (30 if dorme else 0)
        ov.pau(g, ox, oy, cx, cy, 8, CASCA, sem, lado * 2, .2); ov.pau(g, cx, cy, mx, my, 6, CASCA, sem + 1, -lado * 2, .3)
        for k in range(4):                                              # dedos compridos
            an = math.atan2(my - cy, mx - cx) + (k - 1.5) * .42; L_ = 11 - abs(k - 1.5) * 2; ov.pau(g, mx, my, mx + math.cos(an) * L_, my + math.sin(an) * L_, 2.6, CASCA if dorme else OSSO + CASCA[2:4], sem + 5 + k, lado, .7)
        ov.pau(g, cx, cy, cx + lado * 5, cy - 10, 3, CASCA, sem + 9, 1, .7); return b.contornar(g, LINHA)
    t.alpha_composite(galho(-1, 81))
    g = tela(W, 104)                                                   # galhada
    for x0, x1, y1, w in ((-5, -19, topo - 17, 5), (4, 17, topo - 19, 5), (0, 3, topo - 25, 4)):
        ov.pau(g, bx + x0, topo + 3, bx + x1, y1, w, CASCA, 90 + x1, 2, .5)
        for k in (-1, 1):
            ov.pau(g, bx + x1 * .65, topo + 3 + (y1 - topo) * .6, bx + x1 * .65 + k * 8 + x1 * .2, y1 - 1 + k * 2, 2.6, CASCA, 95 + x1 + k, 1, .7)
    g = b.contornar(g, LINHA)
    for _ in range(26):
        x, y = bx + r.uniform(-25, 23), topo - r.uniform(5, 24); px = [(i, j) for i in range(-3, 4) for j in range(-3, 4) if 0 <= x + i < W and 0 <= y + j < 104 and g.getpixel((int(x + i), int(y + j)))[3]]
        if px:
            x += s * .8 * (1 + anda); f = r.choice(FOLHA); b.ret(g, int(x), int(y), 2, 2, f); b.ponto(g, x + 2, y + 1, FOLHA[2])
    t.alpha_composite(g); q = tela(W, 104)
    ov.pau(q, bx * .4 + 27.6, 84, bx, topo + 1, 25, CASCA, 44, 2.5, .16); ov.pau(q, bx - 7, topo + 16, bx - 9, topo - 2, 7, CASCA, 45, 1, .4); ov.pau(q, bx + 8, topo + 18, bx + 10, topo + 1, 6, CASCA, 46, 1, .4); t.alpha_composite(b.contornar(q, LINHA))
    ex, ey = int(bx + 2), int(topo + 16)
    if dorme:                                                          # um nó na madeira
        for i in range(-3, 4):
            b.ponto(t, ex + i, ey + abs(i) * .3, LINHA)
        for i in range(-2, 3):
            b.ponto(t, ex + i, ey + 14, CASCA[4])
    else:
        for j in range(-6, 7):                                         # olho em fenda, aceso
            w = 3.6 * (1 - (j / 6.5) ** 2) ** .5
            for i in range(-4, 5):
                if abs(i) <= w + 1.2:
                    b.ponto(t, ex + i, ey + j, LINHA if abs(i) > w else BRASA[0 if abs(i) < 1 and abs(j) < 4 else 1 if abs(i) < w * .7 else 2])
        b.ret(t, ex, ey - 3, 1, 6, LINHA) if not dor else None; brilho(t, ex, ey, BRASA[1], 7)
        ab = 3 + 5 * abs(braco) + 3 * dor                              # boca rachada
        for i in range(-8, 9):
            h = ab * (1 - (i / 8.6) ** 2) ** .5; y0 = ey + 14 + (i % 3 == 0) * 1.5
            for j in range(int(-h * .4), int(h) + 1):
                b.ponto(t, ex + i, y0 + j, BRASA[2] if j > h * .35 and ab > 5 else c("#1a0f14"))
            if i % 3 == 0:
                b.ponto(t, ex + i, y0 - h * .4, OSSO[1]); b.ponto(t, ex + i, y0 - h * .4 + 1, OSSO[1]); b.ponto(t, ex + i + 1, y0 + h, OSSO[2])
    for _ in range(9):                                                 # musgo pendurado
        x, y = int(bx + r.uniform(-14, 13)), int(topo + r.uniform(1, 40))
        if 0 <= x < W and t.getpixel((x, y))[3] and abs(x - ex) > 6:
            for k in range(r.randrange(4, 11)):
                b.ponto(t, x + (k > 5) * s, y + k, MUSGO[0 if k < 2 else 1 if k < 6 else 2]); b.ponto(t, x + 1, y + k, MUSGO[1 if k < 4 else 2])
    t.alpha_composite(galho(1, 84)); return t


def folha_raiz():
    L = [raiz(0, 0, True), raiz(0, 0, True, inclina=1), raiz(1, .1, False, -.2), raiz(2, .1, False, .1), raiz(3, .1), raiz(4.4, .1)] + [raiz(i / 6 * tau, 1, inclina=1.5 * math.sin(i / 6 * tau)) for i in range(6)]
    L += [raiz(0, .1, False, -.6, -2), raiz(0, .1, False, -1, -4), raiz(0, .3, False, .6, 5), raiz(0, .3, False, 1, 7), raiz(0, .2, False, .8, 5), raiz(0, .1, False, .3, 2)]
    q = raiz(0, .1, False, .2, 0, 1); return L + [q, raiz(0, 0, False, .4, 3, 1), desfazer(q, .24, 4, 4), desfazer(q, .44, 4, 9), desfazer(q, .6, 4, 14), desfazer(q, .75, 4, 20)]


# ------------------------------------------------------------------ mulher fantasma (104x96, barra em y=90)
VESTE = T("#eef2f0", "#c4ced2", "#93a1ad", "#626f83", "#3f495f")
CABELO = T("#3a3a4c", "#242432", "#161622", "#0c0c14")
PALIDA = T("#dfe6e2", "#aebcbf", "#7d8d99", "#55647a")


def fantasma(fase=0.0, braco=0.0, inclina=0.0, some=0.0, dor=0, boca=0):
    """Flutua. O cabelo cobre o rosto e só um olho aparece. braco: 1 estende as mãos."""
    t = tela(104, 96); s = math.sin(fase); n = b.ruido(33, 4); r = random.Random(9); x0, y0 = 46 + inclina, 20 + 1.6 * s + dor * 2; q = tela(104, 96)
    for y in range(int(y0 + 14), 92):                                  # vestido em farrapos, que arrasta
        f = max(0, (y - y0 - 14) / (78 - y0)); w = 8 + 8.5 * f ** 1.3 + 1.4 * math.sin(y / 5 + fase); cx = x0 - 7 * f * f - inclina * f * .7 + 2.4 * math.sin(fase - f * 3) * f
        for x in range(int(cx - w), int(cx + w + 1)):
            u = (x - cx) / w; barra = .60 + .42 * n(x * 1.6, 7)
            if f > barra or f > .55 and (x + y) % 2 and n(x, y) < (f - .5) * 1.1:
                continue
            k = 1.2 + u * 1.1 + f * 1.1 + .9 * math.sin((x - f * 5) / 1.9 + n(x, 2) * 3) * .6; q.putpixel((max(0, min(103, x)), y), VESTE[max(0, min(4, int(k)))])
    t.alpha_composite(b.contornar(q, c("#1b2234")))

    def mao(lado, sem):
        a = braco; ox, oy = x0 + lado * 8, y0 + 19; ex, ey = ox + lado * 3 + a * 9, oy + 13 - a * 9 + s; mx, my = ex + 3 + a * 13 + (0 if lado > 0 else 2 * a), ey + 13 - a * 14 + s
        membro(t, [(ox, oy, 4.4), (ex, ey, 3.2), (mx, my, 2.2)], VESTE, sem, .2, .3 if lado < 0 else 0, c("#1b2234")); g = tela(104, 96)
        for k in range(4):
            an = math.atan2(my - ey, mx - ex) + (k - 1.5) * (.30 + .12 * a)
            for j in range(9):
                b.ponto(g, mx + math.cos(an) * j, my + math.sin(an) * j + j * j * .025, PALIDA[0 if k < 2 else 1] if j < 6 else c("#39465a"))
        t.alpha_composite(b.contornar(g, c("#1b2234")))
    mao(-1, 51); q = tela(104, 96)
    for i in range(26):                                                # mechas compridas, por trás e pelos lados
        u = i / 25 * 2 - 1; comp = 44 + r.uniform(-10, 12) - 10 * abs(u); vx = u * 9
        for j in range(int(comp)):
            f = j / comp; x = x0 + vx * (1 + .25 * f) + 3.0 * math.sin(fase - f * 3.2 + u) * f - 5 * f * f; y = y0 - 7 + (1 - (1 - u * u) ** .5) * 7 + j
            for w in range(2 if f < .75 else 1):
                b.ponto(q, x + w, y, CABELO[(0 if (i * 3 + j // 6) % 7 == 0 else 1 if i % 3 else 2) + (1 if u > .4 else 0)])
    t.alpha_composite(b.contornar(q, LINHA)); fx, fy = int(x0 + 2), int(y0 + 3)
    for y in range(-5, 9):                                             # fresta do rosto
        for x in range(-3, 4):
            if (x / 3.6) ** 2 + (y / 8) ** 2 < 1 and x > -2 - (y > 3):
                b.ponto(t, fx + x, fy + y, PALIDA[1 if x < 1 else 2 if y < 4 else 3])
    b.ret(t, fx, fy - 1, 3, 3, c("#1a0c14")); b.ponto(t, fx + 1, fy, c("#ff5a4a")); brilho(t, fx + 1, fy, c("#c22a2a"), 2)
    for j in range(2 + boca * 6):
        b.ret(t, fx, fy + 5 + j, 2 if boca else 1, 1, c("#120810"))
    for i in range(3):                                                 # fios na frente
        for j in range(24 + i * 5):
            b.ponto(t, x0 - 1 + i * 4 - (i == 1) * 3 + 1.4 * math.sin(fase + j / 7 + i) * j / 24, y0 - 6 + j, CABELO[1 + i % 2])
    mao(1, 54); return desfazer(t, some, 8) if some else t


def folha_fantasma():
    L = [fantasma(i / 6 * tau) for i in range(6)] + [fantasma(i / 6 * tau, .35, 4) for i in range(6)]
    L += [fantasma(0, .2, -2, .34), fantasma(1, .1, -1, .56), fantasma(1.5, .4, 0, .3), fantasma(2, .8, 4, boca=1), fantasma(2.6, 1, 8, boca=1), fantasma(3, .6, 4, boca=1)]
    q = fantasma(1, -.1, -5, dor=1, boca=1); return L + [q, fantasma(2, .2, -3, dor=2, boca=1), desfazer(q, .3, 8, 0), desfazer(q, .5, 8, -3), desfazer(q, .64, 8, -7), desfazer(q, .78, 8, -12)]


# ------------------------------------------------------------------ troll (152x120, pés em y=114)
PELE = T("#8fa39a", "#66807f", "#476067", "#31434f", "#202c3a")
COURO = T("#8a6446", "#644434", "#432e2a", "#2c1f22")
CAB_TROLL = {"k": LINHA, "0": PELE[0], "1": PELE[1], "2": PELE[2], "3": PELE[3], "w": OSSO[0], "W": OSSO[1], "y": c("#f0a63a"), "r": c("#5a1f28"), "R": c("#8d3a3c"), "d": c("#121220"), "v": c("#a06a6a")}
TROLL_CAB = ("......kkkkkkkk........", "....kk00011111kk......", "...k0001111v1112k.....", "..k00111111111122k....", "..k0011111111122 2k...", "kkk01ddddd11ddddd2kkk.", "k01k1dkkyd11dykkd2k12k", "k11k11ddd0011ddd12k12k", ".k2k1111100111 1122k2k", "..kk11110k11k011122kk.", "...k1111kkkkkk11122k..", "...k11111111111222 k..", "...kwkrrrrrrrrrrkwk...", "...kwwkRwRRRwRRkwwk...", "...kWwkrrrrrrrrkwWk...", "....kk111111111122k...", ".....k11v1111122 k....", "......kk11112222k.....", "........kkkkkkkk......")


def troll(fase=0.0, anda=0.0, baixa=0.0, clava=0.0, inclina=0.0, dor=0):
    """clava: -1 erguida acima da cabeça, 1 batida no chão à frente."""
    t = tela(152, 120); s = math.sin(fase); bx = 68 + inclina * .4; by = 84 + baixa + abs(s) * anda * 1.5; px, py = 69 + inclina - dor * 2, 63 + baixa * 1.2 + abs(math.cos(fase)) * anda * 1.4 + dor * 2; erg, bate = max(0, -clava), max(0, clava)

    def perna(f, x, sem, som):
        p = math.sin(f) * anda; y = max(0, math.cos(f)) * anda * 5; membro(t, [(x, by + 5, 9.5), (x + 2 + p * 5, by + 17 - y * .6, 8), (x + p * 9, 108 - y, 6.5)], PELE, sem, sombra=som); membro(t, [(x - 3 + p * 9, 111 - y, 4.4), (x + 7 + p * 9, 112 - y, 4)], PELE, sem + 1, sombra=som)
        for i in range(3):
            b.ret(t, int(x + 4 + p * 9 + i * 3), int(112 - y), 2, 2, OSSO[1])

    def arma(mx, my, ang):
        g = tela(152, 120); ex, ey = mx + math.cos(ang) * 32, my + math.sin(ang) * 32; ov.pau(g, mx - math.cos(ang) * 7, my - math.sin(ang) * 7, ex, ey, 7, ov.PAU, 131, 1.5); ov.pau(g, mx + math.cos(ang) * 15, my + math.sin(ang) * 15, ex, ey, 13, ov.PAU, 132, 1)
        g = b.contornar(g, LINHA)
        for k in (17, 24, 30):
            for l in (-1, 1):
                x, y = mx + math.cos(ang) * k - math.sin(ang) * 6 * l, my + math.sin(ang) * k + math.cos(ang) * 6 * l
                for j in range(4):
                    b.ponto(g, x - math.sin(ang) * l * j, y + math.cos(ang) * l * j, OSSO[0 if j < 2 else 1])
        t.alpha_composite(g)

    def braco(f, lado, sem, som, arm):
        p = math.sin(f) * anda * (0 if arm and clava else 1); ox, oy = px + lado * 17, py - 4
        if arm and clava:
            ex, ey = ox + 7 - erg * 2 + bate * 7, oy + 13 - erg * 26 + bate * 1; mx, my = ex - erg * 3 + bate * 10 + 2, ey - 15 * erg + 14 * bate + (6 if erg + bate < .5 else 0); ang = -1.5 - erg * .7 + bate * 2.15
        else:
            ex, ey = ox + lado * 5 + p * 4, oy + 17; mx, my = ox + lado * 6 + p * 8, oy + 35; ang = 1.25 + p * .1 if arm else 0
        if arm:
            arma(mx, my, ang)
        membro(t, [(ox, oy, 9), (ex, ey, 7.5), (mx, my, 6)], PELE, sem, sombra=som); membro(t, [(mx - 2, my, 5), (mx + 3, my + 2, 5)], PELE, sem + 1, sombra=som)
        for i in range(3):
            b.ponto(t, mx - 2 + i * 3, my + 5, PELE[3]); b.ponto(t, mx - 2 + i * 3, my + 4, PELE[3])
    perna(fase + math.pi, bx + 10, 101, .5); braco(fase, -1, 104, .5, False); perna(fase, bx - 9, 107, 0)
    membro(t, [(bx, by, 16), (px, py + 8, 20), (px + 1, py - 6, 17)], PELE, 110, .16)
    for i in range(-11, 12):                                           # dobra da barriga e peito
        b.ponto(t, bx + i, by - 1 + 4 * (1 - (i / 12) ** 2), PELE[3]); b.ponto(t, px - 7 + i * .5, py + 3 + 2.4 * (1 - (i / 12) ** 2), PELE[3]); b.ponto(t, px + 8 + i * .5, py + 3 + 2.4 * (1 - (i / 12) ** 2), PELE[3])
    for x, y in ((-13, -9), (-8, 9), (12, 11), (14, -5), (4, 15)):      # verrugas
        b.ret(t, int(px + x), int(py + y), 2, 2, PELE[0]); b.ponto(t, px + x + 1, py + y + 2, PELE[4])
    q = tela(152, 120); n = b.ruido(12, 3)
    for y in range(int(by + 7), int(by + 23)):                         # tanga de couro rasgada
        f = (y - by - 7) / 16
        for x in range(int(bx - 16 + f * 3), int(bx + 17 - f * 3)):
            if f < .55 + .5 * n(x * 1.5, 3) - .25 * abs(x - bx) / 16:
                q.putpixel((x, y), COURO[max(0, min(3, int(1 + (x - bx) / 14 + f + (n(x, y) - .5) * 1.4)))])
    for x in range(int(bx - 17), int(bx + 18)):
        b.ret(q, x, int(by + 6 + 1.6 * (1 - ((x - bx) / 17) ** 2)), 1, 3, COURO[0 if x % 5 else 2])
    b.ret(q, int(bx - 3), int(by + 7), 6, 6, OSSO[1]); b.ret(q, int(bx - 2), int(by + 9), 1, 2, LINHA); b.ret(q, int(bx + 1), int(by + 9), 1, 2, LINHA); t.alpha_composite(b.contornar(q, LINHA))
    q = tela(152, 120); mascara(q, TROLL_CAB, int(px - 9 + dor), int(py - 31 + baixa * .3 + dor * 3), CAB_TROLL); t.alpha_composite(q); braco(fase + math.pi, 1, 113, 0, True); return t


def poeira(t, x, y, f):
    r = random.Random(4)
    for _ in range(16):
        a = r.uniform(math.pi, tau); d = f * r.uniform(8, 20); ov.elipse(t, x + math.cos(a) * d * 1.3, y + math.sin(a) * d * .5, 3.5 * (1.3 - f), 2.6 * (1.3 - f), lambda i, j, e: c("#b9ad98") if i + j < x + y else c("#8a8074"))
    return t


def folha_troll():
    L = [troll(i / 6 * tau, .06, .9 * math.sin(i / 6 * tau)) for i in range(6)] + [troll(i / 6 * tau, 1, 1) for i in range(6)]
    L += [troll(0, .1, 1, -.6, -3), troll(0, .1, -1, -1, -5), troll(0, .2, 3, .5, 4), poeira(troll(0, .2, 6, 1, 7), 112, 111, .5), poeira(troll(0, .2, 6, 1, 7), 112, 111, .95), troll(0, .1, 3, .7, 4)]
    q = troll(0, .1, 5, 0, -4, 1); d = troll(0, .1, 11, .4, 3, 2); return L + [q, d, desfazer(d, .24, 6, 4), desfazer(d, .44, 6, 8), desfazer(d, .6, 6, 11), desfazer(d, .76, 6, 14)]


def dores():
    """Quatro quadros por criatura: clarão, recuo, tranco e volta."""
    return {
        "lobisomem": [lobo(0, .2, 3, -.1, True, -4, 1), lobo(0, .3, 8, -.5, True, -11, 1), lobo(1, .2, 7, -.3, True, -8, 1), lobo(1, .1, 4, 0, False, -3)],
        "enraizado": [raiz(0, .1, False, -.2, -3, 1), raiz(1, .2, False, -.55, -9, 1), raiz(2, .1, False, -.35, -6, 1), raiz(3, .1, False, -.1, -2)],
        "fantasma": [fantasma(1, .1, -4, dor=1, boca=1), fantasma(1.6, -.3, -11, .12, 2, 1), fantasma(2.2, -.1, -8, .2, 1, 1), fantasma(2.8, .1, -3, .08)],
        "troll": [troll(0, .1, 2, 0, -3, 1), troll(0, .2, 6, -.3, -9, 2), troll(1, .1, 5, -.2, -6, 1), troll(1, .1, 2, 0, -2)],
    }


def com_dor(nome):
    d = dores()[nome]; return FOLHAS[nome]() + [clarao(d[0])] + d[1:]


FOLHAS = {"lobisomem": folha_lobo, "enraizado": folha_raiz, "fantasma": folha_fantasma, "troll": folha_troll}


def grade(L, col=6):
    w, h = L[0].size; o = Image.new("RGBA", (w * col, h * ((len(L) + col - 1) // col)), (0, 0, 0, 0))
    for i, q in enumerate(L):
        o.paste(q, (i % col * w, i // col * h))
    return o


if __name__ == "__main__":
    d = sys.argv[1]; heroi = Image.open("png/heroi.png").convert("RGBA").crop((14, 6, 66, 74))
    for n in sys.argv[2:] or FOLHAS:
        g = grade(com_dor(n)); s = Image.new("RGBA", (g.width + 60, g.height), (86, 104, 96, 255)); s.alpha_composite(g, (60, 0)); s.alpha_composite(heroi, (4, g.height // 4 - 74)); s.resize((s.width * 2, s.height * 2), 0).convert("RGB").save(f"{d}/c_{n}.png")
