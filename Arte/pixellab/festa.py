"""Peças da Festa da Colheita: bandeirinhas, mesa de tortas, fogueira e a corda que as crianças batem."""
import math
import random
import sys
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

c, LINHA = m.base.c, m.base.c("#1a141f")
VERM, OURO, AZUL, LINHO = [[c(x) for x in t] for t in (("#d8604e", "#b03a3e", "#7a2636"), ("#eec468", "#cf9640", "#8e5f2e"), ("#6fa3a6", "#457683", "#2b4c5e"), ("#f4ead0", "#dcc79c", "#a88c6c"))]
MAD = [c(x) for x in ("#c08a58", "#96643f", "#6c4532", "#472e2c")]


def tela(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def bandeirinhas(w=224, quadros=8, semente=1):
    """Barbante com bandeiras de retalho, cada uma de um tamanho. Balança de leve."""
    r = random.Random(semente); B = [(x, r.choice((VERM, OURO, AZUL, LINHO)), r.randrange(9, 13), r.randrange(10, 15), r.random() * 6) for x in range(10, w - 14, 15)]; L = []
    for q in range(quadros):
        t = tela(w, 52); f = q / quadros * 2 * math.pi; barriga = lambda x: 5 + 22 * (1 - ((x - w / 2) / (w / 2)) ** 2) + .8 * math.sin(f + x * .03); ant = None
        for x, tom, larg, alto, fase in B:
            if tom is ant:
                tom = OURO if tom is not OURO else VERM
            ant = tom; vai = 1.6 * math.sin(f + fase)
            for j in range(alto):
                g = larg * (1 - j / alto); a = x + (larg - g) / 2 + vai * (j / alto) ** 1.4
                for i in range(int(round(a)), int(round(a + g)) + 1):
                    y = int(barriga(i)) + 1 + j; t.putpixel((i, y), tom[0 if i < a + g * .4 and j < alto - 3 else 1 if j < alto - 2 else 2])
        t = m.base.contornar(t, LINHA)
        for x in range(w):
            t.putpixel((x, int(barriga(x))), c("#5a4038")); t.putpixel((x, int(barriga(x)) + 1), LINHA) if t.getpixel((x, int(barriga(x)) + 1))[3] == 0 else None
        L.append(t)
    return L


def mesa():
    """Mesa comprida com toalha, tortas, abóbora e jarra."""
    t = tela(112, 62); d = ImageDraw.Draw(t); n = m.base.ruido(5, 6)
    for x in (12, 94):
        d.rectangle((x, 40, x + 5, 57), fill=MAD[2]); d.line((x, 40, x, 57), fill=MAD[1]); d.line((x + 5, 40, x + 5, 57), fill=MAD[3])
    for y in range(22, 48):                                             # toalha: tampo e caimento em ondas
        for x in range(4, 108):
            borda = 42 + 3 * math.sin(x * .32) + 1.5 * math.sin(x * .9)
            if y < 33:
                t.putpixel((x, y), LINHO[0] if n(x, y) < .62 else LINHO[1])
            elif y < borda:
                k = math.sin(x * .32 + 1.2); listra = y in (int(borda) - 4, int(borda) - 5); t.putpixel((x, y), (VERM[0 if k > .2 else 1] if listra else LINHO[0 if k > .5 else 1 if k > -.5 else 2]))
    t = m.base.contornar(t, LINHA); d = ImageDraw.Draw(t); d.line((5, 33, 106, 33), fill=LINHO[2])

    def torta(x, y, rec):
        s = tela(24, 16); e = ImageDraw.Draw(s); e.ellipse((2, 5, 21, 14), fill=MAD[1]); e.ellipse((2, 3, 21, 11), fill=OURO[1]); e.ellipse((4, 4, 19, 10), fill=rec[1]); e.ellipse((5, 4, 14, 8), fill=rec[0])
        for k in range(-2, 3):
            e.line((11 + k * 4, 4, 9 + k * 4, 10), fill=OURO[0])
        s = m.base.contornar(s, LINHA); t.alpha_composite(s, (x, y))
    torta(8, 14, VERM); torta(72, 15, (c("#e08a3c"), c("#b8622e"))); torta(46, 19, (c("#8a5aa0"), c("#5c3a72")))
    s = tela(26, 24); e = ImageDraw.Draw(s); [e.ellipse(b, fill=k) for b, k in (((2, 7, 23, 21), c("#b8622e")), ((4, 7, 16, 20), c("#dc8636")), ((9, 6, 16, 20), c("#efa552")))]; e.rectangle((11, 2, 13, 7), fill=c("#5f7a42")); t.alpha_composite(m.base.contornar(s, LINHA), (28, 3))
    s = tela(16, 22); e = ImageDraw.Draw(s); e.rectangle((3, 4, 10, 18), fill=AZUL[1]); e.rectangle((3, 4, 5, 18), fill=AZUL[0]); e.rectangle((9, 4, 10, 18), fill=AZUL[2]); e.arc((8, 7, 14, 14), 270, 90, fill=AZUL[2], width=2); t.alpha_composite(m.base.contornar(s, LINHA), (94, 6))
    return t


def mastro():
    """Pau fincado no chão, com fita no alto, para prender as bandeirinhas."""
    t = tela(20, 92); d = ImageDraw.Draw(t); d.rectangle((8, 6, 11, 88), fill=MAD[1]); d.line((8, 6, 8, 88), fill=MAD[0]); d.line((11, 6, 11, 88), fill=MAD[2])
    for y in range(12, 86, 9):
        d.line((8, y, 11, y - 3), fill=VERM[1])
    d.rectangle((7, 3, 12, 6), fill=OURO[1]); d.polygon([(12, 8), (17, 12), (14, 15), (12, 11)], fill=VERM[0]); return m.base.contornar(t, LINHA)


def fogueira(quadros=8):
    """Toras cruzadas e fogo de línguas largas."""
    L = []; r = random.Random(3); LING = [(r.uniform(-14, 14), r.uniform(12, 25), r.uniform(3, 5.5), r.random() * 6) for _ in range(9)] + [(1, 32, 6.5, 0)]
    COR = [c(x) for x in ("#fff6d0", "#ffd267", "#f79436", "#d9502c", "#8c2430")]
    for q in range(quadros):
        t = tela(56, 64); f = q / quadros * 2 * math.pi; mapa = {}
        for x0, alto, larg, fase in LING:
            h = alto * (1 + .16 * math.sin(f + fase))
            for j in range(int(h)):
                u = j / h; g = larg * (1 - u) ** .7 * (1.15 if u < .3 else 1); a = 28 + x0 * (1 - u * .5) + 3.2 * u * math.sin(f + fase + u * 4)
                for i in range(int(a - g), int(a + g) + 1):
                    e = abs(i - a) / max(1, g); k = 4.2 * (.55 * u + .6 * e) - (alto > 30) * .5; p = (i, 50 - j)
                    mapa[p] = min(mapa.get(p, 9), k)
        s = tela(56, 64)
        for (x, y), k in mapa.items():
            if 0 <= x < 56 and 0 <= y < 64:
                s.putpixel((x, y), COR[max(0, min(4, int(k)))])
        toras = tela(56, 64); d = ImageDraw.Draw(toras)
        for a, b_ in (((6, 56), (44, 47)), ((50, 56), (12, 47)), ((14, 59), (42, 58))):
            d.line((*a, *b_), fill=MAD[2], width=7); d.line((a[0], a[1] - 2, b_[0], b_[1] - 2), fill=MAD[1], width=2)
            d.ellipse((a[0] - 3, a[1] - 3, a[0] + 3, a[1] + 3), fill=MAD[0]); d.point(a, MAD[2])
        t.alpha_composite(m.base.contornar(toras, LINHA)); t.alpha_composite(s); frente = tela(56, 64); d = ImageDraw.Draw(frente); d.line((12, 58, 44, 58), fill=MAD[2], width=6); d.line((12, 56, 44, 56), fill=c("#e08a4c"), width=1); t.alpha_composite(m.base.contornar(frente, LINHA)); L.append(t)
    return L


def corda(quadros=16, w=112, h=84):
    """Volta completa da corda, vista de lado. No quadro 8, ela raspa no chão."""
    L = []
    for q in range(quadros):
        t = tela(w, h); meio = -34 * math.cos(q / quadros * 2 * math.pi); ant = None
        for x in range(2, w - 2):
            u = (x - 2) / (w - 5); y = int(round(42 + meio * (1 - (2 * u - 1) ** 2) ** .8)); ys = range(min(ant, y), max(ant, y) + 1) if ant is not None else (y,)
            for j in ys:
                t.putpixel((x, j), c("#e8cf94") if (x + j) % 4 < 2 else c("#b88c54")); t.putpixel((x, min(h - 1, j + 1)), LINHA) if t.getpixel((x, min(h - 1, j + 1)))[3] == 0 else None
            ant = y
        L.append(t)
    return L


def exportar(proj):
    P = f"{proj}/Art/Environments/Village"
    for n, L in (("bandeirinhas", bandeirinhas()), ("fogueira", fogueira()), ("corda", corda())):
        for i, q in enumerate(L):
            q.save(f"{P}/{n}_{i:02}.png")
    mesa().save(f"{P}/mesa_festa.png"); mastro().save(f"{P}/mastro.png")


if __name__ == "__main__":
    s = Image.new("RGBA", (460, 170), (138, 186, 116, 255)); s.alpha_composite(bandeirinhas()[2], (4, 4)); s.alpha_composite(mesa(), (6, 90)); s.alpha_composite(fogueira()[1], (140, 88)); s.alpha_composite(corda()[6], (210, 80)); s.alpha_composite(corda()[1], (330, 70))
    import moradores; v = moradores.folha("viajante"); [s.alpha_composite(v.crop((20, d * 80 + 4, 62, d * 80 + 66)), (236 + k * 50, 2)) for k, d in enumerate((0, 1, 2, 4))]
    s.resize((s.width * 3, s.height * 3), 0).convert("RGB").save(sys.argv[1])
