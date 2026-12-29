"""Lago Fundo por dentro: as três casas da vila que abrem e a casa da ponta. Cada quarto longe do outro, para um não aparecer na tela do vizinho."""
import json
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import carvoaria as cb  # noqa: E402
import interior as it  # noqa: E402
import lago as lg  # noqa: E402
import montar as m  # noqa: E402
import salas  # noqa: E402
from ruinas import CERA, CLARO, FERRO, FOGO, LINHA, MUSGO, PANO, PAU, VELHO, VINHO, b, c, contorno, desbotar, elipse, musgo, pau, pt, tela  # noqa: E402

LW, H, PASSO = 352, 272, 720
QUARTOS = ("boias", "remos", "rede", "ponta")
W = PASSO * (len(QUARTOS) - 1) + LW


def fundo():
    """Paredes de quem foi embora: tábua escura, luz de névoa e a marca da água subindo pelo rodapé."""
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); n = b.ruido(1601, 9)
    for k in range(len(QUARTOS)):
        q = desbotar(salas.sala(LW, H, "madeira", ((104, 248), (176,), (88, 262), (176,))[k], lambri=20, sem=90 + k), .46, .62); p = q.load()
        for x in range(14, LW - 14):                                            # a umidade subiu do chão
            alto = 84 - 16 * n(x * .7, k * 40)
            for y in range(int(alto), it.PAREDE + 2):
                if p[x, y][3]: p[x, y] = tuple(int(u * .74 + v * .10) for u, v in zip(p[x, y][:3], (60, 90, 84))) + (255,)
        for x in range(30, LW - 30):                                            # as flores do peitoril morreram: só sobrou galho
            for y in range(40, 66):
                u = p[x, y]
                if u[3] and (u[0] > u[1] + 16 and u[2] > u[1] + 2 or u[1] > u[0] + 6 and u[1] > u[2]): p[x, y] = VELHO[2 if n(x * 3, y * 3) > .5 else 3]
        for _ in range(9):                                                      # poças no assoalho
            x, y = random.Random(k * 31 + _).uniform(40, LW - 40), random.Random(k * 17 + _).uniform(120, H - 40); elipse(q, x, y, 12, 5, lambda i, j, e, x=x, y=y: tuple(int(g * .72) for g in q.getpixel((int(i), int(j)))[:3]) + (255,) if e < .8 + n(i, j) * .3 else None)
        o.alpha_composite(q, (k * PASSO, 0))
    return o


def espelho_virado(alto=52):
    """Só as costas do espelho: a tábua, o barbante e o prego. 40x60."""
    im = tela(44, alto + 10); t = tela(44, alto + 10); elipse(t, 22, alto / 2 + 5, 16, alto / 2, lambda i, j, e: VELHO[1 if e > .80 else 2 if (int(i) // 7) % 2 else 3]); im.alpha_composite(contorno(t)); b.ret(im, 21, 2, 2, 4, FERRO[0])
    for i in range(9): pt(im, 22 - i, 5 + i, PANO[1]); pt(im, 22 + i, 5 + i, PANO[1])
    return im


def espelho_pano():
    """O único que não está virado: um lençol por cima, amarrado com cuidado. 48x74."""
    im = tela(50, 76); t = tela(50, 76); n = b.ruido(1611, 5)
    for y in range(4, 70):
        mw = 17 * math.sqrt(max(0, 1 - ((y - 37) / 38) ** 4)) + 2 * math.sin(y / 5)
        for x in range(int(25 - mw), int(25 + mw) + 1): pt(t, x, y, PANO[0 if math.sin(x / 2.6 + y / 19) > .55 else 1 if n(x, y) < .62 else 2])
    im.alpha_composite(contorno(t)); b.ret(im, 9, 26, 32, 2, VINHO[1]); b.ret(im, 23, 26, 4, 9, VINHO[0]); return im


def mesa_quatro():
    """Mesa posta para quatro. Um dos pratos é diferente, e está limpo. 112x64."""
    im = tela(112, 64); t = tela(112, 64); [pau(t, x, 38, x, 60, 6, VELHO, 1620 + x) for x in (13, 98)]; b.ret(t, 4, 24, 104, 12, VELHO[1]); b.ret(t, 4, 24, 104, 2, VELHO[0]); b.ret(t, 4, 36, 104, 4, VELHO[3]); im.alpha_composite(contorno(t))
    for i, x in enumerate((20, 44, 68, 92)):
        t = tela(112, 64); cor = (c("#8d99a0"), c("#66727c")) if i < 3 else (c("#e9e2cf"), c("#b87a68")); elipse(t, x, 28, 9, 4, lambda u, z, e, cor=cor: cor[1] if .55 < e < .78 else cor[0]); im.alpha_composite(contorno(t))
        if i < 3: elipse(im, x + 1, 28, 4, 1.6, lambda u, z, e: MUSGO[2])
    return im


def cadeira(virada=False):
    q = it.cadeira(); q = q[0] if isinstance(q, tuple) else q; return desbotar(q.transpose(Image.FLIP_LEFT_RIGHT) if virada else q, .4, .74)


def riscos():
    """Giz na parede: um risco por noite. No fim, a mão tremia. 96x40."""
    im = tela(96, 40); r = random.Random(1631); G = c("#c9cdc2")
    for l in range(3):
        for k in range(13 - l * 2):
            x, y = 4 + k * 7, 4 + l * 12; tremor = (l * 13 + k) / 34
            for j in range(9): pt(im, x + (r.randrange(-1, 2) if r.random() < tremor * .6 else 0) + (j // 3 if k % 5 == 4 else 0), y + j, G[:3] + (int(230 - 70 * r.random()),))
            if k % 5 == 4: [pt(im, x - 28 + j, y + 7 - j // 5, G[:3] + (210,)) for j in range(30)]
    return im


def lista():
    """Papel pregado com nomes em coluna. Um lado diz quem foi. O outro, quem voltou. 54x58."""
    im = tela(54, 58); t = tela(54, 58); b.ret(t, 5, 5, 43, 49, CERA[1]); b.ret(t, 5, 5, 43, 2, CERA[0]); im.alpha_composite(contorno(t)); b.ret(im, 25, 3, 3, 4, FERRO[0]); r = random.Random(1641); b.ret(im, 26, 10, 1, 40, c("#9a8a78"))
    for k in range(7):
        y = 12 + k * 5.6; b.ret(im, 9, int(y), r.randrange(8, 15), 1, LINHA); b.ret(im, 30, int(y), r.randrange(7, 14), 1, LINHA if k < 5 else VINHO[0])
    return im


def retrato():
    """Família de pé na frente da casa. O rosto de uma foi recortado com tesoura. 60x50."""
    im = tela(60, 50); t = tela(60, 50); b.ret(t, 3, 3, 54, 44, VELHO[1]); b.ret(t, 3, 3, 54, 2, VELHO[0]); b.ret(t, 8, 8, 44, 34, c("#8a7c66")); im.alpha_composite(contorno(t)); b.ret(im, 8, 32, 44, 10, c("#6d6252")); b.ret(im, 14, 12, 32, 20, c("#746854"))
    for x, h, k in ((17, 19, 0), (28, 21, 0), (39, 14, 1)):
        b.ret(im, x - 3, 40 - h + 7, 8, h - 7, c("#3f3a3c") if not k else c("#6e3a38")); elipse(im, x + 1, 40 - h + 3, 3.4, 3.8, lambda i, j, e, k=k: c("#c9ad8e") if not k else BREU_)
    return im


BREU_ = c("#0e0a12")


def rede_parada():
    """A rede pela metade, esticada entre dois paus, com a agulha no nó. 120x84."""
    im = tela(120, 84); t = tela(120, 84); [pau(t, x, 78, x, 8, 6, VELHO, 1650 + x) for x in (8, 111)]; pau(t, 6, 10, 113, 10, 5, VELHO, 1652); im.alpha_composite(contorno(t)); lg.rede(im, 11, 74, 14, 62, 1653, 2); lg.rede(im, 75, 108, 14, 34, 1654, 1); b.ret(im, 72, 58, 12, 3, LINHA); b.ret(im, 73, 59, 10, 1, c("#d8c9a4")); return im


def trincos():
    """Cinco trincos na mesma porta, todos por dentro. 40x66."""
    im = tela(40, 66); t = tela(40, 66); [b.ret(t, 4, 5 + k * 12, 32, 5, FERRO[1]) for k in range(5)]; [b.ret(t, 4, 5 + k * 12, 32, 1, FERRO[0]) for k in range(5)]; [b.ret(t, 27, 3 + k * 12, 4, 9, FERRO[2]) for k in range(5)]; im.alpha_composite(contorno(t)); return im


def vela_mesa():
    im = tela(38, 46); t = tela(38, 46); [pau(t, x, 42, x, 26, 4, VELHO, 1660 + x) for x in (8, 29)]; b.ret(t, 3, 18, 32, 8, VELHO[1]); b.ret(t, 3, 18, 32, 2, VELHO[0]); im.alpha_composite(contorno(t)); b.ret(im, 17, 9, 4, 10, LINHA); b.ret(im, 18, 10, 2, 9, CERA[0]); return im


CAMAS = {"cama_azul": ("#5d7391", "#c9c4b4", "#445d76", 1671), "cama_verde": ("#6a8c78", "#c4c6b4", "#4f6c62", 1672), "cama_ocre": ("#9a7f56", "#d0c6ac", "#74603f", 1673), "cama_vinho": ("#965a52", "#d8c8b4", "#734244", 1674)}
PECAS = {"espelho_virado": espelho_virado, "espelho_pano": espelho_pano, "mesa_quatro": mesa_quatro, "cadeira": cadeira, "cadeira2": lambda: cadeira(True), "riscos": riscos, "lista": lista, "retrato": retrato, "rede_parada": rede_parada, "trincos": trincos, "vela_mesa": vela_mesa,
         **{n: (lambda q=q: desbotar(cb.catre(54, q[:3], q[3]), .35, .78)) for n, q in CAMAS.items()}}
PAREDE = ("espelho_virado", "espelho_pano", "riscos", "lista", "retrato", "trincos")
# por quarto: peça, x dentro do quarto, base
MOVEIS = {"boias": [("cama_azul", 54, 226), ("cama_ocre", 122, 226), ("mesa_quatro", 252, 176), ("cadeira", 200, 186), ("cadeira2", 304, 186), ("cadeira", 252, 206), ("espelho_virado", 176, 78), ("vela_mesa", 312, 116)],
          "remos": [("cama_verde", 56, 226), ("cadeira", 176, 168), ("riscos", 268, 74), ("espelho_virado", 92, 78), ("vela_mesa", 216, 164), ("rede_parada", 282, 232)],
          "rede": [("rede_parada", 246, 158), ("cama_ocre", 54, 226), ("lista", 176, 78), ("espelho_virado", 34, 82), ("cadeira2", 176, 180), ("vela_mesa", 112, 118)],
          "ponta": [("cama_azul", 54, 226), ("cama_verde", 122, 226), ("cama_vinho", 298, 226), ("espelho_pano", 250, 82), ("retrato", 100, 74), ("trincos", 36, 78), ("mesa_quatro", 214, 156), ("vela_mesa", 312, 118)]}
MARCAS = {"boias": [("mesa", 252, 190), ("espelho", 176, 108)], "remos": [("cadeira", 176, 186), ("riscos", 268, 108), ("espelho", 92, 108)], "rede": [("lista", 176, 108), ("espelho", 34, 112), ("rede", 246, 172)], "ponta": [("espelho", 250, 112), ("retrato", 100, 108), ("cama", 298, 238), ("trincos", 40, 112)]}


def exportar(pasta, dados):
    os.makedirs(pasta, exist_ok=True); fundo().save(f"{pasta}/lagocasas_fundo.png"); [f().save(f"{pasta}/{n}.png") for n, f in PECAS.items()]; solidos, objetos, marcas = [], [], []
    for k, q in enumerate(QUARTOS):
        X = k * PASSO; solidos += [(X, 0, LW, it.PAREDE + 2), (X, 0, 14, H), (X + LW - 14, 0, 14, H), (X, H - 12, LW, 12)]; objetos += [(n, X + x, y) for n, x, y in MOVEIS[q]]; marcas += [(f"{q}_{n}", X + x, y) for n, x, y in MARCAS[q]] + [(f"{q}_porta", X + LW // 2, H - 24), (f"{q}_luz", X + LW // 2, 120)]
    lista_ = lambda q: [{"name": n, "x": x, "baseY": y} for n, x, y in q]
    json.dump({"name": "lagocasas", "width": W, "height": H, "solids": [dict(zip(("x", "y", "width", "height"), k)) for k in solidos], "objects": lista_(objetos), "marks": lista_(marcas)}, open(dados, "w"))


def previa(pasta, saida):
    f = Image.open(f"{pasta}/lagocasas_fundo.png").convert("RGBA"); s = Image.new("RGB", (LW * 4, H * 4)); H_ = Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((14, 10, 66, 70))
    for k, q in enumerate(QUARTOS):
        im = f.crop((k * PASSO, 0, k * PASSO + LW, H))
        for n, x, y in sorted(MOVEIS[q], key=lambda o: (o[0] not in PAREDE, o[2])):
            p = Image.open(f"{pasta}/{n}.png").convert("RGBA"); im.alpha_composite(p, (max(0, int(x - p.width / 2)), max(0, int(y - p.height + (0 if n in PAREDE else 4)))))
        im.alpha_composite(H_, (150, 190)); s.paste(im.convert("RGB").resize((LW * 2, H * 2), 0), (k % 2 * LW * 2, k // 2 * H * 2))
    s.save(saida)


if __name__ == "__main__":
    exportar(sys.argv[1], sys.argv[2]); previa(sys.argv[1], sys.argv[3])
