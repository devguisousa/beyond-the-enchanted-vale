"""Rastros das armas no mesmo traço da magia arcana: poucos tons chapados, faixas rasgadas no sentido do golpe e contorno escuro.

A cor e a forma continuam as de cada arma. O sorteio depende só do lugar, então os quadros combinam entre si.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
ESCURO = (24, 12, 30)


def _ruido(semente, n=64):
    r = random.Random(semente); v = [r.random() for _ in range(n)]

    def f(x):
        i = math.floor(x); u = x - i; u = u * u * (3 - 2 * u); return v[i % n] * (1 - u) + v[(i + 1) % n] * u
    return f


def rasgar(im, reto=False, semente=5):
    """reto: o golpe vai em linha, do centro para fora, como o da lança. Sem isso, gira em volta do centro."""
    im = im.convert("RGBA"); w, h = im.size; a = im.load(); cx, cy = (w - 1) / 2, (h - 1) / 2
    tons = sorted({a[x, y][:3] for x in range(w) for y in range(h) if a[x, y][3] > 90}, key=sum)
    if not tons:
        return im
    n1, n2, n3 = _ruido(semente), _ruido(semente + 1), _ruido(semente + 2); r = {}
    for y in range(h):
        for x in range(w):
            dx, dy = x - cx, y - cy; raio, ang = math.hypot(dx, dy), math.atan2(dy, dx) + math.pi
            fio, passo = (ang * 26, raio * .11) if reto else (raio * .62, ang * 5.2)      # fio: de través; passo: ao longo do golpe
            m = (n1(fio + 7) - .5) * 5.4 + (n2(passo + fio * .35) - .5) * 3.2
            if reto:                                                    # puxa a cor de mais para trás ou mais para a frente
                k = 1 + m / max(8, raio) * .8; sx, sy = cx + dx * k, cy + dy * k
            else:
                k = 1 + (n2(passo * 1.7 + 3) - .5) * 3.4 / max(8, raio); g = m / max(10, raio); sx, sy = cx + (dx * math.cos(g) - dy * math.sin(g)) * k, cy + (dx * math.sin(g) + dy * math.cos(g)) * k
            i, j = round(sx), round(sy)
            if 0 <= i < w and 0 <= j < h and a[i, j][3] > 90:
                c = a[i, j][:3]; t = tons.index(c) if c in tons else 0
                falha = n3(fio * 1.3 + 11) * .62 + n2(passo * 2.1 + 5) * .38
                if falha > .74 and t < len(tons) * .8:                   # fresta escura que corre junto com o golpe
                    c = ESCURO if falha > .8 else tons[max(0, t - 2)]
                r[x, y] = c
    # pontinho sozinho vira sujeira
    r = {p: c for p, c in r.items() if sum((p[0] + i, p[1] + j) in r for i in (-1, 0, 1) for j in (-1, 0, 1)) > 3}
    o = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for (x, y), c in r.items():
        o.putpixel((x, y), c + (255,))
    for (x, y) in r:
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + i, y + j)
            if p not in r and 0 <= p[0] < w and 0 <= p[1] < h and sum((p[0] + e, p[1] + f) in r for e in (-1, 0, 1) for f in (-1, 0, 1)) > 1:
                o.putpixel(p, ESCURO + (255,))
    return o


GIRO, RETO = ("corte", "volta", "marreta", "adaga", "varrida"), ("lanca", "final")

if __name__ == "__main__":
    import glob
    P, saida = sys.argv[1:3]; L = [(n, i) for n in GIRO + RETO for i in (2, 3, 10, 11, 18, 19)]; s = Image.new("RGB", (12 * 160, len(GIRO + RETO) * 160), (112, 150, 92))
    for l, n in enumerate(GIRO + RETO):
        F = sorted(glob.glob(f"{P}/{n}_[0-9][0-9].png")); passo = len(F) // 5
        for k, i in enumerate((2, passo + 3, 2 * passo + 3, 2 * passo + 4, 3 * passo + 3, 4 * passo + 3)):
            q = Image.open(F[min(i, len(F) - 1)]); s.paste(q.resize((160, 160), 0) if q.width != 160 else q, (k * 320, l * 160), q.convert("RGBA").resize((160, 160), 0)); z = rasgar(q, n in RETO).resize((160, 160), 0); s.paste(z, (k * 320 + 160, l * 160), z)
    s.save(saida)
