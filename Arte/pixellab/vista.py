"""O vilarejo visto do telhado de casa, no fim da tarde (capítulo 6). Dá para contar as chaminés, uma por uma: dezessete e, depois, dezesseis. 330x190.

O sol está baixo, à direita: recorta telhado e chaminé por esse lado, e a frente das casas já está na sombra, com as janelas acesas.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
from ruinas import b, c, contorno, elipse, pt, tela  # noqa: E402

W, H, SOL = 330, 190, (262, 82)
LINHA = c("#1c1626")
CEU = [c(x) for x in ("#3c3458", "#584468", "#7c5474", "#a86674", "#d07c6c", "#ea9c6c", "#f6c07c", "#fde0a0")]
TELHA = {"terracota": ("#f0a070", "#b8604a", "#8c4440", "#5e2f3a"), "ardosia": ("#c4aca8", "#7a6e80", "#5a5268", "#3c3850"), "azul": ("#b0b4c0", "#5e7492", "#465a7a", "#303e5c"), "verde": ("#c4c08c", "#64805e", "#486450", "#304640"), "vinho": ("#e08a80", "#8e4652", "#6a3446", "#472638"), "ocre": ("#f8d08c", "#b88a50", "#8c6444", "#5e4238")}
PAREDE = {"cal": ("#e0c0a8", "#a88e90", "#8a7480"), "madeira": ("#c08a68", "#7e5a58", "#62464e"), "pedra": ("#b8a4a0", "#7c7484", "#605a70")}
VIGA, VIDRO, BRILHO = c("#4c3440"), c("#ffc85c"), c("#fff0b4")
VERDE = [c(x) for x in ("#a8a468", "#5e7a58", "#46624e", "#344c46", "#263a3c")]
_h = lambda *k: random.Random(hash(k) & 0xffff).random() if False else (math.sin(sum((i + 1) * 12.9898 * float(v) for i, v in enumerate(k))) * 43758.5453) % 1


def ceu(im):
    n, n2 = b.ruido(2101, 34), b.ruido(2102, 9); px = im.load(); Z = ((0, 0), (1, 0), (0, 1), (1, 1)); ordem = {(0, 0): .2, (1, 0): .7, (0, 1): .95, (1, 1): .45}
    for y in range(120):
        for x in range(W):
            d = math.hypot((x - SOL[0]) * .55, (y - SOL[1]) * 1.25); k = 7.4 - d / 19 + (y - 60) / 60; nuvem = n(x * .55, y * 3.1) + n2(x * .5, y * 2.6) * .28
            if nuvem > .72: k -= 1.5 if n(x * .55, (y + 3) * 3.1) + n2(x * .5, (y + 3) * 2.6) * .28 > .72 else -.9          # nuvem escura em cima, com a barriga acesa
            i = int(k) + (1 if k % 1 > ordem[x % 2, y % 2] else 0); px[x, y] = CEU[max(0, min(7, i))]
    elipse(im, *SOL, 11, 11, lambda i, j, e: c("#fffbe0") if e < .75 else c("#fff0b8"))


def longe(im):
    n, n2 = b.ruido(2111, 30), b.ruido(2112, 5); px = im.load()
    for camada, (base_, amp, tons) in enumerate(((78, 22, ("#c88078", "#8c6078", "#76546e")), (90, 14, ("#a8706c", "#645068", "#54465e")), (101, 8, ("#8c7060", "#485456", "#3a4850")))):
        for x in range(W):
            topo = int(base_ - amp * n(x * (.6 + camada * .5), camada * 9) + 4 * math.sin(x / (38 - camada * 9)) + (0 if camada < 2 else -3 * n2(x * 2.2, 3)))
            for y in range(topo, 124): px[x, y] = c(tons[0 if y == topo and abs(x - SOL[0]) < 120 - camada * 25 else 1 if n2(x, y * 1.6) + (y - topo) / 60 < .75 else 2])


def chao(im, falta):
    n, n2 = b.ruido(2121, 16), b.ruido(2122, 3); px = im.load(); T = [c(x) for x in ("#b88c68", "#8c6a5c", "#6c5254")]
    for y in range(112, H):
        for x in range(W):
            k = 1.6 + (n(x, y * 1.8) - .5) * 1.8 + (y - 112) / 90 + (n2(x, y * 1.5) - .5) * .7; px[x, y] = VERDE[max(1, min(4, int(k)))]
            if n2(x * 1.3, y * 1.3) > .84 and n(x + 50, y) > .5: px[x, y] = VERDE[0]
    rua = lambda y: 163 + 15 * math.sin(y / 15 + .6)                       # a rua desce entre as casas e se divide
    for y in range(120, H):
        for x in range(W):
            if abs(x - rua(y)) < 2.6 + (y - 120) * .10 + n2(x, y) * 1.6: px[x, y] = T[1 if n2(x * 2, y * 2) < .66 else 2]
    ramos = [(rua(147), 147, 52), (rua(148), 148, 250), (rua(126), 126, 212), (rua(178), 178, 44), (rua(180), 180, 290)] + ([(rua(146), 146, 140)] if falta else [])
    for x0, y0, x1 in ramos:
        for i in range(int(abs(x1 - x0))):
            x = x0 + (i if x1 > x0 else -i); y = y0 + 1.5 * math.sin(i / 11); [pt(im, x, y + j, T[1 if n2(x * 2, (y + j) * 2) < .62 else 2]) for j in range(3 if y0 > 170 else 2)]


def telhado(t, esq, dir_, y0, y1, T, claro=0):
    """Fiadas de telha entre duas beiradas, que variam com a altura. O sol pega a última coluna."""
    T = [c(x) for x in TELHA[T]]
    for y in range(int(y0), int(y1) + 1):
        a, z = esq(y), dir_(y); f = int(y1 - y) // 3; r = int(y1 - y) % 3
        for x in range(int(a), int(z) + 1):
            u = (x - a) / max(1, z - a); junta = (x + f * 2) % 5 == 0; k = 3 if r == 0 and not junta or junta and r < 2 else 1 if r == 2 else 2
            if _h(f, (x + f * 2) // 5, len(T), y1) > .80: k = min(3, k + 1)
            if u > .90 and k < 3 or r == 2 and u > .62 and _h(x, f) > .45: k = 0
            if y == int(y0): k = 0 if u > .3 else 1
            pt(t, x, y, T[max(0, k)])


def janela(t, x, y, w=5, h=6):
    b.ret(t, x - 1, y - 1, w + 2, h + 2, VIGA); b.ret(t, x, y, w, h, VIDRO); b.ret(t, x, y, w, 1, c("#e89040")); b.ret(t, x + w // 2, y, 1, h, VIGA); b.ret(t, x, y + h // 2, w, 1, VIGA); pt(t, x + w - 1, y + h - 1, BRILHO); pt(t, x, y + h // 2 + 1, BRILHO)


def chamine(t, x, y, h, w):
    """Tijolo em fiada, coroa larga e o lado do sol aceso."""
    P = [c(q) for q in ("#f0b890", "#a87c74", "#805c64", "#5c4454")]
    for j in range(h):
        for i in range(w):
            k = 3 if j % 3 == 2 or (i + (j // 3) * 2) % 4 == 0 else 2 if i < w * .4 else 1; pt(t, x + i, y + j, P[0] if i == w - 1 and j % 3 != 2 else P[k])
    b.ret(t, x - 1, y - 2, w + 2, 2, P[1]); b.ret(t, x + w, y - 2, 1, 2, P[0]); b.ret(t, x + 1, y - 3, w - 2, 1, P[3])


def casa(im, cx, base, w, jeito, cor, parede, lado, sem):
    """jeito 0: empena de frente. 1: telhado de lado, com água-furtada. 2: em L. Devolve a boca da chaminé."""
    r = random.Random(sem); t = tela(W, H); q = tela(W, H); M = [c(x) for x in PAREDE[parede]]; hp = int(w * .30) + 3; ht = int(w * .46) + 3; x0, x1 = cx - w // 2, cx + w // 2; y0 = base - hp; cw = 5 if w < 40 else 6 if w < 56 else 8; ch = 10 if w < 40 else 13 if w < 56 else 16
    corpo = tela(W, H); manchas = b.ruido(sem, 5)
    for y in range(y0 - (ht if jeito == 0 else 0), base + 1):
        for x in range(x0 + 3, x1 - 2):
            if jeito == 0 and y < y0 and abs(x - cx) > (w / 2 - 3) * (y - (y0 - ht)) / ht: continue
            k = 1 if manchas(x, y) < .66 else 2
            if parede == "madeira" and y % 3 == 0: k = 2
            if parede == "pedra" and (y % 4 == 0 or (x + (y // 4) * 3) % 7 == 0): k = 2
            pt(corpo, x, y, M[0] if x >= x1 - 4 else M[k] if y < base - 2 else M[2])
    cxm = int(cx + lado * w * .24) - cw // 2; ytop = int(y0 - ht * (.86 if jeito else .62)) - ch + 5; chamine(t, cxm, ytop, ch + int(ht * .4), cw); [q.alpha_composite(contorno(k)) for k in ((t, corpo) if jeito == 0 else (corpo, t))]; t = tela(W, H)
    if jeito == 0:                                                      # duas abas finas, e a parede sobe no meio
        for s_ in (-1, 1):
            meia = lambda y: (w / 2 + 2) * (y - (y0 - ht - 1)) / (ht + 3); g = 5 if w < 40 else 7
            (telhado(t, lambda y: cx - meia(y), lambda y: min(cx, cx - meia(y) + g), y0 - ht - 1, y0 + 2, cor) if s_ < 0 else telhado(t, lambda y: max(cx, cx + meia(y) - g), lambda y: cx + meia(y), y0 - ht - 1, y0 + 2, cor))
        q.alpha_composite(contorno(t)); b.ret(q, x0 + 6, y0 - 1, w - 11, 2, VIGA)
        if parede == "cal":
            for i in range(5): pt(q, cx - 5 + i, y0 - 2 - i, VIGA); pt(q, cx + 5 - i, y0 - 2 - i, VIGA)
        janela(q, cx - 2, y0 - int(ht * .44), 5, 5)
    else:
        rec = w * (.20 if jeito == 1 else .12); sobe = lambda y: rec * (1 - (y - (y0 - ht)) / (ht + 2)); telhado(t, lambda y: x0 - 1 + sobe(y), lambda y: x1 + 1 - sobe(y), y0 - ht, y0 + 2, cor); q.alpha_composite(contorno(t))
        if jeito == 1 and w > 36:                                       # água-furtada do lado oposto da chaminé
            ax, ay = int(cx - lado * w * .17), y0 - int(ht * .30); t = tela(W, H); b.ret(t, ax - 4, ay - 3, 9, 8, M[1]); q.alpha_composite(contorno(t)); janela(q, ax - 2, ay - 2, 5, 5); t = tela(W, H); telhado(t, lambda y: ax - 1 - (y - ay + 9), lambda y: ax + 1 + (y - ay + 9), ay - 9, ay - 3, cor); q.alpha_composite(contorno(t))
        if jeito == 2:                                                  # ala de frente, menor
            ax, aw = int(cx - lado * w * .22), int(w * .42); ah = int(ht * .62); t = tela(W, H)
            for y in range(y0 - ah + 2, base + 1):
                for x in range(ax - aw // 2 + 2, ax + aw // 2 - 1):
                    if y >= y0 or abs(x - ax) < (aw / 2 - 2) * (y - (y0 - ah + 2)) / ah: pt(t, x, y, M[0] if x > ax + aw // 2 - 4 else M[1])
            q.alpha_composite(contorno(t)); t = tela(W, H)
            for s_ in (-1, 1): meia2 = lambda y: (aw / 2 + 1) * (y - (y0 - ah)) / (ah + 2); telhado(t, (lambda y: ax - meia2(y)) if s_ < 0 else (lambda y: max(ax, ax + meia2(y) - 5)), (lambda y: min(ax, ax - meia2(y) + 5)) if s_ < 0 else (lambda y: ax + meia2(y)), y0 - ah, y0 + 2, cor)
            q.alpha_composite(contorno(t)); janela(q, ax - 2, y0 + 2, 5, min(6, hp - 5))
    # porta e janelas na sombra da beira
    [pt(q, x, y0 + 3, M[2]) for x in range(x0 + 3, x1 - 2) if q.getpixel((x, y0 + 3))[3] and jeito != 2]
    px_ = int(cx + (lado if jeito == 2 else -lado) * w * (.24 if jeito == 2 else .16)); dh = min(10, hp - 3); b.ret(q, px_ - 3, base - dh, 7, dh + 1, LINHA); b.ret(q, px_ - 2, base - dh + 1, 5, dh, c("#6a4448")); b.ret(q, px_, base - dh + 1, 1, dh, c("#4c3038")); pt(q, px_ + 1, base - dh // 2, VIDRO)
    if jeito != 2:
        for u in ((-.34, .32) if w > 40 else (.30 * lado,)):
            jx = int(cx + u * w) - 2
            if abs(jx + 2 - px_) > 7: janela(q, jx, y0 + 5, 5 if w < 56 else 6, max(4, hp - 11))
    for x in range(x0 - 2, x1 + 3):                                     # mato no pé da parede
        if r.random() < .55: [pt(q, x, base - k, VERDE[2 if k else 3]) for k in range(r.randrange(1, 4))]
    im.alpha_composite(q); return cxm + cw / 2, ytop - 3


def fumaca(im, x, y, sem, alto):
    """Novelo que sobe, abre, inclina para a esquerda e some, com a borda do lado do sol dourada."""
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); r = random.Random(sem); fase = r.uniform(0, 6); L = []
    for i in range(alto): g = i / alto; L.append((x - 9 * g * g + (1 + 3.4 * g) * math.sin(i / 4.4 + fase), y - i, .9 + 2.9 * g ** .8, g))
    for cx, cy, ra, g in L:
        for a in range(int(-ra - 1), int(ra + 2)):
            for z in range(int(-ra - 1), int(ra + 2)):
                d = math.hypot(a, z * 1.2)
                if d <= ra and 0 <= cx + a < W and 0 <= cy + z < H and (g < .55 or (int(cx + a) + int(cy + z)) % 2 or d < ra * .5):
                    k = c("#fff0cc") if a > ra * .25 else c("#d8c0c0") if a > -ra * .5 else c("#a08ca0"); o.putpixel((int(cx + a), int(cy + z)), k[:3] + (int(225 * (1 - g) ** .75),))
    im.alpha_composite(o)


def arvore(im, x, base, h, sem):
    t = tela(W, H); n = b.ruido(sem, 3)
    if sem % 3:                                                         # redonda
        b.ret(t, x - 1, base - h // 3, 2, h // 3, VIGA); ra = h * .40; elipse(t, x, base - h * .62, ra, ra * .9, lambda i, j, e: VERDE[0 if e > .52 and i - x > ra * .30 and abs(j - base + h * .62) < ra * .75 and n(i, j) > .42 else 1 if e > .30 and i > x + ra * .2 and n(i, j) > .5 else 2 if n(i, j) + (j - base + h * .62) / ra * .3 < .62 else 3] if e < .85 + n(i, j) * .3 else None)
    else:
        for j in range(h):
            mw = (j % 6) * .35 + j / h * h * .24
            for i in range(int(-mw), int(mw) + 1): pt(t, x + i, base - h + j, VERDE[1 if i > mw * .5 else 3 if n(x + i, j) < .6 else 4])
    im.alpha_composite(contorno(t))


# x do meio, base, largura, jeito, telha, parede, lado da chaminé. A ordem é a do fundo para a frente
CASAS = [(24, 121, 32, 1, "ardosia", "cal", -1), (72, 119, 34, 0, "terracota", "madeira", -1), (118, 121, 32, 1, "vinho", "cal", 1), (164, 118, 30, 0, "azul", "pedra", 1), (212, 120, 34, 1, "terracota", "cal", -1), (258, 119, 32, 0, "ocre", "madeira", 1), (306, 121, 34, 1, "azul", "cal", -1),
         (50, 145, 46, 2, "verde", "cal", -1), (102, 143, 44, 0, "vinho", "pedra", 1), (204, 144, 46, 1, "terracota", "madeira", 1), (252, 145, 44, 2, "ardosia", "cal", -1), (302, 144, 44, 0, "verde", "madeira", 1), (146, 144, 38, 1, "ocre", "cal", -1),
         (38, 176, 62, 1, "terracota", "madeira", -1), (112, 175, 60, 2, "azul", "cal", 1), (214, 176, 62, 0, "ardosia", "cal", -1), (290, 176, 64, 1, "vinho", "pedra", -1)]
SOME = 12                                                               # a casa que ninguém lembra de quem era


def vista(chamines=17):
    falta = chamines == 16; im = Image.new("RGBA", (W, H), LINHA); ceu(im); longe(im); chao(im, falta); bocas = []; r = random.Random(2140)
    ordem = sorted(range(17), key=lambda i: CASAS[i][1]); arvores = [(r.randrange(4, W - 4), y + r.randrange(-3, 3), h + r.randrange(-3, 4)) for y, h, q in ((112, 13, 26), (130, 17, 12), (157, 22, 9)) for _ in range(q)]; coisas = [(CASAS[i][1], 0, i) for i in ordem] + [(y, 1, (x, y, h)) for x, y, h in arvores if not any(abs(x - k[0]) < k[2] / 2 + 5 and -6 < k[1] - y < 34 for k in CASAS)]
    if falta: coisas.append((146, 2, None))
    for _, tipo, q in sorted(coisas, key=lambda k: k[:2]):
        if tipo == 2:                                                   # no lugar da casa, só o degrau da porta, no meio da grama
            t = tela(W, H); b.ret(t, 147, 144, 11, 2, c("#c4b0a4")); b.ret(t, 146, 146, 13, 2, c("#8a7a80")); im.alpha_composite(contorno(t)); [pt(im, x, 148 - k, VERDE[2 if k else 3]) for x in range(142, 163) if x % 3 for k in range(1 + x % 2)]; continue
        if tipo: arvore(im, *q, q[0] * 7 + q[1]); continue
        if falta and q == SOME: continue
        x, base, w, jeito, cor, parede, lado = CASAS[q]; bocas.append((*casa(im, x, base, w, jeito, cor, parede, lado, 2150 + q), q, w))
    for x, y, q, w in bocas: fumaca(im, x, y, 2180 + q, 20 if w < 40 else 25 if w < 56 else 30)
    t = tela(W, H)                                                      # a beira do nosso telhado, onde os dois estão sentados
    telhado(t, lambda y: -1, lambda y: W, 180, 191, "terracota"); im.alpha_composite(contorno(t)); im.paste(im.crop((0, 0, W, H)).convert("RGBA")); return im.crop((0, 0, W, H)), bocas


if __name__ == "__main__":
    o = Image.new("RGB", (1320, 1530))
    for i, q in enumerate((17, 16)):
        im, bocas = vista(q); assert len(bocas) == q; o.paste(im.convert("RGB").resize((1320, 760), 0), (0, i * 770))
        xs = sorted((round(x), round(y)) for x, y, *_ in bocas); perto = [(a, z) for k, a in enumerate(xs) for z in xs[:k] if abs(a[0] - z[0]) < 9 and abs(a[1] - z[1]) < 14]; print(q, "chaminés; coladas:", perto)
    o.save(sys.argv[1])
