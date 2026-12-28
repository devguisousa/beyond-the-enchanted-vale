"""Acabamento da magia: o mesmo pixel, os mesmos tons chapados e o mesmo contorno escuro dos personagens.

Os originais têm degradê e pontinhos soltos. Aqui cada pixel cai em um tom da escala, o que ficou sozinho
se junta à mancha em volta, e uma linha escura de um pixel separa o feitiço do chão.
"""
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

c = m.base.c
ARCANO = [c(x) for x in ("#0f0620", "#26104d", "#47208a", "#7f2ee6", "#b257f7", "#e88cff", "#ffdcf6", "#ffffff")]
MARE = [c(x) for x in ("#04101f", "#0a2a4a", "#0f4f80", "#1a86bd", "#3fbfe0", "#94e6f2", "#e6fdfb")]
ORBE = ARCANO + [c("#5e1238"), c("#b32a55"), c("#ff6a78")]          # as foices vermelhas em volta da orbe
VOLTA = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))
MANCHA = 12                                                          # menor que isto é fagulha: não leva contorno


def perto(k, tons, memo):
    k = k[:3]
    if k not in memo:
        memo[k] = min(range(len(tons)), key=lambda i: sum((a - b) ** 2 * w for a, b, w in zip(k, tons[i], (3, 4, 2))))
    return memo[k]


def assentar(L, tons=None, corte=60, vidro=False, linha=None):
    """Devolve os quadros com o acabamento do jogo.

    tons: a escala em que tudo cai. None guarda as cores do original. vidro: mantém o que era transparente.
    linha: a cor do contorno. Sem ela, o tom mais escuro da escala; sem escala, nenhum contorno."""
    memo, o = {}, []
    for q in L:
        q = q.convert("RGBA"); px = q.load(); w, h = q.size; I = {}
        for y in range(h):
            for x in range(w):
                k = px[x, y]
                if k[3] >= corte:
                    I[x, y] = tons[perto(k, tons, memo)][:3] if tons else k[:3]
        for _ in range(2 if tons else 0):
            J = dict(I)
            for (x, y), v in I.items():
                V = [z for z in (I.get((x + i, y + j)) for i, j in VOLTA) if z is not None]
                if len(V) >= 5 and V.count(v) < 2:
                    J[x, y] = max(set(V), key=V.count)
            I = J
        n = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = n.load()
        for (x, y), v in I.items():
            d[x, y] = v + (px[x, y][3] // 40 * 40 + 15 if vidro and px[x, y][3] < 250 else 255,)
        cor = linha or (tons[0] if tons else None); o.append(contornar(n, cor) if cor else n)
    return o


def contornar(im, cor):
    """Um pixel escuro em volta de cada mancha. Fagulhas e riscos curtos ficam sem, para continuarem leves."""
    px = im.load(); w, h = im.size; vistos, novos = set(), set()
    for y in range(h):
        for x in range(w):
            if (x, y) in vistos or not px[x, y][3]:
                continue
            vistos.add((x, y)); pilha, mancha = [(x, y)], []
            while pilha:
                a, b = pilha.pop(); mancha.append((a, b))
                for i, j in VOLTA:
                    q = (a + i, b + j)
                    if 0 <= q[0] < w and 0 <= q[1] < h and q not in vistos and px[q][3]:
                        vistos.add(q); pilha.append(q)
            if len(mancha) >= MANCHA:
                novos.update((a + i, b + j) for a, b in mancha for i, j in VOLTA[:4] if 0 <= a + i < w and 0 <= b + j < h and not px[a + i, b + j][3])
    for q in novos:
        px[q] = cor[:3] + (255,)
    return im


def dobrar(im):
    """Dobra o desenho sem degraus: a diagonal de blocos vira diagonal de pixels, com as mesmas cores."""
    w, h = im.size; p = im.load(); o = Image.new("RGBA", (w * 2, h * 2)); q = o.load(); nada = (0, 0, 0, 0)
    g = lambda x, y: p[x, y] if 0 <= x < w and 0 <= y < h else nada
    for y in range(h):
        for x in range(w):
            k, cima, dir_, esq, baixo = p[x, y], g(x, y - 1), g(x + 1, y), g(x - 1, y), g(x, y + 1)
            q[2 * x, 2 * y] = cima if esq == cima and esq != baixo and cima != dir_ else k
            q[2 * x + 1, 2 * y] = dir_ if cima == dir_ and cima != esq and dir_ != baixo else k
            q[2 * x, 2 * y + 1] = esq if baixo == esq and baixo != dir_ and esq != cima else k
            q[2 * x + 1, 2 * y + 1] = baixo if dir_ == baixo and dir_ != cima and baixo != esq else k
    return o
