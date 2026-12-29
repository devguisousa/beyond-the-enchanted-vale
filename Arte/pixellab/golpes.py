"""Animações de luta do protagonista, uma por arma, e as de comer e de derrota.

O corpo é uma marionete: gira passando pelas vistas vizinhas, agacha, salta, avança e troca de pernas
junto com o golpe. Cada quadro tem 128x128, com os pés na linha 99 em todas as folhas.
"""
import json
import math
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import acoes  # noqa: E402
import combate as co  # noqa: E402
import horta  # noqa: E402
import objetos_vila as ov  # noqa: E402
import pernas  # noqa: E402

b, c = m.base, m.base.c
D, OX, OY, Q, LINHA = 128, 24, 34, m.Q, co.LINHA                         # o quadro de 80 px entra em (OX, OY)
PES = 14 + acoes.PERNAS
VISTAS = ("south", "south-east", "east", "north-east", "north")
ANGULO = (90, 45, 0, -45, -90)
OMBRO, OUTRO = [{n: acoes.OMBROS[n][k] for n in VISTAS} for k in (0, 1)]
SENTIDO = (-1, 1, 1, 1, -1)


def tela():
    return Image.new("RGBA", (D, D), (0, 0, 0, 0))


def vista(ang):
    """Vista desenhada mais próxima de um ângulo, e se precisa espelhar."""
    k = round(((ang + 180) % 360 - 180) / 45) * 45
    return {90: ("south", 0), 45: ("south-east", 0), 0: ("east", 0), -45: ("north-east", 0), -90: ("north", 0), 135: ("south-east", 1), 180: ("east", 1), -180: ("east", 1), -135: ("north-east", 1)}[k]


_memo = {}
dormindo = False                                                       # olhos fechados, na derrota


def fechar_olhos(corpo, nome):
    """Troca o olho aberto por um cílio baixo. O desenho original diz onde ele fica."""
    import rosto
    d = m.DIRECOES.index(nome); guia = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); guia.alpha_composite(acoes.rot_heroi(nome), (14, 14)); olhos = rosto.achar_olhos(guia, d)
    for dy in (0, 1, -1, 2):                                           # a cabeça da protagonista fica em outra altura
        o = rosto.pintar_olhos(corpo.copy(), olhos, guia, rosto.PUPILA, dy, True)
        if o.tobytes() != corpo.tobytes():
            return o
    raise ValueError("não achei os olhos em " + nome)


def base_de(nome, sem=()):
    """O corpo parado, sem os braços que o golpe vai desenhar."""
    chave = (nome, id(acoes.rot), dormindo, sem)
    if chave not in _memo:
        corpo = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); corpo.alpha_composite(acoes.sem_bracos(acoes.rot(nome), nome, sem), (14, 14)); _memo[chave] = fechar_olhos(corpo, nome) if dormindo else corpo
    return _memo[chave]


def partes_de(nome, sem=()):
    """Tronco e pernas do corpo, separados."""
    chave = ("partes", nome, id(acoes.rot), dormindo, sem)
    if chave not in _memo:
        _memo[chave] = pernas.separar(base_de(nome, sem))
    return _memo[chave]


class Pose:
    """Corpo montado em um quadro. ang é para onde o tronco olha."""

    def __init__(self, ang, dx=0.0, dy=0.0, incl=0.0, agacha=0, pulo=0, passo=0, queixo=0, joelhos=False):
        self.nome, self.esp = vista(ang); k = int(agacha); x0, y0 = OX + round(dx), OY + round(dy) - round(pulo); self.jeito = (k, passo, pulo, joelhos, incl, queixo)
        self.x0, self.y0, self.k, self.incl = x0, y0, k, incl; self.ombro, self.outro = self._ponto(OMBRO[self.nome]), self._ponto(OUTRO[self.nome]); self.atras = self.nome in ("north", "north-east"); self.meio = (x0 + 40, y0 + 42 + k)

    def corpo(self, sem=()):
        """O corpo na pose. sem: os braços que entram desenhados por cima."""
        k, passo, pulo, joelhos, incl, queixo = self.jeito; x0, y0 = self.x0, self.y0; tronco, baixo = partes_de(self.nome, sem); im = tela(); q = Image.new("RGBA", (Q, Q), (0, 0, 0, 0))
        # em pé, as pernas do próprio desenho; ao agachar, saltar ou dar um passo, os joelhos dobram
        q.alpha_composite(pernas.dobradas(self.nome, baixo, k, passo, pulo, joelhos) if k > 2 or passo or pulo > 2 else baixo)
        if k:
            pernas.remendo(q, tronco, min(k, 4))
        if self.esp:
            tronco, q = tronco.transpose(Image.FLIP_LEFT_RIGHT), q.transpose(Image.FLIP_LEFT_RIGHT)
        im.alpha_composite(q, (x0, y0))
        for y, desce in pernas.tronco_agachado(tronco, k):
            f = max(0, 1 - y / PES); d = round(incl * f + (queixo if y < 32 else 0)); yy = y0 + y + desce
            if 0 <= yy < D:
                im.alpha_composite(tronco.crop((0, y, Q, y + 1)), (max(0, x0 + d), yy))
        return im

    def _ponto(self, p):
        x, y = p; x = 52 - x if self.esp else x; return (self.x0 + 14 + x + round(self.incl * (1 - (y + 14) / PES)), self.y0 + 14 + y + self.k)

    def mao(self, ang, alcance, outro=False):
        """Onde fica a mão. Nunca mais longe do que o braço chega: a arma vai junto com ela."""
        alcance = min(alcance, acoes.ALCANCE - 1); a = math.radians(ang); ox, oy = self.outro if outro else self.ombro; return (ox + math.cos(a) * alcance, oy + 2 + math.sin(a) * alcance * .85)


def camada(desenho):
    t = tela(); desenho(t); return b.contornar(t, LINHA)


def montar(pose, frente=(), atras=(), maos=(), maos_atras=()):
    """Junta corpo, armas e braços. maos: (de, até)."""
    q = tela(); usados = {de for de, _ in (*maos, *maos_atras)}; sem = tuple(k for k, o in enumerate((pose.ombro, pose.outro)) if o in usados)
    for im in atras:
        q.alpha_composite(im)
    for de, ate in maos_atras:
        acoes.braco(q, de, ate)
    q.alpha_composite(pose.corpo(sem))
    for im in frente:
        q.alpha_composite(im)
    for de, ate in maos:
        acoes.braco(q, de, ate)
    return q


# ------------------------------------------------------------------ armas
def adaga(t, x, y, ang):
    co.espada(t, x, y, ang, 11)


def lanca(t, x, y, ang):
    """Haste comprida, com ponta em folha e uma fita gasta."""
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    for i in range(-40, 45):
        k = i / 2
        for j in (-.5, .5):
            b.ponto(t, x + dx * k + nx * j, y + dy * k + ny * j, ov.PAU[1 if j < 0 else 2])
    for i in range(25):
        k = 22 + i / 2; w = 2.6 * math.sin(min(1, (i + 3) / 27) * math.pi) ** .8
        for j in range(-6, 7):
            if abs(j / 2) <= w:
                b.ponto(t, x + dx * k + nx * j / 2, y + dy * k + ny * j / 2, co.ACO[0 if j < -1 else 1 if j < 2 else 2])
    for i in range(8):
        b.ponto(t, x + dx * 20 + nx * (1 + i * .5) - dx * i * .3, y + dy * 20 + ny * (1 + i * .5) + i * .5, c("#a8433c") if i % 3 else c("#d8685a"))


def martelo(t, x, y, ang):
    """Marreta de guerra: bloco de ferro preso em um cabo grosso."""
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    for i in range(-22, 44):
        k = i / 2
        for j in (-1, -.5, 0, .5, 1):
            b.ponto(t, x + dx * k + nx * j, y + dy * k + ny * j, ov.PAU[1 if j < 0 else 2 if j < 1 else 3])
    for i in range(0, 24):
        for j in range(-19, 20):
            k, l = 19 + i / 2, j / 2; borda = i < 2 or i > 21 or abs(j) > 17; b.ponto(t, x + dx * k + nx * l, y + dy * k + ny * l, co.ACO[3 if borda and (i > 21 or j > 17) else 0 if borda else 1 if l + (k - 25) * .5 < -1 else 2])
    for l in (-6, 6):
        for i in range(24):
            b.ponto(t, x + dx * (19 + i / 2) + nx * l, y + dy * (19 + i / 2) + ny * l, co.OURO[1])


def arco(t, x, y, ang, puxa=0.0, flecha=True):
    """Arco de madeira. puxa: 0 solto, 1 corda na orelha."""
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx; A = 17 - 2.5 * puxa
    for i in range(-40, 41):
        u = i / 40; k = -(5 + 3 * puxa) * u * u * 1.2 + (1.4 if abs(u) > .9 else 0); l = u * A
        for j in (-.6, 0, .6):
            b.ponto(t, x + dx * (k + j) + nx * l, y + dy * (k + j) + ny * l, ov.PAU[0 if j > 0 else 1 if abs(u) > .15 else 3])
    pontas = [(x + dx * (-(5 + 3 * puxa) * 1.2) + nx * s * A, y + dy * (-(5 + 3 * puxa) * 1.2) + ny * s * A) for s in (-1, 1)]; cx, cy = x - dx * (6 + 9 * puxa), y - dy * (6 + 9 * puxa)
    for px, py in pontas:
        n = 24
        for i in range(n + 1):
            b.ponto(t, px + (cx - px) * i / n, py + (cy - py) * i / n, c("#e8dfc4"))
    if flecha:
        for i in range(44):
            k = -(6 + 9 * puxa) + i / 2; b.ponto(t, x + dx * k, y + dy * k, ov.CLARO[1] if i > 5 else c("#e0dccc"))
        px, py = x + dx * (16 - 9 * puxa), y + dy * (16 - 9 * puxa)
        for i in range(4):
            for j in (-1, 0, 1):
                if abs(j) <= 1.4 - i * .4:
                    b.ponto(t, px + dx * i + nx * j, py + dy * i + ny * j, co.ACO[0])
    return cx, cy


def besta(t, x, y, ang, armada=True):
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    for i in range(-18, 27):
        k = i / 2
        for j in (-1, -.5, 0, .5, 1):
            b.ponto(t, x + dx * k + nx * j, y + dy * k + ny * j, ov.PAU[1 if j < 0 else 2])
    for i in range(-22, 23):
        u = i / 22; k = 12 - 5 * u * u * (1.5 if armada else .8)
        for j in (0, .6, 1.2):
            b.ponto(t, x + dx * (k + j) + nx * u * 10, y + dy * (k + j) + ny * u * 10, co.ACO[1 if j else 2])
    fx = 2 if armada else 9
    for s in (-1, 1):
        for i in range(20):
            u = i / 19; k0 = 12 - 5 * (1.5 if armada else .8); b.ponto(t, x + dx * (k0 + (fx - k0) * u) + nx * s * 10 * (1 - u), y + dy * (k0 + (fx - k0) * u) + ny * s * 10 * (1 - u), c("#e8dfc4"))
    if armada:
        for i in range(26):
            b.ponto(t, x + dx * (3 + i / 2), y + dy * (3 + i / 2), co.ACO[0 if i > 21 else 2])


# ------------------------------------------------------------------ golpes com a arma na mão
def lamina(arma, frente, sent, i, tipo, dupla=None):
    """Um quadro de golpe. tipo[i]: ângulo, alcance, avanço, inclinação, agachar, salto, giro do tronco e passo."""
    giro, alc, av, incl, ag, pulo, tor, passo = tipo[i]; r = math.radians(frente); ang = frente + giro * sent; p = Pose(frente + tor * 45 * sent, math.cos(r) * av, math.sin(r) * av * .55, math.cos(r) * incl, ag, pulo, passo)
    a = math.radians(ang); atras = math.sin(a) < -.45 and p.nome != "east" or p.atras; fr, at, mf, ma = [], [], [], []
    for recuo in range(0, 24, 2):                                      # a arma que sairia do quadro recua até caber inteira
        mao = p.mao(ang, alc - recuo); im = camada(lambda t: arma(t, *mao, ang)); bb = im.getbbox()
        if bb[0] > 0 and bb[1] > 0 and bb[2] < D and bb[3] < D:
            break
    (at if atras else fr).append(im); (ma if atras else mf).append((p.ombro, mao))
    if dupla:                                                          # segunda arma, ou a outra mão no cabo
        if dupla == "cabo":
            m2 = (mao[0] - math.cos(a) * 9, mao[1] - math.sin(a) * 9)
        else:
            g2, alc2 = dupla[i]; a2 = frente + g2 * sent; m2 = p.mao(a2, alc2, True); im2 = camada(lambda t: arma(t, *m2, a2)); (at if math.sin(math.radians(a2)) < -.45 or p.atras else fr).append(im2)
        (ma if atras else mf).insert(0, (p.outro, m2))
    return montar(p, fr, at, mf, ma)


# (ângulo, alcance, avanço, inclinação, agachar, salto, giro do tronco, passo)
ESPADA = [
    ((-60, 9, 0, 0, 0, 0, 0, 0), (-98, 9, -3, -3, 2, 0, -1, 0), (-128, 8, -5, -5, 4, 0, -1, 2), (-62, 12, 1, 1, 3, 0, 0, 1), (22, 14, 6, 5, 3, 0, 0, 1), (76, 13, 7, 6, 4, 0, 1, 1), (100, 11, 6, 5, 4, 0, 1, 1), (70, 10, 2, 2, 1, 0, 0, 0)),
    ((80, 11, 3, 2, 2, 0, 1, 1), (104, 9, 0, -1, 4, 0, 1, 0), (118, 8, -2, -3, 5, 0, 1, 0), (50, 12, 2, 1, 3, 0, 0, 2), (-24, 14, 6, 5, 1, 0, 0, 2), (-84, 13, 7, 4, 0, 1, -1, 2), (-112, 11, 6, 2, 0, 0, -1, 2), (-66, 9, 2, 1, 0, 0, 0, 0)),
    ((-88, 10, -2, -3, 3, 0, -1, 0), (-118, 8, -5, -6, 6, 0, -1, 2), (-104, 12, -2, -3, 2, 6, -1, 2), (-60, 14, 5, 2, 0, 11, 0, 1), (10, 16, 10, 7, 3, 3, 0, 1), (34, 15, 12, 9, 7, 0, 0, 1), (38, 14, 12, 8, 7, 0, 0, 1), (30, 11, 5, 3, 3, 0, 0, 0)),
]
ADAGAS = [
    ((20, 5, -1, -1, 3, 0, -1, 0), (8, 3, -3, -3, 4, 0, -1, 2), (0, 14, 5, 5, 4, 0, 1, 1), (0, 18, 8, 7, 4, 0, 1, 1), (4, 14, 7, 5, 3, 0, 1, 1), (30, 8, 4, 2, 3, 0, 0, 1), (50, 7, 2, 1, 2, 0, 0, 0), (50, 7, 0, 0, 1, 0, 0, 0)),
    ((60, 8, 0, 0, 3, 0, 1, 0), (100, 9, -2, -2, 4, 0, 1, 2), (40, 13, 3, 3, 4, 0, 0, 1), (-40, 14, 7, 5, 3, 0, -1, 1), (-96, 12, 8, 5, 3, 0, -1, 1), (-110, 9, 6, 3, 3, 0, -1, 1), (-40, 8, 3, 1, 2, 0, 0, 0), (40, 7, 0, 0, 1, 0, 0, 0)),
    ((-70, 8, -2, -3, 6, 0, -1, 0), (-110, 8, -4, -4, 7, 0, -2, 2), (-60, 13, 2, 0, 2, 5, -1, 1), (10, 14, 6, 2, 0, 8, 1, 2), (90, 14, 9, 3, 0, 7, 3, 1), (170, 13, 11, 2, 2, 3, 5, 2), (250, 12, 12, 4, 5, 0, 7, 1), (380, 9, 7, 2, 3, 0, 8, 0)),
]
ADAGA2 = [
    ((60, 7), (70, 7), (90, 8), (110, 9), (100, 8), (70, 7), (60, 7), (60, 7)),
    ((-60, 8), (-100, 9), (-40, 13), (40, 14), (96, 12), (110, 9), (50, 8), (60, 7)),
    ((110, 8), (70, 8), (120, 13), (190, 14), (270, 14), (350, 13), (430, 12), (420, 8)),
]
LANCA = [
    ((14, 5, -1, -1, 2, 0, -1, 0), (6, 1, -5, -5, 4, 0, -1, 2), (0, -2, -7, -6, 5, 0, -1, 2), (0, 11, 5, 5, 4, 0, 0, 1), (0, 15, 10, 9, 5, 0, 1, 1), (0, 14, 10, 8, 5, 0, 1, 1), (4, 10, 6, 4, 3, 0, 0, 1), (16, 6, 1, 0, 1, 0, 0, 0)),
    ((-60, 6, 0, -1, 2, 0, -1, 0), (-104, 6, -3, -4, 4, 0, -2, 2), (-120, 6, -4, -5, 5, 0, -2, 2), (-60, 9, 1, 1, 4, 0, 0, 1), (10, 11, 6, 5, 4, 0, 1, 1), (72, 11, 8, 6, 4, 0, 2, 1), (104, 9, 7, 4, 4, 0, 2, 1), (40, 7, 2, 1, 2, 0, 0, 0)),
    ((-30, 5, -3, -3, 7, 0, 0, 0), (-60, 4, -4, -4, 8, 0, -1, 0), (-70, 6, -1, -2, 0, 10, -1, 2), (-40, 8, 5, 2, 0, 17, 0, 1), (24, 13, 12, 8, 0, 9, 0, 1), (34, 12, 13, 10, 7, 0, 0, 1), (34, 12, 13, 9, 7, 0, 0, 1), (20, 9, 7, 3, 3, 0, 0, 0)),
]
MARTELO = [
    ((-60, 9, 0, -2, 3, 0, -1, 0), (-100, 9, -3, -5, 5, 0, -1, 2), (-128, 8, -5, -7, 6, 0, -2, 2), (-130, 8, -5, -7, 6, 0, -2, 2), (-50, 12, 3, 2, 4, 0, 0, 1), (36, 13, 8, 7, 5, 0, 1, 1), (96, 12, 9, 7, 6, 0, 2, 1), (110, 10, 5, 3, 4, 0, 1, 0)),
    ((-70, 9, -2, -4, 6, 0, 0, 0), (-100, 11, -4, -6, 8, 0, 0, 0), (-112, 13, -3, -5, 0, 8, 0, 2), (-100, 14, 2, -2, 0, 17, 0, 2), (-40, 15, 8, 5, 0, 12, 0, 1), (42, 14, 12, 10, 9, 0, 0, 1), (46, 13, 12, 10, 10, 0, 0, 1), (40, 11, 7, 5, 6, 0, 0, 0)),
]


def no_eixo(p, mao, sy, alto):
    """De frente e de costas, a arma de tiro fica no meio do corpo. De costas, acima da cabeça, para aparecer."""
    return mao if abs(sy) < .9 else (p.meio[0], p.outro[1] - alto) if sy < 0 else (p.meio[0], mao[1])


def mirar(qual, frente, sent, i):
    """Arco, besta e faca: o tronco abre de lado, mira e recua com o disparo."""
    r = math.radians(frente); cx, sy = math.cos(r), math.sin(r)
    if qual == "arco":
        puxa, av, incl, ag, solta = ((0, 0, 0, 0, 0), (.25, -1, -1, 1, 0), (.6, -2, -3, 2, 0), (.9, -3, -4, 3, 0), (1, -3, -5, 3, 0), (0, 2, 2, 3, 1), (0, 1, 1, 2, 1), (0, 0, 0, 0, 1))[i]
        p = Pose(frente, cx * av, sy * av * .5, cx * incl, ag, 0, 2 if 2 <= i <= 5 else 0); mao = no_eixo(p, p.mao(frente, 15, True), sy, 20); pos = {}; im = camada(lambda t: pos.update(c=arco(t, *mao, frente, puxa, not solta))); corda = pos["c"] if not solta else p.mao(frente + 150 * sent, 9)
        return montar(p, () if p.atras else (im,), (im,) if p.atras else (), () if p.atras else ((p.outro, mao), (p.ombro, corda)), ((p.outro, mao), (p.ombro, corda)) if p.atras else ())
    if qual == "besta":
        av, incl, ag, giro, arm = ((0, 0, 0, 40, 1), (0, 1, 2, 10, 1), (1, 2, 3, 0, 1), (-4, -5, 3, 0, 0), (-3, -3, 2, 0, 0), (0, 2, 5, 50, 0), (0, 3, 6, 60, 0), (0, 0, 1, 40, 1))[i]
        p = Pose(frente, cx * av, sy * av * .5, cx * incl, ag, 0, 2 if i in (3, 4) else 0); ang = frente + giro * sent; mao = no_eixo(p, p.mao(ang, 11), sy, 19) if abs(giro) < 20 else p.mao(ang, 11); a = math.radians(ang); m2 = (mao[0] + math.cos(a) * 6, mao[1] + math.sin(a) * 6); im = camada(lambda t: besta(t, *mao, ang, arm)); br = ((p.outro, m2), (p.ombro, mao)); return montar(p, () if p.atras else (im,), (im,) if p.atras else (), () if p.atras else br, br if p.atras else ())
    giro, alc, av, incl, ag, tor, passo, tem = ((-40, 8, 0, 0, 1, 0, 0, 1), (-100, 9, -3, -4, 3, -1, 2, 1), (-128, 9, -4, -6, 4, -1, 2, 1), (-60, 13, 2, 2, 3, 0, 1, 1), (4, 16, 7, 7, 4, 1, 1, 0), (50, 13, 7, 6, 4, 1, 1, 0), (70, 10, 4, 3, 2, 1, 1, 0), (50, 8, 0, 0, 0, 0, 0, 0))[i]
    p = Pose(frente + tor * 45 * sent, cx * av, sy * av * .5, cx * incl, ag, 0, passo); ang = frente + giro * sent; mao = p.mao(ang, alc); im = (camada(lambda t: adaga(t, *mao, ang)),) if tem else (); at = p.atras or math.sin(math.radians(ang)) < -.45 and p.nome != "east"
    return montar(p, () if at else im, im if at else (), () if at else ((p.ombro, mao),), ((p.ombro, mao),) if at else ())


def cajado(frente, sent, i, tipo):
    """tipo 0 lança; 1 canaliza, flutuando; 2 é o especial, com o cajado no alto."""
    import feiticos
    r = math.radians(frente); cx, sy = math.cos(r), math.sin(r)
    if tipo == 0:
        giro, alc, av, incl, ag, tor, passo, luz, rec = ((-50, 9, 0, 0, 1, 0, 0, 0, 0), (-96, 11, -4, -5, 3, -1, 2, 1, 0), (-110, 12, -5, -6, 4, -1, 2, 1, 0), (-30, 14, 3, 3, 2, 0, 1, 1, 4), (0, 16, 8, 7, 4, 0, 1, 1, 6), (4, 15, 8, 6, 4, 0, 1, 1, 6), (12, 12, 4, 3, 2, 0, 1, 0, 4), (30, 9, 0, 0, 0, 0, 0, 0, 0))[i]; ang = frente + giro * sent; pulo = 0
    else:
        s = math.sin(i / 8 * 2 * math.pi); ang, alc, av, incl, ag, tor, passo, luz, rec = -90 + 5 * s, 12, 0, 0, 0, 0, 0, 1, 0; pulo = 2 + 1.5 * s if tipo == 1 else (0, 1, 4, 9, 13, 14, 15, 14)[i] + s
        if tipo == 2:
            alc, ag = 9 + min(6, i * 2), (6, 4, 0, 0, 0, 0, 0, 0)[i]
    p = Pose(frente + tor * 45 * sent, cx * av, sy * av * .5, cx * incl, ag, pulo, passo); a = math.radians(ang); mao = p.mao(ang, alc * (.6 if tipo else 1)); mao = (mao[0] + ({"south": -3, "south-east": -6, "east": 13}.get(p.nome, 0) if tipo else 0), mao[1]); im = camada(lambda t: feiticos.cajado(t, mao[0] - math.cos(a) * rec, mao[1] - math.sin(a) * rec, ang, luz)); at = p.atras; br = [(p.ombro, mao)]
    if tipo == 2:                                                      # a outra mão aberta para o alto
        br.append((p.outro, p.mao(-60 if not p.esp else -120, 6 + min(8, i * 2), True)))
    return montar(p, () if at else (im,), (im,) if at else (), () if at else br, br if at else ())


def grimorio(frente, sent, i, tipo, cor):
    """Cada livro tem o próprio desenho e os próprios movimentos, em feiticos.py. tipo 0: toque. 1: canaliza. 2: especial."""
    import feiticos                                                    # feiticos usa este módulo: importa só na hora
    return feiticos.grimorio(frente, sent, i, tipo, cor)


# ------------------------------------------------------------------ especial da espada, comer e derrota
ESPECIAL = ((-100, 8, -3, -4, 7, 0, -1, 0), (-116, 8, -4, -5, 9, 0, -1, 0), (-120, 8, -4, -5, 9, 0, -1, 0), (0, 14, 0, 0, 4, 0, 0, 1), (0, 14, 0, 0, 4, 0, 2, 2), (0, 14, 0, 0, 3, 0, 4, 1), (0, 14, 0, 0, 3, 2, 6, 2), (-60, 13, 0, -2, 0, 10, 8, 1),
            (-92, 14, 0, -1, 0, 20, 8, 2), (-96, 15, 0, 0, 0, 26, 8, 2), (-70, 15, 0, 2, 0, 20, 8, 1), (60, 14, 2, 5, 6, 4, 8, 1), (74, 13, 3, 6, 11, 0, 8, 1), (74, 13, 3, 6, 11, 0, 8, 1), (72, 12, 2, 4, 8, 0, 8, 1), (60, 10, 0, 1, 3, 0, 8, 0))


def especial(frente, sent, i):
    """Agacha em brasa, gira duas vezes, salta e crava a espada no chão."""
    tipo = list(ESPECIAL); g = tipo[i]
    if 3 <= i <= 6:                                                    # no giro, a espada acompanha o tronco
        tipo[i] = (g[6] * 45,) + g[1:]
    return lamina(co.espada, frente, sent, i, tipo)


COMER = ((95, 9, 0), (60, 10, 0), (-20, 9, 0), (-52, 9, 1), (-54, 9, 0), (-52, 9, 1), (-54, 9, 0), (-52, 9, 1), (40, 10, 0), (95, 9, 0))


def comer(i):
    """De frente, leva a comida à boca e mastiga. Devolve o quadro e onde fica a comida."""
    g, alc, q = COMER[i]; p = Pose(90, 0, 0, 0, 1 if 2 <= i <= 7 else 0, 0, 0, 0); mao = p.mao(g, alc) if i not in range(2, 8) else (p.meio[0] - 1, p.meio[1] - 11 + q); im = montar(p, (), (), ((p.ombro, mao),)); 
    if i in (4, 6):                                                    # bochecha cheia
        b.ret(im, int(p.meio[0] + 3), int(p.meio[1] - 14), 3, 2, acoes.PELE[1])
    return im, (round(mao[0] - D / 2), round(99 - mao[1]))


def derrota(i):
    """Leva o golpe, cambaleia, cai de joelhos, fecha os olhos e tomba. 12 quadros."""
    global dormindo
    dormindo = i >= 5
    try:
        return _derrota(i)
    finally:
        dormindo = False


def _derrota(i):
    t = tela()
    if i < 7:
        incl, ag, dx, qx = ((-6, 0, -2, 0), (-9, 2, -4, 0), (5, 3, -1, 1), (3, 8, 0, 1), (4, 12, 1, 2), (8, 13, 2, 2), (21, 17, 6, 3))[i]; p = Pose(0, dx, 0, incl, ag, 0, 0, qx, joelhos=i > 3); m1, m2 = p.mao((-140, -150, 60, 80, 85, 70, 40)[i], (11, 12, 10, 10, 11, 12, 12)[i]), p.mao((-60, -40, 110, 95, 90, 80, 55)[i], (10, 12, 9, 10, 11, 12, 13)[i], True); t = montar(p, (), (), ((p.outro, m2), (p.ombro, m1)))
        if i < 3:                                                      # clarão do golpe
            for k in range(7):
                a = k * .9 + i; b.ret(t, int(74 + math.cos(a) * (6 + i * 4)), int(66 + math.sin(a) * (6 + i * 4)), 2 if i < 2 else 1, 1, c("#fff3cf") if k % 2 else c("#ff8a5a"))
        return t
    corpo = base_de("east"); corpo = corpo.crop(corpo.getbbox()).transpose(Image.ROTATE_270)      # deitado, de bruços
    q = (0, 1, 0, 0, 0)[i - 7]; chao = 102; t.alpha_composite(corpo, (64 - corpo.width // 2 + 4, chao - corpo.height + 5 - q))
    if i < 11:
        u = (i - 7) / 4; grao = b.ruido(7, 4)
        for k in range(12):
            a = math.pi + k / 11 * math.pi; ov.elipse(t, 66 + math.cos(a) * (18 + 22 * u) * 1.2, chao + 2 + math.sin(a) * (4 + 9 * u), 4.2 * (1 - u * .8), 3 * (1 - u * .8), lambda x, y, e: c("#b9ad98") if grao(x, y) > .42 else c("#8f8474"))
    return t


MOVIMENTOS = {
    "espada": [lambda f, s, i, k=k: lamina(co.espada, f, s, i, ESPADA[k]) for k in range(3)], "adagas": [lambda f, s, i, k=k: lamina(adaga, f, s, i, ADAGAS[k], ADAGA2[k]) for k in range(3)],
    "lanca": [lambda f, s, i, k=k: lamina(lanca, f, s, i, LANCA[k], "cabo") for k in range(3)], "martelo": [lambda f, s, i, k=k: lamina(martelo, f, s, i, MARTELO[k], "cabo") for k in range(2)],
    "arco": [lambda f, s, i: mirar("arco", f, s, i)], "besta": [lambda f, s, i: mirar("besta", f, s, i)], "facas": [lambda f, s, i: mirar("facas", f, s, i)],
    "cajado": [lambda f, s, i, k=k: cajado(f, s, i, k) for k in range(3)], "grimorio": [lambda f, s, i, k=k: grimorio(f, s, i, k, "fogo") for k in range(3)], "grimorio_agua": [lambda f, s, i, k=k: grimorio(f, s, i, k, "agua") for k in range(3)],
    "especial": [lambda f, s, i: especial(f, s, i), lambda f, s, i: especial(f, s, i + 8)],
}


def folhas(fonte, manga=None):
    """Nome da arma -> folha: cinco linhas (vistas) por movimento, oito quadros cada."""
    antes, acoes.rot, original = acoes.rot, fonte, list(acoes.MANGA); acoes.MANGA[:] = manga or original; _memo.clear(); o = {}
    for n, movs in MOVIMENTOS.items():
        s = Image.new("RGBA", (D * 8, D * 5 * len(movs)), (0, 0, 0, 0))
        for k, mov in enumerate(movs):
            for v in range(5):
                for i in range(8):
                    q = mov(ANGULO[v], SENTIDO[v], i); q.putalpha(q.getchannel("A").point(lambda a: 255 if a > 127 else 0)); s.paste(q, (i * D, (k * 5 + v) * D))
        o[n] = s
    s = Image.new("RGBA", (D * 12, D * 2), (0, 0, 0, 0))
    for i in range(10):
        s.paste(comer(i)[0], (i * D, 0))
    for i in range(12):
        s.paste(derrota(i), (i * D, D))
    o["vida"] = s; acoes.rot, acoes.MANGA[:] = antes, original; _memo.clear(); return o


def projetil(qual, k):
    """Flecha, virote ou faca em um de 16 ângulos. 40x40."""
    t = Image.new("RGBA", (40, 40), (0, 0, 0, 0)); a = k * math.pi / 8; dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    if qual == "faca":
        co.espada(t, 20 - dx * 5, 20 - dy * 5, math.degrees(a), 11); return b.contornar(t, LINHA)
    L = 13 if qual == "flecha" else 8
    for i in range(-L * 2, L * 2):
        b.ponto(t, 20 + dx * i / 2, 20 + dy * i / 2, ov.CLARO[1 if i % 5 else 2] if qual == "flecha" else co.ACO[2])
    for i in range(5):
        for j in range(-4, 5):
            if abs(j) <= 4 - i:
                b.ponto(t, 20 + dx * (L + i * .7) + nx * j * .5, 20 + dy * (L + i * .7) + ny * j * .5, co.ACO[0 if j < 1 else 1])
    for i in range(6 if qual == "flecha" else 4):
        for s in (-1, 1):
            b.ponto(t, 20 - dx * (L - i * .8) + nx * s * 1.6, 20 - dy * (L - i * .8) + ny * s * 1.6, c("#c8483c") if qual == "flecha" else c("#d8c090"))
    return b.contornar(t, LINHA)


def mao_ao_comer():
    """Onde a comida fica em cada quadro, em pixels a partir dos pés."""
    _memo.clear(); return [comer(i)[1] for i in range(10)]


if __name__ == "__main__":
    d = sys.argv[1]; F = folhas(acoes.rot_heroi)
    def amostra(nome, linhas):
        s = Image.new("RGBA", (8 * 100, len(linhas) * 100), (140, 187, 115, 255))
        for r, l in enumerate(linhas):
            for i in range(8):
                s.alpha_composite(F[nome].crop((i * D + 14, l * D + 14, i * D + 114, l * D + 114)), (i * 100, r * 100))
        return s
    for grupo, itens in (("a", (("espada", (2, 7, 12)), ("adagas", (2, 7, 12)), ("lanca", (2, 7, 12)))), ("b", (("martelo", (2, 7)), ("arco", (2, 0)), ("besta", (2,)), ("facas", (2,)), ("cajado", (2, 7, 12)))), ("c", (("grimorio", (2, 7, 12)), ("grimorio_agua", (2, 7, 12)), ("especial", (0, 5, 2, 7)), ("espada", (0, 3))))):
        L = [amostra(*k) for k in itens]; s = Image.new("RGBA", (800, sum(x.height for x in L) + (220 if grupo == "c" else 0)), (140, 187, 115, 255)); y = 0
        for x in L:
            s.alpha_composite(x, (0, y)); y += x.height
        if grupo == "c":
            for i in range(10):
                s.alpha_composite(F["vida"].crop((i * D + 24, 14, i * D + 104, 114)), (i * 80, y))
            for i in range(12):
                s.alpha_composite(F["vida"].crop((i * D + 20, D + 20, i * D + 116, D + 114)), (i % 8 * 98, y + 110)) if i < 8 else None
        s.resize((s.width * 2, s.height * 2), 0).convert("RGB").save(f"{d}/g_{grupo}.png")
