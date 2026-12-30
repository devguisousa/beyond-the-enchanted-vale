"""O galinheiro do Bento e o esconderijo atrás do celeiro, do acontecimento "As galinhas do Bento".

`python3 galinheiro.py` leva as peças ao vilarejo; `python3 galinheiro.py saida.png` só mostra.
"""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import objetos_vila as o  # noqa: E402

b, c, tela, pau, pt, contorno = o.b, o.c, o.tela, o.pau, o.pt, o.contorno
TELHA = [c(x) for x in ("#a89072", "#86694f", "#694d40", "#4d3737", "#362631")]
ESCURO, VAO = c("#241a26"), c("#17121d")
MANTA = [c(x) for x in ("#c98f5a", "#a8684a", "#7f4a42", "#5a3439")]
LACO, FERRO = c("#d0523f"), [c(x) for x in ("#b8bcc4", "#7d828e", "#4c4f5c")]
VILA = "../../Jogo/Assets/_Project/Art/Environments/Village"


def ret(im, x, y, w, h, k):
    for j in range(h):
        for i in range(w): pt(im, x + i, y + j, k)


def palha(im, x0, x1, y, alto, sem):
    r = random.Random(sem)
    for _ in range(int((x1 - x0) * alto * .55)):
        x, h = r.uniform(x0, x1), r.uniform(0, alto); t = r.choice(o.PALHA[:4]); d = r.choice((-1, 1)); q = r.randint(2, 5)
        for i in range(q): pt(im, x + d * i, y - h + i * .5, t)


def galinheiro(tranca):
    """Casinha sobre estacas, com rampa. O trinco tem um laço de cadarço; depois do Thorne, uma tranca de ferro. 100x96, base em 90."""
    im = tela(100, 96); t = tela(100, 96)
    for x, s in ((19, 1), (77, 2), (30, 3), (68, 4)): pau(t, x, 66, x + (1 if s % 2 else -1), 89 if s < 3 else 84, 6, sem=s)
    ret(t, 16, 60, 66, 8, ESCURO)
    for i in range(7): pau(t, 17 + i * 10.6 + .6 * (i % 2), 28 if 1 < i < 6 else 35, 17 + i * 10.6, 67, 10.4, sem=20 + i)              # tábuas em pé, cada uma de um jeito
    pau(t, 13, 67.5, 85, 66.5, 5, o.CLARO, 31)
    for y in range(15, 36):                                                         # o triângulo da frente
        l = (y - 12) * 1.75
        for x in range(int(49 - l), int(49 + l)): 0 <= x < 100 and t.getpixel((x, y))[3] == 0 and pt(t, x, y, o.PAU[2 if (x // 9) % 2 else 3])
    im.alpha_composite(contorno(t)); t = tela(100, 96)
    ret(t, 27, 46, 15, 20, VAO); [ret(t, 28 + i, 45 - 0, 1, 1, VAO) for i in range(13)]                                              # a portinhola, aberta para dentro
    pau(t, 26, 45, 26.5, 67, 3, o.CLARO, 41); pau(t, 43, 45, 42.5, 67, 3, o.CLARO, 42); pau(t, 25, 45, 44, 44.6, 3, o.CLARO, 43)
    for y in range(48, 60): ret(t, 57, y, 18, 1, VAO)                                                                                 # a janela de ripas
    for i in range(4): pau(t, 58.5 + i * 5, 47, 58.2 + i * 5, 61, 2, o.CLARO, 50 + i)
    pau(t, 55, 47, 77, 46.6, 3, o.CLARO, 55); pau(t, 55, 61, 77, 61, 3, o.CLARO, 56)
    im.alpha_composite(contorno(t)); t = tela(100, 96)
    pau(t, 34, 67, 22, 90, 11, o.PAU, 60)                                                                                             # a rampa, com travessas
    for i in range(4): pau(t, 27 - i * 2.6 + 2, 70 + i * 5, 38 - i * 2.6, 71 + i * 5, 2, o.CLARO, 61 + i)
    im.alpha_composite(contorno(t)); t = tela(100, 96); n = b.ruido(77, 4)
    for lado in (-1, 1):                                                            # telhado de ripas, com uma fora do lugar
        for k in range(5):
            f = k / 5; x0, y0 = 49 + lado * (2 + f * 38), 13 + f * 23; x1, y1 = 49 + lado * (2 + (f + .24) * 38), 13 + (f + .24) * 23
            pau(t, x0, y0 + (2 if lado > 0 and k == 3 else 0), x1, y1 + (3 if lado > 0 and k == 3 else 0), 8, TELHA, 70 + k + (lado > 0) * 7)
    pau(t, 44, 12, 54, 12, 5, TELHA, 90); palha(t, 38, 58, 13, 3, 91); im.alpha_composite(contorno(t)); t = tela(100, 96)
    if tranca: ret(t, 41, 53, 7, 7, FERRO[1]); ret(t, 41, 53, 7, 1, FERRO[0]); ret(t, 41, 59, 7, 1, FERRO[2]); ret(t, 44, 55, 1, 3, VAO); ret(t, 42, 50, 1, 3, FERRO[0]); ret(t, 46, 50, 1, 3, FERRO[1]); ret(t, 43, 49, 3, 1, FERRO[0])
    else: pau(t, 38, 56, 48, 56, 2, o.PAU, 95)
    palha(t, 24, 42, 68, 3, 96); im.alpha_composite(contorno(t)); palha(im, 12, 88, 91, 3, 97); return im, 90


def laco():
    """O cadarço no trinco: vai por cima do galinheiro, do mesmo tamanho."""
    t = tela(100, 96); [ret(t, x, y, w, h, LACO) for x, y, w, h in ((40, 53, 4, 1), (40, 54, 1, 2), (41, 56, 3, 1), (46, 53, 4, 1), (49, 54, 1, 2), (46, 56, 3, 1), (44, 54, 2, 3), (43, 57, 1, 5), (46, 57, 1, 3))]; return contorno(t), 90


def ninho():
    """Três tábuas encostadas e uma manta por cima, com palha e uma tigela. Quem fez isto tem um metro e pouco de altura. 92x66, base em 60."""
    im = tela(92, 66); t = tela(92, 66)
    for y in range(20, 58):
        for x in range(int(14 + (58 - y) * .28), int(78 - (58 - y) * .30)): pt(t, x, y, VAO if y < 46 else ESCURO)
    palha(t, 16, 76, 58, 12, 11); im.alpha_composite(t); t = tela(92, 66)
    for x0, x1, s in ((10, 27, 1), (82, 63, 2), (87, 70, 3)): pau(t, x0, 59, x1, 12, 7, sem=s)
    im.alpha_composite(contorno(t)); t = tela(92, 66); n = b.ruido(12, 7)
    for x in range(17, 77):                                                         # a manta, com barra desfiada e remendo
        u = (x - 17) / 60; cima = 13 + 3.5 * math.sin(u * 3.1 + .3) - (2 if .3 < u < .5 else 0); baixo = cima + 13 + 5 * n(x, 3) + (5 if x < 30 or x > 66 else 0)
        for y in range(int(cima), int(baixo)):
            q = (x + 2 * math.sin(y / 5)) / 9 % 1; k = 0 if y < cima + 2 else 1 if q < .62 else 2; k = 3 if y > baixo - 2 else k
            if 44 < x < 55 and cima + 4 < y < cima + 11: k = 0 if (x + y) % 2 else 1; pt(t, x, y, o.PALHA[1 + k]); continue
            pt(t, x, y, MANTA[k])
    im.alpha_composite(contorno(t)); t = tela(92, 66)
    ret(t, 63, 54, 10, 2, c("#e2dccb")); ret(t, 64, 56, 8, 2, c("#b9b0a4")); ret(t, 65, 53, 6, 1, o.PALHA[1])                          # a tigela
    im.alpha_composite(contorno(t)); palha(im, 12, 80, 62, 3, 14); return im, 60


def penas(q):
    im = tela(44, 26); r = random.Random(300 + q)
    for _ in range(5):
        x, y, d = r.uniform(6, 36), r.uniform(5, 20), r.choice((-1, 1)); k = r.choice(((244, 236, 220), (214, 196, 170), (236, 222, 198)))
        for i in range(6): pt(im, x + i * d, y - i * .45, k); i < 4 and pt(im, x + i * d, y + 1 - i * .45, tuple(int(v * .78) for v in k))
        pt(im, x - d, y + .6, (96, 78, 70))
    return im, 13


def sombra(im, base):
    """Mancha no chão, deitada para a direita, no tom das outras do vilarejo."""
    q = tela(im.width, im.height); n = b.ruido(5, 4); L = im.width
    for y in range(base - 14, min(im.height, base + 5)):
        for x in range(L):
            if ((x - L * .54) / (L * .47)) ** 2 + ((y - base + 4) / 8.5) ** 2 + (n(x, y) - .5) * .3 < 1: q.putpixel((x, y), o.SOMBRA)
    return q


PECAS = {"galinheiro": lambda: galinheiro(False), "galinheiro2": lambda: galinheiro(True), "galinheiro_laco": laco, "ninho_galinhas": ninho, "penas1": lambda: penas(0), "penas2": lambda: penas(1)}
if __name__ == "__main__":
    if len(sys.argv) > 1:
        F = [f()[0] for f in PECAS.values()]; q = Image.new("RGBA", (sum(i.width + 10 for i in F), 100), (111, 160, 90, 255)); x = 4
        for i in F: q.alpha_composite(i, (x, 98 - i.height)); x += i.width + 10
        q.resize((q.width * 3, 300), 0).save(sys.argv[1])
    else:
        for n, f in PECAS.items():
            im, base = f(); im.save(os.path.join(VILA, n + ".png")); n in ("galinheiro", "ninho_galinhas") and sombra(im, base).save(os.path.join(VILA, n + "_sombra.png")); print(n, im.size, "base", im.height - base)
