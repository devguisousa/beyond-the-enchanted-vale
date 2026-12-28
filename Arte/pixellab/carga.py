"""O herói segura o botão e junta mana. Cada elemento junta do seu jeito, e o desenho conta quanto falta:

arcano: sete runas acendem em volta dos pés, uma a uma, e um risco torto as liga. Fechou, está pronto.
brasas: o chão racha a partir dos pés, e o fogo sobe pelas rachaduras.
marés: uma poça se abre, as gotas chovem para cima e, no fim, a água se ergue em três braços.
Tudo é desenhado na metade do tamanho e dobrado sem degraus, com o acabamento dos outros feitiços (grao.py).
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import brasas as br  # noqa: E402
import grao  # noqa: E402
import magia  # noqa: E402

c, TAU = br.c, br.TAU


class Tela(br.Tela):
    """A tela das brasas com o ruído mais miúdo, porque aqui o desenho dobra de tamanho no fim."""
    trama = 1

    def __init__(s, w, h, sem=1):
        super().__init__(w, h, sem); s.n1, s.n2 = br.m.base.ruido(sem * 7 + 1, 5), br.m.base.ruido(sem * 7 + 2, 2)


NOITE = [c(x) for x in ("#0f0620", "#1a0a38", "#26104d", "#3a1a70")]
ARCO = [c(x) for x in ("#47208a", "#7f2ee6", "#b257f7", "#e88cff", "#ffdcf6", "#ffffff")]
FUNDO = [c(x) for x in ("#04101f", "#08203a", "#0b3054", "#0f4672")]
AGUA = [c(x) for x in ("#0f4f80", "#1a86bd", "#3fbfe0", "#94e6f2", "#e6fdfb", "#ffffff")]
JUNTA, PRONTO, ESTALO = 16, 16, 8                                    # quadros de cada fase
W, H, OX, OY = 80, 72, 40, 50                                        # chão: os pés do herói ficam a 44 px da base, já dobrado
L_, O_ = 72, 36                                                      # ponta do cajado ou livro
# (ângulo, distância): nenhuma runa à mesma distância da outra
RUNAS = [(.35, 1.0), (1.22, .92), (2.02, 1.06), (2.95, .95), (3.72, 1.08), (4.63, .90), (5.58, 1.04)]


def dobrar(T, linha=None):
    im = grao.dobrar(T.im); return grao.contornar(im, linha) if linha else im


def contorno(T, k, so=None):
    """Um bloco escuro em volta do que está claro, para o feitiço se separar da grama."""
    px, novos = T.px, []
    for y in range(T.h):
        for x in range(T.w):
            if not px[x, y][3] and any(0 <= x + i < T.w and 0 <= y + j < T.h and px[x + i, y + j][3] and (so is None or px[x + i, y + j] in so) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                novos.append((x, y))
    for q in novos:
        px[q] = k


def risco(T, x0, y0, x1, y1, k, sem, treme=1.6, ate=1.0, falha=0.):
    """Linha torta de um bloco, entre dois pontos."""
    r = random.Random(sem); d = math.hypot(x1 - x0, y1 - y0); n = max(2, int(d / 4)); D = [0] + [r.uniform(-treme, treme) for _ in range(n - 1)] + [0]; nx, ny = -(y1 - y0) / d, (x1 - x0) / d
    for i in range(int(d * ate) + 1):
        q = i / d * n; j = min(n - 1, int(q)); v = D[j] + (D[j + 1] - D[j]) * (q - j)
        if r.random() >= falha:
            T.ponto(x0 + (x1 - x0) * i / d + nx * v, y0 + (y1 - y0) * i / d + ny * v, k)


def lasca(T, x, y, tam, tons, brilho=0):
    """Pedaço de cristal em pé: claro de um lado, escuro do outro."""
    for j in range(tam + 2):
        T.ponto(x, y - j, tons[4 if j > tam - 1 or brilho else 3]); T.ponto(x + 1, y - j, tons[1]) if 0 < j < tam + 1 else None


def pedra(T, cx, cy, raio, giro, tons, escuro, pontas=7, sem=3, achata=1.0):
    """Miolo de cristal bruto: pontas desiguais, faces chapadas."""
    r = random.Random(sem); P = [r.uniform(.62, 1.18) for _ in range(pontas)]
    for y in range(int(cy - raio * 1.5) - 1, int(cy + raio * 1.5) + 2):
        for x in range(int(cx - raio * 1.5) - 1, int(cx + raio * 1.5) + 2):
            dx, dy = x + .5 - cx, (y + .5 - cy) / achata; a = (math.atan2(dy, dx) + giro) % TAU / TAU * pontas; i = int(a); f = abs(a - i - .5) * 2; d = math.hypot(dx, dy) / raio / (P[i % pontas] * (.52 + .48 * (1 - f)) + .12)
            if d < 1:
                face = (i % 3 == 0) - (dx + dy > raio * .5); T.ponto(x, y, tons[max(0, min(5, (5 if d < .22 else 4 if d < .40 else 3 if d < .62 else 2 if d < .84 else 1) + (face if d > .5 else 0)))])


def puxados(T, i, n, quantos, sem, de, ate, tons, giro=1.6, volta=False, forma="risco"):
    """Pedacinhos que vêm de fora e entram no centro, cada um no próprio compasso, em curva."""
    r = random.Random(sem)
    for k in range(quantos):
        a, ini, g, dur = r.uniform(0, TAU), r.random(), r.uniform(.6, 1.4), r.uniform(.45, .7); q = (i / n - ini) % 1 if volta else (i / n - ini * .55) ; q = q / dur
        if not 0 <= q < 1:
            continue
        R = ate + (de * r.uniform(.75, 1.1) - ate) * (1 - q ** 1.5); b = a + giro * g * q; x, y = O_ + math.cos(b) * R, O_ + math.sin(b) * R
        if forma == "risco":
            for j in range(1 + int(3 * q)):
                T.ponto(x + math.cos(b - .10) * j * 1.2, y + math.sin(b - .10) * j * 1.2, tons[max(1, 5 - j - (q < .35))])
        else:                                                           # gota: gorda e com a cauda para fora
            T.ponto(x, y, tons[4]); T.ponto(x + math.cos(b) * 1.2, y + math.sin(b) * 1.2, tons[2]); T.ponto(x + 1, y, tons[3]) if k % 2 else None


# ------------------------------------------------------------------ arcano
def lugar(k, r=1.0):
    a, d = RUNAS[k]; return OX + math.cos(a) * 29 * d * r, OY + 1 + math.sin(a) * 15.5 * d * r


def runa(T, k, x, y, tom, sombra=True):
    for j, l in enumerate(magia.RUNAS[k % 8]):
        for i, z in enumerate(l):
            if z == "x":
                T.ponto(x - 1 + i, y - 2 + j, ARCO[tom])


def arcano_chao(fase):
    n = JUNTA if fase == "junta" else PRONTO; L = []; r = random.Random(9); soltas = [(r.uniform(0, TAU), r.uniform(.45, 1.12), r.random(), r.choice((1, 2, 2, 3))) for _ in range(9)]
    for i in range(n):
        T = Tela(W, H, 14); t = (i + 1) / n if fase == "junta" else 1; v = i / n
        R = 4 + 19 * t ** .7; T.vulto(lambda x, y: math.hypot((x - OX) / R, (y - OY - 1) / (R * .52)), (0, 0, W, H), .16 - .06 * t, (0, 0), .74, NOITE, ARCO, .2 + .4 * t)
        aceso = t * 7.0
        for k in range(7):                                              # o risco que liga uma runa à outra
            q = min(1, max(0, aceso - k - .4)) if fase == "junta" else 1
            if q > 0:
                (x0, y0), (x1, y1) = lugar(k), lugar((k + 1) % 7); onda = (int(v * 7) - k) % 7 if fase != "junta" else 9; risco(T, x0, y0, x1, y1, ARCO[4 if onda == 0 else 3 if onda == 1 or fase == "junta" and q < 1 else 2], 60 + k, 1.5, q)
        if fase != "junta":                                             # línguas de sombra viva, atrás do herói
            for x, y, a, l, h, sm in ((-22, -8, 104, 4.4, 20, 1), (-15, -11, 92, 4.0, 29, 2), (-5, -13, 86, 3.4, 19, 3), (9, -13, 93, 3.8, 24, 4), (17, -10, 82, 4.8, 33, 5), (25, -6, 72, 3.4, 16, 6), (-29, -1, 114, 2.6, 11, 7), (30, 1, 66, 2.4, 9, 8)):
                T.fogueira(OX + x, OY + y, a, l, h * (.92 + .10 * math.sin(TAU * v + sm * 2)), br.dentes(sm + 40, 2 + sm % 2, v, 1, 2.2, .80), ARCO, 4 if sm % 3 else 5, 1, .10, .10, i * 3 % 48)
        for k in range(7):                                              # as runas por cima de tudo
            if aceso <= k:
                continue
            x, y = lugar(k); novo = aceso - k; onda = (int(v * 7) - k) % 7
            tom = (5 if novo < 1 else 4) if fase == "junta" else 5 if onda == 0 else 4 if onda in (1, 6) else 3
            for a in range(-2, 3):
                for b in range(-3, 3):
                    T.ponto(x + a, y + b, NOITE[0]) if abs(a) + abs(b + .5) < 4 else None
            runa(T, k, x, y, tom)
            if fase == "junta" and novo < .7:                           # estalo de quando acende
                for a, b in ((0, -5), (4, -1), (-4, 0), (0, 4)):
                    T.ponto(x + a, y + b, ARCO[4])
        for a, d, z, tam in soltas:                                     # lascas arrancadas do chão, que flutuam
            sobe = max(0, t - .25 - z * .35) * 30 if fase == "junta" else (max(0, 1 - .25 - z * .35) * 30 + 1.6 * math.sin(TAU * (v + z)))
            if sobe > 1:
                x, y = OX + math.cos(a) * 26 * d, OY + math.sin(a) * 13 * d; T.ponto(x, y, NOITE[0]); T.ponto(x + 1, y, NOITE[0]); lasca(T, x, y - sobe, tam, ARCO, fase != "junta" and int(v * 8 + z * 8) % 8 == 0)
        if fase != "junta" and i % 8 in (2, 3):                         # descarga entre duas runas que não são vizinhas
            a, b = lugar((i // 8) * 3 % 7), lugar(((i // 8) * 3 + 3) % 7); risco(T, *a, *b, ARCO[5 if i % 8 == 2 else 3], 90 + i // 8, 4.5)
        L.append(dobrar(T, NOITE[0]))
    return L


def arcano_ponta(fase):
    n = JUNTA if fase == "junta" else PRONTO; L = []
    for i in range(n):
        T = Tela(L_, L_, 15); t = (i + 1) / n if fase == "junta" else 1; v = i / n; R = 1.2 + 4.4 * t ** 1.2 if fase == "junta" else 6.0 + .6 * math.sin(TAU * v * 2)
        puxados(T, i, n, 22 if fase == "junta" else 12, 5, 33 if fase == "junta" else 25, 4, ARCO, 1.9, fase != "junta")
        for k, (d, vel, tam) in enumerate(((9, 1, 2), (12, -1, 1), (10.5, 1, 3))):    # três lascas em órbita torta
            if t > .3 + k * .2:
                a = TAU * vel * v + k * 2.3; x, y = O_ + math.cos(a) * d * (1 + .1 * k), O_ + math.sin(a) * d * (.55 + .2 * k); lasca(T, x, y + tam // 2, tam, ARCO)
        pedra(T, O_, O_, R, (0 if fase == "junta" else 0) + (i // 2) * TAU / 7 * (1 if fase == "junta" else 7 / 8 * 1), ARCO, NOITE, 7 if fase == "junta" else 7, 4)
        if fase != "junta" and i % 8 < 3:
            T.raio(O_, O_, (40, 205)[i // 8] + i % 8 * 6, 15, 30 + i // 8, 5 if i % 8 < 2 else 3, 1, ARCO, False)
        L.append(dobrar(T, NOITE[0]))
    return L


# ------------------------------------------------------------------ brasas
FENDAS = [(12, 30, 3), (58, 19, 8), (101, 17, 5), (148, 27, 11), (191, 33, 14), (238, 20, 17), (292, 21, 21), (334, 28, 25)]


def fenda(T, ang, comp, sem, t, calor, ate=1.0):
    """Rachadura no chão, achatada pela vista. Devolve por onde passou."""
    r = random.Random(sem); a = math.radians(ang); x, y, P = OX, OY + 1, []; falta = comp
    while falta > 0:
        p = min(falta, r.uniform(2.5, 5)); b = a + r.uniform(-1, 1)
        for i in range(int(p) + 1):
            P.append((x + math.cos(b) * i, y + math.sin(b) * i * .55))
        x += math.cos(b) * p; y += math.sin(b) * p * .55; falta -= p
    n = max(0, int(len(P) * min(1, ate))); P = P[:n]
    for j, (u, w) in enumerate(P):
        q = j / max(1, len(P)); T.ponto(u, w + 1, br.CARVAO[0]); T.ponto(u, w, br.CHAMA[max(0, min(5, int(calor + 1.6 * (1 - q) + (j > n - 3 and ate < 1) * 2)))])
        if q < .5:
            T.ponto(u + 1, w, br.CHAMA[max(0, min(5, int(calor + .4)))])
    return P


def brasa_chao(fase):
    n = JUNTA if fase == "junta" else PRONTO; L = []; r = random.Random(4); fag = [(r.uniform(-28, 28), r.uniform(-9, 9), r.random(), r.uniform(16, 30), r.randrange(4)) for _ in range(15)]
    for i in range(n):
        T = Tela(W, H, 9); t = (i + 1) / n if fase == "junta" else 1; v = i / n; R = 5 + 25 * t ** .8
        T.vulto(lambda x, y: math.hypot((x - OX) / R, (y - OY - 1) / (R * .5)), (0, 0, W, H), .14 - .04 * t, (0, 0), .74, vivo=.1 + .4 * t)
        pontas = [fenda(T, a, c_, s, t, 1.2 + 2.0 * t + (.6 * math.sin(TAU * v + s) if fase != "junta" else 0), t * 1.25 - .1 * (s % 3)) for a, c_, s in FENDAS]
        sobe = max(0, (t - .3) / .7)                                    # o fogo nasce nas rachaduras, de trás para a frente
        for k, (x, y, a, l, h) in enumerate(((-28, -2, 108, 3.0, 12), (-22, -7, 100, 3.8, 21), (-15, -10, 94, 4.6, 32), (-6, -13, 86, 4.0, 21), (4, -13, 94, 3.6, 18), (12, -12, 88, 4.6, 30), (20, -8, 80, 4.2, 23), (28, -2, 72, 3.0, 13))):
            q = min(1, max(0, sobe * 1.5 - (k * 5 % 8) * .07))
            if q > .1:
                T.fogueira(OX + x, OY + y, a, l * (.5 + .5 * q), h * q * (.92 + .10 * math.sin(TAU * v * (1 if fase != "junta" else 3) + k * 2)), br.dentes(k + 50, 2 + k % 2, v if fase != "junta" else v * 2, 1, 2.2, .80), br.CHAMA, 6 if k in (2, 5) and fase != "junta" else 5 if q > .6 else 4, 1, .10, .11, i * 3 % 48)
        for k, (x, y, l, h) in enumerate(((-20, 8, 2.6, 7), (13, 11, 3, 9), (25, 6, 2.4, 6))):      # línguas baixas na frente
            if sobe > .5:
                T.fogueira(OX + x, OY + y, 90, l, h * sobe * (.85 + .2 * math.sin(TAU * v * 2 + k * 2.1)), br.dentes(k + 70, 2, v, 1, 1.3, 1), br.CHAMA, 5, 1, .2, .1, i * 3 % 48)
        for x, y, z, alto, k in fag:
            q = (z + v * (1 if fase != "junta" else 2)) % 1
            if q < t:
                a, b = OX + x * (1 - .25 * q) + 1.5 * math.sin(TAU * (q + z)), OY + y - alto * q; T.ponto(a, b, br.CHAMA[5 if q < .3 else 3 if q < .65 else 1]); T.ponto(a + 1, b, br.CHAMA[3 if q < .4 else 1]) if k == 0 else None
        L.append(dobrar(T, br.CARVAO[0]))
    return L


def brasa_ponta(fase):
    """Uma brasa que toma ar: engole fagulhas e vira uma labareda que não cabe na mão."""
    n = JUNTA if fase == "junta" else PRONTO; L = []
    for i in range(n):
        T = Tela(L_, L_, 16); t = (i + 1) / n if fase == "junta" else 1; v = i / n; g = t ** 1.1
        puxados(T, i, n, 20 if fase == "junta" else 11, 8, 32 if fase == "junta" else 24, 4, br.CHAMA, 1.2, fase != "junta")
        R = 1.5 + 4 * g
        for x, a, l, h, s in ((-2.4, 122, .66, .85, 1), (2.6, 60, .64, 1.0, 2), (0, 92, 1.0, 1.45, 3)):
            T.fogueira(O_ + x * g, O_ + 3 * g, a, R * l, (3 + 9 * g) * h * (.93 + .1 * math.sin(TAU * v * 2 + s)), br.dentes(s + 80, 3, v if fase != "junta" else v * 2, 1, 2.0, .85), br.CHAMA, 6 if s == 3 else 5, 1, .34, .10, i * 3 % 48)
        if fase != "junta" and i % 8 < 3:
            T.raio(O_, O_, (148, 28)[i // 8] - i % 8 * 5, 13, 44 + i // 8, 5 if i % 8 < 2 else 3, 1, br.CHAMA, False)
        L.append(dobrar(T, br.CARVAO[1]))
    return L


# ------------------------------------------------------------------ marés
def poca(T, R, v, cheio):
    """Poça de borda viva. Os anéis andam para dentro: a água está sendo chamada."""
    def beira(a):
        return 1 + .10 * math.sin(a * 2 + 1 + .5 * math.sin(TAU * v)) + .06 * math.sin(a * 5 - TAU * v) + .05 * math.sin(a * 3 + 2)
    for y in range(int(OY - R * .7), int(OY + R * .75) + 2):
        for x in range(int(OX - R * 1.3), int(OX + R * 1.3) + 1):
            dx, dy = (x + .5 - OX) / R, (y + .5 - OY - 1) / (R * .52); a = math.atan2(dy, dx); d = math.hypot(dx, dy) / beira(a)
            if d >= 1:
                continue
            anel = (d * 2.6 + v * (1 if cheio else 2) + .10 * math.sin(a * 3 + 1)) % 1; quebra = T.n2(x, y)
            k = AGUA[3 if quebra > .55 else 2] if d > 1 - 1.5 / R and dy < .55 else FUNDO[0] if d > 1 - 1.5 / R else AGUA[1 if quebra > .42 else 0] if anel < .20 and quebra > .30 else FUNDO[3 if d > .72 else 2 if d > .4 else 1]
            T.ponto(x, y, k)


def braco(T, x, y, alto, curva, larg, v, fs):
    """Onda fina que se ergue da poça, se enrola na ponta e respinga. Larga no pé, com a crista quebrada."""
    n = int(alto * 1.6); P = []; x0, y0 = x, y; r = random.Random(int(fs * 10)); grumo = [r.uniform(-.5, .9) for _ in range(12)]
    for i in range(n):
        q = i / n; g = grumo[int(q * 9 - v * 12) % 12]; P.append((x, y, max(.6, larg * ((1 - q) ** .8 + .5 * max(0, .16 - q) / .16) + g * (.5 + .5 * q)))); a = math.pi / 2 + curva * (q ** 2.2 * 3.3 - .42 * math.sin(q * math.pi)) + .22 * math.sin(q * 6 - TAU * v + fs); x += math.cos(a) * .78; y -= math.sin(a) * .78
    lado = 1 if curva > 0 else -1                                      # a crista fica no lado de fora da curva
    for cheia, k in ((1.0, 0), (.70, 1), (.34, 2)):
        for j, (px, py, w) in enumerate(P):
            r2 = w * cheia; d = (1 - cheia) * w * .55 * lado
            for yy in range(int(py - r2), int(py + r2) + 2):
                for xx in range(int(px + d - r2), int(px + d + r2) + 2):
                    if yy <= y0 - abs(xx - x0) * .12 + 1 and math.hypot(xx + .5 - px - d, yy + .5 - py) <= max(.55, r2) and (cheia == 1 or T.n2(xx, yy + v * 32 % 16) > .28):
                        T.ponto(xx, yy, AGUA[k])
    for j, (px, py, w) in enumerate(P):
        q = j / n; k = (j + int(v * 32)) % 16
        if q > .35 and k not in (4, 5, 11):                            # espuma na crista
            T.ponto(px + w * .7 * lado, py - (q > .7), AGUA[5 if q > .6 else 4])
        if q > .5 and k in (2, 9):
            T.ponto(px + (w + 1.4) * lado, py - 1, AGUA[4])
    px, py, _ = P[-1]
    for z in (0, .37, .7):                                              # a ponta pinga
        q = (z + v * 2) % 1; T.ponto(px - lado * (1 + 2 * q), py + 9 * q ** 1.6, AGUA[4 if q < .4 else 2])
    for k in range(7):                                                  # a água ferve no pé
        q = (k * .37 + v) % 1; T.ponto(x0 + (k - 3) * 1.6, y0 + 1 - 2.4 * math.sin(math.pi * q), AGUA[4 if q < .5 else 3])


def mare_chao(fase):
    n = JUNTA if fase == "junta" else PRONTO; L = []; r = random.Random(12); gotas = [(r.uniform(-1, 1), r.uniform(-1, 1), r.random(), r.uniform(14, 30), r.choice((1, 2, 2, 3))) for _ in range(20)]
    for i in range(n):
        T = Tela(W, H, 21); t = (i + 1) / n if fase == "junta" else 1; v = i / n; poca(T, 4 + 25 * t ** .7, v, fase != "junta")
        ergue = max(0, (t - .45) / .55) ** .8; corpo = Tela(W, H, 22)
        for x, y, alto, cv, lg, fs in ((-23, -3, 27, -.80, 2.8, .4), (-9, -11, 20, .75, 2.2, 5.2), (13, -11, 24, -.62, 2.6, 2.1), (25, -3, 18, .85, 2.3, 4.0)):
            if ergue > .08:
                braco(corpo, OX + x, OY + y + 2, alto * ergue * (1 + .05 * math.sin(TAU * v + fs)), cv, lg * (.6 + .4 * ergue), v, fs)
        contorno(corpo, FUNDO[0])
        for x, y, *_ in ((-23, -3), (-9, -11), (13, -11), (25, -3)):    # no pé, a água emenda na poça
            for u in range(-7, 8):
                for w in range(1, 4):
                    if 0 <= OX + x + u < W and corpo.px[OX + x + u, OY + y + 2 + w] == FUNDO[0]:
                        corpo.px[OX + x + u, OY + y + 2 + w] = AGUA[3 if (u + i // 2) % 5 == 0 else 1] if abs(u) < 5 else (0, 0, 0, 0)
        T.im.alpha_composite(corpo.im); T.px = T.im.load()
        for x, y, z, alto, tam in gotas:                                # chuva ao contrário
            q = (z + v * (1 if fase != "junta" else 2)) % 1
            if q < .2 + .8 * t and (z * 7) % 1 < .35 + t * .65:
                a, b = OX + x * 25 * t ** .7, OY + 1 + y * 11 * t ** .7 - alto * q ** 1.4
                for j in range(tam):
                    T.ponto(a, b + j, AGUA[4 if j == 0 else 3 if j == 1 else 2])
                if q < .16:
                    T.ponto(a - 1, OY + 1 + y * 11 * t ** .7, AGUA[3]); T.ponto(a + 1, OY + 1 + y * 11 * t ** .7, AGUA[3])
        L.append(dobrar(T, FUNDO[0]))
    return L


def mare_ponta(fase):
    """Um globo de água que não para quieto, com uma fita que passa pela frente e por trás."""
    n = JUNTA if fase == "junta" else PRONTO; L = []
    def fita(T, R, v, frente):
        for j in range(46):
            a = j / 46 * 4.7 + TAU * v; s = math.sin(a)
            if (s > 0) == frente:
                q = j / 45; x, y = O_ + math.cos(a) * R * (1.45 + .2 * q), O_ + s * R * .75 + math.cos(a) * R * .55
                if j % 9 < 6 or q > .75:
                    T.ponto(x, y, AGUA[4 if q > .8 else 3 if q > .45 else 2])
    for i in range(n):
        T = Tela(L_, L_, 23); t = (i + 1) / n if fase == "junta" else 1; v = i / n; R = 1.4 + 4.4 * t if fase == "junta" else 6.0
        puxados(T, i, n, 20 if fase == "junta" else 10, 13, 32 if fase == "junta" else 25, 5, AGUA, 1.5, fase != "junta", "gota")
        if t > .5:
            fita(T, R, v, False)
        for y in range(int(O_ - R * 1.4), int(O_ + R * 1.4) + 1):
            for x in range(int(O_ - R * 1.4), int(O_ + R * 1.4) + 1):
                dx, dy = x + .5 - O_, y + .5 - O_; a = math.atan2(dy, dx); d = math.hypot(dx, dy) / R / (1 + .09 * math.sin(2 * a + TAU * v * (1 if fase != "junta" else 2)) + .06 * math.sin(3 * a - TAU * v))
                if d < 1:
                    luz = -(dx * .5 + dy * .85) / R; giro = math.sin(d * 5 - a * 2 + TAU * v); T.ponto(x, y, AGUA[max(0, min(5, (4 if luz > .55 else 3 if luz > .05 else 1) if d > .78 else 1 + (giro > .45) - (luz < -.35)))])
        if R > 3.5:
            for a, b in ((-.42, -.50), (-.30, -.56), (-.52, -.34), (.40, .46)):
                T.ponto(O_ + a * R, O_ + b * R, AGUA[5 if b < 0 else 3])
        if t > .5:
            fita(T, R, v, True)
        L.append(dobrar(T, FUNDO[0]))
    return L


# ------------------------------------------------------------------ o instante em que fica pronto
def estalo(tipo):
    """A energia fecha: o chão responde com um anel quebrado e pedaços que saltam."""
    quente, frio = {"magia": (ARCO, NOITE), "fogo": (br.CHAMA, br.CARVAO), "agua": (AGUA, FUNDO)}[tipo]; r = random.Random(len(tipo)); L = []; P = [(r.uniform(0, TAU), r.uniform(.7, 1.15), r.uniform(6, 22), r.randrange(8), r.uniform(.6, 1)) for _ in range(15)]
    for i in range(ESTALO):
        T = Tela(W, H, 31); q = (i + 1) / ESTALO; e = 1 - (1 - q) ** 2.2; R = 13 + 25 * e
        for j in range(int(R * 5)):
            a = j / (R * 5) * TAU; f = .5 + .3 * math.sin(a * 3 + 1) + .25 * math.sin(a * 7 + 2 + len(tipo))
            if f > q * .95:
                x, y = OX + math.cos(a) * R * (1 + .03 * math.sin(a * 5)), OY + 1 + math.sin(a) * R * .52; T.ponto(x, y, quente[5 if i < 2 else 4 if i < 4 else 2]); T.ponto(x - math.cos(a) * 1.2, y - math.sin(a) * .9, quente[2 if i < 4 else 1])
        for a, d, alto, k, vida in P:
            z = q / vida
            if z < 1:
                x, y = OX + math.cos(a) * (12 + 24 * e * d), OY + math.sin(a) * (7 + 12 * e * d) - alto * math.sin(z * math.pi * .8); tom = 5 if z < .35 else 3 if z < .7 else 1
                if tipo == "magia" and k < 4:
                    [T.ponto(x - 1 + u, y - 2 + w, quente[tom]) for w, l in enumerate(magia.RUNAS[k]) for u, s in enumerate(l) if s == "x"]
                elif tipo == "agua":
                    T.ponto(x, y, quente[min(4, tom)]); T.ponto(x, y + 1, quente[max(1, tom - 2)]); T.ponto(x + 1, y + 1, quente[max(1, tom - 2)]) if k % 2 else None
                else:
                    T.caco(x, y, k, quente, tom) if k % 2 else T.ponto(x, y, quente[tom])
        L.append(dobrar(T))
    return L


def runas_no_circulo(L, cx=104, cy=172, rx=81, ry=45):
    """As runas do círculo do cajado, no mesmo tamanho das que o herói acende ao carregar. As miúdas do original não cabem no grão."""
    o = []
    for i, q in enumerate(L):
        q = q.copy()
        for k, a in enumerate((.18, .95, 1.62, 2.31, 2.98, 3.72, 5.52, 5.98)):
            if not k // 2 + 1 <= i <= len(L) - 3 + k % 2:
                continue
            T = Tela(8, 8, 1); r = 1 + (.06 if k % 3 == 1 else -.03 if k % 3 == 2 else 0)
            for u in range(1, 6):
                for w in range(1, 7):
                    T.ponto(u, w, NOITE[0]) if abs(u - 3) + abs(w - 3.5) < 4 else None
            runa(T, k + 1, 3, 4, 5 if (i + k) % 5 == 0 else 4 if (i + k) % 5 < 3 else 3); q.alpha_composite(dobrar(T), (int(cx + math.cos(a) * rx * r) // 2 * 2 - 6, int(cy + math.sin(a) * ry * r) // 2 * 2 - 8))
        o.append(q)
    return o


def todas():
    """Nome do efeito exportado -> quadros."""
    o = {}
    for sufixo, chao, ponta in (("", arcano_chao, arcano_ponta), ("_fogo", brasa_chao, brasa_ponta), ("_agua", mare_chao, mare_ponta)):
        o["junta_chao" + sufixo], o["carga_chao" + sufixo] = chao("junta"), chao("pronto"); o["junta_cristal" + sufixo], o["carga_cristal" + sufixo] = ponta("junta"), ponta("pronto"); o["pronto_chao" + sufixo] = estalo(sufixo[1:] or "magia")
    return o
