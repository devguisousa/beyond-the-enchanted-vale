"""O que os chefes deixam na descida ao Coração, conforme o que o jogador respondeu a cada um.

`python3 despedidas.py` leva as peças ao lugar; `python3 despedidas.py saida.png` só mostra.
"""
import math
import os
import sys
from PIL import Image

sys.dont_write_bytecode = True
import objetos_vila as o  # noqa: E402

c, tela, pau, pt, contorno = o.c, o.tela, o.pau, o.pt, o.contorno
FERRO = [c(x) for x in ("#aab4cc", "#77819e", "#4f5676", "#343853", "#21233a")]
PEDRA = [c(x) for x in ("#8d92ad", "#6b6f8d", "#4d5070", "#373a57", "#25273e")]
COURO = [c(x) for x in ("#5b5470", "#443d58", "#322c44", "#241f33", "#191625")]
FOGO = [c(x) for x in ("#fff0b0", "#ffc85a", "#e88a34")]
DESTINO = "../../Jogo/Assets/_Project/Art/Environments/Places/coracao"


def ret(im, x, y, w, h, k):
    for j in range(h):
        for i in range(w): pt(im, x + i, y + j, k)


def lampiao():
    im = tela(22, 34); t = tela(22, 34)
    ret(t, 6, 27, 10, 3, FERRO[2]); ret(t, 5, 29, 12, 2, FERRO[3]); ret(t, 6, 13, 10, 2, FERRO[1]); ret(t, 8, 10, 6, 3, FERRO[2])
    [ret(t, x, 15, 1, 12, FERRO[2]) for x in (6, 15)]; ret(t, 7, 15, 8, 12, FOGO[2]); ret(t, 8, 17, 6, 9, FOGO[1]); ret(t, 9, 20, 4, 5, FOGO[0]); ret(t, 11, 17, 1, 3, FOGO[0])
    for i in range(13): pt(t, 11 + 5 * math.cos(math.pi * i / 12), 9 - 6 * math.sin(math.pi * i / 12), FERRO[1])
    im.alpha_composite(contorno(t)); return im, 31


def martelo():
    im = tela(46, 60); t = tela(46, 60); pau(t, 13, 55, 30, 18, 4, o.PAU, 7); im.alpha_composite(contorno(t)); t = tela(46, 60)
    pau(t, 19, 11, 41, 21, 14, PEDRA, 8); pau(t, 28, 13, 32, 23, 4, COURO, 9); im.alpha_composite(contorno(t)); return im, 56


def corrente():
    im = tela(52, 24); t = tela(52, 24)
    for i, (x, y) in enumerate(((5, 14), (11, 11), (17, 14), (34, 12), (40, 15), (46, 12))):
        for q in range(16): a = q / 16 * math.tau; pt(t, x + 3.6 * math.cos(a), y + (2.6 if i % 2 else 3.4) * math.sin(a), FERRO[0 if a > math.pi else 2])
    for x, y in ((23, 13), (24, 15), (28, 11), (29, 16)): ret(t, x, y, 2, 1, FERRO[1])
    im.alpha_composite(contorno(t)); return im, 18


def luva():
    im = tela(30, 20); t = tela(30, 20); pau(t, 3, 13, 13, 12, 8, COURO, 3)
    for i, (x, y) in enumerate(((23, 6), (26, 9), (26, 12), (23, 15))): pau(t, 13, 10 + i * 1.4, x, y, 2.6, COURO, 4 + i)
    pau(t, 12, 8, 16, 3, 2.6, COURO, 9); ret(t, 3, 9, 2, 8, FERRO[1]); ret(t, 14, 10, 3, 3, COURO[0]); im.alpha_composite(contorno(t)); return im, 17


def espada():
    im = tela(24, 62); t = tela(24, 62)
    for y in range(17, 57): ret(t, 11, y, 2, 1, FERRO[0]); pt(t, 13, y, FERRO[2])
    ret(t, 5, 15, 14, 2, FERRO[1]); ret(t, 5, 17, 2, 2, FERRO[2]); ret(t, 17, 13, 2, 2, FERRO[2]); ret(t, 11, 7, 3, 8, COURO[1]); ret(t, 10, 4, 5, 3, FERRO[1])
    im.alpha_composite(contorno(t)); return im, 57


def gancho():
    im = tela(16, 40); t = tela(16, 40); pau(t, 4, 37, 4, 8, 3, FERRO, 2)
    for i in range(11): a = math.pi * i / 10; pt(t, 8 - 4 * math.cos(a), 8 - 4 * math.sin(a), FERRO[1]); pt(t, 8 - 4 * math.cos(a), 9 - 4 * math.sin(a), FERRO[3])
    ret(t, 12, 8, 1, 4, FERRO[1]); im.alpha_composite(contorno(t)); return im, 38


PECAS = {"lampiao": lampiao, "martelo": martelo, "corrente": corrente, "luva": luva, "espada": espada, "gancho": gancho}
if __name__ == "__main__":
    if len(sys.argv) > 1:
        q = Image.new("RGBA", (220, 66), (48, 44, 79, 255)); x = 4
        for f in PECAS.values(): im, _ = f(); q.alpha_composite(im, (x, 64 - im.height)); x += im.width + 6
        q.resize((1320, 396), 0).save(sys.argv[1])
    else:
        for n, f in PECAS.items(): im, base = f(); im.save(os.path.join(DESTINO, f"resta_{n}.png")); print(n, "base", im.height - base)
