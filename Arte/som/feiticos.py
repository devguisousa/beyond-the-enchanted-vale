"""O som de cada feitiço, todo gerado por código, em camadas.

Quatro partes em quase todos: um grave que dá peso, o corpo do elemento, um detalhe agudo e o eco de sala.
Arcano soa como vidro e sussurro; fogo, como fornalha e estalos; água, como onda e bolhas.
Uso: python3 feiticos.py, ou junto com os outros, por preparar.py.
"""
import math
import random

import preparar as p

T, TAU = p.TAXA, 2 * math.pi


# ------------------------------------------------------------------ peças
def n_de(dur):
    return int(dur * T)


def forma(ataque, queda, curva=1.0):
    """Envelope: sobe em `ataque` segundos e some com meia-vida ligada a `queda`."""
    return lambda t: min(1.0, t / max(ataque, 1e-4)) ** curva * math.exp(-max(0.0, t - ataque) / queda)


def ar(dur, corte, env, r, ressoa=.9, modo="banda"):
    """Ruído por um filtro que se move: vento, labareda, espuma. `corte` recebe o tempo e devolve a frequência."""
    baixo = banda = 0.0; o = []; f = 0.0
    for i in range(n_de(dur)):
        t = i / T
        if i % 16 == 0:
            f = 2 * math.sin(math.pi * min(9000.0, max(30.0, corte(t))) / T)
        x = r.uniform(-1, 1); baixo += f * banda; alto = x - baixo - ressoa * banda; banda += f * alto
        o.append((banda if modo == "banda" else baixo if modo == "baixo" else alto) * env(t))
    return o


def grave(f0, f1, dur, queda, peso=1.6, desce=.05):
    """Pancada surda: o tom despenca e satura um pouco, para se ouvir também em caixa pequena."""
    fase = 0.0; o = []
    for i in range(n_de(dur)):
        t = i / T; fase += TAU * (f1 + (f0 - f1) * math.exp(-t / desce)) / T; o.append(math.tanh(peso * math.sin(fase)) * min(1, i / 60) * math.exp(-t / queda))
    return o


def fm(freq, razao, indice, dur, env):
    """Tom com outro dentro. Razão quebrada dá metal e vidro; índice alto, rugido."""
    a = b = 0.0; o = []
    for i in range(n_de(dur)):
        t = i / T; f = freq(t); b += TAU * f * razao / T; a += TAU * f / T; o.append(math.sin(a + indice(t) * math.sin(b)) * env(t))
    return o


def estalos(dur, quantos, r, corpo=(900, 4200), env=lambda t: 1.0):
    """Lenha e pedra: cada estalo é um golpe seco com o próprio tom."""
    o = [0.0] * n_de(dur)
    for _ in range(quantos):
        t = r.uniform(0, dur * .96); k = int(t * T); f = r.uniform(*corpo); g = r.uniform(.15, 1) ** 2 * env(t); d = r.uniform(.002, .011); q = r.uniform(0, TAU)
        for i in range(min(int(d * 6 * T), len(o) - k)):
            o[k + i] += g * math.exp(-i / T / d) * (math.sin(q + TAU * f * i / T) * .6 + r.uniform(-1, 1) * .5)
    return o


def bolhas(dur, quantas, r, tons=(260, 1300), env=lambda t: 1.0):
    """Bolha de verdade sobe de tom enquanto some."""
    o = [0.0] * n_de(dur)
    for _ in range(quantas):
        t = r.uniform(0, dur * .92); k = int(t * T); f = r.uniform(*tons); d = r.uniform(.012, .05) * (700 / f) ** .5; g = r.uniform(.25, 1) * env(t); fase = 0.0
        for i in range(min(int(d * 5 * T), len(o) - k)):
            u = i / T; fase += TAU * f * (1 + 2.2 * u / d * .22) / T; o[k + i] += g * math.sin(fase) * math.exp(-u / d) * min(1, i / 40)
    return o


def vidro(dur, quantos, r, tons=(1500, 6200), env=lambda t: 1.0):
    """Estilhaço: parciais tortas, nenhuma afinada com a outra."""
    o = [0.0] * n_de(dur)
    for _ in range(quantos):
        t = r.uniform(0, dur * .5) ** 1.4; k = int(t * T); f = r.uniform(*tons); d = r.uniform(.03, .16); g = r.uniform(.2, 1) * env(t)
        for i in range(min(int(d * 5 * T), len(o) - k)):
            u = i / T; o[k + i] += g * math.exp(-u / d) * (math.sin(TAU * f * u) + .5 * math.sin(TAU * f * 1.47 * u) + .3 * math.sin(TAU * f * 2.09 * u)) * .5
    return o


def turvo(s, r, passo=.018, fundo=.35):
    """Volume que treme sem ritmo, como chama."""
    o, a, b, k = [], 1.0, 1.0, int(passo * T)
    for i, v in enumerate(s):
        if i % k == 0:
            a, b = b, r.uniform(fundo, 1.0)
        o.append(v * (a + (b - a) * (i % k) / k))
    return o


def sala(s, cauda=.9, forca=.3, brilho=.45):
    """Eco de caverna: quatro linhas que se realimentam e perdem o agudo a cada volta, e duas que as embaralham."""
    n = len(s) + n_de(cauda); seco = s + [0.0] * (n - len(s)); molhado = [0.0] * n
    for atraso in (.0311, .0373, .0419, .0467):
        d = int(atraso * T); g = 10 ** (-3 * atraso / max(.2, cauda)); linha = [0.0] * n; y = 0.0
        for i in range(n):
            if i >= d:
                y += brilho * (linha[i - d] - y)
            linha[i] = seco[i] + y * g; molhado[i] += y * .5
    for atraso, g in ((.0051, .6), (.0017, .6)):
        d = int(atraso * T); fila = [0.0] * n
        for i in range(n):
            v = fila[i - d] if i >= d else 0.0; e = molhado[i] + v * g; fila[i] = e; molhado[i] = v - g * e
    m = int(.12 * T)
    return [(a + b * forca) * min(1.0, (n - i) / m) for i, (a, b) in enumerate(zip(seco, molhado))]


def misturar(dur, *camadas):
    """Cada camada: (som, volume, começo em segundos). O volume vale para o pico dela."""
    o = [0.0] * n_de(dur)
    for s, g, t in camadas:
        pico = max(1e-6, max(abs(v) for v in s)); k = int(t * T)
        for i in range(min(len(s), len(o) - k)):
            o[k + i] += s[i] / pico * g
    return o


def firme(s, forca=1.5):
    """Tira o que não se ouve lá embaixo e junta as camadas em um golpe só."""
    x0 = y = 0.0; o = []
    for v in s:
        y = .9965 * (y + v - x0); x0 = v; o.append(math.tanh(y * forca))
    return o


def ao_contrario(s):
    return s[::-1]


def murmurio(sem, dur):
    """Um fio de voz por baixo da magia, curto demais para se entender."""
    import sombrio
    s = sombrio.sussurro(sem, 3)[:n_de(dur)]; m = len(s); return [v * math.sin(math.pi * i / m) for i, v in enumerate(s)]


# ------------------------------------------------------------------ arcano
def dardo(k):
    r = random.Random(100 + k); alto = 1500 * (1 + .12 * k)
    risco = fm(lambda t: 220 + alto * math.exp(-t / .045), 1.41, lambda t: 3.2 * math.exp(-t / .09), .42, forma(.004, .085)); puxa = ao_contrario(ar(.09, lambda t: 2600 - 14000 * t, forma(.002, .03), r))
    s = misturar(.6, (puxa, .35, 0), (risco, .62, .07), (grave(170, 58, .3, .07), .8, .07), (ar(.4, lambda t: 3400 * math.exp(-t / .16) + 500, forma(.006, .1), r), .42, .07), (murmurio(60 + k, .5), .16, .1)); return sala(firme(s), .7, .34)


def rasgo(k):
    r = random.Random(120 + k)
    s = misturar(1.25, (grave(128 - 8 * k, 36, .95, .24, 2.2, .07), 1, 0), (vidro(1.0, 26, r), .42, 0), (fm(lambda t: 92 * math.exp(-t * .5), 1.93, lambda t: 7 * math.exp(-t / .22), .9, forma(.003, .2)), .5, 0), (ar(.8, lambda t: 5200 * math.exp(-t / .12) + 260, forma(.002, .16), r), .62, 0), (murmurio(70 + k, .9), .2, .22)); return sala(firme(s, 1.7), 1.3, .42)


def orbe(k):
    r = random.Random(140 + k)
    ronco = fm(lambda t: 61 + 26 * math.sin(math.pi * min(1, t / .8)), 1.007, lambda t: 5.5 + 2 * math.sin(TAU * 11 * t), 1.0, lambda t: math.sin(math.pi * min(1, t / 1.0)) ** .7)
    s = misturar(1.05, (ronco, .66, 0), (ar(1.0, lambda t: 260 + 1500 * math.sin(math.pi * min(1, t / .7)) ** 2, lambda t: math.sin(math.pi * min(1, t)) ** 1.2, r, .5), .6, 0), (grave(140, 44, .5, .14), .8, .02), (fm(lambda t: 622 - 90 * t, 2.76, lambda t: 1.5, .9, forma(.05, .3)), .13, .03), (murmurio(80 + k, .8), .2, .15)); return sala(firme(s), 1.0, .38)


def runas(k):
    """Meio segundo de chamado: as notas sobem fora de tom até a explosão, que tem o próprio som."""
    r = random.Random(160 + k); notas = [(fm(lambda t, f=f: f, 2.76, lambda t: 2.2 * math.exp(-t / .1), .6, forma(.003, .16)), .34, i * .085) for i, f in enumerate((311, 329.6, 440, 466.2, 622.3, 659.3))]
    s = misturar(.95, *notas, (ao_contrario(ar(.55, lambda t: 3000 - 4600 * t, forma(.004, .14), r)), .55, 0), (fm(lambda t: 48 + 60 * t, 1.5, lambda t: 3, .56, lambda t: (t / .56) ** 1.5), .6, 0), (murmurio(90 + k, .7), .24, .05)); return sala(firme(s), 1.0, .4)


def carga_arcana():
    """Zumbido que não assenta: dois tons quase iguais, um sino torto e ar girando. Em laço."""
    r = random.Random(5); dur = 2.6
    s = misturar(dur, (fm(lambda t: 73.4, 1.008, lambda t: 3.4 + 1.3 * math.sin(TAU * 2.5 * t), dur, lambda t: 1), .62, 0), (fm(lambda t: 110.5, 2.74, lambda t: 1.4 + .9 * math.sin(TAU * 1.25 * t), dur, lambda t: .6 + .4 * math.sin(TAU * 5 * t)), .26, 0), (ar(dur, lambda t: 1500 + 1100 * math.sin(TAU * 1.25 * t), lambda t: .5 + .5 * math.sin(TAU * 2.5 * t), r, .35), .34, 0), (murmurio(41, 1.1), .1, .5)); return p.em_volta(firme(s), .5)


def eclipse():
    """Um coração que acelera, um acorde que incha, um instante de nada, e o mundo cai (em 1,22 s)."""
    r = random.Random(2); cai = 1.22; bate = [(grave(74, 38, .3, .08, 2), .55 + .07 * i, t) for i, t in enumerate((0, .36, .64, .85, 1.0))]
    acorde = [(fm(lambda t, f=f: f * (1 + .05 * t), 1.003, lambda t: 1 + 3 * t, cai - .1, lambda t: (t / (cai - .1)) ** 2.2), .34, 0) for f in (110, 116.5, 155.6, 220.6)]
    s = misturar(3.0, *bate, *acorde, (ao_contrario(ar(cai - .1, lambda t: 6000 * math.exp(-t / .3) + 200, forma(.003, .3), r)), .5, 0), (grave(120, 27, 1.7, .5, 2.8, .12), 1.25, cai), (ar(1.6, lambda t: 5000 * math.exp(-t / .22) + 120, forma(.002, .36), r, .8), .9, cai), (vidro(1.4, 40, r, (900, 5200)), .36, cai + .02), (fm(lambda t: 55 * math.exp(-t * .3), 1.41, lambda t: 9 * math.exp(-t / .5), 1.6, forma(.004, .45)), .55, cai), (murmurio(97, 1.4), .24, cai + .5)); return sala(firme(s, 1.8), 1.8, .42)


# ------------------------------------------------------------------ fogo
def sopro(k):
    r = random.Random(200 + k); e = lambda t: min(1, t / .06) * (1 if t < .34 else math.exp(-(t - .34) / .17))
    s = misturar(1.05, (turvo(ar(1.0, lambda t: 380 + 900 * math.exp(-t / .3), e, r, .75), r, .016), 1, 0), (turvo(ar(1.0, lambda t: 2600 - 1200 * t, e, r, .9), r, .009, .2), .4, 0), (grave(96, 46, .5, .16, 2), .7, 0), (estalos(1.0, 34, r, env=lambda t: .4 + t), .42, .03)); return sala(firme(s, 1.6), .5, .2)


def explosao(k):
    r = random.Random(220 + k)
    s = misturar(1.55, (grave(150 - 10 * k, 38, .9, .2, 2.6, .06), 1.1, 0), (ar(1.2, lambda t: 6000 * math.exp(-t / .07) + 330, forma(.002, .15), r, .8), .95, 0), (turvo(ar(1.4, lambda t: 420 + 500 * math.exp(-t / .3), forma(.03, .42), r, .8), r), .62, .04), (estalos(1.4, 48, r, env=lambda t: math.exp(-t / .6)), .45, .06)); return sala(firme(s, 1.8), .9, .28)


def fenix(k):
    """O grito vem de dentro da labareda, e duas batidas de asa a empurram."""
    r = random.Random(240 + k); grito = fm(lambda t: (1180 + 320 * math.sin(math.pi * min(1, t / .34))) * (1 + .03 * math.sin(TAU * 31 * t)), .502, lambda t: 2.6 + 1.2 * math.sin(TAU * 47 * t), .5, lambda t: math.sin(math.pi * min(1, t / .5)) ** .8)
    asa = lambda t0: (ar(.3, lambda t: 240 + 900 * math.sin(math.pi * min(1, t / .3)), lambda t: math.sin(math.pi * min(1, t / .3)) ** 2, r, .7), .7, t0)
    s = misturar(1.1, (grito, .4, .05), asa(0), asa(.27), (turvo(ar(1.0, lambda t: 520 + 700 * math.exp(-t / .3), forma(.05, .3), r), r), .72, 0), (grave(110, 48, .5, .13), .7, 0), (estalos(1.0, 22, r), .3, .1)); return sala(firme(s, 1.5), .9, .34)


def muralha(k):
    r = random.Random(260 + k)
    s = misturar(3.4, (grave(92, 34, .9, .24, 2.4, .1), 1, .02), (ar(.8, lambda t: 200 + 2600 * math.exp(-((t - .12) / .12) ** 2), forma(.09, .2), r, .8), .95, 0), (turvo(ar(3.3, lambda t: 430 + 120 * math.sin(TAU * .9 * t), lambda t: min(1, t / .2) * (1 if t < 2 else math.exp(-(t - 2) / .5)), r, .8), r, .021), .46, .06), (estalos(3.2, 80, r, env=lambda t: 1 if t < 2 else .4), .4, .1)); return sala(firme(s, 1.6), .5, .18)


def meteoro_cai(k):
    r = random.Random(280 + k); fim = .40; sobe = lambda t: min(1, t / fim) ** 2
    s = misturar(.44, (ar(fim, lambda t: 2900 - 5600 * t, sobe, r, .45), .8, 0), (turvo(ar(fim, lambda t: 320, sobe, r), r, .012), .8, 0), (fm(lambda t: 760 - 1150 * t, 1.01, lambda t: 2, fim, sobe), .2, 0)); return firme(s, 1.4)


def meteoro_bate(k):
    r = random.Random(300 + k); pedras = [(estalos(.12, 7, r, (180, 900)), r.uniform(.3, .6), .16 + i * r.uniform(.07, .12)) for i in range(7)]
    s = misturar(1.9, (grave(132, 30, 1.3, .32, 3, .08), 1.2, 0), (ar(1.4, lambda t: 5200 * math.exp(-t / .08) + 210, forma(.002, .2), r, .8), 1, 0), *pedras, (turvo(ar(1.6, lambda t: 380, forma(.05, .4), r), r), .5, .05), (estalos(1.6, 36, r, env=lambda t: math.exp(-t / .6)), .34, .1)); return sala(firme(s, 1.9), 1.1, .3)


def carga_fogo():
    r = random.Random(7); dur = 2.6; s = misturar(dur, (turvo(ar(dur, lambda t: 360, lambda t: 1, r, .8), r, .02, .45), .8, 0), (fm(lambda t: 55, 1.004, lambda t: 2.6, dur, lambda t: .7 + .3 * math.sin(TAU * 7.5 * t)), .5, 0), (ar(dur, lambda t: 2400, lambda t: .35, r, .9), .16, 0), (estalos(dur, 46, r), .42, 0)); return p.em_volta(firme(s, 1.4), .5)


# ------------------------------------------------------------------ água
def lua(k):
    r = random.Random(320 + k); corte = lambda t: 700 + 3300 * math.exp(-((t - .1) / .07) ** 2)
    s = misturar(.75, (ar(.5, corte, lambda t: math.sin(math.pi * min(1, t / .34)) ** 1.3 if t < .34 else 0, r, .35), .9, 0), (ar(.6, lambda t: 1500 * math.exp(-t / .2) + 300, forma(.05, .11), r, .9), .6, .05), (grave(150, 62, .3, .07), .5, .04), (bolhas(.6, 16, r, (500, 1900)), .42, .1)); return sala(firme(s), .6, .3)


def onda(k):
    r = random.Random(340 + k)
    s = misturar(1.5, (grave(118 - 6 * k, 42, .7, .16, 2.2, .05), 1, 0), (ar(1.1, lambda t: 4800 * math.exp(-t / .1) + 380, forma(.003, .17), r, .95), .95, 0), (turvo(ar(1.3, lambda t: 2300 * math.exp(-t / .4) + 500, forma(.09, .27), r, 1.0), r, .03, .4), .5, .07), (bolhas(1.3, 34, r, (300, 1700), lambda t: math.exp(-t / .5)), .5, .12)); return sala(firme(s, 1.6), .9, .3)


def bolha(k):
    r = random.Random(360 + k); grande = fm(lambda t: 150 + 330 * min(1, t / .26) ** 1.6, 1.0, lambda t: .5, .42, lambda t: min(1, t / .02) * math.exp(-max(0, t - .16) / .07))
    s = misturar(.9, (grande, .95, 0), (bolhas(.8, 20, r, (240, 900)), .5, .08), (ar(.6, lambda t: 500 + 500 * t, lambda t: math.sin(math.pi * min(1, t / .6)), r, .5), .3, 0), (grave(90, 50, .3, .09), .4, 0)); return sala(firme(s), 1.1, .42)


def estouro(k):
    r = random.Random(380 + k); s = misturar(1.2, (ar(.03, lambda t: 5000, forma(.0005, .006), r, 1.2), .8, 0), (grave(230, 60, .3, .06, 2, .02), .9, .004), (ar(.9, lambda t: 5200 * math.exp(-t / .12) + 500, forma(.004, .13), r, .95), .85, .01), (bolhas(1.0, 30, r, (500, 2300), lambda t: math.exp(-t / .35)), .55, .05)); return sala(firme(s, 1.6), .8, .3)


def redemoinho(k):
    """Gira cada vez mais rápido e escoa pelo ralo, em 2,6 s."""
    r = random.Random(400 + k); giro = lambda t: math.sin(TAU * (1.5 * t + .75 * t * t)); e = lambda t: min(1, t / .25) * (1 if t < 2.2 else max(0, 1 - (t - 2.2) / .5))
    s = misturar(2.9, (ar(2.7, lambda t: 900 + 520 * giro(t), lambda t: e(t) * (.65 + .35 * giro(t)), r, .55), .9, 0), (ar(2.7, lambda t: 260 + 90 * giro(t), e, r, .8), .85, 0), (bolhas(2.7, 60, r, (130, 620), e), .55, 0), (fm(lambda t: 58 + 8 * giro(t), 1.5, lambda t: 2, 2.7, e), .42, 0)); return sala(firme(s, 1.5), .6, .22)


def leviata():
    """O fundo do lago responde: rugido de garganta cheia d'água, que sobe com o salto e desce com a queda."""
    r = random.Random(9); e = lambda t: math.sin(math.pi * min(1, t / 1.7)) ** .6
    voz = fm(lambda t: 62 + 46 * math.sin(math.pi * min(1, t / 1.5)) + 4 * math.sin(TAU * 6 * t), .5, lambda t: 7 + 3 * math.sin(TAU * 23 * t), 1.8, e); canto = fm(lambda t: 247 - 70 * t + 6 * math.sin(TAU * 5 * t), 1.01, lambda t: 1.6, 1.8, lambda t: e(t) ** 2)
    s = misturar(2.3, (voz, .95, 0), (canto, .24, .1), (turvo(ar(1.8, lambda t: 420 + 500 * math.sin(math.pi * min(1, t / 1.7)), e, r, .6), r, .014), .62, 0), (ar(1.5, lambda t: 1900 * math.exp(-t / .5) + 300, forma(.12, .35), r, 1), .6, .05), (grave(80, 30, 1.2, .35, 2), .8, 0), (bolhas(2.0, 40, r, (140, 700)), .36, .2)); return sala(firme(s, 1.7), 1.6, .42)


def carga_agua():
    r = random.Random(8); dur = 2.6; s = misturar(dur, (ar(dur, lambda t: 520 + 260 * math.sin(TAU * 1.25 * t), lambda t: .7 + .3 * math.sin(TAU * 1.25 * t), r, .5), .7, 0), (bolhas(dur, 52, r, (180, 900)), .5, 0), (fm(lambda t: 82.4, 1.5, lambda t: 1.2, dur, lambda t: .7 + .3 * math.sin(TAU * 2.5 * t)), .46, 0)); return p.em_volta(firme(s, 1.4), .5)


# ------------------------------------------------------------------ a carga fechou
def pronta_arcana():
    """A última runa acende: duas notas de vidro que não combinam, e o ar é puxado para dentro."""
    r = random.Random(21); s = misturar(.9, (ao_contrario(ar(.16, lambda t: 2600, forma(.004, .06), r)), .4, 0), *((fm(lambda t, f=f: f, 2.76, lambda t: 2.4 * math.exp(-t / .12), .7, forma(.002, q)), g, .13 + a) for f, q, g, a in ((622.3, .22, .42, 0), (932.3, .16, .3, .05), (311, .26, .4, 0))), (grave(90, 52, .3, .08), .6, .13)); return sala(firme(s), .8, .4)


def pronta_fogo():
    r = random.Random(22); s = misturar(.8, (ar(.6, lambda t: 260 + 2700 * math.exp(-((t - .09) / .07) ** 2), forma(.07, .13), r, .8), .95, 0), (grave(104, 44, .4, .11, 2.2), .9, .05), (estalos(.6, 20, r, env=lambda t: math.exp(-t / .3)), .5, .06)); return sala(firme(s, 1.5), .5, .25)


def pronta_agua():
    r = random.Random(23); gota = lambda f, a, g: (fm(lambda t: f * (1 + 1.1 * min(1, t / .07)), 1.0, lambda t: .4, .3, forma(.003, .05)), g, a)
    s = misturar(.8, gota(330, .02, .7), gota(494, .12, .5), gota(392, .2, .36), (ar(.5, lambda t: 700 + 1500 * math.exp(-((t - .1) / .08) ** 2), forma(.06, .1), r, .9), .5, 0), (grave(110, 60, .3, .08), .5, .03)); return sala(firme(s), .9, .4)


# nome do som no jogo -> (função, quantas variações, volume)
SONS = {
    "Cast": (dardo, 3, .55), "Impact": (rasgo, 3, .8), "CastOrb": (orbe, 2, .62), "CastRune": (runas, 2, .6), "Eclipse": (eclipse, 0, .95), "Charge": (carga_arcana, 0, .3),
    "CastFire": (sopro, 3, .66), "ImpactFire": (explosao, 3, .85), "CastBird": (fenix, 2, .62), "FireWall": (muralha, 2, .72), "MeteorFall": (meteoro_cai, 3, .42), "MeteorHit": (meteoro_bate, 3, .88), "ChargeFire": (carga_fogo, 0, .32),
    "CastWater": (lua, 3, .56), "ImpactWater": (onda, 3, .8), "CastBubble": (bolha, 2, .6), "BubblePop": (estouro, 2, .72), "Whirlpool": (redemoinho, 2, .66), "LeviathanRoar": (leviata, 0, .92), "ChargeWater": (carga_agua, 0, .32),
    "ReadyArcane": (pronta_arcana, 0, .5), "ReadyFire": (pronta_fogo, 0, .55), "ReadyWater": (pronta_agua, 0, .5),
}


def exportar(so=()):
    import glob, os
    for nome, (f, quantos, volume) in SONS.items():
        if so and nome not in so:
            continue
        for velho in glob.glob(f"{p.DESTINO}/Sfx/{nome}_*.wav"):
            if int(velho[:-4].rsplit("_", 1)[1]) > max(1, quantos):
                os.remove(velho); os.path.exists(velho + ".meta") and os.remove(velho + ".meta")
        for k in range(max(1, quantos)):
            p.gravar(f"{nome}_{k + 1}", f(k) if quantos else f(), volume)


if __name__ == "__main__":
    import sys
    exportar(sys.argv[1:])
