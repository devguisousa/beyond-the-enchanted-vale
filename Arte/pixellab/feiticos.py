"""Feitiços próprios de cada arma mágica: efeitos, livros, cajado e os movimentos do herói.

Cajado torto: magia arcana, já em efeitos.py (dardo, orbe, círculo e eclipse).
Grimório das brasas: sopro, ave de brasas, muralha de chamas e chuva de meteoros.
Grimório das marés: lua d'água, bolha que prende, redemoinho e o leviatã.
A magia arcana vem da oficina de efeitos do PixelLab. O fogo é desenhado em brasas.py, na mesma
língua dela. A água é simulada em fluidos.py e elementos.py, e o leviatã é desenhado com o motor de corpo.py.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import corpo as k  # noqa: E402
import corpo_efeitos as fx  # noqa: E402
import efeitos as ef  # noqa: E402
import golpes as g  # noqa: E402
from corpo import Cena, Escala, TAU  # noqa: E402

b, c = ef.b, ef.b.c
FOGO, AGUA = [c(x) for x in ef.BRASA], [c(x) for x in ef.TINTAS["agua"]]
LR = Image.FLIP_LEFT_RIGHT

# o que cada arma faz. Os nomes são os dos efeitos exportados
FEITICOS = {
    "cajado": {"toque": "dardo", "segurar": "orbe", "q": "circulo", "especial": "eclipse"},
    "grimorio": {"toque": "sopro", "segurar": "ave", "q": "muralha", "especial": "meteoro"},
    "grimorio_agua": {"toque": "lua", "segurar": "bolha", "q": "redemoinho", "especial": "leviata"},
}
# quadros por segundo, partes por direção, se repete, e a altura do ponto de apoio a partir da base (None: centro)
CLIPES = {
    "sopro": (20, 5, False, None), "ave": (16, 8, True, None), "muralha_nasce": (18, 1, False, 20), "muralha": (14, 1, True, 20), "muralha_apaga": (16, 1, False, 20), "meteoro": (18, 1, False, 26),
    "lua": (16, 8, True, None), "bolha": (12, 1, True, None), "bolha_estoura": (18, 1, False, None), "redemoinho_nasce": (18, 1, False, 68), "redemoinho": (14, 1, True, 68), "redemoinho_seca": (16, 1, False, 68), "leviata": (16, 1, False, 54),
}


# ------------------------------------------------------------------ efeitos
def em_volta(L, ax, ay, w, h):
    """Recoloca a âncora do original no centro de um quadro de w por h."""
    o = []
    for q in L:
        n = Image.new("RGBA", (w, h), (0, 0, 0, 0)); n.paste(q, (w // 2 - ax, h // 2 - ay)); o.append(n)
    return o


def oito(E, D, lado):
    """Oito direções no sentido do relógio, a partir de leste e sudeste, só com giros de 90 graus e espelho."""
    m = E[0].width; f = (m - lado) // 2; E, D = [[q.crop((f, f, m - f, m - f)) for q in x] for x in (E, D)]
    ND = ef.girar(D, ef.ANTI); return [q for d in (E, D, ef.girar(E, ef.HOR), ef.girar(D, LR), ef.girar(E, LR), ef.girar(ND, LR), ef.girar(E, ef.ANTI), ND) for q in d]


def novos():
    """Nome -> quadros, para entrar junto com os de efeitos.py."""
    import brasas as br, elementos as el, fluidos                     # importam a base: só na hora
    o = {"sopro": [q for v in ef.por_direcao(br.sopro(0), br.sopro(45), 0) for q in v], "ave": oito(br.fenix(0), br.fenix(45), 128), "lua": oito(el.lua(0), el.lua(45), 96), "eclipse": el.eclipse(), "leviata": leviata()}
    o["muralha_nasce"], o["muralha"], o["muralha_apaga"] = br.muralha("nasce", 5), br.muralha(), br.muralha("apaga", 6); o["meteoro"], o["gigante"] = br.meteoro(), br.meteoro(1.75, 25, 20, 320, 330, .55, 236, 9)
    o["redemoinho_nasce"], o["redemoinho"], o["redemoinho_seca"] = el.redemoinho(lambda i: .25 + .15 * i, 5), el.redemoinho(), el.redemoinho(lambda i: max(.12, 1 - .16 * i), 6); o["bolha"], o["bolha_estoura"] = el.bolha(), el.estouro()
    o["impacto_fogo"], o["impacto_agua"] = br.explosao(), [q for q in fluidos.explosao_agua() if q.getbbox()]
    o["clarao_fogo"], o["rastro_fogo"], o["clarao_agua"], o["rastro_agua"] = br.clarao(), br.rastro(), el.clarao(), el.rastro()
    a = lambda nome, w: [q for q in (q.crop((0, 0, w, w)) for q in ef.quadros(nome)) if q.getbbox()]; d = ef.quadros("lanca_arcana"); m = d[0].width // 2
    o["impacto"], o["clarao"], o["rastro"], o["dardo"] = em_volta(ef.quadros("impacto_magia"), 88, 88, 176, 176), a("clarao", 96), a("rastros", 32), oito([q.crop((0, 0, m, q.height)) for q in d], [q.crop((m, 0, m * 2, q.height)) for q in d], 96); 
    import grao                                                         # o grão de 2x2 vale para todo ataque de magia
    for n in ("dardo", "impacto", "clarao", "rastro"):
        o[n] = grao.engrossar(o[n], grao.ARCANO)
    for n in ("lua", "bolha_estoura", "redemoinho_nasce", "redemoinho", "redemoinho_seca", "impacto_agua", "clarao_agua", "rastro_agua"):
        o[n] = grao.engrossar(o[n], grao.MARE)
    for n in ("sopro", "ave", "muralha_nasce", "muralha", "muralha_apaga", "impacto_fogo", "clarao_fogo", "rastro_fogo"):
        o[n] = grao.engrossar(o[n], br.CARVAO + br.CHAMA)
    for n in ("meteoro", "gigante", "bolha"):                           # a sombra no chão e o vidro da bolha são transparentes
        o[n] = grao.engrossar(o[n], vidro=True)
    o["eclipse"] = grao.engrossar(o["eclipse"]); return o


# ------------------------------------------------------------------ o leviatã
MAR = Escala(("#a6eeff", "#4cc4ee", "#2388cf", "#155f9f", "#0d3f7a", "#0a2554"), "#050f26", "#8fe8ff")
VENTRE = Escala(("#e6fbff", "#a6eeff", "#5fd0f2", "#2f94d6", "#155f9f"), "#050f26")
PRESA = Escala(("#ffffff", "#dcfaff", "#8fb8d0"), "#071633")
GOELA = Escala(("#1f3f78", "#0a1c44", "#050d22"), "#071633")
LUME = Escala(("#fff7c8", "#ffcf74"), "#071633")
CHAO = 169


def caminho(s):
    """Salto em arco: sai da água à esquerda e mergulha à direita."""
    return 98 + 124 * s + 8 * math.sin(s * math.pi * 2), 196 - 150 * math.sin(min(1, max(0, s)) * math.pi) ** .8


def leviata(n=29):
    import fluidos
    import grao                                                         # só a água engrossa: a serpente tem o traço das criaturas
    J = [grao.engrossar(fluidos.explosao_agua(n, 16, 208, t, 5, 130), grao.MARE) for t in (.85, 1.3)]; L = []
    for i in range(n):
        t = Cena(320, 224, CHAO); u = i / 19; cab = -.02 + 1.12 * (u / .62) ** 1.15; fim = cab - .78; S = [fim + (cab - fim) * j / 13 for j in range(14)]; P = [(*caminho(min(1.04, max(-.02, s))), s) for s in S]; vivo = fim < 1
        if vivo:
            R = lambda j: 2 + 15 * math.sin(min(1, (j + 1) / 9) * math.pi / 2) - (2.5 if j > 11 else 0); onda = lambda j: 2.6 * math.sin(j * 1.1 - u * 14); corpo = [(x + onda(j) * .6, y + onda(j) * .5, R(j)) for j, (x, y, _) in enumerate(P)]
            for j in range(2, 12):                                      # barbatanas do dorso, rasgadas e de tamanhos diferentes
                x, y, r = corpo[j]; a = math.atan2(corpo[j + 1][1] - corpo[j - 1][1], corpo[j + 1][0] - corpo[j - 1][0]); nx, ny = math.sin(a), -math.cos(a); h = r + (13 if j % 3 else 8) + 2 * math.sin(j + u * 20)
                t.massa([[(x + nx * r * .6, y + ny * r * .6, 5), (x + nx * h * .8 - math.cos(a) * 4, y + ny * h * .8 - math.sin(a) * 4, 2.6), (x + nx * h * 1.1 - math.cos(a) * 10, y + ny * h * 1.1 - math.sin(a) * 10, .4)]], MAR, luz=.1, sem=300 + j)
            t.massa([corpo], MAR, k.pele(301, 5), forca=.5, farpa=1.6, passo=8, sem=301)
            t.massa([[(x - math.sin(a) * r * .5, y + math.cos(a) * r * .5, r * .42) for (x, y, r), a in ((corpo[j], math.atan2(corpo[j + 1][1] - corpo[j - 1][1], corpo[j + 1][0] - corpo[j - 1][0])) for j in range(1, 13))]], VENTRE, lambda s, q: .35 if int(s / 4) % 2 else -.3, forca=.6, sem=302, linha=0, sombra=False)
            (x, y, r), (x2, y2, _) = corpo[13], corpo[11]; a = math.atan2(y - y2, x - x2); e = k.eixo(x + 4 * math.cos(a), y + 4 * math.sin(a), a); abre = .25 + .75 * k.suave(min(1, max(0, (cab - .35) / .4))); T = lambda v, w, r_, *z: (*e(v, w), r_, *z)
            for v, w, h, z in ((-6, -10, 20, -.5), (-10, -3, 24, -.2), (-9, 8, 17, .45)):      # leque de barbatanas atrás da cabeça
                q = k.eixo(*e(v, w), a + math.pi + z + .12 * math.sin(u * 22)); t.massa([[(*q(0, 0), 5), (*q(h * .5, 1), 3.4), (*q(h, -1), .4)]], MAR, luz=.12, sem=310 + int(h))
            m = k.eixo(*e(2, 5), a + .75 * abre); t.massa([[(*m(0, 0), 6), (*m(12, 1), 4.6), (*m(23, -1), 2.2)]], MAR, k.pele(303, 4), luz=-.2, sem=303); t.massa([[(*m(4, -3.5), 3.2), (*m(18, -3), 1.8)]], GOELA, sem=304, linha=0)
            t.massa([[T(-4, -2, 12), T(8, -4, 9.6), T(18, -3, 6), T(27, -1, 3.8)]], MAR, k.pele(305, 4), forca=.5, sem=305)
            for v, h in ((26, 8), (20, 5), (15, 6), (10, 4)):           # presas de cima e de baixo
                t.fio([e(v, 2), e(v - .6, 2 + h * .6), e(v - 1.6, 2 + h)], PRESA, (0, 0, 1), 2.6, 1); t.fio([m(v - 4, -3), m(v - 4.6, -3 - h * .7)], PRESA, (1, 0), 2, 1)
            for v in range(3, 9):
                for w in range(-7, -3):
                    if abs(v - 5.5) + abs(w + 5) < 3.4:
                        t.pt(*e(v, w), GOELA, 2, True)
            t.pt(*e(6, -5), LUME, 0); t.pt(*e(7, -5), LUME, 0); t.pt(*e(5, -5), LUME, 1); t.massa([[T(0, -9.6, 2.4), T(8, -9.4, 2.6), T(14, -7, 1.6)]], MAR, luz=.2, sem=306, sombra=False)
        im = t.imagem(); r = random.Random(i)
        for x0, ini, J_ in ((98, 0, J[0]), (222, 11, J[1])):             # jorro na saída e, maior, na queda
            q = i - ini
            if 0 <= q < len(J_):
                im.alpha_composite(J_[q].crop((max(0, 104 - x0), 0, 208, 260)), (max(0, x0 - 104) // 2 * 2, CHAO - 130))
        if vivo:                                                        # água que escorre do corpo
            for x, y, w in corpo[2:13]:
                for _ in range(3):
                    a, z = x + r.uniform(-w, w), y + w * .7 + r.uniform(0, 26)
                    if z < CHAO:
                        [b.ponto(im, a, z + v, AGUA[5 if v == 0 else 4 if v < 3 else 2]) for v in range(r.randrange(2, 6))]
        L.append(im)
    return ef.esvair(L, 2, 0)


# ------------------------------------------------------------------ armas na mão
COURO = {"fogo": ("#8a3a34", "#5a2028", "#34121e", "#c9803e"), "agua": ("#3f7f96", "#265a7a", "#163654", "#d8c890")}


def livro(t, x, y, aberto, i, cor, livre=1.0):
    """Brasas: capa queimada, cantos de ferro e fogo nas folhas. Marés: capa de escamas, fecho de concha e água nas folhas.

    livre: quanto o fogo e a água podem subir sem tapar o rosto."""
    CAPA, FOLHA = [c(z) for z in COURO[cor]], [c(z) for z in (("#f0d9b0", "#c9a274", "#8a5f48") if cor == "fogo" else ("#eef4e4", "#bcd4cc", "#7fa2a8"))]; w = int(3 + 8 * aberto); r = random.Random(3); borda = [r.randrange(3) for _ in range(24)]
    for s in (-1, 1):
        for q in range(w + 1):                                          # capa, um pouco maior que as folhas
            y0 = y - q * .4 * aberto
            for j in range(13):
                b.ponto(t, x + s * (q + .5), y0 + j - 6, CAPA[3] if q >= w - 1 and (j < 2 or j > 10) else CAPA[(0 if s < 0 else 1) + (1 if (q * 2 + j) % 5 == 0 or cor == "agua" and (q + j // 2) % 3 == 0 else 0)])
        for q in range(w):
            y0 = y - q * .45 * aberto - 1; corte = borda[q + (0 if s < 0 else 12)] if cor == "fogo" and q > w - 4 else 0
            for j in range(11 - corte):
                if q < w - 1 or j % 4:
                    b.ponto(t, x + s * (q + .5), y0 + j - 5, FOLHA[2 if j > 8 - corte and cor == "fogo" else 0 if s < 0 and q else 1])
            if q % 3 == 1:
                for j in range(2, 8, 2):
                    b.ponto(t, x + s * (q + .5), y0 + j - 5 + (q // 3) % 2, (FOGO[3] if (i + q + j) % 4 else FOGO[5]) if cor == "fogo" else AGUA[2 if (i + q + j) % 4 else 4])
    b.ret(t, int(x), int(y - 5), 1, 12, CAPA[2])
    if aberto <= .8:
        return
    if cor == "fogo":                                                   # línguas de fogo que saem das páginas
        for q, h in ((-6, 6), (-3, 10), (0, 7), (3, 12), (6, 7)):
            h = max(2, int((h + 2.5 * math.sin(i * 1.7 + q)) * livre)); d = math.sin(i * 1.3 + q * .7) * 1.6
            for j in range(h):
                f = j / h; a = x + q + d * f * f; z = y - 7 - abs(q) * .4 - j
                b.ponto(t, a, z, FOGO[6 if f < .2 else 5 if f < .42 else 4 if f < .66 else 3 if f < .85 else 2]); b.ponto(t, a + 1, z, FOGO[4 if f < .4 else 3]) if f < .6 else None
        for q in range(3):
            f = ((i + q * 2.7) % 8) / 8; b.ponto(t, x + (math.sin(q * 2.4 + f * 5) * 8 if livre == 1 else (-1) ** q * (11 + 3 * f)), y - 14 * livre - f * 16, FOGO[5 if f < .5 else 3])
    else:                                                               # a água ergue-se em onda, com bolhas
        for q in range(-8, 9):
            h = (3.5 + 2.6 * math.sin(q * .55 + i * TAU / 8) + (2 if abs(q) < 4 else 0)) * max(.45, livre)
            for j in range(int(h)):
                b.ponto(t, x + q, y - 6 - abs(q) * .4 - j, AGUA[5 if j >= int(h) - 1 else 3 if j > h * .4 else 2])
        for q in range(3):
            f = ((i + q * 2.7) % 8) / 8; a, z = x + (math.sin(q * 2.2 + f * 4) * 7 if livre == 1 else (-1) ** q * (12 + 2 * f) - 1), y - 13 * livre - f * 15
            for u, v in ((1, 0), (0, 1), (2, 1), (1, 2)):
                b.ponto(t, a + u, z + v, AGUA[4])
            b.ponto(t, a, z, AGUA[6]) if f < .6 else None


RAIZ = [c(x) for x in ("#b08a68", "#7f5d4a", "#5a4040", "#3e2c34", "#291f2a")]
CRISTAL = [c(x) for x in ("#ffffff", "#f3dcff", "#cf97ff", "#9353ea", "#5a2fb0")]


def cajado(t, x, y, ang, aceso=0):
    """Raiz torcida: a ponta se fecha em garra sobre uma lasca de cristal. Couro na pega e um amuleto de osso."""
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx; luz = -1 if ny + nx > 0 else 1; P = lambda u, v: (x + dx * u + nx * v, y + dy * u + ny * v)
    for i in range(-28, 41):                                            # haste: engrossa para cima, com nós
        u = i / 2; w = 1 + .5 * (u > 6) + (.7 if int(u) in (-6, 9, 16) else 0); d = math.sin(u * .42) * 1.3
        for j in range(-4, 5):
            v = j / 2
            if abs(v) <= w:
                b.ponto(t, *P(u, v + d), RAIZ[max(0, min(4, int(2 + v * luz * -1.3 + (.8 if (i * 3 + j) % 7 == 0 else 0))))])
    for i in range(8):                                                  # tira de couro na pega
        b.ponto(t, *P(-3 + i * .9, -1.6 + math.sin((-3 + i * .9) * .42) * 1.3 + (i % 2) * 2.6), c("#c9803e") if i % 2 else c("#8a4a34"))
    for s, comp, abre in ((-1, 11, 4.6), (1, 9, 5.4), (-1, 6, 2.2)):    # três dedos de raiz, nenhum igual ao outro
        for i in range(comp * 2):
            q = i / (comp * 2 - 1); u = 19 + comp * q; v = s * abre * math.sin(q * 2.55) + math.sin(19 * .42) * 1.3 * (1 - q)
            b.ponto(t, *P(u, v), RAIZ[1 if s == luz else 2]); b.ponto(t, *P(u, v + .7 * s), RAIZ[3]) if q < .75 else None
    for i in range(-10, 11):                                            # lasca comprida e torta
        for j in range(-6, 7):
            u, v = i / 2, j / 2; w = 2.6 * (1 - abs(u - .6) / 5.6)
            if abs(v + u * .12) <= w:
                b.ponto(t, *P(25 + u, v), CRISTAL[(0 if v * luz < -w * .3 else 1 if v * luz < w * .4 else 2) if aceso else (1 if v * luz < -w * .45 and u > -1 else 2 if v * luz < w * .3 else 3)])
    qx, qy = P(17, -2.4 * luz); [b.ponto(t, qx + (j == 3) * .6, qy + j, c("#c9b48a") if j < 5 else c("#efe6cc")) for j in range(7)]; b.ponto(t, qx + 1, qy + 6, c("#b8a886"))          # osso pendurado, sempre a prumo
    if aceso:
        for i in range(3):
            b.ponto(t, *P(29 + i * 2.4, (-3, 4, 0)[i]), CRISTAL[i])


# ------------------------------------------------------------------ movimentos do herói com cada livro
# (ângulo da mão, alcance, avanço, inclinação, agachar, salto, giro do tronco, passo, livro à frente, livro acima)
BRASAS = [
    ((110, 7, -1, -2, 2, 0, 0, 0, 12, 0), (150, 9, -4, -6, 5, 0, -1, 2, 10, -2), (165, 10, -5, -7, 6, 0, -1, 2, 9, -3), (70, 12, 1, 2, 4, 0, 0, 1, 13, 0), (2, 19, 9, 9, 5, 0, 0, 1, 11, 3), (-3, 20, 10, 9, 5, 0, 0, 1, 11, 3), (14, 15, 6, 5, 3, 0, 0, 1, 13, 1), (70, 8, 0, 0, 0, 0, 0, 0, 15, 0)),
    None,
    ((60, 9, 0, 3, 7, 0, 0, 0, 14, 6), (100, 8, -1, 4, 9, 0, 0, 0, 12, 7), (-40, 12, 0, 0, 3, 0, 0, 0, 13, -8), (-86, 16, 0, -4, 0, 0, 0, 0, 9, -26), (-92, 18, -1, -6, 0, 3, 0, 0, 7, -31), (-92, 18, -1, -6, 0, 3, 0, 0, 7, -32), (-30, 17, 5, 5, 3, 0, 0, 1, 10, -12), (34, 15, 7, 8, 7, 0, 0, 1, 13, 2)),
]
MARES = [
    ((-60, 9, 0, 0, 0, 0, 0, 0, 14, 0), (-112, 12, -2, -3, 2, 0, -1, 0, 12, 1), (-130, 13, -3, -4, 3, 0, -1, 2, 11, 2), (-70, 16, 1, 0, 2, 1, 0, 2, 12, 0), (6, 18, 5, 4, 2, 0, 0, 1, 10, -3), (62, 16, 6, 4, 2, 0, 1, 1, 9, -4), (92, 12, 4, 2, 1, 0, 1, 1, 11, -2), (60, 9, 0, 0, 0, 0, 0, 0, 14, 0)),
    None,
    ((90, 9, 0, 4, 6, 0, 0, 0, 13, 8), (70, 12, 0, 3, 5, 0, 0, 0, 14, 6), (20, 15, 0, 0, 1, 2, 0, 0, 15, 0), (-40, 17, -1, -3, 0, 7, 0, 0, 14, -9), (-78, 18, -2, -5, 0, 12, 0, 0, 12, -18), (-84, 18, -2, -5, 0, 14, 0, 0, 11, -20), (-10, 18, 5, 6, 0, 7, 0, 1, 13, -6), (46, 16, 8, 9, 6, 0, 0, 1, 14, 5)),
]


def grimorio(frente, sent, i, tipo, cor):
    """tipo 0: toque. 1: canaliza. 2: especial. Cada livro tem o próprio corpo: o das brasas empurra, o das marés dança."""
    s, k2 = math.sin(i / 8 * TAU), math.cos(i / 8 * TAU)
    if tipo == 1 and cor == "fogo":                                     # base larga e baixa, a mão treme sobre as páginas
        q = (-28 + (6 if i % 2 else -6), 13, 1 + (i % 2) * .8, 3, 4 + (i in (2, 3, 6)), 0, 0, 1, 13, -1 + (i % 2))
    elif tipo == 1:                                                     # flutua e desenha círculos no ar
        q = (-50 + 62 * s, 14 + 2 * k2, 1.5 * s, -2 * k2, 0, 3 + 2 * k2, 0, 0, 13 - 2 * k2, -3 + 3 * s)
    else:
        q = (BRASAS if cor == "fogo" else MARES)[tipo][i]
    ang, alc, av, incl, ag, pulo, tor, passo, lf, lv = q; r = math.radians(frente); cx, sy = math.cos(r), math.sin(r); p = g.Pose(frente + tor * 45 * sent, cx * av, sy * av * .5, cx * incl, ag, pulo, passo); lx = p.meio[0] + cx * lf; ly = p.meio[1] - (4 if lv < -14 else 1) + lv + (sy * 5 if abs(cx) > .3 else 9 if sy > 0 else -12)
    ly -= 9 if lv < -14 and sy > .9 else 0                             # de frente, o livro erguido passa por cima do cabelo
    ly = max(ly, 34)                                                   # o fogo das páginas cabe no quadro
    im = g.camada(lambda t: livro(t, lx, ly, min(1, .45 + i * .28) if tipo == 0 and i < 6 else 1, i, cor, 1 if lv < -14 else {"south": .3, "south-east": .6}.get(p.nome, 1))); at = p.atras; mao = p.mao(frente + ang * sent, alc); alto = lv < -14; outra = p.mao(-90, 14, True) if alto else (lx - cx * 7 + (7 if abs(cx) < .3 else 0), ly + 6); br = [(p.outro, outra), (p.ombro, mao)]; fr, tr = [im], []
    if at:
        fr, tr = tr, fr
    t = g.montar(p, fr, tr, () if at else br, br if at else ()); energia(t, mao, i, tipo, cor, frente, sent); t.putalpha(t.getchannel("A").point(lambda a: 255 if a > 127 else 0)); return t


def energia(t, mao, i, tipo, cor, frente, sent):
    """O elemento na palma: bola de fogo que cresce, ou uma fita d'água que segue o gesto."""
    x, y = mao
    if cor == "fogo":
        q = {0: (0, 2.4, 3.6, 4.2, 0, 0, 0, 0), 1: (3, 3.8, 3, 4, 3.2, 3.8, 3, 4), 2: (0, 0, 2, 3, 4.4, 5, 3, 0)}[tipo][i]
        for v in range(-7, 6):
            for u in range(-5, 6):
                e = math.hypot(u, v * (1 if v > 0 else .72)) + (1.1 if (u * 5 + v * 3 + i * 7) % 6 == 0 else 0)
                if q and e < q:
                    b.ponto(t, x + u, y + v - 1, FOGO[6 if e < q * .35 else 5 if e < q * .55 else 4 if e < q * .8 else 3])
        return
    tab = MARES[tipo] if tipo != 1 else None; n = 9 if tipo == 0 and 2 <= i <= 6 else 5 if tipo else 0
    for j in range(n * 2):                                              # fita: rastro dos últimos ângulos da mão
        f = j / max(1, n * 2 - 1)
        if tipo == 0:
            a0 = tab[max(0, i - 1)][0]; ang = math.radians(frente + (tab[i][0] + (a0 - tab[i][0]) * f) * sent); ox, oy = x - math.cos(math.radians(frente + tab[i][0] * sent)) * tab[i][1], y - math.sin(math.radians(frente + tab[i][0] * sent)) * tab[i][1] * .85; a, z = ox + math.cos(ang) * (tab[i][1] + 3), oy + math.sin(ang) * (tab[i][1] + 3) * .85
        else:
            q = i * .8 + f * 4.6; a, z = x + math.cos(q) * (3 + 5 * f), y - 2 + math.sin(q) * (2 + 3.4 * f)
        w = 2 if f < .5 else 1; [b.ponto(t, a + u, z + v, AGUA[6 if f < .2 and not u else 4 if f < .5 else 3]) for u in range(w) for v in range(w)]


# ------------------------------------------------------------------ ícones de 16x16
CORES = {"k": "#1a1626", "r": "#8a3a34", "R": "#5a2028", "d": "#34121e", "o": "#e2a04c", "O": "#a9662e", "p": "#f0d9b0", "P": "#b98a5e", "f": "#ffcf74", "F": "#ff8b3a", "e": "#ea4630", "w": "#fff7e0", "b": "#3f7f96", "B": "#265a7a", "D": "#163654", "s": "#d8c890", "S": "#a08e60", "a": "#8fe8ff", "A": "#43c3f0", "c": "#dcfaff", "q": "#eef4e4", "Q": "#8fb0b0", "m": "#b08a68", "M": "#7f5d4a", "n": "#4e383a", "v": "#cf97ff", "V": "#9353ea", "x": "#f3dcff", "l": "#c9803e", "z": "#efe6cc"}
ICONES = {
    "grimorio": (".......kF.......", "...kF..ke..F....", "..kkkekkkkke.k..", ".korrrrerrrrokk.", ".krrRrrrrRrrRPk.", ".krrrkeekrrrRpk.", ".kRrkefFekrrRPk.", ".krrefwfFerrRpk.", ".krrkeFfekrrRPk.", ".kRrrkeekrRrRpk.", ".krrrrrrrrrrRPk.", ".korRrrrRrrrokk.", ".kkRRRRRRRRRdk..", "..kpPkpPpPkPk...", "...kk.kkkk.k....", "................"),
    "grimorio_agua": ("................", "..kkkkkkkkkkk...", ".ksbbbbbbbbbsk..", ".kbbBbbbbBbbBQk.", ".kbBbbaaabbbBqk.", ".kbbbacccabbBQk.", ".kBbacAAAcabBqk.", ".kbbaAkkkAabBQk.", ".kbbAakckaAbBqk.", ".kBbbAaaaAbbBQk.", ".kbbBbAAAbbBBqk.", ".ksbbbbbbBbbsQk.", ".kkBBBBBBBBBDk..", "..kqQqqQqQqQk...", "..akkkkkkkkk....", ".aA...a.........", "................")[:16],
    "cajado": ("..........kkkk..", ".........kmMkmk.", "........kmkxkMk.", "........kMxvVkMk", "........kkvVVkk.", ".........kMVkMk.", "........kmMnMk..", ".......kmMkkk...", "......klnkzk....", "......kMlk......", ".....kmMk.......", "....kmnk........", "...kmMk.........", "...kMnk.........", "..kmMk..........", "...kk..........."),
}


def icone(nome):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, l in enumerate(ICONES[nome]):
        for x, z in enumerate(l[:16]):
            if z != ".":
                im.putpixel((x, y), c(CORES[z]))
    return im
