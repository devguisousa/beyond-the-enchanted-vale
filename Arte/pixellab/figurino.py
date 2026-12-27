"""Separa os quadros do herói em partes, para vestir e pentear cada morador de um jeito."""
import sys

sys.dont_write_bytecode = True
import heroina as h  # noqa: E402

Q, LINHA = 80, h.LINHA


def partes(q, d):
    """Diz a que parte pertence cada pixel: cabelo, pele, mao, manga, tronco, barra, gola, ponta, camisa, calca, bota, couro ou linha."""
    topo, x0, x1 = h.achar_cabeca(q); meio = (x0 + x1 + 1) / 2; p, casaco = {}, set()
    for y in range(q.height):
        for x in range(q.width):
            r, g, b, a = q.getpixel((x, y))
            if not a:
                continue
            s = r + g + b; k = y - topo
            if s < 112:
                p[x, y] = "linha"
            elif b > r + 14 and b >= g - 6 and g > r:
                casaco.add((x, y))
            elif k < 9 and r > g * 1.2 and r - b > 26 and not (r > 235 and g > 185) or k < 15 and r > g * 1.45 and r - b > 40 and not (r > 215 and g > 140):
                # a primeira linha do cachecol tem a cor do cabelo
                p[x, y] = "gola" if k >= 13 and (d == 0 and abs(x - meio) < 6 or d in (1, 2) and x > meio - 4) else "cabelo"
            elif 14 <= k < 33 and r > (138 if k < 20 else 172) and r > g * 1.5 and r - b > 70 or 15 <= k < 29 and r > 104 and r > g * 1.85 and r - b > 56:
                p[x, y] = "gola" if k < 20 else "ponta"
            elif k < 18 and r > 150 and r - b > 20:
                p[x, y] = "pele"
            elif k < 14:
                p[x, y] = "rosto"
            elif k >= 38 and r > g * 1.25:
                p[x, y] = "bota"
            elif k >= 26 and r > 165 and g > 95 and 1.06 < r / g < 1.95 and abs(x - meio) > 4:
                p[x, y] = "mao"
            elif r > 190 and g > 150:
                p[x, y] = "camisa" if k < 30 else "mao"
            elif r > g * 1.38 and r - b > 34:
                p[x, y] = "couro"
            else:
                p[x, y] = "calca"
    # mangas: manchas do casaco que terminam em uma mão
    falta = set(casaco)
    while falta:
        fila, grupo = [falta.pop()], []
        while fila:
            x, y = fila.pop(); grupo.append((x, y))
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + i, y + j) in falta:
                    falta.discard((x + i, y + j)); fila.append((x + i, y + j))
        for x, y in grupo:
            p[x, y] = "barra" if y - topo >= 32 else "tronco"
        xs = [x for x, _ in grupo]
        if d in (0, 4) and (max(xs) < meio - 4 or min(xs) > meio + 4) or len(grupo) < 90 and any(p.get((x + i, y + j)) == "mao" for x, y in grupo for i in (-1, 0, 1) for j in (1, 2, 3)):
            for x, y in grupo:
                if y - topo < 35:
                    p[x, y] = "manga"
    if d in (0, 4):                                                    # braço colado no corpo: separa pela distância
        for (x, y), k in list(p.items()):
            if k == "tronco" and abs(x - meio + .5) > 8.4 + max(0, 22 - (y - topo)) * .3 or k == "barra" and abs(x - meio + .5) > 10 and y - topo < 34:
                p[x, y] = "manga"
    if d in (1, 2):                                                    # de lado, o que se vê do casaco é a manga
        soltas = d == 2 and any(k == "manga" for k in p.values()) and sum(k == "manga" for k in p.values()) > 60
        for xy, k in list(p.items()):
            if k == "tronco" and not soltas:
                p[xy] = "manga"
    elif d == 3:
        for (x, y), k in list(p.items()):
            if k == "tronco" and (x > meio + 5.5 or x < meio - 7.5):
                p[x, y] = "manga"
    return p, topo, x0, x1


REF = {"manga": 128, "tronco": 128, "barra": 128, "gola": 122, "ponta": 122, "camisa": 232, "calca": 112, "bota": 88, "couro": 118, "cabelo": 128}


def rampas(claro, passos=(.80, .60, .43, .29)):
    """Cinco tons a partir do mais claro, puxando para o roxo na sombra."""
    r, g, b = claro
    return [claro] + [(int(r * f + 6 * (1 - f)), int(g * f * (.92 + .08 * f)), int(b * f + 26 * (1 - f))) for f in passos]


def tom(v, ref):
    return next((n for n, lim in enumerate((.98, .74, .52, .36)) if v / ref > lim), 4)


def vestir(q, seg, roupa, topo, meio, d):
    """roupa: parte -> cores, ou o nome de outra parte para usar as mesmas. Partes sem entrada ficam como estão.

    vestido: fecha a frente até a barra. curta: comprimento da manga, em linhas. estampa: parte -> função que escurece.
    """
    o = q.copy(); est = roupa.get("estampa", {})

    def cores(k):
        c = roupa.get(k)
        while isinstance(c, str):
            k, c = c, roupa.get(c)
        return c, k
    for (x, y), k in seg.items():
        kk = y - topo; v = sum(q.getpixel((x, y))[:3]) / 3
        if roupa.get("vestido") and 24 <= kk < 41 and (abs(x - meio + .5) < 8 if d != 1 else x > meio - 4) and k in ("calca", "linha", "couro", "camisa", "ponta", "bota") and d < 2:
            if k == "linha" and (seg.get((x - 1, y)) is None or seg.get((x + 1, y)) is None):
                continue
            c, _ = cores("barra" if kk >= 30 else "tronco"); n = 1 if abs(x - meio + (kk - 24) * .12) < 4 else 2
            o.putpixel((x, y), c[min(4, n + (1 if (x * 3 + kk // 5) % 7 == 0 else 0))] + (255,)); continue
        if k == "manga" and roupa.get("curta") and kk > roupa["curta"]:
            o.putpixel((x, y), roupa["pele"][min(3, tom(v, 122))] + (255,)); continue
        if k in ("pele", "mao") and roupa.get("pele"):
            r, g, b = q.getpixel((x, y))[:3]
            if k == "mao" or g > 95:
                o.putpixel((x, y), roupa["pele"][0 if g > 176 else 1 if g > 146 else 2 if g > 112 else 3] + (255,))
            continue
        if roupa.get("decote") and k == "gola" and d < 3:                 # pescoço à mostra, em vez do cachecol
            u = x - meio + .5 - (0, 2.5, 2)[d]; aberto = 3.6 - max(0, kk - 15) * .9
            if kk < 15 or abs(u) < aberto or d == 2 and kk < 17 and u > -3:
                o.putpixel((x, y), roupa["pele"][min(3, (2 if kk < 15 else 1) + (1 if u > 2 else 0))] + (255,)); continue
        c, base = cores(k)
        if c:
            n = tom(v * (1.1 if k in ("gola", "ponta") else 1), REF[k])
            if k in ("camisa", "couro") and base != k:
                n = 1 if n < 2 else 2
            f = est.get(base)
            o.putpixel((x, y), c[min(4, max(0, n + (f(x - int(meio), kk, d) if f else 0)))] + (255,))
    if roupa.get("decote"):                                            # linhas soltas do antigo cachecol
        for (x, y), k in seg.items():
            if k == "linha" and 15 <= y - topo < 27 and abs(x - meio + .5) < 6 and d in (0, 3, 4) and all(seg.get((x + i, y)) for i in (-2, -1, 1, 2)):
                c, _ = cores("tronco")
                if c:
                    o.putpixel((x, y), c[2] + (255,))
    if roupa.get("decote") and d in (1, 2):                              # a linha do queixo não pode virar coleira
        for (x, y), k in seg.items():
            if k == "linha" and 13 <= y - topo <= 16 and seg.get((x - 1, y)) and seg.get((x + 1, y)) and seg.get((x, y + 1)) and x > meio - 5:
                o.putpixel((x, y), roupa["pele"][3 if y - topo < 15 else 2] + (255,))
    if roupa.get("calca_na_barra") and d in (0, 3, 4):                   # sem casaco comprido: marca a divisão das pernas
        cx = int(meio) - (1 if d == 3 else 0)
        for y in range(topo + 36, topo + 43):
            if seg.get((cx, y)) == "barra":
                o.putpixel((cx, y), LINHA)
    return o


# estampas: quanto escurecer em cada ponto
def listras(x, y, d):
    return 2 if y % 5 == 0 else 0


def xadrez(x, y, d):
    return (1 if y % 5 < 2 else 0) + (1 if x % 5 < 2 else 0) - (1 if y % 5 == 3 and x % 5 == 3 else 0)


def pontos(x, y, d):
    return -2 if y % 4 == 0 and (x + (y // 4) % 2 * 2) % 4 == 0 else 0


# ------------------------------------------------------------------ penteados, nas cores h.FIO
def curto(o, topo):
    """Corte baixo: a copa do cabelo desce duas linhas."""
    n = o.copy()
    for y in range(max(0, topo - 3), topo + 2):
        for x in range(Q):
            n.putpixel((x, y), (0, 0, 0, 0))
    for alvo, fonte in ((topo + 2, topo), (topo + 3, topo + 1), (topo + 4, topo + 2), (topo + 5, topo + 4)):
        for x in range(Q):
            n.putpixel((x, alvo), o.getpixel((x, fonte)))
    return n


CACHOS = ((".12.", "1013", "2134", ".34."), (".11..", "10223", "12334", ".233."), ("..1.", ".102", "1123", ".334"))


def cachos(o, seg, topo, passo=4, fora=1, ate=13):
    """Cachos irregulares em volta da cabeça."""
    import math
    cab = [p for p, k in seg.items() if k == "cabelo"]; cx, cy = sum(p[0] for p in cab) / len(cab), topo + 8; borda = []
    for (x, y), k in seg.items():
        if k in ("cabelo", "linha") and y < topo + ate and any((x + i, y + j) not in seg for i, j in ((1, 0), (-1, 0), (0, -1))):
            borda.append((math.atan2(y - cy, x - cx), x, y))
    borda.sort(); px = {}
    for n, (a, x, y) in enumerate(borda[::passo]):
        m = CACHOS[(n * 5 + 1) % 3]; dx, dy = round(math.cos(a) * fora), round(math.sin(a) * fora)
        for j, lin in enumerate(m):
            for i, k in enumerate(lin):
                if k != ".":
                    px[x + dx + i - 2, y + dy + j - 2] = h.FIO[min(4, int(k) + (1 if a > -1.0 and a < 1.2 else 0))]
    colar(o, px)
    return o


def colar(o, px, contorno=True):
    if contorno:
        for (x, y) in px:
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (x + i, y + j)
                if p not in px and 0 <= p[0] < Q and 0 <= p[1] < Q and not o.getpixel(p)[3]:
                    o.putpixel(p, LINHA)
    for (x, y), c in px.items():
        if 0 <= x < Q and 0 <= y < Q:
            o.putpixel((x, y), tuple(c)[:3] + (255,))


def mascara(o, des, x, y, espelho=False, cores=None):
    cores = cores or h.FIO
    colar(o, {(x + i, y + j): cores[int(k)] for j, l in enumerate(des) for i, k in enumerate(l[::-1] if espelho else l) if k != "."})


ESPETOS = ("....1.....2.......", "...12..1..12...2..", ".1.112.12.112.12..", ".12112112112112.2.", "..1122111211222.2.")


def espetado(o, topo, x0, x1, d):
    mascara(o, ESPETOS, (x0 + x1) // 2 - 8 + (1, 0, -1, -1, 0)[d], topo - 2, d in (3, 4)); return o


def solto(o, q, d, s, v, topo, x0, x1, alt):
    """Cabelo solto, com o comprimento dado. alt 19 é o da protagonista; 10 é um chanel."""
    from PIL import Image
    meio = (x0 + x1 + 1) / 2; tras, frente = Image.new("RGBA", q.size, (0, 0, 0, 0)), Image.new("RGBA", q.size, (0, 0, 0, 0)); k = alt / 19
    if d == 0:
        h.massa(tras, meio, topo + 8, x1 - x0 + 5, alt, s, ponta=.2); h.massa(frente, x0 + .5, topo + 9, 3, max(6, int(11 * k + 2)), s * .4, -.6); h.massa(frente, x1 + 1, topo + 9, 3, max(5, int(11 * k + 1)), s * .4, .6, luz=0)
    elif d == 1:
        h.massa(tras, x0 + 5, topo + 8, 13, alt, s + v, -1.2, ponta=.25); h.massa(frente, x0 + 2, topo + 9, 4, max(6, int(13 * k + 1)), s * .5 + v * .5, -.7)
    elif d == 2:
        h.massa(frente, x0 + 5, topo + 7, 11, alt, s + v * 1.2, -1.2, ponta=.3)
    else:
        h.massa(frente, meio - (1 if d == 3 else 0), topo + 9, x1 - x0 + (1 if d == 3 else 2), alt - 1, s + (v * .7 if d == 3 else 0), -.5 if d == 3 else 0, ponta=.35)
    r = Image.new("RGBA", q.size, (0, 0, 0, 0)); r.alpha_composite(tras); r.alpha_composite(o); r.alpha_composite(frente); return r


def rabo(o, q, d, s, v, topo, x0, x1, alt, larg=6, alto=8, fita=None):
    """Rabo de cavalo que balança para trás ao andar."""
    from PIL import Image
    meio = (x0 + x1 + 1) / 2; c = Image.new("RGBA", q.size, (0, 0, 0, 0)); atras = d < 2
    x, y = ((x1 - 1, alto + 2), (x0 + 1, alto), (x0 + 1, alto), (x0 + 5, alto + 2), (meio, alto + 2))[d]; y += topo
    h.massa(c, x, y, larg, alt, s * 1.4 + v * (1.6 if d in (1, 2, 3) else 0), (1.4, -1.8, -2.2, -1.4, 0)[d], ponta=.7)
    if fita and d > 1:
        for i in range(-2, 3):
            c.putpixel((int(x) + i, y + 1), fita + (255,)); c.putpixel((int(x) + i, y + 2), tuple(int(k * .7) for k in fita) + (255,))
    r = Image.new("RGBA", q.size, (0, 0, 0, 0))
    for im in ((c, o) if atras else (o, c)):
        r.alpha_composite(im)
    return r


def tingir(o, cabelo, fitas=None):
    """Passa os fios das cores guia para o tom do personagem."""
    de = {k: cabelo[n] for n, k in enumerate(h.FIO)}
    if fitas:
        import lina
        de.update({lina.FITA[0]: fitas[0], lina.FITA[1]: fitas[1]})
    px = o.load()
    for y in range(Q):
        for x in range(Q):
            k = px[x, y]
            if k[3] and k[:3] in de:
                px[x, y] = de[k[:3]] + (255,)
    return o


if __name__ == "__main__":
    from PIL import Image
    H = Image.open("png/heroi.png").convert("RGBA"); s = Image.new("RGBA", (9 * 48, 5 * 62), (140, 187, 115, 255))
    C = dict(linha=(20, 14, 30), cabelo=(150, 90, 40), pele=(250, 210, 170), mao=(255, 120, 200), manga=(240, 220, 60), tronco=(70, 120, 220), barra=(60, 200, 210), gola=(230, 60, 50), ponta=(160, 40, 90), camisa=(255, 255, 255), calca=(120, 120, 120), bota=(110, 50, 40), couro=(30, 160, 60))
    for d in range(5):
        for i in range(9):
            q = H.crop((i % 8 * 80, (d + (5 if i < 8 else 0)) * 80, i % 8 * 80 + 80, (d + (5 if i < 8 else 0)) * 80 + 80)); o = Image.new("RGBA", (80, 80), (0, 0, 0, 0))
            for k, v in partes(q, d)[0].items():
                o.putpixel(k, C[v] + (255,))
            s.alpha_composite(o.crop((16, 8, 64, 70)), (i * 48, d * 62))
    s.resize((1944, 1395), 0).convert("RGB").save(sys.argv[1])
