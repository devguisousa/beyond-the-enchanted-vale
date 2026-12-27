"""Partes da magia que acompanham os efeitos de efeitos.py. O roxo vivo do jogo é reservado para ela."""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

b, c = m.base, m.base.c
R = [c(x) for x in ("#ffffff", "#f3dcff", "#cf97ff", "#9353ea", "#5a2fb0", "#2b1a5e")]
tau = 2 * math.pi
RUNAS = (("x.x", "xxx", ".x.", ".x."), ("xx.", ".xx", "xx.", "x.."), (".x.", "x.x", ".x.", "x.x"), ("x..", "xxx", "..x", "xx."), ("xxx", "x.x", "x..", "xxx"), ("..x", ".xx", "x.x", ".x."), ("x.x", ".x.", "xxx", ".x."), (".xx", "x..", ".x.", "xx."))


def tela(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def luz(t, cx, cy, r, k, forca=90, ry=None):
    """Halo em três degraus, sem degradê liso."""
    ry = ry or r
    for y in range(max(0, int(cy - ry)), min(t.height, int(cy + ry) + 1)):
        for x in range(max(0, int(cx - r)), min(t.width, int(cx + r) + 1)):
            d = math.hypot((x - cx) / r, (y - cy) / ry)
            if d < 1:
                a = int(forca * (1 if d < .45 else .6 if d < .72 else .3)); p = t.getpixel((x, y))
                if p[3] < a:
                    t.putpixel((x, y), k[:3] + (a,))


def runa(t, i, x, y, k, k2=None):
    for j, l in enumerate(RUNAS[i % 8]):
        for q, z in enumerate(l):
            if z == "x":
                b.ponto(t, x - 1 + q, y - 2 + j, k if (q + j) % 3 or not k2 else k2)


def rastro(i):
    t = tela(16, 16); r = 4.4 * (1 - i / 5.5); luz(t, 8, 8, r + 2.5, R[4], 90); n = b.ruido(40 + i, 2)
    for y in range(16):
        for x in range(16):
            if math.hypot(x - 8, y - 8) < r * (.7 + .6 * n(x, y)):
                b.ponto(t, x, y, R[min(4, 1 + i)])
    return t


def aura(i):
    """Energia que sobe em volta de quem canaliza. 80x96, pés em y=84."""
    t = tela(80, 96); f = i / 8; luz(t, 40, 80, 26, R[4], 80, 11)
    for k in range(3):
        for j in range(26):
            a = f * tau + k * tau / 3 + j * .13; y = 82 - ((j * 2.3 + f * 60) % 60); d = 21 - (82 - y) * .16; b.ponto(t, 40 + math.cos(a) * d, y + math.sin(a) * 4, R[1 if j > 20 else 2 if j > 10 else 3]); b.ponto(t, 40 + math.cos(a) * d, y + math.sin(a) * 4 + 1, R[4])
    for k in range(5):
        y = 80 - ((f + k * .21) % 1) * 62; a = k * 2.4 + f * 2
        runa(t, k + i // 3, 40 + math.cos(a) * 23, y, R[1 if y > 40 else 3], R[2])
    for j in range(120):
        a = j / 120 * tau
        if math.sin(a * 5 - f * tau * 2) > -.2:
            b.ponto(t, 40 + math.cos(a) * 24, 82 + math.sin(a) * 9, R[2 if j % 4 else 1])
    return t


EFEITOS = {"rastro": (rastro, 5), "aura": (aura, 8)}


def exportar(pasta):
    """O que acompanha as magias do PixelLab: o rastro do dardo e a aura de quem canaliza."""
    os.makedirs(pasta, exist_ok=True)
    for n, (g, q) in EFEITOS.items():
        for i in range(q):
            g(i).save(f"{pasta}/{n}_{i:02}.png")
