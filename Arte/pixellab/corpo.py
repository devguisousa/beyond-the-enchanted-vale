"""Motor de desenho dos monstros: massas de carne, pelo, casca, lodo e pano, já no tamanho final.

Cada pixel guarda a escala de cores e o tom, e a cor só é resolvida no fim. Assim a linha interna, a
sombra de um membro sobre o outro e o clarão usam sempre as cores da própria criatura. Nada é girado
nem redimensionado depois de desenhado: quem muda é a pose.
"""
import math
import os
import sys
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "teste-visual"))
import cenario as base  # noqa: E402

TAU = 2 * math.pi
LUZ = (-.50, -.68, .54)


class Escala(list):
    """Tons do claro ao escuro, a cor do contorno e o reflexo frio que recorta a silhueta no escuro."""

    def __init__(self, tons, linha="#0b0c16", reflexo=None):
        super().__init__(base.c(k) for k in tons); self.linha = base.c(linha); self.reflexo = base.c(reflexo) if reflexo else None


# ------------------------------------------------------------------ pose e tempo
def entre(a, z, t):
    """Pose no meio do caminho entre outras duas."""
    if isinstance(a, dict):
        return {k: entre(a[k], z[k], t) for k in a}
    if isinstance(a, (tuple, list)):
        return tuple(entre(p, q, t) for p, q in zip(a, z))
    return a if isinstance(a, (str, bool)) or a is None else a + (z - a) * t


def muda(pose, **k):
    return {**pose, **k}


def suave(t):
    return t * t * (3 - 2 * t)


def junta(ax, ay, zx, zy, l1, l2, lado):
    """Cotovelo ou joelho: acha a dobra para que as duas partes caibam entre os pontos."""
    dx, dy = zx - ax, zy - ay; d = max(.01, math.hypot(dx, dy)); k = min(d, l1 + l2 - .2); a = max(-1, min(1, (l1 * l1 + k * k - l2 * l2) / (2 * l1 * k))); s = lado * math.sqrt(1 - a * a)
    ux, uy = dx / d, dy / d; return ax + l1 * (ux * a - uy * s), ay + l1 * (uy * a + ux * s)


def eixo(ox, oy, ang):
    """Coordenadas próprias de uma cabeça ou mão, para inclinar o desenho sem girar pixels."""
    s, k = math.sin(ang), math.cos(ang); return lambda u, v: (ox + u * k - v * s, oy + u * s + v * k)


def curva(pts, passo=3.0):
    p = [pts[0]] + list(pts) + [pts[-1]]; o = []
    for i in range(1, len(p) - 2):
        a, q, r, s = p[i - 1:i + 3]; n = max(1, round(math.hypot(r[0] - q[0], r[1] - q[1]) / passo))
        for k in range(n):
            t = k / n; o.append(tuple(.5 * (2 * q[j] + (r[j] - a[j]) * t + (2 * a[j] - 5 * q[j] + 4 * r[j] - s[j]) * t * t + (3 * q[j] - a[j] - 3 * r[j] + s[j]) * t ** 3) for j in range(len(q))))
    return o + [tuple(pts[-1])]


# ------------------------------------------------------------------ texturas: (ao longo, de través) -> -.5 a .5
def pele(sem, esc=4.5):
    n, n2 = base.ruido(sem, esc), base.ruido(sem + 9, 2.1); return lambda s, k: (n(s + 40, k + 40) - .5) * .85 + (n2(s + 40, k + 40) - .5) * .3


def pelo(sem, comp=7.0, larg=2.3):
    """Tufos que apontam para o fim do membro: a borda entre dois tons vira dente de pelo."""
    n, h = base.ruido(sem, 5), base.ruido(sem + 7, 1)

    def f(s, k):
        q = math.floor(k / larg + (n(s + 30, k + 30) - .5) * 1.6); return ((s / comp + h(q + 60, 3) * 5) % 1 - .5) * .7 + (n(s * .8 + 9, k + 50) - .5) * .5
    return f


def casca(sem, comp=11.0, larg=1.7):
    n, n2 = base.ruido(sem, 1), base.ruido(sem + 5, 4); return lambda s, k: (n(s / comp + 20, k / larg + 30) - .5) * 1.1 + (n2(s + 30, k + 30) - .5) * .35


def lisa(s, k):
    return 0


class Cena:
    """Tela em que cada pixel sabe a escala de cores e o tom."""

    def __init__(self, w, h, chao=999):
        self.w, self.h, self.chao = w, h, chao; self.e = [None] * (w * h); self.t = [0] * (w * h)

    # -------------------------------------------------------------- massa
    def massa(self, cadeias, escala, tex=lisa, forca=.55, luz=0.0, farpa=0.0, passo=6.0, cortes=(.80, .38, -.08, -.52), solda=None, sem=1, linha=1, sombra=True, chapa=1.0, mascara=None, fora=None):
        """União macia de cadeias (x, y, raio[, luz]). farpa: altura dos tufos na beirada. solda: círculos sem linha interna."""
        segs = []
        for ci, cad in enumerate(cadeias):
            cs = curva([tuple(p) + (0.0,) * (4 - len(p)) for p in cad]); s = 0.0; l = []
            for a, z in zip(cs, cs[1:]):
                dx, dy = z[0] - a[0], z[1] - a[1]; q = math.hypot(dx, dy) or .001; l.append((a[0], a[1], max(.3, a[2]), dx, dy, q * q, max(.3, z[2]) - max(.3, a[2]), s, q, a[3], z[3] - a[3])); s += q
            segs.append(l or [(cs[0][0], cs[0][1], cs[0][2], .001, 0, .000001, 0, 0, .001, cs[0][3], 0)])
        todos = [p for cad in cadeias for p in cad]; g = 3 + farpa * 2
        x0, x1 = max(0, int(min(p[0] - p[2] for p in todos) - g)), min(self.w - 1, int(max(p[0] + p[2] for p in todos) + g)); y0, y1 = max(0, int(min(p[1] - p[2] for p in todos) - g)), min(self.h - 1, int(max(p[1] + p[2] for p in todos) + g))
        rnd = base.ruido(sem + 300, 1); ond = base.ruido(sem + 400, 6); m = {}; hyp = math.hypot; sq = math.sqrt
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                perto = []
                for ci, l in enumerate(segs):
                    mf, me = 1e9, None
                    for sg in l:
                        ax, ay, r0, dx, dy, q2, dr, s0, ql, l0, dl = sg; u = ((x - ax) * dx + (y - ay) * dy) / q2; u = 0 if u < 0 else 1 if u > 1 else u
                        vx, vy = x - ax - dx * u, y - ay - dy * u; r = r0 + dr * u; f = hyp(vx, vy) - r
                        if f < mf:
                            mf, me = f, (vx, vy, r, s0 + ql * u, (dx * vy - dy * vx) / ql, l0 + dl * u)
                    if mf < g:
                        perto.append((mf, me, ci))
                if not perto:
                    continue
                pf = min(perto, key=lambda k: k[0]); f0 = pf[0]; soma = nx = ny = nz = lz = 0.0; f = f0
                for fi, (vx, vy, r, s, k, lo), ci in perto:
                    w = math.exp(-(fi - f0) * .55); a, z = vx / r, vy / r; q = a * a + z * z
                    if q > 1:
                        q = sq(q); a, z, q = a / q, z / q, 1
                    soma += w; nx += a * w; ny += z * w; nz += sq(1 - q) * w; lz += lo * w
                if len(perto) > 1:                                      # solda macia entre as massas
                    f -= max(0, 1.6 * (soma - 1)) if soma < 2 else 1.6
                _, (vx, vy, r, s, k, lo), ci = pf
                if farpa:
                    lado = 1 if k > 0 else 2; q = s / passo + rnd(lado * 7 + ci * 3 + 1, 5) * 3; i = math.floor(q); f -= farpa * ((q - i) ** 1.3) * (.35 + 1.1 * rnd(i + 30, lado + ci * 5 + 2)) - farpa * .35
                else:
                    f += (ond(x * .9 + 3, y * .9 + ci) - .5) * min(1.4, r * .2)
                if f > 0:
                    continue
                if mascara and not mascara(x, y):
                    continue
                v = (nx * LUZ[0] + ny * LUZ[1] + nz * LUZ[2] * chapa) / soma + lz / soma + luz + tex(s, k) * forca; t = 0
                for z in cortes:
                    if v < z:
                        t += 1
                m[(x, y)] = t
        self.limpar(m); self.pousar(m, escala, solda, linha, sombra); return m

    @staticmethod
    def limpar(m):
        """Tira pixels soltos: um tom só fica se tiver vizinho igual."""
        for _ in range(2):
            troca = {}
            for (x, y), t in m.items():
                v = [m[p] for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if p in m]
                if v and t not in v:
                    troca[(x, y)] = max(sorted(set(v)), key=v.count)
            m.update(troca)

    def pousar(self, m, escala, solda=None, linha=1, sombra=True):
        """Põe um desenho por cima, com linha escura na borda e sombra curta no que está atrás."""
        w = self.w; e, tt = self.e, self.t; borda = {}; m = {p: v for p, v in m.items() if p[1] <= self.chao}      # nada afunda no chão

        def soldado(x, y):
            return solda and any(math.hypot(x - a, y - z) < r for a, z, r in solda)
        for x, y in m:
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (x + i, y + j)
                if p not in m and 0 <= p[0] < w and 0 <= p[1] < self.h and e[p[1] * w + p[0]] and not soldado(*p):
                    borda[p] = max(borda.get(p, 0), 2 if i + j > 0 else 1)
            if sombra:
                for i, j in ((2, 3), (1, 2)):
                    p = (x + i, y + j)
                    if p not in m and p not in borda and 0 <= p[0] < w and 0 <= p[1] < self.h and e[p[1] * w + p[0]] and not soldado(*p):
                        borda.setdefault(p, 0)
        for (x, y), k in borda.items():
            i = y * w + x; n = len(e[i])
            if n < 3:
                continue
            tt[i] = min(n - 1, tt[i] + 1) if k == 0 else n - 1 if k == 2 or linha > 1 else min(n - 1, max(tt[i] + 2, n - 2)) if linha else tt[i]
            if k and linha > 1:
                e[i], tt[i] = [escala.linha], 0
        for (x, y), t in m.items():
            if 0 <= x < w and 0 <= y < self.h:
                e[y * w + x], tt[y * w + x] = escala, max(0, min(len(escala) - 1, t))

    # -------------------------------------------------------------- traços
    def fio(self, pts, escala, tons=(0, 1), larg=1.0, ponta=1.0, pousa=True, solda=None, linha=1):
        """Garra, mecha, cipó: traço que afina. tons: do começo ao fim."""
        m = {}; cs = curva([(p[0], p[1]) for p in pts], .5); n = len(cs)
        for i, (x, y) in enumerate(cs):
            u = i / max(1, n - 1); w = larg + (ponta - larg) * u; k = tons[min(len(tons) - 1, int(u * len(tons)))]
            for a in range(max(1, round(w))):
                for z in range(max(1, round(w))):
                    p = (int(math.floor(x - w / 2 + a + .5)), int(math.floor(y - w / 2 + z + .5))); s = min(len(escala) - 1, k + (1 if w >= 2 and a + z >= round(w) else 0)); m[p] = min(m.get(p, 9), s)
        self.pousar(m, escala, solda, linha, False) if pousa else self.pousar(m, escala, None, 0, False); return m

    def pt(self, x, y, escala, t=0, dentro=False):
        x, y = int(math.floor(x + .5)), int(math.floor(y + .5))
        if 0 <= x < self.w and 0 <= y < min(self.h, self.chao + 1) and (not dentro or self.e[y * self.w + x]):
            self.e[y * self.w + x], self.t[y * self.w + x] = escala, t

    def bloco(self, x, y, w, h, escala, t=0, dentro=False):
        for j in range(h):
            for i in range(w):
                self.pt(x + i, y + j, escala, t, dentro)

    def escurece(self, pts, n=1):
        """Prega, ruga ou costela: desce o tom do que já está desenhado."""
        for x, y in {(int(math.floor(a + .5)), int(math.floor(z + .5))) for a, z in pts}:
            if 0 <= x < self.w and 0 <= y < self.h and self.e[y * self.w + x]:
                i = y * self.w + x; self.t[i] = max(0, min(len(self.e[i]) - 1, self.t[i] + n))

    def ruga(self, pts, n=1):
        self.escurece(curva(pts, .5), n)

    def cheio(self, x, y):
        x, y = int(math.floor(x + .5)), int(math.floor(y + .5)); return 0 <= x < self.w and 0 <= y < self.h and self.e[y * self.w + x] is not None

    # -------------------------------------------------------------- fim
    def imagem(self, reflexo=True):
        w, h = self.w, self.h; o = Image.new("RGBA", (w, h), (0, 0, 0, 0)); px = o.load(); e, t = self.e, self.t
        for y in range(h):
            for x in range(w):
                k = e[y * w + x]
                if k:
                    cor = k[t[y * w + x]]
                    if reflexo and getattr(k, "reflexo", None) and t[y * w + x] >= len(k) - 3 and x + 1 < w and not e[y * w + x + 1] and t[y * w + x] < len(k) - 1 and y + 1 < h and x and e[y * w + x - 1]:
                        cor = k.reflexo                                 # luz fria que volta da pedra
                    px[x, y] = cor
                else:
                    v = [e[(y + j) * w + x + i] for i, j in ((0, 1), (1, 0), (-1, 0), (0, -1)) if 0 <= x + i < w and 0 <= y + j < h and e[(y + j) * w + x + i]]
                    if v:
                        px[x, y] = getattr(v[0], "linha", (11, 12, 22, 255))
        return o


def brilho(im, x, y, cor, raio=2, forca=.38, so=None):
    """Luz fraca em volta de um olho ou brasa, só sobre o corpo."""
    px = im.load()
    for j in range(-raio, raio + 1):
        for i in range(-raio, raio + 1):
            d = math.hypot(i, j); a, z = int(x + i), int(y + j)
            if .5 < d <= raio + .3 and 0 <= a < im.width and 0 <= z < im.height and px[a, z][3] and (so is None or so(a, z)):
                f = forca * (1 - d / (raio + 1.5)); px[a, z] = tuple(int(p * (1 - f) + q * f) for p, q in zip(px[a, z][:3], cor[:3])) + (255,)
