"""Retratos grandes do resto do vilarejo, montados por código a partir dos dez originais. Nada aqui é gerado: só peças aprovadas.

Cada original é dividido em partes pela cor e pelo lugar (pele, cabelo, íris, cada peça de roupa). Uma receita troca os tons de cada
parte pelos do sprite da pessoa, corta ou acrescenta cabelo e põe o que ela usa. A expressão entra antes, no desenho original, e por
isso vale para todos: quem muda de cor muda junto a boca e a pálpebra.
"""
import math
import os
import random
import sys
from PIL import Image, ImageDraw, ImageOps

sys.dont_write_bytecode = True
import expressoes as ex  # noqa: E402
import montar as m  # noqa: E402

b, c, TAU = m.base, m.base.c, 2 * math.pi
ORIGEM, LADO, LINHA = f"{m.ORI}/retratos", 240, (12, 9, 14, 255)
C = lambda *k: [c(x)[:3] for x in k]                                    # do mais escuro ao mais claro


def base(nome):
    import retratos as re_
    im = Image.open(f"{ORIGEM}/{nome}.png").convert("RGBA")
    return re_.sem_papel(im) if nome == "rowan" else ImageOps.mirror(im) if nome == "thorne" else im


# ------------------------------------------------------------------ partes de cada original
def matiz(p):
    import colorsys
    h, s, v = colorsys.rgb_to_hsv(p[0] / 255, p[1] / 255, p[2] / 255); return h * 360, s, v


def _cecilia(x, y, p, h, s, v):
    if 72 < h < 180 and s > .2:
        return "avental" if y > 120 else "iris"
    if 200 < h < 260 and y < 130:
        return "olho" if v > .6 else "cabelo"
    if 28 < h < 50 and s > .5 and y < 65:
        return "fita"
    if y > 118 and 30 < h < 62 and not (x < 132 and y < 124) and not (x > 140 and y > 219 and p[2] > 195):
        return "camisa"
    return "pele"


def _dalva(x, y, p, h, s, v):
    if 150 < h < 200 and s > .2:
        return "blusa" if y > 140 else "iris"
    if max(p[:3]) - min(p[:3]) < 42 and v > .4:
        return "olho" if any(a <= x <= q and k <= y <= w for a, k, q, w in ((104, 66, 127, 84), (143, 66, 158, 86), (124, 100, 146, 122), (136, 82, 146, 92))) else "cabelo"
    if y > 138 and (28 < h < 38 and s > .55 or h < 28 and s > .55 and v < .6):
        return "casaco"
    return "pele"


def _thorne(x, y, p, h, s, v):
    if y < 122 and 18 < h < 45 and s > .5:
        return "cabelo"
    if y > 118 and (h > 340 or h < 12) and s > .55:
        return "xadrez"
    if y > 118 and 200 < h < 262 and v < .2:
        return "xadrez"
    if y > 205 and 180 < h < 215:
        return "avental"
    if y > 130 and s < .16 and v > .3:
        return "blusa" if 80 < x < 112 and y > 165 else "metal"
    if y > 140 and (10 < h < 30 and s > .4 and v < .6 or (h < 12 or h > 340) and v < .42):
        return "alca"
    if y < 90 and 180 < h < 215 and s > .3:
        return "iris"
    if y < 100 and s < .2:
        return "cabelo" if y < 55 else "olho"
    return "pele"


def _garrick(x, y, p, h, s, v):
    pelo = y < 122 and not (x > 126 and y > 98)
    if v > .75 and s < .5 or v > .7 and (h > 340 or h < 20) and s < .62:
        return "metal" if y > 160 and s < .2 else "pele"
    if s < .25 and v > .4:
        return "metal" if y > 120 else "olho"
    if pelo and not (x > 142 and y > 88) and not (x < 80 and y > 116):
        return "iris" if 85 < x < 93 and 54 < y < 60 and h < 30 and s > .6 and v > .35 or 110 < x < 120 and 54 < y < 60 and h < 30 and s > .6 and v > .35 else "cabelo"
    if 6 < h < 35 and s > .6:
        return "avental"
    return "camisa" if v < .55 else "pele"


def _lina(x, y, p, h, s, v):
    if 180 < h < 215 and s > .4:
        return "conta" if x < 64 and y < 172 or 116 < x < 125 and 164 < y < 173 else "cachecol"
    if y < 104 and (70 < h < 180) and s > .25:
        return "iris"
    if 36 < h < 45 and s > .7 and y > 165 or 28 < h < 38 and s > .9 and y > 165:
        return "casaco"
    if (h > 350 or h < 28 or 40 < h < 55 and s > .5) and (s > .66 or h > 40) and not (74 < x < 104 and 112 < y < 132):
        return "cabelo"
    if s < .22 and y > 200:
        return "blusa"
    return "olho" if 72 < x < 128 and 76 < y < 104 and (s < .2 or 240 < h < 280) or 60 < x < 80 and 76 < y < 104 and s < .2 else "pele"


def _miguel(x, y, p, h, s, v):
    if y > 158 and 180 < h < 220:
        return "camisa"
    if y > 190 and 30 < h < 45 and s > .5:
        return "blusa"
    olho = 61 <= x <= 79 and 98 <= y <= 125 or 101 <= x <= 131 and 97 <= y <= 127
    if olho and (s < .2 or 50 < h < 70):
        return "olho"
    if olho and s > .5:
        return "iris"
    if (h < 26 or h > 345) and s > .5 and v < .72 and not olho or 18 < h < 30 and .4 < s < .6 and v > .8 and y < 80:
        return "cabelo"
    return "pele"


def _rowan(x, y, p, h, s, v):
    if y > 118 and (h > 340 or h < 5) and s > .6:
        return "camisa"
    if y > 145 and v < .2:
        return "colete"
    olho = 71 <= x <= 81 and 84 <= y <= 103 or 95 <= x <= 120 and 83 <= y <= 104
    if olho and s < .2:
        return "iris" if .2 < v < .4 else "olho"
    return "cabelo" if v < .2 else "pele"


def _ambrose(x, y, p, h, s, v):
    if y < 66 and 170 < h < 210 and s > .4:
        return "iris"
    if v > .88 and s < .16 or 280 < h < 335 and s < .3 and v > .38 and y < 165:
        return "olho" if 53 < y < 62 and (100 < x < 111 or 124 < x < 136) else "cabelo"
    if y > 100 and (h > 312 or h < 5) and s > .45 and v < .5 and 84 < x < 152:
        return "colete"
    if y > 100 and 25 < h < 50 and s > .6:
        return "botao"
    if y > 96 and not (84 < x < 152) or y > 96 and s < .4 and v < .5:
        return "casaco"
    return "pele"


def _edith(x, y, p, h, s, v):
    if (h > 340 or h < 2) and s > .66 and not (70 < x < 112 and 108 < y < 118):
        return "lenco"
    if y > 150 and 20 < h < 45 and s > .35 and v < .4:
        return "casaco"
    if s < .2 and 170 < h < 250 or s < .06 and v > .5:
        return "olho" if 62 <= x <= 76 and 66 < y < 82 or 91 <= x <= 113 and 67 < y < 82 else "cabelo"
    if 170 < h < 220 and s > .3:
        return "iris"
    return "pele"


def _morgana(x, y, p, h, s, v):
    if 45 < h < 75 and s > .5:
        return "enfeite" if y < 60 else "xale"
    if 60 < y < 82 and 190 < h < 225 and s > .4 and (80 < x < 92 or 102 < x < 124):
        return "iris"
    if y > 158 and s < .25 and 90 < x < 116 and y < 182 or 195 < h < 235 and y > 158:
        return "broche"
    if 235 < h < 300 and s > .2:
        roupa = y > 118 and 104 < x < 150 and y < 146 and v < .45 and h > 262 and not (v < .4 and h < 263) or y > 142 and x < 140 and v < .42 and h > 260
        return "vestido" if roupa else "cabelo"
    if 60 < y < 82 and s < .2 and p[0] - p[2] < 26 and (80 < x < 92 or 102 < x < 124):
        return "olho"
    if y < 60 and s > .7:
        return "enfeite"
    return "pele"


# tons quase pretos que são cor, e não traço
ESCUROS = {"thorne": {(6, 4, 28)}, "garrick": {(27, 3, 28), (32, 3, 28), (26, 3, 23), (21, 3, 17), (36, 6, 21), (39, 6, 15)}, "rowan": {(10, 13, 22)}}
PARTES = {n: globals()["_" + n] for n in ("cecilia", "dalva", "thorne", "garrick", "lina", "miguel", "rowan", "ambrose", "edith", "morgana")}


def partes(im, nome):
    """(x, y) -> parte. O traço escuro fica à parte."""
    f, memo, o, px = PARTES[nome], {}, {}, im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if not p[3]:
                continue
            if p in (ex.DENTRO, ex.LINGUA):
                o[x, y] = "boca"; continue
            h = memo.get(p)
            if h is None:
                h = memo[p] = matiz(p)
            o[x, y] = "linha" if (max(p[:3]) < 27 or ex.luz(p) < 17) and p[:3] not in ESCUROS.get(nome, ()) else f(x, y, p, *h)
    return o


# ------------------------------------------------------------------ cor
def rampa(tons, t):
    t = max(0, min(1, t)) * (len(tons) - 1); i = min(len(tons) - 2, int(t)); f = t - i; return tuple(round(a + (q - a) * f) for a, q in zip(tons[i], tons[i + 1]))


def tom(tons, k, passos=5):
    """Como rampa, mas em poucos degraus: o que é desenhado aqui tem os mesmos tons chapados do resto."""
    return rampa(tons, round(max(0, min(1, k)) * (passos - 1)) / (passos - 1))


PELES = {                                                               # por quanto cada canal é multiplicado, na luz e na sombra
    "clara": ((1, 1, 1), (1, 1, 1)), "rosada": ((1, .97, .98), (1, .96, 1)), "morena": ((.90, .77, .66), (.80, .70, .66)), "bronze": ((.95, .85, .76), (.90, .82, .78)),
    "escura": ((.60, .46, .38), (.50, .40, .40)), "negra": ((.50, .37, .31), (.42, .34, .35)),
}


def pintar(im, seg, receita, pele="clara"):
    """Troca os tons de cada parte pela rampa da receita, na mesma ordem de luz. Cada tom chapado continua chapado."""
    px, conta = im.load(), {}
    for q, k in seg.items():
        conta.setdefault(k, {}); p = px[q]; conta[k][p] = conta[k].get(p, 0) + 1
    novo = {}
    for k, tons in receita.items():
        if k not in conta:
            continue
        L = sorted((ex.luz(p), n) for p, n in conta[k].items()); total = sum(n for _, n in L); soma, a, z = 0, L[0][0], L[-1][0]
        for v, n in L:                                                  # os extremos raros não esticam a rampa
            if soma < total * .02:
                a = v
            soma += n
            if soma < total * .985:
                z = v
        for p in conta[k]:
            novo[k, p] = rampa(tons, (ex.luz(p) - a) / max(1, z - a)) + (255,)
    alto, baixo = PELES[pele] if isinstance(pele, str) else pele
    for p in conta.get("pele", {}):
        f = max(0, min(1, (ex.luz(p) - 110) / 110)); novo["pele", p] = tuple(round(v * (lo + (hi - lo) * f)) for v, hi, lo in zip(p[:3], alto, baixo)) + (255,)
    for q, k in seg.items():
        if (k, px[q]) in novo:
            px[q] = novo[k, px[q]]
    return im


# ------------------------------------------------------------------ mexer no desenho
def dentro_de(poligono, tam=(LADO, LADO)):
    q = Image.new("L", tam, 0); ImageDraw.Draw(q).polygon(poligono, fill=1, outline=1); w = q.load(); x0, x1 = max(0, min(p[0] for p in poligono)), min(tam[0] - 1, max(p[0] for p in poligono)); y0, y1 = max(0, min(p[1] for p in poligono)), min(tam[1] - 1, max(p[1] for p in poligono))
    return {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if w[x, y]}


def poe(im, pontos, cor):
    px = im.load()
    for x, y in pontos:
        if 0 <= x < im.width and 0 <= y < im.height:
            px[x, y] = tuple(cor[:3]) + (255,) if cor else (0, 0, 0, 0)


def traco(im, pts, cor=LINHA, larg=1, so_dentro=False):
    """Linha à mão, por pontos, sem suavizar."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5))
        for i in range(n + 1):
            for j in range(larg):
                x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n) + j
                if 0 <= x < im.width and 0 <= y < im.height and (not so_dentro or im.getpixel((x, y))[3]):
                    im.putpixel((x, y), tuple(cor[:3]) + (255,))


def curva(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def mecha(im, p0, p1, p2, larg, tons, sem=1, ponta=.1, raiz=1.0):
    """Mecha de cabelo em curva: três faixas de luz, fios compridos e contorno. Afina até a ponta, um pouco virada."""
    r = random.Random(sem); alvo = {}; N = int(math.dist(p0, p1) + math.dist(p1, p2)) * 2; P = curva(p0, p1, p2, N); L = {}
    fios = [(r.uniform(-.75, .75), r.uniform(0, .35), r.uniform(.6, 1)) for _ in range(max(2, int(larg / 4)))]; brilho = (r.uniform(.12, .22), r.uniform(.34, .46))
    for i, (x, y) in enumerate(P):
        t = i / N; w = larg / 2 * (raiz + (1 - raiz) * min(1, t * 3)) * (1 - (1 - ponta) * max(0, (t - .35) / .65) ** 1.7); a, q = P[max(0, i - 1)], P[min(N, i + 1)]; d = math.dist(a, q) or 1; nx, ny = -(q[1] - a[1]) / d, (q[0] - a[0]) / d
        if nx > 0:
            nx, ny = -nx, -ny
        for j in range(int(-w * 2), int(w * 2) + 1):
            u = j / 2 / max(.6, w); k = 2 if u > .45 else 1 if u < -.70 else 0
            if brilho[0] < t < brilho[1] and -.1 < u < .7 and int(u * 9 + 50) % 3:
                k = 3
            alvo[round(x + nx * j / 2), round(y + ny * j / 2)] = (.60, .34, .78, .98)[k]
        for u, ini, fim in fios:
            if ini < t < fim:
                L[round(x + nx * u * w), round(y + ny * u * w)] = .14
    alvo.update({q: k for q, k in L.items() if q in alvo})
    for x, y in alvo:
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + i, y + j) not in alvo:
                poe(im, [(x + i, y + j)], LINHA)
    for q, k in alvo.items():
        poe(im, [q], rampa(tons, k))


def por_baixo(im, seg, desenho, parte=("cabelo", "pele", "olho", "iris", "linha"), ate=130):
    """Desenha atrás da cabeça e na frente da roupa."""
    alto = im.copy(); desenho(im); [im.putpixel(q, alto.getpixel(q)) for q, k in seg.items() if k in parte and q[1] < ate and alto.getpixel(q)[3]]


def trancar(im, pts, larg, tons, laco=None, sem=2):
    """Trança: gomos que se cruzam ao longo do caminho, e a ponta solta depois do laço."""
    P = [q for a, z, d in zip(pts[::2], pts[2::2], pts[1::2]) for q in curva(a, d, z, 40)]; compr = sum(math.dist(p, q) for p, q in zip(P, P[1:])); passo = larg * .46; k, anda, alvo = 0, 0, 0; G = []
    for p, q in zip(P, P[1:]):
        anda += math.dist(p, q)
        if anda >= alvo:
            G.append((q, math.atan2(q[1] - p[1], q[0] - p[0]))); alvo += passo
    fim = len(G) - 2
    if fim > 2:
        (x, y), a = G[fim]; mecha(im, (x, y), (x + math.cos(a) * larg * .8, y + math.sin(a) * larg * .8), (x + math.cos(a - .2) * larg * 1.7, y + math.sin(a - .2) * larg * 1.7), larg * .8, tons, sem + 9, ponta=.05, raiz=.7)
    for i, ((x, y), a) in enumerate(G[:fim]):
        s = 1 if i % 2 else -1; w = larg * (.92 + .16 * math.sin(i * 1.7)) * (1 - .25 * i / max(1, fim)); d = a + s * .72; cx, cy = x + math.cos(a + math.pi / 2) * s * w * .20, y + math.sin(a + math.pi / 2) * s * w * .20; t = Image.new("RGBA", im.size, (0, 0, 0, 0))
        for yy in range(int(cy - w), int(cy + w) + 1):
            for xx in range(int(cx - w), int(cx + w) + 1):
                u, v = (xx - cx) * math.cos(d) + (yy - cy) * math.sin(d), -(xx - cx) * math.sin(d) + (yy - cy) * math.cos(d); e = (u / (w * .66)) ** 2 + (v / (w * .40)) ** 2
                if e < 1 and 0 <= xx < im.width and 0 <= yy < im.height:
                    t.putpixel((xx, yy), tom(tons, .72 - e * .45 - (.16 if s > 0 else 0) - (.30 if abs(v + .8) < .6 and e < .7 and i % 3 else 0)) + (255,))
        im.alpha_composite(b.contornar(t, LINHA))
    if laco and fim > 2:
        (x, y), a = G[fim]; t = Image.new("RGBA", im.size, (0, 0, 0, 0))
        for yy in range(int(y - 5), int(y + 6)):
            for xx in range(int(x - 5), int(x + 6)):
                u, v = (xx - x) * math.cos(a) + (yy - y) * math.sin(a), -(xx - x) * math.sin(a) + (yy - y) * math.cos(a)
                if abs(u) < 2.4 and abs(v) < larg * .36:
                    poe(t, [(xx, yy)], rampa(laco, .8 if v < 0 else .35))
        im.alpha_composite(b.contornar(t, LINHA))


def cachos(im, onde, tons, raio=6.5, sem=3, contorno=True):
    """Cabelo crespo: bolinhas de vários tamanhos, com luz no alto de cada uma. onde: (x, y) -> dentro da cabeleira."""
    r = random.Random(sem); xs = [q[0] for q in onde]; ys = [q[1] for q in onde]; t = Image.new("RGBA", im.size, (0, 0, 0, 0)); P = []
    for y in range(min(ys), max(ys) + 1, max(3, int(raio * .82))):
        for x in range(min(xs) + int(raio * .5) * (y // max(3, int(raio * .82)) % 2), max(xs) + 1, max(4, int(raio * 1.15))):
            q = (x + r.uniform(-2, 2), y + r.uniform(-2, 2))
            if (round(q[0]), round(q[1])) in onde:
                P.append((*q, raio * r.uniform(.78, 1.22)))
    r.shuffle(P); P.sort(key=lambda q: q[1] + r.uniform(-5, 5)); cx, cy, L, A = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (max(xs) - min(xs)) / 2 + 1, (max(ys) - min(ys)) / 2 + 1; px = t.load()
    for x, y, q in P:
        luz = .56 - .22 * (x - cx) / L - .26 * (y - cy) / A; giro = r.uniform(0, TAU)
        for Y in range(int(y - q) - 1, int(y + q) + 2):
            for X in range(int(x - q) - 1, int(x + q) + 2):
                d = math.hypot(X - x, Y - y) / q
                if d <= 1 and 0 <= X < im.width and 0 <= Y < im.height:
                    a = math.atan2(Y - y, X - x); k = 0 if d > .86 else luz + .26 * -((X - x) + (Y - y) * 1.4) / q / 2 + (.12 if abs((d * 2.2 + (a + giro) / TAU) % 1 - .5) < .16 else -.04); px[X, Y] = tom(tons, k, 6) + (255,)
    im.alpha_composite(b.contornar(t, LINHA) if contorno else t)


def bigode(im, cx, cy, larg, alto, tons, torto=0.0):
    """Bigode cheio em duas metades desiguais: a de longe é mais curta."""
    t = Image.new("RGBA", im.size, (0, 0, 0, 0)); n = b.ruido(77, 2.2)
    for lado, w in ((-1, larg * .42), (1, larg * .58)):
        for i in range(int(w) + 1):
            u = i / w; h = alto * (1 - u ** 1.8) * (.8 + .3 * math.sin(u * 2.4)) + .8; y0 = cy + u * u * alto * .55 + torto * lado * i
            for j in range(int(-h * .45), int(h * .75) + 1):
                poe(t, [(round(cx + lado * i), round(y0 + j))], tom(tons, .62 - .5 * (j / max(1, h)) + (n(i * 1.6 + lado * 20, j * .5) - .5) * .7))
    im.alpha_composite(b.contornar(t, LINHA))


def fechar_contorno(im):
    """Onde um corte deixou cor encostada no vazio, o traço volta."""
    px = im.load(); falta = [(x, y) for y in range(im.height) for x in range(im.width) if px[x, y][3] and max(px[x, y][:3]) > 40 and any(not (0 <= x + i < im.width and 0 <= y + j < im.height) or not px[x + i, y + j][3] for i, j in ((1, 0), (-1, 0), (0, -1)) if 0 <= x + i < im.width and y + j >= 0)]
    poe(im, falta, LINHA); return im


def so_o_maior(im):
    """Tira pontos soltos que um corte deixou para trás."""
    px = im.load(); resto = {(x, y) for y in range(im.height) for x in range(im.width) if px[x, y][3]}; maior = set()
    while resto:
        q = resto.pop(); g, f = {q}, [q]
        while f:
            x, y = f.pop()
            for v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if v in resto:
                    resto.discard(v); g.add(v); f.append(v)
        if len(g) > len(maior):
            maior, g = g, maior
        poe(im, g, None)
    return im


class Retrato:
    """Um original com a expressão já posta, as partes marcadas e as cores da receita."""

    def __init__(self, nome, humor, receita, pele="clara", padrao=None):
        self.im = base(nome); humor = humor or padrao
        if humor:
            self.im = ex.expressao(self.im, nome, humor)
        self.seg = partes(self.im, nome); self.receita, self.pele = receita, pele; pintar(self.im, self.seg, receita, pele)

    def tom(self, parte, t):
        return rampa(self.receita[parte], t)

    def da(self, *quais, em=None):
        return {q for q, k in self.seg.items() if k in quais and (em is None or q in em)}

    def tirar(self, parte, area, cor=None):
        """Apaga uma parte dentro de uma área, e o traço que só servia a ela. cor: o que fica no lugar."""
        fora = self.da(parte, em=area); vizinha = lambda x, y: any(self.seg.get((x + i, y + j)) not in (None, "linha", parte) and (x + i, y + j) not in fora for i in (-1, 0, 1) for j in (-1, 0, 1))
        fora |= {q for q in self.da("linha", em=area) if any((q[0] + i, q[1] + j) in fora for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)) and not vizinha(*q)}
        poe(self.im, fora, cor)
        for q in fora:
            if cor:
                self.seg[q] = "novo"
            else:
                self.seg.pop(q, None)
        return fora


# ------------------------------------------------------------------ cores do vilarejo, dos sprites
NOITE = C("#120e16", "#221c24", "#352d36", "#4c424a")
PRETO, CASTANHO, CHOCOLATE = C("#17121c", "#2c2630", "#463c46", "#6e626c"), C("#3a2024", "#6b402f", "#99623f", "#c98c58"), C("#2c181c", "#50302a", "#7a4c36", "#a87450")
LOIRO, CARMIM, NEVE, GRISALHO = C("#6a4e34", "#a5803f", "#d8b568", "#f4e2a4"), C("#3c121c", "#74222c", "#a83c36", "#d8705a"), C("#6e6676", "#a69ea8", "#d8d2d2", "#f8f5ee"), C("#3c3844", "#6c6670", "#9a949a", "#c4beba")
CREME, LINHO = C("#8c7c70", "#c4b096", "#eadcb8", "#f8f0d2"), C("#8a7f7a", "#b9ab9a", "#ddd0b6", "#f2e8cc")


def limpar_linhas(r, fora, perto=3, fica=lambda x, y: False):
    """O traço que só contornava o que saiu também sai."""
    sobra = {q for q, k in r.seg.items() if k == "linha" and not fica(*q) and any((q[0] + i, q[1] + j) in fora for i in range(-perto, perto + 1) for j in range(-perto, perto + 1))}; poe(r.im, sobra, None); [r.seg.pop(q, None) for q in sobra]; return fora | sobra


def tapar(im, fora, acima=0):
    """Furo que sobrou no meio do corpo leva a cor do vizinho."""
    for _ in range(12):
        falta = [(x, y) for x, y in fora if y > acima and not im.getpixel((x, y))[3]]; novo = {}
        for x, y in falta:
            v = [im.getpixel((x + i, y + j)) for i, j in ((-1, 0), (1, 0), (0, 1), (0, -1)) if 0 <= x + i < LADO and 0 <= y + j < LADO]; v = [k for k in v if k[3]]
            if len(v) >= 3 or len(v) == 2 and y > acima + 8:
                novo[x, y] = max(v, key=ex.luz)
        if not novo:
            break
        for q, k in novo.items():
            poe(im, [q], k)


def tronco_da_dalva(r, casaco="casaco", blusa="blusa"):
    """O corpo da Dalva sem cabelo em cima: pescoço, ombros e gola refeitos. Quem usa põe o cabelo depois."""
    area = lambda *p: dentro_de(list(p)); J, sombra, B = r.tom(casaco, .72), r.tom(casaco, .12), r.tom(blusa, .62); pele = r.im.getpixel((128, 146))
    baixo = area((0, 104), (103, 104), (103, 240), (0, 240)) | area((148, 60), (240, 60), (240, 240), (136, 240), (136, 122)) | area((60, 140), (118, 140), (118, 200), (60, 200))
    # ficam o maxilar, o pescoço e a borda da blusa
    fica = lambda x, y: x < 160 and y < 104 + (x - 96) * .62 and x > 95 or x > 138 and y < 150 - (x - 128) * .95 or 101 <= x <= 104 and y < 150 or 133 <= x <= 139 and y < 152 or 112 < x < 150 and y > 150 or y > 194
    fora = limpar_linhas(r, r.tirar("cabelo", baixo), 5, fica); poe(r.im, area((139, 119), (152, 111), (152, 130), (139, 133)), None)
    ombro_e, ombro_d = area((58, 149), (84, 142), (101, 135), (103, 150), (106, 164), (111, 194), (66, 194)), area((154, 151), (166, 144), (186, 142), (186, 194), (165, 194), (158, 166))
    poe(r.im, fora & ombro_e, J); poe(r.im, fora & ombro_d, J); poe(r.im, {q for q in fora & ombro_e if q[0] > 97 + (q[1] - 140) * .16}, sombra); poe(r.im, fora & area((103, 164), (113, 172), (113, 194), (110, 194)), B); poe(r.im, fora & area((151, 159), (157, 161), (165, 194), (150, 194)), B)
    poe(r.im, fora & (area((103, 138), (116, 138), (116, 166), (105, 163)) - ombro_e), pele); poe(r.im, fora & (area((137, 139), (146, 143), (154, 151), (157, 161), (137, 161)) - ombro_d), pele)
    traco(r.im, [(58, 149), (84, 142), (101, 135)]); traco(r.im, [(101, 134), (104, 152), (107, 165), (111, 192)]); traco(r.im, [(137, 139), (146, 143), (154, 151), (158, 166), (165, 192)]); traco(r.im, [(154, 151), (166, 144), (184, 142)]); tapar(r.im, fora - area((137, 110), (175, 110), (167, 143), (154, 150), (146, 142), (137, 138)) - area((40, 100), (100, 100), (100, 134), (84, 141), (40, 150)), 136); return r


def cabelo_da_dalva(r, antes, *lobos):
    """Devolve parte do cabelo original, cortado na altura pedida, com a ponta arredondada e o contorno de volta."""
    t = Image.new("RGBA", r.im.size, (0, 0, 0, 0)); dentro = set().union(*(dentro_de(list(p)) for p in lobos)); seg = partes(base("dalva"), "dalva")
    for q in dentro:
        if seg.get(q) == "cabelo" or seg.get(q) == "linha" and any(seg.get((q[0] + i, q[1] + j)) == "cabelo" for i in (-1, 0, 1) for j in (-1, 0, 1)):
            t.putpixel(q, antes.getpixel(q))
    t = so_o_maior(t) if len(lobos) == 1 else t; o = t.copy()
    for x, y in dentro:
        if t.getpixel((x, y))[3] and any((x + i, y + j) not in dentro for i, j in ((0, 1), (1, 1), (-1, 1))):
            o.putpixel((x, y), LINHA)
    r.im.alpha_composite(o)


# ------------------------------------------------------------------ as pessoas
def marina(humor):
    r = Retrato("dalva", humor, {"cabelo": CHOCOLATE, "casaco": C("#2c5a5c", "#3f7a78", "#6aa79c", "#7fbcae"), "blusa": C("#8f8278", "#bdaf9c", "#e4d8bc", "#ece2c6"), "iris": C("#3a201a", "#6a4028", "#8f5c38")}, "bronze"); antes = r.im.copy(); tronco_da_dalva(r)
    cabelo_da_dalva(r, antes, [(36, 60), (104, 60), (104, 112), (108, 150), (116, 192), (60, 192), (36, 150)], [(144, 60), (186, 60), (182, 100), (172, 112), (160, 117), (150, 114), (146, 106)]); return r.im


def estranha(humor):
    """A Fellen disfarçada de gente: o mesmo rosto da máscara, só que com pele. Cabelo preto encharcado, vestido antigo que pinga e olhos que não piscam."""
    H = C("#0b0d16", "#161c2a", "#27324a", "#5a7898"); r = Retrato("morgana", humor, {"cabelo": H, "enfeite": H[:3], "xale": C("#18222c", "#263544", "#374a5c", "#4c6476"), "vestido": C("#1a242e", "#263440", "#34444f"), "broche": C("#121a22", "#263440", "#4c6476"), "iris": C("#0c4a56", "#2ea0ac", "#c4fff4")}, "clara", "calma"); im = r.im; sem_sardas(r); r.tirar("enfeite", dentro_de([(120, 30), (160, 30), (160, 60), (120, 60)]), H[1]); broche(r)
    M = C("#7a8aa0", "#a9b4c0", "#d2d4d4", "#ece8e2", "#faf6f0")            # pele de quem ficou tempo demais na água
    for q in list(r.da("pele")) + [q for q in dentro_de([(72, 40), (124, 40), (124, 122), (72, 122)]) if r.seg.get(q) not in ("cabelo", "linha", "iris", "olho")]:
        k = im.getpixel(q)
        if k[3] and sum(k[:3]) > 330:
            v = (k[0] * .2 + k[1] * .6 + k[2] * .2) / 255; poe(im, [q], M[4 if v > .84 else 3 if v > .72 else 2 if v > .58 else 1 if v > .44 else 0])
    antes = im.copy()
    for cx, cy, rx, ry in ((85, 75, 9, 5.4), (113, 76, 11, 5.8)):       # olheira roxa, só embaixo
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            for y in range(int(cy), int(cy + ry + 6)):
                k = im.getpixel((x, y)); d = ((x - cx) / rx) ** 2 + ((y - cy - 2) / ry) ** 2
                if d < 1.2 and k[3] and sum(k[:3]) > 480 and r.seg.get((x, y)) not in ("iris", "olho", "cabelo"): poe(im, [(x, y)], M[1] if d < .7 or (x + y) % 2 else M[2])
    for x, y in dentro_de([(80, 96), (108, 96), (108, 112), (80, 112)]):   # boca azulada de frio
        k = antes.getpixel((x, y))
        if k[3] and k[0] > k[2] + 6 and sum(k[:3]) < 560: poe(im, [(x, y)], c("#5a4a66") if sum(k[:3]) < 400 else c("#8a7a94"))
    # água: escorre do cabelo, da testa e do queixo, e nunca acaba
    A, B_ = c("#e4fbf8"), c("#8accd0"); g = random.Random(91)
    for x, y, h in ((97, 48, 17), (112, 92, 20), (84, 86, 12), (120, 56, 9), (101, 116, 9)):
        for q in range(h): poe(im, [(x + (q // 6) % 2, y + q)], B_)
        poe(im, [(x, y + h), (x + 1, y + h), (x, y + h + 1), (x + 1, y + h + 1)], B_); poe(im, [(x, y + h)], A)
    px = im.load()
    for _ in range(26):
        x = g.randrange(56, 214); col = [y for y in range(60, 236) if px[x, y][3] and r.seg.get((x, y)) in ("cabelo", "xale", "vestido")]
        if len(col) > 14:
            y = g.choice(col[:-8]); L = g.randrange(4, 11)
            for q in range(L):
                if y + q < LADO and px[x, y + q][3]: px[x, y + q] = B_ if q < L - 2 else A
    # mechas coladas no rosto e no colo
    for p0, p1, p2, larg in (((92, 34), (76, 62), (82, 100), 5), ((126, 60), (134, 100), (122, 140), 7), ((66, 96), (60, 140), (72, 182), 8), ((60, 92), (44, 150), (56, 210), 9), ((136, 96), (128, 140), (138, 190), 10), ((168, 110), (182, 160), (176, 226), 11), ((150, 120), (152, 170), (160, 222), 9)): mecha(im, p0, p1, p2, larg, H, int(larg) + 60, ponta=.1)
    baixo = Image.new("RGBA", im.size, (0, 0, 0, 0)); baixo.paste(im.crop((0, 0, LADO, LADO - 34)), (0, 34)); return baixo      # na mesma altura do retrato da Fellen


def asa_de_fundo(im, lado):
    """Pedaço de asa por trás do ombro: osso grosso com garra, e a pele vermelha com rostos presos."""
    t = Image.new("RGBA", im.size, (0, 0, 0, 0)); X = lambda x: 124 + lado * x; n = b.ruido(77 + lado, 13); n2 = b.ruido(79 + lado, 4); P = C("#1c0409", "#4e0a12", "#8e1418", "#c42a22", "#ea5430")
    for pontos, rostos in (([(16, 150), (62, 44), (117, 74), (112, 104), (104, 138), (90, 122), (78, 164), (56, 146), (24, 190)], ((78, 98, 17),)), ([(16, 190), (80, 150), (118, 176), (114, 200), (108, 236), (92, 216), (76, 239), (20, 239)], ((84, 190, 15),))):
        area = dentro_de([(X(x), y) for x, y in pontos])
        for x, y in area:
            k = 2.5 - math.hypot(x - X(pontos[1][0]), y - pontos[1][1]) / 92 + (n(x, y) - .5) * 2.0
            for cx, cy, r in rostos:
                u, v = (x - X(cx)) / r, (y - cy) / (r * 1.3)
                if u * u + v * v < 1: k += -1.7 if ((abs(u) - .40) / .24) ** 2 + ((v + .12) / .19) ** 2 < 1 or (u / .26) ** 2 + ((v - .56) / .20) ** 2 < 1 else .75 if v < -.3 or abs(u) > .3 else .35
            poe(t, [(x, y)], P[max(0, min(4, int(k)))])
        t = b.contornar(t, LINHA); O = C("#0f0b14", "#2a2233", "#463c50", "#6e6078")
        for a, m_, z, larg in ((pontos[0], ((pontos[0][0] + pontos[1][0]) / 2 - 8, (pontos[0][1] + pontos[1][1]) / 2 - 6), pontos[1], 15), (pontos[1], (pontos[1][0] + 30, pontos[1][1] - 2), pontos[2], 13), (pontos[1], (pontos[1][0] + 8, pontos[1][1] + 34), pontos[4], 7), (pontos[1], (pontos[1][0] - 2, pontos[1][1] + 50), pontos[6], 7), (pontos[1], (pontos[1][0] - 6, pontos[1][1] - 12), (pontos[1][0] + 2, pontos[1][1] - 25), 9)):
            mecha(t, *((X(q[0]), q[1]) for q in (a, m_, z)), larg, O, 81, ponta=.25 if larg < 10 else .7, raiz=.9)
    return t


def fellen(humor):
    """O rosto dela, a partir da referência do diretor: máscara de porcelana, cabelo prateado, chifres negros, couraça com pedras e as asas atrás."""
    H = C("#5a5c76", "#a2a4b2", "#dcd9d0", "#fbf6e2"); r = Retrato("morgana", humor, {"cabelo": H, "enfeite": C("#17131e", "#2a2333", "#443a4e"), "xale": C("#12151b", "#20262f", "#323a45", "#4a5460"), "vestido": C("#171b22", "#2b323c", "#434d59"), "broche": C("#5a0c16", "#c8281e", "#ff7a58"), "iris": C("#8e1410", "#f04a20", "#ffd070")}, "clara", "calma"); im = r.im; r.tirar("enfeite", dentro_de([(120, 30), (160, 30), (160, 60), (120, 60)]), H[1]); sem_sardas(r)
    # pele: porcelana fria, sem corado nenhum
    M = C("#59648a", "#8a96b4", "#b9c4d6", "#dbe3ec", "#f3f6fa")
    for q in list(r.da("pele")) + [q for q in dentro_de([(72, 40), (124, 40), (124, 122), (72, 122)]) if r.seg.get(q) not in ("cabelo", "linha", "iris", "olho")]:
        k = im.getpixel(q)
        if k[3] and sum(k[:3]) > 330:
            v = (k[0] * .2 + k[1] * .6 + k[2] * .2) / 255; poe(im, [q], M[4 if v > .84 else 3 if v > .72 else 2 if v > .58 else 1 if v > .44 else 0])
    base_ = im.copy()
    for cx, cy, rx, ry in ((85, 73, 10, 6.4), (113, 74, 12, 6.6)):       # sombra funda em volta dos olhos
        for x in range(int(cx - rx - 3), int(cx + rx + 4)):
            for y in range(int(cy - ry - 4), int(cy + ry + 6)):
                k = im.getpixel((x, y)); d = ((x - cx) / rx) ** 2 + ((y - cy - 1) / ry) ** 2
                if d < 1.25 and k[3] and sum(k[:3]) > 480 and r.seg.get((x, y)) not in ("iris", "olho", "cabelo"): poe(im, [(x, y)], M[0] if d < .85 or (x + y) % 2 else M[1])
    for x, y in dentro_de([(80, 96), (108, 96), (108, 112), (80, 112)]):   # boca escura
        k = base_.getpixel((x, y)); o = r.im.getpixel((x, y))
        if k[3] and k[0] > k[2] + 6 and sum(k[:3]) < 560: poe(im, [(x, y)], c("#241a2c") if sum(k[:3]) < 400 else c("#4a3a54"))
    pt_ = [(84, 88), (85, 88)]; poe(im, pt_, c("#4c5674"))              # a sarda, embaixo do olho esquerdo dela
    # pedras vermelhas na gola e placas claras no peito
    G = C("#5a0c16", "#b81c1c", "#f04a34", "#ffb090")
    for cx, cy, ra in ((113, 134, 6), (62, 176, 5), (150, 172, 5)):
        for x, y in {(x, y) for x in range(cx - ra - 2, cx + ra + 3) for y in range(cy - ra - 2, cy + ra + 3)}:
            d = math.hypot(x - cx, y - cy)
            if d <= ra + 1.2: poe(im, [(x, y)], LINHA if d > ra else G[3 if x + y < cx + cy - ra * .9 else 2 if x + y < cx + cy + 1 else 1 if d < ra - 1 else 0])
    # chifres grossos, em curva para dentro, e os esporões do ombro
    K = C("#0d0a12", "#241e2c", "#40364a", "#6e6078"); baixo = Image.new("RGBA", im.size, (0, 0, 0, 0)); baixo.paste(im.crop((0, 0, LADO, LADO - 40)), (0, 40)); im = baixo      # o corpo desce, para os chifres caberem
    for p0, p1, p2, larg in (((82, 62), (40, 58), (54, 10), 20), ((138, 56), (186, 50), (166, 4), 20), ((70, 204), (38, 190), (46, 156), 13), ((56, 222), (24, 214), (24, 182), 10), ((180, 196), (212, 178), (204, 146), 13), ((194, 216), (230, 204), (226, 172), 10)):
        mecha(im, p0, p1, p2, larg, K, int(larg) + 3, ponta=.08, raiz=.42)
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); o.alpha_composite(asa_de_fundo(im, -1)); o.alpha_composite(asa_de_fundo(im, 1)); o.alpha_composite(im); return o


def rosa(humor):
    r = Retrato("dalva", humor, {"cabelo": C("#24141a", "#46292a", "#6b4234", "#94664c"), "casaco": C("#8a4440", "#b0604f", "#dd8466", "#e89474"), "blusa": C("#8f8278", "#bdaf9c", "#e8dcc0", "#f2e8cc"), "iris": C("#3a201a", "#6a4028", "#8f5c38")}, "rosada"); antes = r.im.copy(); tronco_da_dalva(r); cabelo_da_dalva(r, antes, [(56, 60), (104, 60), (104, 112), (99, 122), (88, 129), (72, 128), (60, 120), (54, 108)], [(144, 60), (186, 60), (182, 106), (174, 116), (160, 121), (150, 118), (146, 108)]); return ImageOps.mirror(r.im)


def ysla(humor):
    r = tronco_da_dalva(Retrato("dalva", humor, {"cabelo": NOITE, "casaco": C("#8c7c70", "#b8a48e", "#e0d2b4", "#ece0c4"), "blusa": C("#5c4c80", "#6f5f96", "#8a7ab4", "#9c8cc4"), "iris": C("#2c1814", "#5a3622", "#7e5030")}, "escura")); im = r.im; pele = im.getpixel((140, 48))
    sobrancelha = dentro_de([(109, 53), (135, 53), (135, 62), (109, 63)]) | dentro_de([(143, 54), (160, 54), (161, 64), (143, 63)]); fora = r.tirar("cabelo", dentro_de([(0, 0), (239, 0), (239, 130), (0, 130)]) - sobrancelha); poe(im, fora & dentro_de([(98, 68), (104, 44), (122, 30), (150, 28), (160, 40), (162, 60), (108, 66)]), pele); traco(im, [(162, 36), (163, 62), (161, 84)]); poe(im, dentro_de([(98, 62), (104, 40), (122, 28), (150, 28), (150, 50), (136, 51), (112, 51), (106, 62)]), pele); poe(im, limpar_linhas(r, fora, 2, lambda x, y: y > 62 or x > 158) - fora, pele)
    copa = {(x, y) for x in range(58, 184) for y in range(0, 100) if ((x - 122) / 57) ** 2 + ((y - 32) / 33) ** 2 < 1 and y < 37 + (x - 60) * .0 or ((x - 78) / 17) ** 2 + ((y - 56) / 30) ** 2 < 1 or ((x - 170) / 11) ** 2 + ((y - 50) / 22) ** 2 < 1}
    cachos(im, copa, NOITE, 7.5, 5); faixa = curva((66, 50), (118, 16), (175, 44), 120); O = C("#8a5228", "#c47e38", "#f0b45c", "#ffd890"); t = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for i, (x, y) in enumerate(faixa):
        [poe(t, [(round(x), round(y + j))], tom(O, .86 - j * .11 - (.25 if i % 17 == 0 else 0) - abs(i - 50) * .003)) for j in range(8)]
    im.alpha_composite(b.contornar(t, LINHA)); return ImageOps.mirror(im)


def maelis(humor):
    H = C("#6a6478", "#a8a0ac", "#d2cacc", "#eee8e4"); r = Retrato("dalva", humor, {"cabelo": H, "casaco": C("#5a2438", "#7c3448", "#a45062", "#b86274"), "blusa": C("#8f8278", "#bdaf9c", "#e4d8bc", "#ece2c6"), "iris": C("#2c4a66", "#4a7a9c", "#74a6c0")}, "rosada", "calma"); antes = r.im.copy(); tronco_da_dalva(r); im = r.im; rugas(im)
    cabelo_da_dalva(r, antes, [(50, 60), (102, 60), (102, 118), (96, 134), (84, 141), (66, 138), (54, 128), (44, 120)], [(146, 60), (186, 60), (188, 112), (180, 126), (166, 132), (156, 128), (148, 112)])
    X = C("#2c4454", "#41606e", "#5f8490", "#7a9ea6"); n = b.ruido(5, 7)                     # xale azul, cruzado e preso
    for lado, P in ((0, [(20, 176), (56, 148), (99, 132), (103, 150), (112, 178), (120, 196), (108, 210), (70, 204), (24, 206)]), (1, [(228, 178), (196, 146), (166, 142), (150, 150), (140, 176), (120, 196), (134, 210), (180, 200), (222, 206)])):
        t = Image.new("RGBA", im.size, (0, 0, 0, 0)); D = dentro_de(P)
        for x, y in D:
            f = math.sin((x * .42 + y * (.62 if lado else -.62)) * .17 + (n(x, y) - .5) * .8); poe(t, [(x, y)], rampa(X, .10 if -.99 < f < -.93 else .34 if f < -.45 or y > 197 else .66 if f < .82 else .88))
        im.alpha_composite(b.contornar(t, LINHA))
    t = Image.new("RGBA", im.size, (0, 0, 0, 0)); [poe(t, [(x, y)], tom(C("#6c5a3a", "#b08c4c", "#f0d890"), .75 - ((x - 120) + (y - 197)) * .06)) for x in range(112, 129) for y in range(189, 206) if (x - 120) ** 2 + (y - 197) ** 2 < 46]; im.alpha_composite(b.contornar(t, LINHA)); return ImageOps.mirror(im)


def rugas(im, tom=.84):
    """As mesmas marcas da Dalva avó, no tom da pele de quem recebe."""
    px = im.load()
    for pts in (((86, 92), (83, 95), (81, 99)), ((86, 97), (84, 101)), ((101, 83), (98, 86)), ((95, 100), (100, 103), (106, 103)), ((122, 97), (118, 102), (117, 107)), ((150, 97), (152, 102), (151, 107)), ((112, 44), (122, 41), (134, 42)), ((114, 49), (124, 47), (136, 48)), ((106, 130), (112, 133), (120, 132))):
        for p, q in zip(pts, pts[1:]):
            n = max(abs(q[0] - p[0]), abs(q[1] - p[1]))
            for i in range(n + 1):
                x, y = round(p[0] + (q[0] - p[0]) * i / n), round(p[1] + (q[1] - p[1]) * i / n)
                if ex.luz(px[x, y]) > 110:
                    px[x, y] = tuple(int(v * f) for v, f in zip(px[x, y][:3], (tom, tom * .84, tom * .84))) + (255,)


def cecilia_sem_coque(r, curto=True):
    """Tira o coque e a fita, e fecha o alto da cabeça."""
    topo = curva((100, 27), (146, 20), (157, 66), 60); im = r.im; acima = dentro_de([(98, 0), (200, 0), (200, 80), (158, 80)] + [(round(x), round(y)) for x, y in topo[::-1]]); poe(im, acima, None); [r.seg.pop(q, None) for q in acima]
    fita = r.da("fita"); poe(im, fita, r.tom("cabelo", .5)); base_ = dentro_de([(118, 22), (158, 30), (158, 60), (140, 42), (120, 34)]) - acima; H = r.receita["cabelo"]; n = b.ruido(9, 4)
    for x, y in base_:
        if im.getpixel((x, y))[3]:
            poe(im, [(x, y)], rampa(H, .5 + (n(x, y * .5) - .5) * .3))
    for k in range(6):
        traco(im, curva((108 + k * 7, 28 + k * .8), (130 + k * 5, 34 + k * 3), (142 + k * 2.4, 60 + k * 2)), rampa(H, .18), so_dentro=True)
    traco(im, topo); return r


def faixa_de_cabelo(im, pts, larg, tons):
    t = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for x, y in curva(*pts, 160):
        [poe(t, [(round(x), round(y + j))], tom(tons, .9 - j / larg * .8)) for j in range(larg)]
    t = b.contornar(t, LINHA); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if t.getpixel((x, y))[3] and px[x, y][3]:
                px[x, y] = t.getpixel((x, y))


def livia(humor):
    H = CHOCOLATE; r = cecilia_sem_coque(Retrato("cecilia", humor, {"cabelo": H, "fita": H, "camisa": C("#5a6038", "#7a8048", "#a0a46c", "#b4b87e"), "avental": C("#9a8c7e", "#b8a996", "#d8cbb0", "#e8dcc0"), "iris": C("#3a201a", "#6a4028", "#8f5c38")})); im = r.im
    r.tirar("cabelo", dentro_de([(66, 108), (84, 108), (82, 130), (66, 130)])); r.tirar("cabelo", dentro_de([(126, 112), (142, 112), (142, 130), (126, 130)]))
    por_baixo(im, r.seg, lambda t: (mecha(t, (134, 58), (176, 82), (152, 134), 27, H, 4, ponta=.16, raiz=.3), mecha(t, (134, 70), (160, 98), (142, 132), 18, H, 6, ponta=.14, raiz=.4), mecha(t, (134, 62), (172, 88), (160, 128), 13, H, 11, ponta=.1, raiz=.4)))
    faixa_de_cabelo(im, ((68, 60), (98, 22), (154, 47)), 7, C("#94482c", "#d4703c", "#f49a58")); return im


def eleanor(humor):
    H = LOIRO; r = cecilia_sem_coque(Retrato("cecilia", humor, {"cabelo": H, "fita": H, "camisa": CREME, "avental": C("#2f3a62", "#43528a", "#5a6eac", "#6c82bc"), "iris": C("#24486c", "#3f7aa8", "#78b4d4")}, "clara", "calma")); im = r.im; claro = im.getpixel((104, 100))
    [poe(im, [q], claro) for q in dentro_de([(86, 92), (97, 92), (97, 106), (86, 106)]) | dentro_de([(113, 92), (130, 90), (130, 104), (113, 104)]) if r.seg.get(q) == "pele" and im.getpixel(q) != claro and im.getpixel(q)[1] > 130 and q[0] > 87]
    por_baixo(im, r.seg, lambda t: (mecha(t, (132, 58), (184, 96), (162, 170), 27, H, 4, ponta=.1, raiz=.3), mecha(t, (134, 72), (166, 112), (146, 172), 23, H, 6, ponta=.08, raiz=.4), mecha(t, (134, 64), (176, 106), (156, 182), 16, H, 11, ponta=.05, raiz=.4)))
    return im


def nyra(humor):
    H = NOITE; r = cecilia_sem_coque(Retrato("cecilia", humor, {"cabelo": H, "fita": H, "camisa": C("#8a4c24", "#b46a30", "#e29a4c", "#f0ae60"), "avental": C("#5a3420", "#7a4828", "#a86434", "#c07a40"), "iris": C("#2c1814", "#5a3622", "#7e5030")}, "negra")); im = r.im
    r.tirar("cabelo", dentro_de([(66, 88), (84, 92), (82, 130), (66, 130)])); r.tirar("cabelo", dentro_de([(126, 98), (142, 98), (142, 130), (126, 130)]))
    onde = lambda cx, cy, rx, ry: {(x, y) for x in range(int(cx - rx), int(cx + rx) + 1) for y in range(max(2, int(cy - ry)), int(cy + ry) + 1) if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1}
    cachos(im, onde(158, 30, 21, 20), H, 7, 4); cachos(im, onde(72, 33, 18, 17), H, 6.5, 8)
    for x, y, a in ((144, 40, .8), (86, 42, -.7)):                    # elástico
        t = Image.new("RGBA", im.size, (0, 0, 0, 0)); [poe(t, [(round(x + math.cos(a + 1.57) * j + math.cos(a) * i), round(y + math.sin(a + 1.57) * j + math.sin(a) * i))], tom(C("#1f6a6c", "#3aa6a0", "#7edccc"), .7 - j * .06)) for j in range(-6, 7) for i in (-1, 0, 1)]; im.alpha_composite(b.contornar(t, LINHA))
    laco = r.da("avental", em=dentro_de([(92, 148), (110, 138), (123, 150), (120, 166), (109, 172), (104, 187), (92, 189), (85, 181), (93, 166)])) ; [poe(im, [q], tom(C("#174f54", "#2a8480", "#54bcb0"), max(0, min(1, ex.luz(im.getpixel(q)) / 130)))) for q in laco]; return im


def lina_sem_trancas(r, fundo=True):
    """Tira as tranças, os fios soltos e as contas. O cachecol é refeito onde a trança passava."""
    im = r.im; area = dentro_de([(30, 88), (62, 96), (66, 118), (80, 141), (76, 160), (66, 200), (30, 200)]); r.tirar("conta", dentro_de([(0, 0), (239, 0), (239, 239), (0, 239)])); fora = r.tirar("cabelo", area); frente = dentro_de([(118, 134), (150, 122), (178, 100), (178, 132), (150, 146), (128, 176), (122, 204), (102, 204), (104, 170), (114, 150)]); fora |= r.tirar("cabelo", frente)
    antes = im.copy(); buraco = {q for q in dentro_de([(112, 140), (124, 134), (168, 130), (174, 150), (174, 172), (150, 180), (124, 202), (106, 202), (112, 170)]) if q in fora or not im.getpixel(q)[3] or r.seg.get(q) in ("linha", "novo", "pele", "olho")}
    for x, y in buraco:                                                 # a trama do outro lado, espelhada, cobre o vão
        X = 113 - (x - 113) if x < 146 else 80 + (x - 146); k = antes.getpixel((max(78, X), y)); q = (x, y)
        if k[3] and (y < 186 - (x - 117) * .32) and y > 141:
            poe(im, [q], k)
        elif y >= 186 - (x - 117) * .32:
            poe(im, [q], r.tom("casaco", .3 if y < 192 - (x - 117) * .3 else .72))
    alisar(im, {q for q in buraco if 108 < q[0] < 134 and q[1] > 146}, 2, 3); tapar(im, dentro_de([(100, 150), (130, 150), (130, 204), (100, 204)]), 140); return r


def clara(humor):
    H = CHOCOLATE; r = Retrato("lina", humor, {"cabelo": H, "conta": C("#7c2830", "#c24c44", "#f08a72"), "cachecol": C("#a08c74", "#cdb896", "#f0e2be", "#f8eecf"), "casaco": C("#8a5c2c", "#b07c34", "#dca848", "#e8b858"), "iris": C("#24140f", "#5a3622", "#8f5c38"), "blusa": CREME}, "bronze", "calma"); im = r.im
    area = dentro_de([(30, 88), (62, 96), (62, 140), (30, 140)]); r.tirar("cabelo", dentro_de([(40, 86), (62, 94), (58, 134), (44, 134)])); return im


def wren(humor):
    H = C("#6e5a44", "#a08a5e", "#ccb682", "#ece0b0"); r = lina_sem_trancas(Retrato("lina", humor, {"cabelo": H, "conta": H, "cachecol": C("#a08c74", "#cdb896", "#f0e2be", "#f8eecf"), "casaco": C("#343c66", "#4a5486", "#6472a8", "#7484b8"), "iris": C("#1c3a5c", "#3f74a4", "#84bce0"), "blusa": CREME}, "clara", "calma")); im = r.im
    por_baixo(im, r.seg, lambda t: (mecha(t, (150, 60), (196, 116), (166, 178), 34, H, 4, ponta=.14), mecha(t, (146, 84), (168, 128), (148, 176), 24, H, 6, ponta=.10), mecha(t, (150, 70), (186, 122), (178, 170), 16, H, 9, ponta=.06), mecha(t, (64, 66), (46, 104), (66, 146), 19, H, 7, ponta=.08)), ate=138)
    faixa_de_cabelo(im, ((47, 60), (96, 8), (178, 56)), 8, C("#7c2830", "#c24c50", "#ec8478")); return im


def tomas(humor):
    r = Retrato("miguel", humor, {"cabelo": C("#4a2a24", "#74482e", "#a06a3c", "#cc9a5c"), "camisa": C("#6a2c24", "#94402c", "#c8643c", "#d8784a"), "blusa": C("#34506c", "#4c7498", "#6c98bc"), "iris": C("#3a2016", "#74502c", "#a07840")}, "clara", "calma"); im = r.im
    for area in (dentro_de([(20, 20), (64, 20), (52, 50), (44, 56), (20, 60)]), dentro_de([(154, 0), (214, 0), (214, 50), (172, 39), (163, 37), (160, 26), (152, 14)])):
        limpar_linhas(r, r.tirar("cabelo", area), 3, lambda x, y: x < 158 and x > 64 or y > 44 and x > 100)
    A = C("#2f4a68", "#44688c", "#5c86ac", "#6c98bc"); alca = dentro_de([(136, 196), (147, 192), (158, 239), (145, 239)]); [poe(im, [q], rampa(A, .75 - (q[0] - 138) * .02)) for q in alca if im.getpixel(q)[3]]; traco(im, [(136, 196), (145, 239)]); traco(im, [(147, 192), (158, 239)]); return ImageOps.mirror(im)


def caio(humor):
    H = CASTANHO; r = Retrato("rowan", humor, {"cabelo": H[:3], "camisa": C("#7c7672", "#a49c90", "#d4cab2", "#e4dac0"), "colete": C("#2e4434", "#44604a", "#5c7c60"), "iris": C("#2f4a2c", "#5c8248", "#8cb064")}, "bronze", "feliz_aberta"); im = r.im
    for pts in (((66, 34), (90, 22), (124, 28)), ((74, 42), (100, 30), (136, 36)), ((84, 52), (110, 40), (144, 48)), ((150, 46), (166, 56), (172, 74)), ((58, 60), (66, 50), (80, 46))):
        traco(im, curva(*pts), H[3], 2, True); traco(im, [(x, y + 2) for x, y in curva(*pts)][4:-5], rampa(H, .82), 1, True)
    return im


def thorne_corpo(r):
    return r


def bento(humor):
    H = CASTANHO; r = Retrato("thorne", humor, {"cabelo": H, "xadrez": C("#8c7a66", "#b8a588", "#dccaa4", "#ead9b4"), "avental": C("#2c4460", "#3f6288", "#5880a8"), "alca": C("#2c4460", "#3f6288", "#5880a8", "#6c94ba"), "iris": C("#4a2c18", "#7c5430", "#a87c48")}, "rosada", "calma"); im = r.im
    P = C("#8a5e2c", "#bc8c3c", "#e2b85c", "#f6dc94"); n = b.ruido(15, 3); t = Image.new("RGBA", im.size, (0, 0, 0, 0))
    curvo = lambda x: 50 - 9 * ((x - 117) / 92) ** 2 + (x - 117) * -.02                       # a aba sobe um pouco nas pontas
    for y in range(0, 48):                                              # copa
        for x in range(66, 168):
            if abs((x - 116 - (24 - y) * .06) / (45 - (47 - y) * .10)) ** 3 + max(0, (26 - y) / 26) ** 2.6 < 1:
                poe(t, [(x, y)], tom(P, .84 - (x - 72) / 92 * .55 + (n(x * .45, y * 2.2) - .5) * .5 - (.3 if (y * 2 + x // 7) % 11 == 0 else 0)))
                if 34 < y + 6 * (1 - ((x - 116) / 46) ** 2) * -1 + 6 < 43:
                    poe(t, [(x, y)], tom(C("#2c4a34", "#446c48", "#669468"), .85 - (x - 70) / 90 * .75))
    for x in range(25, 210):
        u = (x - 117) / 92; h = 11.5 * math.sqrt(max(0, 1 - u * u)) + .8 * math.sin(x * .23)
        for y in range(int(curvo(x) - h * .55), int(curvo(x) + h) + 1):
            v = (y - curvo(x)) / max(1, h); poe(t, [(x, y)], tom(P, .86 - max(0, v) * .5 - (x - 30) / 180 * .25 + (n(x * 1.2, y * 1.5) - .5) * .45 - (.35 if (x * 3 + y * 5) % 29 == 0 else 0)))
    im.alpha_composite(b.contornar(t, LINHA))
    for x, y in dentro_de([(82, 60), (120, 64), (160, 58), (158, 64), (120, 71), (84, 67)]):                          # sombra da aba
        p = im.getpixel((x, y))
        if p[3] and p != LINHA:
            poe(im, [(x, y)], tuple(int(v * f) for v, f in zip(p[:3], (.72, .64, .70))))
    bigode(im, 92, 98, 34, 6.5, H, .06); return im


def otavio(humor):
    H = PRETO; r = Retrato("thorne", humor, {"cabelo": H, "xadrez": C("#7c7672", "#a8a094", "#cfc6b2", "#dcd4c0"), "avental": C("#2c4852", "#42646e", "#5a828a"), "alca": C("#2c4852", "#42646e", "#5a828a", "#6c949a"), "iris": C("#2c1814", "#5a3622", "#7e5030")}, "bronze", "calma"); im = r.im
    barba(im, H); return im


def barba(im, tons):
    """Barba curta no rosto do Thorne: acompanha o maxilar e deixa a boca livre."""
    fora = dentro_de([(80, 97), (92, 95), (105, 97), (118, 106), (130, 98), (137, 76), (146, 74), (150, 98), (141, 112), (126, 123), (108, 132), (90, 133), (82, 126), (78, 108)]); boca = dentro_de([(82, 104), (94, 102), (106, 105), (107, 108), (98, 111), (84, 111)]); n = b.ruido(31, 2.4); t = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for x, y in fora - boca:
        fio = n(x * 1.7 + y * .25, y * .38); poe(t, [(x, y)], tom(tons, .50 + (fio - .5) * 1.1 - (y - 100) * .010 + (.12 if x < 100 else 0)))
    im.alpha_composite(b.contornar(t, LINHA)); px = im.load()
    for x, y in boca:                                                   # o traço de dentro não cobre a boca
        if px[x, y] == LINHA and any((x + i, y + j) in fora - boca for i in (-1, 0, 1) for j in (-1, 0, 1)) and (y < 103 or y > 110):
            px[x, y] = tom(tons, .15) + (255,)


def jonas(humor):
    corpo = Retrato("garrick", None, {"cabelo": CHOCOLATE, "camisa": C("#7c7066", "#a89a86", "#d8cab0", "#e8dcc0"), "avental": C("#4a2028", "#6c2f38", "#94444c", "#a8565a"), "metal": C("#6c5a3a", "#b08c4c", "#f0d890")}, "bronze"); H = CHOCOLATE; r = Retrato("thorne", humor, {"cabelo": H, "xadrez": CREME, "avental": CREME, "alca": CREME, "iris": C("#3a2016", "#6a4a2c", "#96703c")}, "bronze", "calma")
    pescoco = r.im.getpixel((140, 128)); poe(corpo.im, dentro_de([(86, 116), (122, 112), (124, 146), (104, 156), (95, 152), (86, 134)]), pescoco)
    im = juntar(corpo.im, r.im, cabeca=[(60, 0), (190, 0), (190, 96), (160, 122), (148, 124), (150, 150), (110, 160), (104, 128), (76, 128), (70, 60)], tirar=[(60, 0), (180, 0), (180, 88), (152, 92), (140, 112), (122, 112), (86, 116), (70, 114)], dx=-3, dy=-4, gola=corpo.da("camisa", "linha", em=dentro_de([(84, 116), (100, 156), (116, 126), (150, 92), (168, 100), (168, 160), (84, 160)]))); bigode(im, 89, 94, 34, 6, H, .06); return im


def juntar(corpo, cabeca_, cabeca, tirar, dx, dy, gola=()):
    """Cabeça de um em corpo de outro: o corpo perde a cabeça dele, entra a nova com o pescoço, e a gola volta por cima."""
    frente = Image.new("RGBA", corpo.size, (0, 0, 0, 0)); [frente.putpixel(q, corpo.getpixel(q)) for q in gola]; o = corpo.copy(); poe(o, dentro_de(tirar), None); t = Image.new("RGBA", corpo.size, (0, 0, 0, 0)); D = dentro_de(cabeca)
    for x, y in D:
        if 0 <= x + dx < LADO and 0 <= y + dy < LADO and cabeca_.getpixel((x, y))[3]:
            t.putpixel((x + dx, y + dy), cabeca_.getpixel((x, y)))
    o.alpha_composite(t); o.alpha_composite(frente); return o


def sem_rabisco(r):
    [poe(r.im, [q], r.im.getpixel((110, 68))) for q in dentro_de([(118, 60), (133, 60), (133, 72), (118, 72)]) if r.seg.get(q) in ("olho", "metal", "camisa", "cabelo") or ex.luz(r.im.getpixel(q)) > ex.luz(r.im.getpixel((110, 68))) + 8]


def davi(humor):
    H = NOITE; r = Retrato("garrick", humor, {"cabelo": H, "camisa": C("#7c7066", "#a89a86", "#d8cab0", "#e8dcc0"), "avental": C("#4a2c20", "#74482c", "#a46c40", "#b87e4c"), "metal": C("#6c5a3a", "#b08c4c", "#f0d890"), "iris": C("#2c1814", "#5a3622", "#7e5030")}, "escura", "calma"); im = r.im; sem_rabisco(r)
    r.tirar("cabelo", dentro_de([(60, 0), (180, 0), (180, 50), (160, 52), (128, 40), (80, 34), (76, 60), (60, 60)])); cachos(im, {(x, y) for x in range(66, 176) for y in range(2, 62) if ((x - 120) / 52) ** 2 + ((y - 30) / 29) ** 2 < 1 and y < 30 + max(0, (x - 122)) * .62 and (y < 34 or x > 128)}, H, 7, 6); return ImageOps.mirror(im)


def orvell(humor):
    H = GRISALHO; V = C("#3c4a2c", "#5a6c3c", "#80945a", "#94a86a"); r = Retrato("garrick", humor, {"cabelo": H, "camisa": C("#3c4a2c", "#56683a", "#768a50", "#8a9e60"), "avental": C("#5a4c34", "#7c6a46", "#a8925e", "#bca870"), "metal": C("#5a4c34", "#a8925e", "#e0cc94"), "iris": C("#2f4a34", "#5c7c50", "#8ca874")}, "rosada", "triste"); im = r.im; sem_rabisco(r)
    for pts in (((92, 34), (102, 32), (116, 34)), ((94, 38), (104, 36), (114, 38)), ((118, 62), (124, 64), (128, 68)), ((120, 58), (126, 58), (130, 60)), ((84, 63), (88, 66), (92, 66))):
        traco(im, curva(*pts), (196, 134, 116), 1, True)
    return im


def sebastiao(humor):
    r = Retrato("ambrose", humor, {"cabelo": NEVE, "casaco": C("#6e6a68", "#908a84", "#b8b0a2", "#d0c8b8"), "colete": C("#8c7c70", "#b4a692", "#dccfb6", "#eadfc6"), "botao": C("#6a4a30", "#a07850", "#c89c6c"), "iris": C("#3a2a1c", "#6c5438", "#94784c")}, "bronze", "calma"); im = r.im
    P = C("#2e2422", "#4c3c34", "#6c5646", "#88705a"); corte = lambda x: 124 + 13 * (1 - ((x - 118) / 31) ** 2) + 1.6 * math.sin(x * .9); baixo = {(x, y) for x in range(86, 151) for y in range(100, 176) if y > corte(x)}; fora = r.tirar("cabelo", baixo, r.tom("colete", .55)); poe(im, {q for q in r.da("linha", em=baixo) if q[1] < 172 and any((q[0] + i, q[1] + j) in fora for i in range(-3, 4) for j in range(-3, 4))}, r.tom("colete", .55))
    traco(im, [(x, corte(x)) for x in range(88, 149)])
    traco(im, [(104, 138), (117, 176)]); traco(im, [(133, 138), (119, 176)]); poe(im, dentro_de([(107, 140), (130, 140), (118, 172)]), r.tom("colete", .92)); traco(im, [(118, 140), (118, 172)], r.tom("colete", .3))
    for a, z in (((94, 138), (92, 239)), ((142, 138), (146, 239))):                                                   # suspensório
        for i in range(-3, 4):
            traco(im, [(a[0] + i, a[1]), (z[0] + i, z[1])], tom(P, .75 - abs(i) * .1) if abs(i) < 3 else LINHA, 1, True)
    boina(im, P); return im


def boina(im, P):
    """Boina gasta, caída para um lado, sobre a careca."""
    n = b.ruido(44, 5); t = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for x, y in dentro_de([(80, 34), (84, 16), (100, 4), (124, 2), (146, 7), (160, 20), (162, 34), (154, 40), (120, 33), (92, 37), (84, 39)]):
        poe(t, [(x, y)], tom(P, .82 - (x - 82) / 80 * .45 - (y - 4) / 40 * .30 + (n(x, y) - .5) * .5 - (.3 if abs((x - 122) * .9 + (y - 4) * .3) < 1 or abs((x - 122) - (y - 3) * 1.1) < 1 else 0)))
    for x, y in dentro_de([(86, 34), (118, 29), (152, 36), (150, 43), (118, 36), (88, 42)]):
        poe(t, [(x, y)], tom(P, .30 - (x - 86) / 70 * .2))
    im.alpha_composite(b.contornar(t, LINHA))


def hazel(humor):
    H = PRETO; r = Retrato("morgana", humor, {"cabelo": H, "enfeite": H, "xale": C("#7c7066", "#a08e7a", "#cdb996", "#e0cdaa"), "vestido": C("#4c1c2c", "#6c2c3c", "#8e3e4e"), "broche": C("#4c1c2c", "#6c2c3c", "#8e3e4e"), "iris": C("#34482c", "#5c7450", "#88a074")}, "rosada", "calma"); im = morgana_sem_mechas(r)
    trancar(im, [(76, 112), (58, 142), (76, 172), (92, 196), (98, 226)], 21, H, C("#7a5a30", "#c89c54", "#f0d088"), 3); return im


def alisar(im, area, raio=2, vezes=2):
    """Cada ponto leva a cor que mais aparece em volta: some o chuvisco, e as manchas ficam chapadas."""
    for _ in range(vezes):
        antes = im.copy().load()
        for x, y in area:
            c_ = {}
            for i in range(-raio, raio + 1):
                for j in range(-raio, raio + 1):
                    if 0 <= x + i < LADO and 0 <= y + j < LADO and antes[x + i, y + j][3]:
                        p = antes[x + i, y + j]; c_[p] = c_.get(p, 0) + (1 if ex.luz(p) > 25 else .55)
            if c_ and antes[x, y][3] and (c_.get(antes[x, y], 0) < 4):
                poe(im, [(x, y)], max(c_, key=c_.get))


def sem_sardas(r):
    """As sardas são da Morgana."""
    im = r.im; px = im.load()
    for caixa in ((80, 80, 90, 92), (102, 80, 126, 92)):
        c_ = {}
        for x in range(caixa[0], caixa[2]):
            for y in range(caixa[1], caixa[3]):
                if r.seg.get((x, y)) == "pele":
                    c_[px[x, y]] = c_.get(px[x, y], 0) + 1
        alvo = max(c_, key=c_.get); antes = im.copy().load()
        for x in range(caixa[0], caixa[2]):
            for y in range(caixa[1], caixa[3]):
                if r.seg.get((x, y)) == "pele" and antes[x, y] != alvo and sum(antes[x + i, y + j] == alvo for i in (-1, 0, 1) for j in (-1, 0, 1)) >= 4:
                    px[x, y] = alvo


def broche(r):
    """Botão liso, sem a lua."""
    t = Image.new("RGBA", r.im.size, (0, 0, 0, 0)); [poe(t, [(x, y)], tom(r.receita["broche"], .72 - ((x - 103) + (y - 169)) * .05)) for x in range(93, 114) for y in range(159, 180) if (x - 103.5) ** 2 + (y - 169.5) ** 2 < 74]; r.im.alpha_composite(b.contornar(t, LINHA))


def morgana_sem_mechas(r, cauda=True):
    """Tira as mechas soltas compridas e a parte de trás abaixo do ombro."""
    im = r.im; X = r.tom("xale", .5); r.tirar("cabelo", dentro_de([(30, 98), (70, 96), (74, 104), (72, 134), (66, 180), (30, 190)])); r.tirar("cabelo", dentro_de([(166, 74), (239, 74), (239, 239), (186, 239), (190, 160), (176, 142), (160, 138), (158, 120)])); fora = r.tirar("cabelo", dentro_de([(118, 128), (142, 128), (146, 182), (112, 182)]), None)
    for x, y in fora:
        poe(im, [(x, y)], X if y > 146 + (132 - x) * .7 else r.tom("vestido", .7))
    [r.seg.__setitem__(q, "novo") for q in fora]
    resto = limpar_linhas(r, fora, 3, lambda x, y: y < 126 or x < 112) - fora
    for x, y in resto:
        poe(im, [(x, y)], X if y > 146 + (132 - x) * .7 else r.tom("vestido", .7))
    alisar(im, dentro_de([(112, 126), (144, 126), (150, 186), (110, 186)])); sem_sardas(r); broche(r); return im


def vessa(humor):
    H = CARMIM; r = Retrato("morgana", humor, {"cabelo": H, "enfeite": H, "xale": C("#7a4c24", "#b07a34", "#dfa64a", "#f2c468"), "vestido": C("#3a4054", "#545c74", "#717a92"), "broche": C("#5a2c24", "#a05038", "#e09a60"), "iris": C("#1f5a58", "#3a9490", "#7accc0")}, "clara", "calma"); im = morgana_sem_mechas(r)
    for q in r.da("xale"):                                              # faixa tecida do poncho
        k = (q[0] - 150) * .45 + (q[1] - 196)
        if 0 < k < 13 and q[0] > 104 or q[0] < 92 and 0 < q[1] - 196 + (90 - q[0]) * .3 < 11:
            poe(im, [q], tuple(int(v * f) for v, f in zip(im.getpixel(q)[:3], (.78, .42, .50))))
    trancar(im, [(158, 104), (186, 130), (172, 166), (164, 194), (172, 226)], 21, H, C("#7a5a30", "#c89c54", "#f0d088"), 5); return ImageOps.mirror(im)


def teresa(humor):
    H = CASTANHO; r = Retrato("morgana", humor, {"cabelo": H, "enfeite": H[:2], "xale": C("#2c5254", "#447472", "#68a09c", "#80b4ae"), "vestido": C("#a8947e", "#d6c4a4", "#f0e4c6"), "broche": C("#4a2c20", "#8a5a38", "#c8925c"), "iris": C("#3c4a20", "#6e7c3c", "#a0ac64")}, "bronze", "calma"); return morgana_sem_mechas(r)


def naevra(humor):
    H = NEVE; r = Retrato("edith", humor, {"cabelo": H, "lenco": C("#8a7a64", "#b4a282", "#dccca4", "#eadcb8"), "casaco": C("#22302f", "#34484a", "#4a6462", "#5a7672"), "iris": C("#4a5460", "#78848e", "#a0acb4")}, "bronze", "calma"); im = r.im; capuz = {q for q in r.da("lenco", "linha") if (q[0] - 142) * .55 + (q[1] - 126) < 0 and (r.seg[q] == "lenco" or q[0] > 139 or q[1] < 14)}; poe(im, capuz, None); pele = im.getpixel((118, 122))
    nuca = im.getpixel((112, 134)); nuca = nuca if nuca[3] and ex.luz(nuca) > 60 else tuple(int(v * .8) for v in pele[:3])
    def tras(t):
        poe(t, dentro_de([(110, 136), (134, 96), (152, 98), (158, 136)]), nuca); traco(t, [(152, 100), (153, 116), (159, 134)])
        mecha(t, (150, 92), (180, 74), (178, 100), 22, H, 21, ponta=.5); mecha(t, (156, 102), (180, 112), (184, 88), 15, H, 22, ponta=.3)
    por_baixo(im, {q: k for q, k in r.seg.items() if q not in capuz}, tras, ate=140)
    cr = dentro_de([(82, 13), (98, 8), (118, 7), (138, 15), (153, 32), (162, 54), (163, 76), (157, 94), (146, 103), (139, 100), (139, 80), (136, 60), (129, 42), (118, 27), (104, 18), (90, 15)]); g = Image.new("RGBA", im.size, (0, 0, 0, 0)); poe(g, cr, rampa(H, .66)); linha_ = [(88, 14), (100, 17), (112, 23), (120, 30), (127, 39), (132, 49), (136, 60), (138, 72), (139, 84), (140, 95)]
    for i, (x, y) in enumerate(linha_):                                 # os fios continuam os da testa e vão para o coque
        for d, luz_ in ((0, .12), (3, .95), (6, .40), (10, .14), (14, .92), (19, .30)):
            traco(g, curva((x + d * .5, y + d * (1 if d < 9 else -.5)), (x + 24 + d, y - 4 + d * (1 if d < 9 else -.2) + i * 2), (156 - i * .8, 92 + i * .7)), rampa(H, luz_), 1, True)
    im.alpha_composite(b.contornar(g, LINHA)); return ImageOps.mirror(im)


PESSOAS = {n: globals()[n] for n in ("estranha", "fellen", "marina", "maelis", "clara", "sebastiao", "nyra", "otavio", "caio", "hazel", "bento", "wren", "tomas", "livia", "rosa", "teresa", "eleanor", "orvell", "davi", "vessa", "ysla", "naevra", "jonas")}


def retrato(nome, humor=None):
    return fechar_contorno(so_o_maior(PESSOAS[nome](humor)))


if __name__ == "__main__":
    nomes = [n for n in sys.argv[2:] if n in PESSOAS] or list(PESSOAS); col = min(7, len(nomes)); z = 2 if len(nomes) < 9 else 1.5; T = int(LADO * z); W = Image.new("RGB", (col * (T + 6), (len(nomes) + col - 1) // col * (T + 6)), (70, 90, 60))
    for i, n in enumerate(nomes):
        im = retrato(n).resize((T, T), 0); W.paste(im, (i % col * (T + 6), i // col * (T + 6)), im)
    W.save(sys.argv[1])
