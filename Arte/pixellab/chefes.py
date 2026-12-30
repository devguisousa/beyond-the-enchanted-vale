"""Os chefes que dão medo: Borius, Dhormyn, Fyxes, Aluzius e as versões novas de Metrius e Fellen.

Cada um parte de uma referência do diretor (pasta jogo referencias/Boss), com desenho próprio. Cada função recebe a pose, e a arma manda nos braços:
a palma fica atrás do cabo, e os dedos fecham na frente dele.
"""
import math
import random
import sys

import corpo as k
from corpo import Cena, Escala, junta
from PIL import Image

NADA = Escala(("#0c0912", "#07050b"), "#040307")
OSSO = Escala(("#f6f2e4", "#d6cdba", "#a3978c", "#6b5f66", "#3b3344"), "#08060d", "#ffffff")


# ------------------------------------------------------------------ ferramentas
def poli(t, P, esc, tom, linha=1, sombra=True):
    """Forma de quinas vivas: lâmina, placa, estilhaço. tom(x, y) diz a cor."""
    if isinstance(t, Grande): P, de = [t.T(*q) for q in P], tom; tom = lambda x, y: de(*t.V(x, y))
    m = {}; ys = [q[1] for q in P]; xs = [q[0] for q in P]
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
            c, j = False, len(P) - 1
            for i in range(len(P)):
                (a, b), (d, e) = P[i], P[j]
                if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b + 1e-9) + a: c = not c
                j = i
            if c and 0 <= x < t.w and 0 <= y < t.h: m[x, y] = max(0, min(len(esc) - 1, int(tom(x, y))))
    t.pousar(m, esc, None, linha, sombra)


class Grande(Cena):
    """A mesma figura, maior. Os pontos crescem, e o pixel continua do tamanho de sempre."""

    def __init__(self, w, h, chao, z, ox, oy):
        super().__init__(w, h, chao); self.z = z; self.T = lambda x, y: (ox + x * z, oy + y * z); self.V = lambda x, y: ((x - ox) / z, (y - oy) / z)

    def massa(self, cadeias, *a, **q):
        return super().massa([[(*self.T(l[0], l[1]), l[2] * self.z, *l[3:]) for l in c] for c in cadeias], *a, **q)

    def fio(self, pts, escala, tons=(0, 1), larg=1.0, ponta=1.0, **q):
        return super().fio([self.T(*l[:2]) for l in pts], escala, tons, larg * (self.z if larg > 1.6 else 1), ponta * (self.z if ponta > 1.6 else 1), **q)

    def pt(self, x, y, *a, **q):
        super().pt(*self.T(x, y), *a, **q)

    def cru(self, x, y, *a, **q):
        super().pt(x, y, *a, **q)


def espinho(t, a, z, larg, esc, claro=0):
    """Ponta reta, com um lado na luz e o outro na sombra."""
    d = math.dist(a, z) + .01; nx, ny = -(z[1] - a[1]) / d * larg, (z[0] - a[0]) / d * larg
    if nx > 0: nx, ny = -nx, -ny
    poli(t, [(a[0] + nx, a[1] + ny), z, (a[0] - nx, a[1] - ny)], esc, lambda x, y: claro if (x - a[0]) * (z[1] - a[1]) - (y - a[1]) * (z[0] - a[0]) < 0 else claro + 2, sombra=False)


def trapo(t, pts, esc, sem, luz=0.0, farpa=1.6, forca=.8):
    t.massa([pts], esc, k.casca(sem, 16, 2.2), luz=luz, farpa=farpa, forca=forca, sem=sem, passo=9)


def mapa(t, linhas, x, y, esc, ang=0.0, brilho=None, escuro=1, meio=True):
    """Rosto feito à mão, meio a meio: do centro para fora. Número é o tom, # é vazio e * é a luz do olho. O lado direito escurece."""
    e = k.eixo(x, y, ang)
    for j, l in enumerate(linhas):
        for i, c in enumerate(l):
            for lado in ((-1, 1) if i and meio else (1,)):
                if c == " ": continue
                q = e(i * lado, j - len(linhas) / 2)
                if c == "#": t.pt(*q, NADA, 1)
                elif c == "*": t.pt(*q, brilho, 0)
                else: t.pt(*q, esc, min(len(esc) - 1, int(c) + (escuro if lado > 0 and i > 1 else 0)))


def luz_em(im, x, y, cor, raio, forca):
    """Clarão em volta de olho, brasa ou lanterna. Em degraus, sem degradê liso."""
    px = im.load()
    for j in range(-raio, raio + 1):
        for i in range(-raio, raio + 1):
            d = math.hypot(i, j) / raio; a, z = int(x + i), int(y + j)
            if d <= 1 and 0 <= a < im.width and 0 <= z < im.height and px[a, z][3]:
                f = forca * (1 - math.floor(d * 4) / 4); px[a, z] = tuple(int(p + (q - p) * f) for p, q in zip(px[a, z][:3], cor)) + (px[a, z][3],)


# ------------------------------------------------------------------ corpo e arma
# f: fase da respiração, da roupa e da aura. b: quanto o tronco desce. dx: inclinação. arma: (x, y, ângulo) a partir do centro. passo: pernas
POSE = dict(f=0.0, b=0.0, dx=0.0, arma=None, passo=0.0, olho=0.0, asa=0.25, uma=False, livre=(0, 0), pega=0.0)


def rosto(t, linhas, x, y, cores, ang=0.0):
    """Rosto pixel a pixel. cores: letra -> (escala, tom). Ponto é vazio."""
    e = k.eixo(x, y, ang)
    for j, l in enumerate(linhas):
        for i, c in enumerate(l):
            if c in cores: t.pt(*e(i - len(l) // 2, j - len(linhas) // 2), *cores[c])


def palma(t, x, y, esc, g, luz=0.0):
    """A parte da mão que fica atrás do cabo. Desenhar antes da arma."""
    t.massa([[(x, y, g * 1.5)]], esc, k.lisa, luz=luz - .16, sem=91)


def dedos(t, x, y, ang, esc, g, lado=1, luz=0.0, cabo=3.0):
    """Quatro dedos e o polegar fechados em volta do cabo. Desenhar depois da arma."""
    e = k.eixo(x, y, ang)
    for q in range(4):
        u = (q - 1.5) * g * .92; t.massa([[(*e(u, -lado * (cabo + g * .4)), g * .50), (*e(u + g * .1, 0), g * .58), (*e(u, lado * (cabo + g * .2)), g * .46)]], esc, k.lisa, luz=luz + .06, sem=93)
    t.massa([[(*e(-g * 2.1, lado * cabo), g * .5), (*e(-g * 1.5, -lado * cabo * .5), g * .44)]], esc, k.lisa, luz=luz, sem=94)


def braco(t, ombro, mao, l1, l2, lado, raios, esc, tex, luz=0.0, farpa=0.0):
    """Ombro, cotovelo e punho. O cotovelo dobra para fora, e o punho termina na palma."""
    d = math.dist(ombro, mao) + .01; g = min(4.5, d * .10); ombro = (ombro[0] + (mao[0] - ombro[0]) / d * g, ombro[1] + (mao[1] - ombro[1]) / d * g)          # a clavícula vai junto
    j = junta(*ombro, *mao, l1, l2, lado); a, b, c = raios
    t.massa([[(*ombro, a), ((ombro[0] + j[0]) / 2, (ombro[1] + j[1]) / 2, (a + b) / 2), (*j, b), ((j[0] + mao[0]) / 2, (j[1] + mao[1]) / 2, (b + c) / 2 + .6), (*mao, c)]], esc, tex, luz=luz, sem=95, farpa=farpa); return j


def aura(im, tons, f, altura=26, sem=5):
    """Línguas de fogo finas que nascem da silhueta e sobem, atrás do corpo. Cada quadro tem o seu desenho."""
    W, H = im.size; p = im.load(); n, n2 = k.base.ruido(sem, 5), k.base.ruido(sem + 1, 13); o = Image.new("RGBA", (W, H)); q = o.load(); giro = f * 2 * math.pi; ox, oy = 9 * math.cos(giro), 9 * math.sin(giro); r = random.Random(sem)
    cheio = lambda x, y: 0 <= x < W and 0 <= y < H and p[x, y][3] > 0
    for x in range(W):
        for y in range(H):
            if not cheio(x, y) or cheio(x, y - 1): continue
            forca = max(0, n(x + 60 + ox, y * .5 + 60 + oy) - .34) * 1.9 * (.35 + n2(x + 30 - oy, y + 30 + ox)); alto = altura * forca + 2.5
            for h_ in range(1, int(alto) + 1):                          # sobe torcendo, e afina na ponta
                u = h_ / alto; xx = x + 2.6 * math.sin(h_ * .28 + y * .1 + giro) * u; yy = y - h_
                if cheio(int(xx), yy) or not (0 <= xx < W and 0 <= yy < H): continue
                c = tons[2 if u < .30 and alto > 7 else 1 if u < .66 else 0]
                if q[int(xx), yy][3] == 0 or tons.index(c) > tons.index(q[int(xx), yy]): q[int(xx), yy] = c
    for _ in range(3):                                                  # tapa furos de um pixel, para a chama não virar poeira
        c = o.copy().load()
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                if not p[x, y][3]:
                    v = [c[a, b] for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if c[a, b][3]]
                    if c[x, y][3] == 0 and len(v) >= 3: q[x, y] = v[0]
                    elif c[x, y][3] and not v: q[x, y] = (0, 0, 0, 0)
    for y in range(1, H - 1):                                           # brilho de um pixel colado ao corpo
        for x in range(1, W - 1):
            if not p[x, y][3] and not q[x, y][3] and (cheio(x - 1, y) or cheio(x + 1, y) or cheio(x, y + 1)): q[x, y] = tons[1]
    for _ in range(W // 6):
        x, y0, v = r.randint(8, W - 9), r.randint(0, H), r.choice((1, 1, 2)); y = int((y0 - f * H * v) % H); xx = int(x + 5 * math.sin(giro + x))
        if not cheio(xx, y) and any(cheio(xx + a, min(H - 1, y + 26)) for a in (-12, 0, 12)): q[xx, y] = tons[3]
    o.alpha_composite(im); return o


RUBRA = ((58, 8, 18, 170), (132, 18, 22, 205), (226, 62, 30, 230), (255, 178, 90, 255))
AZULADA = ((10, 12, 34, 190), (24, 34, 86, 210), (52, 92, 170, 225), (168, 240, 255, 255))
VERDE = ((6, 26, 22, 190), (14, 72, 50, 210), (40, 160, 94, 225), (190, 255, 200, 255))
SANGUE = ((30, 3, 10, 210), (96, 8, 18, 225), (206, 26, 28, 240), (255, 120, 60, 255))
s_ = lambda v: math.sin(v * 2 * math.pi)


# ------------------------------------------------------------------ Borius
CAPA = Escala(("#c4302c", "#8c1a22", "#5a101c", "#340a15", "#1c0710", "#0e0409"), "#050205", "#ff7a4a")
FERRO = Escala(("#8d8088", "#564a54", "#352c36", "#1f1922", "#120d15"), "#050307", "#ff5a34")
LUA = Escala(("#ffb878", "#e2402a", "#9a161e"), "#4a0a12")
ALMA = Escala(("#fff4c8", "#ff7a2c"), "#6a1010")
CAVEIRA_REI = (
    "0000", "000001", "00000011", "000000112", "0000000112", "1000000112", "1100000112", "1110000##2", "211100###2", "3211#####3", "32#######3", "3########3", "2###*####3",
    "2########3", "32######23", "#32####123", "##3222112", "##3111123", "#32111123", "32111123", "1#0#1#13", "2#1#1#23", "#######3", "#######33", "########3", "########3", "########3", "########3", "########3", "#######33", "#######3", "1#1#1#3", "1#2#223", "222233", "33333", "333")


def espada_rei(t, x, y, ang):
    """x, y é a mão. A lâmina sai para um lado, e o cabo passa pela mão e termina no pomo."""
    e = k.eixo(x, y, ang); t.massa([[(*e(-16, 0), 2.8), (*e(14, 0), 2.8)]], CAPA, k.casca(43, 3, 9), luz=-.2, sem=43); t.massa([[(*e(-20, 0), 5)]], FERRO, k.pele(44), sem=44); t.pt(*e(-21, -1), ALMA, 1)
    c, s2 = math.cos(ang), math.sin(ang); atrav = lambda a, b: -(a - x) * s2 + (b - y) * c
    poli(t, [e(16, -7.5), e(94, -5.5), e(114, 0), e(94, 5.5), e(16, 7.5)], Escala(("#f0dcd4", "#a8888c", "#5c4650", "#33232c", "#c81e1c"), "#0a0408", "#ff9a5a"), lambda a, b: 4 if abs(atrav(a, b)) < 1.3 and int((a - x) * c + (b - y) * s2) % 9 < 6 else 0 if atrav(a, b) < -3.4 else 1 if atrav(a, b) < 0 else 2)
    for u, g in ((52, 4), (53, 5), (54, 3), (70, 3), (71, 4), (86, 5), (87, 4)):
        for i in range(g): t.pt(*e(u, 7 - i), NADA, 1, True)
    t.massa([[(*e(20, -23), 2.2), (*e(15, -10), 4), (*e(15, 0), 5), (*e(15, 10), 4), (*e(20, 23), 2.2)]], FERRO, k.pele(41), sem=41)
    for lado in (-1, 1): espinho(t, e(19, lado * 22), e(32, lado * 28), 3, FERRO, 0)


def borius(p=POSE):
    W, H, X, CH = 344, 254, 156, 244; t = Cena(W, H, CH); r = random.Random(7); f, b, dx = p["f"], p["b"], p["dx"]; Y = b; U = X + dx; ax, ay, an = p["arma"] or (52, 108, 1.66); ax, ay = U + ax, ay + Y
    fundo = Image.new("RGBA", (W, H)); px = fundo.load(); cx, cy = U, 60 + Y
    for y in range(H):                                                  # a lua de sangue, com o anel partido que gira
        for x in range(W):
            d = math.hypot(x - cx, y - cy); a = math.atan2(y - cy, x - cx)
            if d < 33: px[x, y] = LUA[0 if d < 24 else 1 if d < 30 else 2]
            elif 40 <= d < 42 and math.sin(a * 5 + .6 + f * 2 * math.pi) > -.72: px[x, y] = LUA[1]
            elif abs(x - cx) < 1.2 and 36 < d < 54 or abs(y - cy) < 1.2 and 36 < d < 58: px[x, y] = LUA[1]
    for i, (fx, fy, g) in enumerate(((26, 122, 9), (12, 146, 10), (20, 172, 12), (10, 194, 11), (30, 216, 13), (44, 236, 13), (70, 242, 14))):
        fy = min(CH - 1, fy + 5 * s_(f + i * .16)); ox, oy = U - 24 + i * 2, 96 + Y + i * 12; mx, my = (ox + fx) / 2, (oy + fy) / 2 - 7 + i + 3 * s_(f + i * .16 + .2)
        trapo(t, [(ox, oy, g), (mx + 8, my, g * .9), ((mx + fx) / 2, (my + fy) / 2 + 3, g * .55), (fx, fy, .4)], CAPA, 80 + i, luz=-.50 + .06 * (i % 2), farpa=2.6)
        for _ in range(3): u = r.uniform(.35, .85); a, c = ox + (fx - ox) * u, oy + (fy - oy) * u; trapo(t, [(a, c, 4), (a - 9, c + 8, 2.4), (a - 20 - r.random() * 8, c + 9 + r.random() * 9, .3)], CAPA, 90 + i, luz=-.55, farpa=1)
    for i, (fx, fy) in enumerate(((236, 210), (226, 228), (208, 242))): trapo(t, [(U + 20, 106 + Y + i * 22, 11), (X + 44, 152 + i * 18, 10), (fx, fy + 3 * s_(f + i * .2), .4)], CAPA, 100 + i, luz=-.55, farpa=2.4)
    for lado, luz in ((1, -.18), (-1, .04)):
        an_ = lado * 5 * s_(p["passo"]) if p["passo"] else 0; pe = CH - 5 - max(0, an_) * 1.2
        t.massa([[(X + lado * 15, 162 + Y, 13), (X + lado * 21, 194 + Y * .5, 10), (X + lado * 22, pe - 9, 8), (X + lado * 25, pe, 7)]], FERRO, k.pele(21), luz=luz, sem=21); t.massa([[(X + lado * 21, 191 + Y * .5, 8.5), (X + lado * 22, 198 + Y * .5, 7)]], FERRO, k.pele(22), luz=luz + .2, sem=22); espinho(t, (X + lado * 23, 191 + Y * .5), (X + lado * 33, 171), 4, FERRO, 0)
        for d in (-6, 0, 6): espinho(t, (X + lado * 25 + d, pe), (X + lado * 27 + d * 1.6, pe + 6), 3, FERRO, 0)
    t.massa([[(U, 114 + Y, 22), (U - dx * .3, 142 + Y, 17), (X, 178, 20), (X - 1, 214, 24), (X - 2, CH - 6, 25)]], CAPA, lambda q1, q: math.sin(q * .72 + 1.6 * math.sin(q1 * .035 + f * 2 * math.pi)) * .5, forca=.95, luz=-.22, sem=31, farpa=1.2)
    for u in range(-22, 24, 5): espinho(t, (X + u, CH - 7), (X + u + r.randint(-2, 2), CH), 3, CAPA, 3)
    for i, (hx, hy, a) in enumerate(((X - 13, 207, -.5), (X + 8, 219, .35), (X - 4, 190, -.1), (X + 15, 196, .6))):          # mãos de quem ele guardou
        e = k.eixo(hx, hy + 1.5 * s_(f + i * .25), a + .12 * s_(f + i * .3)); t.massa([[(*e(0, 5), 2.4), (*e(0, 0), 3)]], OSSO, k.lisa, luz=-.5, sem=33)
        for v in (-3, -1, 1, 3): t.fio([e(v * .8, -1), e(v * 1.3, -5), e(v * 1.2, -8 + abs(v) * .6)], OSSO, (2, 2, 1), 1.2, 1)
    t.massa([[(U - 13, 100 + Y, 13), (U, 106 + Y, 15), (U + 13, 100 + Y, 13)], [(U, 106 + Y, 15), (U, 130 + Y, 14)]], FERRO, k.pele(35), luz=-.12, sem=35)
    for q in range(5):
        for l_, tt in ((-1, (0, 1, 2)), (1, (2, 2, 3))): t.fio([(U + l_ * (17 - q), 106 + Y + q * 7), (U + l_ * 6, 112 + Y + q * 7), (U, 108 + Y + q * 7)], FERRO, tt, 2, 1.4)
    poli(t, [(U, 94 + Y), (U + 2.6, 106 + Y), (U + 13, 109 + Y), (U + 2.6, 112 + Y), (U, 150 + Y), (U - 2.6, 112 + Y), (U - 13, 109 + Y), (U - 2.6, 106 + Y)], LUA, lambda x, y: 0 if abs(x - U) < 1.4 else 1)
    # o braço da espada termina na palma; o cabo passa por ela, e os dedos fecham na frente
    braco(t, (U + 24, 100 + Y), (ax, ay), 30, 30, 1, (9, 7.4, 5.4), FERRO, k.pele(45), -.08); palma(t, ax, ay, OSSO, 5); espada_rei(t, ax, ay, an); dedos(t, ax, ay, an, OSSO, 5, 1, -.02, 2.6)
    # o outro, solto, com garras compridas demais
    gx, gy = U - 43 + p["livre"][0], 158 + Y + p["livre"][1]; jg = braco(t, (U - 25, 100 + Y), (gx, gy), 32, 32, 1, (10, 7.6, 5), FERRO, k.pele(47), .06); espinho(t, (U - 45, 126 + Y), (U - 62, 113 + Y), 4, FERRO, 0)
    dg = k.eixo(gx, gy, math.atan2(gy - jg[1], gx - jg[0])); abre_ = 1 + min(1, abs(p["livre"][1]) / 40)
    for v, c in ((-5, 24), (-1.6, 30), (1.8, 28), (5, 21)): w = v * abre_; t.fio([dg(0, v), dg(c * .45, w * 1.7), dg(c * .75, w * 1.5)], OSSO, (1, 2), 3, 2.4); t.fio([dg(c * .72, w * 1.5), dg(c, w * 1.0)], CAPA, (0, 1), 2.4, .6)
    t.massa([[(U + 18, 90 + Y, 9), (U + 28, 96 + Y, 8), (U + 32, 104 + Y, 5)]], FERRO, k.pele(51), luz=-.02, sem=51); espinho(t, (U + 28, 90 + Y), (U + 41, 75 + Y), 4, FERRO, 0); espinho(t, (U + 33, 97 + Y), (U + 46, 90 + Y), 3, FERRO, 0)
    for a, c, d, e_, g in ((-20, 86, -24, 50, 4.6), (-28, 88, -42, 54, 5), (-34, 92, -58, 66, 5), (-37, 98, -66, 84, 4.4), (-14, 84, -12, 62, 3.6), (-24, 88, -33, 62, 3.6)): espinho(t, (U + a, c + Y), (U + d, e_ + Y), g, FERRO, 0)
    t.massa([[(U - 18, 90 + Y, 10), (U - 29, 95 + Y, 11), (U - 37, 105 + Y, 7)]], FERRO, k.pele(53), luz=.10, sem=53); t.massa([[(U - 24, 102 + Y, 6), (U - 35, 111 + Y, 6)]], FERRO, k.pele(54), sem=54)
    t.massa([[(U - 20, 90 + Y, 7), (U, 100 + Y, 9), (U + 19, 90 + Y, 7)]], CAPA, k.casca(55, 9, 2.4), luz=-.06, sem=55, farpa=1); t.massa([[(U, 47 + Y, 14), (U, 62 + Y, 16), (U, 82 + Y, 14)]], CAPA, k.casca(57, 14, 2.4), luz=-.30, sem=57)
    t.massa([[(U, 58 + Y, 11.4), (U, 78 + Y, 9.6)]], NADA, k.lisa, sem=58); mapa(t, CAVEIRA_REI, U, 67 + Y, OSSO, 0, ALMA)
    for i in range(27): u = -14 + i * 1.08; w = 47 + Y + 2.6 * math.cos(u / 14 * 1.5) + math.sin(i * 1.9); t.pt(U + u, w, FERRO, 2); t.pt(U + u, w + 1, FERRO, 4); t.pt(U + u, w - 1, FERRO, 1)
    for u, h_, inc in ((-13, 11, -7), (-9, 15, -4), (-5, 12, -2), (-1, 19, 0), (4, 12, 2), (8, 16, 4), (12, 10, 7)): espinho(t, (U + u, 48 + Y), (U + u + inc, 48 + Y - h_), 2.2, FERRO, 1)
    for u, w, n in ((-7, 52, 9), (-3, 52, 6), (5, 52, 13)):
        for i in range(n): t.pt(U + u, w + Y + i, CAPA, 1 if i < n - 2 else 0, True)
    im = t.imagem(); fundo.alpha_composite(im); fundo = aura(fundo, SANGUE, f, 30 + 16 * p["olho"], 11)
    for lado in (-1, 1): x, y = int(U + lado * 4), int(61 + Y); luz_em(fundo, x, y, (255, 70, 24), 4 + int(3 * p["olho"]), .42); fundo.putpixel((x, y), (255, 244, 200, 255)); fundo.putpixel((x, y + 1), (255, 130, 50, 255))
    luz_em(fundo, U, 110 + Y, (255, 90, 30), 18, .34); return fundo


# ------------------------------------------------------------------ Dhormyn
CARNE = Escala(("#86707a", "#5e4a58", "#402f42", "#2a1e30", "#1a1221", "#0f0a15"), "#070409", "#ff7a3c")
FERRUGEM = Escala(("#e4dcd4", "#a39a9a", "#6c636c", "#463b49", "#291f30"), "#07060a", "#ffffff")
CABO = Escala(("#a87650", "#774d36", "#4c2f27", "#2b1a1a"), "#0a0608")
BRASA = Escala(("#fff0b0", "#ff9a3c", "#e0401c", "#7c1812"), "#2a0808")
CAVEIRA_BOI = (
    "00000001", "0000000011", "00000000112", "000000001123", "1000000112##", "11000011####", "11000112#*###", "21000112#**##3", "2100001######3", "31000011####23", "10000011233", "1100000112", "2100000113", "210000012", "#21000113", "##1000123", "##2100123", "#31000123", "3211001#3", "33110##3", "4321###3", "#1#1#13", "#2#2#23", "######", "1#1#13", "22223", "3333")


def machado(t, x, y, ang):
    """x, y é o meio do cabo. A lâmina fica na ponta, toda na frente do corpo."""
    e = k.eixo(x, y, ang); t.massa([[(*e(-66, 0), 3.6), (*e(104, 0), 3.8)]], CABO, k.casca(21, 5, 9), sem=21); t.massa([[(*e(-68, 0), 6.4)]], FERRUGEM, k.pele(23), sem=23)
    for u in (-26, -22, -18, 26, 30, 34): t.fio([e(u, -3.6), e(u + 2, 3.8)], FERRUGEM, (2, 4), 1.6, 1.4)
    c, s2 = math.cos(ang), math.sin(ang); fundo_ = lambda a, b: -(a - x) * s2 + (b - y) * c; n = k.base.ruido(25, 5)
    poli(t, [e(78, 3), e(70, 16), e(58, 31), e(68, 34), e(72, 40), e(80, 37), e(87, 43), e(95, 38), e(102, 42), e(108, 36), e(122, 34), e(112, 18), e(104, 3)], FERRUGEM, lambda a, b: 0 if fundo_(a, b) > 31 else 1 + int(n(a, b) * 2.6))
    poli(t, [e(82, -3), e(87, -14), e(91, -30), e(95, -14), e(100, -3)], FERRUGEM, lambda a, b: 1 if (a - x) * c + (b - y) * s2 < 91 else 3); t.massa([[(*e(80, 0), 6), (*e(102, 0), 6)]], FERRUGEM, k.pele(27), luz=-.1, sem=27); espinho(t, e(106, 0), e(120, 0), 3.4, FERRUGEM, 1); r = random.Random(3)
    for q in range(18): t.pt(*e(r.uniform(66, 114), r.uniform(22, 36)), BRASA, 3, True)


def dhormyn(p=POSE):
    W, H, X, CH = 320, 250, 146, 240; t = Cena(W, H, CH); r = random.Random(3); f, Y, U = p["f"], p["b"] + 48, X + p["dx"]; ax, ay, an = p["arma"] or (0, 150, -.36); ax, ay = U + ax, ay + p["b"]; e = k.eixo(ax, ay, an); me, md = e(-42, 0), e(26 - p["pega"] * 38, 0)
    for lado, luz in ((1, -.24), (-1, -.04)):
        ps = 7 * s_(p["passo"]) * lado if p["passo"] else 0; pe = CH - max(0, ps)
        t.massa([[(X + lado * 16 + p["dx"] * .5, 124 + Y, 16), (X + lado * 38, 142 + Y * .98, 14), (X + lado * 28, pe - 26, 8), (X + lado * 34, pe - 11, 8)]], CARNE, k.pelo(11, 9, 3), luz=luz, farpa=1.6, sem=11)
        poli(t, [(X + lado * 25, pe - 14), (X + lado * 43, pe - 14), (X + lado * 49, pe), (X + lado * 36, pe), (X + lado * 35, pe - 8), (X + lado * 33, pe), (X + lado * 22, pe)], CABO, lambda x, y: 2 if y > pe - 8 else 1)
    for i in range(9): u = -26 + i * 6.4; t.fio([(U + u, 116 + Y), (U + u * 1.1 + 3 * s_(f + i * .13), 134 + Y), (U + u * 1.05 + 5 * s_(f + i * .13 + .1), 142 + Y + r.randint(0, 18))], CARNE, (2, 3, 4), 4, 1.6)
    t.massa([[(U - 38, 66 + Y, 25), (U, 50 + Y, 30), (U + 38, 66 + Y, 25)], [(U, 60 + Y, 30), (U, 96 + Y, 24), (U, 118 + Y, 22)]], CARNE, k.pele(13), luz=-.06, sem=13, forca=.8)
    for i in range(13): u = -54 + i * 9; h_ = 44 - 24 * math.cos(u / 60 * 1.4) + Y; espinho(t, (U + u, h_ + 13), (U + u * 1.16, h_ - 12 - 6 * (i % 3)), 4, OSSO, 2)
    t.massa([[(U, 78 + Y, 17), (U, 102 + Y, 15)]], NADA, k.lisa, sem=15); t.massa([[(U, 90 + Y, 7 + s_(f)), (U, 100 + Y, 5 + s_(f))]], BRASA, k.pele(17), luz=-.25, sem=17)
    for q in range(6):
        for lado in (-1, 1): y = 74 + Y + q * 7; g = 21 - q * 1.7 + 1.4 * s_(f); t.fio([(U + lado * g, y - 6), (U + lado * (g - 3), y + 2), (U + lado * (g * .42), y + 5), (U + lado * 2.5, y + 1)], OSSO, (1, 1, 2) if lado < 0 else (2, 3, 3), 3.6, 1.2)
    # braços até o cabo, palmas atrás, machado, dedos na frente
    alto = ay < 90
    for lado, m_, luz in ((1, md, -.16), (-1, me, .04)):
        o = (U + lado * 50, 74 + Y); braco(t, o, m_, 40, 42, lado * (1 if alto else -1), (19, 12, 8), CARNE, k.pele(29), luz); palma(t, *m_, OSSO, 5.4, luz)
    def cabeca():
        for lado in (-1, 1): t.massa([[(U + lado * 9, 44 + Y, 6), (U + lado * 28, 42 + Y, 5.6), (U + lado * 41, 30 + Y, 4.2), (U + lado * 38, 13 + Y, 2.4), (U + lado * 33, 4 + Y, .6)]], OSSO, k.casca(33, 6, 5), luz=-.06 if lado < 0 else -.24, sem=33)
        t.massa([[(U, 50 + Y, 13), (U, 66 + Y, 9)]], NADA, k.lisa, sem=35); mapa(t, CAVEIRA_BOI, U, 58 + Y, OSSO, 0, BRASA)
        for u, w, n in ((-3, 70, 9), (2, 71, 14), (5, 69, 6), (-6, 68, 5)):
            for i in range(n): t.pt(U + u, w + Y + i, BRASA, 3)
    cabeca(); machado(t, ax, ay, an)
    for lado, m_, luz in ((1, md, -.10), (-1, me, .06)): dedos(t, *m_, an, OSSO, 5.4, 1, luz, 3.8)
    im = aura(t.imagem(), RUBRA, f, 24 + 16 * p["olho"], 21)
    for lado in (-1, 1): x, y = int(U + lado * 9), int(51 + Y); luz_em(im, x, y, (255, 90, 30), 6 + int(4 * p["olho"]), .55); im.putpixel((x, y), (255, 244, 190, 255)); im.putpixel((x, y + 1), (255, 154, 60, 255))
    luz_em(im, U, 94 + Y, (255, 110, 40), 20, .34); return im


# ------------------------------------------------------------------ Fyxes
PELE_F = Escala(("#f2d2c6", "#d3a49c", "#a27478", "#6f4c5c", "#432f42"), "#120912", "#d9a0ff")
PANO = Escala(("#5b5568", "#3a3547", "#262230", "#17141f", "#0c0a12"), "#050408", "#b27cff")
ROXO = Escala(("#a867b4", "#7a4290", "#54296a", "#351a48", "#1f0f2c"), "#0b0512", "#e0a0ff")
CAB_F = Escala(("#e2b4ea", "#bd84cf", "#9159ae", "#653c86", "#40265c"), "#160b22", "#f6dcff")
OURO = Escala(("#ffe0a0", "#d09a48", "#8c5c2c", "#4e301e"), "#0c0606")
LAMINA = Escala(("#ffffff", "#d9d3ec", "#9288b4", "#4d4668", "#b45cff"), "#0a0a12", "#e8c8ff")
CHIFRE_F = Escala(("#6d5a78", "#453650", "#2b2036", "#181022", "#0c0813"), "#050308", "#d48cff")
ESCAMA = Escala(("#e6dcf2", "#bdaed6", "#8f7db4", "#64528c", "#3e315e"), "#150d24", "#f4e8ff")
VENENO = Escala(("#fff2ff", "#ff8ad8", "#b02c9c"), "#30082c")
VIOLETA = ((30, 8, 44, 180), (84, 26, 110, 205), (178, 62, 196, 225), (255, 190, 255, 255))
ROSTO_F = ("......000......", "....0000000....", "...000000000...", "..00000m00001..", "..0000mMm0001..", "..00000m00001..", "..0bb00000bb1..", "..00bbb0bbb01..", "..0lll000lll1..", "..0wrR010Rrw1..", "..00rr010rr01..", "..10000100001..", "...000011001...", "...100011001...", "...1000000 1...", "....10vvv01....", "....110V011....", ".....10001.....", "......111......")


def katana(t, x, y, ang):
    e = k.eixo(x, y, ang); c, s2 = math.cos(ang), math.sin(ang); atrav = lambda a, b: -(a - x) * s2 + (b - y) * c; corre = lambda a, b: (a - x) * c + (b - y) * s2
    t.massa([[(*e(-19, 0), 2.3), (*e(9, 0), 2.3)]], PANO, k.casca(69, 3, 9), sem=69)
    for u in range(-17, 9, 4): t.pt(*e(u, 0), ROXO, 0, True); t.pt(*e(u + 1, 0), ROXO, 1, True)
    poli(t, [e(11, -2.6), e(50, -3.4), e(88, -5), e(101, -8), e(92, -1), e(50, 1.6), e(11, 2.4)], LAMINA, lambda a, b: 0 if atrav(a, b) < -1.6 - corre(a, b) * .02 else 4 if int(corre(a, b)) % 13 < 2 else 1 if atrav(a, b) < 0 else 2); t.massa([[(*e(10, -5), 2), (*e(10, 5), 2)]], OURO, k.lisa, sem=67)


BRONZE = Escala(("#8a7aa8", "#5f4f80", "#41345e", "#2a2040", "#180f28"), "#080410", "#e0b0ff")
NOITE = Escala(("#6e3a86", "#4a2464", "#311646", "#1f0d30", "#12071d"), "#07030c", "#d088ff")


OBSID = Escala(("#a48cc4", "#6c568e", "#443562", "#2a2042", "#170f28", "#0b0716"), "#040208", "#e89cff")
BARRIGA = Escala(("#f2e4e8", "#cfb4c8", "#9c7f9e", "#665072", "#3a2b48"), "#0c0714", "#ffe0ff")


def escamas(sem, z=1.0):
    """Uma escama por cima da outra: clara na frente, escura na beira de trás, em fileiras desencontradas."""
    h = k.base.ruido(sem, 1); a, b = 8.4 * z, 6.0 * z

    def f(c, q):
        fila = math.floor(q / b); col = math.floor(c / a + (fila % 2) * .5); lx = c / a + (fila % 2) * .5 - col - .5; ly = q / b - fila - .5; d = math.hypot(lx * 1.05 + .22, ly * 1.1)
        return -.75 if d > .60 else .42 - 1.15 * d + (h(col + 50, fila + 30) - .5) * .5
    return f


def cabeca_naja(t, x, y, ang, boca, f):
    """Máscara de osso com chifres, olho em fenda, duas fileiras de dentes e um capelo com desenho que acende."""
    e = k.eixo(x, y, ang); q = boca * .50; ac = k.eixo(*e(-8, -3), ang - q * .55); ab = k.eixo(*e(-8, 6), ang + q * 1.05); g = 15 + 21 * boca; n = k.base.ruido(77, 4)
    cap = [e(-52, -13), e(-44, -16 - g * .7), e(-30, -20 - g), e(-14, -20 - g * .72), e(2, -16), e(4, 14), e(-12, 18 + g * .66), e(-28, 18 + g * .95), e(-44, 15 + g * .6), e(-54, 12)]
    poli(t, cap, OBSID, lambda a, b: 1.6 + 2.2 * math.dist((a, b), e(-14, 0)) / (34 + g) + (n(a, b) - .5) * 1.5)
    for v in range(6): u = -48 + v * 9; t.fio([e(u + 4, -13 - g * (.55 + .4 * math.sin(v / 5 * math.pi))), e(u, 0), e(u + 4, 13 + g * (.5 + .4 * math.sin(v / 5 * math.pi)))], OBSID, (1, 3, 1), 1.6, 1)
    for lado in (-1, 1):                                                # o desenho do capelo
        o_ = e(-27, lado * (13 + g * .45)); t.massa([[(*o_, 5.6 + 2 * boca)]], VENENO, k.pele(71), luz=-.12, sem=71); t.massa([[(*o_, 2.8 + boca)]], NADA, k.lisa, sem=72)
    if boca > .12:                                                      # por dentro: céu da boca, língua e a fileira de trás
        poli(t, [e(-4, -2), ac(30, 4), ac(52, 3), e(30, 4 + 8 * boca), ab(50, -3), ab(26, -3), e(-4, 8)], VENENO, lambda a, b: 2 if n(a, b) > .42 else 1); poli(t, [e(-2, 0), e(16, 1), e(16, 6), e(-2, 7)], NADA, lambda a, b: 0)
        t.fio([ab(10, -5), ab(28, -9), ab(46, -8 + 3 * s_(f * 2)), ab(60, -13 + 5 * s_(f * 2 + .2))], VENENO, (0, 1), 3, 1); t.fio([ab(50, -9 + 3 * s_(f * 2)), ab(62, -4 + 4 * s_(f * 2 + .1))], VENENO, (0,), 1.6, 1)
    t.massa([[(*ab(-4, 4), 9), (*ab(16, 4), 7.6), (*ab(36, 3), 5.4), (*ab(50, 1), 2.6)]], OBSID, escamas(73, .8), luz=-.02, sem=73); t.massa([[(*ab(8, 7), 4.4), (*ab(30, 6), 3.6), (*ab(46, 3), 2)]], BARRIGA, k.casca(74, 5, 9), luz=-.16, sem=74)
    if boca > .12: [espinho(t, ab(14 + v * 6.4, -1), ab(12 + v * 6.4, -8 - 2.4 * (v % 2)), 1.8, OSSO, 0) for v in range(6)]
    # crânio: base de escamas e, por cima, a máscara de osso rachada
    t.massa([[(*ac(-14, 1), 17), (*ac(4, -2), 17.4), (*ac(22, 0), 12.6), (*ac(40, 2), 8), (*ac(53, 3), 4.6)]], OBSID, escamas(75, .8), luz=.0, sem=75)
    poli(t, [ac(-12, -12), ac(2, -20), ac(16, -17), ac(34, -9), ac(52, -3), ac(59, 2), ac(54, 6), ac(36, 3), ac(26, 4), ac(18, -3), ac(6, -2), ac(-2, 3), ac(-10, 0)], OSSO, lambda a, b: .4 + 2.6 * max(0, ((b - y) * math.cos(ang) - (a - x) * math.sin(ang) + 18) / 26) + (n(a * .7, b) - .5) * 1.7)
    for pts in ([ac(20, -15), ac(23, -8), ac(21, -4)], [ac(36, -8), ac(35, -3), ac(39, 1)], [ac(4, -19), ac(7, -13), ac(4, -8)]): t.fio(pts, OSSO, (3, 4), 1.2, 1)
    t.massa([[(*ac(50, -1), 2.2)]], NADA, k.lisa, sem=76); t.fio([ac(8, 8), ac(24, 9), ac(42, 8), ac(55, 6)], OBSID, (5, 4), 1.8, 1.2)
    ox, oy = ac(12, 0); oe = k.eixo(ox, oy, ang - q * .55 + .22); poli(t, [oe(-10, 1), oe(-4, -6), oe(6, -5), oe(12, 1), oe(4, 5), oe(-5, 5)], NADA, lambda a, b: 0); poli(t, [oe(-7, 1), oe(-2, -4), oe(5, -3), oe(9, 1), oe(3, 3.4), oe(-3, 3.6)], VENENO, lambda a, b: 0 if math.dist((a, b), (ox, oy)) < 3.4 else 1); t.fio([oe(1, -3.6), oe(1, 3.6)], NADA, (0,), 2, 1.4)
    for u, c, g_ in ((20, 15, 2.6), (30, 12, 2.2), (47, 21, 2.9), (54, 14, 2.2)) if boca > .12 else ((24, 7, 1.8), (34, 7, 1.8), (46, 11, 2.2)): espinho(t, ac(u, 6), ac(u - 4, 6 + c), g_, OSSO, 0)
    for a_, b_, c_ in (((-4, -15), (-26, -38), 5.6), ((6, -19), (-10, -36), 3.8), ((-12, -8), (-34, -20), 4)): m_ = ((a_[0] + b_[0]) / 2 + 3, (a_[1] + b_[1]) / 2 - 5); t.massa([[(*ac(*a_), c_), (*ac(*m_), c_ * .8), (*ac(*b_), .5)]], CHIFRE_F, k.casca(78, 4, 9), luz=.16, sem=78)
    return (ox, oy)


def serpente(W, H, X, G, f, ergue, bote, dx):
    """Uma naja maior que a dona. Enrola-se no chão atrás dela, sobe por trás e arma o bote por cima. A onda corre da cauda para a cabeça."""
    t = Cena(W, H, G); o = lambda q, a: a * s_(f + q); P = lambda x, y, r_, q=0.0, a=0.0: (X + x + o(q, a), G + y + o(q + .2, a * .6), r_); puxa = lambda a, z, u: tuple(p_ + (q_ - p_) * u for p_, q_ in zip(a, z)); vol = lambda q: 1 + .07 * s_(f * 1 - q)
    solo = [P(-160, -3, .8), P(-138, -7, 3.6, 0, 3), P(-108, -12, 8, .05, 3), P(-66, -18, 12.6), P(-8, -26, 16), P(50, -27, 18.4), P(100, -27, 20 * vol(.1)), P(136, -46, 20 * vol(.2)), P(130, -80, 20 * vol(.3)), P(84, -98, 19), P(24, -100, 19)]
    c = puxa(puxa((70, -248), (12, -256), ergue), (138, -138), bote); g1 = puxa(puxa((-92, -212), (-102, -206), ergue), (-74, -218), bote); g2 = puxa(puxa((-44, -244), (-76, -240), ergue), (4, -244), bote); g3 = puxa(puxa((14, -254), (-32, -262), ergue), (78, -214), bote)
    pesc = [P(20, -100, 19), P(-46, -108, 20 * vol(.5)), P(-92, -130, 21 * vol(.6), .15, 2), P(-110, -170, 20.6 * vol(.7), .25, 3.4), P(*g1, 19.6, .35, 4), P(*g2, 18.4, .45, 4.6), P(*g3, 17, .55, 5), P(c[0] - 22, c[1] + 2, 15.6, .65, 5)]
    olhos = []
    for cad, sem, luz, pula in ((solo, 92, -.12, 0), (pesc, 93, .04, 7)):
        t.massa([cad], OBSID, escamas(sem, 1.0), luz=luz, forca=1.0, cortes=(.86, .46, .06, -.34, -.72), sem=sem); cs = k.curva([q[:3] for q in cad], 9); normal = lambda a, b: ((b[1] - a[1]) / (math.dist(a[:2], b[:2]) + .01), -(b[0] - a[0]) / (math.dist(a[:2], b[:2]) + .01))
        dentro_ = [(a[0] - normal(a, b)[0] * a[2] * .66, a[1] - normal(a, b)[1] * a[2] * .66, a[2] * .36) for a, b in zip(cs, cs[1:]) if a[2] > 7]                # barriga em placas, do lado de dentro
        t.massa([dentro_], BARRIGA, lambda c_, q: .15 if c_ % 9 > 1.8 else -1.1, luz=luz - .12, forca=.8, sem=sem + 5, linha=0)
        for i, (a, b) in enumerate(zip(cs, cs[1:])):
            nx, ny = normal(a, b); tx, ty = -ny, nx
            if a[2] < 9 or i < pula: continue
            if i % 3 == 0:                                              # runa acesa no meio do dorso
                m = (a[0] + nx * a[2] * .22, a[1] + ny * a[2] * .22); w = 3.6; poli(t, [(m[0] + tx * w * 1.5, m[1] + ty * w * 1.5), (m[0] + nx * w, m[1] + ny * w), (m[0] - tx * w * 1.5, m[1] - ty * w * 1.5), (m[0] - nx * w, m[1] - ny * w)], VENENO, lambda x, y, m=m: 0 if math.dist((x, y), m) < 1.5 else 1 if (i // 3 + int(f * 6)) % 3 else 2); olhos.append(m)
            if cad is pesc and i < len(cs) - 5: l = 9 + 7 * (i % 2); espinho(t, (a[0] + nx * a[2] * .84, a[1] + ny * a[2] * .84), (a[0] + nx * (a[2] + l) - tx * l * .8, a[1] + ny * (a[2] + l) - ty * l * .8), 4 if i % 2 else 3, CHIFRE_F, 0)
    olho = cabeca_naja(t, X + c[0] + o(.7, 5), G + c[1] + o(.85, 4), .10 + .07 * s_(f + .75) - .20 * ergue + .46 * bote, max(ergue * .85, bote), f); im = t.imagem()
    for m in olhos: luz_em(im, *m, (220, 90, 230), 9, .34)
    return im, olho


def escurece_atras(im, frente, n=4):
    """Contorno de sombra em volta de quem está na frente, para a figura não se perder na de trás."""
    a = frente.getchannel("A"); W, H = im.size; m = a.load(); px = im.load()
    for y in range(H):
        for x in range(W):
            if m[x, y] or not px[x, y][3]: continue
            d = next((v for v in range(1, n + 1) if any(0 <= x + i * v < W and 0 <= y + j * v < H and m[x + i * v, y + j * v] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)))), 0)
            if d: f = .42 + .14 * d; px[x, y] = tuple(int(v * f) for v in px[x, y][:3]) + (px[x, y][3],)
    return im


def fyxes(p=POSE):
    """Ela e a serpente são duas figuras: a cobra fica sempre atrás, e nada das duas se cruza."""
    W, H, X, G = 404, 306, 190, 298; ergue = max(0, (p["asa"] - .3) / .7); bote = min(1, max(0, p["dx"] - 5) / 8) if p["olho"] else 0
    im, olho = serpente(W, H, X, G, p["f"], ergue, bote, p["dx"]); ela = corpo_fyxes(p); im = escurece_atras(im, ela); im.alpha_composite(ela); luz_em(im, *olho, (255, 110, 220), 14, .5); return aura(im, VIOLETA, p["f"], 24 + 14 * p["olho"], 31)


FACE_F = ("....3222222......", "...320000001.....", "..3200000M001....", "..320000MmM001...", ".32000000M0001...", ".320000000000 1..", ".32bb00000000b1..", ".3200bbb000bbb1..", ".32000000000001..", ".321llll000lll1..", ".32slwRrl0lwRrl..", ".321swRr000wRrs..", ".3210sss0010ss1..", ".33100000001001..", "..3100000001101..", "..33100000022 1..", "...3100000000 1..", "...33100vvvv01...", "....3310VVV001...", "....3331000001...", ".....333100011...", "......3331111....", ".......33222.....")


def corpo_fyxes(p=POSE):
    X, CH = 138, 224; t = Grande(404, 306, 298, 1.17, 190 - 138 * 1.17, 298 - 224 * 1.17); W = 404; f, Y, U = p["f"], p["b"] + 14, X + p["dx"]; duas = p["arma"] is not None and not p["uma"]; ax, ay, an = p["arma"] or (-40, 124, 2.30); ax, ay = U + ax, ay + Y; HX, HY = U + p["dx"] * .3 - 1, 44 + Y; Q = U * .8 + X * .2 + 3 + 1.2 * s_(p["f"] + .35)
    ergue = max(0, (p["asa"] - .3) / .7); bote = min(1, max(0, p["dx"] - 5) / 8) if p["olho"] else 0; o = lambda q, a: a * s_(f + q); r = random.Random(4); L = max(-.4, min(1, p["dx"] / 12)) if p["olho"] else 0; torce = 2.4 - p["dx"] * .28 + .8 * s_(f + .1)      # L: o passo do golpe
    fio_ouro = lambda pts, g=1.4: t.fio(pts, OURO, (0, 1, 2), g, 1)
    # capa em tiras, com forro mais claro, atrás de tudo
    for i, (a, fx, fy, g) in enumerate(((-16, -56, 176, 9), (-14, -44, 204, 10), (-8, -26, 219, 11), (8, 26, 220, 11), (15, 48, 206, 10), (18, 62, 178, 9))):
        v, b = o(i * .13, 5), o(i * .13 + .2, 3); trapo(t, [(U + a, 78 + Y, 8), (U + a * 1.9 + (fx - a) * .3, 118 + Y, g), (U + fx * .8 + v * .6 - p["dx"] * .4, fy - 34, g * .8), (U + fx + v - p["dx"] * .8, min(CH - 1, fy + b), .5)], NOITE, 111 + i, luz=(-.10, .06, -.2, -.24, .0, -.16)[i], farpa=2.6)
    # cabelo em mechas separadas, que ondulam e enrolam na ponta
    for i, (a, b, g) in enumerate(((-15, 146, 5), (-9, 162, 5.6), (-2, 154, 6), (5, 170, 6.4), (11, 160, 6), (17, 150, 5.4), (22, 136, 4.8))): v = lambda q: (3 + i * .6) * s_(f + q + i * .09) - p["dx"] * .5 * q; t.massa([[(HX + a * .6, HY - 5, 6), (HX + a * 1.05, HY + 26, g), (U + a * 1.3 + v(.3), 104 + Y, g), (U + a * 1.6 + v(.6), 130 + Y, g * .8), (U + a * 1.7 + v(.9), b - 6 + Y, g * .45), (U + a * 1.7 + 6 + v(1), b + Y, .4)]], CAB_F, k.casca(41 + i, 19, 1.7), luz=-.26 + .12 * (i % 3), farpa=.8, sem=41 + i, forca=1.0)
    # pernas em contraposto: uma sustenta, a outra vai à frente, com greva de placas
    for lado, luz, afasta in ((-1, -.06, 13), (1, .02, 31)):
        ps = 7 * s_(p["passo"]) * lado if p["passo"] else 0; pe = CH - 5 - max(0, ps); tx = X + lado * afasta + (19 * L if lado > 0 else -11 * L) + (7 * s_(p["passo"] + .25) if p["passo"] else 0); kx, ky = (Q + lado * 5) * .42 + tx * .58 + lado * (3 + 4 * max(0, L)), 164 + Y * .45
        t.massa([[(Q + lado * 7, 120 + Y, 9.8), ((Q + lado * 7 + kx) / 2 + lado, 142 + Y * .7, 8.6), (kx, ky, 6.8), (tx - lado * 1, 190, 5.8), (tx, pe - 9, 3.8), (tx, pe - 2, 4)]], PANO, k.pele(51), luz=luz, sem=51); t.massa([[(tx, pe - 1, 4), (tx + lado * 7, pe + 2, 3.2), (tx + lado * 13, pe + 3, 1.6)]], PANO, k.lisa, luz=luz + .1, sem=53)
        t.massa([[(kx + lado * 1, ky + 9, 5.4), (tx - lado * .6, 194, 4.8), (tx, pe - 13, 3.4)]], BRONZE, k.casca(52, 5, 9), luz=luz + .16, sem=52); [fio_ouro([(tx - lado * (1.4 - q * .3) - 5 + q * .3, 186 + q * 8), (tx - lado, 189 + q * 8), (tx - lado + 5 - q * .3, 186 + q * 8)], 1.2) for q in range(3)]
        t.massa([[(kx, ky, 6), (kx + lado * 1, ky + 6, 4)]], BRONZE, k.pele(54), luz=luz + .26, sem=54); espinho(t, (kx + lado * 2, ky - 3), (kx + lado * 11, ky - 13), 2.8, CHIFRE_F, 0); fio_ouro([(kx - 6, ky + 1), (kx, ky + 5), (kx + 6, ky + 1)]); t.pt(kx, ky, VENENO, 1); t.pt(kx, ky + 1, VENENO, 2)
        for q in (0, 6): t.fio([(kx - lado * 3 - 6, ky - 17 - q), (kx - lado * 3, ky - 15 - q), (kx - lado * 3 + 7, ky - 18 - q)], ROXO, (0, 1), 2, 1.6)
    # túnica: panos sobrepostos, forro roxo, barra de ouro e bordado de serpente no do meio
    for i, (u, w, d, esc) in enumerate(((22, 190, 24, ROXO), (-19, 186, -14, ROXO), (17, 178, 13, PANO), (-14, 176, -6, PANO))): v = o(.2 + i * .13, 3.4) - p["dx"] * .4; t.massa([[(Q + u * .5, 114 + Y, 7), (Q + u * .85, 138 + Y, 7.6), (Q + u + d * .5 + v * .5, w - 22 + Y * .3, 6.4), (Q + u + d + v, w + Y * .2, .8)]], esc, k.casca(55 + i, 22, 2.6), luz=(-.08, -.04, .04, .10)[i], forca=.85, farpa=1.4, sem=55 + i); fio_ouro([(Q + u * .5 + (7 if u > 0 else -7), 116 + Y), (Q + u * .85 + (7 if u > 0 else -7), 140 + Y), (Q + u + d * .5 + v * .5 + (6 if u > 0 else -6), w - 22 + Y * .3)], 1.2)
    v = o(.2, 3.4) - p["dx"] * .4; barra = 204 + Y * .2; m_ = lambda q: Q + v * q * q; poli(t, [(Q - 9, 113 + Y), (Q + 9, 113 + Y), (m_(.6) + 10, 160 + Y * .6), (m_(1) + 8, barra - 4), (m_(1), barra + 7), (m_(1) - 8, barra - 4), (m_(.6) - 10, 160 + Y * .6)], PANO, lambda x, y: 1 + (abs(x - m_((y - 113) / 95)) > 5) + (k.base.ruido(58, 6)(x * 1.6, y * .4) > .56))
    t.fio([(m_((y - 113) / 95) + 4 * math.sin(i * .9), y) for i, y in enumerate(range(int(122 + Y), int(barra - 12), 4))], OURO, (0, 1, 0, 1), 1.2, 1); t.massa([[(m_(.12), 120 + Y, 2.2)]], VENENO, k.lisa, sem=59)
    for lado in (-1, 1): fio_ouro([(Q + lado * 9, 115 + Y), (m_(.6) + lado * 9.4, 160 + Y * .6), (m_(1) + lado * 7.4, barra - 4), (m_(1), barra + 6)], 1.4)
    # tronco: corpete em gomos com cordão de ouro, gola alta e broche
    t.massa([[(U - 9, 80 + Y, 8.4), (U, 80 + Y, 9.6), (U + 9, 80 + Y, 8.4)], [(U, 82 + Y, 12), (U + .6, 98 + Y, 8.2), (Q, 112 + Y, 10.8)]], PANO, k.pele(61), luz=.04, sem=61)
    t.massa([[(U, 84 + Y, 6), (U + .6, 98 + Y, 4.6), (Q, 108 + Y, 5)]], BRONZE, k.casca(62, 4, 3), luz=.10, sem=62)
    for lado in (-1, 1): fio_ouro([(U + lado * 11, 72 + Y), (U + lado * 6, 84 + Y), (U + lado * 5, 98 + Y), (Q + lado * 7, 108 + Y)])
    for q in range(5): y = 86 + Y + q * 4.4; t.fio([(U - 3, y), (U + 3, y + 3)], OURO, (0, 1), 1, 1); t.fio([(U + 3, y), (U - 3, y + 3)], OURO, (1, 2), 1, 1)
    # faixa, argolas, borlas e placas de escama no quadril
    for lado in (-1, 1): t.massa([[(Q + lado * 13, 112 + Y, 6), (Q + lado * 18, 122 + Y, 7), (Q + lado * 20, 133 + Y, 4)]], BRONZE, escamas(67, 9), luz=.16 if lado < 0 else .02, sem=67); fio_ouro([(Q + lado * 9, 128 + Y), (Q + lado * 17, 138 + Y), (Q + lado * 25, 129 + Y)], 1.6); espinho(t, (Q + lado * 22, 122 + Y), (Q + lado * 31, 117 + Y), 2.4, CHIFRE_F, 0)
    t.massa([[(Q - 13, 106 + Y, 4), (Q, 110 + Y, 5), (Q + 13, 106 + Y, 4)]], ROXO, k.casca(63, 8, 2.4), luz=.12, sem=63); t.massa([[(Q - 12, 112 + Y, 3), (Q + 3, 115 + Y, 3.6), (Q + 13, 112 + Y, 3)]], ROXO, k.casca(64, 8, 2.4), luz=-.06, sem=64)
    t.massa([[(Q, 112 + Y, 5)]], OURO, k.lisa, sem=65); t.massa([[(Q, 112 + Y, 2.6)]], VENENO, k.lisa, sem=66)
    for a in (-11, 11): t.massa([[(Q + a, 111 + Y, 3.4)]], OURO, k.lisa, sem=65); t.pt(Q + a, 111 + Y, NADA, 0); t.pt(Q + a, 112 + Y, NADA, 0); t.fio([(Q + a, 115 + Y), (Q + a + o(.3, 2), 126 + Y), (Q + a + o(.45, 3), 137 + Y)], ROXO, (0, 1, 2), 2.4, 1); t.pt(Q + a + o(.45, 3), 138 + Y, OURO, 0)
    t.massa([[(U, 72 + Y, 5), (U, 62 + Y, 5)]], PANO, k.lisa, luz=.14, sem=75); fio_ouro([(U - 5, 62 + Y), (U, 64 + Y), (U + 5, 62 + Y)]); fio_ouro([(U - 6, 70 + Y), (U, 73 + Y), (U + 6, 70 + Y)])
    # braços. A mão livre fica no alto, longe da serpente, e segura uma chama; o braço passa por trás do corpo dela
    e = k.eixo(ax, ay, an); m1 = (ax, ay); m2 = e(-13, 0) if duas else (U + 47 + o(.5, 1.6), 66 + Y + o(.6, 2.4)); alto = ay < 82
    for lado, m_2, luz in ((1, m1 if duas else m2, -.10), (-1, m2 if duas else m1, .06)):
        o1 = (U + lado * 17.5, 79 + Y + lado * torce); sobe = m_2[1] < o1[1] - 2 and duas; j_ = braco(t, o1, m_2, 28, 28, lado * (1 if sobe or (not duas and lado > 0) else -1), (6, 4.8, 3.4), PANO, k.pele(65), luz); cx2, cy2 = m_2[0] - j_[0], m_2[1] - j_[1]
        t.massa([[(j_[0] + cx2 * .12, j_[1] + cy2 * .12, 5), (j_[0] + cx2 * .78, j_[1] + cy2 * .78, 3.8)]], BRONZE, k.casca(68, 4, 9), luz=luz + .18, sem=68); d_ = math.hypot(cx2, cy2) + .01; nx, ny = -cy2 / d_, cx2 / d_
        for u in (.16, .46, .76): x, y = j_[0] + cx2 * u, j_[1] + cy2 * u; t.fio([(x - nx * 5, y - ny * 5), (x, y), (x + nx * 5, y + ny * 5)], OURO, (0, 1, 2), 1.4, 1.2)
        n_ = 1 if nx * lado > 0 else -1; espinho(t, (j_[0] + nx * n_ * 3, j_[1] + ny * n_ * 3), (j_[0] + nx * n_ * 11 - cx2 * .2, j_[1] + ny * n_ * 11 - cy2 * .2), 2.4, CHIFRE_F, 0); palma(t, *m_2, BRONZE, 3.7, luz + .1)
        if lado > 0:                                                    # ombreira de escamas em três camadas
            for q in range(3): t.massa([[(o1[0] - 3 + q * 3, o1[1] - 6 + q * 4.6, 6.4 - q * .5), (o1[0] + 7 + q * 2, o1[1] - 2 + q * 5, 5.4 - q * .6)]], BRONZE, escamas(70 + q, 9), luz=.24 - q * .10, sem=70 + q); fio_ouro([(o1[0] - 6 + q * 3, o1[1] + q * 4.8), (o1[0] + 3 + q * 2.6, o1[1] + 4 + q * 4.8), (o1[0] + 13 + q * 1.4, o1[1] + 1 + q * 5)])
            espinho(t, (o1[0] + 2, o1[1] - 10), (o1[0] + 11, o1[1] - 25), 3, CHIFRE_F, 0); espinho(t, (o1[0] + 9, o1[1] - 6), (o1[0] + 21, o1[1] - 15), 2.6, CHIFRE_F, 0)
    # cabeça
    for lado in (-1, 1): espinho(t, (HX + lado * 8, HY + 3), (HX + lado * 18, HY - 5), 2.8, PELE_F, 1); t.pt(HX + lado * 12, HY + 3, OURO, 0); t.fio([(HX + lado * 12, HY + 3), (HX + lado * 12, HY + 9)], OURO, (1, 0), 1, 1)
    t.massa([[(HX, HY - 6, 11.4), (HX, HY + 3, 10)]], CAB_F, k.casca(77, 11, 1.7), luz=.0, sem=77); t.massa([[(HX, HY, 7.8), (HX, HY + 8, 4.8)]], PELE_F, k.lisa, sem=78, forca=0)
    cor_ = {"0": (PELE_F, 0), "1": (PELE_F, 1), "2": (PELE_F, 2), "3": (PELE_F, 3), "b": (CAB_F, 4), "l": (NADA, 0), "r": (VENENO, 2), "R": (VENENO, 0 if p["olho"] > .4 else 1), "w": (OSSO, 0), "v": (ROXO, 2), "V": (ROXO, 0), "m": (VENENO, 1), "M": (VENENO, 0), "s": (ROXO, 1)}; fx, fy = t.T(HX + .6, HY + 2.6); fe = k.eixo(round(fx), round(fy), .05 - p["dx"] * .006)
    for j_, l_ in enumerate(FACE_F):
        for i_, c_ in enumerate(l_):
            if c_ in cor_: t.cru(*fe(i_ - 9, j_ - 11), *cor_[c_])
    for lado in (-1, 1):                                                # chifres em S, com anéis de ouro e a ponta acesa
        c = [(HX + lado * 5, HY - 13, 4), (HX + lado * 13, HY - 17, 3.8), (HX + lado * 20, HY - 25, 3), (HX + lado * 19, HY - 36, 2.1), (HX + lado * 13, HY - 44, 1.2), (HX + lado * 15, HY - 50, .3)]; t.massa([c], CHIFRE_F, k.casca(83, 3.4, 9), luz=.20 if lado < 0 else .04, sem=83)
        for a, b, g in ((12, -17, 4), (19, -25, 3.2)): t.fio([(HX + lado * (a - 2), HY + b - g), (HX + lado * a, HY + b), (HX + lado * (a + 2), HY + b + g)], OURO, (0, 1), 1.8, 1.4)
        for a, b, q in ((15, -49, 0), (14, -46, 1), (13, -43, 1), (15, -40, 2)): t.pt(HX + lado * a, HY + b, VENENO, q, True)
    fio_ouro([(HX - 8, HY - 9), (HX, HY - 7), (HX + 8, HY - 9)]); t.pt(HX, HY - 7, VENENO, 0)
    for lado, b_, g in ((-1, 46, 3.2), (1, 54, 3.2), (-1, 30, 2.4), (1, 26, 2.4)):
        v = 2.6 * s_(f + .3 + b_ * .01); d = 0 if b_ > 40 else 4; t.massa([[(HX + lado * 1, HY - 12, 3), (HX + lado * (7 + d * .3), HY - 9, 3.6), (HX + lado * (10 + d * .6), HY + 2, g), (HX + lado * (11 + d), HY + 18, g), (HX + lado * (11 + d) + v * .5, HY + b_ - 14, g * .8), (HX + lado * (12 + d * 1.4) + v, HY + b_, .3)]], CAB_F, k.casca(86 + b_, 15, 1.6), luz=(.18 if lado < 0 else .04) - d * .03, sem=85 + b_, forca=.8)
        if b_ > 40: x = HX + lado * 11.2 + v * .4; fio_ouro([(x - 3.4, HY + 26), (x, HY + 27), (x + 3.4, HY + 26)], 2.4)
    katana(t, ax, ay, an); dedos(t, *m1, an, BRONZE, 3.7, 1, .22, 2.4)
    for m_3 in ((m1, m2) if duas else (m1,)): g_ = k.eixo(*m_3, an); [espinho(t, g_((q - 1.5) * 3.2, 4), g_((q - 1.5) * 3.5, 9), 1.3, OURO, 0) for q in range(4)]
    if duas: dedos(t, *m2, an, BRONZE, 3.7, 1, .12, 2.4)
    else:
        for q, (a, b) in enumerate(((-6, -7), (-2, -10), (3, -10), (7, -6))): t.fio([(m2[0] + a * .4, m2[1] - 1), (m2[0] + a, m2[1] + b * .6), (m2[0] + a * .8, m2[1] + b)], BRONZE, (0, 1), 2.8, 1.7); espinho(t, (m2[0] + a * .8, m2[1] + b + 1), (m2[0] + a * .5, m2[1] + b - 6), 1.3, OURO, 0)
        for q in range(4): x = m2[0] - 3 + q * 2; t.massa([[(x, m2[1] - 13, 2.6), (x + o(.2 * q, 1.6), m2[1] - 19, 1.8), (x + o(.2 * q + .3, 3), m2[1] - 27 - 3 * (q % 2), .3)]], VENENO, k.pele(98 + q), luz=.06, sem=98 + q)
    im = t.imagem()
    if not duas: luz_em(im, *t.T(m2[0], m2[1] - 12), (255, 120, 230), 15, .34)
    for v in (-2, 5): luz_em(im, fx + v, fy + 1, (255, 90, 210), 3 + int(3 * p["olho"]), .16 + .3 * p["olho"])
    return im


# ------------------------------------------------------------------ Aluzius
MUSGO = Escala(("#5d6a58", "#3d4a40", "#29332f", "#1a2122", "#101517"), "#050708", "#7dffb0")
FOGO_V = Escala(("#f2fff0", "#9dffb0", "#3fe07c", "#178a55", "#0c4a38"), "#04201a")
GRADE = Escala(("#8a8782", "#5a5458", "#383340", "#221d29"), "#07060a", "#9dffb0")
CAVEIRA_V = ("0000", "000001", "0000001", "00000001", "10000001", "110000011", "1100####1", "110######1", "21###**##2", "3####**###", "32######2", "11####112", "#11111112", "##1111122", "#2111122", "11111123", "#1#1#1#2", "0#0#0#0#", "########", "########", "#######", "#0#0#0#2", "1#1#1#12", "2222222", "33333")


def lanterna(t, im_luz, x, y, tam=1.0):
    """x, y é a argola, por onde ela é segurada ou pendurada."""
    g = 6 * tam; y += g * 2.4; t.fio([(x, y - g * 2.4), (x, y - g)], GRADE, (0, 1), 1.6, 1.2); t.massa([[(x, y, g * .8), (x, y + g * .7, g * .8)]], FOGO_V, k.pele(int(x)), luz=.12, sem=int(x))
    for lado in (-1, 1): t.pt(x + lado * g * .35, y, NADA, 1, True); t.pt(x + lado * g * .35, y + 1, NADA, 1, True)
    for u in (-1, 0, 1): t.pt(x + u, y + g * .75, NADA, 1, True); t.pt(x, y + g * .75 + 1, NADA, 1, True)
    im_luz.append((x, y, int(g * 3.4)))
    for u in (-1, -.36, .36, 1): t.fio([(x + u * g, y - g * .8), (x + u * g * 1.15, y + g * .3), (x + u * g * .9, y + g * 1.5)], GRADE, (0, 1, 2), 1.4, 1)
    t.massa([[(x - g, y - g, 1.6), (x, y - g * 1.4, 2.2), (x + g, y - g, 1.6)]], GRADE, k.lisa, sem=3); t.massa([[(x - g, y + g * 1.6, 1.5), (x + g, y + g * 1.6, 1.5)]], GRADE, k.lisa, sem=4)


def aluzius(p=POSE):
    W, H, X, CH = 290, 220, 140, 212; t = Cena(W, H, CH); f, Y, U = p["f"], p["b"] + 8, X + p["dx"]; luzes = []; gx, gy, ga = p["arma"] or (60, 124, 1.45); gx, gy = U + gx, gy + Y; bal = lambda i: 2.4 * s_(f + i * .2)
    t.massa([[(U + 32, 150 + Y, 4), (U + 38, 110 + Y, 4), (U + 34, 44 + Y, 4), (U + 14, 10 + Y, 3.6), (U - 22, 8 + Y, 3), (U - 44, 22 + Y, 1.4)]], CABO, k.casca(11, 8, 3), luz=-.1, sem=11)
    t.fio([(U + 34, 44 + Y), (U + 48, 46 + Y)], CABO, (1,), 3, 2); t.fio([(U + 37, 78 + Y), (U + 58, 81 + Y)], CABO, (1,), 3, 2)
    for i, (x, y, g) in enumerate(((U - 43, 23 + Y, 1.1), (U - 20, 9 + Y, .8), (U + 48, 47 + Y, 1), (U + 58, 82 + Y, .8))): lanterna(t, luzes, x + bal(i) * .5, y, g)
    for lado in (1, -1):
        ps = 5 * s_(p["passo"]) * lado if p["passo"] else 0; pe = CH - 4 - max(0, ps); t.massa([[(U + lado * 9, 130 + Y, 8), (X + lado * 19, 162, 5), (X + lado * 13, pe - 16, 3.6), (X + lado * 17, pe, 4)]], MUSGO, k.pele(13), luz=-.1 - .1 * lado, sem=13); [t.fio([(X + lado * 17, pe), (X + lado * (22 + v * 3), pe + 3)], OSSO, (3, 4), 2, .8) for v in range(3)]
    for i, (u, w, d) in enumerate(((-34, 178, -26), (-24, 194, -14), (-12, 186, -5), (0, 198, 2), (12, 188, 7), (24, 196, 16), (34, 180, 24))): trapo(t, [(U + u * .5, 84 + Y, 13), (U + u * .9, 124 + Y, 10), (X + u + d * .4, w - 20, 6), (X + u + d + bal(i), w + 6, .4)], MUSGO, 21 + i, luz=.0 if u < 0 else -.2, farpa=2.4)
    t.massa([[(U - 23, 72 + Y, 14), (U, 64 + Y, 17), (U + 23, 72 + Y, 14)], [(U, 74 + Y, 18), (U, 104 + Y, 13)]], MUSGO, k.casca(31, 11, 2.6), luz=.02, sem=31, farpa=1); t.massa([[(U, 84 + Y, 9), (U, 104 + Y, 7)]], NADA, k.lisa, sem=33)
    for q in range(5):
        for lado in (-1, 1): t.fio([(U + lado * 12, 79 + Y + q * 6), (U + lado * 6, 84 + Y + q * 6), (U + lado * 1.6, 82 + Y + q * 6)], OSSO, (2, 3), 2.4, 1)
    t.massa([[(U, 90 + Y, 3.4 + .6 * s_(f)), (U, 97 + Y, 2.6)]], FOGO_V, k.pele(35), sem=35)
    # correia que prende o cajado às costas
    t.fio([(U + 27, 62 + Y), (U + 4, 82 + Y), (U - 22, 98 + Y)], CABO, (1, 2), 3, 3)
    # mão que segura a argola da lanterna grande
    lx, ly = U - 72 + p["livre"][0], 84 + Y + p["livre"][1]; braco(t, (U - 27, 74 + Y), (lx, ly), 30, 28, -1, (8, 5, 3.6), MUSGO, k.casca(41, 9, 2.4), .02, 1.2); palma(t, lx, ly, OSSO, 3.6); lanterna(t, luzes, lx, ly, 1.9); dedos(t, lx, ly, 0, OSSO, 3.4, -1, .02, 1.6)
    # mão fechada na corrente, que segue até o gancho
    braco(t, (U + 27, 74 + Y), (gx, gy), 32, 32, 1, (8, 5, 3.6), MUSGO, k.casca(43, 9, 2.4), -.16, 1.2); palma(t, gx, gy, OSSO, 3.6, -.1); e = k.eixo(gx, gy, ga); lim = lambda q: (q[0], min(CH - 8, q[1]))
    for i in range(-2, 10): c = lim(e(i * 4.8, 2.6 * s_(f + i * .09) if i > 0 else 0)); t.fio([(c[0] - 1.8, c[1]), (c[0], c[1] - 2.2), (c[0] + 1.8, c[1]), (c[0], c[1] + 2.2), (c[0] - 1.8, c[1])], GRADE, (0, 1), 1.2, 1)
    q = lim(e(48, 2)); g = k.eixo(*q, ga - 1.3); t.massa([[(*g(0, 0), 3), (*g(10, 8), 3.6), (*g(26, 6), 3.2), (*g(34, -8), 2), (*g(29, -18), .4)]], GRADE, k.pele(45), luz=.16, sem=45); dedos(t, gx, gy, ga, OSSO, 3.4, 1, -.06, 1.8)
    hy = 40 + Y; t.massa([[(U, hy - 5, 13), (U, hy + 9, 10)]], NADA, k.lisa, sem=51)
    for i in range(9): u = -12 + i * 3; t.massa([[(U + u * .8, hy - 9, 3.4), (U + u * 1.1 + 2 * s_(f + i * .3), hy - 21 - 4 * (i % 3), 1.8), (U + u * 1.2 + 3 * s_(f + i * .2), hy - 29 - 5 * (i % 2), .3)]], FOGO_V, k.pele(53 + i), luz=-.12, sem=53 + i)
    mapa(t, CAVEIRA_V, U, hy + 2, FOGO_V, 0, FOGO_V, 1)
    for u in (-15, -8, 8, 15): t.fio([(U + u * .7, hy - 17), (U + u * 1.1, hy - 4), (U + u, hy + 12), (U + u * .7, hy + 20)], GRADE, (0, 1, 2), 2, 1.6)
    for y, g in ((hy - 17, 11), (hy + 20, 11)): t.massa([[(U - g, y, 2), (U, y + 2, 2.2), (U + g, y, 2)]], GRADE, k.lisa, sem=61)
    t.massa([[(U - 24, 66 + Y, 5), (U, 71 + Y, 6), (U + 24, 66 + Y, 5)]], MUSGO, k.casca(63, 7, 2.4), luz=.10, sem=63, farpa=2)
    im = t.imagem()
    for x, y, g in luzes: luz_em(im, x, y, (90, 255, 150), g, .42)
    luz_em(im, U, hy, (120, 255, 170), 34, .30); luz_em(im, U, 92 + Y, (90, 255, 150), 16, .35); return aura(im, VERDE, f, 20 + 14 * p["olho"], 41)


# ------------------------------------------------------------------ Metrius
MANTO_M = Escala(("#5a6596", "#3c456f", "#272e50", "#191e38", "#101326", "#090b18"), "#04050c", "#7fd4e8")
TINTA_M = Escala(("#2c3468", "#161a3a", "#0c0e22", "#070814"), "#030308", "#5a6ac0")
GELO = Escala(("#ffffff", "#a8f0ff"), "#1f4460")
PLUMA = Escala(("#f4f4ea", "#cfd6d2", "#93a0a6", "#56616e", "#2b3350"), "#0a0c14", "#ffffff")
PAPEL = Escala(("#e6dfc6", "#b8ae96", "#837b6c", "#4c4850"), "#0a0810")
CAVEIRA_M = ("0000", "000001", "0000001", "00000011", "000000112", "100000112", "110###112", "11#####12", "2######12", "2##**##12", "3#####123", "#3###1123", "##1111123", "#21111123", "31111123", "2#1#1#13", "########", "2#2#2#23", "1#1#1#13", "2111123", "222233", "3333")


def pena(t, x, y, ang):
    """Uma pena do tamanho de uma lança: bico de ferro na ponta, cabo de osso no meio, e as barbas só depois da mão de trás."""
    e = k.eixo(x, y, ang); c, s2 = math.cos(ang), math.sin(ang); atrav = lambda a, b: -(a - x) * s2 + (b - y) * c; corre = lambda a, b: (a - x) * c + (b - y) * s2
    poli(t, [e(-22, -2), e(-34, -10), e(-58, -14), e(-84, -9), e(-96, 1), e(-82, 10), e(-60, 12), e(-46, 7), e(-42, 9), e(-32, 7), e(-22, 2)], PLUMA, lambda a, b: 4 if corre(a, b) < -80 else 3 if int(corre(a, b) + abs(atrav(a, b)) * .9) % 7 == 0 else 0 if atrav(a, b) < 0 else 1)
    t.massa([[(*e(-94, 1), .8), (*e(-24, 0), 1.8), (*e(44, 0), 2.2)]], OSSO, k.lisa, luz=.06, sem=71); poli(t, [e(42, -3.4), e(52, -4), e(72, 0), e(52, 4), e(42, 3.4)], FERRO, lambda a, b: 0 if atrav(a, b) < 0 else 2); t.fio([e(50, 0), e(68, 0)], TINTA_M, (3,), 1, 1)
    for i in range(6): t.pt(e(72, 0)[0], e(72, 0)[1] + 2 + i * 2, TINTA_M, 0)


def folha_na_mao(t, x, y, lado):
    """A folha é presa pela borda de baixo: palma atrás, polegar na frente."""
    palma(t, x, y, OSSO, 3.4); poli(t, [(x - 13, y - 30), (x + 12, y - 33), (x + 14, y + 2), (x - 11, y + 4)], PAPEL, lambda a, b: 1 + (a > x + 6) - (b < y - 27)); [t.fio([(x - 8, y - 24 + q * 4), (x + 8 - (q % 3) * 3, y - 25.4 + q * 4)], TINTA_M, (1,), 1, 1) for q in range(6)]
    t.massa([[(x - 5, y + 3, 2), (x - 3, y - 4, 1.8)]], OSSO, k.lisa, sem=73); [t.massa([[(x + v, y + 5, 1.7), (x + v, y, 1.5)]], OSSO, k.lisa, luz=-.12, sem=74) for v in (1, 5, 9)]


def metrius(p=POSE):
    W, H, X, CH = 280, 222, 140, 214; t = Cena(W, H, CH); r = random.Random(8); f, Y, U = p["f"], p["b"] + 14, X + p["dx"]; ax, ay, an = p["arma"] or (2, 116, .62); ax, ay = U + ax, ay + Y; e = k.eixo(ax, ay, an); m1, m2 = e(-16 + p["pega"] * 8, 0), e(22 - p["pega"] * 10, 0)
    for i, (u, g) in enumerate(((-62, 15), (-34, 20), (0, 24), (36, 20), (64, 14))): t.massa([[(X + u - g, CH - 1, 3), (X + u, CH - 4 + s_(f + i * .2), 6), (X + u + g, CH - 1, 3)]], TINTA_M, k.pele(190 + u), luz=-.1, sem=3)
    for lado in (-1, 1):                                                # os braços de trás, que erguem o que já foi escrito
        mx, my = U + lado * (66 + p["livre"][0]), 34 + Y + p["livre"][1] + 2.4 * s_(f + lado * .2); braco(t, (U + lado * 18, 70 + Y), (mx, my), 32, 34, -lado * -1, (8, 5, 3.2), MANTO_M, k.casca(11, 10, 2.4), -.24, 1.4); folha_na_mao(t, mx, my, lado)
    t.massa([[(U, 78 + Y, 22), (U, 112 + Y, 19), (X, 150 + Y, 27), (X, CH - 10, 38)]], MANTO_M, lambda q1, q: math.sin(q * .62 + 1.8 * math.sin(q1 * .04 + f * 2 * math.pi)) * .5, forca=.95, luz=-.08, farpa=1.6, sem=21)
    for i, u in enumerate(range(-40, 42, 8)): trapo(t, [(X + u, 178 + (i % 3) * 5, 6), (X + u * 1.12, 200, 4), (X + u * 1.2 + 2 * s_(f + i * .1), CH - 1, .8)], TINTA_M, 31 + i, luz=-.05, farpa=1.4)
    for q in range(7):
        for x in range(-15 - q * 2, 16 + q * 2):
            if r.random() < .5: t.pt(X + x, 132 + q * 9 + 2 * math.sin(x * .2 + f * 6.28), GELO if r.random() < .16 else MANTO_M, 1, True)
    t.massa([[(U, 84 + Y, 10), (U, 102 + Y, 7)]], NADA, k.lisa, sem=41); t.massa([[(U, 90 + Y, 5), (U, 98 + Y, 5.6)]], TINTA_M, k.pele(43), luz=.14, sem=43)
    for q in range(4):
        for lado in (-1, 1): t.fio([(U + lado * 13, 79 + Y + q * 7), (U + lado * 7, 85 + Y + q * 7), (U + lado * 2, 82 + Y + q * 7)], OSSO, (1, 2, 3), 2.6, 1)
    alto = ay < 74 + Y
    for lado, m_, luz in ((1, m2, -.18), (-1, m1, .02)): braco(t, (U + lado * 21, 76 + Y), m_, 30, 30, lado * (1 if alto else -1), (10, 6.4, 4), MANTO_M, k.casca(51, 11, 2.6), luz, 1.4); palma(t, *m_, OSSO, 4)
    t.massa([[(U - 22, 70 + Y, 7), (U, 78 + Y, 9), (U + 22, 70 + Y, 7)]], MANTO_M, k.casca(61, 9, 2.6), luz=.02, sem=61, farpa=1.2); t.massa([[(U, 28 + Y, 13), (U, 46 + Y, 16), (U, 66 + Y, 13)]], MANTO_M, k.casca(63, 14, 2.4), luz=-.12, sem=63); espinho(t, (U, 22 + Y), (U + 9, 4 + Y), 7, MANTO_M, 1)
    t.massa([[(U, 42 + Y, 11.4), (U, 60 + Y, 9)]], NADA, k.lisa, sem=65); mapa(t, CAVEIRA_M, U, 50 + Y, OSSO, 0, GELO)
    AR = Escala(("#c4ccc6", "#8a988e", "#56665c", "#2e3a34", "#1a2220"), "#0c1018")
    for w0, larg, passo in ((36 + Y, 11, 1.1), (56 + Y, 10, 1)):
        for i in range(int(larg * 2 / passo)): u = -larg + i * passo; t.pt(U + u, w0 + 1.4 * math.sin(i * .9), AR, 2); t.pt(U + u, w0 + 1 + 1.4 * math.sin(i * .9), AR, 4)
        for i, u in enumerate(range(-larg, larg + 1, 3)): espinho(t, (U + u, w0), (U + u * 1.25, w0 + (-7 if w0 < 40 + Y or i % 2 else 7)), 1.5, AR, 1)
    for u, n in ((-5, 26), (-3, 12), (5, 19), (4, 32)):
        for i in range(n): t.pt(U + u + (i > 14), 52 + Y + i, TINTA_M, 0 if i % 5 == 0 else 2, True)
    pena(t, ax, ay, an); dedos(t, *m1, an, OSSO, 4, 1, .04, 2.0); dedos(t, *m2, an, OSSO, 4, 1, -.08, 2.2); im = t.imagem()
    for lado in (-1, 1): x, y = int(U + lado * 3), int(48 + Y); luz_em(im, x, y, (130, 230, 255), 4 + int(3 * p["olho"]), .36); im.putpixel((x, y), (255, 255, 255, 255)); im.putpixel((x + lado, y), (168, 240, 255, 255))
    return aura(im, AZULADA, f, 22 + 14 * p["olho"], 51)


def quadro_borius():
    """A ilustração da cena do degrau: ele inteiro contra o céu, com as casas e as lanternas apagadas embaixo."""
    W, H = 330, 190; o = Image.new("RGBA", (W, H)); px = o.load(); r = random.Random(4); n = k.base.ruido(12, 26); n2 = k.base.ruido(13, 7)
    CEU = [(14, 11, 24, 255), (22, 18, 38, 255), (33, 27, 55, 255), (47, 39, 74, 255), (64, 54, 96, 255)]
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - 160) / 1.35, y - 62); v = 4.6 - d / 34 + (n(x * .55, y * 1.5) - .5) * 2.6 + (n2(x, y * 2) - .5) * .5; px[x, y] = CEU[max(0, min(4, int(v)))]
    for x0 in range(-10, W, 34):                                        # telhados do vilarejo, sem uma luz acesa
        w, h_ = r.randint(26, 40), r.randint(20, 40)
        for y in range(H - h_ - w // 3, H):
            for x in range(max(0, x0), min(W, x0 + w)):
                if y >= H - h_ - w // 3 + abs(x - x0 - w / 2) * .72: px[x, y] = (9, 7, 16, 255) if y > H - h_ else (13, 10, 22, 255)
    o.alpha_composite(borius().crop((0, 0, 270, 190)), (14, 6)); px = o.load()
    for x in range(W):                                                  # fio das lanternas, todas apagadas menos uma
        y = int(150 + 14 * math.sin(x / W * math.pi) + 2 * math.sin(x * .07)); px[x, y] = (6, 5, 11, 255)
        if x % 44 == 22:
            for j in range(9):
                for i in range(-3, 4):
                    if abs(i) < 4 - (j in (0, 8)): px[x + i, y + 2 + j] = ((255, 196, 110, 255) if abs(i) < 2 and 1 < j < 7 else (180, 96, 48, 255)) if x == 286 else ((40, 33, 52, 255) if abs(i) < 2 else (20, 16, 30, 255))
    return o


def quadro(nome, tons, brilho):
    """O chefe inteiro na ilustração da cena, contra a cor do lugar dele."""
    W, H = 330, 190; o = Image.new("RGBA", (W, H)); px = o.load(); n, n2 = k.base.ruido(len(nome) + 21, 24), k.base.ruido(len(nome) + 22, 6); F = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for c in tons]; q = TODOS[nome](); cx = CENTRO.get(nome, q.width // 2); y0 = max(0, q.getbbox()[1] - 4)
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - W / 2) / 1.5, y - 70); px[x, y] = F[max(0, min(4, int(4.4 - d / 30 + (n(x * .6, y * 1.4) - .5) * 2.6 + (n2(x, y * 2) - .5) * .6)))]
    r = random.Random(len(nome))
    for _ in range(46): x, y = r.randrange(W), r.randrange(H); px[x, y] = brilho
    x0 = max(0, cx - W // 2); q = q.crop((x0, y0, min(q.width, cx + W // 2), min(q.height, y0 + H))); o.alpha_composite(q, (max(0, W // 2 - cx), 0)); return o


def exportar():
    P = "Jogo/Assets/_Project/Art/UI/Portraits"; quadro_borius().save(f"{P}/quadro_borius_0.png")
    quadro("dhormyn", ("#0f0a10", "#1c1218", "#2e1c20", "#472a28", "#6a3c30"), (255, 154, 60, 255)).save(f"{P}/quadro_dhormyn_0.png")
    quadro("fyxes", ("#150a0c", "#2a1114", "#4a1c1a", "#74301f", "#a34c28"), (255, 226, 150, 255)).save(f"{P}/quadro_fyxes_0.png")
    quadro("metrius", ("#06070f", "#0d1020", "#161b34", "#212a4c", "#30406a"), (168, 240, 255, 255)).save(f"{P}/quadro_metrius_0.png"); metrius().save("Jogo/Assets/_Project/Art/Environments/Places/arquivo/metrius_mesa.png")
    quadro("aluzius", ("#050d0d", "#0a1a19", "#102b28", "#184239", "#235c4c"), (157, 255, 176, 255)).save(f"{P}/quadro_aluzius_0.png")


# ------------------------------------------------------------------ folha de movimento
CENTRO = {"borius": 156, "dhormyn": 146, "fyxes": 190, "aluzius": 140, "metrius": 140}
PES = {"borius": 10, "dhormyn": 10, "fyxes": 8, "aluzius": 8, "metrius": 8}
# onde a arma descansa, erguida, no meio do arco e no fim: (x, y, ângulo). peso: 0 leve, 1 pesado. lamina: do cabo à ponta, para o rastro
GOLPES = {
    "borius": dict(calmo=(52, 108, 1.66), ergue=(54, 82, -.52), meio=(66, 96, .02), fim=(56, 124, .52), peso=.8, lamina=(24, 112), descansa=(52, 128, 1.60), livre=((0, 0), (-24, -62), (12, -8))),
    "dhormyn": dict(calmo=(0, 150, -.36), ergue=(2, 52, -.20), meio=(14, 108, .06), fim=(6, 168, .30), peso=1, lamina=(62, 118), descansa=(4, 170, .20), livre=((0, 0), (0, 0), (0, 0))),
    "fyxes": dict(calmo=(-40, 124, 2.30), ergue=(-2, 25, .09), meio=(26, 74, .20), fim=(20, 122, .62), peso=.1, lamina=(14, 98), descansa=(-36, 134, 1.90), livre=((0, 0), (0, 0), (0, 0))),
    "aluzius": dict(calmo=(60, 124, 1.45), ergue=(56, 60, -.9), meio=(64, 84, -.2), fim=(60, 104, .42), peso=.4, lamina=(30, 74), descansa=(56, 122, 1.50), livre=((0, 0), (-4, -34), (10, 12))),
    "metrius": dict(calmo=(2, 116, .62), ergue=(4, 72, -.35), meio=(16, 94, .02), fim=(14, 122, .36), peso=.4, lamina=(30, 72), descansa=(2, 134, .86), livre=((0, 0), (10, -8), (-14, 22))),
}
suave = lambda u: u * u * (3 - 2 * u)
sai = lambda u: 1 - (1 - u) ** 3                                         # chega devagar
entra = lambda u: u ** 2.4                                              # começa devagar e dispara


def arco(a, m, z, u):
    """A arma nunca anda em linha reta: passa pelo meio do arco."""
    return tuple((1 - u) ** 2 * p_ + 2 * u * (1 - u) * (2 * q_ - (p_ + z_) / 2) + u * u * z_ for p_, q_, z_ in zip(a, m, z))


def rastro(im, antes, agora, lamina, meio, cor):
    """O caminho que a lâmina fez desde o quadro anterior, em três faixas que clareiam perto dela."""
    o = Image.new("RGBA", im.size); px = o.load(); W, H = im.size; N = 170
    for i in range(N):
        u = i / (N - 1); a = tuple(p_ + (q_ - p_) * u for p_, q_ in zip(antes, agora)); e = k.eixo(a[0] + meio, a[1], a[2]); r0 = lamina[0] + (lamina[1] - lamina[0]) * (.55 - .35 * u); r_ = r0
        while r_ < lamina[1]:
            x, y = (int(v) for v in e(r_, 0))
            if 0 <= x < W and 0 <= y < H : px[x, y] = cor[2 if u > .8 else 1 if u > .45 else 0]
            r_ += .6
    o.alpha_composite(im); return o


def partes(nome):
    """Todo quadro é uma pose desenhada de novo. Antes do golpe o corpo recua, a arma sobe em arco e treme; na descida dispara, passa do
    ponto e volta. Roupa, cabelo, cauda e aura seguem a mesma fase e chegam depois do corpo."""
    import corpo_efeitos as fx
    F, g, cx, ruido = TODOS[nome], GOLPES[nome], CENTRO[nome], k.base.ruido(77, 5); calmo, ergue, meio, fim, P_ = g["calmo"], g["ergue"], g["meio"], g["fim"], g["peso"]; duas = nome != "fyxes"; cor = {"aluzius": VERDE, "metrius": AZULADA, "fyxes": VIOLETA}.get(nome, RUBRA)

    descansa, (L0, L1, L2) = g["descansa"], g["livre"]; solta = {} if duas else {"uma": True}; mais = lambda a, *d: tuple(p_ + q_ for p_, q_ in zip(a, d)); entre_ = lambda a, z, u: tuple(p_ + (q_ - p_) * u for p_, q_ in zip(a, z))

    def q(arma=None, risco=None, **m):
        im = F({**POSE, "arma": arma, **m}); W = 2 * max(cx, im.width - cx); o = Image.new("RGBA", (W, im.height)); o.alpha_composite(im, (W // 2 - cx, 0))
        if risco: z, base_ = (1.17, 298 - 210 * 1.17) if nome == "fyxes" else (1, {"aluzius": 8, "metrius": 14}.get(nome, 0)); vai = lambda a: ((a[0] + m.get("dx", 0)) * z, (a[1] + m.get("b", 0)) * z + base_, a[2]); o = rastro(o, vai(risco), vai(arma), tuple(v * z for v in g["lamina"]), W // 2, cor)
        return o

    def some(im, f):
        o = im.copy(); p = o.load()
        for y in range(o.height):
            for x in range(o.width):
                if p[x, y][3] and ruido(x, y) + (y / o.height - .5) * .4 < f: p[x, y] = (0, 0, 0, 0)
        return o
    resp = 1.4 + .8 * P_
    # o braço sente o peso: a arma desce um pouco depois do peito, e a mão livre depois dela
    parado = [q(mais(calmo, 1.2 * s_(i / 12 + .30), (2.2 + 1.4 * P_) * s_(i / 12 + .14), .035 * s_(i / 12 + .24)), f=i / 12, b=resp * s_(i / 12), dx=.7 * s_(i / 12 + .22), asa=.25 + .06 * s_(i / 12 + .1), livre=mais(L0, 2.2 * s_(i / 12 + .4), 3 * s_(i / 12 + .28)), pega=.05 * s_(i / 12), **solta) for i in range(12)]
    andar = [q(mais(calmo, 5 * s_(i / 12 + .55), 3 * s_(i / 6 + .1), .10 * s_(i / 12 + .45)), f=i / 12, passo=i / 12 + .0001, b=(1.4 + 2.2 * P_) * abs(s_(i / 12)) - 1, dx=4 + 1.6 * s_(i / 12 + .1), asa=.30 + .06 * s_(i / 12), livre=mais(L0, 11 * s_(i / 12), -5 * abs(s_(i / 12)) + 2), **solta) for i in range(12)]
    # aviso: recua um pouco para baixo, sobe em arco, passa do ponto e segura tremendo
    recuo = 3 + 4 * P_; aviso = []
    vazio = calmo if duas else None
    for i, u in enumerate((0, .30, .72, 1.06, 1.0, 1.02, 1.0)):
        a = vazio if i == 0 else arco(calmo if duas else (-20, 96, .6), ((calmo[0] + ergue[0]) / 2 - 8, (calmo[1] + ergue[1]) / 2, (calmo[2] + ergue[2]) / 2) if duas else (-14, 56, .1), ergue, u)
        treme = (0, 0, 0, 0, .8, -.8, .8)[i]; aviso.append(q(a, f=.05 + i / 7, dx=-recuo * sai(min(1, (i + 1) / 4)) + treme, b=(recuo * .9, recuo * .4, -1, -3, -2, -2.4, -2)[i], olho=min(1, i / 4), asa=.25 + .75 * sai(min(1, i / 3)), livre=mais(entre_(L0, L1, sai(min(1, i / 4))), 0, 1.6 * s_(i / 3)), pega=-.12 * min(1, i / 3)))
    # golpe: dispara, passa do ponto, assenta e começa a voltar
    golpe, antes = [], ergue
    for i, (u, dx, b) in enumerate(((.22, 0, 0), (.68, 7, 4), (1.10, 13, 9), (1.04, 12, 9 + P_ * 2), (.98, 10, 7), (1.0, 8, 6), (.94, 5, 4))):
        a = arco(ergue, meio, fim, u); golpe.append(q(a, antes if i in (1, 2) else None, f=.1 + i / 7, dx=dx, b=b, olho=1 - i * .1, asa=(1, .8, .55, .5, .45, .4, .35)[i], livre=entre_(L1, L2, min(1.1, u + .1)), pega=(.2, .7, 1, 1, .9, .7, .4)[i])); antes = a
    # sem fôlego, a arma pesa e encosta no chão; no golpe levado, os braços abrem; na queda, a arma cai antes do corpo
    cansado = [q(mais(descansa, .8 * s_(i / 8 + .3), 3 * s_(i / 8 + .12), .03 * s_(i / 8 + .2)), f=i / 8, b=7 + 2.8 * s_(i / 8), dx=3 + .8 * s_(i / 8 + .2), asa=.08, livre=mais(L0, 5 + 1.5 * s_(i / 8 + .4), 8 + 3 * s_(i / 8 + .25)), **solta) for i in range(8)]
    tonto = [q(mais(entre_(calmo, descansa, .6), 7 * s_(i / 6 + .1), 4 * s_(i / 6 + .35), .12 * s_(i / 6 + .2)), f=i / 6, b=9 + 1.6 * s_(i / 6), dx=-3 + 4 * s_(i / 6 + .25), asa=.12, livre=mais(L0, 9 * s_(i / 6 + .5), 5 * s_(i / 6 + .1)), **solta) for i in range(6)]
    aberto = mais(calmo, 10, -16, -.30); cai = [q(entre_(aberto, descansa, sai(i / 5)), f=i / 6, b=3 + 11 * entra(i / 5), dx=-8 * sai(i / 5), asa=.1, livre=entre_((-16, -26), (4, 12), sai(i / 5)), **solta) for i in range(6)]; dano = q(aberto, f=.1, b=4, dx=-8, asa=.5, livre=(-18, -30), **solta)
    return {"disfarce": [parado[0], parado[6]], "acordar": [q(entre_(descansa, calmo, sai(i / 5)), f=i / 6, b=10 * (1 - sai(i / 5)) - (2 if i == 4 else 0), olho=i / 5, asa=.05 + .25 * sai(i / 5), livre=entre_((6, 12), L0, sai(i / 5)), **solta) for i in range(6)], "parado": parado, "andar": andar, "aviso": aviso, "golpe": golpe, "cansado": cansado, "tonto": tonto,
            "morte": cai + [some(cai[-1], v) for v in (.26, .38, .50, .62, .74, .86)], "dano": [fx.clarao(dano), dano, q(entre_(aberto, calmo, .45), f=.2, b=3, dx=-5, asa=.4, livre=(-9, -14), **solta), q(mais(calmo, -2, 3, .05), f=.3, b=1, dx=1.4, asa=.3, livre=(3, 4), **solta), parado[0]]}


TODOS = {"borius": borius, "dhormyn": dhormyn, "fyxes": fyxes, "aluzius": aluzius, "metrius": metrius}


def prancha(nomes, fator=3, fundo=(52, 50, 68, 255)):
    ims = [TODOS[n]() for n in nomes]; o = Image.new("RGBA", (sum(i.width for i in ims), max(i.height for i in ims)), fundo); x = 0
    for i in ims: o.alpha_composite(i, (x, o.height - i.height)); x += i.width
    return o.resize((o.width * fator, o.height * fator), 0)


if __name__ == "__main__":
    prancha(sys.argv[2:] or list(TODOS)).save(sys.argv[1])
