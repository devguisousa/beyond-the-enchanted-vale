"""Mantém a mesma cabeça em todos os quadros de andar e correr do herói.

Os quadros gerados mudam um pouco o rosto e o cabelo a cada passo, e isso pisca. Aqui a
cabeça parada de cada direção é encaixada no lugar da original, e o balanço do passo fica.
"""
import sys
from PIL import Image

sys.dont_write_bytecode = True
import figurino as f  # noqa: E402

Q = 80
CABECA = ("cabelo", "pele", "rosto", "camisa", "linha", "couro", "calca")


def encaixe(cab, q):
    """Deslocamento que melhor alinha a cabeça parada com a do quadro."""
    melhor = None
    for dy in range(-6, 7):
        for dx in range(-7, 8):
            custo = 0
            for (x, y), p in cab.items():
                if not (0 <= x + dx < Q and 0 <= y + dy < Q):
                    custo += 300; continue
                r = q.getpixel((x + dx, y + dy)); custo += 260 if not r[3] else abs(r[0] - p[0]) + abs(r[1] - p[1]) + abs(r[2] - p[2])
            if melhor is None or custo < melhor[0]:
                melhor = (custo, dx, dy)
    return melhor[1:]


def fechar_franja(im):
    """De perfil, uma tira de testa clara aparecia na frente do cabelo. Vira franja, em todos os quadros parados."""
    for i in range(8):
        c = (i * Q, 2 * Q); q = im.crop((*c, c[0] + Q, c[1] + Q)); seg, topo, _, _ = f.partes(q, 2)
        for (x, y), k in seg.items():
            if k == "pele" and y < topo + 10:
                v = next((q.getpixel((x - g, y)) for g in (1, 2, 3) if seg.get((x - g, y)) == "cabelo"), (128, 66, 44, 255)); im.putpixel((c[0] + x, c[1] + y), v)
    return im


def folha(im):
    im = fechar_franja(im.copy()); o = im.copy()
    for d in range(5):
        base = im.crop((0, d * Q, Q, d * Q + Q)); seg, topo, _, _ = f.partes(base, d); cab = {p: base.getpixel(p) for p, k in seg.items() if k in CABECA and p[1] < topo + 14}
        for a in range(1, im.height // Q // 5):
            for i in range(8):
                c = (i * Q, (a * 5 + d) * Q); q = im.crop((*c, c[0] + Q, c[1] + Q)); dx, dy = encaixe(cab, q); s2, _, _, _ = f.partes(q, d); novo = q.copy(); lim = topo + dy + 14
                xs = [x + dx for x, _ in cab]
                for (x, y), k in s2.items():
                    if k in CABECA and y < lim and min(xs) - 3 <= x <= max(xs) + 3:
                        novo.putpixel((x, y), (0, 0, 0, 0))
                for (x, y), p in cab.items():
                    if 0 <= x + dx < Q and 0 <= y + dy < Q:
                        novo.putpixel((x + dx, y + dy), p)
                o.paste(novo, c)
    return o
