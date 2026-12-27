"""Olhos e barbas dos personagens feitos a partir do herói.

O herói original tem olhos de dois pixels, um preto e um branco. Aqui eles ganham cílio,
pupila, íris com cor própria e um branco mais suave. A posição é achada em cada quadro
pelo desenho original, então vale para todas as animações.
"""
import sys

sys.dont_write_bytecode = True

CILIO, PUPILA = (52, 28, 32), (30, 18, 28)
BRANCO, SOMBRA = (250, 244, 236), (206, 200, 208)


def _claro(p):
    return p[3] and p[0] > 225 and p[1] > 215 and p[2] > 205


def _escuro(p):
    return p[3] and sum(p[:3]) < 110


def achar_olhos(q, d):
    """Lista de olhos: (x do branco, x da pupila, y de cima, brancos soltos). d: 0 sul, 1 sudeste, 2 leste."""
    if d > 2:
        return []
    bb = q.getbbox(); topo = bb[1]
    brancos = [(x, y) for y in range(topo + 9, topo + 15) for x in range(bb[0] + 4, bb[2] - 3) if _claro(q.getpixel((x, y))) and (_escuro(q.getpixel((x - 1, y))) or _escuro(q.getpixel((x + 1, y))) or _claro(q.getpixel((x, y - 1))) or _claro(q.getpixel((x, y + 1))))]
    grupos = []
    for x, y in sorted(brancos):
        if grupos and x - grupos[-1][-1][0] <= 3:
            grupos[-1].append((x, y))
        else:
            grupos.append([(x, y)])
    meio, olhos = (bb[0] + bb[2]) / 2, []
    for g in grupos[:2]:
        xs = [x for x, _ in g]; xb = max(sorted(set(xs)), key=xs.count); y0 = min(y for x, y in g if x == xb)
        if d == 0:
            esquerdo = sum(xs) / len(xs) < meio; xp = xb + (1 if esquerdo else -1)
        elif d == 2:
            xp = xb + 1
        else:
            perto = len(grupos) == 1 or g is grupos[0]; xp = xb + (1 if perto else -1)
        olhos.append((xb, xp, y0, [p for p in g if p[0] != xb]))
    return olhos


def pintar_olhos(o, olhos, q, iris, dy=0, fechado=False):
    """Pinta os olhos em o. Só mexe onde o rosto está à mostra: cabelo e chapéu continuam por cima."""
    def pele(x, y):
        return next((o.getpixel((x + i, y + dy + j)) for j in (1, 2, 0) for i in (0, 1, -1) if 150 < sum(o.getpixel((x + i, y + dy + j))[:3]) and o.getpixel((x + i, y + dy + j))[0] > o.getpixel((x + i, y + dy + j))[2] + 14), None)

    def visivel(x, y):
        a, b = o.getpixel((x, y + dy)), q.getpixel((x, y))
        return a[3] and (a[:3] == b[:3] or _claro(a) or _escuro(a))
    for xb, xp, y0, soltos in olhos:
        fora = xb - (xp - xb); tom = pele(xp, y0 + 1)
        aberto = o.getpixel((xb, y0 + 1 + dy))[:3] == BRANCO              # olho já pintado, para fechar
        if not tom or not (aberto if fechado else visivel(xb, y0) and visivel(xb, y0 + 1)):
            continue
        sombra = tuple(int(v * k) for v, k in zip(tom[:3], (.80, .70, .72))) + (255,)
        for x, y in soltos:
            o.putpixel((x, y + dy), tom)
        borda = not q.getpixel((fora - (xp - xb), y0))[3]              # o de fora é o contorno do rosto?
        if fechado:
            for x in (xb, xp):
                o.putpixel((x, y0 + dy), tom); o.putpixel((x, y0 + 1 + dy), CILIO + (255,))
            for x in (xb, xp):
                o.putpixel((x, y0 - 1 + dy), sombra)
            if not borda and _escuro(q.getpixel((fora, y0))):
                o.putpixel((fora, y0 + dy), tom); o.putpixel((fora, y0 + 1 + dy), sombra)
            continue
        for x in (xb, xp):                                             # cílio, na linha de cima
            if sum(o.getpixel((x, y0 - 1 + dy))[:3]) > 110:
                o.putpixel((x, y0 - 1 + dy), CILIO + (255,))
        o.putpixel((xb, y0 + dy), SOMBRA + (255,)); o.putpixel((xb, y0 + 1 + dy), BRANCO + (255,))
        o.putpixel((xp, y0 + dy), PUPILA + (255,)); o.putpixel((xp, y0 + 1 + dy), iris + (255,))
        if not borda and _escuro(q.getpixel((fora, y0))) and visivel(fora, y0):
            o.putpixel((fora, y0 + dy), CILIO + (255,)); o.putpixel((fora, y0 + 1 + dy), sombra)
    return o


# 1 claro a 4 escuro, m boca, . vazio. A primeira linha fica logo abaixo dos olhos.
BARBAS = {
    "cheia": (("..2.......3..", ".122.112.334.", ".12112122334.", ".1122mmm2334.", ".11212122334.", "..121122334..", "...1212334...", "....12234...."),
              ("2.........", "21...12.23", "2112112233", "12122mm234", "1121221234", ".121122334", "..1212334.", "...12234.."),
              ("2......", "21..122", "2112123", "12122mm", "1121223", ".121234", "..1234.", "...23..")),
    "longa": (("..1.......2..", ".112.112.233.", ".12111122233.", ".1211mmm2323.", ".12112113233.", ".12113212323.", "..1213212323.", "..121321233..", "..11213213...", "...1213213...", "...1212323...", "....12132....", "....1213.....", ".....123.....", "......2......"),
              ("1.........", "12..112.23", "1211112233", "12112mm323", "1211213233", ".121321323", ".121321233", "..12132123", "..1213213.", "...121323.", "...12132..", "....1213..", ".....123..", "......2..."),
              ("1......", "12..112", "1211123", "12112mm", "1211323", ".121323", ".121323", "..12132", "..1213.", "...123.", "...12..", "....2..")),
    "curta": ((".............", ".2...112...3.", ".22312122333.", ".2223mmm3233.", "..2212122334.", "...22122334..", "....22334...."),
              ("..........", "2....11.22", "2233121223", "22233mm333", ".222122334", "..2212334.", "...22334.."),
              (".......", "2...112", "2231223", "22233mm", ".222234", "..2234.")),
}
BOCA = (120, 52, 50)


def barba(o, q, d, tons, estilo):
    """Costeletas, bigode, boca e mechas. Luz à esquerda, como no resto do desenho."""
    if d > 2:
        return
    olhos = achar_olhos(q, d)
    if not olhos:
        return
    des = BARBAS[estilo][d]; y = max(e[2] for e in olhos) + (3 if d == 2 else 2)
    if d == 0:
        x0 = round(sum(e[1] for e in olhos) / len(olhos)) - 6
    else:                                                              # de lado, a frente do rosto é o limite
        frente = [x for x in range(28, 58) if (lambda p: p[3] and p[0] > 190 and p[1] > 125 and p[0] - p[2] > 25)(q.getpixel((x, y - 1)))]
        if not frente:
            return
        x0 = max(frente) - len(des[0]) + (1 if d == 1 else 2)
    px = {}
    for j, lin in enumerate(des):
        for i, k in enumerate(lin):
            if k != "." and (o.getpixel((x0 + i, y + j))[3] or j > 3):
                px[(x0 + i, y + j)] = BOCA if k == "m" else tons[int(k) - 1]
    for (a, c) in px:                                                  # contorno só embaixo e na frente, para soltar da roupa
        for i, j in ((0, 1), (1, 0), (-1, 0)):
            p = (a + i, c + j)
            if p not in px and c - y > 4:
                o.putpixel(p, tuple(int(v * .5) for v in tons[-1]) + (255,))
    for p, cor in px.items():
        o.putpixel(p, tuple(cor) + (255,))


def folha_olhos(folha, original, iris, linhas=None):
    """Aplica os olhos em uma folha inteira. A cada cinco linhas, as direções se repetem."""
    o = folha.copy(); Q = 80
    for l in range(folha.height // Q):
        for i in range(folha.width // Q):
            c = (i * Q, l * Q, i * Q + Q, l * Q + Q); q = original.crop(c)
            if q.getbbox():
                o.paste(pintar_olhos(folha.crop(c), achar_olhos(q, l % 5), q, iris), c[:2])
    return o


def piscar(folha, original, dy=0):
    """Cinco quadros parados de olhos fechados, um por direção."""
    from PIL import Image
    Q = 80; o = Image.new("RGBA", (Q * 5, Q), (0, 0, 0, 0))
    for d in range(5):
        c = (0, d * Q, Q, d * Q + Q); q = original.crop(c)
        o.paste(pintar_olhos(folha.crop(c), achar_olhos(q, d), q, PUPILA, dy, True), (d * Q, 0))
    return o
