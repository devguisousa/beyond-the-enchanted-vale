"""Pernas do protagonista nos golpes: joelhos que dobram e botas que ficam no chão.

As botas são as do próprio desenho. O casaco é separado das pernas pela cor, e só a saia dele encurta
quando o corpo agacha, para a barra não cortar as pernas.
"""
import math
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

b, c, Q = m.base, m.base.c, m.Q
LINHA = c("#0c0716")
CALCA = [c(x) for x in ("#846d5f", "#6d5750", "#5d3c3e", "#3d3343")]
SAIA, BARRA, CANO, SOLA = 43, 52, 58, 64                               # linhas do quadro de 80 px
LADO = {"south": (0, 0), "south-east": (.8, .22), "east": (1, 0), "north-east": (.8, -.18), "north": (0, 0)}


def _marrom(p):
    """Perna ou bota. Os tons claros do casaco azul têm verde quase igual ao azul, mas nunca mais vermelho que verde."""
    return p[3] and max(p[:3]) > 60 and p[2] - p[1] < 8 and p[0] >= p[1] - 4


def _pano(p):
    return p[3] and max(p[:3]) > 60 and not _marrom(p)


def separar(im):
    """(casaco e tronco, pernas): abaixo da barra, marrom é perna e o resto é casaco."""
    tronco, baixo = im.copy(), Image.new("RGBA", im.size, (0, 0, 0, 0)); px = im.load(); t, q = tronco.load(), baixo.load()
    for y in range(BARRA, im.height):
        for x in range(im.width):
            p = px[x, y]
            if not p[3]:
                continue
            viz = [px[x + i, y + j] for i in (-1, 0, 1) for j in (-1, 0, 1) if 0 <= x + i < im.width and 0 <= y + j < im.height]
            if _marrom(p) or not _pano(p) and not any(_pano(v) for v in viz):
                q[x, y] = p; t[x, y] = (0, 0, 0, 0)
    return tronco, baixo


def botas(baixo):
    """As duas botas do desenho, da esquerda para a direita: (imagem, x do meio, linha de baixo). De lado, as duas são iguais."""
    px = baixo.load(); col = [any(px[x, y][3] for y in range(CANO, SOLA + 3)) for x in range(Q)]; faixas, x = [], 0
    while x < Q:
        if col[x]:
            a = x
            while x < Q and col[x]:
                x += 1
            faixas.append((a, x))
        x += 1
    faixas = sorted(sorted(faixas, key=lambda f: f[0] - f[1])[:2]); cortadas = False
    if len(faixas) == 1 and faixas[0][1] - faixas[0][0] > 13:           # as duas encostadas: divide no meio
        a, z = faixas[0]; meio = (a + z) / 2; corte = min(range(a + 4, z - 4), key=lambda x: sum(_marrom(px[x, y]) for y in range(CANO, SOLA + 3)) * 3 + abs(x - meio)); faixas = [(a, corte), (corte, z)]; cortadas = True
    o = []
    for i, (a, z) in enumerate(faixas):
        q = baixo.crop((a, CANO, z, SOLA + 3))
        if cortadas:                                                    # fecha com linha só o lado do corte
            x = q.width - 1 if i == 0 else 0; p = q.load()
            for y in range(q.height):
                if p[x, y][3]:
                    p[x, y] = LINHA
            fundos = [max((y for y in range(q.height) if p[x, y][3]), default=0) for x in range(q.width)]; chao = sorted(fundos)[len(fundos) // 2]; [p.__setitem__((x, y), (0, 0, 0, 0)) for x in range(q.width) for y in range(chao + 1, q.height)]
        q = _margem(q.crop((0, 0, q.width, q.getbbox()[3]))); o.append((q, (a + z) / 2, CANO + q.height - 1))
    return o * 2 if len(o) == 1 else o


def _margem(q):
    o = Image.new("RGBA", (q.width + 2, q.height + 1), (0, 0, 0, 0)); o.paste(q, (1, 0)); return o


def escurecer(im, f=.72):
    o = im.copy(); px = o.load()
    for y in range(o.height):
        for x in range(o.width):
            r, g, z, a = px[x, y]
            if a:
                px[x, y] = (int(r * f), int(g * f), int(z * (f + .08)), a)
    return o


def _membro(t, pts, longe):
    """Coxa e canela: quatro pixels de largura, com luz do alto à esquerda."""
    q = Image.new("RGBA", t.size, (0, 0, 0, 0))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            for j in range(-2, 2):
                for l in range(-2, 2):
                    if abs(j + .5) + abs(l + .5) < 2.6:
                        px, py = int(round(x + j)), int(round(y + l)); k = min(3, max(0, (0 if j + l < -2 else 1 if j + l < 1 else 2) + longe)); v = q.getpixel((px, py)) if 0 <= px < t.width and 0 <= py < t.height else None
                        if v is not None and (not v[3] or k <= CALCA.index(v)):
                            q.putpixel((px, py), CALCA[k])
    t.alpha_composite(b.contornar(q, LINHA))


def dobradas(nome, baixo, agacha, passo, pulo, joelhos=False):
    """Quadro de 80x80 só com as pernas. A barra do casaco cobre o alto delas. joelhos: de lado, ajoelhado no chão."""
    if joelhos:
        return ajoelhadas(baixo)
    t = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); B = botas(baixo); vx, vy = LADO[nome]; frontal = nome in ("south", "north"); solto = min(5, round(pulo * .4)) if pulo > 2 else 0
    abre = .45 * agacha + (5 if passo else 0) + (2 if solto else 0); meio = sum(x for _, x, _ in B) / 2; quadril = BARRA - 3 + min(agacha, 5); L = []
    for i, (im, x, fundo) in enumerate(B):
        s = -1 if i == 0 else 1
        if frontal:
            px, py = x + s * abre * .42, fundo - solto * (1 if (passo == 2) == (i == 0) or not passo else .4)
        else:
            px, py = meio + s * (abre * vx + 1.4), fundo + s * abre * vy * .5 - solto * (.5 if s < 0 else 1)
        L.append((im, px, round(py), s))
    # de lado, a perna de trás do desenho fica mais escura; o passo troca qual delas é
    longe = 0 if passo == 2 else 1
    for i in ((1, 0) if longe == 1 else (0, 1)):
        im, px, py, s = L[i]; esc = not frontal and i == longe; topo = py - im.height + 1; hx = meio + s * (3.4 if frontal else 1.6); tx = px - (0 if frontal else .8); ty = topo + 1; d = math.hypot(tx - hx, ty - quadril); comp = 5.6 + max(0, d / 2 - 5.4); alt = math.sqrt(max(0, comp * comp - d * d / 4))
        nx, ny = (ty - quadril) / max(.1, d), -(tx - hx) / max(.1, d)
        if (nx * (s if frontal else 1)) < 0 or abs(nx) < .15 and ny > 0:
            nx, ny = -nx, -ny
        joelho = ((hx + tx) / 2 + nx * alt * .8, min(py - 3, (quadril + ty) / 2 + ny * alt * .8)); _membro(t, [(hx, quadril), joelho, (tx, ty + 1)], 1 if esc else 0); t.alpha_composite(escurecer(im, .72 if nome == "east" else .88) if esc else im, (int(round(px - im.width / 2)), topo))
    return t


def tronco_agachado(tronco, k):
    """Linhas do tronco com o deslocamento de cada uma: [(linha, desce)]. A saia do casaco amassa, a barra desce pouco."""
    fundo = tronco.getbbox()[3]; desce = min(k, 2 + max(0, k - 2) // 3); tira = min(k - desce, (fundo - SAIA) - 5); fora = {SAIA + 2 + round((i + .5) * (fundo - SAIA - 4) / tira) for i in range(tira)} if tira > 0 else set(); o, d = [], k
    for y in range(fundo):
        if y in fora:
            d -= 1; continue
        o.append((y, d))
    return o


def ajoelhadas(baixo):
    """De lado: coxas de pé, joelhos no chão e as botas deitadas para trás, com um giro exato de 90 graus."""
    t = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); im, x, fundo = botas(baixo)[0]; bota = im.transpose(Image.ROTATE_270)
    for dx, longe in ((3, 1), (0, 0)):
        joelho = (x + 5 + dx, fundo - 3); _membro(t, [(x - 1 + dx, fundo - 11), joelho], longe); _membro(t, [joelho, (x - 5 + dx, fundo - 3)], longe); t.alpha_composite(escurecer(bota) if longe else bota, (int(x - 5 + dx - bota.width), fundo - bota.height + 1))
    return t


def remendo(t, tronco, desce):
    """Calça atrás da barra: quando o tronco desce, não sobra vão entre ela e as pernas."""
    px = tronco.load(); y = BARRA - 1
    for x in range(Q):
        if _marrom(px[x, y]):
            for j in range(desce + 3):
                t.putpixel((x, y + j), px[x, y])
