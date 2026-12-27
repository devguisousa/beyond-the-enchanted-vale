"""Moradores do vilarejo, a partir dos quadros aprovados do herói e da Morgana.

Só as cores e detalhes mudam (barba, avental, cabelo preso, óculos), quadro a quadro.
Traço, altura e passo continuam os do PixelLab. Podem ser trocados por versões próprias
quando houver saldo.
"""
import colorsys
import math
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import heroina as h  # noqa: E402
import lina  # noqa: E402
import rosto  # noqa: E402

Q, LINHA = m.Q, h.LINHA


def rampa(v, tons):
    """Escolhe o tom pela luz do pixel original, sem degradê."""
    for lim, k in zip((132, 98, 70, 46), tons):
        if v > lim:
            return k + (255,)
    return tons[-1] + (255,)


def tipo(p, y, topo):
    """Que parte do herói é este pixel: cabelo, casaco, cachecol ou outra."""
    r, g, b, a = p
    if not a or r + g + b < 80:
        return None
    if b > r + 14 and b >= g - 6 and g > r:
        return "casaco"
    if y < topo + 9 and r > g * 1.2 and r - b > 26 and not (r > 235 and g > 185) or y < topo + 15 and r > g * 1.45 and r - b > 40 and not (r > 215 and g > 140):
        return "cabelo"
    if topo + 14 <= y < topo + 33 and r > (138 if y < topo + 20 else 172) and r > g * 1.5 and r - b > 70 or topo + 15 <= y < topo + 29 and r > 104 and r > g * 1.85 and r - b > 56:
        return "cachecol"
    return None


def vestir(q, topo, cores):
    antes, o, faixa = q, q.copy(), []
    px = o.load()
    for y in range(Q):
        for x in range(Q):
            t = tipo(px[x, y], y, topo)
            if t and t in cores:
                if t == "cachecol":
                    faixa.append((x, y))
                px[x, y] = rampa(sum(px[x, y][:3]) / 3 * (1.12 if t == "cabelo" else 1), cores[t])
    h.so_manchas_grandes(antes, o, faixa)
    return o


FERREIRO = {"cabelo": [(118, 98, 88), (88, 70, 66), (62, 48, 50), (44, 33, 40), (30, 22, 32)],
            "casaco": [(176, 92, 74), (142, 68, 60), (106, 50, 50), (72, 36, 42), (46, 24, 34)],
            "cachecol": [(206, 178, 136), (174, 144, 106), (134, 106, 82), (94, 72, 62), (60, 44, 46)]}
COMERCIANTE = {"cabelo": [(92, 72, 84), (66, 50, 66), (48, 36, 52), (36, 26, 42), (26, 18, 32)],
               "casaco": [(134, 172, 112), (98, 138, 88), (68, 104, 72), (46, 74, 60), (30, 48, 46)],
               "cachecol": [(246, 222, 164), (226, 190, 122), (184, 144, 88), (132, 98, 68), (84, 60, 52)]}


def garrick(q, d, i, a):
    """Barba cheia e avental de couro."""
    topo, x0, x1 = h.achar_cabeca(q); o = vestir(q, topo, FERREIRO); meio = (x0 + x1 + 1) // 2; tons = FERREIRO["cabelo"]
    rosto.barba(o, q, d, [(134, 108, 92), (100, 78, 72), (70, 52, 54), (46, 34, 42)], "cheia")
    if d < 2:                                                        # avental: couro sobre a roupa clara e as calças
        for y in range(topo + 21, topo + 38):
            for x in range(meio - 5 + d * 2, meio + 6 + d):
                p = o.getpixel((x, y))
                if p[3] and sum(p[:3]) > 90:
                    e = abs(x - meio - d) / 6; k = (128, 84, 52) if e < .4 else (104, 66, 46) if e < .75 else (78, 48, 40)
                    if y == topo + 28:
                        k = (62, 38, 36)
                    o.putpixel((x, y), k + (255,))
    return o


def cecilia(q, d, i, a):
    """Cabelo escuro preso em um coque, com fita."""
    topo, x0, x1 = h.achar_cabeca(q); o = vestir(q, topo, COMERCIANTE); meio = (x0 + x1 + 1) // 2; tons = COMERCIANTE["cabelo"]
    cx, cy = ((meio, topo - 1), (meio - 4, topo), (x0 + 1, topo + 3), (meio - 3, topo + 2), (meio, topo + 3))[d]
    atras, px = Image.new("RGBA", o.size, (0, 0, 0, 0)), {}
    for y in range(-5, 6):
        for x in range(-5, 6):
            k = x * x + y * y * 1.15
            if k < 24:
                px[(cx + x, cy + y)] = LINHA if k > 15 else (tons[0 if x + y < -3 else 1 if x + y < 1 else 2] + (255,))
    for (x, y), k in px.items():
        if 0 <= x < Q and 0 <= y < Q:
            atras.putpixel((x, y), k)
    s = Image.new("RGBA", o.size, (0, 0, 0, 0))
    if d < 2:
        s.alpha_composite(atras); s.alpha_composite(o)
    else:
        s.alpha_composite(o); s.alpha_composite(atras)
        for x in range(-3, 4):
            s.putpixel((cx + x, cy + 4), (226, 190, 122, 255))
    if d < 2:                                                        # saia comprida no lugar das calças
        for y in range(topo + 32, topo + 43):
            for x in range(meio - 6, meio + 7 + d):
                p = s.getpixel((x, y))
                if p[3] and sum(p[:3]) > 90 and not (p[1] > p[0] and p[1] > p[2]):
                    s.putpixel((x, y), ((150, 92, 78) if (x - meio) % 4 else (112, 64, 62)) + (255,))
    return s


def vestida(q, cabelo, xale, vestido, iris=(108, 76, 60)):
    """Troca as cores da Morgana: cabelo, xale e vestido. Os olhos azuis são só dela."""
    o = q.copy(); px = o.load(); topo = q.getbbox()[1]
    tom4 = lambda v, lims, tons: next((k for lim, k in zip(lims, tons) if v > lim), tons[-1]) + (255,)
    for y in range(Q):
        for x in range(Q):
            r, g, b, al = px[x, y]
            if not al:
                continue
            hh, ss, vv = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255); v = (r + g + b) / 3
            if .68 < hh < .88 and ss > .24 and vv > .16 and y < topo + 30:
                px[x, y] = tom4(v, (112, 86, 62, 42), cabelo)
            elif .5 < hh < .68 and ss > .35 and y < topo + 18:
                px[x, y] = (iris if v > 96 else tuple(int(k * .62) for k in iris)) + (255,)
            elif g > r and g > b and y < topo + 32:
                px[x, y] = tom4(v, (78, 56, 36), xale)
            elif ss < .28 and 26 < v < 92 and y > topo + 15:
                px[x, y] = tom4(v, (66, 50, 38), vestido)
    return o


def dalva(q, d, i, a):
    """Cabelo branco, xale cor de areia e vestido azul-petróleo, com os olhos escuros."""
    return vestida(q, [(244, 238, 226), (214, 206, 200), (172, 162, 166), (122, 112, 124), (78, 70, 86)], [(214, 180, 136), (180, 142, 104), (132, 98, 78), (84, 60, 56)], [(78, 122, 126), (56, 94, 104), (40, 70, 84), (28, 48, 62)], (104, 138, 118))


CARPINTEIRO = {"cabelo": [(236, 200, 120), (206, 160, 84), (164, 118, 64), (116, 78, 52), (76, 50, 42)],
               "casaco": [(120, 146, 168), (88, 112, 140), (62, 82, 112), (44, 58, 86), (30, 38, 60)],
               "cachecol": [(196, 104, 74), (160, 76, 62), (120, 54, 52), (84, 38, 44), (54, 26, 36)]}
AGRICULTOR = {"cabelo": [(150, 104, 70), (118, 78, 56), (88, 56, 46), (62, 40, 40), (42, 28, 34)],
              "casaco": [(214, 176, 112), (180, 140, 84), (138, 102, 66), (98, 70, 54), (64, 46, 44)],
              "cachecol": [(142, 172, 104), (108, 140, 80), (76, 106, 66), (52, 76, 56), (34, 50, 44)]}
IDOSO = {"cabelo": [(238, 234, 226), (206, 200, 196), (166, 160, 164), (118, 112, 124), (78, 72, 86)],
         "casaco": [(128, 122, 122), (98, 92, 98), (70, 66, 76), (50, 46, 60), (34, 30, 44)],
         "cachecol": [(126, 72, 72), (100, 54, 60), (74, 40, 50), (54, 28, 42), (36, 20, 32)]}


def thorne(q, d, i, a):
    """Loiro, casaco azul-acinzentado, lápis atrás da orelha e avental claro."""
    topo, x0, x1 = h.achar_cabeca(q); o = vestir(q, topo, CARPINTEIRO); meio = (x0 + x1 + 1) // 2
    if d < 2:
        for y in range(topo + 23, topo + 40):
            for x in range(meio - 5 + d * 2, meio + 6 + d):
                p = o.getpixel((x, y))
                if p[3] and sum(p[:3]) > 90:
                    k = (206, 184, 144) if abs(x - meio - d) < 3 else (172, 146, 110)
                    o.putpixel((x, y), ((120, 92, 72) if y == topo + 30 else k) + (255,))
    if d in (1, 2):
        for k in range(4):
            o.putpixel((x0 + 5 + k, topo + 9 - k // 2), ((214, 92, 58) if k else (60, 40, 40)) + (255,))
    return o


def bento(q, d, i, a):
    """Chapéu de palha de aba larga e bigode."""
    topo, x0, x1 = h.achar_cabeca(q); o = vestir(q, topo, AGRICULTOR); meio = (x0 + x1 + 1) // 2; P = [(236, 204, 128), (208, 168, 88), (164, 122, 62), (112, 78, 48)]
    aba = 13 if d in (0, 4) else 12; cy = topo + 6
    for y in range(-9, 4):
        for x in range(-aba - 1, aba + 2):
            copa = (x / 8.4) ** 2 + ((y + 1) / 8.2) ** 2 if y < 0 else 9; ab = (x / (aba + .5)) ** 2 + ((y - .5) / 3) ** 2; e = min(copa, ab)
            if e < 1.12:
                k = LINHA[:3] if e > .93 else (74, 104, 74) if y in (-3, -2) and copa < .93 else P[0 if x < -3 and y < -3 else 3 if y > 1 else 2 if x > 4 else 1]
                if (x + y * 2) % 5 == 0 and k in P[:3]:
                    k = P[min(3, P.index(k) + 1)]
                o.putpixel((meio + x, cy + y), k + (255,))
    if d < 3:
        cx = meio + (0, 3, 6)[d]
        for x in range(-3, 4 if d < 2 else 2):
            o.putpixel((cx + x, topo + 14 + (abs(x) == 3)), AGRICULTOR["cabelo"][2] + (255,))
    return o


def ambrose(q, d, i, a):
    """Cabelo e barba brancos, casaco cinza."""
    topo, x0, x1 = h.achar_cabeca(q); o = vestir(q, topo, IDOSO); meio = (x0 + x1 + 1) // 2
    rosto.barba(o, q, d, [(244, 240, 232), (208, 202, 202), (160, 152, 164), (112, 104, 122)], "longa")
    return o


LOIRO = [(226, 206, 160), (192, 166, 120), (150, 124, 92), (106, 84, 70), (70, 54, 54)]
MARINHO = [(112, 128, 168), (82, 96, 138), (58, 68, 106), (42, 48, 80), (28, 32, 56)]
ROSA = [(204, 112, 120), (170, 80, 96), (128, 56, 78), (90, 40, 62), (58, 28, 48)]
PRETO = [(96, 78, 88), (70, 54, 66), (50, 38, 52), (36, 26, 42), (26, 18, 32)]
CASTANHO = [(148, 100, 72), (114, 74, 58), (84, 52, 46), (60, 38, 40), (40, 26, 34)]
GRISALHO = [(186, 176, 172), (150, 140, 142), (114, 104, 112), (80, 72, 84), (52, 46, 60)]
MORENA = [(222, 160, 118), (196, 130, 94), (158, 98, 76), (116, 70, 60)]
NEGRA = [(156, 100, 76), (128, 78, 62), (98, 58, 52), (70, 40, 42)]


def comprido(q, topo, cabelo, casaco, cachecol):
    """Troca as cores da protagonista: cabelo comprido, casaco e cachecol."""
    o = q.copy(); px = o.load(); fios = {k: cabelo[n] for n, k in enumerate(h.FIO)}
    for y in range(Q):
        for x in range(Q):
            r, g, b, al = px[x, y]
            if not al or r + g + b < 60:
                continue
            v = (r + g + b) / 3
            if (r, g, b) in fios:
                px[x, y] = fios[(r, g, b)] + (255,)
            elif y < topo + 9 and r > g * 1.2 and r - b > 26 and not (r > 235 and g > 185) or y < topo + 15 and r > g * 1.45 and r - b > 40 and not (r > 215 and g > 140):
                px[x, y] = rampa(v * 1.05, cabelo)
            elif g > r * 1.25 and b > r * 1.2:
                px[x, y] = rampa(v * 1.1, cachecol)
            elif y > topo + 14 and r > g * 1.35 and b > g * 1.05:
                px[x, y] = rampa(v * 1.15, casaco)
    return o


def pele(antes, o, topo, tons):
    """Tom de pele: rosto e mãos, reconhecidos na cor original."""
    for y in range(topo + 7, Q):
        if y > topo + 40:
            continue
        for x in range(Q):
            r, g, b, al = antes.getpixel((x, y))
            peito = topo + 19 < y and 27 < x - min(antes.getbbox()[0], 27) and abs(x - (antes.getbbox()[0] + antes.getbbox()[2]) // 2) < 6
            if al and not peito and r > 150 and 1.06 < r / max(1, g) < 1.95 and 22 < r - b < 140 and g > b - 4 and o.getpixel((x, y)) == (r, g, b, al):
                o.putpixel((x, y), tons[0 if g > 176 else 1 if g > 146 else 2 if g > 118 else 3] + (255,))
    return o


def eleanor(q, d, i, a):
    """Cabelo comprido castanho-claro, casaco azul-marinho e cachecol rosa-escuro."""
    return comprido(q, h.achar_cabeca(q)[0], LOIRO, MARINHO, ROSA)


JOVEM = (38, 44, 50, 56)                                             # fileiras retiradas: 45 px de altura


def rampas(claro):
    """Cinco tons a partir do mais claro, puxando para o roxo na sombra, como nos originais."""
    r, g, b = claro
    return [claro] + [(int(r * f + 6 * (1 - f)), int(g * f * (.92 + .08 * f)), int(b * f + 26 * (1 - f))) for f in (.78, .57, .40, .26)]


def pessoa(cabelo, casaco, cachecol, longo=False, tom=None, jovem=False, detalhe=None, barba=None):
    """Monta a receita de um morador a partir das cores."""
    casaco, cachecol = rampas(casaco), rampas(cachecol)

    def f(q, d, i, a):
        topo, x0, x1 = h.achar_cabeca(q); meio = (x0 + x1 + 1) // 2
        o = comprido(q, topo, cabelo, casaco, cachecol) if longo else vestir(q, topo, {"cabelo": cabelo, "casaco": casaco, "cachecol": cachecol})
        if tom:
            o = pele(q, o, topo, tom)
        if barba:
            rosto.barba(o, q, d, barba, "curta")
        if detalhe:
            detalhe(o, d, topo, x0, x1, meio)
        return lina.encurtar(o, meio, JOVEM) if jovem else o
    return f


def coque(tons, fita):
    def f(o, d, topo, x0, x1, meio):
        cx, cy = ((meio, topo - 1), (meio - 4, topo), (x0, topo + 4), (meio - 2, topo + 3), (meio, topo + 4))[d]
        for y in range(-5, 6):
            for x in range(-5, 6):
                k = x * x + y * y * 1.15; p = (cx + x, cy + y)
                if k < 22 and (d > 1 or not o.getpixel(p)[3] or o.getpixel(p)[:3] == LINHA[:3] and y < 2):
                    o.putpixel(p, LINHA if k > 14 else (tons[0 if x + y < -3 else 1 if x + y < 1 else 2] + (255,)))
    return f


def avental(o, d, topo, x0, x1, meio):
    """Avental branco da médica."""
    if d < 2:
        for y in range(topo + 22, topo + 41):
            for x in range(meio - 5 + d * 2, meio + 6 + d):
                p = o.getpixel((x, y))
                if p[3] and sum(p[:3]) > 90:
                    o.putpixel((x, y), ((236, 230, 216) if abs(x - meio - d) < 4 else (196, 188, 182) if y != topo + 29 else (120, 104, 108)) + (255,))


def boina(o, d, topo, x0, x1, meio):
    """Boina e bigode branco."""
    P = [(134, 112, 92), (104, 84, 74), (76, 60, 58)]; cy = topo + 4; lado = (0, 2, 3, 1, 0)[d]
    for y in range(-5, 5):
        for x in range(-12, 13):
            e = (x / 9.6) ** 2 + (y / 4.6) ** 2; aba = d < 3 and y in (3, 4) and -7 + lado * 2 < x < 7 + lado * 2
            if e < 1 or aba:
                o.putpixel((meio + x, cy + y), LINHA if e > .84 and not aba or y == 4 else (P[0 if x < -3 and y < 0 else 2 if y > 1 or x > 6 else 1] + (255,)))
    if d < 3:
        cx = meio + (0, 3, 6)[d]
        for x in range(-4, 5 if d < 2 else 2):
            for k in range(2):
                if abs(x) > k * 2 - 1 and sum(o.getpixel((cx + x, topo + 14 + k))[:3]) > 120 and o.getpixel((cx + x + (1 if d else 0), topo + 14 + k))[3]:
                    o.putpixel((cx + x, topo + 14 + k), IDOSO["cabelo"][1 if k else 0] + (255,))


def faixa(cor):
    """Faixa na testa, com ponta para trás."""
    def f(o, d, topo, x0, x1, meio):
        for x in range(x0 - 1, x1 + 2):
            for k in range(2):
                p = o.getpixel((x, topo + 6 + k))
                if p[3] and sum(p[:3]) > 110:
                    o.putpixel((x, topo + 6 + k), (cor if k == 0 else tuple(int(v * .7) for v in cor)) + (255,))
    return f


def maelis(q, d, i, a):
    """Avó doce: coque grisalho, vestido rosa-queimado e xale creme."""
    tons = [(232, 222, 214), (200, 188, 186), (160, 148, 154), (116, 104, 116), (76, 66, 82)]
    return vestida(q, tons, [(240, 224, 190), (212, 190, 154), (166, 140, 116), (106, 84, 78)], [(168, 96, 104), (136, 72, 86), (100, 52, 70), (66, 36, 54)])


def edith(q, d, i, a):
    """Cabelo grisalho-escuro, vestido marrom-oliva e xale vinho."""
    return vestida(q, GRISALHO, [(140, 66, 74), (110, 50, 62), (78, 36, 50), (50, 26, 40)], [(120, 112, 84), (94, 86, 68), (68, 62, 54), (46, 42, 42)])


NOVOS = {
    "marina": ("heroina", pessoa(CASTANHO, (150, 178, 166), (108, 156, 118), True, MORENA, detalhe=avental)),
    "orvell": ("heroi", pessoa(GRISALHO, (122, 146, 92), (190, 154, 92), barba=[(196, 186, 180), (160, 150, 150), (122, 112, 118), (84, 76, 88)])),
    "davi": ("heroi", pessoa(PRETO, (206, 162, 100), (86, 128, 158), False, NEGRA, barba=[(84, 60, 64), (62, 44, 52), (46, 32, 44), (32, 22, 36)])),
    "vessa": ("heroina", pessoa([(176, 84, 80), (140, 60, 64), (104, 44, 54), (72, 32, 44), (46, 22, 34)], (104, 112, 132), (224, 178, 92), True, detalhe=faixa((226, 190, 112)))),
    "maelis": ("morgana", maelis),
    "edith": ("morgana", edith),
    "sebastiao": ("heroi", pessoa(IDOSO["cabelo"], (150, 122, 98), (160, 88, 76), False, MORENA, detalhe=boina)),
    "rowan": ("heroi", pessoa(PRETO, (112, 104, 120), (196, 74, 66), jovem=True)),
    "livia": ("heroina", pessoa([(126, 84, 66), (98, 62, 54), (72, 46, 46), (52, 34, 40), (36, 24, 32)], (150, 156, 96), (228, 148, 86), True, jovem=True)),
    "nyra": ("heroina", pessoa(PRETO, (222, 150, 74), (94, 176, 172), True, NEGRA, True, faixa((94, 176, 172)))),
    "caio": ("heroi", pessoa(CASTANHO, (106, 158, 118), (236, 196, 96), False, MORENA, True)),
}


QUEM = {"garrick": ("heroi", garrick), "cecilia": ("heroi", cecilia), "dalva": ("morgana", dalva), "thorne": ("heroi", thorne), "bento": ("heroi", bento), "ambrose": ("heroi", ambrose), "eleanor": ("heroina", eleanor), **NOVOS}


IRIS = {"garrick": (122, 82, 50), "cecilia": (92, 132, 74), "thorne": (74, 124, 170), "bento": (120, 84, 48), "ambrose": (104, 132, 156), "eleanor": (84, 118, 160), "marina": (96, 60, 40),
        "orvell": (104, 128, 72), "davi": (92, 56, 38), "vessa": (74, 146, 128), "sebastiao": (108, 72, 48), "rowan": (112, 108, 132), "livia": (128, 88, 48), "nyra": (98, 60, 38), "caio": (110, 122, 62)}


def altura(nome):
    """Quanto a cabeça desce nos adolescentes."""
    return len(JOVEM) if nome in ("rowan", "livia", "nyra", "caio") else 0


def folha(nome):
    """Parado e andando, nas cinco direções desenhadas."""
    fonte, f = QUEM[nome]
    im = Image.open(f"{m.SAIDA}/{fonte}.png").convert("RGBA"); o = Image.new("RGBA", (Q * 8, Q * 10), (0, 0, 0, 0))
    for l in range(10):
        for i in range(8):
            c = (i * Q, l * Q, i * Q + Q, l * Q + Q); q = im.crop(c); s = f(q, l % 5, i, l // 5)
            if nome in IRIS:
                s = rosto.pintar_olhos(s, rosto.achar_olhos(q, l % 5), q, IRIS[nome], altura(nome))
            o.paste(s, c[:2])
    return o


def piscar(nome):
    """Quadros de olhos fechados. As que vêm da Morgana têm olhos próprios e não piscam."""
    fonte, _ = QUEM[nome]
    return rosto.piscar(folha(nome), Image.open(f"{m.SAIDA}/{fonte}.png").convert("RGBA"), altura(nome)) if nome in IRIS else None


if __name__ == "__main__":
    for n in QUEM:
        folha(n).save(f"{m.SAIDA}/{n}.png")
