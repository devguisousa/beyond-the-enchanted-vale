"""Golpes, defesa e a voz das conversas, gerados por código com as peças de feiticos.py e monstros.py.

Uso: python3 armas.py [nomes], ou junto com os outros, por preparar.py.
"""
import math
import random

from feiticos import ar, estalos, firme, forma, grave, misturar, n_de, sala
from monstros import AA, OO, UU, arco, garganta, ranger, vogal
import preparar as p

T, TAU = p.TAXA, 2 * math.pi


def lamina(dur, nota, queda, r, brilho=1.0):
    """Metal batido: as parciais de uma barra solta, cada uma com um par que bate de leve."""
    o = [0.0] * n_de(dur)
    for razao, g, q in ((1, .8, 1), (2.76, 1, .7), (5.4, .7 * brilho, .42), (8.93, .45 * brilho, .25), (13.34, .25 * brilho, .15)):
        f, d = nota * razao * r.uniform(.985, 1.015), queda * q
        if f > 11000:
            continue
        for i in range(len(o)):
            t = i / T; e = math.exp(-t / d)
            if e < .001:
                break
            o[i] += g * e * (math.sin(TAU * f * t) + .6 * math.sin(TAU * f * 1.0045 * t))
    return o


def corte(k):
    """A lâmina passa: o ar sobe e desce de tom conforme ela chega e vai."""
    r = random.Random(900 + k); d = .22 + .02 * k; pico = lambda t: math.exp(-((t - d * .45) / (d * .2)) ** 2)
    return firme(misturar(d + .06, (ar(d, lambda t: 700 + (2900 + 300 * k) * pico(t), lambda t: math.sin(math.pi * min(1, t / d)) ** 2, r, .28), 1, 0), (ar(d, lambda t: 260 + 500 * pico(t), arco(d, 2), r, .5), .5, 0), (lamina(d, 1900 + 140 * k, .05, r), .05, d * .3)), 1.2)


def corte_pesado(k):
    r = random.Random(910 + k); d = .40; pico = lambda t: math.exp(-((t - d * .55) / (d * .2)) ** 2)
    return firme(misturar(d + .1, (ar(d, lambda t: 260 + 1150 * pico(t), lambda t: math.sin(math.pi * min(1, t / d)) ** 2.2, r, .3), 1, 0), (ar(d, lambda t: 110 + 260 * pico(t), arco(d, 2), r, .45), .9, 0), (grave(60, 95, d, .3, 1.4, .2), .35, .05)), 1.4)


def acerto(k):
    """Couro que cede, osso que segura e a lâmina que raspa."""
    r = random.Random(920 + k); return sala(firme(misturar(.42, (grave(190 + 15 * k, 62, .22, .05, 2.4, .02), 1, 0), (ar(.12, lambda t: 2400 * math.exp(-t / .02) + 500, forma(.001, .022), r, .8), .9, 0), (ar(.3, lambda t: 1100 - 1800 * t, forma(.012, .05), r, .5), .5, .01), (estalos(.06, 5, r, (500, 1900)), .4, .004), (lamina(.25, 1500, .035, r), .10, 0)), 1.8), .25, .14)


def acerto_pesado(k):
    r = random.Random(930 + k); return sala(firme(misturar(.7, (grave(150 - 8 * k, 38, .5, .12, 3, .035), 1.1, 0), (ar(.2, lambda t: 1900 * math.exp(-t / .03) + 260, forma(.001, .04), r, .8), .9, 0), (estalos(.16, 14, r, (240, 1300)), .6, .004), (ranger(.05, lambda t: 200, ((240, .02, 1), (610, .012, .8)), lambda t: 1, r), .4, 0)), 1.9), .45, .22)


def critico(k):
    r = random.Random(940 + k); return sala(firme(misturar(1.0, (grave(210, 40, .5, .12, 3, .03), 1.1, 0), (ar(.18, lambda t: 5200 * math.exp(-t / .03) + 600, forma(.001, .035), r, .8), .9, 0), (lamina(.9, 880 + 90 * k, .30, r), .42, .005), (estalos(.1, 9, r, (600, 2600)), .5, .004)), 1.8), .8, .3)


def defesa(k):
    r = random.Random(950 + k); return sala(firme(misturar(.45, (ranger(.04, lambda t: 180, ((190 + 14 * k, .035, 1), (430, .022, .9), (980, .010, .6)), lambda t: 1, r), 1, 0), (grave(130, 60, .2, .05, 2), .8, 0), (lamina(.4, 520 + 60 * k, .07, r, .5), .3, 0), (estalos(.05, 4, r, (700, 2400)), .4, 0)), 1.7), .3, .18)


def defesa_perfeita(k):
    """O sino do instante certo: limpo, longo e um pouco acima de tudo."""
    r = random.Random(960 + k); return sala(firme(misturar(1.5, (lamina(1.4, 740 + 66 * k, .55, r, 1.2), .8, 0), (lamina(1.0, (740 + 66 * k) * 1.5, .32, r, .8), .3, .012), (grave(160, 70, .15, .04, 2), .7, 0), (ar(.06, lambda t: 6500, forma(.001, .012), r, .9), .6, 0)), 1.2), 1.1, .34)


def arco_(k):
    r = random.Random(970 + k); corda = [math.exp(-i / T / .05) * sum(math.sin(TAU * f * i / T) / j for j, f in enumerate((148 + 9 * k, 297, 449, 603), 1)) for i in range(n_de(.3))]
    return sala(firme(misturar(.45, (corda, .9, 0), (ranger(.03, lambda t: 160, ((310, .018, 1), (760, .009, .7)), lambda t: 1, r), .6, 0), (ar(.26, lambda t: 1300 + 3200 * t, lambda t: math.sin(math.pi * min(1, t / .26)) ** 2, r, .3), .5, .02)), 1.5), .25, .14)


def besta(k):
    r = random.Random(980 + k); return sala(firme(misturar(.6, (lamina(.12, 1250, .018, r), .5, 0), (grave(170, 70, .2, .05, 2.4, .02), 1, .015), (ranger(.05, lambda t: 170, ((230, .025, 1), (640, .014, .8), (1500, .006, .5)), lambda t: 1, r), .9, .015), (ar(.2, lambda t: 2100 + 5000 * t, forma(.02, .05), r, .3), .55, .03)), 1.7), .4, .2)


def faca(k):
    r = random.Random(990 + k); d = .15; return firme(misturar(.24, (ar(d, lambda t: 2100 + 2900 * math.exp(-((t - .06) / .03) ** 2), lambda t: math.sin(math.pi * min(1, t / d)) ** 2, r, .22), 1, 0), (lamina(.2, 2300 + 260 * k, .04, r), .16, .03)), 1.2)


def pancada_no_chao(k):
    r = random.Random(1000 + k); return sala(firme(misturar(1.2, (grave(118 - 6 * k, 28, .9, .19, 3.2, .05), 1.2, 0), (ar(.4, lambda t: 1500 * math.exp(-t / .05) + 180, forma(.002, .09), r, .8), .9, 0), (estalos(1.0, 34, r, (150, 1500), lambda t: math.exp(-t / .28)), .6, .02)), 1.9), .8, .28)


def esquiva(k):
    r = random.Random(1010 + k); d = .26; return firme(misturar(.32, (ar(d, lambda t: 420 + 900 * math.sin(math.pi * min(1, t / d)), lambda t: math.sin(math.pi * min(1, t / d)) ** 1.6, r, .5), 1, 0), (ar(.12, lambda t: 2600, forma(.01, .03), r, .8), .25, .02)), 1.1)


def ferido(k):
    """Fôlego que falta, sem idade nem gênero, por baixo do baque."""
    r = random.Random(1020 + k); return firme(misturar(.42, (grave(150, 58, .18, .045, 2.4, .02), .9, 0), (garganta(.26, lambda t: 178 - 190 * t, vogal(OO, UU, .26), forma(.012, .06), r, .3, 2.0), .5, .02), (ar(.2, lambda t: 900, forma(.004, .04), r, .7), .5, 0)), 1.5)


def queda(k):
    r = random.Random(1030); return sala(firme(misturar(1.3, (garganta(.6, lambda t: 170 - 110 * t, vogal(OO, UU, .6), forma(.03, .18), r, .3, 2.2), .5, 0), (grave(120, 40, .3, .08, 2.4), .8, .38), (grave(100, 36, .4, .1, 2.4), 1, .72), (ar(.3, lambda t: 500, forma(.01, .08), r, .8), .5, .73)), 1.4), .6, .22)


def fala(k):
    """Uma sílaba murmurada, redonda e curta, como uma nota de kalimba cantada de boca fechada.

    Vogal inteira, com cordas vocais, vira robô quando se repete dez vezes por segundo. Aqui há só o tom e um sopro."""
    r = random.Random(1040 + k); f0 = 220 * 2 ** ((0, 1.5, -1.5, 3)[k] / 12); d = .15; fase = 0.0; o = []; ar_ = 0.0
    for i in range(n_de(d)):
        t = i / T; fase += TAU * f0 * (1 + .05 * math.exp(-t / .016) - .10 * t) / T; env = math.sin(math.pi / 2 * min(1, t / .011)) ** 2 * math.exp(-max(0, t - .02) / .036) * min(1, (d - t) / .03)
        ar_ += .22 * (r.uniform(-1, 1) - ar_); o.append(env * (math.sin(fase) + .30 * math.exp(-t / .03) * math.sin(2 * fase + .4) + .10 * math.exp(-t / .014) * math.sin(3 * fase) + .05 * ar_))
    return o


SONS = {
    "Swing": (corte, 4, .42), "HeavySwing": (corte_pesado, 3, .6), "Hit": (acerto, 4, .62), "HeavyHit": (acerto_pesado, 3, .84), "Critical": (critico, 2, .78), "Block": (defesa, 3, .7), "PerfectBlock": (defesa_perfeita, 3, .66),
    "Bow": (arco_, 2, .6), "Crossbow": (besta, 2, .72), "Knife": (faca, 3, .44), "Slam": (pancada_no_chao, 3, .92), "Dodge": (esquiva, 3, .36), "HeroHurt": (ferido, 3, .64), "HeroFall": (queda, 1, .74), "Talk": (fala, 4, .26),
}


def exportar(so=()):
    import glob
    import os
    for nome, (f, quantos, volume) in SONS.items():
        if so and nome not in so:
            continue
        for velho in glob.glob(f"{p.DESTINO}/Sfx/{nome}_*.wav"):
            if int(velho[:-4].rsplit("_", 1)[1]) > quantos:
                os.remove(velho); os.path.exists(velho + ".meta") and os.remove(velho + ".meta")
        for k in range(quantos):
            p.gravar(f"{nome}_{k + 1}", f(k), volume)


if __name__ == "__main__":
    import sys
    exportar(sys.argv[1:])
