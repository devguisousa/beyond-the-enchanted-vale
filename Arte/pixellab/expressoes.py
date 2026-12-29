"""Expressões dos retratos das cenas, desenhadas por cima de cada original.

Só mexem no rosto: sobrancelha, pálpebra e boca. Cada pessoa tem as suas medidas em ROSTOS, tiradas do desenho dela com régua.
O que sai é coberto coluna por coluna com a cor que está logo acima e logo abaixo: a sombra do rosto continua onde estava, e o
contorno, o nariz e as rugas ficam de fora das medidas. Barba e bigode não têm a boca trocada.
"""
import math
import sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
TRACO, DENTRO, LINGUA = (26, 14, 22, 255), (92, 20, 34, 255), (206, 92, 94, 255)
EXPRESSOES = ("feliz", "triste", "surpresa", "brava", "fechada", "calma")

# olhos: caixa de cada um, com os cílios (x0, y0, x1, y1). fora: lado para onde a ponta de fora aponta
# cenho: caixa de cada sobrancelha e lado de dentro. boca: contorno do que sai, centro e meia-largura da nova. labio: cor do lábio de baixo
# sorri: a boca do original já sorri, e fica como está na alegria. torto: quanto a boca sobe de um lado para o outro, pela posição da cabeça
ROSTOS = {
    "morgana": dict(olhos=((81, 66, 89, 78, -1), (104, 65, 122, 80, 1)), cenho=((79, 58, 88, 65, 1), (98, 58, 112, 64, -1)), boca=(((89, 97), (100, 96), (109, 99), (109, 104), (101, 109), (94, 109), (92, 103), (90, 101)), 98, 101, 7), labio=(207, 122, 120), torto=.4, extra=((104, 64, 119, 70), (120, 72, 125, 77)), guarda=((122, 60, 126, 71),), tampa=(None, "testa"), testa=(92, 60)),
    "lina": dict(olhos=((63, 75, 77, 102, -1), (96, 76, 123, 103, 1)), cenho=None, boca=(((73, 113), (104, 113), (104, 119), (99, 129), (89, 136), (79, 136), (75, 124)), 88, 121, 9), sorri=True, torto=.6, extra=((118, 84, 125, 95), (59, 86, 64, 92)), guarda=((117, 70, 126, 80),)),
    "cecilia": dict(olhos=((87, 80, 96, 93, -1), (110, 77, 129, 91, 1)), cenho=None, boca=(((97, 104), (117, 102), (118, 108), (110, 115), (100, 115), (97, 110)), 106, 109, 6), labio=(222, 150, 140), sorri=True, torto=.8),
    "garrick": dict(tampa=(None, (250, 207, 157)), olhos=((86, 53, 91, 61, -1), (107, 53, 122, 61, 1)), cenho=((83, 47, 92, 52, 1), (103, 45, 125, 52, -1)), boca=None),
    "edith": dict(olhos=((63, 69, 71, 79, -1), (92, 68, 111, 79, 1)), cenho=((58, 57, 69, 65, 1), (88, 55, 116, 65, -1)), boca=(((74, 111), (90, 110), (106, 114), (107, 119), (98, 120), (86, 118), (75, 119)), 90, 115, 12), torto=.3, sombra=(171, 88, 79), colunas=True, tampa=((171, 88, 79), (245, 183, 143))),
    "ambrose": dict(olhos=((99, 55, 111, 62, -1), (123, 55, 136, 62, 1)), cenho=((97, 50, 112, 55, 1), (121, 50, 138, 55, -1)), boca=None),
    "rowan": dict(olhos=((71, 84, 81, 102, -1), (96, 83, 119, 103, 1)), cenho=((71, 77, 78, 81, 1), (90, 74, 112, 83, -1)), boca=(((77, 119), (88, 120), (100, 125), (100, 129), (88, 131), (80, 131), (78, 124)), 88, 124, 9), torto=.5, extra=((71, 85, 78, 101), (78, 92, 81, 101), (94, 83, 119, 91)), guarda=((81, 78, 85, 93), (113, 74, 121, 85))),
    "thorne": dict(olhos=((79, 65, 88, 75, -1), (103, 64, 120, 77, 1)), cenho=((77, 57, 87, 62, 1), (97, 57, 118, 63, -1)), boca=(((81, 100), (95, 102), (106, 103), (107, 109), (97, 114), (85, 114), (81, 108)), 94, 106, 10), torto=.6, beira=(86, (82, 115)), extra=((103, 63, 121, 72), (77, 65, 89, 72))),
    "miguel": dict(escuro=190, sobe=1, olhos=((61, 95, 78, 125, -1), (101, 94, 131, 127, 1)), cenho=((63, 81, 76, 90, 1), (100, 80, 130, 90, -1)), boca=(((79, 145), (92, 146), (109, 140), (111, 147), (100, 152), (82, 152)), 93, 148, 12), sorri=True, torto=.8, extra=((61, 98, 66, 118), (68, 95, 78, 103), (101, 94, 120, 104))),
    "dalva": dict(olhos=((103, 63, 127, 81, -1), (145, 65, 160, 82, 1)), cenho=((112, 54, 133, 60, 1), (145, 56, 159, 62, -1)), boca=(((120, 100), (126, 99), (145, 98), (149, 98), (150, 104), (143, 113), (131, 114), (124, 108), (119, 107)), 135, 105, 8), labio=(196, 92, 78), sorri=True, torto=-.6, extra=((102, 62, 128, 82), (144, 64, 160, 85)), guarda=((161, 60, 165, 90),)),
}


ESCURO = 160                                   # vermelho mínimo de uma pele; quem tem pelo claro sobe a régua


def luz(p):
    return p[0] * .4 + p[1] * .45 + p[2] * .15


def eh_pele(p):
    """Qualquer tom de pele destes retratos, inclusive o de sombra. Dourado de cabelo e vermelho de lábio não entram."""
    return p[3] and p[0] > ESCURO and p[0] >= p[1] and p[0] - p[2] > 12 and p[1] - p[2] < 62


def tom_de(im, caixa, folga=3, claro=True):
    """O tom de pele que mais aparece em volta. claro: não conta as sombras."""
    c = {}; x0, y0, x1, y1 = caixa
    for x in range(max(0, x0 - folga), min(im.width, x1 + folga + 1)):
        for y in range(max(0, y0 - folga), min(im.height, y1 + folga + 1)):
            p = im.getpixel((x, y))
            if eh_pele(p) and (not claro or luz(p) > 190 and p[0] - p[1] < 58):
                c[p] = c.get(p, 0) + 1
    return max(c, key=c.get) if c else tom_de(im, caixa, folga + 6, claro)


def tampa(im, r, k):
    q = (r.get("tampa") or (None, None))[k]; return im.getpixel(r["testa"]) if q == "testa" else q or tom_de(im, r["olhos"][k][:4])


def ponto(im, x, y, k):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < im.width and 0 <= y < im.height and im.getpixel((x, y))[3]:
        im.putpixel((x, y), tuple(k[:3]) + (255,))


def mistura(a, b, f):
    return tuple(round(x + (y - x) * f) for x, y in zip(a[:3], b[:3])) + (255,)


# ------------------------------------------------------------------ sobrancelha
def nao_vazia(im, x, y0, y1):
    return any(im.getpixel((x, y))[3] for y in range(y0, y1))


def sobrancelhas(im, r, dentro, fora):
    """Sobe (negativo) ou desce cada ponta. A de dentro é a que muda a emoção. Cada coluna anda inteira, e o lugar vago leva a cor vizinha."""
    for x0, y0, x1, y1, lado in r["cenho"] or ():
        solta = x1 + 1 if lado < 0 else x0 - 1; presa = any(not eh_pele(im.getpixel((solta, y))) for y in range(y0, y1)) and nao_vazia(im, solta, y0, y1); de_fora = 0 if presa else fora
        for x in range(x0, x1 + 1):
            corre = [y for y in range(y0, y1 + 1) if im.getpixel((x, y))[3] and not eh_pele(im.getpixel((x, y)))]
            if not corre:
                continue
            a = corre[0]; b = a
            while b + 1 in corre:
                b += 1
            t = (x - x0) / (x1 - x0); t = t if lado > 0 else 1 - t; d = max(-r.get("sobe", 9), round(de_fora + (dentro - de_fora) * t))
            if not d or a == y0 and not eh_pele(im.getpixel((x, y0 - 1))):    # encosta no cabelo: não se solta dele
                continue
            fio = [im.getpixel((x, y)) for y in range(a, b + 1)]; vago = im.getpixel((x, b + 1 if d < 0 else a - 1))
            if not eh_pele(vago):
                continue
            for y in range(a, b + 1):
                im.putpixel((x, y), vago)
            for y, k in zip(range(a, b + 1), fio):
                im.putpixel((x, y + d), k)


# ------------------------------------------------------------------ olhos
def dentro_do_olho(x, y, caixa):
    x0, y0, x1, y1, _ = caixa; cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0 + 1) / 2, (y1 - y0 + 1) / 2
    return abs((x - cx) / w) ** 2.6 + abs((y - cy) / h) ** 2.6 < 1.05


def linha_do_cilio(im, caixa, y, sobe, grossa=2, ponta=True):
    """Traço do olho fechado ou da pálpebra. sobe: arco para cima (positivo) ou para baixo. Afina nas pontas e termina num cílio."""
    x0, _, x1, _, fora = caixa; n = x1 - x0
    for x in range(x0, x1 + 1):
        t = (x - x0) / n; Y = y(x) - sobe * (1 - (2 * t - 1) ** 2)
        for j in range(grossa if .16 < t < .84 else 1):
            ponto(im, x, Y + j, TRACO)
    if ponta:
        x = x1 if fora > 0 else x0
        for k in (1, 2):
            q = (x + fora * k, round(y(x)) - (k if sobe <= 0 else -k + 1))
            if eh_pele(im.getpixel(q)):
                ponto(im, *q, TRACO)


def limpar_olho(im, r, k, pele):
    x0, y0, x1, y1, _ = r["olhos"][k]; guarda = r.get("guarda", ()); preso = lambda x, y: any(a <= x <= c and b <= y <= d for a, b, c, d in guarda)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if im.getpixel((x, y))[3] and dentro_do_olho(x, y, r["olhos"][k]) and not preso(x, y):
                im.putpixel((x, y), pele)
    for a, b, c, d in r.get("extra", ()):                                # cílios e dobras que passam da caixa
        if a <= x1 and c >= x0:
            for y in range(b, d + 1):
                for x in range(a, c + 1):
                    p = im.getpixel((x, y))
                    if p[3] and not preso(x, y) and (not eh_pele(p) or p[2] > 222):
                        im.putpixel((x, y), pele)


def fechar(im, r, sorrindo):
    """Olho fechado: a pálpebra é um tom só de pele. A dobra de leve, no alto, só no olho de perto."""
    for k, caixa in enumerate(r["olhos"]):
        x0, y0, x1, y1, fora = caixa; pele = tampa(im, r, k); sombra = r.get("sombra") or mistura(pele, (150, 74, 74), .34); h = y1 - y0; limpar_olho(im, r, k, pele)
        base = y0 + h * (.60 if sorrindo else .66)
        if sorrindo:
            linha_do_cilio(im, caixa, lambda x: base + h * .10, h * .30)
        else:
            linha_do_cilio(im, caixa, lambda x: base - h * .02, -h * .17)
            for x in range(x0 + 3, x1 - 2) if x1 - x0 > 14 else ():
                t = (x - x0) / (x1 - x0); ponto(im, x, y0 + h * .26 - h * .12 * (1 - (2 * t - 1) ** 2), sombra)


def baixar(im, r, quanto, cai):
    """Pálpebra de cima um pouco mais baixa. cai: positivo, a ponta de fora desce (tristeza); negativo, a de dentro (raiva)."""
    for k, caixa in enumerate(r["olhos"]):
        x0, y0, x1, y1, fora = caixa; pele = tampa(im, r, k); h = y1 - y0; meio = (x0 + x1) / 2; w = (x1 - x0) / 2
        y = lambda x: y0 + h * quanto + cai * h * .13 * (x - meio) / w * fora + h * .16 * ((x - meio) / w) ** 2
        for x in range(x0, x1 + 1):
            alto = [q for q in range(y0, y1 + 1) if im.getpixel((x, q))[3] and not eh_pele(im.getpixel((x, q)))]
            if not alto or y(x) <= alto[0]:
                continue
            for q in range(alto[0], min(alto[-1], round(y(x))) + 1):
                im.putpixel((x, q), pele)
            for j in range(2 if .12 < (x - x0) / (x1 - x0) < .88 else 1):
                if round(y(x)) + j <= alto[-1] + 1:
                    ponto(im, x, y(x) + j, TRACO)


# ------------------------------------------------------------------ boca
def sem_boca(im, contorno, liso=None, beira=None):
    """Apaga a boca. Em rosto de um tom só, com ele (liso). Nos outros, cada coluna recebe a cor da pele logo acima e logo abaixo."""
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(contorno, fill=1, outline=1); px = im.load(); q = m.load(); antes = im.copy().load()
    for x in range(min(p[0] for p in contorno), max(p[0] for p in contorno) + 1):
        ys = [y for y in range(im.height) if q[x, y] and antes[x, y][3]]
        if not ys:
            continue
        if liso:
            for y in ys:
                px[x, y] = antes[beira[1]] if beira and x < beira[0] - (y - ys[0]) // 4 else liso
            continue
        a, b = ys[0] - 1, ys[-1] + 1
        while not (eh_pele(antes[x, a]) and antes[x, a][1] > 80) and a > ys[0] - 5:
            a -= 1
        while not (eh_pele(antes[x, b]) and antes[x, b][1] > 80) and b < ys[-1] + 5:
            b += 1
        ca, cb = antes[x, a], antes[x, b]
        if not eh_pele(ca):
            ca = cb
        if not eh_pele(cb):
            cb = ca
        for y in ys:
            px[x, y] = ca if y < (ys[0] + ys[-1] + 1) / 2 else cb


def boca(im, r, tipo):
    if not r["boca"] or tipo is None:
        return
    contorno, cx, cy, w = r["boca"]; torto = r.get("torto", 0); labio = r.get("labio"); pele = tom_de(im, (cx - w, cy - 6, cx + w, cy + 8)); sem_boca(im, contorno, None if r.get("colunas") else pele, r.get("beira")); sombra = mistura(pele, (150, 74, 74), .34)
    reta = lambda t: cy - torto * t * w * .16                           # t de -1 a 1: a boca acompanha a inclinação do rosto
    larg, arco = {"sorriso": (1.0, -.30), "triste": (.72, .22), "firme": (.80, .06), "neutra": (.74, -.08), "aberta": (0, 0)}[tipo]
    if tipo == "aberta":
        a, h = max(3.2, w * .40), max(4.2, w * .50); Y = cy + 1
        for y in range(-int(h) - 2, int(h) + 3):
            for x in range(-int(a) - 2, int(a) + 3):
                d = (x / a) ** 2 + (y / h) ** 2
                if d < 1:
                    ponto(im, cx + x, Y + y, LINGUA if y > h * .42 else DENTRO)
                elif (abs(x) - 1) ** 2 / a ** 2 + y * y / h ** 2 < 1 or x * x / a ** 2 + (abs(y) - 1) ** 2 / h ** 2 < 1:
                    ponto(im, cx + x, Y + y, TRACO)
        for x in range(-2, 3):
            ponto(im, cx + x, Y + h + 2, labio or sombra)
        return
    L = w * larg; n = int(L * 2) * 2
    if labio:                                                           # o lábio de baixo continua com a cor dela
        for x in range(int(-L * .62), int(L * .62) + 1):
            t = x / L; Y = reta(t) - arco * w * (1 - t * t)
            for j in range(1, 2 + round(2.4 * (1 - (x / (L * .66)) ** 2))):
                ponto(im, cx + x, Y + j, labio)
    for i in range(n + 1):
        t = i / n * 2 - 1; Y = reta(t) - arco * w * (1 - t * t); ponto(im, cx + L * t, Y, TRACO)
        if abs(t) < .5 and tipo == "firme":
            ponto(im, cx + L * t, Y + 1, TRACO)
    if tipo == "sorriso":
        for s in (-1, 1):
            ponto(im, cx + s * (L + 1), reta(s) - 1, TRACO)
    if not labio:
        for x in range(-2, 3):
            ponto(im, cx + x, cy - arco * w + 4, sombra)


def expressao(im, nome, qual):
    global ESCURO
    im = im.copy(); r = ROSTOS[nome]; ESCURO = r.get("escuro", 160); f = max(1, (r["olhos"][1][3] - r["olhos"][1][1]) / 15)
    if qual == "feliz":
        sobrancelhas(im, r, -1, -1); fechar(im, r, True); boca(im, r, None if r.get("sorri") else "sorriso")
    elif qual == "triste":
        sobrancelhas(im, r, -round(1.7 * f), round(.8 * f)); baixar(im, r, .20, 1); boca(im, r, "triste")
    elif qual == "surpresa":
        sobrancelhas(im, r, -round(1.8 * f), -round(1.8 * f)); boca(im, r, "aberta")
    elif qual == "brava":
        sobrancelhas(im, r, round(1.5 * f), -1); baixar(im, r, .20, -1); boca(im, r, "firme")
    elif qual == "fechada":
        sobrancelhas(im, r, 0, 1); fechar(im, r, False); boca(im, r, "neutra")
    elif qual == "feliz_aberta":                                        # sorri de olhos abertos: o rosto de sempre de quem é alegre
        sobrancelhas(im, r, -1, -1); boca(im, r, "sorriso")
    elif qual == "calma":
        baixar(im, r, .12, .3); boca(im, r, "neutra")
    return im


if __name__ == "__main__":
    pasta, saida = sys.argv[1:3]; nomes = sys.argv[3:] or list(ROSTOS); W = Image.new("RGB", (7 * 330, len(nomes) * 300), (70, 90, 60))
    for j, n in enumerate(nomes):
        im = Image.open(f"{pasta}/{n}.png").convert("RGBA"); o = ROSTOS[n]["olhos"]; cx, cy = (o[0][0] + o[1][2]) // 2, o[0][1] + 20
        for i, q in enumerate((None,) + EXPRESSOES):
            c = (im if q is None else expressao(im, n, q)).crop((cx - 54, cy - 49, cx + 54, cy + 49)).resize((324, 294), 0); W.paste(c, (i * 330, j * 300), c)
    W.save(saida)
