"""Metrius, o escrivão: manto azul-escuro, caveira, uma coroa de espinhos na testa e outra que fecha a boca, e uma pena comprida. Célula 104x120.

A armação e os movimentos são os da Zeladora: os dois são de quem trabalhou para os Elfos, e os dois deslizam. Muda o que se veste e o rosto.
"""
import importlib.util
import math
import os
import random

_f = importlib.util.find_spec("monstro_zeladora"); z = importlib.util.module_from_spec(_f); _f.loader.exec_module(z)          # uma cópia só dele, para trocar cor e rosto
k, eixo, Escala, TAU = z.k, z.eixo, z.Escala, z.TAU
MANTO = Escala(("#565f8e", "#3a4269", "#293050", "#1c213c", "#13172b", "#0c0f1e"), "#070812", "#5f7fb0")
OSSO = Escala(("#f0ead6", "#d2c8b0", "#a89c8c", "#786e70", "#4a4456"), "#0c0a14", "#9fe4f0")
ESPINHO = Escala(("#c4ccc6", "#8a988e", "#56665c", "#2e3a34"), "#0c1018")
TINTA = Escala(("#3a4280", "#1c2150", "#12142c", "#0b0d1e"), "#070812")
AZUL = Escala(("#e6fbff", "#9fe4f0"), "#1f4460")
PENA = [(238, 240, 226, 255), (207, 214, 204, 255), (163, 176, 174, 255), (12, 16, 24, 255)]


def cabeca(t, p, cx, cy):
    a = p["c"][2]; e = eixo(cx, cy, a); P = lambda u, w, r: (*e(u, w), r); f = p["f"]
    t.massa([[P(-5, -6, 11), P(-8, 5, 10), P(-10, 16 + math.sin(f * TAU), 7), P(-13, 27 + 1.5 * math.sin((f - .1) * TAU), 3)]], MANTO, z.dobras(71, f), luz=-.12, sem=71)      # capuz, por trás
    t.massa([[P(-1, -15, 7), P(-7, -10, 8), P(-8, 0, 7)]], MANTO, z.dobras(73, f, .4), luz=.02, sem=73)
    t.massa([[P(1.5, -7, 9.2), P(3.5, -3, 7.6)], [P(3.4, 3, 5.4), P(4.4, 8, 3.8)]], OSSO, lambda s_, q: 0, luz=.30, sem=72)              # crânio inteiro à mostra, com o queixo
    for u0, larg in ((0, 4), (6, 3)):                                # órbitas fundas, com uma luz fria dentro
        for u in range(larg + 1):
            for w in range(5):
                if (u, w) not in ((0, 0), (larg, 0), (0, 4)):
                    t.pt(*e(u0 + u, -7 + w), z.VAZIO, 1, True)
        t.pt(*e(u0 + 1.8, -4.6), AZUL, 0, True)
    t.pt(*e(5, -.6), z.VAZIO, 0, True); t.pt(*e(5, .4), z.VAZIO, 0, True); t.pt(*e(4.4, .4), z.VAZIO, 0, True)
    for u in range(0, 9):                                               # dentes
        t.pt(*e(u, 3), z.VAZIO, 0, True); t.pt(*e(u, 5.6), OSSO, 3, True)
        if u % 2: t.pt(*e(u, 4), z.VAZIO, 0, True); t.pt(*e(u, 5), z.VAZIO, 0, True)
    r = random.Random(3)
    for w0, n, falta in ((-11.4, 11, 0), (4.2, 9, p["racha"])):         # as duas coroas: a da boca se parte quando racha
        for i in range(n * 2):
            if falta and i % 5 in (2, 3):
                continue
            u = -7 + i * .82; w = w0 + (1.6 * math.sin(i / (n * 2) * math.pi) if w0 < 0 else .6 * math.sin(i * 1.3)); t.pt(*e(u, w), ESPINHO, 2, True); t.pt(*e(u, w + 1), ESPINHO, 3, True)
            if i % 3 == 0:
                h = r.choice((-1, 1)) if w0 > 0 else -1
                for q in (1.4, 2.4, 3.4): t.pt(*e(u + q * .2, w + h * q), ESPINHO, 1 if q < 3 else 0, True)
    return e


z.MARMORE, z.PELE, z.COBRE, z.ERVA, z.cabeca = MANTO, OSSO, ESPINHO, TINTA, cabeca
_corpo = z.zeladora


def metrius(p):
    """O corpo, com a pena na mão da frente."""
    im = _corpo(p); x, y = p["m2"]; incl = -.35 + (x - 64) * .012
    for i in range(27):
        a, b = x + 3 + math.sin(incl) * -i + i * .30, y + 5 - i; g = 1 if i < 7 else 1 + 2.6 * math.sin(min(1, (i - 6) / 20) * math.pi)
        for j in range(int(-g - 1), int(g + 2)):
            q = PENA[3] if abs(j) > g else PENA[0 if j < 0 else 1 if j < 1 else 2]
            if i < 7 and j not in (0, 1): continue
            if 0 <= a + j < im.width and 0 <= b < im.height: im.putpixel((int(a + j), int(b)), q)
    return im


z.zeladora = metrius
partes = z.partes
