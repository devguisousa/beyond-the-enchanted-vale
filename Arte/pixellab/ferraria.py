"""O dia na ferraria (capítulo 5): o anel que marca a batida, as faíscas, o gancho do Rowan com a lã e a pedra redonda com o aro."""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import arquivo  # noqa: E402
import montar as m  # noqa: E402
import ruinas as ru  # noqa: E402
from ruinas import FERRO, FOGO, LINHA, PANO, PEDRA, b, c, contorno, elipse, pau, pt, tela  # noqa: E402

PROJ = os.path.join(m.AQUI, "..", "..", "Jogo", "Assets", "_Project")


def ferro(im, cx, cy):
    """A barra em brasa em cima da bigorna."""
    for x in range(-9, 10):
        for y in range(-2, 3):
            pt(im, cx + x, cy + y, LINHA if abs(x) == 9 or abs(y) == 2 else FOGO[0 if y < 0 and abs(x) < 6 else 1 if abs(x) < 7 else 2])


def anel(q, quadros=12):
    """O anel fecha até encostar no ferro. No último quadro, fica claro e mais grosso. 64x64."""
    im = tela(64, 64); t = q / (quadros - 1); r = 29 - 18 * t; cor = FOGO[2 if t < .55 else 1 if t < .95 else 0]; grosso = 1.1 if t < .95 else 1.9
    for y in range(64):
        for x in range(64):
            d = abs(math.hypot(x - 31.5, y - 31.5) - r)
            if d < grosso:
                im.putpixel((x, y), cor)
            elif d < grosso + 1:
                im.putpixel((x, y), LINHA[:3] + (170,))
    ferro(im, 32, 32); return im


def faisca(q):
    im = tela(64, 64); r = random.Random(77)
    for i in range(16):
        a, v = r.uniform(-math.pi, 0), r.uniform(3.2, 6.4); d = 5 + v * (q + 1); x, y = 32 + math.cos(a) * d, 32 + math.sin(a) * d * .8 + q * q * .7
        if i % 5 <= 4 - q or q < 2:
            b.ret(im, int(x), int(y), 2 if q < 2 else 1, 2 if q < 2 else 1, FOGO[min(2, q // 2 + i % 2)])
    ferro(im, 32, 32); return im


def gancho_la():
    """Gancho de ferro torto, com uma meada de lã azul e outra crua. 22x34."""
    im = tela(22, 34); t = tela(22, 34)
    for a in ((10, 2, 11, 9), (11, 9, 13, 13), (13, 13, 9, 16), (9, 16, 5, 13)):
        pau(t, *a, 3, FERRO, 1101)
    b.ret(t, 7, 1, 7, 3, FERRO[1]); im.alpha_composite(contorno(t)); t = tela(22, 34)
    for cx, alto, k in ((6, 33, ("#a9c8d8", "#6f97b2", "#46657e")), (14, 30, ("#f4e8cc", "#d6c29c", "#a08a6a"))):       # cada meada: laço em cima, cintura amarrada e barriga
        for y in range(15, alto):
            f = (y - 15) / (alto - 15); mw = 1.4 + 2.6 * math.sin(min(1, f * 1.15) * math.pi) ** .7 if f > .22 else 1.2
            for x in range(int(cx - mw), int(cx + mw) + 1):
                pt(t, x, y, c(k[0 if (x * 2 + y) % 5 == 0 else 1 if x <= cx else 2]))
        b.ret(t, cx - 1, 18, 3, 1, c("#7f3638"))
    im.alpha_composite(contorno(t)); return im


def icone_chave():
    """O disco inteiro, com as três emendas e o aro de ferro. 16x16."""
    im = tela(16, 16)
    for y in range(16):
        for x in range(16):
            X, Y = x - 7.5, y - 7.5; d = math.hypot(X, Y); a = math.degrees(math.atan2(Y, X)) % 120
            if d < 7.6:
                k = LINHA if d > 6.9 else FERRO[0 if X + Y < -4 else 1 if X + Y < 4 else 2] if d > 5.3 else LINHA if d > 4.6 else arquivo.PEDRA[4] if a < 14 and d > 1 or abs(d - 2.6) < .5 else arquivo.PEDRA[1 if X + Y < 0 else 2]
                im.putpixel((x, y), k)
    return im


def icone_cachorro():
    """O Biscoito: cachorro de madeira, uma orelha em pé e outra caída. 16x16."""
    L = ("................", "..kk............", ".kTkkkkk........", ".kTTTTTTkk......", "kSkTTkTTTTk.....", "kSkTTTTTTNk.....", "kskTTTTTTTk.....", ".k.kTTTTkk...kk.", "...kTTTTk...kTk.", "...kTTTTTkkkTk..", "...kTTTTTTTTSk..", "...kTTTTTTTSSk..", "...kTSkkkTSsk...", "...kTSk.kTSk....", "...kTSk.kTSk....", "....kk...kk.....")
    K = {"k": LINHA, "T": c("#c8955c"), "S": c("#94683f"), "s": c("#6f4a34"), "N": LINHA}; im = tela(16, 16)
    for j, l in enumerate(L):
        for i, k in enumerate(l[:16]):
            if k != ".": im.putpixel((i, j), K[k])
    return im


def bolo():
    """Mesa com o bolo torto da Marina e nove velas. 74x66."""
    im = tela(74, 66); t = tela(74, 66); [pau(t, x, 40, x, 62, 5, ru.PAU, 1110 + x) for x in (12, 62)]; b.ret(t, 5, 34, 64, 8, c("#efe6cf")); b.ret(t, 5, 40, 64, 5, c("#c9b89a")); [b.ret(t, x, 44, 4, 3, c("#efe6cf")) for x in range(7, 68, 8)]; im.alpha_composite(contorno(t)); t = tela(74, 66)
    for y in range(14, 35):
        d = (34 - y) // 5; [pt(t, x + d, y, c("#f6dfe0") if y < 18 or (x * 3 // 7) % 3 == 0 and y < 24 else c("#d9a066") if y % 9 else c("#a86c44")) for x in range(20, 50)]
    im.alpha_composite(contorno(t))
    for i in range(9): x = 25 + i * 3; b.ret(im, x, 9 - (i % 2), 1, 6, c("#8fb0c4") if i % 2 else c("#d88aa4")); pt(im, x, 7 - (i % 2), FOGO[0]); pt(im, x, 6 - (i % 2), FOGO[1])
    return im


def exportar():
    V = f"{PROJ}/Art/Environments/Village"; [anel(q).save(f"{V}/anel_{q}.png") for q in range(12)]; [faisca(q).save(f"{V}/faisca_{q}.png") for q in range(5)]; gancho_la().save(f"{V}/gancho_la.png"); bolo().save(f"{V}/bolo_torto.png"); icone_cachorro().save(f"{PROJ}/Art/Farming/icone_cachorro.png"); icone_chave().save(f"{PROJ}/Art/Farming/icone_chave_redonda.png")


if __name__ == "__main__":
    exportar(); W = Image.new("RGBA", (900, 330), (96, 88, 80, 255)); L = [anel(0), anel(5), anel(11), faisca(0), faisca(2), faisca(4)]
    for i, q in enumerate(L):
        q = q.resize((144, 144), 0); W.alpha_composite(q, (4 + i * 148, 4))
    for i, q in enumerate((gancho_la(), icone_chave(), arquivo.icone_pedaco())):
        q = q.resize((q.width * 5, q.height * 5), 0); W.alpha_composite(q, (20 + i * 140, 152))
    W.convert("RGB").save(sys.argv[1])
