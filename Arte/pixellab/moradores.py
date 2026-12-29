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


def sem_frasco(q, vestido):
    """De lado, o frasco roxo da Morgana saía da barriga. É dela, e não dos moradores."""
    o = q.copy(); topo = q.getbbox()[1]; beira = lambda k: max((x for x in range(Q) if q.getpixel((x, topo + k))[3]), default=0)
    if any(b > r + 24 and max(r, g, b) > 90 and x >= beira(22) - 1 for x in range(Q) for r, g, b, a in (q.getpixel((x, topo + 28)), q.getpixel((x, topo + 29))) if a):
        frente = q.getbbox()[0] + (q.getbbox()[2] - q.getbbox()[0]) * .55 // 1      # só na frente do corpo: atrás, o roxo é cabelo
        lim = max(beira(22), beira(35))
        for y in range(topo + 23, topo + 34):
            for x in range(Q):
                r, g, b, a = q.getpixel((x, y))
                if a and x > lim:
                    o.putpixel((x, y), (0, 0, 0, 0))
                elif a and x > frente and b > r + 24 and max(r, g, b) > 90:
                    o.putpixel((x, y), (52, 50, 60, 255))                # o tom do vestido no desenho-base
            if o.getpixel((lim, y))[3]:
                o.putpixel((lim, y), LINHA)
    return o


def vestida(q, cabelo, xale, vestido, iris=(108, 76, 60), d=None):
    """Troca as cores da Morgana: cabelo, xale e vestido. Os olhos azuis são só dela."""
    q = sem_frasco(q, vestido) if d == 2 else q
    o = q.copy(); px = o.load(); topo = q.getbbox()[1]; pe = q.getbbox()[3] - 4      # dali para baixo é bota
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
            elif ss < .28 and 26 < v < 92 and topo + 15 < y < pe:
                px[x, y] = tom4(v, (66, 50, 38), vestido)
    return o


def dalva(q, d, i, a):
    """Cabelo branco, xale cor de areia e vestido azul-petróleo, com os olhos escuros."""
    tons = [(244, 238, 226), (214, 206, 200), (172, 162, 166), (122, 112, 124), (78, 70, 86)]
    return mechas_nas_costas(vestida(q, tons, [(214, 180, 136), (180, 142, 104), (132, 98, 78), (84, 60, 56)], [(78, 122, 126), (56, 94, 104), (40, 70, 84), (28, 48, 62)], (104, 138, 118), d), q, d, tons, ONDAS_DALVA)


def mechas_nas_costas(o, q, d, tons, mechas, ate=99):
    """De costas, o cabelo da Morgana trocado de cor virava uma mancha lisa: aqui ganha mechas, dentro da mesma silhueta."""
    if d < 3:
        return o
    meio_tom = lambda i, k: tuple(int(a * k + b * (1 - k)) for a, b in zip(tons[i], tons[i + 1])); luz = [tons[0], tons[1], meio_tom(1, .45), meio_tom(2, .75), tons[2]]
    bb = q.getbbox(); topo, ax, fios = bb[1], (bb[0] + bb[2]) // 2, set(tons); _, frente = f.tecer(d, mechas, vol=1.6, alto=.6, nuca=0, brilho=(4.4, 8))
    for (x, y), n in frente.items():
        p = (x + ax, y + topo)
        if 0 < y < ate and 0 <= p[0] < Q and 0 <= p[1] < Q and o.getpixel(p)[:3] in fios:
            o.putpixel(p, luz[max(n, 1 if y > 13 else 0)] + (255,))
    return o


ONDAS_DALVA = f.anel(80, 280, 9, 34, 8, larg=5.4, var=3, abre=3.4, onda=.9, fase=.6, ponta=.4)
NUCA_MAELIS = f.anel(80, 280, 8, 17, 5, var=.8, vira=0)


def faixa(cor):
    """Faixa na testa, com ponta para trás."""
    def por(o, seg, d, topo, x0, x1, meio):
        for x in range(x0 - 4, x1 + 5):
            u = (x - meio) / 9; cai = round((1.4 if d < 3 else -1.2) * (1 - u * u)); y = topo + 5 + cai + (d > 2) * 2
            for k in range(2):
                p = o.getpixel((x, y + k))
                if p[3] and p[:3] != LINHA[:3]:
                    o.putpixel((x, y + k), tuple(int(v * ((1, .72)[k] - (.14 if u > .55 else 0))) for v in cor) + (255,))
    return por


C = f.rampas
PRETO = [(116, 102, 108), (78, 65, 72), (51, 41, 49), (34, 26, 37), (22, 16, 27)]
CASTANHO = [(178, 122, 82), (128, 81, 59), (88, 54, 46), (57, 35, 39), (36, 23, 32)]
CHOCOLATE = [(150, 102, 78), (106, 67, 56), (70, 44, 45), (47, 30, 37), (30, 19, 28)]
LOIRO = [(236, 206, 138), (206, 166, 98), (164, 124, 76), (116, 84, 62), (74, 54, 48)]
CLARO = [(226, 206, 160), (192, 166, 120), (150, 124, 92), (106, 84, 70), (70, 54, 54)]
GRISALHO = [(186, 176, 172), (150, 140, 142), (114, 104, 112), (80, 72, 84), (52, 46, 60)]
BRANCO = [(244, 240, 232), (212, 206, 204), (170, 162, 168), (120, 112, 126), (78, 72, 86)]
NEVE = [(250, 246, 240), (228, 223, 220), (194, 187, 191), (146, 137, 148), (92, 84, 98)]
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


def chapeu(o, d, topo, meio, P=None):
    """Chapéu de palha amassado, de aba torta. P: outras cores, para um de feltro."""
    P = P or [(236, 204, 128), (208, 168, 88), (164, 122, 62), (112, 78, 48), (84, 108, 74)]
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
        o = f.vestir(q, seg, {**roupa, "cabelo": h.FIO}, topo, meio, d)
        if roupa.get("decote") and d == 1:
            sem_ponta(o, seg, topo)
        o = o if isinstance(penteado, str) else h.pentear(o, q, d)
        if roupa.get("sobre"):
            roupa["sobre"](o, seg, topo, meio, d)
            if d == 1:
                aparar(o, topo)
        if isinstance(penteado, str):
            o = arrumar(penteado, o, q, seg, d, s, v, topo, x0, x1, roupa.get("pele", PELE))
        elif penteado:
            o = penteado(o, q, seg, d, s, v, topo, x0, x1) or o
        o = f.tingir(o, cabelo, fitas)
        if barba:
            rosto.barba(o, q, d, barba[1], barba[0])
        if depois:
            depois(o, seg, d, topo, x0, x1, meio)
        afinar(o, topo)
        return lina.encurtar(o, round(meio), jovem) if jovem else o
    return montar


def aparar(o, topo):
    """O avental cobre o braço de lá, mas herdava os dentes do contorno dele."""
    beira = {y: max((x for x in range(Q) if o.getpixel((x, y))[3]), default=0) for y in range(topo + 16, topo + 42)}
    for y in range(topo + 20, topo + 38):
        lim = sorted(beira[y + j] for j in range(-4, 5))[4]; borda = [o.getpixel((x, y))[:3] for x in range(lim, beira[y] + 1)]
        if 0 < beira[y] - lim < 4 and not any(r > 150 and r > g * 1.2 and g > b for r, g, b in borda):
            for x in range(lim + 1, beira[y] + 1):
                o.putpixel((x, y), (0, 0, 0, 0))
            o.putpixel((lim, y), LINHA)


def sem_ponta(o, seg, topo):
    """Quem não usa cachecol não pode ter a ponta dele saindo para fora do corpo."""
    beira = {y: max((x for (x, w), k in seg.items() if w == y and k != "linha"), default=0) for y in range(topo + 14, topo + 44)}
    braco = {(x + i, y + j) for (x, y), k in seg.items() if k in ("mao", "manga") for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)}
    for y in range(topo + 22, topo + 37):
        lim = max(beira[y - 6], beira[y + 6])
        fora = [x for (x, w) in seg if w == y and x > lim + 1 and (x, y) not in braco]
        for x in fora:
            seg.pop((x, y)); o.putpixel((x, y), (0, 0, 0, 0))
        if fora and (lim + 1, y) in seg:
            seg[lim + 1, y] = "linha"; o.putpixel((lim + 1, y), LINHA)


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


# ------------------------------------------------------------------ o cabelo de cada um
M_, A_ = f.mecha, f.anel


def coque_alto(o, d, s, v, topo, ax):
    """Coque cheio no alto da cabeça, enrolado para um lado, com duas pontas que escapam."""
    x, y = ((0, -2), (-3, -1), (-5, 0), (-3, 1), (0, 1))[d]; x += ax; y += topo
    R = ("...122...", ".1101233.", "110012233", "101122334", "112112334", ".22222343", "..33344..")
    px = {(x - 4 + i, y - 5 + j): int(k) for j, l in enumerate(R) for i, k in enumerate(l) if k != "."}; f.fio(px, x + 4, y - 6, 3, 1, 1.5, tom=2); f.fio(px, x - 4, y - 1, 4, 1.2, -1.6, tom=2)
    o = f.soltar(o, px, d < 2)
    for i in range(-2, 3):
        p = (x + i, y + 2)
        if d > 1 or o.getpixel(p)[:3] in (LINHA[:3], h.FIO[4]):
            o.putpixel(p, lina.FITA[0 if i < 1 else 1] + (255,))
    return o


def coque_baixo(o, d, s, v, topo, ax):
    """Coque frouxo na nuca, meio desfeito."""
    x, y = ((7, 12), (-8, 11), (-9, 10), (-4, 12), (0, 12))[d]; x += ax; y += topo
    R = (("..1122..", ".1012233", "11012123", "12101223", "12211234", ".2322334", "..33344.") if d > 2 else (".1122.", "110123", "101223", "112234", "121234", ".2334."))
    px = {(x - len(R[0]) // 2 + i, y - 3 + j): int(k) for j, l in enumerate(R) for i, k in enumerate(l) if k != "."}
    f.fio(px, x + (2 if d > 2 else -1), y + 3, 5, 1.6, .6, tom=2.4, balanco=s + v * .5); f.fio(px, x - 3, y + 2, 4, 1.2, -1, tom=2, balanco=s + v * .5); o = f.soltar(o, px, d < 2)
    if d > 2:
        for i in range(-2, 2):
            o.putpixel((x + i, y - 4), lina.FITA[0 if i < 1 else 1] + (255,))
    return o


def tranca_no_ombro(lado, comeco=13, grossa=True):
    """Trança única sobre um ombro. lado: -1 à esquerda do desenho, 1 à direita."""
    des = lina.TRANCA + ("..1..", "..2..") if grossa else lina.TRANCA_FINA + (".12.", ".2..")

    def por(o, d, s, v, topo, ax):
        if lado < 0:
            x, inc = (ax - 9, ax - 6, ax - 5, ax - 6, ax - 7)[d], (-.6, -.6, -1, -.6, -.4)[d]
        else:
            x, inc = (ax + 3, ax + 3, ax - 6, ax - 4, ax + 1)[d], (.8, .4, -1, -.6, .4)[d]
        if lado > 0 and d in (1, 2):                                   # cai do ombro de lá para a frente do peito
            lina.cabelo(o, lina.TRANCA_FINA, ax + (3, 2)[d - 1], topo + comeco + 1, s + v * .6, -.4); return o
        lina.cabelo(o, des, x, topo + comeco, s * 1.4 + v, inc, lado > 0); return o
    return por


def pompons(o, d, s, v, topo, ax):
    """Dois pompons crespos, um mais alto que o outro."""
    px = {}
    for lado, sobe in ((-1, 0), (1, 1)):
        if d in (1, 2) and lado > 0:
            continue
        bola = f.crespa(d, 4.9, 4.4, 0, 0, semente=9 + lado, onda=.9, ate=6, cara=False); x = ax + ((9 if lado > 0 else -9) if d in (0, 3, 4) else -7 if d == 1 else -4) + (1 if d == 3 else 0)
        px.update({(x + i + round(s * .4 + v * .3), topo + sobe - 1 + j): min(4, n + (1 if lado > 0 else 0)) for (i, j), n in bola.items()})
    o = f.soltar(o, px, d < 2)
    return o


def maria_chiquinha(o, d, s, v, topo, ax):
    """Marias-chiquinhas curtas e cheias, viradas para fora, presas com fita."""
    px, nos = {}, []
    for lado in {0: (-1, 1), 1: (-1,), 2: (-1,), 3: (-1, 1), 4: (-1, 1)}[d]:
        x, y = ax + ({0: -9, 1: -8, 2: -8, 3: -8, 4: -9}[d] if lado < 0 else {0: 9, 3: 8, 4: 8}[d]), topo + 8 + (lado > 0); b = s * 1.3 + v
        f.fio(px, x, y, 9, 4.6, lado * 1.8, lado * 1.3, tom=2 + (lado > 0) * .6, balanco=b); f.fio(px, x + lado * 1.6, y + 1, 6, 2.6, lado * 2.4, lado, tom=2.4, balanco=b); nos.append((x, y - 1))
    o = f.soltar(o, px)
    for x, y in nos:
        for i, j in ((-1, 0), (0, 0), (1, 0), (0, 1)):
            o.putpixel((x + i, y + j), lina.FITA[0 if j == 0 and i < 1 else 1] + (255,))
    return o


def rabo(alt, larg, alto, fita, dx=0):
    return lambda o, d, s, v, topo, ax: f.rabo(o, None, d, s, v, topo, ax - 7 + dx, ax + 7 + dx, alt, larg, alto, fita)


def lenco_ysla(o, d, s, v, topo, ax):
    """Lenço largo amarrado na frente; o crespo transborda por cima e por trás."""
    P = [(238, 180, 108), (214, 146, 78), (170, 102, 62), (122, 66, 54)]; E, D_ = {0: (-8, 8), 1: (-8, 7), 2: (-8, 6), 3: (-8, 7), 4: (-8, 7)}[d]
    for x in range(E, D_ + 1):
        u = (x - E) / (D_ - E); cai = round(1.6 * (1 - (2 * u - 1) ** 2)) * (1 if d < 3 else -1) + (2 if d == 2 and u < .4 else 0)
        for j in range(4):
            p = (ax + x, topo + 4 + cai + j)
            if o.getpixel(p)[3]:
                o.putpixel(p, P[(0 if j == 0 and u < .6 else 1 if j < 2 else 2) + (1 if u > .72 else 0) if j < 3 or u > .1 else 2] + (255,))
    nx = ax + (3, 6, 6, 0, 0)[d]
    if d < 3:
        for i, j, k in ((0, 2, 1), (1, 2, 2), (-1, 1, 0), (-2, 0, 0), (-1, 0, 1), (2, 1, 1), (3, 0, 1), (2, 0, 0), (0, 3, 3), (1, 3, 3)):
            o.putpixel((nx + i, topo + 2 + j), P[k] + (255,))
    return o


# mechas: a forma do cabelo. O resto são ajustes do crânio: vol (largura), alto (altura), polo (de onde saem os fios).
PENTES = {
    # ferreiro: curto, jogado para trás, com entradas
    "garrick": dict(mechas=A_(95, 265, 7, 13.6, 5, var=1.7, ponta=.6) + f.camada(4, 8.8, 14, 4, 5.8) + [M_(-84, 13.5, 4.6), M_(84, 13.5, 4.6)] + [M_(-60, 11, 5, vira=-6), M_(-32, 9, 5, sobe=.6, vira=-10, cima=.5), M_(-4, 9.2, 5.2, sobe=1.2, vira=14, cima=1), M_(26, 9, 5, sobe=.6, vira=14, cima=.6), M_(58, 11, 5, vira=8)], alto=.4, nuca=11, brilho=(3, 6)),
    # taverneira: coque alto, franja aberta e dois fios compridos junto do rosto
    "cecilia": dict(mechas=A_(95, 265, 8, 15, 3, var=.8) + [M_(-86, 13, 5), M_(86, 13, 5), M_(-70, 18, 2.8, 1, cima=.8, ponta=.7), M_(72, 17, 2.8, 1, cima=.8, ponta=.7), M_(-14, 10.6, 5.4, vira=-46, cima=1.2), M_(10, 10.2, 5.2, vira=44, cima=1), M_(-44, 10.6, 4.6, vira=-24), M_(46, 10.8, 4.6, vira=24)], polo=(0, 1), extra=coque_alto),
    # carpinteiro: loiro na altura da orelha, franja jogada, toco de rabo
    "thorne": dict(mechas=A_(95, 265, 7, 15.4, 6, var=1.8, abre=.8, ponta=.6) + f.camada(8, 10, 18, 4, 5.8) + [M_(-84, 16.4, 4.6, 1.4, ponta=.6), M_(84, 15.6, 4.6, 1.6, ponta=.6), M_(-60, 13.4, 4.4, .8, vira=-10, cima=.5, ponta=.6), M_(-40, 11, 4.6, vira=16, cima=.6, ponta=.6), M_(-14, 12.4, 5, vira=24, cima=1.2, ponta=.65), M_(16, 11, 4.6, vira=26, cima=.9, ponta=.6), M_(44, 12.8, 4.6, .8, vira=18, cima=.6, ponta=.6)], polo=(-2.5, .5), vol=.4, solta=1.1, extra=rabo(8, 4, 11, (110, 74, 58))),
    # sob o chapéu: ondas curtas que viram para fora na nuca
    "bento": dict(mechas=A_(95, 265, 7, 16.5, 4, var=1, abre=1.4, ponta=.6) + [M_(-86, 14.6, 4.6, 1.2, ponta=.6), M_(86, 14.2, 4.6, 1.2, ponta=.6)] + A_(-66, 66, 5, 10, 7, var=.9)),
    # professora: comprido e liso, risca de lado, franja em cortina
    "eleanor": dict(mechas=f.afinar(A_(95, 265, 7, 27, 3, var=2.4, larg=5.8, ponta=.5), 8, 2.8, 176) + f.camada(15, 14.5, 8, 3, 5.6) + [M_(-88, 20.5, 4.6, .4, cima=.6, ponta=.55), M_(88, 19, 4.4, .4, cima=.6, ponta=.55), M_(-70, 17, 3.4, .6, cima=.9, ponta=.65), M_(-26, 12, 5.4, vira=-46, cima=1.4), M_(2, 11.4, 5.4, vira=48, cima=1.2), M_(34, 12.4, 5, vira=36, cima=.9), M_(-52, 12.5, 4.6, vira=-24, cima=.8)], polo=(-2.6, .6)),
    # médica: franja longa de lado e rabo alto e cheio
    "marina": dict(mechas=A_(95, 265, 8, 14.6, 8, var=.7) + [M_(-86, 13.4, 5), M_(86, 13.4, 5), M_(76, 17, 2.8, 1, cima=.9, ponta=.7), M_(34, 11.4, 5.2, vira=-40, cima=.8), M_(6, 11.6, 5.6, vira=-46, cima=1.2), M_(-26, 12, 5.2, vira=-40, cima=1), M_(56, 10.6, 4.6, vira=18)], polo=(3, .6), extra=rabo(16, 7.4, 5, (206, 92, 84))),
    # herborista: penteado para trás, testa alta, rabo baixo e comprido
    "orvell": dict(mechas=A_(95, 265, 8, 16, 5, var=.8) + [M_(-84, 14.5, 4.8, .6), M_(84, 14.5, 4.8, .6), M_(-56, 10, 4.6, vira=-12), M_(-34, 7.6, 4.2, vira=-16, cima=.3), M_(-12, 7.2, 4.4, sobe=.8, cima=.6), M_(12, 6.6, 4.4, sobe=1, cima=.5), M_(36, 7.6, 4.2, vira=14, cima=.2), M_(60, 10, 4.6, vira=10)], alto=.2, brilho=(2.4, 5), extra=rabo(15, 5, 12, (120, 90, 60))),
    # estalajadeiro: risca de lado, bem penteado, costeleta
    "jonas": dict(mechas=A_(95, 265, 8, 13, 7, var=1, ponta=.5) + f.camada(9, 8.6, 30, 3, 6.4) + [M_(-84, 13.8, 4.4), M_(84, 13.8, 4.4), M_(-60, 10.8, 4.6, vira=-10), M_(-40, 9, 4.2, vira=-14, cima=.3), M_(-19, 9.4, 5, vira=36, cima=1.3, sobe=2, ponta=.6), M_(4, 10.2, 4.8, vira=32, cima=1, sobe=.8, ponta=.6), M_(34, 11.2, 4.8, vira=26, cima=.7, ponta=.6)], polo=(-4.4, 1.6), risca=True, nuca=11, solta=1.1, brilho=(3.6, 7)),
    # pedreiro: crespo alto, mais baixo dos lados
    "davi": dict(crespo=dict(rx=9.4, ry=8.6, cy=5.4, cx=.4, testa=7.4, semente=4, ate=13)),
    # viajante: franjão de lado, volumoso e desarrumado, trança sobre o ombro
    "vessa": dict(mechas=A_(95, 265, 8, 17, 9, var=1.6, abre=.8) + [M_(-86, 18, 5.2, 1.8, ponta=.6, cima=.4), M_(86, 16.6, 5, 1.6, ponta=.6), M_(44, 13, 5.2, vira=26, cima=.8), M_(20, 11.6, 5.6, vira=-38, cima=1.3), M_(-10, 12.2, 5.6, vira=-44, cima=1.1), M_(-44, 14, 5, .8, vira=-28, cima=.8)], polo=(3, .6), vol=.8, alto=.5, extra=tranca_no_ombro(1)),
    # sob a boina: branco, fofo dos lados
    "sebastiao": dict(mechas=A_(95, 265, 7, 15.4, 5, var=1.2, abre=.8, ponta=.6) + [M_(-86, 14, 4.6, 1.8, sobe=.6, ponta=.6), M_(86, 13.4, 4.6, 1.8, sobe=.6, ponta=.6), M_(-66, 12.2, 4, 1), M_(68, 11.8, 4, 1)] + A_(-50, 50, 4, 8.6, 7, var=.8), vol=-.7, alto=-.8),
    # aprendiz: espetado para cima e para trás
    "rowan": dict(mechas=A_(95, 265, 6, 13.8, 5, var=2, abre=1, ponta=.65) + f.camada(3, 9.6, 22, 4, 5.4, abre=1) + [M_(-86, 14, 4.6, .8, ponta=.6), M_(86, 13.6, 4.6, .8, ponta=.6)] + A_(-62, 62, 5, 11, 13, var=1.3, larg=4.6, ponta=.65) + f.ESPETOS, vol=-.3, brilho=(3.6, 6.6), nuca=11),
    # ajudante da taverna: chanel reto, franja cheia e fita
    "livia": dict(mechas=A_(95, 265, 8, 17.6, 3, var=1, ponta=.4) + f.camada(12, 12.4, 10, 3, 5.6) + [M_(-86, 17.4, 4.8, .4, ponta=.45, cima=.4), M_(86, 16.8, 4.8, .4, ponta=.45, cima=.4), M_(-68, 15.8, 3.4, -.4, ponta=.5, cima=.5), M_(70, 15.4, 3.4, -.4, ponta=.5, cima=.5)] + A_(-58, 58, 5, 10.4, 6, var=.9, larg=4.8, ponta=.45), junta=.18),
    # moleira mirim: risca no meio, esticado, dois pompons
    "nyra": dict(mechas=A_(95, 265, 8, 14.4, 6, var=.4, ponta=.25) + [M_(-84, 12.6, 5), M_(84, 12.6, 5), M_(-12, 8.4, 5.4, vira=-52, cima=.8), M_(12, 8.2, 5.4, vira=52, cima=.7), M_(-50, 9.6, 5, vira=-20), M_(50, 9.6, 5, vira=20)], polo=(0, 3), risca=True, extra=pompons, brilho=(4, 6.8)),
    # ondas largas e cheias, caindo na testa
    "caio": dict(mechas=A_(95, 265, 7, 15.4, 11, var=1.6, abre=.9, larg=5.4, onda=.8, ponta=.6) + f.camada(7, 9.6, 20, 4, 5.4, onda=.6) + [M_(-84, 14.4, 5, 1, onda=.8, fase=1, ponta=.6), M_(84, 13.6, 5, 1, onda=.8, fase=3, ponta=.6), M_(-58, 12.2, 4.8, .6, vira=-12, onda=.8, fase=2, cima=.5, ponta=.6), M_(-32, 10, 5, vira=16, onda=.9, fase=.6, cima=.9, ponta=.65), M_(-4, 11.4, 5.2, vira=-14, onda=.9, fase=2.4, cima=1.3, ponta=.65), M_(26, 9.8, 5, vira=14, onda=.9, fase=4, cima=1, ponta=.65), M_(54, 12, 4.8, .5, vira=12, onda=.8, fase=5.4, cima=.7, ponta=.6), M_(-50, 5.2, 4.4, .4, sobe=1.8, vira=-30, ponta=.7, cima=1.6)], polo=(1.8, -.6), vol=.1, alto=.4, solta=1),
    # marias-chiquinhas e franja curtinha
    "clara": dict(mechas=A_(95, 265, 8, 14.6, 4, var=.5, ponta=.3) + [M_(-84, 12.8, 5), M_(84, 12.8, 5), M_(-46, 10.4, 5, ponta=.3), M_(-16, 9.8, 5.4, vira=-8, ponta=.35, cima=.5), M_(14, 10.4, 5.4, vira=8, ponta=.35, cima=.7), M_(46, 10.2, 5, ponta=.3)], polo=(0, 0), extra=maria_chiquinha),
    # recém-acordado: topete torto e redemoinho atrás
    "miguel": dict(mechas=A_(95, 265, 6, 13.2, 9, var=1.8, abre=.5, ponta=.65) + f.camada(6, 9, 24, 4, 5.2, abre=.4) + [M_(-86, 13, 4.4, .5, ponta=.65), M_(86, 12.2, 4.4, .5, ponta=.65), M_(-58, 11.4, 4.4, vira=-8, ponta=.6), M_(-32, 9.6, 4.8, vira=-18, cima=.6, ponta=.65), M_(-4, 11, 4.8, vira=-22, cima=1, ponta=.65), M_(24, 9.4, 4.6, vira=-14, cima=.8, ponta=.65), M_(52, 11, 4.6, vira=14, ponta=.6)] + [M_(-172, 6.4, 4, 1.2, sobe=3.2, vira=24, ponta=.75, cima=1.6), M_(150, 6, 4, 1.4, sobe=2.6, vira=-20, ponta=.75, cima=1.6), M_(-70, 5, 3.8, .6, sobe=2.4, vira=-24, ponta=.75, cima=1.8)], polo=(1.5, -2), vol=-.5, solta=.9, nuca=11),
    # menina de cabelo comprido, franja reta e mechas na frente do ombro
    "wren": dict(mechas=f.afinar(A_(95, 265, 7, 24, 12, var=2, larg=5.6, ponta=.5), 7, 2.6, 186) + f.camada(10, 13.5, 8, 3, 5.4) + [M_(-88, 19, 4.4, .4, cima=.5, ponta=.55), M_(88, 18, 4.4, .4, cima=.5, ponta=.55), M_(-70, 15.4, 3.2, .2, ponta=.5, cima=.8), M_(70, 15, 3.2, .2, ponta=.5, cima=.8)] + A_(-56, 56, 5, 10.4, 9, var=1, larg=4.8, ponta=.5), vol=-.2),
    # cortado em casa, com a tigela
    "tomas": dict(mechas=A_(95, 265, 7, 12.6, 9, var=1.6, ponta=.6) + f.camada(2, 8.4, 18, 4, 5.4) + [M_(-84, 12.4, 4.4, ponta=.6), M_(84, 12, 4.4, ponta=.6), M_(-62, 10.8, 4.6, vira=10, ponta=.6), M_(-38, 9.4, 4.8, vira=18, cima=.4, ponta=.6), M_(-12, 10.8, 5, vira=22, cima=.9, ponta=.65), M_(16, 9.2, 4.8, vira=20, cima=.6, ponta=.6), M_(46, 10.6, 4.6, vira=12, ponta=.6), M_(-160, 5.4, 3.4, 1, sobe=2.6, vira=26, ponta=.8, cima=2)], polo=(-1.6, -1), vol=-.7, nuca=11),
    # tecelã: risca no meio, liso e colado, trança grossa do outro lado
    "hazel": dict(mechas=A_(95, 265, 8, 16, 2, var=.7) + [M_(-86, 15.4, 5, .6), M_(86, 15, 5, .6), M_(-12, 13, 5.6, vira=-62, cima=1.2), M_(12, 12.6, 5.6, vira=62, cima=1), M_(-48, 13, 5, vira=-26, cima=.5), M_(48, 13, 5, vira=26, cima=.4)], polo=(0, 2.5), brilho=(5, 8), risca=True, extra=tranca_no_ombro(-1, 14)),
    # cozinheira: coque desfeito na nuca, franja leve e fios soltos
    "rosa": dict(mechas=A_(95, 265, 8, 14.8, 11, var=.8) + [M_(-84, 14, 5, .6), M_(84, 14, 5, .6), M_(-72, 17, 2.6, 1.6, cima=.8, ponta=.7, onda=.6), M_(-36, 11.8, 5.2, vira=-26, cima=.7), M_(-10, 11, 5.4, vira=-30, cima=1), M_(18, 11.2, 5.4, vira=34, cima=1.2), M_(48, 12.4, 4.8, vira=24, cima=.7)], polo=(.8, .8), vol=.4, alto=.3, extra=coque_baixo),
    # pescador: molhado para trás, comprido na nuca, bico na testa
    "otavio": dict(mechas=A_(95, 265, 7, 17, 13, var=2.4, abre=.8, ponta=.7, larg=4.8) + f.camada(5, 11.4, 14, 4, 5.4) + [M_(-84, 15.2, 4.4, .8, ponta=.65), M_(84, 14.6, 4.4, .8, ponta=.65), M_(-56, 10.6, 5, vira=-6), M_(-28, 8.8, 5, sobe=.5), M_(0, 9.4, 4.8, cima=.6), M_(28, 8.8, 5, sobe=.5), M_(56, 10.8, 5, vira=6)], alto=.1, junta=.2, brilho=(3, 6.4)),
    # costureira: ondas largas até o ombro, risca de lado
    "teresa": dict(mechas=A_(95, 265, 7, 20.6, 7, var=1.8, abre=.7, onda=.9, larg=5.6, ponta=.55) + f.camada(9, 12.6, 14, 3, 5.6, onda=.7) + [M_(-88, 19.6, 5, 1.3, onda=1, fase=.6, cima=.5, ponta=.55), M_(88, 18.4, 4.8, 1.2, onda=1, fase=3, cima=.5, ponta=.55), M_(-66, 15.4, 3.8, .6, onda=.7, fase=1.6, cima=.9, ponta=.55), M_(66, 14.8, 3.8, .6, onda=.7, fase=4, cima=.9, ponta=.55), M_(26, 12, 5.4, vira=36, cima=1), M_(2, 11.8, 5.6, vira=-48, cima=1.3), M_(-32, 12.4, 5.2, vira=-34, cima=1)], polo=(2.6, .6), vol=.1),
    # moleira: crespo solto, preso por um lenço amarrado na frente
    "ysla": dict(crespo=dict(rx=9.4, ry=8.8, cy=5.2, cx=-.6, testa=8.2, semente=6, ate=14), extra=lenco_ysla),
    # guardiã: risca no meio, severa, rabo muito comprido
    "naevra": dict(mechas=A_(95, 265, 8, 15.4, 5, var=.4, ponta=.3) + [M_(-84, 14, 5), M_(84, 14, 5), M_(-12, 11, 5.2, vira=-44, cima=1.1), M_(12, 10.8, 5.2, vira=44, cima=.9), M_(-46, 12.4, 5, vira=-26, cima=.3), M_(46, 12.4, 5, vira=26, cima=.2)], polo=(0, 2.5), risca=True, brilho=(4.6, 7.2), extra=rabo(22, 5, 12, (150, 60, 72))),
}
_feitos = {}


def arrumar(nome, o, q, seg, d, s, v, topo, x0, x1, pele):
    """Raspa o cabelo do desenho original e põe o penteado do morador."""
    P_, meio = PENTES[nome], (x0 + x1 + 1) / 2; chave = (nome, d, round(s, 2), round(v, 2)); ax = int(meio)
    if chave not in _feitos:
        op = {k: w for k, w in P_.items() if k not in ("mechas", "crespo", "extra")}
        _feitos[chave] = f.tecer(d, P_["mechas"], s, v, **op) if "mechas" in P_ else ({}, f.crespa(d, **P_["crespo"]))
    limpo = f.raspar(o, q, seg, d, topo, meio, pele)
    if d > 2 and P_.get("nuca", 14) < 12:                               # corte curto: a pele da nuca aparece entre as pontas
        for y in range(11, 15):
            for x in range(-4 - (y > 13), 4 - (d == 3)):
                if not limpo.getpixel((ax + x, topo + y))[3]:
                    limpo.putpixel((ax + x, topo + y), pele[2 if x < 1 and y > 12 else 3] + (255,))
    o = f.por_cabelo(limpo, q, d, topo, meio, *_feitos[chave])
    if P_.get("nuca", 14) < 12:                                         # nenhum furo entre o cabelo e a gola
        cheio = lambda x, y: o.getpixel((x, y))[3] > 0
        for x, y in [(x, y) for y in range(topo + 9, topo + 18) for x in range(ax - 8, ax + 9) if not cheio(x, y) and any(cheio(x - i, y) for i in (1, 2)) and any(cheio(x + i, y) for i in (1, 2)) and cheio(x, y - 1)]:
            o.putpixel((x, y), f.LINHA)
    o = P_["extra"](o, d, s, v, topo, ax) if "extra" in P_ else o; a = o.getchannel("A").load()
    for x, y in [(x, y) for y in range(1, topo + 22) for x in range(ax - 15, ax + 16) if not a[x, y] and all(a[x + i, y + j] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))]:
        o.putpixel((x, y), f.LINHA)
    return o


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
                      "garrick", barba=("cheia", [(134, 108, 92), (100, 78, 72), (70, 52, 54), (46, 34, 42)])),
    # vestido verde de mangas claras, avental de feira e coque
    "cecilia": pessoa(PRETO, {"decote": True, "manga": LINHO, "tronco": C((124, 168, 104)), "barra": "tronco", "gola": "tronco", "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "calca": "tronco", "bota": C((126, 74, 62)), "pele": PELE, "vestido": True, "sobre": _cecilia}, "cecilia", fitas=((226, 190, 122), (184, 144, 88))),
    # camisa xadrez, calça e cinto de ferramentas
    "thorne": pessoa(LOIRO, {"decote": True, "manga": C((186, 86, 70)), "curta": 27, "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": C((134, 108, 86)), "calca": "barra", "bota": C((104, 74, 60)), "pele": PELE, "calca_na_barra": True, "estampa": {"manga": f.xadrez}, "sobre": _thorne},
                     "thorne", _lapis),
    # macacão de brim e chapéu de palha torto
    "bento": pessoa(CASTANHO, {"decote": True, "manga": C((232, 214, 176)), "curta": 27, "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": C((104, 134, 164)), "calca": "barra", "bota": C((110, 82, 62)), "pele": PELE, "calca_na_barra": True, "sobre": _bento}, "bento",
                    lambda o, seg, d, topo, x0, x1, meio: (bigode(o, d, topo, meio, CASTANHO[1:]), chapeu(o, d, topo, meio))),
    # viajante: só aparece na festa. Bem vestido demais para quem veio a pé
    "viajante": pessoa(CASTANHO, {"manga": C((98, 104, 122)), "tronco": "manga", "barra": "manga", "gola": C((214, 196, 150)), "ponta": "gola", "camisa": LINHO, "calca": C((104, 92, 88)), "bota": C((92, 66, 58)), "pele": PELE}, "bento",
                       lambda o, seg, d, topo, x0, x1, meio: chapeu(o, d, topo, meio, [(122, 108, 112), (92, 80, 88), (66, 56, 68), (42, 34, 48), (196, 158, 84)])),
    # a mulher do porto: vestido claro que nunca seca e cabelo preto solto. Bonita demais, e parecida com ninguém
    "estranha": pessoa(PRETO, {"decote": True, "manga": C((158, 178, 184)), "tronco": "manga", "barra": C((128, 150, 160)), "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "calca": "barra", "bota": PELE, "pele": PELE, "vestido": True}, "eleanor"),
    # casaco comprido de sempre, agora com a cabeça quase sem cabelo
    "ambrose": pessoa(BRANCO, {"manga": C((112, 104, 108)), "tronco": "manga", "barra": "manga", "gola": C((122, 62, 66)), "ponta": "gola", "calca": C((92, 82, 82)), "bota": C((80, 58, 58)), "pele": PELE}, careca, _rosto_calvo, ("longa", [(244, 240, 232), (208, 202, 202), (160, 152, 164), (112, 104, 122)])),
    # colete azul, blusa clara, saia longa e cabelo solto
    "eleanor": pessoa(CLARO, {"decote": True, "manga": LINHO, "tronco": C((96, 112, 156)), "barra": C((92, 74, 104)), "gola": LINHO, "ponta": "tronco", "camisa": LINHO, "couro": "tronco", "calca": "barra", "bota": C((84, 60, 60)), "pele": PELE, "vestido": True}, "eleanor"),
    # vestido verde-água, jaleco e rabo de cavalo
    "marina": pessoa(CHOCOLATE, {"decote": True, "manga": C((132, 184, 172)), "tronco": "manga", "barra": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "calca": "manga", "bota": C((104, 72, 62)), "pele": MORENA, "vestido": True, "sobre": _marina}, "marina"),
    # túnica comprida com cordão de ervas e cabelo grisalho preso
    "orvell": pessoa(GRISALHO, {"manga": C((130, 150, 96)), "tronco": "manga", "barra": "manga", "gola": C((206, 178, 120)), "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "calca": "barra", "bota": C((112, 86, 62)), "pele": PELE, "vestido": True, "sobre": _orvell}, "orvell", barba=("curta", [(196, 186, 180), (160, 150, 150), (122, 112, 118), (84, 76, 88)])),
    # estalajadeiro: camisa arregaçada, colete vinho, pano de prato no avental e bigode
    "jonas": pessoa(CHOCOLATE, {"decote": True, "manga": C((236, 226, 202)), "curta": 24, "tronco": C((136, 66, 74)), "gola": "manga", "ponta": "tronco", "camisa": "manga", "couro": "tronco", "barra": C((104, 92, 88)), "calca": "barra", "bota": C((86, 62, 58)), "pele": MORENA, "calca_na_barra": True, "sobre": _jonas}, "jonas", lambda o, seg, d, topo, x0, x1, meio: bigode(o, d, topo, meio, CHOCOLATE[1:])),
    # colete de couro, camisa dobrada e cabelo crespo
    "davi": pessoa(PRETO, {"decote": True, "manga": C((236, 224, 196)), "curta": 26, "tronco": C((168, 116, 74)), "gola": "manga", "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "barra": C((96, 112, 100)), "calca": "barra", "bota": C((120, 82, 58)), "pele": NEGRA, "calca_na_barra": True, "sobre": _davi}, "davi", barba=("curta", [(84, 60, 64), (62, 44, 52), (46, 32, 44), (32, 22, 36)])),
    # poncho de viagem e trança única
    "vessa": pessoa(CARMIM, {"manga": C((104, 112, 132)), "tronco": "manga", "gola": C((178, 78, 66)), "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "barra": C((104, 88, 82)), "calca": "barra", "bota": C((134, 92, 62)), "pele": PELE, "calca_na_barra": True, "sobre": _vessa}, "vessa", fitas=((236, 200, 120), (190, 144, 84))),
    # camisa branca, suspensório e boina
    "sebastiao": pessoa(NEVE, {"decote": True, "manga": C((232, 226, 212)), "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": C((132, 108, 88)), "calca": "barra", "bota": C((92, 66, 58)), "pele": MORENA, "calca_na_barra": True, "sobre": _sebastiao}, "sebastiao", lambda o, seg, d, topo, x0, x1, meio: (bigode(o, d, topo, meio, BRANCO), boina(o, d, topo, meio))),
    # colete escuro sem manga e cabelo espetado
    "rowan": pessoa(PRETO, {"decote": True, "manga": C((190, 72, 64)), "curta": 22, "tronco": C((92, 84, 102)), "gola": "manga", "ponta": "tronco", "camisa": "manga", "couro": "tronco", "barra": C((88, 78, 82)), "calca": "barra", "bota": C((70, 54, 60)), "pele": PELE, "calca_na_barra": True}, "rowan", jovem=JOVEM),
    # vestido oliva, avental curto e chanel com fita
    "livia": pessoa(CHOCOLATE, {"decote": True, "manga": C((160, 164, 108)), "tronco": "manga", "barra": "manga", "gola": LINHO, "ponta": "manga", "camisa": "manga", "couro": "manga", "calca": "manga", "bota": C((118, 78, 62)), "pele": PELE, "vestido": True, "sobre": _livia}, "livia", faixa((228, 128, 82)), jovem=JOVEM),
    # túnica laranja com faixa e dois pompons
    "nyra": pessoa(PRETO, {"decote": True, "manga": C((230, 154, 74)), "curta": 25, "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": "manga", "calca": C((112, 76, 66)), "bota": C((104, 70, 58)), "pele": NEGRA, "sobre": _nyra}, "nyra", jovem=JOVEM),
    # camisa listrada, suspensório e cabelo cacheado
    "caio": pessoa(CASTANHO, {"decote": True, "manga": C((226, 220, 200)), "curta": 24, "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": C((104, 126, 98)), "calca": "barra", "bota": C((122, 82, 58)), "pele": MORENA, "calca_na_barra": True, "estampa": {"manga": f.listras}, "sobre": _caio}, "caio", jovem=JOVEM),
}


# crianças: do tamanho da Lina
RECEITAS.update({
    # filha da Marina: marias-chiquinhas e vestido amarelo
    "clara": pessoa(CHOCOLATE, {"decote": True, "manga": C((244, 232, 200)), "tronco": C((232, 184, 92)), "barra": "tronco", "gola": "manga", "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "calca": "tronco", "bota": C((150, 86, 72)), "pele": MORENA, "vestido": True, "estampa": {"tronco": f.pontos}}, "clara", jovem=CRIANCA, fitas=((214, 92, 84), (158, 60, 66))),
    # filho da Marina: camiseta listrada e cabelo arrepiado
    "miguel": pessoa(CHOCOLATE, {"decote": True, "manga": C((112, 164, 176)), "curta": 23, "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": C((156, 120, 88)), "calca": "barra", "bota": C((128, 84, 62)), "pele": MORENA, "calca_na_barra": True, "estampa": {"manga": f.listras}}, "miguel", jovem=CRIANCA),
    # filha da Eleanor: cabelo comprido e vestido azul com gola
    "wren": pessoa(CLARO, {"decote": True, "manga": C((104, 118, 164)), "tronco": "manga", "barra": "manga", "gola": LINHO, "ponta": "manga", "camisa": "manga", "couro": "manga", "calca": "manga", "bota": C((92, 66, 64)), "pele": PELE, "vestido": True}, "wren", faixa((206, 92, 96)), jovem=CRIANCA),
    # filho do Bento: macacão igual ao do pai
    "tomas": pessoa(CASTANHO, {"decote": True, "manga": C((206, 108, 76)), "curta": 25, "tronco": "manga", "gola": "manga", "ponta": "manga", "camisa": "manga", "couro": "manga", "barra": C((104, 134, 164)), "calca": "barra", "bota": C((118, 86, 64)), "pele": PELE, "calca_na_barra": True, "sobre": _bento}, "tomas", jovem=CRIANCA),
})


RECEITAS.update({
    # esposa do Garrick, mãe do Rowan: tecelã, trança preta e vestido vinho
    "hazel": pessoa(PRETO, {"decote": True, "manga": C((224, 206, 178)), "tronco": C((150, 72, 84)), "barra": "tronco", "gola": "manga", "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "calca": "tronco", "bota": C((92, 64, 60)), "pele": PELE, "vestido": True}, "hazel", fitas=((214, 176, 108), (160, 120, 74))),
    # esposa do Bento, mãe do Tomás: coque, vestido coral e avental de cozinha
    "rosa": pessoa(CHOCOLATE, {"decote": True, "manga": C((228, 138, 108)), "curta": 26, "tronco": "manga", "barra": "manga", "gola": LINHO, "ponta": "manga", "camisa": "manga", "couro": "manga", "calca": "manga", "bota": C((120, 80, 62)), "pele": PELE, "vestido": True, "sobre": _marina}, "rosa", fitas=((206, 92, 84), (150, 60, 64))),
    # marido da Marina, pai da Clara e do Miguel: pescador
    "otavio": pessoa(PRETO, {"decote": True, "manga": C((226, 222, 204)), "curta": 25, "tronco": C((92, 122, 128)), "gola": "manga", "ponta": "tronco", "camisa": "manga", "couro": "tronco", "barra": C((112, 104, 84)), "calca": "barra", "bota": C((78, 84, 88)), "pele": MORENA, "calca_na_barra": True, "estampa": {"manga": f.listras}, "sobre": _davi}, "otavio", barba=("curta", [(96, 74, 72), (70, 52, 56), (50, 36, 46), (34, 24, 36)])),
    # filha do Sebastião, irmã do Bento, mãe do Caio: costureira, cabelo na altura do ombro
    "teresa": pessoa(CASTANHO, {"decote": True, "manga": C((112, 158, 152)), "tronco": "manga", "barra": C((86, 92, 122)), "gola": LINHO, "ponta": "manga", "camisa": "manga", "couro": "manga", "calca": "barra", "bota": C((110, 74, 62)), "pele": MORENA, "vestido": True, "sobre": _livia}, "teresa"),
    # filha da Maelis, mãe da Nyra: moleira, cachos presos por um lenço
    "ysla": pessoa(PRETO, {"decote": True, "manga": C((236, 226, 204)), "curta": 26, "tronco": C((142, 128, 176)), "barra": "tronco", "gola": "manga", "ponta": "tronco", "camisa": "tronco", "couro": "tronco", "calca": "tronco", "bota": C((116, 82, 66)), "pele": NEGRA, "vestido": True, "sobre": _cecilia}, "ysla", faixa((224, 160, 92))),
    # antiga guardiã dos registros: túnica escura e cabelo branco preso
    "naevra": pessoa(NEVE, {"manga": C((92, 116, 108)), "tronco": "manga", "barra": "manga", "gola": C((206, 190, 158)), "ponta": "gola", "camisa": "manga", "couro": "manga", "calca": "manga", "bota": C((74, 60, 62)), "pele": MORENA, "vestido": True}, "naevra"),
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
    tons = [(232, 222, 214), (200, 188, 186), (160, 148, 154), (116, 104, 116), (76, 66, 82)]; xale = [(118, 146, 150), (88, 114, 126), (62, 82, 100), (42, 52, 72)]; vest = [(186, 106, 112), (152, 82, 94), (112, 58, 76), (72, 38, 56)]
    B = (".0112..", "0012123", "0121223", "1122134", ".233343", "..3.4..")
    N = ("...kkkk...", ".kk0011kk.", "k000122kk.", "k00123112k", "k01231123k", "k12311234k", ".k1112334k", ".kk2333kk.", "...kkkk...")     # coque de costas, enrolado na nuca

    def atras(r, d, topo, meio):
        mechas_nas_costas(r, q, d, tons, NUCA_MAELIS, 17); x = (None, meio - 10, meio - 11, meio - 7, meio - 3)[d]
        if d > 2:
            f.colar(r, {(int(meio) - (4 if d == 4 else 7) + k, topo + 9 + j): tons[4] if c == "k" else tons[int(c)] for j, l in enumerate(N) for k, c in enumerate(l) if c != "."})
        elif x is not None:
            f.colar(r, {(int(x) + k, topo + 9 + j): tons[int(c)] for j, l in enumerate(B) for k, c in enumerate(l) if c != "."})
        for y in range(topo + 26, topo + 46):
            for x in range(Q):
                p = r.getpixel((x, y))
                if p[:3] in vest[:3] and (x * 2 + y * 3) % 11 == 0:
                    r.putpixel((x, y), (228, 164, 160, 255))
                if d < 2 and p[:3] in vest and abs(x - meio + .5 - d) < 5 and y > topo + 29:
                    r.putpixel((x, y), LINHO[1 if x < meio + 2 else 2] + (255,))
    return preso(vestida(q, tons, xale, vest, d=d), q, d, q.getbbox()[1], tons, xale, vest, atras)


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
        if d in (1, 2, 3):                                             # o xale acompanha as costas, em vez de sair quadrado como uma mochila
            for y in range(topo + 4, topo + 30):
                k = y - topo; lim = cx - 6.4 - min(2.2, max(0, k - 15) * .32)
                for x in range(0, int(cx + 16)):
                    p = r.getpixel((x, y))
                    if x < lim and k > 14 and p[3] and k < 26:
                        r.putpixel((x, y), (0, 0, 0, 0))
                    elif not p[3] and lim <= x < cx + 4 and 11 < k < 21 and any(r.getpixel((x, y - j))[3] for j in (1, 2, 3)) and any(r.getpixel((x, y + j))[3] for j in (1, 2, 3)):
                        r.putpixel((x, y), xale[2] + (255,))             # vão entre o lenço e o xale
                    elif d == 1 and 5 < k < 19 and x > fx + fr - 1.4 and p[3] and (p[:3] in GRISALHO or sum(p[:3]) < 110):
                        r.putpixel((x, y), (0, 0, 0, 0))                 # mecha que sobrava do lado do rosto
        if d == 1:                                                     # contorno solto, sem nada do lado de dentro
            for y in range(topo + 5, topo + 20):
                for x in range(int(cx + 6), int(cx + 16)):
                    p = r.getpixel((x, y))
                    if p[3] and sum(p[:3]) < 110 and not any(r.getpixel((x - i, y))[3] and sum(r.getpixel((x - i, y))[:3]) >= 110 for i in (1,)):
                        r.putpixel((x, y), (0, 0, 0, 0))
        contornar_cabeca(r, topo, 32 if d in (1, 2, 3) else fim)
    return preso(vestida(q, GRISALHO, xale, vest, d=d), q, d, topo, GRISALHO, xale, vest, atras)


def eleanor(q, d, i, a):
    return RECEITAS["eleanor"](q, d, i, a)


QUEM = {**{n: ("heroi", r) for n, r in RECEITAS.items()}, "dalva": ("morgana", dalva), "maelis": ("morgana", maelis), "edith": ("morgana", edith)}
IRIS = {"estranha": (70, 128, 140), "viajante": (146, 132, 92), "hazel": (96, 120, 92), "rosa": (112, 74, 46), "otavio": (92, 58, 40), "teresa": (110, 122, 62), "ysla": (104, 66, 40), "naevra": (128, 138, 150), "clara": (96, 60, 40), "miguel": (96, 60, 40), "wren": (84, 118, 160), "tomas": (120, 84, 48), "jonas": (104, 78, 46), "garrick": (122, 82, 50), "cecilia": (92, 132, 74), "thorne": (74, 124, 170), "bento": (120, 84, 48), "ambrose": (104, 132, 156), "eleanor": (84, 118, 160), "marina": (96, 60, 40),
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
