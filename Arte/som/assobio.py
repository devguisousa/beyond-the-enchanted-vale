"""O assobio do pai: uma melodia curta, feita para o jogo. Certa, torta (a da Lina) e as duas juntas."""
import math
import random

import preparar as p

T = p.TAXA
# (nota em semitons a partir do lá 5, começo, duração em segundos)
MELODIA = [(-5, 0, .34), (0, .36, .30), (2, .68, .22), (4, .92, .62), (2, 1.62, .24), (-1, 1.88, .30), (0, 2.22, .26), (-5, 2.52, .95)]


def assobiar(notas, semente=3, sopro=.05, tremor=.10, desafino=0.0):
    r = random.Random(semente); dur = notas[-1][1] + notas[-1][2] + .25; n = int(dur * T); s = [0.0] * n; fase = 0.0; alvo = notas[0][0]; atual = alvo - 1.5; ar = 0.0; vol = 0.0
    erro = [r.uniform(-desafino, desafino) for _ in notas]
    for i in range(n):
        t = i / T; dentro = False
        for k, (nota, a, d) in enumerate(notas):
            if a <= t < a + d:
                alvo = nota + erro[k]; dentro = True; idade = t - a
        atual += (alvo - atual) * .0016                                 # escorrega de uma nota para a outra, como boca de gente
        vib = tremor * math.sin(math.tau * 5.4 * t) * min(1, idade / .3 if dentro else 0); f = 880 * 2 ** ((atual + vib) / 12)
        fase += math.tau * f / T; vol += ((1.0 if dentro else 0.0) - vol) * .0012; ar += .25 * (r.uniform(-1, 1) - ar)
        s[i] = vol * (math.sin(fase) * .82 + math.sin(2 * fase) * .05 + ar * sopro * 6)
    return s


def todos():
    certo = assobiar(MELODIA); torto = assobiar([(a + (0, 0, 1, -2, 0, 1, -1, 1)[k], b * 1.06, c * .9) for k, (a, b, c) in enumerate(MELODIA)], 8, .11, .05, .55)
    n = max(len(certo), len(torto)); dois = [(certo[i] if i < len(certo) else 0) * .6 + (torto[i] if i < len(torto) else 0) * .5 for i in range(n)]
    return {"Whistle_1": (certo, .34), "WhistleOff_1": (torto, .34), "WhistleBoth_1": (dois, .36)}


if __name__ == "__main__":
    for n, (s, v) in todos().items():
        p.gravar(n, s, v)
