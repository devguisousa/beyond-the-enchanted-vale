"""A cabana da carvoaria por dentro: um cômodo só, onde o Garrick e o Rowan passavam as noites de vigia.

A sala é a do vilarejo (salas.py). O que conta a história são as coisas em dobro: duas camas, duas canecas, dois martelos.
"""
import json
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import interior as it  # noqa: E402
import montar as m  # noqa: E402
import objetos_vila as ov  # noqa: E402
import ruinas as ru  # noqa: E402
import salas  # noqa: E402
import vila as v  # noqa: E402
from ruinas import BREU, CARVAO, CLARO, FERRO, LINHA, PANO, PAU, VELHO, b, c, contorno, elipse, pau, pt, tela  # noqa: E402

W, H = 448, 304


def fundo():
    im = salas.sala(W, H, "madeira", (302,), sem=61); r = random.Random(62)
    for _ in range(170):                                                        # carvão que veio na bota
        x, y = int(W / 2 + r.gauss(0, 70)), r.randrange(it.PAREDE + 30, H - 16)
        if 16 < x < W - 18:
            p = im.getpixel((x, y)); im.putpixel((x, y), tuple(int(k * .62) for k in p[:3]) + (255,))
    return im


def catre(larg, cores, sem):
    """Cama baixa de tábua, com cobertor de lã listrado."""
    h = 98; im = tela(larg, h); t = tela(larg, h); pau(t, 3, 8, larg - 4, 8, 9, PAU, sem); pau(t, 4, h - 8, 4, 4, 6, PAU, sem + 1); pau(t, larg - 5, h - 8, larg - 5, 4, 6, PAU, sem + 2); im.alpha_composite(contorno(t)); t = tela(larg, h)
    b.ret(t, 6, 12, larg - 12, h - 22, PANO[0]); b.ret(t, 9, 15, larg - 18, 13, c("#efe6cf")); b.ret(t, 9, 26, larg - 18, 2, PANO[1]); K = [c(x) for x in cores]
    for y in range(33, h - 10):
        for x in range(5, larg - 5):
            l = (y - 33) // 6 % 4; k = K[0 if l in (0, 2) else 1 if l == 1 else 2]; pt(t, x, y, tuple(int(u * (.80 if x > larg - 9 or y > h - 14 else 1.08 if x < 8 else .93 if (x + y) % 4 == 0 else 1)) if u < 236 else u for u in k[:3]) + (255,))
    im.alpha_composite(contorno(t)); t = tela(larg, h); pau(t, 3, h - 6, larg - 4, h - 6, 9, PAU, sem + 3); im.alpha_composite(contorno(t)); return im


def mesa_damas():
    """Mesa com o tabuleiro no meio da partida e duas canecas, uma menor. 84x60."""
    im = tela(84, 60); t = tela(84, 60)
    for x in (10, 73):
        pau(t, x, 30, x, 56, 6, PAU, 1010 + x)
    b.ret(t, 4, 8, 76, 26, CLARO[1]); [b.ret(t, 4, y, 76, 1, CLARO[2]) for y in (14, 21, 28)]; b.ret(t, 4, 34, 76, 5, CLARO[3]); im.alpha_composite(contorno(t))
    for j in range(5):
        for i in range(8):
            b.ret(im, 26 + i * 4, 11 + j * 4, 4, 4, PANO[0] if (i + j) % 2 else CARVAO[1])
    for i, j, k in ((1, 0, 0), (4, 1, 0), (2, 3, 1), (5, 4, 1), (6, 1, 0), (3, 2, 1), (7, 4, 1)):
        b.ret(im, 27 + i * 4, 11 + j * 4, 2, 3, c("#b8493e") if k else c("#efe6cf"))
    salas.caneca(im, 12, 24); t = tela(84, 60); b.ret(t, 66, 17, 4, 5, CLARO[1]); b.ret(t, 66, 17, 4, 1, c("#f4ead2")); im.alpha_composite(contorno(t)); return im


def martelos():
    """Dois martelos no mesmo prego: um de gente grande, um de criança, com pano no cabo. 40x44."""
    im = tela(40, 44); t = tela(40, 44); pau(t, 12, 8, 13, 40, 5, PAU, 1021); b.ret(t, 4, 5, 18, 9, FERRO[1]); b.ret(t, 4, 5, 18, 2, FERRO[0]); b.ret(t, 18, 7, 4, 7, FERRO[2]); im.alpha_composite(contorno(t)); t = tela(40, 44)
    pau(t, 31, 10, 31, 30, 4, PAU, 1022); b.ret(t, 26, 8, 11, 6, FERRO[1]); b.ret(t, 26, 8, 11, 1, FERRO[0]); im.alpha_composite(contorno(t)); b.ret(im, 29, 21, 5, 7, c("#8fa5b8")); b.ret(im, 29, 23, 5, 1, c("#64798e")); b.ret(im, 29, 26, 5, 1, c("#64798e")); return im


def placar():
    """Tábua pregada na parede, com riscos de carvão: poucos de um lado, muitos do outro. 62x44."""
    im = tela(62, 44); t = tela(62, 44); [pau(t, 3, y, 58, y + (y == 21), 13, VELHO, 1030 + y) for y in (9, 21, 34)]; im.alpha_composite(contorno(t)); k = c("#1d1722"); r = random.Random(5); b.ret(im, 22, 7, 1, 31, k)
    for i in range(3):
        b.ret(im, 8 + i * 4, 14, 1, 7, k)
    for i in range(30):
        x, y = 26 + (i % 10) * 3, 8 + i // 10 * 10 + r.randrange(2); b.ret(im, x, y, 1, 7, k)
        if i % 5 == 4:
            for j in range(12):
                pt(im, x - 12 + j, y + 5 - j // 3, k)
    return im


def saco_carvao(sem=0):
    im = tela(44, 46); t = tela(44, 46); n = b.ruido(1040 + sem, 5)
    for y in range(12, 42):
        mw = 15 + 3 * ((y - 12) / 30) - (3 if y < 16 else 0)
        for x in range(int(22 - mw), int(22 + mw) + 1):
            u = (x - 22) / mw; pt(t, x, y, PANO[min(3, (0 if u < -.5 else 1 if u < .3 else 2) + (1 if n(x, y) > .66 else 0))])
    im.alpha_composite(contorno(t)); t = tela(44, 46)
    for x, y, q in ((13, 11, 5), (21, 8, 6), (30, 11, 5), (25, 13, 4), (17, 13, 4)):
        elipse(t, x, y, q, q * .8, lambda i, j, e, x=x, y=y: CARVAO[0 if i + j < x + y - 4 else 1 if i < x + 1 else 3])
    im.alpha_composite(contorno(t)); return im


PECAS = {"catre_grande": lambda: catre(62, ("#7a4a48", "#b98a5a", "#4d3a48"), 1001), "catre_pequeno": lambda: catre(48, ("#4f7086", "#c9b47c", "#38506a"), 1005), "mesa_damas": mesa_damas, "banquinho": salas.banquinho, "fogao": it.fogao, "martelos": martelos, "placar": placar,
         "saco_carvao": saco_carvao, "saco_carvao2": lambda: saco_carvao(3), "toras": ov.toras, "tapete": it.tapete}
PAREDE_, CHAO_ = ("martelos", "placar"), ("tapete",)
OBJETOS = [("tapete", 226, 246), ("fogao", 60, 132), ("catre_grande", 408, 190), ("catre_pequeno", 344, 190), ("mesa_damas", 206, 176), ("banquinho", 150, 178), ("banquinho", 264, 180), ("martelos", 146, 72), ("placar", 214, 72), ("saco_carvao", 40, 268), ("saco_carvao2", 78, 280), ("toras", 396, 282)]
MARCAS = [("entrada", W // 2, H - 24), ("fogo", 60, 110), ("mesa", 206, 150), ("janela", 302, 70)]


def exportar(pasta, dados):
    os.makedirs(pasta, exist_ok=True); fundo().save(f"{pasta}/carvoaria_fundo.png"); [f().save(f"{pasta}/{n}.png") for n, f in PECAS.items()]
    P = it.PAREDE; solidos = [(0, 0, W, P + 2), (0, 0, 14, H), (W - 14, 0, 14, H), (0, H - 12, W, 12)]; lista = lambda q: [{"name": n, "x": x, "baseY": y} for n, x, y in q]
    json.dump({"name": "carvoaria", "width": W, "height": H, "solids": [dict(zip(("x", "y", "width", "height"), k)) for k in solidos], "objects": lista(OBJETOS), "marks": lista(MARCAS)}, open(dados, "w"))


def previa(pasta, saida):
    im = Image.open(f"{pasta}/carvoaria_fundo.png").convert("RGBA")
    for n, x, y in sorted(OBJETOS, key=lambda o: (o[0] not in CHAO_, o[0] not in PAREDE_, o[2])):
        q = Image.open(f"{pasta}/{n}.png").convert("RGBA"); im.alpha_composite(q, (int(x - q.width / 2), int(y - q.height + (0 if n in PAREDE_ else 4))))
    im.alpha_composite(Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((14, 10, 66, 70)), (198, 196)); im.resize((W * 3, H * 3), 0).convert("RGB").save(saida)


if __name__ == "__main__":
    exportar(sys.argv[1], sys.argv[2]); previa(sys.argv[1], sys.argv[3])
