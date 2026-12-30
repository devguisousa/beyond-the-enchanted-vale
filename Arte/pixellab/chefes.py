"""Os chefes que dão medo: Borius, Dhormyn, Fyxes, Aluzius e as versões novas de Metrius e Fellen.

Cada um parte de uma referência do diretor (pasta jogo referencias/Boss), com desenho próprio. São as poses de estudo:
a animação de cada um é feita no capítulo dele, a partir da função daqui.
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


# ------------------------------------------------------------------ Borius
CAPA = Escala(("#6a628e", "#48416a", "#2f2949", "#1d1930", "#120f1f", "#0a0812"), "#050409", "#b9b4dc")
FERRO = Escala(("#c9c8dc", "#8b88a8", "#575373", "#35314c", "#1e1b2f"), "#07060c", "#e6e4f6")
LUA = Escala(("#ffffff", "#e9eaf6", "#c4c5e0"), "#8f8cb8")
ALMA = Escala(("#ffffff", "#c8c4ff"), "#4a4480")
CAVEIRA_REI = (
    "0000", "000001", "00000011", "000000112", "0000000112", "1000000112", "1100000112", "1110000##2", "211100###2", "3211#####3", "32#######3", "3########3", "2###*####3",
    "2########3", "32######23", "#32####123", "##3222112", "##3111123", "#32111123", "32111123", "1#0#1#13", "2#1#1#23", "#######3", "#######33", "########3", "########3", "########3", "########3", "########3", "#######33", "#######3", "1#1#1#3", "1#2#223", "222233", "33333", "333")


def borius():
    W, H, X = 270, 250, 146; t = Cena(W, H, 240); r = random.Random(7)
    fundo = Image.new("RGBA", (W, H), (0, 0, 0, 0)); px = fundo.load(); cx, cy = X, 58
    for y in range(H):                                                  # a lua morta atrás da cabeça, com o anel partido
        for x in range(W):
            d = math.hypot(x - cx, y - cy); a = math.atan2(y - cy, x - cx)
            if d < 33: px[x, y] = LUA[0 if d < 27 else 1 if d < 31 else 2]
            elif 40 <= d < 42 and math.sin(a * 5 + .6) > -.72: px[x, y] = LUA[1]
            elif abs(x - cx) < 1.2 and 36 < d < 54 or abs(y - cy) < 1.2 and 36 < d < 58: px[x, y] = LUA[0]
    # capa que o vento leva, em tiras rasgadas
    for i, (fx, fy, g) in enumerate(((16, 118, 9), (4, 142, 10), (12, 168, 12), (2, 190, 11), (22, 212, 13), (36, 232, 13), (62, 238, 14))):
        ox, oy = X - 24 + i * 2, 94 + i * 12; mx, my = (ox + fx) / 2, (oy + fy) / 2 - 7 + i
        trapo(t, [(ox, oy, g), (mx + 8, my, g * .9), ((mx + fx) / 2, (my + fy) / 2 + 3, g * .55), (fx, fy, .4)], CAPA, 80 + i, luz=-.42 + .05 * (i % 2), farpa=2.6)
        for _ in range(3):
            u = r.uniform(.35, .85); a, b = ox + (fx - ox) * u, oy + (fy - oy) * u; trapo(t, [(a, b, 4), (a - 9, b + 8, 2.4), (a - 20 - r.random() * 8, b + 9 + r.random() * 9, .3)], CAPA, 90 + i, luz=-.5, farpa=1)
    for i, (fx, fy) in enumerate(((222, 208), (212, 226), (196, 240))): trapo(t, [(X + 20, 104 + i * 22, 11), (X + 42, 150 + i * 18, 10), (fx, fy, .4)], CAPA, 100 + i, luz=-.5, farpa=2.4)
    # pernas de ferro
    for lado, luz in ((1, -.22), (-1, 0)):
        t.massa([[(X + lado * 15, 160, 13), (X + lado * 21, 192, 10), (X + lado * 22, 226, 8), (X + lado * 25, 235, 7)]], FERRO, k.pele(21), luz=luz - .2, sem=21)
        t.massa([[(X + lado * 21, 189, 8.5), (X + lado * 22, 196, 7)]], FERRO, k.pele(22), luz=luz + .05, sem=22); espinho(t, (X + lado * 23, 189), (X + lado * 32, 170), 4, FERRO, 1)
        for q in (206, 214, 222): t.fio([(X + lado * 14, q + 2), (X + lado * 22, q - 1), (X + lado * 30, q + 2)], FERRO, (1, 3), 2, 1)
        for d in (-6, 0, 6): espinho(t, (X + lado * 25 + d, 236), (X + lado * 27 + d * 1.6, 242), 3, FERRO, 1)
    # túnica comprida, com pregas
    t.massa([[(X, 112, 22), (X, 140, 17), (X, 176, 20), (X - 1, 212, 24), (X - 2, 234, 25)]], CAPA, lambda s_, q: math.sin(q * .72 + 1.6 * math.sin(s_ * .035)) * .5, forca=.95, luz=-.16, sem=31, farpa=1.2)
    for u in range(-22, 24, 5): espinho(t, (X + u, 233), (X + u + r.randint(-2, 2), 240), 3, CAPA, 3)
    # mãos que saem de dentro da túnica e se agarram na barra
    for hx, hy, a in ((X - 13, 205, -.5), (X + 8, 217, .35), (X - 4, 188, -.1), (X + 15, 194, .6)):
        e = k.eixo(hx, hy, a); t.massa([[(*e(0, 5), 2.4), (*e(0, 0), 3)]], OSSO, k.lisa, luz=-.42, sem=33)
        for v in (-3, -1, 1, 3): t.fio([e(v * .8, -1), e(v * 1.3, -5), e(v * 1.2, -8 + abs(v) * .6)], OSSO, (2, 2, 1), 1.2, 1)
    # peito: placas, costelas de ferro e a fenda de luz em cruz
    t.massa([[(X - 13, 98, 13), (X, 104, 15), (X + 13, 98, 13)], [(X, 104, 15), (X, 128, 14)]], FERRO, k.pele(35), luz=-.36, sem=35)
    for q in range(5): t.fio([(X - 17 + q, 104 + q * 7), (X - 6, 110 + q * 7), (X, 106 + q * 7)], FERRO, (1, 2, 3), 2, 1.4); t.fio([(X + 17 - q, 104 + q * 7), (X + 6, 110 + q * 7), (X, 106 + q * 7)], FERRO, (3, 3, 4), 2, 1.4)
    poli(t, [(X, 92), (X + 2.6, 104), (X + 13, 107), (X + 2.6, 110), (X, 148), (X - 2.6, 110), (X - 13, 107), (X - 2.6, 104)], LUA, lambda x, y: 0 if abs(x - X) < 2 else 1)
    # espada: comprida, lascada, com a ponta no chão
    sx = X + 47; dx = lambda y: sx - (y - 120) * .10
    lasca = {166: 3, 167: 4, 168: 3, 191: 3, 192: 2, 210: 4, 211: 5, 212: 3}
    poli(t, [(dx(122) - 7, 122), (dx(122) + 7, 122), (dx(224) + 5, 224), (dx(241), 241), (dx(224) - 5, 224)], FERRO, lambda x, y: 0 if x < dx(y) - 2.5 else 3 if abs(x - dx(y)) < 1.4 else 1 if x < dx(y) else 2)
    for y, g in lasca.items():
        for i in range(g): t.pt(dx(y) + 6 - i, y, NADA, 1, True)
    t.massa([[(sx - 22, 114, 2.4), (sx - 10, 120, 4), (sx, 121, 5), (sx + 10, 120, 4), (sx + 22, 114, 2.4)]], FERRO, k.pele(41), luz=-.1, sem=41)
    for lado in (-1, 1): espinho(t, (sx + lado * 21, 115), (sx + lado * 27, 101), 3, FERRO, 1); espinho(t, (sx + lado * 11, 120), (sx + lado * 14, 131), 3, FERRO, 1)
    t.massa([[(sx + .4, 118, 3), (sx + 2.6, 92, 3)]], CAPA, k.casca(43, 3, 9), sem=43); t.massa([[(sx + 3, 86, 5.2)]], FERRO, k.pele(44), sem=44)
    # braço direito dele, com a mão no cabo; o esquerdo solto, com garras compridas demais
    t.massa([[(X + 23, 98, 9), (X + 37, 118, 7.4), (X + 47, 106, 5.6)]], FERRO, k.pele(45), luz=-.3, sem=45)
    for q in range(4): t.massa([[(sx - 5, 97 + q * 4.6, 2.5), (sx + 5, 96 + q * 4.6, 2.4)]], OSSO, k.lisa, luz=-.1, sem=46)
    t.massa([[(X - 25, 98, 10), (X - 38, 124, 7.6), (X - 42, 150, 6), (X - 41, 160, 5)]], FERRO, k.pele(47), luz=-.12, sem=47)
    for q in (128, 137, 146): t.fio([(X - 48, q - 1), (X - 40, q + 2), (X - 33, q)], FERRO, (0, 2, 3), 2, 1)
    espinho(t, (X - 42, 124), (X - 58, 112), 4, FERRO, 1)
    for v, c in ((-5, 24), (-1.6, 30), (1.8, 28), (5, 21)):
        a = X - 41 + v; t.fio([(a, 160), (a + v * .9 - 1, 160 + c * .45), (a + v * .7 + 1, 160 + c * .75)], OSSO, (1, 2), 3, 2.4); t.fio([(a + v * .7 + 1, 160 + c * .72), (a + v * .4 + 3, 160 + c)], OSSO, (2, 3), 2.4, .6)
    # ombreiras: uma de espinhos, enorme, e outra partida
    t.massa([[(X + 18, 88, 9), (X + 28, 94, 8), (X + 32, 102, 5)]], FERRO, k.pele(51), luz=-.24, sem=51); espinho(t, (X + 28, 88), (X + 41, 73), 4, FERRO, 1); espinho(t, (X + 33, 95), (X + 46, 88), 3, FERRO, 1)
    for a, b, c, d, g in ((-20, 84, -24, 48, 4.6), (-28, 86, -42, 52, 5), (-34, 90, -58, 64, 5), (-37, 96, -66, 82, 4.4), (-14, 82, -12, 60, 3.6), (-24, 86, -33, 60, 3.6)): espinho(t, (X + a, b), (X + c, d), g, FERRO, 1)
    t.massa([[(X - 18, 88, 10), (X - 29, 93, 11), (X - 37, 103, 7)]], FERRO, k.pele(53), luz=-.04, sem=53); t.massa([[(X - 24, 100, 6), (X - 35, 109, 6)]], FERRO, k.pele(54), luz=-.12, sem=54)
    # gola, capuz e a caveira de boca aberta demais
    t.massa([[(X - 20, 88, 7), (X, 98, 9), (X + 19, 88, 7)]], CAPA, k.casca(55, 9, 2.4), luz=-.06, sem=55, farpa=1)
    t.massa([[(X, 45, 14), (X, 60, 16), (X, 80, 14)]], CAPA, k.casca(57, 14, 2.4), luz=-.26, sem=57)
    t.massa([[(X, 56, 11.4), (X, 76, 9.6)]], NADA, k.lisa, sem=58, linha=1)
    mapa(t, CAVEIRA_REI, X, 65, OSSO, 0, ALMA)
    # coroa de espinhos cravada no osso
    for i in range(27):
        u = -14 + i * 1.08; w = 45 + 2.6 * math.cos(u / 14 * 1.5) + math.sin(i * 1.9); t.pt(X + u, w, FERRO, 3); t.pt(X + u, w + 1, FERRO, 4); t.pt(X + u, w - 1, FERRO, 2)
    for u, h_, inc in ((-13, 11, -7), (-9, 15, -4), (-5, 12, -2), (-1, 19, 0), (4, 12, 2), (8, 16, 4), (12, 10, 7)): espinho(t, (X + u, 46), (X + u + inc, 46 - h_), 2.2, FERRO, 2)
    for u, w, n in ((-7, 50, 7), (-3, 50, 4), (5, 50, 9)):               # o que escorre da coroa
        for i in range(n): t.pt(X + u, w + i, FERRO, 4, True)
    im = t.imagem(); fundo.alpha_composite(im)
    for lado in (-1, 1): luz_em(fundo, X + lado * 4, 59, (190, 186, 255), 5, .45); t.pt(X + lado * 4, 59, ALMA, 0)
    for lado in (-1, 1): fundo.putpixel((X + lado * 4, 59), (255, 255, 255, 255)); fundo.putpixel((X + lado * 4, 60), (200, 196, 255, 255))
    return fundo


# ------------------------------------------------------------------ Dhormyn
CARNE = Escala(("#7d6a74", "#574756", "#3d3042", "#2a2032", "#1b1423", "#100c17"), "#08060b", "#a9a2b8")
FERRUGEM = Escala(("#d9d4cf", "#9a9496", "#676069", "#443b48", "#2a2330"), "#08070c", "#ffffff")
CABO = Escala(("#9a6a48", "#6e4632", "#472c25", "#2a1a1a"), "#0a0709")
BRASA = Escala(("#fff0b0", "#ff9a3c", "#e0401c", "#7c1812"), "#2a0808")
CAVEIRA_BOI = (
    "00000001", "0000000011", "00000000112", "000000001123", "1000000112##", "11000011####", "11000112#*###", "21000112#**##3", "2100001######3", "31000011####23", " 1000001123 ".strip() + "3", "1100000112", "2100000113", "210000012", "#21000113", "##1000123", "##2100123", "#31000123", "3211001#3", "33110##3", "4321###3", "#1#1#13", "#2#2#23", "######", "1#1#13", "22223", "3333")


def dhormyn():
    W, H, X = 250, 200, 118; t = Cena(W, H, 192); r = random.Random(3)
    # patas de boi, com o pelo caindo
    for lado, luz in ((1, -.24), (-1, -.04)):
        t.massa([[(X + lado * 16, 122, 16), (X + lado * 36, 144, 14), (X + lado * 27, 166, 8), (X + lado * 33, 182, 8)]], CARNE, k.pelo(11, 9, 3), luz=luz, farpa=1.6, sem=11)
        poli(t, [(X + lado * 24, 178), (X + lado * 42, 178), (X + lado * 48, 192), (X + lado * 35, 192), (X + lado * 34, 184), (X + lado * 32, 192), (X + lado * 21, 192)], CABO, lambda x, y: 2 if y > 184 else 1)
    # tripas e correntes na cintura
    for i in range(9): u = -26 + i * 6.4; t.fio([(X + u, 116), (X + u * 1.1 + r.randint(-4, 4), 134), (X + u * 1.05, 142 + r.randint(0, 20))], CARNE, (2, 3, 4), 4, 1.6)
    # costas enormes, tronco aberto
    t.massa([[(X - 38, 66, 25), (X, 50, 30), (X + 38, 66, 25)], [(X, 60, 30), (X, 96, 24), (X, 118, 22)]], CARNE, k.pele(13), luz=-.06, sem=13, forca=.8)
    for i in range(15): u = -58 + i * 8.2; h_ = 44 - 24 * math.cos(u / 60 * 1.4); espinho(t, (X + u, h_ + 15), (X + u * 1.16, h_ - 13 - 6 * (i % 3)), 3.6, OSSO, 2)
    t.massa([[(X, 78, 17), (X, 102, 15)]], NADA, k.lisa, sem=15, linha=1)
    t.massa([[(X, 90, 7), (X, 100, 5)]], BRASA, k.pele(17), luz=-.25, sem=17)                         # o que arde no lugar do coração
    for q in range(6):                                                                                 # costelas que se abrem como boca
        for lado in (-1, 1):
            y = 74 + q * 7; g = 21 - q * 1.7; t.fio([(X + lado * g, y - 6), (X + lado * (g - 3), y + 2), (X + lado * (g * .42), y + 5), (X + lado * 2.5, y + 1)], OSSO, (1, 1, 2) if lado < 0 else (2, 3, 3), 3.6, 1.2)
    # machado: cabo grosso atravessado, lâmina roída
    a, z = (X - 74, 152), (X + 82, 84); ang = math.atan2(z[1] - a[1], z[0] - a[0]); e = k.eixo(z[0], z[1], ang)
    bx, by = X - 62, 146; mx, my = X + 40, 102
    t.massa([[(*a, 4), (*z, 4)]], CABO, k.casca(21, 5, 9), sem=21); t.massa([[(*a, 7)]], FERRUGEM, k.pele(23), sem=23)
    L = [e(-16, 4), e(-24, 26), e(-34, 44), e(-20, 40), e(-15, 47), e(-6, 43), e(0, 50), e(8, 44), e(12, 49), e(20, 42), e(34, 46), e(24, 26), e(15, 4)]
    poli(t, L, FERRUGEM, lambda x, y: 0 if (x - z[0]) * math.sin(-ang) + (y - z[1]) * math.cos(ang) > 36 else 1 + int(k.base.ruido(25, 5)(x, y) * 2.6)); poli(t, [e(-12, -4), e(-6, -20), e(0, -46), e(6, -20), e(12, -4)], FERRUGEM, lambda x, y: 1 if x < z[0] + 14 else 3)
    t.massa([[(*e(-10, 0), 7), (*e(12, 0), 7)]], FERRUGEM, k.pele(27), luz=-.1, sem=27); espinho(t, e(15, 0), e(34, 0), 4, FERRUGEM, 1)
    for q in range(16): u = r.uniform(-20, 20); w = r.uniform(24, 40); t.pt(*e(u, w), BRASA, 3, True); t.pt(*e(u, w + 1), BRASA, 3, True)
    # braços compridos, com as mãos no cabo
    for lado, m_, luz in ((1, (mx, my), -.18), (-1, (bx, by), .04)):
        ox, oy = X + lado * 52, 74; jx, jy = (X + 78, 116) if lado > 0 else (X - 84, 108)
        t.massa([[(ox, oy, 19), ((ox + jx) / 2, (oy + jy) / 2, 14), (jx, jy, 11.5), ((jx + m_[0]) / 2, (jy + m_[1]) / 2, 11), (*m_, 8)]], CARNE, k.pele(29), luz=luz, sem=29, forca=.9)
        for v in range(4): c = (m_[0] - 7 + v * 5, m_[1] - v * 2.2); t.massa([[(c[0], c[1] - 6, 3.2), (c[0] + 1, c[1] + 5, 2.8)]], OSSO, k.lisa, luz=-.2 + luz, sem=31); espinho(t, (c[0] + 1, c[1] + 6), (c[0] + 2, c[1] + 13), 2, OSSO, 2)
        for q in range(5): t.ruga([(ox + lado * (q * 5 - 8), oy - 8 + q * 5), (ox + lado * (q * 5 + 2), oy + 6 + q * 6)], 1)
    # cabeça baixa, à frente do corpo: caveira de boi com chifres
    for lado in (-1, 1): t.massa([[(X + lado * 9, 44, 6), (X + lado * 28, 42, 5.6), (X + lado * 41, 30, 4.2), (X + lado * 38, 13, 2.4), (X + lado * 33, 4, .6)]], OSSO, k.casca(33, 6, 5), luz=-.06 if lado < 0 else -.24, sem=33)
    t.massa([[(X, 50, 13), (X, 66, 9)]], NADA, k.lisa, sem=35)
    mapa(t, CAVEIRA_BOI, X, 58, OSSO, 0, BRASA)
    for u, w, n in ((-3, 70, 9), (2, 71, 14), (5, 69, 6), (-6, 68, 5)):
        for i in range(n): t.pt(X + u, w + i, BRASA, 3)
    im = t.imagem()
    for lado in (-1, 1): luz_em(im, X + lado * 9, 52, (255, 90, 30), 6, .5); im.putpixel((X + lado * 9, 51), (255, 240, 176, 255)); im.putpixel((X + lado * 9, 52), (255, 154, 60, 255))
    luz_em(im, X, 94, (255, 110, 40), 20, .34); return im


# ------------------------------------------------------------------ Fyxes
PANO = Escala(("#6b4a4a", "#472f36", "#2f1f29", "#1e141d", "#120c13"), "#070508", "#d8583a")
PELE_F = Escala(("#d2a493", "#a87468", "#7b4f50", "#53343c", "#33202a"), "#0a0609", "#ff8a4c")
FUMO = Escala(("#4a3f52", "#2d2636", "#1c1723", "#110e17", "#0a080e"), "#040306", "#e0603a")
LAMINA = Escala(("#ffffff", "#d3dae6", "#8b93a8", "#4d5268"), "#0a0a12", "#ffb070")
ROSTO_F = ("44444444", "33344444", "22333444", "11223344", "11122334", "0111#####", "1011##**#3", "101##***#3", "10011###23", "1000112123", "2000111#3", "2000111#3", "300011#23", "20011#*#3", "####**##3", "1#1#1##3", "##1#1#3", "3###33", "2222", "33")


def fyxes():
    W, H, X = 210, 190, 96; t = Cena(W, H, 184); r = random.Random(9)
    # cabelo e fumaça são a mesma coisa: sobem com o vento
    for i in range(13):
        a = -2.7 + i * .20; c = 26 + r.random() * 26; t.massa([[(X + 3, 36, 8), (X + 12 + math.cos(a) * -c * .3 + 8, 34 + math.sin(a) * c * .5, 6), (X + 26 + i * 3.4, 26 - 22 * math.sin(i * .26) + i * 2.6, 3.4), (X + 40 + i * 4 + r.randint(0, 10), 12 + i * 5 + r.randint(-6, 6), .4)]], FUMO, k.casca(41 + i, 12, 1.8), luz=-.2 + .04 * (i % 3), sem=41 + i)
    # saia de tiras queimadas, por cima de calças enfaixadas
    for lado, luz in ((1, -.2), (-1, 0)):
        px_, py = (X + 26, 178) if lado > 0 else (X - 22, 180); t.massa([[(X + lado * 7, 108, 9), (X + lado * 15, 138, 7), (px_, py - 14, 5), (px_ + lado * 2, py, 5)]], PANO, k.pele(51), luz=luz, sem=51)
        for q in range(7): y = 126 + q * 7.4; u = X + lado * (11 + q * 1.8); t.fio([(u - 7, y + 2), (u, y - 1), (u + 7, y + 2)], PELE_F, (2, 3), 2, 1)
        t.massa([[(px_, py, 5), (px_ + lado * 9, py + 2, 3)]], PANO, k.lisa, luz=luz - .1, sem=53)
    for i, (u, w, d) in enumerate(((-17, 156, -16), (-9, 164, -7), (0, 160, 1), (9, 168, 12), (17, 158, 27), (22, 146, 42))): t.massa([[(X + u * .6, 98, 7), (X + u, 124, 6.4), (X + u + d * .6, w - 12, 4), (X + u + d, w + 6, .4)]], PANO, k.casca(55 + i, 15, 2.2), luz=.02 if u < 0 else -.16, farpa=1.8, forca=.85, sem=55 + i)
    # tronco fechado: couro queimado e faixas
    t.massa([[(X - 9, 66, 9), (X, 66, 10), (X + 9, 66, 9)], [(X, 68, 13), (X, 88, 9), (X, 102, 11)]], PANO, k.pele(61), luz=.06, sem=61)
    for q in range(6): t.fio([(X - 13 + q * .7, 68 + q * 5.6), (X, 73 + q * 5.4), (X + 13 - q * .7, 66 + q * 5.6)], PELE_F, (1, 2, 3), 2.6, 1.8)
    t.massa([[(X - 12, 100, 4), (X, 103, 4.4), (X + 12, 99, 4)]], Escala(("#d8b45c", "#a37a34", "#6a4a26", "#3d2a1c"), "#0c0808"), k.casca(63, 4, 3), sem=63); t.fio([(X + 9, 102), (X + 16, 118), (X + 13, 136)], CABO, (0, 1), 3, 1.4)
    # rachaduras com brasa por dentro
    for x0, y0, n in ((-6, 70, 16), (5, 78, 18), (-3, 90, 10), (-14, 130, 14), (13, 128, 18)):
        x_, y_ = X + x0, y0
        for i in range(n): t.pt(x_, y_, BRASA, 1 if i % 3 else 0, True); x_ += r.choice((-1, 0, 1)); y_ += 1
    # braço de trás, com a mão em garra
    t.massa([[(X + 15, 66, 6.4), (X + 31, 84, 5), (X + 42, 72, 4)]], PELE_F, k.pele(65), luz=-.2, sem=65)
    for v in range(5): t.fio([(X + 42, 71), (X + 47 + v * 1.4, 62 + v * 3.6), (X + 52 + v * 1.6, 55 + v * 6)], PELE_F, (2, 3, 4), 2.4, .6)
    # espada comprida, na mão da frente, apontada para o chão
    hx, hy = X - 34, 104; e = k.eixo(hx, hy, 2.18)
    poli(t, [e(8, -2.6), e(60, -4.6), e(92, -2), e(104, 4), e(90, 3), e(58, .8), e(8, 2.4)], LAMINA, lambda x, y: 0 if (x - hx) * -math.sin(2.18) + (y - hy) * math.cos(2.18) < -2 else 2)
    for i in range(12): t.pt(*e(26 + i * 5.6, r.uniform(-2, 1)), BRASA, 2, True); t.pt(*e(27 + i * 5.6, r.uniform(-2, 1)), BRASA, 3, True)
    t.massa([[(*e(5, -6), 2.4), (*e(5, 6), 2.4)]], CABO, k.lisa, sem=67); t.massa([[(*e(3, 0), 2.6), (*e(-22, 0), 2.6)]], CABO, k.casca(69, 3, 9), sem=69)
    t.massa([[(X - 16, 66, 7), (X - 32, 84, 5.4), (hx, hy, 4.6)]], PELE_F, k.pele(71), luz=.02, sem=71)
    for q in range(5): c = (X - 21 - q * 3.6, 74 + q * 5.4); t.fio([(c[0] - 6, c[1] + 2), (c[0], c[1]), (c[0] + 5, c[1] - 3)], PANO, (1, 2), 2.4, 1.6)
    for v in range(4): t.massa([[(hx - 5 + v * .6, hy - 5 + v * 3.6, 2.2), (hx + 4, hy - 4 + v * 3.6, 2)]], PELE_F, k.lisa, luz=-.06, sem=73)
    # pescoço, cabeça baixa e o rosto rasgado
    t.massa([[(X, 60, 5.4), (X, 50, 5)]], PELE_F, k.lisa, luz=-.24, sem=75); t.massa([[(X, 58, 7)]], PANO, k.lisa, luz=-.1, sem=76)
    t.massa([[(X, 34, 11.6), (X, 40, 10)]], FUMO, k.casca(77, 9, 2), luz=-.1, sem=77); t.massa([[(X, 40, 8.6), (X, 48, 5.6)]], PELE_F, k.lisa, sem=78)
    mapa(t, ROSTO_F, X, 43, PELE_F, 0, BRASA)
    for u, a, b in ((-9, 28, 50), (-6, 26, 42), (-2, 25, 39), (3, 25, 41), (7, 26, 45), (10, 29, 53)): t.massa([[(X + u * .7, a, 3.4), (X + u, (a + b) / 2, 2.6), (X + u * 1.1 - 1, b, .3)]], FUMO, k.casca(80 + b, 9, 1.6), luz=.02, sem=81)
    for u, n in ((-4, 15), (5, 19)):                                                                   # o que escorre dos olhos
        for i in range(n): t.pt(X + u + (i > 8), 45 + i, BRASA, 3 if i % 4 else 2, True)
    im = t.imagem()
    for lado in (-1, 1): luz_em(im, X + lado * 5, 40, (255, 80, 40), 6, .5)
    for i in range(34):                                                                                # brasas no ar
        x, y = r.randint(X - 40, W - 4), r.randint(4, 176)
        if not im.getpixel((x, y))[3]: im.putpixel((x, y), r.choice(((255, 154, 60, 255), (224, 64, 28, 255), (255, 226, 150, 255))))
    return im


# ------------------------------------------------------------------ Aluzius
MUSGO = Escala(("#5d6a58", "#3d4a40", "#29332f", "#1a2122", "#101517"), "#050708", "#7dffb0")
FOGO_V = Escala(("#f2fff0", "#9dffb0", "#3fe07c", "#178a55", "#0c4a38"), "#04201a")
GRADE = Escala(("#7d7a76", "#514c50", "#332e38", "#1f1b25"), "#07060a", "#9dffb0")
CAVEIRA_V = ("0000", "000001", "0000001", "00000001", "10000001", "110000011", "1100####1", "110######1", "21###**##2", "3####**###", "32######2", "11####112", "#11111112", "##1111122", "#2111122", "11111123", "#1#1#1#2", "0#0#0#0#", "########", "########", "#######", "#0#0#0#2", "1#1#1#12", "2222222", "33333")


def lanterna(t, im_luz, x, y, tam=1.0, acesa=True):
    g = 6 * tam; t.fio([(x, y - g * 2.2), (x, y - g)], GRADE, (1, 2), 1.4, 1); t.massa([[(x, y, g * .8), (x, y + g * .7, g * .8)]], FOGO_V if acesa else NADA, k.pele(int(x)), luz=.12, sem=int(x))
    if acesa:
        for lado in (-1, 1): t.pt(x + lado * g * .35, y, NADA, 1, True); t.pt(x + lado * g * .35, y + 1, NADA, 1, True)
        for u in (-1, 0, 1): t.pt(x + u, y + g * .75, NADA, 1, True); t.pt(x, y + g * .75 + 1, NADA, 1, True)
        im_luz.append((x, y, int(g * 3.4)))
    for u in (-1, -.36, .36, 1): t.fio([(x + u * g, y - g * .8), (x + u * g * 1.15, y + g * .3), (x + u * g * .9, y + g * 1.5)], GRADE, (0, 1, 2), 1.4, 1)
    t.massa([[(x - g, y - g, 1.6), (x, y - g * 1.4, 2.2), (x + g, y - g, 1.6)]], GRADE, k.lisa, sem=3); t.massa([[(x - g, y + g * 1.6, 1.5), (x + g, y + g * 1.6, 1.5)]], GRADE, k.lisa, sem=4)


def aluzius():
    W, H, X = 230, 210, 108; t = Cena(W, H, 204); r = random.Random(5); luzes = []
    # cajado curvo nas costas, com as lanternas de quem o seguiu
    t.massa([[(X + 34, 200, 4), (X + 38, 120, 4), (X + 34, 44, 4), (X + 14, 10, 3.6), (X - 22, 8, 3), (X - 44, 24, 1.4)]], CABO, k.casca(11, 8, 3), luz=-.1, sem=11)
    for x, y, g in ((X - 43, 44, 1.1), (X - 20, 28, .8), (X + 46, 62, 1), (X + 56, 96, .8)): t.fio([(x, y - 16), (x, y - 8)], GRADE, (2,), 1, 1); lanterna(t, luzes, x, y, g)
    t.fio([(X + 34, 44), (X + 46, 44)], CABO, (1,), 3, 2); t.fio([(X + 37, 78), (X + 56, 78)], CABO, (1,), 3, 2)
    # pernas finas demais e manto em farrapos
    for lado in (1, -1): t.massa([[(X + lado * 9, 130, 8), (X + lado * 19, 160, 5), (X + lado * 13, 184, 3.6), (X + lado * 17, 200, 4)]], MUSGO, k.pele(13), luz=-.1 - .1 * lado, sem=13); [t.fio([(X + lado * 17, 200), (X + lado * (22 + v * 3), 203)], OSSO, (3, 4), 2, .8) for v in range(3)]
    for i, (u, w, d) in enumerate(((-34, 176, -26), (-24, 192, -14), (-12, 184, -5), (0, 196, 2), (12, 186, 7), (24, 194, 16), (34, 178, 24))): trapo(t, [(X + u * .5, 84, 13), (X + u * .9, 124, 10), (X + u + d * .4, w - 24, 6), (X + u + d, w, .4)], MUSGO, 21 + i, luz=.0 if u < 0 else -.2, farpa=2.4)
    t.massa([[(X - 23, 72, 14), (X, 64, 17), (X + 23, 72, 14)], [(X, 74, 18), (X, 104, 13)]], MUSGO, k.casca(31, 11, 2.6), luz=.02, sem=31, farpa=1)
    t.massa([[(X, 84, 9), (X, 104, 7)]], NADA, k.lisa, sem=33)
    for q in range(5):
        for lado in (-1, 1): t.fio([(X + lado * 12, 79 + q * 6), (X + lado * 6, 84 + q * 6), (X + lado * 1.6, 82 + q * 6)], OSSO, (2, 3), 2.4, 1)
    t.massa([[(X, 90, 3.4), (X, 97, 2.6)]], FOGO_V, k.pele(35), sem=35)
    # braço da lanterna, erguido; braço do gancho, com corrente
    t.massa([[(X - 27, 74, 8), (X - 56, 96, 5), (X - 76, 80, 3.6)]], MUSGO, k.casca(41, 9, 2.4), luz=.02, sem=41, farpa=1.4)
    for v in range(4): t.fio([(X - 76, 80), (X - 82 + v, 77 + v * 3), (X - 86 + v * 2, 84 + v * 3), (X - 82 + v * 2, 91 + v)], OSSO, (1, 2, 3), 2.6, .8)
    lanterna(t, luzes, X - 82, 110, 1.9)
    t.massa([[(X + 27, 74, 8), (X + 50, 108, 5), (X + 62, 132, 3.6)]], MUSGO, k.casca(43, 9, 2.4), luz=-.16, sem=43, farpa=1.4)
    for v in range(4): t.fio([(X + 62, 132), (X + 58 + v * 3, 142), (X + 57 + v * 3.6, 152 - abs(v - 1.5) * 2)], OSSO, (2, 3), 2.4, .8)
    for i in range(9): c = (X + 65 + 7 * math.sin(i * .5), 146 + i * 4.6); t.fio([(c[0] - 1.6, c[1]), (c[0], c[1] - 2), (c[0] + 1.6, c[1]), (c[0], c[1] + 2), (c[0] - 1.6, c[1])], GRADE, (0, 1), 1, 1)
    t.massa([[(X + 62, 188, 3), (X + 74, 196, 3.4), (X + 90, 190, 3), (X + 94, 174, 1.8), (X + 88, 166, .4)]], GRADE, k.pele(45), luz=.12, sem=45)
    # a cabeça arde dentro de uma gaiola de ferro
    hy = 40; t.massa([[(X, hy - 5, 13), (X, hy + 9, 10)]], NADA, k.lisa, sem=51)
    for i in range(9): u = -12 + i * 3; t.massa([[(X + u * .8, hy - 9, 3.4), (X + u * 1.1 + 2 * math.sin(i * 2.1), hy - 21 - 4 * (i % 3), 1.8), (X + u * 1.2 + 3, hy - 29 - 5 * (i % 2), .3)]], FOGO_V, k.pele(53 + i), luz=-.12, sem=53 + i)
    mapa(t, CAVEIRA_V, X, hy + 2, FOGO_V, 0, FOGO_V, 1)
    for u in (-15, -8, 8, 15): t.fio([(X + u * .7, hy - 17), (X + u * 1.1, hy - 4), (X + u, hy + 12), (X + u * .7, hy + 20)], GRADE, (0, 1, 2), 2, 1.6)
    for y, g in ((hy - 17, 11), (hy + 20, 11)): t.massa([[(X - g, y, 2), (X, y + 2, 2.2), (X + g, y, 2)]], GRADE, k.lisa, sem=61)
    t.massa([[(X - 24, 66, 5), (X, 71, 6), (X + 24, 66, 5)]], MUSGO, k.casca(63, 7, 2.4), luz=.10, sem=63, farpa=2)
    im = t.imagem()
    for x, y, g in luzes: luz_em(im, x, y, (90, 255, 150), g, .42)
    luz_em(im, X, hy, (120, 255, 170), 34, .30); luz_em(im, X, 92, (90, 255, 150), 16, .35); return im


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
    W, H = 330, 190; o = Image.new("RGBA", (W, H)); px = o.load(); n, n2 = k.base.ruido(len(nome) + 21, 24), k.base.ruido(len(nome) + 22, 6); F = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for c in tons]; q = TODOS[nome](); dx, dy = (W - q.width) // 2, max(2, H - q.height)
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - W / 2) / 1.5, y - 70); px[x, y] = F[max(0, min(4, int(4.4 - d / 30 + (n(x * .6, y * 1.4) - .5) * 2.6 + (n2(x, y * 2) - .5) * .6)))]
    r = random.Random(len(nome))
    for _ in range(46): x, y = r.randrange(W), r.randrange(H); px[x, y] = brilho
    o.alpha_composite(q.crop((0, 0, q.width, min(q.height, H - dy))), (dx, dy)); return o


def exportar():
    P = "Jogo/Assets/_Project/Art/UI/Portraits"; quadro_borius().save(f"{P}/quadro_borius_0.png")
    quadro("dhormyn", ("#0f0a10", "#1c1218", "#2e1c20", "#472a28", "#6a3c30"), (255, 154, 60, 255)).save(f"{P}/quadro_dhormyn_0.png")
    quadro("fyxes", ("#150a0c", "#2a1114", "#4a1c1a", "#74301f", "#a34c28"), (255, 226, 150, 255)).save(f"{P}/quadro_fyxes_0.png")
    quadro("aluzius", ("#050d0d", "#0a1a19", "#102b28", "#184239", "#235c4c"), (157, 255, 176, 255)).save(f"{P}/quadro_aluzius_0.png")


# ------------------------------------------------------------------ folha de movimento
CENTRO = {"borius": 146, "dhormyn": 118, "fyxes": 96, "aluzius": 108}
PES = {"borius": 10, "dhormyn": 8, "fyxes": 6, "aluzius": 6}


def partes(nome):
    """Todos os movimentos a partir da pose. O corpo respira, se inclina e avança em pixels inteiros, com os pés no mesmo lugar."""
    import corpo_efeitos as fx
    base_ = TODOS[nome](); cx = CENTRO[nome]; W = 2 * max(cx, base_.width - cx) + 24; b = Image.new("RGBA", (W, base_.height)); b.alpha_composite(base_, (W // 2 - cx, 0)); H = b.height; chao = H - PES[nome]; ruido = k.base.ruido(77, 5)

    def pose(incl=0.0, sobe=0, anda=0, onda=0.0):
        o = Image.new("RGBA", b.size)
        for y in range(H):                                              # cada linha anda inteira: quanto mais alta, mais longe
            alto = max(0, chao - y) / chao; de = y + int(round(sobe * alto))
            if 0 <= de < H: o.paste(b.crop((0, de, W, de + 1)), (int(round(incl * alto * alto + anda + onda * math.sin(y * .09) * alto)), y))
        return o

    def acesa(q, f=.35):
        p = q.load()
        for y in range(H):
            for x in range(W):
                c = p[x, y]
                if c[3] and max(c[:3]) - min(c[:3]) > 90 or c[3] and min(c[:3]) > 215: p[x, y] = tuple(int(v + (255 - v) * f) for v in c[:3]) + (255,)
        return q

    def some(q, f):
        o = q.copy(); p = o.load()
        for y in range(H):
            for x in range(W):
                if p[x, y][3] and ruido(x, y) + (y / H - .5) * .4 < f: p[x, y] = (0, 0, 0, 0)
        return o
    s = lambda f: math.sin(f * 2 * math.pi); tonto = [pose(-9, -4, 0, 1.5), pose(-6, -5, 0, -1.5)]; fim = pose(-14, -12)
    return {"disfarce": [pose(), pose(0, 1)], "acordar": [pose(0, -5), pose(0, -2), acesa(pose(0, 2)), acesa(pose(0, 4))], "parado": [pose(.8 * s(i / 6), 1.4 * s(i / 6), 0, .8 * s(i / 6 + .2)) for i in range(6)],
            "andar": [pose(5 + 1.5 * s(i / 8), 1.8 * abs(s(i / 8)), 0, 1.4 * s(i / 8)) for i in range(8)], "aviso": [acesa(pose(-7, 3)), acesa(pose(-11, 6), .55), acesa(pose(-13, 7), .75)], "golpe": [acesa(pose(16, 0, 4)), pose(22, -4, 7), pose(12, -3, 4)],
            "cansado": [pose(5 + s(i / 3), -6 + s(i / 3)) for i in range(3)], "tonto": tonto, "morte": [tonto[0], pose(-12, -8), fim] + [some(fim, q) for q in (.30, .42, .54, .66, .80)], "dano": [fx.clarao(pose(-6)), pose(-6), pose(-3), pose()]}


TODOS = {"borius": borius, "dhormyn": dhormyn, "fyxes": fyxes, "aluzius": aluzius}


def prancha(nomes, fator=3, fundo=(52, 50, 68, 255)):
    ims = [TODOS[n]() for n in nomes]; o = Image.new("RGBA", (sum(i.width for i in ims), max(i.height for i in ims)), fundo); x = 0
    for i in ims: o.alpha_composite(i, (x, o.height - i.height)); x += i.width
    return o.resize((o.width * fator, o.height * fator), 0)


if __name__ == "__main__":
    prancha(sys.argv[2:] or list(TODOS)).save(sys.argv[1])
