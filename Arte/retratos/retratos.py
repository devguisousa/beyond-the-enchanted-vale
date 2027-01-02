"""Retratos de diálogo em pixel art, na escala e nas cores do jogo.

Cada folha em original/ é um estudo com dez expressões da mesma pessoa, em cinco colunas e duas linhas. Ela serve
de base de desenho, e não vai para o jogo. Aqui cada expressão é redesenhada com uma paleta curta, feita das mesmas
rampas do sprite da pessoa: o tom de cada pixel é escolhido por maioria, e não por média, para dar blocos limpos.
Depois saem os pixels soltos e entra o contorno escuro. O resultado é uma folha de dez quadros, na ordem de EXPRESSOES.
"""
import colorsys
import os
import sys
from collections import Counter
from PIL import Image, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
EXPRESSOES = ("neutro", "feliz", "triste", "assustado", "irritado", "surpreso", "pensativo", "desconfiado", "chorando", "emocionado")
COLUNAS, LINHAS = 5, 2
LADO = 64                               # quadro do retrato, em pixels da tela de 640x360
LINHA = (20, 14, 30)
TOLERANCIA = 46                         # quanto o fundo do estudo pode variar


def rampa(claro, passos=(.78, .57, .38)):
    """Quatro tons a partir do mais claro, puxando para o roxo na sombra, como em figurino.py."""
    r, g, b = claro
    return [claro] + [(int(r * f + 6 * (1 - f)), int(g * f * (.92 + .08 * f)), int(b * f + 26 * (1 - f))) for f in passos]


PELE = [(252, 212, 178), (236, 178, 140), (206, 138, 108), (158, 98, 82)]
MORENA = [(224, 164, 122), (198, 134, 98), (160, 102, 78), (118, 72, 62)]
NEGRA = [(156, 100, 76), (128, 78, 62), (98, 58, 52), (70, 40, 42)]
BOCA = [(178, 84, 80), (112, 40, 50)]
BRANCO = [(246, 240, 232)]
LAGRIMA = [(168, 216, 232)]
# Cores de cada pessoa. Nada fora desta lista aparece no retrato, e cada grupo só vale na sua parte do corpo:
# a pele não pega cor de roupa. queixo: altura em que o rosto termina. luz: (contraste, brilho) aplicados ao estudo.
# enfeite: fita, chapéu ou brinco, só fora do rosto. fundo: tolerância menor para quem veste cor parecida com a do fundo.
FICHAS = {
    "morgana": dict(pele=PELE, cabelo=[(178, 110, 214), (134, 76, 172), (96, 52, 132), (62, 34, 90)], olhos=[(96, 164, 240), (48, 92, 168)], roupa=rampa((134, 150, 98)) + [(96, 88, 106), (64, 56, 74), (42, 36, 52)] + [(226, 222, 214)], queixo=37, luz=(1.32, 30)),
    "lina": dict(pele=PELE, cabelo=[(240, 148, 78), (206, 104, 56), (158, 70, 46), (106, 46, 40)], olhos=[(104, 172, 106), (48, 100, 72)], roupa=[(236, 186, 84), (214, 152, 50), (164, 106, 44), (108, 68, 40)] + [(104, 172, 200), (60, 120, 156), (40, 78, 114)] + [(168, 220, 232)] + [(70, 48, 52)], queixo=37, luz=(1.15, 16)),
    "garrick": dict(pele=PELE, cabelo=[(134, 106, 90), (98, 74, 70), (66, 49, 52), (44, 31, 40)], olhos=[(164, 104, 52), (92, 54, 38)], roupa=rampa((184, 84, 74)) + rampa((162, 110, 72)), queixo=33, luz=(1.25, 24)),
    "ambrose": dict(pele=PELE[1:], cabelo=[(244, 236, 222), (216, 206, 200), (170, 162, 168), (120, 112, 126)], olhos=[(128, 158, 182), (70, 92, 116)], roupa=rampa((128, 118, 124)) + rampa((150, 70, 74)), queixo=33, luz=(1.18, 20), fundo=17),
    "cecilia": dict(pele=PELE[1:], enfeite=[(240, 228, 200), (196, 180, 156)], cabelo=[(104, 86, 100), (72, 56, 70), (50, 38, 52), (34, 25, 40)], olhos=[(112, 160, 92), (60, 94, 60)], roupa=rampa((132, 176, 110)) + rampa((240, 228, 200)), queixo=42, luz=(1.15, 14)),
}


def celulas(folha):
    w, h = folha.width / COLUNAS, folha.height / LINHAS
    return [folha.crop((round(i % COLUNAS * w), round(i // COLUNAS * h), round((i % COLUNAS + 1) * w), round((i // COLUNAS + 1) * h))) for i in range(COLUNAS * LINHAS)]


def recorte(c, tolerancia=TOLERANCIA):
    """Máscara da pessoa: o fundo é tudo o que se alcança da borda com a cor dele. Os fios finos soltos também saem."""
    px, (w, h) = c.load(), c.size; r = Counter(px[x, y] for x in range(0, w, 3) for y in range(3)).most_common(1)[0][0]; visto = bytearray(w * h)
    fila = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while fila:
        x, y = fila.pop()
        if not (0 <= x < w and 0 <= y < h) or visto[y * w + x] or sum(abs(a - b) for a, b in zip(px[x, y], r)) > tolerancia:
            continue
        visto[y * w + x] = 1; fila += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    m = Image.new("L", (w, h)); m.putdata([0 if v else 255 for v in visto])
    return maior_pedaco(m.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5)))


def maior_pedaco(m):
    """Só a pessoa: respingos separados dela são descartados."""
    px, (w, h) = m.load(), m.size; falta = {(x, y) for y in range(h) for x in range(w) if px[x, y]}; melhor = set()
    while falta:
        fila, grupo = [falta.pop()], set()
        while fila:
            x, y = fila.pop(); grupo.add((x, y))
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in falta:
                    falta.discard(q); fila.append(q)
        melhor = max(melhor, grupo, key=len)
    o = Image.new("L", (w, h), 0); op = o.load()
    for p in melhor:
        op[p] = 255
    return o


def sem_contraluz(c, m, faixa=9):
    """Tira a luz fria da beirada direita: no jogo, a luz vem só do alto, à esquerda."""
    c = c.copy(); px, mp = c.load(), m.load()
    for y in range(c.height):
        dentro = [x for x in range(c.width) if mp[x, y]]
        for k, x in enumerate(dentro):
            borda = any(not (0 <= x + d < c.width and mp[x + d, y]) for d in range(1, faixa)) or any(not (0 <= y - d and mp[x, y - d]) for d in range(1, faixa))
            h, s, v = colorsys.rgb_to_hsv(*(a / 255 for a in px[x, y]))
            if borda and .42 < h < .55 and s > .25 and v > .22:
                px[x, y] = next((tuple(int(a * .6) for a in px[q, y]) for q in reversed(dentro[:k]) if not .42 < colorsys.rgb_to_hsv(*(a / 255 for a in px[q, y]))[0] < .55), LINHA)
    return c


def distancia(a, b):
    """Diferença entre cores como o olho percebe: trocar de matiz incomoda mais do que trocar de brilho."""
    m = (a[0] + b[0]) / 2; r, g, z = a[0] - b[0], a[1] - b[1], a[2] - b[2]; brilho = (r + g + z) / 3
    (h1, s1, v1), (h2, s2, v2) = (colorsys.rgb_to_hsv(*(max(0, v) / 255 for v in p)) for p in (a, b)); h = min(abs(h1 - h2), 1 - abs(h1 - h2))
    return (2 + m / 256) * r * r + 4 * g * g + (2 + (255 - m) / 256) * z * z - 2.2 * brilho * brilho + 900000 * h * h * min(s1, s2) * min(v1, v2, .6)


def quadro(c, m, b, escala, ficha, chora):
    """Um retrato: cada pixel do jogo vira a cor mais comum do pedaço do estudo que ele cobre.

    Linha escura e íris valem mais que a pele em volta: ocupam pouco espaço e são o que dá expressão."""
    px, mp, memo = c.load(), m.load(), {}; meio = (b[0] + b[2]) / 2; o = {}; q = ficha["queixo"]; contraste, brilho = ficha["luz"]; passo = 1 / escala
    rosto = ficha["pele"] + ficha["cabelo"] + [LINHA]; fora = rosto + ficha.get("enfeite", []); olhos = rosto + ficha["olhos"] + BRANCO + (LAGRIMA if chora else []); boca = rosto + BOCA + BRANCO + (LAGRIMA if chora else []); corpo = ficha["cabelo"] + ficha["roupa"] + [LINHA]; pescoco = corpo + ficha["pele"]; beirada = [k for k in corpo if min(k) < 190]
    peso = {LINHA: 1.7, **{k: 2.3 for k in ficha["olhos"]}, BOCA[1]: 1.4, **({LAGRIMA[0]: 1.5} if chora else {})}

    def tom(p, zona):
        k = (p, id(zona))
        if k not in memo:
            a = tuple(max(0, min(255, (v - 110) * contraste + 110 + brilho)) for v in p); memo[k] = min(zona, key=lambda i: distancia(a, i))
        return memo[k]
    for j in range(LADO):
        for i in range(LADO):
            x0, y0 = meio + (i - LADO / 2) * passo, b[3] - 3 - (LADO - j) * passo; votos, cheio, n = Counter(), 0, 0; beira = round(x0 + 5 * passo); centro = i > LADO * .34 and 0 <= y0 < c.height and beira < c.width and mp[beira, int(y0)]
            zona = (fora if j < q * .42 or not centro else olhos if j < q * .76 else boca) if j < q else (pescoco if centro else corpo) if j < q + 9 else corpo if centro else beirada
            for y in range(int(y0), int(y0 + passo) + 1):
                for x in range(int(x0), int(x0 + passo) + 1):
                    n += 1
                    if 0 <= x < c.width and 0 <= y < c.height and mp[x, y]:
                        k = tom(px[x, y], zona); cheio += 1; votos[k] += peso.get(k, 1)
            if cheio * 2 > n:
                o[i, j] = votos.most_common(1)[0][0]
    return o, set(ficha["olhos"]) | {LINHA} | set(BRANCO) | set(LAGRIMA)


def limpar(o, fica, vezes=2):
    """Pixels sozinhos no meio de outra cor somem: é o que separa um desenho feito à mão de uma foto reduzida."""
    for _ in range(vezes):
        novo = dict(o)
        for (x, y), k in o.items():
            viz = [o[x + i, y + j] for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and (x + i, y + j) in o]; lados = [o[q] for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q in o]
            if k not in fica and k not in lados and viz.count(k) < 2 and viz:
                novo[x, y] = Counter(viz).most_common(1)[0][0]
        o = novo
    return o


def montar(o):
    im = Image.new("RGBA", (LADO, LADO), (0, 0, 0, 0)); px = im.load(); viz = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for (x, y), k in o.items():
        fora = any((x + i, y + j) not in o and y + j < LADO and 0 <= x + i < LADO for i, j in viz)
        px[x, y] = (LINHA if fora else k) + (255,)
    return im


def folha(nome):
    cs = celulas(Image.open(f"{AQUI}/original/{nome}.png").convert("RGB")); ms = [recorte(c, FICHAS[nome].get("fundo", TOLERANCIA)) for c in cs]; bb = [m.getbbox() for m in ms]
    escala = min((LADO - 1) / max(b[3] - b[1] for b in bb), LADO / max(b[2] - b[0] for b in bb)); f = Image.new("RGBA", (LADO * 10, LADO), (0, 0, 0, 0))
    for i, (c, m, b) in enumerate(zip(cs, ms, bb)):
        o, fica = quadro(sem_contraluz(c, m), m, b, escala, FICHAS[nome], EXPRESSOES[i] in ("chorando", "emocionado")); f.paste(montar(limpar(o, fica)), (i * LADO, 0))
    return f


if __name__ == "__main__":
    for n in sys.argv[2:] or sorted(FICHAS):
        folha(n).save(f"{sys.argv[1]}/{n}_retratos.png")
