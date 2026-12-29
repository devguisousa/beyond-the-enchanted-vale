"""Fellen sem rosto emprestado: vestido de noite que pinga, pele de lago, cabelo vermelho, dois chifres curtos e as asas vermelhas que ela escondia. Célula 104x120.

A armação é a da Zeladora, que também desliza. Muda o que se veste, o rosto e o que sai das costas.
"""
import importlib.util
import math

_f = importlib.util.find_spec("monstro_zeladora"); z = importlib.util.module_from_spec(_f); _f.loader.exec_module(z)          # uma cópia só dela
k, eixo, Escala, TAU = z.k, z.eixo, z.Escala, z.TAU
VESTIDO = Escala(("#5a5478", "#443e60", "#322d4a", "#242038", "#181528", "#0f0d1b"), "#090812", "#6f8fb4")
PELE = Escala(("#c6dcec", "#9dbcd6", "#7396b8", "#4f6f92", "#36506e"), "#0b0c18", "#a8dcf0")
AGUA = Escala(("#c8f0f0", "#6fb4c0", "#3f7f90", "#28566a"), "#0c1a26")
CABELO = Escala(("#e8886a", "#b8443c", "#842a32", "#541a28", "#34101c"), "#140810", "#ff9a78")
CHIFRE = Escala(("#e0cbb0", "#a88a7c", "#6c5054", "#3e2c38"), "#140c14")
ASA = [(224, 92, 78, 255), (176, 52, 54, 255), (122, 32, 44, 255), (78, 20, 36, 255), (22, 8, 18, 255)]


def cabeca(t, p, cx, cy):
    a = p["c"][2]; e = eixo(cx, cy, a); P = lambda u, w, r: (*e(u, w), r); f = p["f"]; onda = lambda d: 1.8 * math.sin((f - d) * TAU)
    t.massa([[P(-3, -6, 9), P(-8, 4, 9), P(-11 + onda(0) * .4, 17, 8), P(-14 + onda(.1), 30, 6), P(-16 + onda(.2), 41, 2.6)]], CABELO, z.dobras(71, f, .9), luz=-.10, sem=71)
    t.massa([[P(1.5, -5, 6.6), P(2.6, 1, 6), P(3.8, 6, 3.6)]], PELE, k.pele(72), luz=.20, sem=72)
    t.massa([[P(-6, 5, 4.4), P(-5, -6, 6.6), P(0, -11, 6), P(5.4, -9, 3.6)], [P(-5, 4, 4), P(-5 + onda(.05) * .5, 16, 3.4), P(-3 + onda(.15), 27, 1.8)]], CABELO, z.dobras(73, f, .8), luz=.10, sem=73)
    for u0 in (2, 6):                                                   # olhos amarelos, um pouco abertos demais
        for u in range(3):
            t.pt(*e(u0 + u, -3), z.VAZIO, 0, True); t.pt(*e(u0 + u, -1), OURO, 0 if u == 1 else 1, True); t.pt(*e(u0 + u, -2), OURO, 0, True)
        t.pt(*e(u0 + 1, -1.6), z.VAZIO, 0, True)
    for u in range(3, 7): t.pt(*e(u, 4 + (u in (3, 6)) * (-1 if p["racha"] else 0)), z.VAZIO, 1, True)
    t.pt(*e(2.2, 1.4), PELE, 4, True)                                   # a sarda, embaixo do olho esquerdo
    for u, w, d in ((-2, -13, -1), (5, -12, 1)):                        # chifres curtos, virados para trás
        t.massa([[P(u, w, 2.6), P(u + d * 2 - 1, w - 5, 2), P(u + d * 2.4 - 3, w - 10, .9)]], CHIFRE, k.pele(75), luz=.1, sem=75)
    return e


OURO = Escala(("#ffe27a", "#d89a2c"), "#3a1c10")
z.MARMORE, z.PELE, z.COBRE, z.ERVA, z.cabeca = VESTIDO, PELE, AGUA, AGUA, cabeca
_corpo = z.zeladora


def asas(p):
    """Duas asas de morcego por trás do corpo. Abrem no aviso, fecham quando ela se cansa."""
    from PIL import Image
    im = Image.new("RGBA", (104, 120), (0, 0, 0, 0)); px = im.load(); f = p["f"]; abre = min(1, .42 + p["abre"] * .42) * (1 if not p["racha"] else .55); bate = 2.6 * math.sin(f * TAU); ox, oy = 46 + p["q"][0] + p["t"][0] * .7, 46 + p["q"][1] + p["t"][1]
    for lado in (-1, 1):
        topo = (ox + lado * (20 + 24 * abre), oy - 22 * abre - 10 - bate); pontas = [(ox + lado * (26 + 24 * abre), oy + 12 - 6 * abre - bate), (ox + lado * (19 + 17 * abre), oy + 30 - bate * .5), (ox + lado * (9 + 9 * abre), oy + 40)]
        ordem = [(ox, oy - 2), topo] + pontas + [(ox + lado * 3, oy + 26)]
        def dentro(x, y):
            c = False; j = len(ordem) - 1
            for i in range(len(ordem)):
                (xi, yi), (xj, yj) = ordem[i], ordem[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi: c = not c
                j = i
            return c
        P = {(x, y) for x in range(104) for y in range(112) if dentro(x, y) and not any(math.hypot(x - (a[0] + b[0]) / 2, y - (a[1] + b[1]) / 2 - 5) < math.dist(a, b) * .36 for a, b in zip(pontas, pontas[1:]))}
        for x, y in P:
            osso = min(abs((x - topo[0]) * (q[1] - topo[1]) - (y - topo[1]) * (q[0] - topo[0])) / (math.dist(q, topo) + .1) for q in pontas); g = (y - topo[1]) / 70 + (.25 if lado < 0 else 0)
            px[x, y] = ASA[4] if any((x + i, y + j) not in P for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) else ASA[0] if osso < 1 else ASA[1 if g < .28 else 2 if g < .62 else 3]
        n = int(math.dist((ox, oy), topo))
        for i in range(n + 1):                                          # o braço da asa
            x, y = ox + (topo[0] - ox) * i / n, oy - 2 + (topo[1] - oy + 2) * i / n
            for j in range(-1, 3):
                if 0 <= x < 104 and 0 <= y + j < 120: px[int(x), int(y + j)] = ASA[4] if j in (-1, 2) else ASA[0 if j == 0 else 2]
    return im


def fellen(p):
    im = asas(p); im.alpha_composite(_corpo(p)); return im


z.zeladora = fellen
partes = z.partes
