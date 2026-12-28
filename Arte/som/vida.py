"""Os sons miúdos do mundo: folhagem que roça e asas que batem, gerados com as peças de feiticos.py."""
import math
import random

import preparar as p
from feiticos import ar, firme, forma, misturar, turvo


def folhagem(k):
    """Duas ou três folhas que roçam na roupa, sem ataque duro."""
    r = random.Random(1200 + k); dur = .34; e = lambda t: math.sin(math.pi * min(1, t / .30)) ** 1.4
    toques = [(ar(.09, lambda t: 5200 - 9000 * t, forma(.012, .022), r, .8), r.uniform(.3, .55), .03 + i * r.uniform(.06, .09)) for i in range(3)]
    return firme(misturar(dur, (turvo(ar(dur, lambda t: 3400 + 900 * math.sin(t * 40 + k), e, r, 1.0), r, .012, .15), .8, 0), *toques), .9)


def asas(k):
    """Batidas rápidas que ficam mais leves enquanto o bicho se afasta."""
    r = random.Random(1220 + k); L = []; t = 0.0; i = 0
    while t < .72:
        L.append((ar(.07, lambda u: 900 + 1500 * math.sin(math.pi * min(1, u / .06)), lambda u: math.sin(math.pi * min(1, u / .06)) ** 1.5, r, .7), (.95 - t) * r.uniform(.75, 1), t)); t += .058 + .012 * i / 4; i += 1
    return firme(misturar(.85, *L), 1.1)


SONS = {"Rustle": (folhagem, 4, .3), "Flutter": (asas, 3, .42)}


def exportar(so=()):
    for nome, (f, quantos, volume) in SONS.items():
        if so and nome not in so:
            continue
        for k in range(quantos):
            p.gravar(f"{nome}_{k + 1}", f(k), volume)


if __name__ == "__main__":
    import sys
    exportar(sys.argv[1:])
