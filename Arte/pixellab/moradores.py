"""Moradores do vilarejo, a partir dos quadros aprovados do herói e da Morgana.

Cada um tem cabelo, roupa e acabamentos próprios, trocados quadro a quadro com figurino.py.
Traço, altura e passo continuam os do PixelLab. Podem ser trocados por versões próprias
quando houver saldo.
"""
import colorsys
import math
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import figurino as f  # noqa: E402
import heroina as h  # noqa: E402
import lina  # noqa: E402
import rosto  # noqa: E402

Q, LINHA = m.Q, h.LINHA


JOVEM = (37, 41, 45, 50, 54, 58, 61)                                # fileiras retiradas nos adolescentes: 42 px de altura
CRIANCA = lina.FILEIRAS                                              # crianças: 40 px, como a Lina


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


def faixa(cor):
    """Faixa na testa, com ponta para trás."""
    def por(o, seg, d, topo, x0, x1, meio):
        for x in range(x0 - 1, x1 + 2):
            for k in range(2):
                p = o.getpixel((x, topo + 6 + k))
                if p[3] and sum(p[:3]) > 110:
                    o.putpixel((x, topo + 6 + k), (cor if k == 0 else tuple(int(v * .7) for v in cor)) + (255,))
    return por


C = f.rampas
PRETO = [(96, 78, 88), (70, 54, 66), (50, 38, 52), (36, 26, 42), (26, 18, 32)]
CASTANHO = [(156, 104, 72), (120, 77, 58), (88, 54, 46), (62, 39, 40), (40, 26, 34)]
CHOCOLATE = [(120, 80, 64), (93, 59, 52), (69, 44, 45), (50, 32, 38), (34, 22, 30)]
LOIRO = [(236, 206, 138), (206, 166, 98), (164, 124, 76), (116, 84, 62), (74, 54, 48)]
CLARO = [(226, 206, 160), (192, 166, 120), (150, 124, 92), (106, 84, 70), (70, 54, 54)]
GRISALHO = [(186, 176, 172), (150, 140, 142), (114, 104, 112), (80, 72, 84), (52, 46, 60)]
BRANCO = [(244, 240, 232), (212, 206, 204), (170, 162, 168), (120, 112, 126), (78, 72, 86)]
CARMIM = [(190, 84, 72), (150, 58, 58), (112, 42, 50), (78, 30, 42), (48, 22, 34)]
FERRO = [(130, 104, 90), (98, 76, 70), (70, 52, 54), (48, 35, 42), (32, 23, 32)]
PELE = [(252, 212, 178), (236, 178, 140), (206, 138, 108), (158, 98, 82)]
MORENA = [(224, 164, 122), (198, 134, 98), (160, 102, 78), (118, 72, 62)]
NEGRA = [(156, 100, 76), (128, 78, 62), (98, 58, 52), (70, 40, 42)]
LINHO, COURO = C((240, 228, 200)), C((160, 108, 66))


def avental(o, seg, topo, meio, d, cores, desde=20, ate=40, larg=6, alca=True):
    """Avental por cima da roupa, com alça no pescoço e amarrado atrás."""
    if d in (0, 1):
        for (x, y), k in seg.items():
            kk = y - topo; w = larg - 1.4 if kk < 27 else larg + (kk - 27) * .12; u = x - meio + .5 - (3 if d == 1 else 0)
            if desde <= kk < ate and (abs(u) < w or d == 1 and u >= w) and k not in ("manga", "mao", "pele") and not (k == "linha" and (seg.get((x + 1, y)) is None or seg.get((x - 1, y)) is None)):
                o.putpixel((x, y), cores[(0 if u < -w * .35 else 1 if u < w * .55 else 2) + (1 if kk == 29 or kk == ate - 1 or (kk > 31 and int(u * 2 + kk // 6) % 9 == 0) else 0)] + (255,))
        if alca:
            for kk in range(17, desde):
                for u in (-3, 3):
                    p = (int(meio + u + (2 if d == 1 else 0)), topo + kk)
                    if o.getpixel(p)[3]:
                        o.putpixel(p, cores[2] + (255,))
    else:                                                            # laço nas costas e na cintura
        for (x, y), k in seg.items():
            if y - topo in (28, 29) and k in ("tronco", "manga") and (d != 2 or x < meio) and not (d == 2 and k == "manga" and x > meio - 2):
                o.putpixel((x, y), cores[1 if y - topo == 28 else 3] + (255,))
        if d == 4:
            for i, j in ((-3, 30), (-2, 31), (-3, 32), (2, 30), (1, 31), (2, 32), (3, 33), (-1, 30), (0, 30)):
                o.putpixel((int(meio) + i, topo + j), cores[1] + (255,))


def tira(o, seg, topo, linhas, cores, partes=("tronco", "barra", "camisa", "couro", "calca", "ponta"), fivela=None, meio=0):
    """Cinto ou faixa na cintura."""
    for (x, y), k in seg.items():
        if y - topo in linhas and k in partes:
            o.putpixel((x, y), cores[min(4, (y - topo - linhas[0]) * 2 + (1 if x > meio + 4 else 0))] + (255,))
    if fivela:
        for i in (0, 1):
            for j in linhas:
                if seg.get((int(meio) + i, topo + j)):
                    o.putpixel((int(meio) + i, topo + j), fivela + (255,))


def suspensorio(o, seg, topo, meio, d, cores):
    for kk in range(19, 29):
        for u in {0: (-4, 4), 1: (0, 5), 2: (), 3: (-4 + (kk - 19) // 3, 3 - (kk - 19) // 3), 4: (-4 + (kk - 19) // 3, 4 - (kk - 19) // 3)}[d]:
            for e in (0, 1):
                p = (int(meio + u) + e, topo + kk)
                if seg.get(p) not in (None, "linha", "manga", "mao", "pele"):
                    o.putpixel(p, cores[1 + e] + (255,))


def poncho(o, seg, topo, meio, d, cores, barra):
    """Capa curta com franja, sobre os ombros."""
    for (x, y), k in seg.items():
        kk = y - topo; fim = 27 + (1 if (x * 3) % 5 < 2 else 0) - int(abs(x - meio) * .12)
        if 17 <= kk <= fim and k not in ("linha", "pele", "mao", "cabelo"):
            u = (x - meio) / 14; n = 0 if u < -.35 else 1 if u < .4 else 2
            o.putpixel((x, y), (barra[1] if kk in (22, 23) else barra[3] if kk == fim and x % 2 else cores[min(4, n + (1 if (x + kk) % 6 == 0 else 0))]) + (255,))


def bigode(o, d, topo, meio, cores):
    if d < 3:
        cx = int(meio) + (0, 3, 6)[d]
        for x in range(-4, 5 if d < 2 else 2):
            for k in range(2):
                p = (cx + x, topo + 14 + k)
                if abs(x) > k * 2 - 1 and sum(o.getpixel(p)[:3]) > 120 and o.getpixel((p[0] + (1 if d else 0), p[1]))[3]:
                    o.putpixel(p, cores[1 if k else 0] + (255,))


def boina(o, d, topo, meio):
    P = [(134, 112, 92), (104, 84, 74), (76, 60, 58)]; des = {0: ("....1100.....", "..110001112..", ".11000111112.", "1100011111122", "1111111112222", ".33333333333.", "..222222222.."), 2: ("...1100......", ".110001112...", "11000111112..", "110011111122.", "1111111122222", ".333333333333", "........22222")}
    m_ = des[2 if d in (1, 2) else 0]
    f.colar(o, {(int(meio) - 6 + (1 if d in (1, 2) else 0) + i, topo - 1 + j): (P + [(44, 34, 40)])[int(k)] for j, l in enumerate(m_) for i, k in enumerate(l) if k != "."})


def chapeu(o, d, topo, meio):
    """Chapéu de palha amassado, de aba torta."""
    P = [(236, 204, 128), (208, 168, 88), (164, 122, 62), (112, 78, 48), (84, 108, 74)]
    des = (".........1100...........", ".......11000111.........", "......1000111112........", "......1001111122........", ".....44444444444........", ".....444444444443.......", "..100000111111112222....", ".10000111111111112222231", "..3.1111111122222223331.", ".....33333333333333.....")
    f.colar(o, {(int(meio) - 12 + i, topo - 2 + j): P[int(k)] for j, l in enumerate(des) for i, k in enumerate(l[::-1] if d in (3, 4) else l) if k != "."})


def afinar(o, topo):
    """Deixa o contorno da cabeça com um pixel só: tira o preto que não encosta em nenhuma cor."""
    for _ in range(2):
        sobra = []
        for y in range(max(1, topo - 4), topo + 16):
            for x in range(1, Q - 1):
                p = o.getpixel((x, y))
                if p[3] and sum(p[:3]) < 50:
                    viz = [o.getpixel((x + i, y + j)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                    if any(not v[3] for v in viz) and not any(v[3] and sum(v[:3]) >= 50 for v in viz):
                        sobra.append((x, y))
        for p in sobra:
            o.putpixel(p, (0, 0, 0, 0))


def pessoa(cabelo, roupa, penteado=None, depois=None, barba=None, jovem=False, fitas=None):
    """Receita de um morador: cores do cabelo, roupa, penteado e acabamentos."""
    def montar(q, d, i, a):
        seg, topo, x0, x1 = f.partes(q, d); meio = (x0 + x1 + 1) / 2
        s = (.3 if not a else 1.0) * math.sin((i if a else 0) / 8 * 4 * math.pi - .9); v = -1.4 if a and d in (1, 2, 3) else 0
        o = h.pentear(f.vestir(q, seg, {**roupa, "cabelo": h.FIO}, topo, meio, d), q, d)
        if roupa.get("sobre"):
            roupa["sobre"](o, seg, topo, meio, d)
        if penteado:
            o = penteado(o, q, seg, d, s, v, topo, x0, x1) or o
        o = f.tingir(o, cabelo, fitas)
        if barba:
            rosto.barba(o, q, d, barba[1], barba[0])
        if depois:
            depois(o, seg, d, topo, x0, x1, meio)
        afinar(o, topo)
        return lina.encurtar(o, round(meio), jovem) if jovem else o
    return montar


COQUE = ("...0..1...", "..0112..1.", ".101121.2.", ".0112212..", "1011221233", ".112123233", ".21122323.", "..ff22ff..", "...3223...")


def coque(o, q, seg, d, s, v, topo, x0, x1):
    """Coque frouxo no alto, com pontas soltas."""
    meio = (x0 + x1 + 1) // 2; cx, cy = ((meio, topo - 1), (meio - 4, topo), (x0 + 1, topo + 3), (meio - 3, topo + 2), (meio, topo + 3))[d]
    px = {(cx - 5 + x, cy - 6 + y): (lina.FITA[0] if k == "f" else h.FIO[int(k)]) for y, l in enumerate(COQUE) for x, k in enumerate(l) if k != "."}
    f.colar(o, {p: c for p, c in px.items() if d > 1 or not o.getpixel(p)[3] or sum(o.getpixel(p)[:3]) < 60})


def contornar_cabeca(o, topo, ate):
    """Refaz o contorno da cabeça depois de mudar a silhueta."""
    novo = [(x, y) for y in range(max(0, topo - 2), topo + ate) for x in range(1, Q - 1) if not o.getpixel((x, y))[3] and any(o.getpixel((x + i, y + j))[3] and o.getpixel((x + i, y + j))[:3] != LINHA[:3] for i, j in ((1, 0), (-1, 0), (0, 1)) if 0 <= y + j < Q)]
    for p in novo:
        o.putpixel(p, LINHA)


TUFO = ("..00.", ".0011", "00112", "01122", ".1122", ".123.", "..2..")


def careca(o, q, seg, d, s, v, topo, x0, x1):
    """Crânio redondo à mostra, com cabelo ralo só dos lados e atrás."""
    cx = (x0 + x1) / 2 + (0, .5, .5, 0, 0)[d]; rx, cy, ry = (x1 - x0) / 2 + .4, topo + 9.6, 7.8

    def pele_(x, y):
        a, e = (x - cx) / rx, (y - cy) / ry; luz = -(a * .62 + e * .55) + .30 * (1 - a * a - e * e)
        return PELE[0 if luz > .42 else 1 if luz > -.12 else 2] + (255,)
    for y in range(topo - 2, topo + 14):
        for x in range(int(cx - rx - 5), int(cx + rx + 6)):
            k = seg.get((x, y)); dentro = ((x - cx) / rx) ** 2 + ((min(y, cy) - cy) / ry) ** 2 <= 1
            if y < cy:
                if k == "pele" and y > topo + 8 or k in ("rosto", "camisa") and sum(o.getpixel((x, y))[:3]) > 660:
                    continue
                if dentro:
                    if y < topo + 9 or k in (None, "cabelo", "rosto") or k == "linha" and x > cx + rx - 3:
                        o.putpixel((x, y), pele_(x, y))
                elif k is not None or o.getpixel((x, y))[3]:
                    o.putpixel((x, y), (0, 0, 0, 0))
            elif k == "linha" and d == 2 and y <= topo + 10 and x > cx + rx - 3.5 and seg.get((x + 1, y)):
                o.putpixel((x, y), pele_(x, y))
            elif k in ("cabelo", "rosto") and sum(o.getpixel((x, y))[:3]) < 660 and d < 3 and (abs(x - cx) < rx - 2.6 if d == 0 else x > cx - 1.5):
                o.putpixel((x, y), pele_(x, y))
    atras = {1: -2.5, 2: -1.0}.get(d)
    for y in range(topo + 6, topo + 15):                               # faixa de cabelo ralo
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            franja = topo + 8.2 + 1.1 * math.sin(x * 1.3) - (1.4 if d in (1, 2) and x < cx - 4 else 0)
            if y >= franja and abs(x - cx) <= rx + (.6 if y < topo + 12 else -.6) and (d > 2 or atras is not None and x < cx + atras - (y - topo - 8) * .15) and seg.get((x, y)) != "gola":
                n = 1 + (x - cx) / rx * .9 + (1 if (x * 2 + y // 3) % 5 == 0 else 0) + (1 if y > topo + 12 else 0); o.putpixel((x, y), h.FIO[max(0, min(3, int(n)))] + (255,))
    if d == 0:
        f.mascara(o, TUFO, int(cx - rx - 2), topo + 7); f.mascara(o, TUFO, int(cx + rx - 2), topo + 7, True)
        for x in (-5, -4, -3, 3, 4, 5):                                # sobrancelhas grossas
            o.putpixel((int(cx + x), topo + 9 + (abs(x) == 5)), h.FIO[0] + (255,))
    elif d < 3:
        for x in ((1, 2, 5, 6) if d == 1 else (4, 5, 6)):
            o.putpixel((int(cx + x), topo + 9), h.FIO[0] + (255,))
    contornar_cabeca(o, topo, 15)


def _rosto_calvo(o, seg, d, topo, x0, x1, meio):
    """Refaz a frente do rosto: sem a franja do desenho original, sobrava uma mancha preta no lugar do nariz."""
    if d not in (1, 2):
        return
    fim = {10: x1 - 1, 11: x1 - 1, 12: x1 - 1, 13: x1 - 2} if d == 1 else {10: x1 - 1, 11: x1, 12: x1, 13: x1 - 2}
    for dy, ate in fim.items():
        y = topo + dy
        for x in range(int(meio) + 3, x1 + 5):
            p = o.getpixel((x, y))
            if x > ate:
                o.putpixel((x, y), (0, 0, 0, 0))
            elif not p[3] or sum(p[:3]) < 60:
                o.putpixel((x, y), PELE[2 if dy > 11 and x > ate - 1 or dy == 13 else 1] + (255,))
    for y in range(topo + 14, topo + 20):                              # gola vermelha que vazava na frente da barba
        for x in range(int(meio) + 2, x1 + 5):
            p = o.getpixel((x, y))
            if d == 2 and p[3] and p[0] > p[2] + 30:
                o.putpixel((x, y), (160, 152, 164, 255) if x < x1 - 1 else (0, 0, 0, 0))
    contornar_cabeca(o, topo, 19)


def trancado(o, q, seg, d, s, v, topo, x0, x1):
    """Trança única, jogada sobre o ombro."""
    r = f.solto(o, q, d, s * .5, v * .5, topo, x0, x1, 9)
    x = (x1 - 2, x0 + 2, x0 + 3, x0 + 3, (x0 + x1) // 2 - 2)[d]; lina.cabelo(r, lina.TRANCA + ("..1..", "..2.."), x, topo + 13, s * 1.4 + v, (.8, -.6, -1, -.6, 0)[d], d == 0); return r


def puffs(o, q, seg, d, s, v, topo, x0, x1):
    """Dois pompons crespos."""
    P = ("..1.11...", ".1101121.", "110112122", "101121223", "112122233", ".21223233", "..223333.", "...333...")
    for lado in (((-1, 1), (-1,), (-1,), (-1, 1), (-1, 1))[d]):
        x = x0 - 4 if lado < 0 else x1 - 3; f.mascara(o, P, x + (2 if d in (1, 2) else 0), topo - 3 + (1 if d == 2 else 0), lado > 0)


def _marina(o, seg, topo, meio, d):
    avental(o, seg, topo, meio, d, LINHO, 21, 41, 5)


def _jonas(o, seg, topo, meio, d):
    avental(o, seg, topo, meio, d, LINHO, 27, 41, 5.6, False)


def _nyra(o, seg, topo, meio, d):
    tira(o, seg, topo, (27, 28, 29), C((94, 190, 184)), meio=meio)


def _davi(o, seg, topo, meio, d):
    tira(o, seg, topo, (29, 30), COURO, fivela=(226, 190, 110), meio=meio)


def _garrick(o, seg, topo, meio, d):
    avental(o, seg, topo, meio, d, C((146, 96, 60)), 20, 42, 6.4)


def _cecilia(o, seg, topo, meio, d):
    avental(o, seg, topo, meio, d, LINHO, 28, 39, 5.5, False)


def _caio(o, seg, topo, meio, d):
    suspensorio(o, seg, topo, meio, d, C((120, 78, 56)))


def _sebastiao(o, seg, topo, meio, d):
    suspensorio(o, seg, topo, meio, d, C((104, 74, 62)))


def _bento(o, seg, topo, meio, d):
    """Macacão: peito fechado e alças com botão."""
    J = C((104, 134, 164))
    if d in (0, 1):
        for (x, y), k in seg.items():
            kk = y - topo; u = x - meio + .5 - (2 if d == 1 else 0)
            if 22 <= kk < 31 and abs(u) < 5.4 and k not in ("manga", "mao", "linha"):
                o.putpixel((x, y), J[2 if kk == 22 or abs(u) > 4.4 else 1 if u < 2 else 2] + (255,))
        for u in (-4, 3):
            p = (int(meio + u + (2 if d == 1 else 0)), topo + 23)
            if seg.get(p):
                o.putpixel(p, (236, 206, 120, 255))
    suspensorio(o, seg, topo, meio, d, J)


def _livia(o, seg, topo, meio, d):
    avental(o, seg, topo, meio, d, C((232, 214, 190)), 27, 40, 5, False)


def _vessa(o, seg, topo, meio, d):
    poncho(o, seg, topo, meio, d, C((232, 178, 92)), C((178, 78, 66)))


def _thorne(o, seg, topo, meio, d):
    tira(o, seg, topo, (28, 29), COURO, fivela=(214, 206, 190), meio=meio)


def _orvell(o, seg, topo, meio, d):
    tira(o, seg, topo, (27, 28), C((206, 178, 120)), meio=meio)
    for i, (dx, k) in enumerate(((-5, 30), (-4, 31), (-5, 32), (4, 30), (5, 31), (4, 32))):     # raminhos presos no cordão
        p = (int(meio) + dx, topo + k)
        if d in (0, 4) and seg.get(p):
            o.putpixel(p, ((112, 160, 84) if i % 2 else (166, 200, 110)) + (255,))


def _lapis(o, seg, d, topo, x0, x1, meio):
    if d in (1, 2):
        for k in range(4):
            o.putpixel((x0 + 5 + k, topo + 9 - k // 2), ((236, 188, 92) if k else (60, 40, 40)) + (255,))


BRIM = C((92, 86, 104))
RECEITAS = {
    # braços à mostra e avental grosso de couro
    "garrick": pessoa(FERRO, {"decote": True, "manga": C((150, 74, 62)), "curta": 21, "tronco": C((150, 74, 62)), "gola": "tronco", "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "barra": BRIM, "calca": BRIM, "bota": C((90, 66, 60)), "pele": PELE, "calca_na_barra": True, "sobre": _garrick},
                      lambda o, q, seg, d, s, v, topo, x0, x1: f.curto(o, topo), barba=("cheia", [(134, 108, 92), (100, 78, 72), (70, 52, 54), (46, 34, 42)])),
    # vestido verde de mangas claras, avental de feira e coque
    "cecilia": pessoa(PRETO, {"decote": True, "manga": LINHO, "tronco": C((124, 168, 104)), "barra": "tronco", "gola": "tronco", "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "calca": "tronco", "bota": C((126, 74, 62)), "pele": PELE, "vestido": True, "sobre": _cecilia}, coque, fitas=((226, 190, 122), (184, 144, 88))),
    # camisa xadrez, calça e cinto de ferramentas
    "thorne": pessoa(LOIRO, {"decote": True, "manga": C((186, 86, 70)), "curta": 27, "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": C((134, 108, 86)), "calca": "barra", "bota": C((104, 74, 60)), "pele": PELE, "calca_na_barra": True, "estampa": {"manga": f.xadrez}, "sobre": _thorne},
                     lambda o, q, seg, d, s, v, topo, x0, x1: f.rabo(o, q, d, s, v, topo, x0, x1, 8, 4, 10, (110, 74, 58)), _lapis),
    # macacão de brim e chapéu de palha torto
    "bento": pessoa(CASTANHO, {"decote": True, "manga": C((232, 214, 176)), "curta": 27, "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": C((104, 134, 164)), "calca": "barra", "bota": C((110, 82, 62)), "pele": PELE, "calca_na_barra": True, "sobre": _bento}, None,
                    lambda o, seg, d, topo, x0, x1, meio: (bigode(o, d, topo, meio, CASTANHO[1:]), chapeu(o, d, topo, meio))),
    # casaco comprido de sempre, agora com a cabeça quase sem cabelo
    "ambrose": pessoa(BRANCO, {"manga": C((112, 104, 108)), "tronco": "manga", "barra": "manga", "gola": C((122, 62, 66)), "ponta": "gola", "calca": C((92, 82, 82)), "bota": C((80, 58, 58)), "pele": PELE}, careca, _rosto_calvo, ("longa", [(244, 240, 232), (208, 202, 202), (160, 152, 164), (112, 104, 122)])),
    # colete azul, blusa clara, saia longa e cabelo solto
    "eleanor": pessoa(CLARO, {"decote": True, "manga": LINHO, "tronco": C((96, 112, 156)), "barra": C((92, 74, 104)), "gola": LINHO, "ponta": "tronco", "camisa": LINHO, "couro": "tronco", "calca": "barra", "bota": C((84, 60, 60)), "pele": PELE, "vestido": True}, lambda o, q, seg, d, s, v, topo, x0, x1: f.solto(o, q, d, s, v, topo, x0, x1, 17)),
    # vestido verde-água, jaleco e rabo de cavalo
    "marina": pessoa(CHOCOLATE, {"decote": True, "manga": C((132, 184, 172)), "tronco": "manga", "barra": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "calca": "manga", "bota": C((104, 72, 62)), "pele": MORENA, "vestido": True, "sobre": _marina}, lambda o, q, seg, d, s, v, topo, x0, x1: f.rabo(o, q, d, s, v, topo, x0, x1, 15, 7, 6, (206, 92, 84))),
    # túnica comprida com cordão de ervas e cabelo grisalho preso
    "orvell": pessoa(GRISALHO, {"manga": C((130, 150, 96)), "tronco": "manga", "barra": "manga", "gola": C((206, 178, 120)), "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "calca": "barra", "bota": C((112, 86, 62)), "pele": PELE, "vestido": True, "sobre": _orvell}, lambda o, q, seg, d, s, v, topo, x0, x1: f.rabo(o, q, d, s, v, topo, x0, x1, 14, 5, 11, (120, 90, 60)), barba=("curta", [(196, 186, 180), (160, 150, 150), (122, 112, 118), (84, 76, 88)])),
    # estalajadeiro: camisa arregaçada, colete vinho, pano de prato no avental e bigode
    "jonas": pessoa(CHOCOLATE, {"decote": True, "manga": C((236, 226, 202)), "curta": 24, "tronco": C((136, 66, 74)), "gola": "manga", "ponta": "tronco", "camisa": "manga", "couro": "tronco", "barra": C((104, 92, 88)), "calca": "barra", "bota": C((86, 62, 58)), "pele": MORENA, "calca_na_barra": True, "sobre": _jonas}, lambda o, q, seg, d, s, v, topo, x0, x1: f.curto(o, topo), lambda o, seg, d, topo, x0, x1, meio: bigode(o, d, topo, meio, CHOCOLATE[1:])),
    # colete de couro, camisa dobrada e cabelo crespo
    "davi": pessoa(PRETO, {"decote": True, "manga": C((236, 224, 196)), "curta": 26, "tronco": C((168, 116, 74)), "gola": "manga", "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "barra": C((96, 112, 100)), "calca": "barra", "bota": C((120, 82, 58)), "pele": NEGRA, "calca_na_barra": True, "sobre": _davi}, lambda o, q, seg, d, s, v, topo, x0, x1: f.cachos(o, seg, topo, 3, 1), barba=("curta", [(84, 60, 64), (62, 44, 52), (46, 32, 44), (32, 22, 36)])),
    # poncho de viagem e trança única
    "vessa": pessoa(CARMIM, {"manga": C((104, 112, 132)), "tronco": "manga", "gola": C((178, 78, 66)), "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "barra": C((104, 88, 82)), "calca": "barra", "bota": C((134, 92, 62)), "pele": PELE, "calca_na_barra": True, "sobre": _vessa}, trancado, fitas=((236, 200, 120), (190, 144, 84))),
    # camisa branca, suspensório e boina
    "sebastiao": pessoa(BRANCO, {"decote": True, "manga": C((232, 226, 212)), "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": C((132, 108, 88)), "calca": "barra", "bota": C((92, 66, 58)), "pele": MORENA, "calca_na_barra": True, "sobre": _sebastiao}, lambda o, q, seg, d, s, v, topo, x0, x1: f.curto(o, topo), lambda o, seg, d, topo, x0, x1, meio: (bigode(o, d, topo, meio, BRANCO), boina(o, d, topo, meio))),
    # colete escuro sem manga e cabelo espetado
    "rowan": pessoa(PRETO, {"decote": True, "manga": C((190, 72, 64)), "curta": 22, "tronco": C((92, 84, 102)), "gola": "manga", "ponta": "tronco", "camisa": "manga", "couro": "tronco", "barra": C((88, 78, 82)), "calca": "barra", "bota": C((70, 54, 60)), "pele": PELE, "calca_na_barra": True}, lambda o, q, seg, d, s, v, topo, x0, x1: f.espetado(o, topo, x0, x1, d), jovem=JOVEM),
    # vestido oliva, avental curto e chanel com fita
    "livia": pessoa(CHOCOLATE, {"decote": True, "manga": C((160, 164, 108)), "tronco": "manga", "barra": "manga", "gola": LINHO, "ponta": "manga", "camisa": "manga", "couro": "manga", "calca": "manga", "bota": C((118, 78, 62)), "pele": PELE, "vestido": True, "sobre": _livia}, lambda o, q, seg, d, s, v, topo, x0, x1: f.solto(o, q, d, s * .5, v * .4, topo, x0, x1, 10), faixa((228, 128, 82)), jovem=JOVEM),
    # túnica laranja com faixa e dois pompons
    "nyra": pessoa(PRETO, {"decote": True, "manga": C((230, 154, 74)), "curta": 25, "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": "manga", "calca": C((112, 76, 66)), "bota": C((104, 70, 58)), "pele": NEGRA, "sobre": _nyra}, puffs, jovem=JOVEM),
    # camisa listrada, suspensório e cabelo cacheado
    "caio": pessoa(CASTANHO, {"decote": True, "manga": C((226, 220, 200)), "curta": 24, "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": C((104, 126, 98)), "calca": "barra", "bota": C((122, 82, 58)), "pele": MORENA, "calca_na_barra": True, "estampa": {"manga": f.listras}, "sobre": _caio}, lambda o, q, seg, d, s, v, topo, x0, x1: f.cachos(o, seg, topo, 4, 1), jovem=JOVEM),
}


def lacos(o, q, seg, d, s, v, topo, x0, x1):
    """Marias-chiquinhas curtas, presas com laço."""
    M = (".12.", "0113", "0123", "1123", ".123", ".12.", "..2.")
    for lado in {0: (-1, 1), 1: (-1,), 2: (-1,), 3: (-1, 1), 4: (-1, 1)}[d]:
        x = (x0 - 3 if lado < 0 else x1 - 1) + (1 if d in (1, 2) else 0); r = {}
        for j, l in enumerate(M):
            for i, k in enumerate(l[::-1] if lado > 0 else l):
                if k != ".":
                    r[(x + i + round((s * 1.2 + v) * (j / 6) ** 1.5), topo + 8 + j)] = h.FIO[int(k)]
        f.colar(o, r)
        for i, j in ((0, 0), (1, 0), (2, 0), (1, 1)):
            o.putpixel((x + (0 if lado > 0 else 1) + i, topo + 7 + j), lina.FITA[0 if j == 0 else 1] + (255,))


# crianças: do tamanho da Lina
RECEITAS.update({
    # filha da Marina: marias-chiquinhas e vestido amarelo
    "clara": pessoa(CHOCOLATE, {"decote": True, "manga": C((244, 232, 200)), "tronco": C((232, 184, 92)), "barra": "tronco", "gola": "manga", "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "calca": "tronco", "bota": C((150, 86, 72)), "pele": MORENA, "vestido": True, "estampa": {"tronco": f.pontos}}, lacos, jovem=CRIANCA, fitas=((214, 92, 84), (158, 60, 66))),
    # filho da Marina: camiseta listrada e cabelo arrepiado
    "miguel": pessoa(CHOCOLATE, {"decote": True, "manga": C((112, 164, 176)), "curta": 23, "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": C((156, 120, 88)), "calca": "barra", "bota": C((128, 84, 62)), "pele": MORENA, "calca_na_barra": True, "estampa": {"manga": f.listras}}, lambda o, q, seg, d, s, v, topo, x0, x1: f.espetado(o, topo, x0, x1, d), jovem=CRIANCA),
    # filha da Eleanor: cabelo comprido e vestido azul com gola
    "wren": pessoa(CLARO, {"decote": True, "manga": C((104, 118, 164)), "tronco": "manga", "barra": "manga", "gola": LINHO, "ponta": "manga", "camisa": "manga", "couro": "manga", "calca": "manga", "bota": C((92, 66, 64)), "pele": PELE, "vestido": True}, lambda o, q, seg, d, s, v, topo, x0, x1: f.solto(o, q, d, s * .7, v * .6, topo, x0, x1, 15), faixa((206, 92, 96)), jovem=CRIANCA),
    # filho do Bento: macacão igual ao do pai
    "tomas": pessoa(CASTANHO, {"decote": True, "manga": C((206, 108, 76)), "curta": 25, "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": C((104, 134, 164)), "calca": "barra", "bota": C((118, 86, 64)), "pele": PELE, "calca_na_barra": True, "sobre": _bento}, lambda o, q, seg, d, s, v, topo, x0, x1: f.curto(o, topo), jovem=CRIANCA),
})


RECEITAS.update({
    # esposa do Garrick, mãe do Rowan: tecelã, trança preta e vestido vinho
    "hazel": pessoa(PRETO, {"decote": True, "manga": C((224, 206, 178)), "tronco": C((150, 72, 84)), "barra": "tronco", "gola": "manga", "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "calca": "tronco", "bota": C((92, 64, 60)), "pele": PELE, "vestido": True}, trancado, fitas=((214, 176, 108), (160, 120, 74))),
    # esposa do Bento, mãe do Tomás: coque, vestido coral e avental de cozinha
    "rosa": pessoa(CHOCOLATE, {"decote": True, "manga": C((228, 138, 108)), "curta": 26, "tronco": "manga", "barra": "manga", "gola": LINHO, "ponta": "manga", "camisa": "manga", "couro": "manga", "calca": "manga", "bota": C((120, 80, 62)), "pele": PELE, "vestido": True, "sobre": _marina}, coque, fitas=((206, 92, 84), (150, 60, 64))),
    # marido da Marina, pai da Clara e do Miguel: pescador
    "otavio": pessoa(PRETO, {"decote": True, "manga": C((226, 222, 204)), "curta": 25, "tronco": C((92, 122, 128)), "gola": "manga", "ponta": "tronco", "camisa": "manga", "couro": "tronco", "barra": C((112, 104, 84)), "calca": "barra", "bota": C((78, 84, 88)), "pele": MORENA, "calca_na_barra": True, "estampa": {"manga": f.listras}, "sobre": _davi}, lambda o, q, seg, d, s, v, topo, x0, x1: f.curto(o, topo), barba=("curta", [(96, 74, 72), (70, 52, 56), (50, 36, 46), (34, 24, 36)])),
    # filha do Sebastião, irmã do Bento, mãe do Caio: costureira, cabelo na altura do ombro
    "teresa": pessoa(CASTANHO, {"decote": True, "manga": C((112, 158, 152)), "tronco": "manga", "barra": C((86, 92, 122)), "gola": LINHO, "ponta": "manga", "camisa": "manga", "couro": "manga", "calca": "barra", "bota": C((110, 74, 62)), "pele": MORENA, "vestido": True, "sobre": _livia}, lambda o, q, seg, d, s, v, topo, x0, x1: f.solto(o, q, d, s * .7, v * .6, topo, x0, x1, 13)),
    # filha da Maelis, mãe da Nyra: moleira, cachos presos por um lenço
    "ysla": pessoa(PRETO, {"decote": True, "manga": C((236, 226, 204)), "curta": 26, "tronco": C((142, 128, 176)), "barra": "tronco", "gola": "manga", "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "calca": "tronco", "bota": C((116, 82, 66)), "pele": NEGRA, "vestido": True, "sobre": _cecilia}, lambda o, q, seg, d, s, v, topo, x0, x1: f.cachos(o, seg, topo, 5, 1, 9), faixa((224, 160, 92))),
    # antiga guardiã dos registros: túnica escura e cabelo branco preso
    "naevra": pessoa(BRANCO, {"manga": C((92, 116, 108)), "tronco": "manga", "barra": "manga", "gola": C((206, 190, 158)), "ponta": "gola", "camisa": "manga", "couro": "manga", "calca": "manga", "bota": C((74, 60, 62)), "pele": MORENA, "vestido": True}, lambda o, q, seg, d, s, v, topo, x0, x1: f.rabo(o, q, d, s, v, topo, x0, x1, 17, 5, 11, (150, 60, 72))),
})


def preso(o, q, d, topo, cabelo, xale, vestido, atras):
    """Tira o cabelo comprido da Morgana: sobra o da cabeça, e o xale e o vestido aparecem por baixo."""
    bb = q.getbbox(); meio = (bb[0] + bb[2]) / 2; fios = set(cabelo); r = o.copy()
    for y in range(topo + 11, topo + 36):
        for x in range(Q):
            p = o.getpixel((x, y)); k = y - topo
            if not p[3]:
                continue
            corpo = {0: 5 + (k - 16) * .75 if k < 24 else 10.5, 1: 9, 2: 6.5, 3: 9, 4: 6 + (k - 16) * .75 if k < 23 else 10.5}[d]; dentro = abs(x - meio + (1.5 if d in (1, 2) else 0)) < corpo and k > 15
            u = (x - meio + (1.5 if d == 2 else 0)) / 9.5; barra = 11.4 + 4.6 * max(0, 1 - u * u) ** .6 + (x * 5 % 3 == 0)      # nuca arredondada, com pontas desiguais
            if p[:3] in fios and k > (barra if d > 1 else 11.5 + (x % 2) if abs(x - meio) > 6.5 else 15):
                borda = 24 - abs(x - meio) * .22 + (x % 3 == 0); prega = (x * 2 + k // 4) % 7 == 0
                r.putpixel((x, y), ((xale if k < borda else vestido)[min(3, (1 if x < meio + 1 + k % 3 else 2) + (1 if prega or borda - 1.2 < k < borda else 0) - (1 if k < 18 and x < meio - 2 else 0))] + (255,)) if dentro else (0, 0, 0, 0))
            elif sum(p[:3]) < 110 and not dentro and 13 < k < 30:
                r.putpixel((x, y), (0, 0, 0, 0))
    lim = r.copy()
    for y in range(topo + 8, topo + 37):                               # contorno novo onde o cabelo saiu
        for x in range(1, Q - 1):
            if not lim.getpixel((x, y))[3] and any(lim.getpixel((x + i, y + j))[3] and sum(lim.getpixel((x + i, y + j))[:3]) > 110 for i, j in ((1, 0), (-1, 0), (0, -1), (0, 1))):
                r.putpixel((x, y), LINHA)
    atras(r, d, topo, meio)
    falta = {(x, y) for y in range(Q) for x in range(Q) if r.getpixel((x, y))[3]}
    while falta:                                                       # restos soltos em volta do corpo
        fila, grupo = [falta.pop()], []
        while fila:
            x, y = fila.pop(); grupo.append((x, y))
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + i, y + j) in falta:
                    falta.discard((x + i, y + j)); fila.append((x + i, y + j))
        if len(grupo) < 60:
            for p in grupo:
                r.putpixel(p, (0, 0, 0, 0))
    return r


def maelis(q, d, i, a):
    """Cabelo grisalho em coque baixo, vestido rosa-queimado de bolinhas e avental."""
    tons = [(232, 222, 214), (200, 188, 186), (160, 148, 154), (116, 104, 116), (76, 66, 82)]; xale = [(240, 224, 190), (212, 190, 154), (166, 140, 116), (106, 84, 78)]; vest = [(186, 106, 112), (152, 82, 94), (112, 58, 76), (72, 38, 56)]
    B = (".0112.", "001123", "011223", "112233", ".2333.")
    N = ("..kkkkk..", ".k01112k.", "k0011223k", "k0112123k", "k1121233k", "k1212334k", ".k23343k.", "..kkkkk..")     # coque de costas, na nuca

    def atras(r, d, topo, meio):
        x = (None, meio - 10, meio - 11, meio - 7, meio - 3)[d]
        if d > 2:
            f.colar(r, {(int(meio) - (4 if d == 4 else 7) + k, topo + 9 + j): LINHA[:3] if c == "k" else tons[int(c)] for j, l in enumerate(N) for k, c in enumerate(l) if c != "."})
        elif x is not None:
            f.colar(r, {(int(x) + k, topo + 9 + j): tons[int(c)] for j, l in enumerate(B) for k, c in enumerate(l) if c != "."})
        for y in range(topo + 26, topo + 46):
            for x in range(Q):
                p = r.getpixel((x, y))
                if p[:3] in vest[:3] and (x * 2 + y * 3) % 11 == 0:
                    r.putpixel((x, y), (228, 164, 160, 255))
                if d < 2 and p[:3] in vest and abs(x - meio + .5 - d) < 5 and y > topo + 29:
                    r.putpixel((x, y), LINHO[1 if x < meio + 2 else 2] + (255,))
    return preso(vestida(q, tons, xale, vest), q, d, q.getbbox()[1], tons, xale, vest, atras)


def edith(q, d, i, a):
    """Lenço de pano amarrado embaixo do queixo, vestido marrom-oliva e xale escuro."""
    xale = [(116, 94, 84), (90, 72, 70), (64, 50, 56), (42, 32, 42)]; vest = [(140, 130, 96), (110, 100, 78), (80, 72, 62), (52, 46, 46)]; P = [(206, 104, 96), (172, 74, 76), (134, 52, 64), (96, 36, 52), (66, 26, 42)]
    topo = q.getbbox()[1]

    def atras(r, d, topo, meio):
        linha = [x for y in range(topo + 4, topo + 8) for x in range(Q) if r.getpixel((x, y))[3]]; cx = (min(linha) + max(linha)) / 2; rx, cy, ry = 9.2, topo + 8.6, 8.4
        fim = 15 if d < 3 else 16; fx, fr = {0: (cx, 5.9), 1: (cx + 2.4, 5.6), 2: (cx + 6, 5.4)}.get(d, (0, 0))

        def na_cara(x, y):                                             # o rosto original fica intacto
            return d < 3 and ((x - fx) / fr) ** 2 + ((y - topo - 11.3) / 5.0) ** 2 < 1 or d in (1, 2) and x > fx and y > topo + 7
        for y in range(topo - 1, topo + 22):
            for x in range(int(cx - 15), int(cx + 16)):
                k = y - topo; u = (x - cx) / rx; p = r.getpixel((x, y))
                if d == 1 and k <= 14 and x > fx + fr + .5:
                    r.putpixel((x, y), (0, 0, 0, 0)); continue
                if na_cara(x, y):
                    continue
                if k <= 8.6:
                    dentro = u * u + ((y - cy) / ry) ** 2 <= 1
                elif d > 2:                                            # atrás, o pano desce em ponta
                    dentro = abs(x - cx) < 9 - max(0, k - 11) * (1.15 if k > 13 else .35)
                else:                                                  # dos lados do rosto, até o queixo
                    dentro = k <= fim and (abs(x - cx) < 8.8 - max(0, k - 10) * .75 if d == 0 else cx - 8.8 + max(0, k - 11) * .6 < x < fx)
                if dentro:
                    n = 1.1 + u * 1.0 + (k / 15) * .7; dobra = (math.atan2(k - 15, x - cx + (4 if d in (1, 2) else 0)) * 5 if d < 3 else (x - cx) * .55 + k * .12) % 2; n += .8 if dobra < .4 else -.3 if .9 < dobra < 1.4 else 0
                    if d < 3 and any(na_cara(x + g, y + e) for g in (-1, 0, 1) for e in (0, 1)):   # barra em volta do rosto
                        n = .2 if u < .3 else 1
                    elif 2 < k < 12 and (x * 3 + y * 5) % 17 == 0:
                        n = 0                                          # pintinhas claras
                    r.putpixel((x, y), P[max(0, min(4, int(n)))] + (255,))
                elif p[3] and (k <= 13 or k <= 16 and p[:3] in GRISALHO):
                    r.putpixel((x, y), (0, 0, 0, 0))
                elif d > 2 and k > 12 and abs(x - cx) < 10 - max(0, k - 12) * 1.15 and p[3]:
                    r.putpixel((x, y), P[4] + (255,))                    # sombra da ponta sobre o xale
        if d < 3:
            qx = int(cx) + (0, 3, 5)[d]                                    # nó e duas pontas
            for i_, l in enumerate(("..11..", ".0112.", ".1123.", "11.123", "12..23", "2...3.")):
                for g, k in enumerate(l):
                    if k != ".":
                        r.putpixel((qx - 3 + g, topo + 15 + i_), P[int(k)] + (255,))
        contornar_cabeca(r, topo, fim)
    return preso(vestida(q, GRISALHO, xale, vest), q, d, topo, GRISALHO, xale, vest, atras)


def eleanor(q, d, i, a):
    return RECEITAS["eleanor"](q, d, i, a)


QUEM = {**{n: ("heroi", r) for n, r in RECEITAS.items()}, "dalva": ("morgana", dalva), "maelis": ("morgana", maelis), "edith": ("morgana", edith)}
IRIS = {"hazel": (96, 120, 92), "rosa": (112, 74, 46), "otavio": (92, 58, 40), "teresa": (110, 122, 62), "ysla": (104, 66, 40), "naevra": (128, 138, 150), "clara": (96, 60, 40), "miguel": (96, 60, 40), "wren": (84, 118, 160), "tomas": (120, 84, 48), "jonas": (104, 78, 46), "garrick": (122, 82, 50), "cecilia": (92, 132, 74), "thorne": (74, 124, 170), "bento": (120, 84, 48), "ambrose": (104, 132, 156), "eleanor": (84, 118, 160), "marina": (96, 60, 40),
        "orvell": (104, 128, 72), "davi": (92, 56, 38), "vessa": (74, 146, 128), "sebastiao": (108, 72, 48), "rowan": (112, 108, 132), "livia": (128, 88, 48), "nyra": (98, 60, 38), "caio": (110, 122, 62)}


def fileiras(nome):
    """Linhas do corpo retiradas em quem é mais baixo."""
    return JOVEM if nome in ("rowan", "livia", "nyra", "caio") else CRIANCA if nome in ("clara", "miguel", "wren", "tomas") else ()


def altura(nome):
    return len(fileiras(nome))


def folha(nome):
    """Parado e andando, nas cinco direções desenhadas."""
    fonte, receita = QUEM[nome]
    im = Image.open(f"{m.SAIDA}/{fonte}.png").convert("RGBA"); o = Image.new("RGBA", (Q * 8, Q * 10), (0, 0, 0, 0))
    for l in range(10):
        for i in range(8):
            c = (i * Q, l * Q, i * Q + Q, l * Q + Q); q = im.crop(c); s = receita(q, l % 5, i, l // 5)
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
