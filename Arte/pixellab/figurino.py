"""Separa os quadros do herói em partes, para vestir e pentear cada morador de um jeito."""
import math
import random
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
    return conferir(p, topo), topo, x0, x1


def manchas(p, tipos):
    """Grupos de pixels vizinhos dos tipos dados."""
    falta = {k for k, v in p.items() if v in tipos}; r = []
    while falta:
        fila, grupo = [falta.pop()], []
        while fila:
            x, y = fila.pop(); grupo.append((x, y))
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + i, y + j) in falta:
                    falta.discard((x + i, y + j)); fila.append((x + i, y + j))
        r.append(grupo)
    return r


def conferir(p, topo):
    """A cor sozinha engana: a bolsa tem brilho de pele, a sombra da mão tem cor de cachecol. A vizinhança desfaz a dúvida."""
    perto = lambda grupo, n=1: {p.get((x + i, y + j)) for x, y in grupo for i in range(-n, n + 1) for j in range(-n, n + 1)}
    toca = lambda grupo: [p.get((x + i, y + j)) for x, y in grupo for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + i, y + j) not in grupo]
    maos = set()
    for g in manchas(p, ("mao", "couro", "ponta")):                     # mão inteira, fechada pela linha, na beira do corpo: a sombra dela é mão também
        claro = sum(p[k] == "mao" for k in g); alto = [y - topo for _, y in g]; xs = [x for x, _ in g]
        beira = any(all(p.get((x + s * i, y)) in (None, "linha") for i in range(1, 4)) and p.get((x + s * 2, y)) is None for x, y in g for s in (-1, 1))
        if 4 <= len(g) <= 26 and claro * 10 >= len(g) * 3 and min(alto) > 21 and max(alto) < 38 and beira and "manga" in perto(g, 3) and max(xs) - min(xs) < 8:
            maos |= set(g)
    for k in maos:
        p[k] = "mao"
    for g in manchas(p, ("mao",)):                                      # mão é a que está na ponta de uma manga. O resto é a bolsa
        if maos & set(g):
            continue
        couro = sum(k in ("couro", "ponta") for k in toca(g))
        if len(g) < 3 and couro or len(g) < 7 and couro >= len(g) or not perto(g, 3) & {"manga", "barra", "tronco"}:
            for k in g:
                p[k] = "couro"
    for g in manchas(p, ("couro", "ponta")):                            # sombra entre os dedos
        t = [k for k in toca(g) if k not in (None, "linha")]
        if len(g) < 7 and min(y for _, y in g) - topo > 22 and t.count("mao") * 2 >= len(t) > 0:
            for k in g:
                p[k] = "mao"
    for g in manchas(p, ("manga",)):                                    # tira de casaco embaixo da bolsa: em manga curta, virava um risco de pele
        ys = [y for _, y in g]
        if min(ys) - topo > 28 and (len(g) < 9 or max(ys) - min(ys) < 3):
            for k in g:
                p[k] = "barra"
    fios = sorted(manchas(p, ("cabelo",)), key=len)[:-1]                # fio solto da cabeça é a primeira volta do cachecol
    for g in fios:
        if min(y for _, y in g) - topo > 10 and "gola" in perto(g):
            for k in g:
                p[k] = "gola"
    for tipo in ("couro", "ponta", "calca", "tronco", "manga", "barra", "camisa"):      # ciscos dentro de outra peça
        for g in manchas(p, (tipo,)):
            if len(g) < 4:
                t = [k for k in toca(g) if k not in (None, "linha", "mao", "pele", "rosto")]
                if t and max(map(t.count, t)) * 3 >= len(t) * 2:
                    for k in g:
                        p[k] = max(sorted(set(t)), key=t.count)
    return p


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
                o.putpixel((x, y), roupa["pele"][min(3, 2 if kk < 15 else 1 + (u > 2))] + (255,)); continue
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
# Cada penteado é uma lista de mechas presas ao crânio. As cinco vistas saem da mesma lista, então combinam entre si.
CX, INCL, RAIO = (0, 0, -1, -.5, -.5), .34, 7.4                         # centro do crânio em cada vista, inclinação da câmera e raio


def mecha(fi, fim, larg=4.5, abre=0.0, vira=0.0, onda=0.0, fase=0.0, tom=0.0, sobe=0.0, cima=0.0, ponta=.45, ini=0.0):
    """Uma mecha. fi: ângulo a partir do rosto (negativo é a esquerda do desenho); fim: comprimento em pixels desde o alto
    (10 é franja, 17 o queixo, 25 os ombros); abre: afasta a ponta; vira: graus que ela varre; sobe: levanta a ponta;
    cima: passa por cima das vizinhas; ponta: parte final que afina; ini: onde nasce."""
    return dict(fi=fi, fim=fim, larg=larg, abre=abre, vira=vira, onda=onda, fase=fase, tom=tom, sobe=sobe, cima=cima, ponta=ponta, ini=ini)


def anel(de, ate, n, fim, semente, larg=5, var=1.2, **k):
    """Fileira de mechas vizinhas, com comprimento, largura e ângulo desiguais."""
    r = random.Random(semente); passo = (ate - de) / n; fase = k.pop("fase", None)
    return [mecha(de + passo * (i + .5) + r.uniform(-.24, .24) * passo, fim + r.uniform(-var, var), larg + r.uniform(-.7, .7), fase=r.uniform(0, 6) if fase is None else fase + i * .9, **k) for i in range(n)]


def afinar(mechas, queda=8, fecha=2.4, meio=180):
    """Cabelo comprido que afina até a ponta: de costas, as mechas dos lados são mais curtas e fecham para o meio."""
    r = []
    for c in mechas:
        longe = min(1, abs(c["fi"] - meio) / 85) ** 1.4 if 92 < c["fi"] < 268 else 0
        r.append(dict(c, fim=c["fim"] - queda * longe, abre=c["abre"] - fecha * longe))
    return r


def camada(semente, fim=9.5, vira=16, n=5, larg=4.8, **k):
    """Camada curta por cima da nuca: as costas ganham mechas com ponta, cada uma varrida para um lado."""
    r = random.Random(semente * 17 + 3); passo = 150 / n
    return [mecha(105 + passo * (i + .5) + r.uniform(-7, 7), fim + r.uniform(-1.8, 1.8), larg + r.uniform(-.6, .8), vira=vira * r.uniform(.4, 1.3) * (1 if r.random() < .7 else -1), cima=.9 + r.uniform(0, .5), ponta=.62, **k) for i in range(n)]


def limpar(px):
    """Tira o chuvisco: tom que não tem companhia assume o dos vizinhos."""
    novo = {}
    for (x, y), n in px.items():
        viz = [px[x + i, y + j] for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and (x + i, y + j) in px]
        novo[x, y] = max(sorted(set(viz)), key=viz.count) if len(viz) > 2 and n not in viz else n
    return novo


NUCA = {1: (-7, -5), 2: (-7, -4), 3: (-6, 2), 4: (-6, 5)}


_tecidos = {}


def tecer(d, mechas, s=0.0, v=0.0, **ajustes):
    """Como projetar, mas guarda o que já fez: o mesmo cabelo aparece em muitos quadros."""
    chave = (id(mechas), d, round(s, 2), round(v, 2), *sorted(ajustes.items()))
    if chave not in _tecidos:
        _tecidos[chave] = projetar(d, mechas, s, v, **ajustes)
    return _tecidos[chave]


def projetar(d, mechas, s=0.0, v=0.0, vol=0.0, alto=0.0, polo=(0, -1.5), brilho=(4.0, 7.6), nuca=14, solta=.6, risca=False, junta=None):
    """Projeta as mechas na vista d. Devolve o que fica atrás e na frente do corpo: posição -> tom de 0 a 4.
    junta: quanto as laterais fecham em direção ao pescoço a cada pixel de queda. Sem dizer, sai do comprimento."""
    giro, R = d * math.pi / 4, RAIO + vol; eq = R * math.pi / 2; seno, coss = math.sin(giro), math.cos(giro); buf, jeito = {}, {}
    for n, c in enumerate(mechas):
        g = random.Random(n * 13 + 5); jeito[n] = (g.uniform(-1, 1), g.uniform(0, 1), g.uniform(-solta, solta), g.uniform(0, 6.28))
        fecha = junta if junta is not None else .34 if c["fim"] < 17 else .1
        for k in range(int(c["ini"] * 3), int(c["fim"] * 3) + 1):
            a = k / 3; t = a / c["fim"]; fi = giro + math.radians(c["fi"] + c["vira"] * t ** 1.3); te = min(a / R, math.pi / 2); cai = max(0, a - eq); u = cai / max(1, c["fim"] - eq)
            r = R * math.sin(te) + c["abre"] * (u if c["fim"] > eq + 3 else t) ** 1.4 - min(2.6, fecha * cai); al = (R + alto + jeito[n][2]) * math.cos(te) - cai + c["sobe"] * t ** 2
            misto = max(0, 1 - a / 6); px_, pz_ = polo[0] * coss + polo[1] * seno * .35, polo[1] * coss - polo[0] * seno
            x = r * math.sin(fi) + px_ * misto; z = r * math.cos(fi) + pz_ * misto
            x += (s + v) * (max(0, a - eq) / 14) ** 1.5 + c["onda"] * math.sin(a * .62 + c["fase"]) * min(1, max(0, a - 4) / 5)
            x += .8 * math.sin(a * .3 + jeito[n][3]) * min(1, cai / 8)      # fio comprido nunca cai reto
            w = c["larg"] * min(1, .35 + a / 7) * (1 if t < 1 - c["ponta"] else max(.12, 1 - max(0, (t - 1 + c["ponta"]) / c["ponta"]) ** 1.5))
            lado = max(.5, abs(math.cos(fi))); y = 8.4 - al * math.cos(INCL) + z * math.sin(INCL); perto = z * math.cos(INCL) + al * math.sin(INCL)
            for j in range(-9, 10):
                e = j / 18; dx = x + e * w * lado
                desce = max(0, dx * dx - x * x) / (2 * R) * math.cos(te) if c["sobe"] < 2 else 0      # a mecha é curva como o crânio: o alto da cabeça sai redondo
                X, Y = round(dx + CX[d]), round(y + desce); fundo = perto - abs(e) * .5 + c["cima"] - x * .16
                if (X, Y) not in buf or buf[X, Y][0] < fundo:
                    buf[X, Y] = (fundo, n, a, t, e, dx / (R + 1.6), z, math.cos(te) - cai / 16)
    for _ in range(3):                                                  # buracos entre as mechas
        for (x, y) in {(x + i, y + j) for x, y in buf for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(buf):
            viz = [buf[p] for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if p in buf]
            if y < 13 and (len(viz) > 2 or (x + 1, y) in buf and (x - 1, y) in buf):
                buf[x, y] = min(viz)[:3] + (.7, .3) + min(viz)[5:]
    tras, frente = {}, {}
    for (x, y), (fundo, n, a, t, e, nx, z, cima) in buf.items():
        c, (jit, forca, _, _) = mechas[n], jeito[n]; b0, b1 = brilho[0] + jit * .8, brilho[1] + jit * 1.1 - abs(e + .08) * 5
        # luz de cima e da esquerda sobre o volume da cabeça; cada mecha pende um pouco para um lado
        tom = 1.75 + nx * 1.0 - cima * .45 + jit * .28 + c["tom"]
        tom += .55 if e > .24 else -.3 if -.36 < e < .06 else 0         # relevo da mecha
        if b0 <= a <= b1 and nx < .5:                                   # arco de brilho, com uma ponta em cada mecha
            tom -= .95 if nx < .2 else .6
        if t > .8 + jit * .06 and a > 5.5:
            tom += .5
        if c["onda"] and a > 6:                                         # dobra da onda: luz na barriga, sombra no fundo
            dobra = math.cos(a * .62 + c["fase"]); tom += -.7 if dobra > .5 and e < .2 else .7 if dobra < -.6 else 0
        acima, viz = buf.get((x, y - 1)), buf.get((x + 1, y))
        if acima and acima[1] != n and acima[0] > fundo + .25 and a > 4:  # a camada de cima faz sombra na de baixo
            tom += 1.1
        if viz and viz[1] != n and a > (0 if risca and abs(c["fi"]) < 20 else 4.4 + jit) and (abs(viz[0] - fundo) > .5 or forca > .55 or t > .74):
            tom += .9                                                   # divisão entre mechas: some onde as duas correm juntas
        if z < -1 and a > 6 and d < 3:                                  # o que passa por trás do pescoço
            tom = max(3, tom + 1)
        (tras if z < -1 else frente)[x, y] = max(0, min(4, int(tom + .5)))
    if d in NUCA:
        for y in range(8, nuca + 1):
            for x in range(NUCA[d][0] + (y > 12), NUCA[d][1] + 1 - (y > 12)):
                if (x, y) not in frente and (x, y) not in tras:
                    tras[x, y] = 3 if x < 0 and y < nuca - 2 else 4
    return limpar(tras), limpar(frente)


def crespa(d, rx=9.6, ry=9.0, cy=6.6, cx=0.0, testa=8.0, semente=3, onda=.8, ate=14, cara=True):
    """Cabelo crespo: uma massa só, de borda ondulada, com manchas de luz e de sombra por dentro."""
    r = random.Random(semente * 7 + d); fases = [r.uniform(0, 6.28) for _ in range(3)]; ox = CX[d] + cx; px = {}
    rosto_ = {0: (0, 6.2), 1: (2.6, 5.8), 2: (6.5, 7.4), 3: (6.2, 3.0)}.get(d)
    pts = [(ox + i * 3.3 + (j % 2) * 1.6 + r.uniform(-.9, .9), cy + j * 2.9 + r.uniform(-.8, .8), r.uniform(-.55, .55)) for i in range(-5, 6) for j in range(-5, 6)]
    for y in range(int(cy - ry - 3), ate + 1):
        for x in range(int(ox - rx - 3), int(ox + rx + 4)):
            dx, dy = (x - ox) / rx, (y - cy) / ry; a = math.atan2(dy, dx); borda = 1 + onda / rx * (.6 * math.sin(a * 8 + fases[0]) + .5 * math.sin(a * 13 + fases[1]))
            if math.hypot(dx, dy) > borda:
                continue
            if cara and rosto_ and y > testa + .5 * math.sin(x * 1.7 + fases[1]) + abs((x - rosto_[0]) / rosto_[1]) ** 3 * 2 and abs(x - rosto_[0]) < rosto_[1]:
                continue
            if cara and d in (1, 2, 3) and x > rosto_[0] + 2 - (d == 3) * 2 and y > testa + 1 - (d == 3) * 2:   # nada pendurado na frente do rosto
                continue
            q = sorted((math.hypot(x - i, (y - j) * 1.1), i, j, t) for i, j, t in pts)[:2]; (d1, i, j, t), d2 = q[0], q[1][0]
            tom = 1.95 + dx * .85 + dy * .75 + t * .8
            if (x - i) + (y - j) > .7 and d2 - d1 < 1.5:                  # dobra do cacho, só do lado da sombra
                tom += 1
            elif (x - i) + (y - j) < -.8 and dx + dy < .5:
                tom -= .9
            px[x, y] = max(0, min(4, int(tom + .25)))
    return limpar(px)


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


def olhos_de(q, d):
    """Pixels dos olhos, que nenhum cabelo pode cobrir."""
    import rosto
    e = rosto.achar_olhos(q, d); return {(x, y + j) for xb, xp, y, _ in e for x in (xb, xp, 2 * xb - xp) for j in (0, 1)} | {(x, y - 1) for xb, xp, y, _ in e for x in (xb, xp)}


# rosto sem cabelo: em cada linha, a partir do alto da cabeça, onde a pele começa e acaba
CARA = {0: {4: (-4, 4), 5: (-5, 5), **{k: (-6, 6) for k in range(6, 12)}, 12: (-5, 6)},
        1: {4: (-3, 3), 5: (-3, 5), 6: (-3, 6), 7: (-4, 6), 8: (-4, 6), 9: (-5, 6), 10: (-5, 4), 11: (-5, 4), 12: (-5, 4)},
        2: {4: (0, 2), 5: (0, 4), 6: (0, 5), 7: (0, 5), 8: (-1, 5), 9: (-2, 5), 10: (-2, 4), 11: (-2, 4), 12: (-3, 5)},
        3: {k: (2, 4) for k in (9, 10, 11, 12)}, 4: {}}


LIVRE = {0: (-4, 4), 1: (-1, 5), 2: (1, 7)}                            # abaixo da franja, o rosto fica à mostra


def raspar(o, q, seg, d, topo, meio, pele):
    """Tira o cabelo do desenho original e refaz a testa, para receber outro penteado."""
    ax, guarda = int(meio), olhos_de(q, d)
    for y in range(max(0, topo - 1), topo + 15):
        kk = y - topo; cara = CARA[d].get(kk)
        for x in range(ax - 14, ax + 15):
            k = seg.get((x, y))
            if k is None or (x, y) in guarda or k in ("gola", "tronco", "manga"):
                continue
            na_cara = cara and cara[0] <= x - ax <= cara[1]
            if k in ("pele", "camisa") and kk > 8 and (na_cara or kk > 12):
                continue
            if na_cara:
                o.putpixel((x, y), pele[1 if x - ax < cara[1] - 1 and kk > 7 else 2] + (255,))
            elif k in ("cabelo", "linha", "rosto") and (kk < 13 or k == "cabelo"):
                o.putpixel((x, y), (0, 0, 0, 0))
    return o


def por_cabelo(o, q, d, topo, meio, tras, frente):
    """Coloca o cabelo: uma camada atrás do corpo e outra na frente, contorno contra o fundo e sombra sobre a pele e a roupa."""
    from PIL import Image
    ax, guarda = int(meio), olhos_de(q, d); r = Image.new("RGBA", o.size, (0, 0, 0, 0)); dentro = lambda p: 0 <= p[0] < Q and 0 <= p[1] < Q
    fundo = {(x + ax, y + topo): n for (x, y), n in tras.items() if dentro((x + ax, y + topo)) and not (d == 2 and x > -1 and y > 8)}; px = {(x + ax, y + topo): n for (x, y), n in frente.items() if (x + ax, y + topo) not in guarda and not (d in LIVRE and 10 <= y < (19 if d == 2 else 15) and LIVRE[d][0] + (y == 10) <= x <= LIVRE[d][1] - (y == 10)) and dentro((x + ax, y + topo))}
    if d == 1:                                                         # de três quartos, o cabelo contorna a têmpora do lado de lá
        for y in range(2, 11):
            for x in range(5 if y < 8 else 6, 9):
                p = (x + ax, y + topo)
                if dentro(p) and p not in px and p not in guarda and (p in fundo or o.getpixel(p)[3]) and (x < 7 or p in fundo):
                    px[p] = fundo.get(p, 3)
    for p, n in fundo.items():
        r.putpixel(p, h.FIO[n] + (255,))
    r.alpha_composite(o); usadas = sorted({c[:3] for _, c in o.getcolors(Q * Q) if c[3] and sum(c[:3]) > 90 and c[:3] not in h.FIO}); escuras = {}

    def sombra(c, k):
        """Um tom mais escuro que o próprio desenho já usa: não cria cor nova, para a troca de cores do protagonista."""
        if (c, k) not in escuras:
            alvo = (c[0] * k, c[1] * (k - .08), c[2] * (k - .06)); opcoes = [u for u in usadas if sum(u) < sum(c) * .96 and abs(max(range(3), key=u.__getitem__) - max(range(3), key=c.__getitem__)) < 1]
            escuras[c, k] = min(opcoes, key=lambda u: sum(abs(a - b) for a, b in zip(u, alvo)), default=c)
        return escuras[c, k] + (255,)
    for x, y in px:
        for p, k in (((x, y + 1), .8), ((x + 1, y), .66), ((x - 1, y), .66)):
            if p not in px and p not in guarda and dentro(p) and (k == .8 or y > topo + 14):
                c = r.getpixel(p)
                if c[3] and sum(c[:3]) > 150 and p not in fundo or c[3] and sum(c[:3]) > 150 and o.getpixel(p)[3]:
                    r.putpixel(p, sombra(c[:3], k))
    for p, n in px.items():
        r.putpixel(p, h.FIO[n] + (255,))
    pele = {(x, y) for y in range(topo, topo + 14) for x in range(ax - 8, ax + 9) if r.getpixel((x, y))[3] and sum(r.getpixel((x, y))[:3]) > 110}
    for x, y in set(px) | set(fundo) | pele:
        for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if dentro(p) and p not in px and p not in fundo and not r.getpixel(p)[3]:
                r.putpixel(p, LINHA)
    return r


def fio(px, x, y, comp, larg, puxa=0.0, curva=0.0, onda=0.0, fase=0.0, tom=2, balanco=0.0, ponta=.5):
    """Mecha solta desenhada direto na vista: rabos, coques desfeitos e marias-chiquinhas. Soma os tons em px."""
    for j in range(int(comp)):
        u = j / max(1, comp - 1); c = x + puxa * u + balanco * u ** 1.6 + curva * math.sin(u * math.pi) + onda * math.sin(u * 7.4 + fase) * min(1, u * 2.2)
        w = larg * (.62 + u * 1.5 if u < .25 else 1 if u < 1 - ponta else max(.2, 1 - max(0, (u - 1 + ponta) / ponta) ** 1.6)); a, z = int(math.floor(c - w / 2 + .5)), int(math.floor(c + w / 2 + .5))
        for i in range(a, max(a + 1, z)):
            e = (i - a) / max(1, z - a - 1) if z - a > 1 else .4
            px[i, int(y) + j] = max(0, min(4, int(tom + (1.05 if e > .78 else -.9 if e < .42 and .12 < u < .42 else 0) + (.7 if u > .7 else 0))))
    return px


def e_fio(c):
    """É cor de cabelo? No protagonista, o último bit de cada canal guarda a parte do corpo e não conta."""
    return tuple(v & ~1 for v in c[:3]) in FIOS


FIOS = {tuple(v & ~1 for v in k) for k in h.FIO}


def soltar(o, px, atras=False, emenda=0):
    """Cola mechas em posição absoluta, com contorno contra o fundo e sombra sobre o que estiver embaixo.
    emenda: linhas do começo que nascem do cabelo, sem divisão escura."""
    from PIL import Image
    px = {p: n for p, n in limpar(px).items() if 0 <= p[0] < Q and 0 <= p[1] < Q}; r = Image.new("RGBA", o.size, (0, 0, 0, 0)) if atras else o
    raiz = min((y for _, y in px), default=0) + emenda
    for x, y in px:
        for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if p not in px and 0 <= p[0] < Q and 0 <= p[1] < Q:
                c = r.getpixel(p); fio_ = c[3] and e_fio(c)
                if fio_ and y < raiz:
                    continue
                r.putpixel(p, LINHA if not c[3] else h.FIO[4] + (255,) if fio_ else c if sum(c[:3]) < 120 else tuple(int(v * .66) for v in c[:3]) + (255,))
    for p, n in px.items():
        r.putpixel(p, h.FIO[n] + (255,))
    if atras:
        r.alpha_composite(o)
    return r


ESPETOS = [mecha(fi, k, w, abre=a, sobe=sb, vira=vi, ponta=.8, cima=c) for fi, k, w, a, sb, vi, c in ((-160, 8, 4.8, 1.2, 2.6, 12, 0), (-118, 8.4, 4.8, 1.6, 2.4, 10, 0), (-76, 8, 4.8, 1.2, 3, 16, .4), (-42, 7.6, 5, .8, 3.6, 22, .8), (-10, 6.4, 5, .3, 3.8, 28, 1.2), (24, 7, 5, .6, 4.4, 26, 1), (62, 8, 4.8, 1.4, 3.6, 14, .5), (102, 8.6, 4.8, 1.8, 2.8, 8, 0), (146, 8, 4.8, 1.2, 3.2, 14, .3), (-140, 5, 4.6, .3, 3.4, 18, 1.8), (14, 4.6, 4.6, .3, 4.4, 24, 1.9), (112, 4.8, 4.6, .6, 3.6, 12, 2), (-58, 4.6, 4.6, .3, 3.6, 20, 2.1))]


def espetado(o, topo, x0, x1, d):
    """Pontas para cima, que nascem do próprio cabelo: refaz o alto da cabeça e deixa a franja e a nuca como estão."""
    ax = int((x0 + x1 + 1) / 2); px = {(x + ax, y + topo): n for p in tecer(d, ESPETOS, nuca=0, alto=-.6) for (x, y), n in p.items() if y < 6 + (x * 3 % 4 == 0)}
    dentro = {p: n for p, n in px.items() if p[1] < topo + 3 or 0 <= p[0] < Q and e_fio(o.getpixel(p))}; return soltar(o, dentro, emenda=99)


def rabo(o, q, d, s, v, topo, x0, x1, alt, larg=6, alto=8, fita=None):
    """Rabo de cavalo em três mechas, que balança para trás ao andar."""
    meio = (x0 + x1 + 1) / 2; x, y = ((x1 - 1, alto + 2), (x0 + 1, alto), (x0 + 1, alto), (x0 + 4, alto + 1), (meio - .5, alto + 1))[d]; y += topo; b = s * 1.4 + v * (1.6 if d in (1, 2, 3) else 0); fora = (1.6, -2.6, -3.2, -1.8, -.4)[d]; px = {}
    fio(px, x + (.8 if d > 2 else -.4), y + 1, alt - 2, larg * .62, fora * .3, fora * .4, tom=3, balanco=b * .8); fio(px, x - .6, y, alt, larg * .8, fora, fora * .7, tom=2, balanco=b, ponta=.6); fio(px, x + 1, y + 2, alt - 4.5, larg * .5, fora * .5, fora * .5, tom=2.4, balanco=b * .9)
    o = soltar(o, px, d < 2, 0 if fita else 5)
    if fita and d:
        w = int(larg / 2 + .5)
        for i in range(-w + 1, w):
            for j, k in ((0, 1), (1, .7)):
                p = (int(x) + i, int(y) + j)
                if d > 1 or not o.getpixel(p)[3] or e_fio(o.getpixel(p)):
                    o.putpixel(p, tuple(int(c * k) for c in fita) + (255,))
    return o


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
