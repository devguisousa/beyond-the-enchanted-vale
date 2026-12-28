"""As vozes dos monstros: cada um tem presença, aviso, golpe, dor e morte, todas geradas por código.

A garganta é simulada: pulsos das cordas vocais, com falhas, passam por ressonâncias que se movem como uma boca.
Lodo borbulha com voz de afogado, cogumelo respira pelos poros, madeira range em trancos, e a mulher fantasma quase não tem ar.
Uso: python3 monstros.py [nomes], ou junto com os outros, por preparar.py.
"""
import math
import random

import preparar as p
from feiticos import ao_contrario, ar, bolhas, estalos, firme, forma, grave, misturar, n_de, sala, turvo

T, TAU = p.TAXA, 2 * math.pi


# ------------------------------------------------------------------ peças
def garganta(dur, tom, boca, env, r, rouco=.2, folego=.15, aspero=0., quebra=0.):
    """tom: frequência no tempo. boca: ressonâncias no tempo, em (frequência, largura, força).

    rouco: quanto cada pulso varia. aspero: tremor rápido de rosnado, em Hz. quebra: pulsos alternados mais fracos, que soam uma oitava abaixo."""
    o = [0.0] * n_de(dur); fase, amp, par, desvio = 1.0, 1.0, 0, 1.0; est = None; coef = None; y0 = 0.0
    for i in range(len(o)):
        t = i / T; f = tom(t) * desvio; fase += f / T
        if fase >= 1:
            fase -= 1; par ^= 1; amp = (1 - rouco * r.random()) * (1 - quebra * par); desvio = 1 + rouco * .22 * r.uniform(-1, 1)
        pulso = amp * ((3 * (fase / .6) ** 2 - 2 * (fase / .6) ** 3) if fase < .6 else max(0., 1 - ((fase - .6) / .16) ** 2))   # abre devagar, fecha de repente
        x = pulso - y0; y0 = pulso; x = x * 9 + folego * r.uniform(-1, 1) * (.35 + .65 * pulso)
        if i % 32 == 0:
            coef = [(2 * math.sin(math.pi * min(7000., q) / T), larg / q, g) for q, larg, g in boca(t)]; est = est or [[0., 0.] for _ in coef]
        s = 0.0
        for (c, q, g), e in zip(coef, est):
            e[0] += c * e[1]; e[1] += c * (x - e[0] - q * e[1]); s += e[1] * g
        o[i] = s * env(t) * (1 if not aspero else .55 + .45 * math.sin(TAU * aspero * t + 1.3 * math.sin(TAU * 3.1 * t)))
    return o


def vogal(a, b, dur):
    """A boca vai de uma forma à outra."""
    return lambda t: [tuple(u + (v - u) * min(1, t / dur) for u, v in zip(x, y)) for x, y in zip(a, b)]


def peito(voz, seco=.42):
    """Bicho grande: a caixa do peito soa mais alto que a boca."""
    import sombrio
    fundo = sombrio.abafar(voz, .055); a, b = (max(1e-6, max(abs(v) for v in q)) for q in (fundo, voz)); return [x / a + y / b * seco for x, y in zip(fundo, voz)]


FUNDO = ((210, 90, 1), (480, 130, .6), (1250, 260, .16))               # peito enorme, boca fechada
RUGE = ((430, 130, 1), (880, 180, .8), (2100, 420, .35))
FERA = ((520, 130, 1), (1350, 230, .8), (2700, 480, .5))
RANGE = ((330, 120, 1), (1900, 260, .7), (3300, 520, .4))
AA, UU, OO = ((760, 110, 1), (1250, 140, .7), (2700, 300, .28)), ((330, 80, 1), (820, 110, .5), (2300, 300, .12)), ((450, 90, 1), (900, 120, .6), (2500, 300, .16))
sobe = lambda dur, c=1.5: lambda t: min(1, t / dur) ** c
arco = lambda dur, c=.8: lambda t: math.sin(math.pi * min(1, t / dur)) ** c


def ranger(dur, ritmo, corpo, env, r):
    """Madeira que cede em trancos: cada tranco faz o tronco inteiro soar."""
    o = [0.0] * n_de(dur); t = 0.0
    while t < dur - .01:
        k, g = int(t * T), env(t) * r.uniform(.5, 1)
        for f, d, a in corpo:
            f *= r.uniform(.97, 1.03)
            for i in range(min(int(d * 5 * T), len(o) - k)):
                o[k + i] += g * a * math.exp(-i / T / d) * math.sin(TAU * f * i / T)
        t += r.uniform(.75, 1.3) / ritmo(t)
    return o


TRONCO = ((148, .02, 1), (331, .012, .8), (702, .007, .6), (1490, .004, .4))


# ------------------------------------------------------------------ slime: alguém ainda fala lá dentro
def _lodo(dur, r, quantas, env=lambda t: 1.0):
    return misturar(dur, (bolhas(dur, quantas, r, (110, 520), env), 1, 0), (turvo(ar(dur, lambda t: 340 + 160 * math.sin(TAU * 5 * t), env, r, .5), r, .03, .1), .55, 0))


def slime_presenca(k):
    r = random.Random(500 + k); voz = garganta(.7, lambda t: 92 - 14 * t, vogal(UU, OO, .7), arco(.7), r, .3, .1); import sombrio
    return firme(misturar(1.0, (_lodo(.9, r, 7), .8, 0), (sombrio.abafar(voz, .10), .5, .12)), 1.2)


def slime_aviso(k):
    r = random.Random(510 + k); return firme(misturar(.62, (ar(.46, lambda t: 240 + 1100 * (t / .46) ** 2, sobe(.44), r, .3), .7, 0), (bolhas(.46, 14, r, (160, 700), sobe(.44)), .8, 0), (grave(48, 95, .46, .5, 1.6, .25), .4, 0)), 1.3)


def slime_bote(k):
    r = random.Random(520 + k); return sala(firme(misturar(.6, (ar(.08, lambda t: 3200 - 24000 * t, forma(.002, .02), r, .8), .8, 0), (grave(190, 66, .3, .06, 2, .03), .9, 0), (_lodo(.5, r, 9, forma(.01, .16)), .7, .03)), 1.5), .35, .2)


def slime_dor(k):
    r = random.Random(530 + k); voz = garganta(.26, lambda t: 170 - 220 * t, vogal(OO, UU, .26), forma(.01, .08), r, .5, .2); import sombrio
    return firme(misturar(.5, (ar(.1, lambda t: 2300 - 15000 * t, forma(.001, .025), r, .6), .8, 0), (bolhas(.4, 9, r, (260, 1100), forma(.01, .12)), .8, .01), (sombrio.abafar(voz, .22), .6, .02)), 1.4)


def slime_morte(k):
    r = random.Random(540 + k); voz = garganta(1.0, lambda t: 118 * math.exp(-t * .9), vogal(AA, UU, .9), arco(1.0, .6), r, .5, .3); import sombrio
    return sala(firme(misturar(1.6, (grave(130, 44, .5, .13, 2), .8, 0), (ar(.5, lambda t: 2600 * math.exp(-t / .08) + 260, forma(.003, .11), r, .7), .8, 0), (_lodo(1.5, r, 24, lambda t: math.exp(-t / .6)), .8, .05), (sombrio.abafar(voz, .16), .62, .15)), 1.4), .8, .25)


# ------------------------------------------------------------------ fungo: um pulmão que ninguém devia pisar
def fungo_presenca(k):
    r = random.Random(550 + k); return firme(misturar(1.9, (ar(.85, lambda t: 420 + 260 * t, arco(.85, 1.4), r, .35), .7, 0), (ar(.95, lambda t: 300 - 110 * t, arco(.95, 1.2), r, .3), .8, .9), (garganta(.9, lambda t: 44, vogal(FUNDO, FUNDO, 1), arco(.9), r, .6, .4), .4, .92)), 1.1)


def fungo_aviso(k):
    r = random.Random(560 + k); d = .78; return firme(misturar(.86, (ar(d, lambda t: 260 + 1700 * (t / d) ** 2, sobe(d, 1.2), r, .22), .9, 0), (ranger(d, lambda t: 14 + 60 * t, ((420, .012, 1), (930, .007, .7)), sobe(d), r), .45, 0), (garganta(d, lambda t: 70 + 90 * t * t, vogal(UU, AA, d), sobe(d, 2), r, .4, .5), .4, 0)), 1.3)


def fungo_estouro(k):
    r = random.Random(570 + k); return sala(firme(misturar(1.2, (grave(160, 50, .4, .1, 2.2, .04), 1, 0), (ar(1.0, lambda t: 3800 * math.exp(-t / .3) + 700, forma(.006, .24), r, .7), .85, 0), (turvo(ar(1.1, lambda t: 5200, forma(.05, .35), r, 1), r, .012, .2), .3, .04), (estalos(.5, 12, r, (400, 1600)), .4, .02)), 1.6), .5, .2)


def fungo_dor(k):
    r = random.Random(580 + k); return firme(misturar(.45, (grave(210, 90, .15, .03, 2, .02), .8, 0), (garganta(.3, lambda t: 260 - 330 * t, vogal(RANGE, UU, .3), forma(.008, .09), r, .5, .8), .7, .01), (ar(.3, lambda t: 1500, forma(.01, .07), r, .5), .5, .02)), 1.4)


def fungo_morte(k):
    r = random.Random(590 + k); d = 1.7; return sala(firme(misturar(1.9, (ar(d, lambda t: 1900 * math.exp(-t / .7) + 200, forma(.03, .55), r, .25), .9, 0), (garganta(d, lambda t: 150 * math.exp(-t * .85), vogal(AA, UU, 1.4), forma(.04, .55), r, .7, 1.0), .6, .05), (ranger(1.3, lambda t: 34 - 20 * t, ((420, .012, 1), (930, .007, .7)), lambda t: 1 - t / 1.4, r), .4, .2)), 1.3), .7, .25)


# ------------------------------------------------------------------ troll: o chão ouve antes de você
def troll_presenca(k):
    r = random.Random(600 + k); return sala(firme(misturar(1.7, (peito(garganta(1.5, lambda t: 41 + 6 * math.sin(math.pi * t / 1.5), vogal(FUNDO, FUNDO, 1), arco(1.5), r, .45, .25, quebra=.4)), .9, 0), (ar(1.4, lambda t: 380, arco(1.4, 1.5), r, .5), .4, .1)), 1.4), .5, .2)


def troll_aviso(k):
    r = random.Random(610 + k); d = .95; return sala(firme(misturar(1.0, (peito(garganta(d, lambda t: 44 + 34 * (t / d) ** 2, vogal(FUNDO, RUGE, d), sobe(d, 1.1), r, .4, .3, 24, .3)), 1, 0), (ar(.5, lambda t: 500 + 900 * t, arco(.5), r, .3), .5, 0)), 1.7), .4, .2)


def troll_golpe(k):
    r = random.Random(620 + k); return sala(firme(misturar(1.5, (peito(garganta(.75, lambda t: 96 * math.exp(-t * .8), vogal(RUGE, FUNDO, .8), forma(.02, .26), r, .55, .5, 31, .35)), 1, 0), (ar(.22, lambda t: 300 + 5000 * t, arco(.2, 2), r, .5), .5, 0), (grave(120, 30, 1.0, .22, 3, .06), 1.15, .04), (estalos(1.0, 26, r, (160, 1100), lambda t: math.exp(-t / .35)), .5, .06)), 1.9), .9, .28)


def troll_dor(k):
    r = random.Random(630 + k); return sala(firme(misturar(.7, (peito(garganta(.5, lambda t: (84 + 14 * k) * math.exp(-t * 1.3), vogal(RUGE, FUNDO, .4), forma(.015, .15), r, .6, .5, 27, .3)), 1, 0), (grave(150, 60, .2, .04), .5, 0)), 1.7), .4, .2)


def troll_morte(k):
    r = random.Random(640 + k); d = 1.9; return sala(firme(misturar(3.4, (peito(garganta(d, lambda t: 104 * math.exp(-t * .62) + 5 * math.sin(TAU * 5 * t), vogal(RUGE, FUNDO, 1.7), forma(.05, .85), r, .65, .5, 22, .4)), 1, 0), (grave(95, 26, 1.2, .28, 3, .08), 1.2, 1.55), (estalos(1.6, 60, r, (120, 900), lambda t: math.exp(-t / .6)), .6, 1.6), (ar(1.4, lambda t: 300, forma(.05, .5), r, .8), .5, 1.6)), 1.8), 1.3, .32)


def passo_pesado(k):
    r = random.Random(650 + k); return sala(firme(misturar(.6, (grave(86 - 6 * k, 32, .4, .08, 2.4, .04), 1, 0), (estalos(.3, 8, r, (140, 800), lambda t: math.exp(-t / .1)), .35, .01), (ar(.25, lambda t: 240, forma(.01, .06), r, .7), .4, 0)), 1.4), .5, .25)


# ------------------------------------------------------------------ enraizado: madeira com memória de gente
def raiz_presenca(k):
    r = random.Random(660 + k); d = 1.8; return sala(firme(misturar(1.9, (ranger(d, lambda t: 11 + 9 * math.sin(TAU * .5 * t + k), TRONCO, arco(d), r), .9, 0), (garganta(d, lambda t: 58, vogal(UU, OO, d), arco(d, 2), r, .3, .7), .3, 0)), 1.2), .9, .3)


def raiz_aviso(k):
    r = random.Random(670 + k); d = .92; return sala(firme(misturar(1.0, (ranger(d, lambda t: 14 + 95 * (t / d) ** 2, TRONCO, sobe(d, .8), r), 1, 0), (garganta(d, lambda t: 62 + 40 * t, vogal(UU, AA, d), sobe(d, 1.6), r, .4, .6), .5, 0), (turvo(ar(d, lambda t: 4200, sobe(d, 1.6), r, 1), r, .02, .1), .25, 0)), 1.5), .5, .25)


def raiz_golpe(k):
    r = random.Random(680 + k); return sala(firme(misturar(.95, (ar(.2, lambda t: 700 + 9000 * t, arco(.19, 2), r, .35), .8, 0), (ranger(.12, lambda t: 160, ((210, .03, 1), (620, .016, .9), (1700, .008, .8)), lambda t: 1, r), 1, .1), (grave(140, 44, .5, .1, 2.4), .9, .1), (turvo(ar(.6, lambda t: 4600, forma(.02, .17), r, 1), r, .014, .1), .4, .12), (garganta(.5, lambda t: 88 - 50 * t, vogal(AA, UU, .5), forma(.02, .16), r, .5, .8), .5, .04)), 1.7), .7, .28)


def raiz_dor(k):
    r = random.Random(690 + k); return sala(firme(misturar(.6, (ranger(.09, lambda t: 210, ((260, .02, 1), (880, .01, .9), (2300, .005, .8)), lambda t: 1 - t * 6, r), 1, 0), (garganta(.4, lambda t: 104 - 90 * t, vogal(AA, UU, .4), forma(.02, .12), r, .5, .9), .55, .02), (estalos(.4, 10, r, (700, 3000)), .4, .02)), 1.5), .4, .22)


def raiz_morte(k):
    r = random.Random(700 + k); d = 1.6; return sala(firme(misturar(3.2, (ranger(d, lambda t: 9 + 60 * (t / d) ** 3, TRONCO, sobe(d, .4), r), 1, 0), (garganta(d, lambda t: 92 - 28 * t, vogal(AA, UU, d), arco(d), r, .5, .9), .6, .1), (grave(110, 30, 1.0, .24, 3, .06), 1.2, d - .02), (estalos(1.5, 70, r, (300, 2600), lambda t: math.exp(-t / .5)), .75, d), (turvo(ar(1.4, lambda t: 3600, forma(.02, .5), r, 1), r, .02, .15), .45, d)), 1.7), 1.1, .3)


# ------------------------------------------------------------------ lobisomem: homem por baixo do bicho
def lobo_presenca(k):
    r = random.Random(710 + k); return firme(misturar(1.5, (peito(garganta(1.35, lambda t: 74 + 8 * math.sin(TAU * .8 * t), vogal(FUNDO, FERA, 2.4), arco(1.35), r, .5, .5, 29, .35), .8), .9, 0), (ar(.5, lambda t: 1300, arco(.5, 2), r, .45), .3, .9)), 1.4)


def lobo_aviso(k):
    r = random.Random(720 + k); d = .46; return firme(misturar(.5, (peito(garganta(d, lambda t: 88 + 70 * (t / d) ** 2, vogal(FUNDO, FERA, d), sobe(d, .7), r, .5, .6, 38, .3), .8), 1, 0), (ar(d, lambda t: 2300, sobe(d, 2), r, .5), .3, 0)), 1.8)


def lobo_bote(k):
    r = random.Random(730 + k); return sala(firme(misturar(.7, (garganta(.36, lambda t: 230 * math.exp(-t * 2.6), vogal(FERA, FUNDO, .36), forma(.008, .11), r, .6, .7, 46, .3), 1, 0), (ar(.24, lambda t: 900 + 9000 * t, arco(.22, 2), r, .3), .6, .05), (estalos(.05, 5, r, (1400, 3600)), .6, .2), (grave(150, 70, .2, .04), .5, .2)), 1.9), .4, .22)


def lobo_uivo(k):
    """Sobe, segura e se quebra no fim, onde o homem aparece."""
    r = random.Random(740 + k); d = 2.7; tom = lambda t: 214 + 210 * min(1, t / .55) ** .7 - 90 * max(0, (t - 1.7)) ** 1.4 + (4 + 5 * t) * math.sin(TAU * 5.2 * t)
    return sala(firme(misturar(d + .1, (garganta(d, tom, vogal(UU, OO, 1.2), lambda t: min(1, t / .25) * (1 if t < 2.0 else max(0, 1 - (t - 2.0) / .7)), r, .10, .12), 1, 0), (garganta(.8, lambda t: 118 - 40 * t, vogal(OO, UU, .8), arco(.8), r, .7, .7), .3, 1.95)), 1.3), 2.0, .5)


def lobo_dor(k):
    r = random.Random(750 + k); return sala(firme(misturar(.6, (garganta(.34, lambda t: (560 + 60 * k) * math.exp(-t * 2.4), vogal(AA, UU, .34), forma(.008, .1), r, .25, .3), .9, 0), (garganta(.4, lambda t: 110, vogal(FERA, FUNDO, .4), forma(.02, .1), r, .6, .6, 36), .6, .08)), 1.5), .4, .2)


def lobo_morte(k):
    r = random.Random(760 + k); return sala(firme(misturar(2.5, (garganta(.7, lambda t: 470 * math.exp(-t * 1.3), vogal(AA, UU, .7), forma(.01, .3), r, .3, .3), .9, 0), (garganta(.55, lambda t: 300 - 160 * t, vogal(UU, UU, 1), arco(.55), r, .3, .4), .6, .75), (garganta(1.1, lambda t: 96 * math.exp(-t * .7), vogal(OO, UU, 1), forma(.05, .4), r, .8, 1.1), .7, 1.15), (grave(100, 40, .5, .12), .7, 1.5)), 1.4), 1.0, .3)


# ------------------------------------------------------------------ mulher fantasma: quase sem ar, e perto demais
def _mulher(dur, tom, a, b, env, r, ar_=1.3):
    v = garganta(dur, tom, vogal(a, b, dur), env, r, .12, ar_); w = garganta(dur, lambda t: tom(t) * 1.012 + 1.5, vogal(a, b, dur), env, r, .12, ar_)
    return [x + .7 * y for x, y in zip(v, w)]


def fantasma_presenca(k):
    """Duas notas que não combinam, de boca fechada."""
    r = random.Random(770 + k); a, b = ((293.7, 277.2), (261.6, 246.9), (311.1, 293.7))[k]; return sala(firme(misturar(2.3, (_mulher(1.0, lambda t: a + 3 * math.sin(TAU * 4.6 * t), UU, UU, arco(1.0, .7), r, .5), .8, 0), (_mulher(1.25, lambda t: b - 9 * t + 4 * math.sin(TAU * 4.4 * t), UU, OO, arco(1.25, .7), r, .6), .8, 1.0)), 1.0), 1.9, .75, .3)


def fantasma_aviso(k):
    """O ar é puxado para dentro, e ela some."""
    r = random.Random(780 + k); return firme(misturar(.95, (ao_contrario(sala(_mulher(.35, lambda t: 330, AA, UU, forma(.01, .1), r), .45, .8)), 1, 0), (ar(.8, lambda t: 700 + 2600 * (t / .8) ** 2, sobe(.8, 2.2), r, .25), .7, 0)), 1.4)


def fantasma_grito(k):
    r = random.Random(790 + k); return sala(firme(misturar(1.0, (_mulher(.8, lambda t: (470 + 40 * k) + 190 * math.sin(math.pi * min(1, t / .5)) + 16 * math.sin(TAU * 27 * t), AA, OO, lambda t: min(1, t / .03) * math.exp(-t / .3), r, 2.2), 1, 0), (ar(.7, lambda t: 3300 - 2500 * t, forma(.01, .2), r, .35), .7, 0), (grave(90, 40, .5, .12), .6, 0)), 1.7), 1.5, .5)


def fantasma_dor(k):
    r = random.Random(800 + k); return sala(firme(misturar(.7, (_mulher(.2, lambda t: 390 - 500 * t, AA, UU, forma(.005, .06), r, 2), 1, 0), (_mulher(.25, lambda t: 320 - 300 * t, OO, UU, forma(.01, .07), r, 2.4), .7, .24)), 1.4), 1.2, .5)


def fantasma_morte(k):
    r = random.Random(810 + k); notas = ((523, 0), (415, .12), (349, .25)); return sala(firme(misturar(2.9, *((_mulher(2.4, lambda t, f=f: f * math.exp(-t * .34) + 5 * math.sin(TAU * 5 * t), AA, UU, forma(.12, .75), r, 1.5), .6, t0) for f, t0 in notas), (ar(2.4, lambda t: 2600 * math.exp(-t / .9) + 300, forma(.2, .7), r, .3), .6, 0)), 1.2), 2.4, .6, .35)


# nome no jogo -> (função, variações, volume)
SONS = {
    "SlimeMurmur": (slime_presenca, 3, .34), "SlimeWarn": (slime_aviso, 2, .5), "SlimeLeap": (slime_bote, 3, .62), "SlimeVoice": (slime_dor, 3, .55), "SlimeDeath": (slime_morte, 2, .68),
    "FungusMurmur": (fungo_presenca, 2, .3), "FungusWarn": (fungo_aviso, 2, .55), "FungusBurst": (fungo_estouro, 3, .74), "FungusVoice": (fungo_dor, 3, .55), "FungusDeath": (fungo_morte, 1, .66),
    "TrollMurmur": (troll_presenca, 3, .5), "TrollWarn": (troll_aviso, 2, .74), "TrollStrike": (troll_golpe, 3, .92), "TrollVoice": (troll_dor, 3, .74), "TrollDeath": (troll_morte, 1, .92), "HeavyStep": (passo_pesado, 4, .46),
    "RootMurmur": (raiz_presenca, 3, .42), "RootWarn": (raiz_aviso, 2, .66), "RootStrike": (raiz_golpe, 3, .8), "RootVoice": (raiz_dor, 3, .66), "RootDeath": (raiz_morte, 1, .86),
    "WolfMurmur": (lobo_presenca, 3, .44), "WolfWarn": (lobo_aviso, 3, .66), "WolfBite": (lobo_bote, 3, .76), "WolfHowl": (lobo_uivo, 2, .66), "WolfVoice": (lobo_dor, 3, .62), "WolfDeath": (lobo_morte, 1, .74),
    "GhostMurmur": (fantasma_presenca, 3, .36), "GhostWarn": (fantasma_aviso, 2, .6), "GhostCry": (fantasma_grito, 3, .6), "GhostVoice": (fantasma_dor, 3, .54), "GhostDeath": (fantasma_morte, 1, .64),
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
