"""Retratos grandes das cenas importantes e os quadros das lembranças.

Os originais, em original/retratos, são do PixelLab (create_image_pixflux, 1 geração cada). Aqui eles ganham as cores de cada
personagem no jogo e a mesma luz. Os quadros são montados com peças já aprovadas do vale, em tom de foto antiga.
"""
import colorsys
import math
import os
import random
import sys
from PIL import Image, ImageOps

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import expressoes  # noqa: E402

PROJ = os.path.join(m.AQUI, "..", "..", "Jogo", "Assets", "_Project")
ORIGEM = f"{m.ORI}/retratos"
LINHA = (18, 13, 26, 255)


def troca(im, regras):
    """regras: (matiz de, até, saturação mínima, função) em graus. Cada tom chapado muda uma vez só."""
    memo = {}; px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if not p[3]:
                continue
            if p not in memo:
                h, s, v = colorsys.rgb_to_hsv(*(k / 255 for k in p[:3])); H = h * 360; n = (H, s, v)
                for de, ate, minimo, f in regras:
                    if de <= H < ate and s >= minimo:
                        n = f(H, s, v); break
                memo[p] = tuple(round(k * 255) for k in colorsys.hsv_to_rgb((n[0] % 360) / 360, max(0, min(1, n[1])), max(0, min(1, n[2])))) + (255,)
            px[x, y] = memo[p]
    return im


def rugas(im):
    """A Dalva é avó: marcas em volta dos olhos, da boca e na testa, no tom de sombra da pele."""
    S = (190, 128, 108, 255); px = im.load()
    pele = lambda x, y: px[x, y][3] and px[x, y][0] > 200 and px[x, y][1] > 140 and px[x, y][2] > 110
    for pts in (((86, 92), (83, 95), (81, 99)), ((86, 97), (84, 101)), ((137, 88), (141, 91), (143, 95)), ((138, 94), (141, 98)), ((95, 100), (100, 103), (106, 103)), ((120, 98), (126, 99), (131, 97)), ((101, 112), (98, 117), (97, 123)), ((125, 109), (129, 114), (130, 120)), ((100, 62), (106, 60), (113, 61)), ((103, 68), (110, 66), (118, 67)), ((106, 132), (112, 134), (118, 132))):
        for a, b in zip(pts, pts[1:]):
            n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
            for i in range(n + 1):
                x, y = round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)
                if pele(x, y):
                    px[x, y] = S
    return im


CORES = {
    # vestido quase preto, xale verde-musgo e o roxo do cabelo do jogo
    "morgana": [(48, 80, .3, lambda h, s, v: (92, s * .52, v * .86)), (266, 300, .30, lambda h, s, v: (274, s * .24, v * .74) if v < .42 else (281, s * .80, v * .98)), (240, 266, .3, lambda h, s, v: (268, s * .62, v * .86))],
    "lina": [], "cecilia": [], "garrick": [], "edith": [], "ambrose": [], "rowan": [], "thorne": [], "miguel": [], "dalva": [(20, 45, .55, lambda h, s, v: (h, s * .72, v * .92))],
}


def sem_papel(im):
    """Tira o fundo claro que a geração deixou: só o que encosta na parte vazia."""
    px = im.load(); w, h = im.size; fila = [(x, y) for x in range(w) for y in range(h) if not px[x, y][3]]; visto = set(fila)
    while fila:
        x, y = fila.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < w and 0 <= q[1] < h and q not in visto and px[q][3] and px[q][0] > 225 and px[q][1] > 205 and px[q][2] > 180:
                visto.add(q); fila.append(q)
    for q in visto:
        px[q] = (0, 0, 0, 0)
    pessoa, resto = set(), {(x, y) for x in range(w) for y in range(h) if px[x, y][3]}
    while resto:                                                        # fica só o pedaço maior
        q = resto.pop(); grupo, fila = {q}, [q]
        while fila:
            x, y = fila.pop()
            for v in ((x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                if v in resto:
                    resto.discard(v); grupo.add(v); fila.append(v)
        if len(grupo) > len(pessoa):
            pessoa, grupo = grupo, pessoa
        for v in grupo:
            px[v] = (0, 0, 0, 0)
    return im


def retrato(nome):
    im = troca(Image.open(f"{ORIGEM}/{nome}.png").convert("RGBA"), CORES[nome])
    if nome == "rowan":
        im = sem_papel(im)
    if nome == "thorne":                                                # todos olham para a esquerda, para quem escuta
        im = ImageOps.mirror(im)
    if nome == "dalva":
        im = rugas(im)
    return im


# ------------------------------------------------------------------ quadros
SEPIA = [m.base.c(x) for x in ("#1d1420", "#3a2830", "#5c4240", "#85644f", "#ae8a63", "#d0b083", "#ead3a6", "#f8ebcb")]


def sepia(im):
    im = im.convert("RGBA"); px = im.load(); r = m.base.ruido(4, 3)
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3]:
                v = (p[0] * 3 + p[1] * 5 + p[2] * 2) / 10 / 255; px[x, y] = SEPIA[max(0, min(7, int(v * 8.6 + (r(x, y) - .5) * .5)))]
    return im


def riscar(im, x, y, sem=2):
    """O rosto foi riscado na foto, com força e mais de uma vez."""
    r = random.Random(sem)
    for k in range(9):
        a = r.uniform(-.9, .5); l = r.uniform(7, 12); ox, oy = x + r.uniform(-2, 2), y + r.uniform(-4, 4)
        for i in range(int(-l), int(l) + 1):
            X, Y = int(ox + math.cos(a) * i), int(oy + math.sin(a) * i)
            for e in (0, 1):
                if 0 <= X < im.width and 0 <= Y + e < im.height:
                    im.putpixel((X, Y + e), SEPIA[7] if e == 0 or k % 2 else SEPIA[5])
    return im


NOITE = [m.base.c(x) for x in ("#07080f", "#0e1220", "#161d33", "#202c48", "#2f4160", "#4a6280", "#7f9cae", "#cfe0de")]


def noturno(im, lua=(172, 30)):
    """A mesma tarde, às três da manhã: poucos tons de azul, e a luz de uma lua baixa."""
    im = im.convert("RGBA"); px = im.load(); r = m.base.ruido(4, 3)
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]; v = (p[0] * 3 + p[1] * 5 + p[2] * 2) / 10 / 255; ceu = p[0] > 225 and p[2] > 160 and y < 100
            if ceu:
                d = math.hypot(x - lua[0], y - lua[1]); px[x, y] = NOITE[7] if d < 11 else NOITE[6] if d < 12.5 else NOITE[3] if d < 30 + 4 * r(x, y) else NOITE[2] if d < 62 + 8 * r(x, y) else NOITE[1]
            else:
                luz = max(0, 1 - math.hypot(x - 120, (y - 150) * 1.6) / 190); px[x, y] = NOITE[max(0, min(6, int(v * 4.4 + luz * 1.5 - .4 + (r(x, y) - .5) * .6)))]
    g = random.Random(8)
    for _ in range(26):
        x, y = g.randrange(8, im.width - 8), g.randrange(8, 60)
        if px[x, y] == NOITE[1]:
            px[x, y] = NOITE[6] if g.random() < .4 else NOITE[4]
    return im


def balanco(w=330, h=190, quadros=8, noite=False):
    """Duas crianças e um balanço, em uma tarde que alguém fotografou. Oito quadros de um vaivém lento."""
    import objetos_vila as ov
    V = f"{PROJ}/Art/Environments/Valley"; abre = lambda n: Image.open(f"{V}/{n}.png").convert("RGBA"); C = lambda n: Image.open(f"{PROJ}/Art/Characters/{n}/{n.lower()}.png").convert("RGBA"); L = []
    fundo = Image.new("RGBA", (w, h), m.base.c("#e6d6a0")); r = random.Random(12); n1 = m.base.ruido(9, 26); n2 = m.base.ruido(3, 5)
    for x in range(w):                                                  # céu, morro longe e chão
        a = int(66 + 16 * math.sin(x / 47) + 9 * math.sin(x / 19 + 1)); b = int(100 + 5 * math.sin(x / 31 + 2))
        for y in range(h):
            fundo.putpixel((x, y), m.base.c("#e9dcae") if y < a and n1(x, y * 2) < .56 else m.base.c("#f3ead0") if y < a else m.base.c("#a8ae78") if y < b else m.base.c("#8ea05c") if n2(x, y) > .42 else m.base.c("#7b8e50"))
    for n, x, y in (("arvore5", 18, 118), ("arvore7", 78, 112), ("arvore3", 300, 122), ("arvore1", 332, 150), ("arbusto2", 122, 116), ("arbusto1", 262, 130)):
        a = abre(n); fundo.alpha_composite(a, (max(0, x - a.width // 2), max(0, y - a.height))) if x - a.width // 2 >= 0 else fundo.alpha_composite(a.crop((a.width // 2 - x, 0, a.width, a.height)), (0, max(0, y - a.height)))
    for _ in range(46):
        x, y = r.randrange(6, w - 6), r.randrange(124, h - 4); fundo.alpha_composite(abre(r.choice(("capim1", "capim2", "flores1", "flores3"))), (x, y - 8)) if x < w - 30 else None
    for q in range(quadros):
        im = fundo.copy(); k = q * 16 // quadros; arv = ov.balanco(k); vai = 3.2 * math.sin(k / 16 * 2 * math.pi); ax, ay = 150, h - 6 - arv.height
        im.alpha_composite(arv, (ax, max(0, ay))) if ay >= 0 else im.alpha_composite(arv.crop((0, -ay, arv.width, arv.height)), (ax, 0))
        if noite:                                                       # ninguém no balanço, e ele não para
            im = noturno(im); o = im.load()
            for x in range(w):
                for y in range(h):
                    e = min(x, y, w - 1 - x, h - 1 - y)
                    if e < 4:
                        o[x, y] = LINHA if e in (0, 3) else m.base.c("#6d5a72")
            L.append(im); continue
        senta = C("Clara").crop((0, 0, 80, 80)); im.alpha_composite(senta, (int(ax + 25 + vai - 40), int(ay + 139 - 60))); empurra = C("Miguel").crop((0, 2 * 80, 80, 3 * 80)); im.alpha_composite(empurra, (ax - 60 + (1 if vai > 0 else 0), ay + 139 - 50))
        im = sepia(im); im = riscar(im, int(ax + 25 + vai), int(ay + 139 - 60 + 33)); L.append(moldura(im))
    return L


def moldura(im):
    """Papel de foto: borda clara, canto dobrado e manchas de dedo."""
    w, h = im.size; o = im.copy(); r = m.base.ruido(21, 9)
    for y in range(h):
        for x in range(w):
            d = min(x, y, w - 1 - x, h - 1 - y)
            if d < 7:
                o.putpixel((x, y), LINHA if d == 0 else SEPIA[7] if r(x, y) > .38 else SEPIA[6])
            elif d == 7:
                o.putpixel((x, y), SEPIA[2])
            elif r(x + 60, y) > .80:
                p = o.getpixel((x, y)); o.putpixel((x, y), tuple(int(v * .88) for v in p[:3]) + (255,))
    for i in range(15):                                                 # canto dobrado
        for j in range(15 - i):
            o.putpixel((w - 1 - i, j), (0, 0, 0, 0))
        o.putpixel((w - 1 - i, 14 - i), SEPIA[1]); [o.putpixel((w - 1 - i - e, 14 - i + e), SEPIA[5]) for e in range(1, 5) if 14 - i + e < 15]
    return o


def linhas():
    """Tela antiga: uma linha escura e fina a cada três."""
    o = Image.new("RGBA", (4, 3), (0, 0, 0, 0)); [o.putpixel((x, 2), (6, 4, 14, 46)) for x in range(4)]; return o


def caixa():
    """Caixa escura das cenas, com fio duplo e cantos de latão. 24x24, em nove partes."""
    o = Image.new("RGBA", (24, 24), (15, 11, 24, 244)); A, B = m.base.c("#6d5a72"), m.base.c("#c9a45a")
    for i in range(24):
        for a, k in ((0, LINHA), (1, A), (2, LINHA)):
            for p in ((i, a), (i, 23 - a), (a, i), (23 - a, i)):
                if a <= i <= 23 - a:
                    o.putpixel(p, k)
    for x, y in ((1, 1), (22, 1), (1, 22), (22, 22)):
        for i in range(4):
            o.putpixel((x + (i if x == 1 else -i), y), B); o.putpixel((x, y + (i if y == 1 else -i)), B)
    return o


def exportar():
    P = f"{PROJ}/Art/UI/Portraits"; os.makedirs(P, exist_ok=True)
    for n in CORES:
        im = retrato(n); im.save(f"{P}/{n}.png"); [expressoes.expressao(im, n, q).save(f"{P}/{n}_{q}.png") for q in expressoes.EXPRESSOES]
    import retratos_vila as vila
    for n in vila.PESSOAS:                                              # o resto do vilarejo, montado a partir destes
        vila.retrato(n).save(f"{P}/{n}.png"); [vila.retrato(n, q).save(f"{P}/{n}_{q}.png") for q in expressoes.EXPRESSOES]
    for i, q in enumerate(balanco()):
        q.save(f"{P}/quadro_balanco_{i}.png")
    for i, q in enumerate(balanco(noite=True)):
        q.save(f"{P}/quadro_balanco_noite_{i}.png")
    linhas().save(f"{PROJ}/Art/UI/Frames/cena_linhas.png"); caixa().save(f"{PROJ}/Art/UI/Frames/cena_caixa.png")
    s = Image.new("RGBA", (7, 5), (0, 0, 0, 0)); [s.putpixel((x, y), (214, 190, 132, 255)) for y in range(4) for x in range(y, 7 - y)]; s.save(f"{PROJ}/Art/UI/Frames/cena_seta.png")


if __name__ == "__main__":
    exportar(); P = f"{PROJ}/Art/UI/Portraits"; F = f"{PROJ}/Art/UI/Frames"; s = Image.new("RGBA", (1290, 730), (0, 0, 0, 255))
    for k, (q, n) in enumerate((("quadro_balanco_0", None), ("quadro_balanco_2", "dalva"), (None, "morgana"), (None, "lina"))):
        t = Image.new("RGBA", (640, 360), (12, 9, 20, 255)); t.alpha_composite(Image.open(f"{P}/{q}.png"), (24, 36)) if q else None; t.alpha_composite(Image.open(f"{P}/{n}.png"), (384, 24)) if n else None
        c = Image.open(f"{F}/cena_caixa.png"); b = Image.new("RGBA", (592, 86), (15, 11, 24, 244)); t.alpha_composite(b, (24, 258)); s.alpha_composite(t, (k % 2 * 648, k // 2 * 368))
    s.convert("RGB").save(sys.argv[1])
