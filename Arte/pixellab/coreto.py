"""O coreto que sumiu da praça (capítulo 2): o desenho inteiro, as marcas no chão, a foto, o caderno e os ícones.

Telhas, pedras e madeira saem das casas já aprovadas do vilarejo, para o coreto ser do mesmo lugar.
"""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import retratos as ret  # noqa: E402

ARTE = os.path.join(m.AQUI, "..", "..", "Jogo", "Assets", "_Project", "Art")
VILA, VALE, QUADROS = f"{ARTE}/Environments/Village", f"{ARTE}/Environments/Valley", f"{ARTE}/UI/Portraits"
LINHA = (18, 11, 28, 255)
MAD = [(62, 36, 38, 255), (96, 58, 46, 255), (134, 84, 56, 255), (172, 114, 70, 255)]
abre = lambda p: Image.open(p).convert("RGBA")


def poste(im, x, topo, base, larg=6, longe=False):
    tons = MAD[:3] if longe else MAD[1:]
    r = random.Random(x * 7)
    for y in range(topo, base):
        for i in range(-1, larg + 1):
            c = LINHA if i in (-1, larg) else tons[2] if i == 1 else tons[0] if i == larg - 1 else tons[1]
            if c != LINHA and r.random() < .07:
                c = tons[0]
            im.putpixel((x + i, y), c)


def coreto():
    """Oito lados, seis esteios à vista, telhado em ponta e degrau de pedra. 136x142, com a base embaixo."""
    w, h = 136, 142; im = Image.new("RGBA", (w, h)); casa = abre(f"{VILA}/moradia1.png"); telha = abre(f"{VILA}/loja.png")
    # base de pedra: uma faixa do alicerce da casa, dobrada em três faces
    faixa = casa.crop((96, 165, 172, 178))
    for x in range(10, 126):
        sobe = 0 if 36 <= x <= 99 else round((36 - x if x < 36 else x - 99) * .28)
        for y in range(13):
            p = faixa.getpixel(((x * 1) % 70, y)); f = 1 if 36 <= x <= 99 else .86 if x < 36 else .68
            im.putpixel((x, 124 + y - sobe), tuple(int(v * f) for v in p[:3]) + (255,))
        im.putpixel((x, 137 - sobe), LINHA); im.putpixel((x, 123 - sobe), LINHA)
        for y in range(116, 123):                                       # o tablado, visto um pouco de cima
            if 14 <= x <= 121:
                im.putpixel((x, y - sobe // 2), MAD[2] if (y + x // 40) % 3 else MAD[1])
    for x, t in ((33, 60), (97, 60)):
        poste(im, x, t, 112, 5, True)
    for x, b in ((13, 118), (117, 118)):
        poste(im, x, 58, b)
    for x in range(14, 122):                                            # guarda-corpo, aberto no meio
        if 52 <= x <= 83:
            continue
        for y, c in ((97, LINHA), (98, MAD[3]), (99, MAD[2]), (100, LINHA), (113, LINHA), (114, MAD[1]), (115, LINHA)):
            im.putpixel((x, y), c)
        if x % 6 == 2:
            for y in range(101, 113):
                im.putpixel((x, y), MAD[2]); im.putpixel((x + 1, y), LINHA)
    for x in (46, 84):
        poste(im, x, 58, 122)
    degrau = casa.crop((42, 175, 91, 189))
    im.alpha_composite(degrau, (43, 127))
    # telhado: as telhas da loja, em três águas
    beira = lambda x: 58 + round(5 * (1 - abs(x - 68) / 68))
    for x in range(1, w - 1):
        d = abs(x - 68) / 67; topo = 10 + round(46 * d ** 1.18)
        for y in range(topo, beira(x)):
            tx = 6 + x if x < 56 else 70 + x; p = telha.getpixel((min(190, tx), 4 + (y - 8) % 74)); meio = 22 + (y - 10) * .42
            f = 1.0 if abs(x - 68) < meio else 1.1 if x < 68 else .72
            c = p[:3] if p[3] else (90, 40, 40)
            if abs(abs(x - 68) - meio) < .8:
                c, f = LINHA[:3], 1
            im.putpixel((x, y), tuple(min(255, int(v * f)) for v in c) + (255,))
        im.putpixel((x, topo - 1), LINHA); im.putpixel((x, beira(x)), LINHA)
        for y, c in ((1, MAD[2]), (2, MAD[1]), (3, LINHA)):
            im.putpixel((x, beira(x) + y), c)
    for y, l in ((1, 1), (2, 2), (3, 2), (4, 1), (5, 0), (6, 1), (7, 1), (8, 2), (9, 3)):       # a ponta
        for i in range(-l - 1, l + 2):
            im.putpixel((68 + i, y), LINHA if abs(i) == l + 1 else (206, 168, 84, 255) if i <= 0 else (150, 108, 56, 255))
    r = random.Random(4)                                                # bandeirinhas na beira
    for k, x in enumerate(range(20, 116, 9)):
        c = ((190, 74, 62, 255), (226, 186, 96, 255), (92, 136, 150, 255), (232, 220, 190, 255))[(k + r.randrange(2)) % 4]
        y0 = beira(x) + 4 + (1 if k % 2 else 0)
        for j in range(5):
            for i in range(-(4 - j) // 2 - 1, (4 - j) // 2 + 2):
                im.putpixel((x + i, y0 + j), c)
    return im


def marcas():
    """O que sobrou: seis tocos serrados rente ao chão e o mato mais ralo no meio. 124x56."""
    w, h = 124, 56; im = Image.new("RGBA", (w, h)); r = random.Random(9); n = m.base.ruido(5, 7)
    for y in range(h):
        for x in range(w):
            d = math.hypot((x - 62) / 58, (y - 28) / 24) + (n(x, y) - .5) * .34
            if .84 < d < 1.0 and r.random() < .55:
                im.putpixel((x, y), (92, 122, 62, 255))
            elif d <= .84 and n(x + 40, y) > .5:
                im.putpixel((x, y), (128, 148, 82, 255) if r.random() < .5 else (118, 138, 76, 255))
            elif d <= .8 and n(x, y + 30) > .66:
                im.putpixel((x, y), (134, 108, 72, 255))
    for x, y in ((12, 24), (30, 11), (92, 10), (112, 23), (38, 46), (86, 47)):
        for i in range(-5, 6):
            for j in range(-3, 4):
                d = math.hypot(i / 5, j / 3)
                if d <= 1.05:
                    im.putpixel((x + i, y + j), LINHA if d > .84 else (206, 170, 116, 255) if d < .3 else (176, 134, 86, 255) if (i + j) % 3 else (150, 108, 70, 255))
        for i in range(-3, 4):                                          # o risco reto da serra
            im.putpixel((x + i, y - 1 + (i + 3) // 4), (118, 80, 54, 255))
    return im


def foto():
    """Um dia de festa. O coreto no lugar onde hoje só tem mato, e o balanço ao fundo. Em baixo, a data foi cortada."""
    w, h = 330, 190; im = Image.new("RGBA", (w, h), m.base.c("#e6d6a0")); r = random.Random(5); n1, n2 = m.base.ruido(9, 26), m.base.ruido(3, 5)
    for x in range(w):
        a = int(60 + 12 * math.sin(x / 52 + 2)); b = int(98 + 4 * math.sin(x / 29))
        for y in range(h):
            im.putpixel((x, y), m.base.c("#e9dcae") if y < a and n1(x, y * 2) < .56 else m.base.c("#f3ead0") if y < a else m.base.c("#a8ae78") if y < b else m.base.c("#8ea05c") if n2(x, y) > .42 else m.base.c("#7b8e50"))

    def poe(a, x, y):
        x0, y0 = x - a.width // 2, y - a.height; im.alpha_composite(a.crop((max(0, -x0), max(0, -y0), min(a.width, w - x0), min(a.height, h - y0))), (max(0, x0), max(0, y0)))
    poe(abre(f"{VILA}/moradia2.png"), 306, 128); poe(abre(f"{VALE}/arvore3.png"), 232, 112); poe(abre(f"{VILA}/balanco_0.png"), 62, 146); poe(abre(f"{VALE}/arbusto1.png"), 246, 128); poe(coreto(), 168, 168)
    # todos de costas: a foto é de décadas atrás, e ninguém dela pode ser reconhecido em um morador de hoje
    gente = lambda nome, linha, x, y: poe(abre(f"{ARTE}/Characters/{nome}/{nome.lower()}.png").crop((0, linha * 80, 80, linha * 80 + 80)), x, y + 8)
    for nome, linha, x, y in (("Rosa", 4, 146, 146), ("Garrick", 4, 188, 147), ("Teresa", 4, 100, 178), ("Bento", 4, 234, 180), ("Clara", 4, 124, 184), ("Tomas", 4, 212, 186)):
        gente(nome, linha, x, y)
    for _ in range(34):
        x, y = r.randrange(6, w - 30), r.randrange(150, h - 4); im.alpha_composite(abre(f"{VALE}/{r.choice(('capim1', 'capim2', 'flores1'))}.png"), (x, y - 8))
    im = ret.moldura(ret.sepia(im))
    for x in range(w):                                                  # a tira de baixo, com a data, foi cortada a tesoura
        for y in range(h - 9 + round(1.6 * math.sin(x / 23)), h):
            im.putpixel((x, y), (0, 0, 0, 0))
    return im


def caderno(rasgado=False):
    """Um caderno aberto, com três letras diferentes. Na última vez, uma folha arrancada rente à costura."""
    w, h = 330, 190; im = Image.new("RGBA", (w, h)); r = random.Random(31 + rasgado); n = m.base.ruido(12, 14)
    PAPEL, VELHO, PAUTA, CAPA = (236, 220, 182, 255), (218, 196, 152, 255), (196, 170, 126, 255), (96, 50, 44, 255)
    for y in range(6, h - 4):
        for x in range(10, w - 10):
            e = min(x - 10, y - 6, w - 11 - x, h - 5 - y); im.putpixel((x, y), LINHA if e == 0 else CAPA if e < 6 else LINHA if e == 6 else VELHO if n(x, y) > .62 or e < 11 else PAPEL)
    for y in range(13, h - 11):
        for i, c in ((-3, PAUTA), (-2, (176, 146, 104, 255)), (-1, (134, 100, 74, 255)), (0, LINHA), (1, (134, 100, 74, 255)), (2, (176, 146, 104, 255)), (3, PAUTA)):
            im.putpixel((w // 2 + i, y), c)
    TINTA = ((70, 52, 84, 255), (112, 54, 48, 255), (52, 62, 78, 255))  # cada um com a sua pena

    def linha(x, y, fim, mao):
        c = TINTA[mao]
        while x < fim - 4:                                              # palavras: altos, baixos e um espaço
            for _ in range(r.randrange(2, 7)):
                alto = r.choice((1, 1, 2, 3 if mao == 1 else 2)); [im.putpixel((x, y - k), c) for k in range(alto + 1) if x < fim]
                if r.random() < .5 and x + 1 < fim:
                    im.putpixel((x + 1, y - (alto if mao else 0)), c)
                x += 2 if mao != 2 else 3
                if x >= fim:
                    break
            x += r.randrange(3, 6)
    for lado in (0, 1):
        x0, x1 = (26, 152) if lado == 0 else (178, 304)
        for k in range(12):
            y = 30 + k * 12
            for x in range(x0, x1):
                if r.random() < .93:
                    im.putpixel((x, y + 2), PAUTA)
            if lado == 0 or not rasgado:
                mao = (0, 0, 1, 1, 1, 2, 0, 1, 2, 2, 0, 1)[(k + lado * 5) % 12]
                if r.random() < .9:
                    linha(x0 + r.randrange(0, 8), y, x1 - r.randrange(4, 44), mao)
    if not rasgado:                                                     # um cavalo mal desenhado
        cx, cy = 256, 146
        for dx, dy in ((0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, -1), (7, -2), (8, -3), (9, -3), (10, -2), (0, 1), (0, 2), (0, 3), (1, 3), (5, 1), (5, 2), (5, 3), (4, 3), (-1, 0), (-2, 1), (-2, 2)):
            [im.putpixel((cx + dx * 2 + a, cy + dy * 2 + b), TINTA[1]) for a in (0, 1) for b in (0, 1)]
    else:
        for y in range(13, h - 11):                                     # a borda da folha que falta: branca, porque o corte é novo
            t = 9 + round(3 * n(4, y * 2) + 2 * math.sin(y / 5) + r.random() * 1.5)
            for x in range(w // 2 + 2, w // 2 + 2 + t):
                im.putpixel((x, y), (252, 247, 232, 255) if x > w // 2 + t - 3 else PAPEL)
            im.putpixel((w // 2 + 2 + t, y), LINHA); im.putpixel((w // 2 + 3 + t, y), PAUTA)
        linha(186, 156, 292, 1)
    return im


def icones():
    f = Image.new("RGBA", (16, 16)); c = Image.new("RGBA", (16, 16)); S = ret.SEPIA
    for y in range(2, 14):
        for x in range(1, 15):
            e = min(x - 1, y - 2, 14 - x, 13 - y); f.putpixel((x, y), LINHA if e == 0 else S[7] if e == 1 else S[6] if y < 7 else S[4])
    for x, y in ((7, 4), (6, 5), (7, 5), (8, 5), (5, 6), (6, 6), (7, 6), (8, 6), (9, 6), (5, 8), (9, 8), (5, 7), (9, 7), (5, 9), (9, 9), (4, 10), (5, 10), (6, 10), (7, 10), (8, 10), (9, 10), (10, 10)):
        f.putpixel((x, y), S[1])
    for y in range(1, 15):
        for x in range(2, 14):
            e = min(x - 2, y - 1, 13 - x, 14 - y); c.putpixel((x, y), LINHA if e == 0 else (74, 36, 40, 255) if x < 5 else (236, 220, 182, 255) if y > 11 else (132, 66, 54, 255) if x < 11 else (108, 52, 48, 255))
    for x, y in ((7, 4), (8, 4), (9, 4), (7, 6), (8, 6), (9, 6), (10, 6)):
        c.putpixel((x, y), (214, 172, 104, 255))
    return f, c


def exportar():
    coreto().save(f"{VILA}/coreto.png"); ret.sepia(coreto()).save(f"{VILA}/coreto_foto.png"); marcas().save(f"{VILA}/marcas_coreto.png")
    foto().save(f"{QUADROS}/quadro_coreto_0.png"); caderno().save(f"{QUADROS}/quadro_caderno_0.png"); caderno(True).save(f"{QUADROS}/quadro_caderno_rasgado_0.png")
    a, b = icones(); a.save(f"{ARTE}/Farming/icone_foto.png"); b.save(f"{ARTE}/Farming/icone_caderno.png")


if __name__ == "__main__":
    exportar() if len(sys.argv) < 2 else None
    if len(sys.argv) > 1:
        W = Image.new("RGBA", (1380, 1010), (96, 150, 80, 255)); q = coreto(); W.alpha_composite(q.resize((q.width * 3, q.height * 3), 0), (10, 10)); q = marcas(); W.alpha_composite(q.resize((q.width * 3, q.height * 3), 0), (20, 460))
        for i, q in enumerate(icones()):
            W.alpha_composite(q.resize((96, 96), 0), (20 + i * 120, 660))
        for i, q in enumerate((foto(), caderno(), caderno(True))):
            W.alpha_composite(q.resize((q.width * 3 // 2, q.height * 3 // 2), 0) if i else q.resize((q.width * 2, q.height * 2), 0), (440 if i < 2 else 20 + 420 + 0, (10, 400, 700)[i]))
        W.convert("RGB").save(sys.argv[1])
