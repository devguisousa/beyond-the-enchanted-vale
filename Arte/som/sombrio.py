"""Os sons que incomodam: noite alta, sussurros, passos atrás, caixinha de música. Quase todos gerados por código.

São baixos, distantes e raros. O medo vem de não ter certeza de ter ouvido, e não de susto.
"""
import math
import random

import preparar as p

T = p.TAXA


def abafar(s, corte):
    """Tira os agudos, como som que vem de longe ou de trás de uma parede."""
    o, y, z = [], 0.0, 0.0
    for v in s:
        y += corte * (v - y); z += corte * (y - z); o.append(z)
    return o


def eco(s, cauda=1.6, forca=.55):
    """Sala vazia: quatro atrasos desencontrados que se realimentam."""
    n = len(s) + int(cauda * T); seco = s + [0.0] * (n - len(s)); o = [v * .7 for v in seco]
    for atraso, g in ((.0297, .80), (.0371, .77), (.0411, .75), (.0437, .73)):
        d = int(atraso * T); linha = [0.0] * n
        for i in range(n):
            linha[i] = seco[i] + (linha[i - d] * g if i >= d else 0)
            o[i] += linha[i] * forca * .25
    return o


def afinar(s, fator):
    """Mais grave e mais lento, ou o contrário."""
    n = int(len(s) / fator); return [s[min(len(s) - 1, int(i * fator))] for i in range(n)]


def madrugada():
    """Noite alta: não há melodia. Graves que quase não se movem e um agudo que vem e vai, em laço de 48 s."""
    r = random.Random(13); dur = 50; n = dur * T; ar = p.ruido_filtrado(dur, .012, r); pico = max(abs(v) for v in ar); s = []
    vozes = [(55, .30, .031, 0), (55.35, .26, .023, 1), (82.1, .14, .041, 2), (58.3, .16, .017, 4), (116.8, .05, .053, 3)]  # a segunda menor, lá e lá sustenido, nunca assenta
    for i in range(n):
        t = i / T; v = sum(a * (.55 + .45 * math.sin(2 * math.pi * q * t + f)) * math.sin(2 * math.pi * h * t + 1.5 * math.sin(2 * math.pi * q * 1.7 * t)) for h, a, q, f in vozes)
        agudo = max(0, math.sin(2 * math.pi * t / 25 - 1.2)) ** 3 * .035 * math.sin(2 * math.pi * (1244.5 + 5 * math.sin(2 * math.pi * .31 * t)) * t); s.append(v + ar[i] / pico * .30 + agudo)
    return p.em_volta(s, 2)


def sussurro(sem, silabas):
    """Voz sem voz: ar moldado em sílabas. Dá para achar que é uma frase, mas não é."""
    r = random.Random(sem); s = []
    for _ in range(silabas):
        d = r.uniform(.09, .24); f1, f2 = r.uniform(500, 900), r.uniform(1500, 2900); q1 = q2 = w1 = w2 = 0.0; n = int(d * T)
        for i in range(n):
            x = r.uniform(-1, 1); e = math.sin(math.pi * i / n) ** .7
            for k, f in ((0, f1), (1, f2)):                             # dois formantes: filtros que ressoam
                c = 2 * math.sin(math.pi * f / T)
                if k == 0:
                    w1 += c * q1; q1 += c * (x - w1 - .12 * q1); a = q1
                else:
                    w2 += c * q2; q2 += c * (x - w2 - .10 * q2); g = q2
            s.append(e * (a * .5 + g * .35))
        s += [0.0] * int(r.uniform(.02, .16) * T)
    return eco(abafar(s, .55), 1.2, .6)


CANTIGA = ((0, 659.3), (.42, 587.3), (.84, 659.3), (1.26, 784.0), (1.9, 740.0), (2.5, 587.3), (3.1, 622.3))


def caixinha():
    """Caixinha de música quase sem corda: desafina e atrasa a cada nota, e para antes de terminar."""
    partes, atraso = [], 0.0
    for i, (t, f) in enumerate(CANTIGA):
        atraso += i * .035; partes.append((t + atraso, [v * (.9 - i * .06) for v in p.sino(f * (1 - i * .004), 1.6)]))
    return eco(abafar(p.somar(partes, 6.4), .5), 1.8, .7)


def coracao():
    """Duas batidas surdas."""
    def batida(f, g):
        n = int(.28 * T); fase = 0.0; o = []
        for i in range(n):
            u = i / n; fase += 2 * math.pi * (f * (1 - .45 * u)) / T; o.append(g * math.sin(fase) * math.exp(-u * 5) * min(1, i / 120))
        return o
    return p.somar([(0, batida(62, 1)), (.27, batida(52, .75))], .8)


def sino_longe():
    return eco(abafar([a + b * .6 for a, b in zip(p.sino(196, 4.5), p.sino(207.6, 4.5))], .16), 2.5, .8)


def de_longe(origem, arquivo, maximo, corte, fator=1.0, cauda=1.8):
    return eco(abafar(afinar(p.aparar(p.ler(f"{origem}/{arquivo}"), maximo), fator), corte), cauda, .7)


def passos_atras(origem):
    """Três passos na grama que não são seus, e param quando você para para ouvir."""
    A = [p.aparar(p.ler(f"{origem}/foot/Fantozzi-footsteps/ogg/Fantozzi-Sand{k}.ogg"), .4) for k in ("L1", "R1", "L2")]; return abafar(p.somar([(0, A[0]), (.62, A[1]), (1.31, A[2])], 2), .30)


def todos(origem):
    """Nome -> (som, volume)."""
    return {
        "Whisper_1": (sussurro(21, 5), .34), "Whisper_2": (sussurro(34, 7), .32), "Whisper_3": (sussurro(55, 4), .34), "MusicBox_1": (caixinha(), .34), "Heartbeat_1": (coracao(), .7), "FarBell_1": (sino_longe(), .4),
        "FarCreak_1": (de_longe(origem, "ken/OGG/creak1.ogg", 1.5, .18, .62), .5), "FarCreak_2": (de_longe(origem, "ken/OGG/doorOpen_2.ogg", 1.5, .15, .55), .5), "FarCry_1": (de_longe(origem, "cre/howl.ogg", 3, .13, .6), .42), "FarCry_2": (de_longe(origem, "cre/scream_02.ogg", 2.5, .10, .5), .36),
        "Breath_1": (abafar(afinar(p.aparar(p.ler(f"{origem}/cre/breath.ogg"), 2.5), .75), .35), .4), "StepsBehind_1": (passos_atras(origem), .42), "Deep_1": (madrugada(), .55),
    }


def exportar(origem):
    for n, (s, v) in todos(origem).items():
        p.gravar(n, s, v)
