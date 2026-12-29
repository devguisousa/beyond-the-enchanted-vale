"""Molduras da interface: madeira por fora, papel nos cartões. Imagens de nove partes.

Os cantos têm os detalhes. As bordas são iguais ao longo do comprimento, porque esticam.
"""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

b, c = m.base, m.base.c
LINHA, MAD = c("#1a1220"), [c(x) for x in ("#d2a268", "#a97848", "#875a3c", "#643f32", "#43282b")]
PAPEL = [c(x) for x in ("#f7ecce", "#ecdcb6", "#d8c193", "#b0926a", "#7a5a44")]
AZUL, FUNDO, FURO = c("#182136"), c("#121a2c"), c("#0c1220")


def tela(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def painel():
    """Quatro ripas pregadas. 48x48, cantos de 16."""
    im = tela(48, 48); b.ret(im, 4, 4, 40, 40, c("#2b1c22")); perfil = [LINHA, MAD[0], MAD[1], MAD[1], MAD[2], MAD[2], MAD[3], LINHA]
    b.ret(im, 9, 9, 30, 2, c("#1a1016")); b.ret(im, 9, 9, 2, 30, c("#1a1016"))
    for y0 in (2, 38):                                              # ripas deitadas
        for j, k in enumerate(perfil):
            b.ret(im, 0, y0 + j, 48, 1, k)
        b.ret(im, 0, y0, 1, 8, LINHA); b.ret(im, 47, y0, 1, 8, LINHA)
        for x, l in ((13, 3), (30, 4)):                             # veios só perto dos cantos
            b.ret(im, x - (y0 > 9), y0 + 3 + (y0 > 9), l, 1, MAD[2])
    for x0 in (3, 37):                                              # ripas em pé, por cima, sobrando nas pontas
        for i, k in enumerate(perfil):
            b.ret(im, x0 + i, 0 + (x0 > 9), 1, 47 + (x0 < 9) - (x0 > 9), k)
        for y in (0 + (x0 > 9), 46 + (x0 < 9)):
            b.ret(im, x0, min(47, y), 8, 1, LINHA)
        b.ret(im, x0 + 3, 11, 1, 4, MAD[2]); b.ret(im, x0 + 4, 32, 1, 4, MAD[3]); b.ret(im, x0 + 2, 34, 1, 3, MAD[2])
        for y in (5, 41):                                           # pregos
            b.ret(im, x0 + 3, y, 2, 2, c("#4a4450")); im.putpixel((x0 + 3, y), c("#b9b2b0"))
    return im


def papel():
    """Folha com beirada gasta e um canto dobrado. 40x40, cantos de 13."""
    im = tela(40, 40)
    for y in range(40):
        for x in range(40):
            im.putpixel((x, y), PAPEL[1] if 2 < y < 36 and 2 < x < 36 else PAPEL[2])
    b.ret(im, 2, 2, 36, 1, PAPEL[0]); b.ret(im, 2, 2, 1, 35, PAPEL[0])
    for x, y in ((0, 0), (1, 0), (0, 1), (39, 0), (38, 0), (0, 39), (0, 38), (1, 39), (2, 39), (39, 6), (0, 9), (7, 0), (31, 0), (0, 30), (39, 39), (9, 39)):
        im.putpixel((x, y), (0, 0, 0, 0))
    for i in range(8):                                              # canto dobrado
        for j in range(8 - i):
            im.putpixel((39 - j, 39 - i), (0, 0, 0, 0))
    for i in range(8):
        for j in range(8 - i):
            im.putpixel((32 + j, 32 + i), PAPEL[2] if i + j < 6 else PAPEL[3])
    for x, y in ((6, 8), (31, 6), (9, 31), (28, 9), (5, 28)):       # manchinhas
        b.ret(im, x, y, 2, 1, PAPEL[2])
    return b.contornar(im, c("#4a3230"))


def espaco(sel=False):
    """Buraco para um item. 24x24, cantos de 6."""
    im = tela(24, 24); b.ret(im, 0, 0, 24, 24, c("#f0c050") if sel else c("#7a5640")); b.ret(im, 1, 1, 22, 22, c("#5c3f34") if sel else c("#3c2a2b")); b.ret(im, 1, 1, 22, 2, c("#2a1c20") if not sel else c("#46302a")); b.ret(im, 1, 1, 2, 22, c("#2a1c20") if not sel else c("#46302a"))
    for x, y in ((0, 0), (23, 0), (0, 23), (23, 23)):
        im.putpixel((x, y), (0, 0, 0, 0))
    b.ret(im, 3, 22, 18, 1, c("#b98a56") if sel else c("#553c36"))
    return im


def oferta(estado):
    """Cartãozinho de produto na banca. 28x28, cantos de 8."""
    k = {"normal": (PAPEL[1], PAPEL[0], PAPEL[2], c("#5a3f38")), "sobre": (PAPEL[0], c("#fff8e2"), PAPEL[2], c("#8a5a34")), "escolhida": (c("#fbe7b0"), c("#fff6d8"), c("#e0b45c"), c("#b8482f"))}[estado]
    im = tela(28, 28); b.ret(im, 1, 1, 26, 26, k[3]); b.ret(im, 2, 2, 24, 24, k[0]); b.ret(im, 2, 2, 24, 1, k[1]); b.ret(im, 2, 24, 24, 2, k[2])
    for x, y in ((1, 1), (26, 1), (1, 26), (26, 26), (25, 25), (2, 25)):
        im.putpixel((x, y), (0, 0, 0, 0))
    if estado == "escolhida":
        b.ret(im, 0, 4, 1, 20, k[3]); b.ret(im, 27, 4, 1, 20, k[3]); b.ret(im, 4, 0, 20, 1, k[3]); b.ret(im, 4, 27, 20, 1, k[3])
    return im


def botao(estado):
    """Plaquinha de madeira. 24x20, cantos de 7."""
    t = {"normal": MAD, "sobre": [c(x) for x in ("#f0c686", "#c79258", "#a26e46", "#754a36", "#4c2d2c")], "apertado": [c(x) for x in ("#875a3c", "#8c6040", "#7a5038", "#5c3a30", "#3a2228")], "apagado": [c(x) for x in ("#8a8078", "#6f6660", "#5e5652", "#484244", "#353038")]}[estado]
    im = tela(24, 20); d = 1 if estado == "apertado" else 0; b.ret(im, 0, d, 24, 20 - d, LINHA); b.ret(im, 1, 1 + d, 22, 18 - d, t[1]); b.ret(im, 1, 1 + d, 22, 1, t[0]); b.ret(im, 1, 15, 22, 2, t[2]); b.ret(im, 1, 17, 22, 2, t[3])
    b.ret(im, 3, 6, 4, 1, t[2]); b.ret(im, 17, 11, 4, 1, t[2])
    for x, y in ((0, d), (23, d), (0, 19), (23, 19)):
        im.putpixel((x, y), (0, 0, 0, 0))
    return im


def aba(ativa):
    """Orelha das abas. 26x18, cantos de 8 em cima."""
    im = tela(26, 18); t = MAD if ativa else [c(x) for x in ("#87603f", "#6b4a38", "#573a30", "#43292a", "#301d24")]
    b.ret(im, 0, 0, 26, 18, LINHA); b.ret(im, 1, 1, 24, 17, t[1]); b.ret(im, 1, 1, 24, 1, t[0]); b.ret(im, 1, 14 if ativa else 13, 24, 4, t[2])
    for x, y in ((0, 0), (1, 0), (0, 1), (25, 0), (24, 0), (25, 1)):
        im.putpixel((x, y), (0, 0, 0, 0))
    return im


def prateleira():
    """Tábua onde os produtos ficam apoiados. 32x9, cantos de 8."""
    im = tela(32, 9); b.ret(im, 0, 0, 32, 7, LINHA)
    for j, k in enumerate((MAD[0], MAD[1], MAD[1], MAD[2], MAD[3])):
        b.ret(im, 1, 1 + j, 30, 1, k)
    b.ret(im, 3, 3, 4, 1, MAD[2]); b.ret(im, 25, 2, 4, 1, MAD[2])
    for x in (4, 26):
        b.ret(im, x, 6, 3, 3, LINHA); b.ret(im, x + 1, 6, 1, 2, c("#6a6470"))
    return im


def cesta():
    """Cesta de vime de 24x20, para o rodapé da loja."""
    P = [c(x) for x in ("#f0d284", "#d6aa54", "#b0803a", "#825830")]; im = tela(24, 20)
    for i in range(5, 19):
        y = 1 + abs(i - 11.5) ** 2 / 9; b.ret(im, i, int(y), 1, 2, P[2])
    for y in range(8, 19):
        w = 10 - (y - 8) * .28
        for x in range(int(12 - w), int(12 + w)):
            im.putpixel((x, y), P[0] if y == 8 else P[1 + ((x // 2 + y) % 2) + (1 if x > 16 else 0)])
    return b.contornar(im, LINHA)


# ------------------------------------------------------------------ janelas inteiras, desenhadas como cena
def folha_de_papel(im, x, y, w, h, sem):
    """Papel preso com alfinete, de beirada irregular."""
    n, t = b.ruido(sem, 5), tela(im.width, im.height)
    for j in range(h):
        for i in range(w):
            borda = min(i, w - 1 - i, j, h - 1 - j)
            if borda + (n(i, j) - .5) * 2.4 < .3 or i + j > w + h - 9:
                continue
            k = PAPEL[2] if borda < 2 or j > h - 4 else PAPEL[1]; k = PAPEL[2] if n(i * .4 + 30, j * .4) > .80 else k; t.putpixel((x + i, y + j), k)
    for q in range(8):
        for r in range(8 - q):
            t.putpixel((x + w - 9 + r, y + h - 9 + q), PAPEL[3] if q + r > 5 else PAPEL[2])
    im.alpha_composite(b.contornar(t, c("#3a2628")))


def janela_loja():
    """A banca por dentro: toldo, prateleiras, papel do produto e balcão. 500x298."""
    import interior as it
    import objetos_vila as ov
    im = tela(500, 298); b.ret(im, 8, 18, 484, 220, LINHA); im.paste(it.tom(it.madeira(480, 214, 61), .62, .75), (10, 22))
    for x in range(10, 490):                                        # sombra do toldo no fundo
        for y in range(22, 48 + (x // 7 * 5 % 6)):
            p = im.getpixel((x, y)); im.putpixel((x, y), tuple(int(v * .55) for v in p[:3]) + (255,))
    t = tela(500, 298); ov.pau(t, 9, 290, 10, 16, 11, ov.PAU, 401, 1); ov.pau(t, 491, 290, 490, 16, 11, ov.PAU, 402, -1); im.alpha_composite(b.contornar(t, LINHA))
    for k, y in enumerate((130, 212)):                              # prateleiras com mãos-francesas
        for x in range(18, 318):
            for j in range(6):
                p = im.getpixel((x, y + 8 + j)); im.putpixel((x, y + 8 + j), tuple(int(v * .6) for v in p[:3]) + (255,))
        t = tela(500, 298); ov.pau(t, 17, y + 4, 318, y + 4 - k, 8, ov.CLARO, 410 + k, .8); im.alpha_composite(b.contornar(t, LINHA))
        for x in (30, 300):
            t = tela(500, 298); ov.pau(t, x, y + 9, x, y + 19, 4, ov.PAU, 420 + x); im.alpha_composite(b.contornar(t, LINHA))
    folha_de_papel(im, 326, 44, 158, 186, 9); b.ret(im, 403, 46, 4, 4, c("#b8482f")); b.ret(im, 403, 46, 2, 2, c("#f08a6a"))
    t = tela(500, 298)                                              # balcão
    for k, x in enumerate(range(6, 500, 23)):
        ov.pau(t, x + 9, 297, x + 9, 250, 23, (ov.PAU, ov.PAU, ov.CLARO)[k * 2 % 3], 430 + k)
    im.alpha_composite(b.contornar(t, LINHA)); t = tela(500, 298); ov.pau(t, 0, 241, 500, 240, 13, ov.CLARO, 460, .6); im.alpha_composite(b.contornar(t, LINHA))
    ov.cesto(im, 34, 262, 40, lambda *a: None)
    t, r = tela(500, 60), random.Random(12); x, k = 0, 0                 # toldo
    while x < 500:
        w = r.randrange(19, 27)
        for i in range(x, min(500, x + w)):
            u = (i - x) / w; barra = 25 + int(5 * math.sin(u * math.pi)) + (k * 3 % 3) + int(2.5 * math.sin(i / 160 * math.pi))
            for y in range(1, barra):
                q = c("#ecdfbe") if k % 2 else c("#b8482f"); s = 1.1 if y < 4 else .74 if y > barra - 6 else .9 if (u > .8 or (i * 3 + y // 5) % 17 == 0) else 1; t.putpixel((i, y), tuple(min(255, int(v * s)) for v in q[:3]) + (255,))
        x += w; k += 1
    im.alpha_composite(b.contornar(t, LINHA)); return im


def janela_ferraria():
    """A parede da ferraria: varões de ferro com ganchos, folha de encomenda e a bancada com a fornalha. 500x298."""
    import interior as it
    import objetos_vila as ov
    FERRO = [c(x) for x in ("#9aa4ac", "#6b7480", "#474e5e", "#2e3142", "#1d1c2c")]; im = tela(500, 298); b.ret(im, 8, 14, 484, 226, LINHA); im.paste(it.tom(it.pedra(480, 222, 33).convert("RGBA"), .5, .85), (10, 16)); n = b.ruido(77, 14)
    for y in range(16, 238):                                        # clarão da fornalha, que sobe da esquerda
        for x in range(10, 490):
            d = math.hypot((x - 60) / 250, (y - 250) / 190) + (n(x, y) - .5) * .28; f = 1.55 if d < .45 else 1.3 if d < .75 else 1.08 if d < 1.05 else .86; r, g, z, a = im.getpixel((x, y)); q = max(0, f - 1); im.putpixel((x, y), (min(255, int(r * f + 26 * q)), min(255, int(g * f * (1 - q * .12))), int(z * min(f, 1.05) * (1 - q * .3)), 255))
    t = tela(500, 298); ov.pau(t, 9, 292, 10, 10, 12, ov.PAU, 501, 1); ov.pau(t, 491, 292, 490, 10, 12, ov.PAU, 502, -1); im.alpha_composite(b.contornar(t, LINHA))
    for k, y in enumerate((74, 125, 176)):                          # varões com ganchos
        for x in range(20, 316):
            for j in range(5):
                p = im.getpixel((x, y + 6 + j)); im.putpixel((x, y + 6 + j), tuple(int(v * .62) for v in p[:3]) + (255,))
        t = tela(500, 298)
        for x in range(18, 318):
            yy = y + round(.8 * math.sin(x / 300 * math.pi + k)); [t.putpixel((x, yy + j), FERRO[q]) for j, q in enumerate((1, 0 if (x * 7 + k) % 23 < 9 else 1, 2, 3))]
        for x in (22, 168, 312):                                    # presilhas na parede
            b.ret(t, x - 3, y - 3, 7, 10, FERRO[2]); b.ret(t, x - 3, y - 3, 7, 1, FERRO[0]); b.ret(t, x - 1, y, 2, 2, FERRO[4])
        im.alpha_composite(b.contornar(t, LINHA))
    folha_de_papel(im, 326, 44, 158, 186, 19); b.ret(im, 402, 44, 6, 5, LINHA); b.ret(im, 403, 45, 4, 3, FERRO[1]); b.ret(im, 403, 45, 2, 1, FERRO[0])
    for x, y, r in ((338, 214, 5), (470, 60, 4), (352, 222, 3)):    # dedos de fuligem no papel
        for j in range(-r, r + 1):
            for i in range(-r, r + 1):
                if i * i + j * j * 1.6 < r * r * (.6 + n(x + i * 3, y + j * 3) * .7):
                    im.putpixel((x + i, y + j), c("#b8a27e") if (i + j) % 2 else c("#a18c6c"))
    im.paste(it.tom(it.pedra(488, 50, 35).convert("RGBA"), .72, .9), (6, 248)); b.ret(im, 6, 248, 1, 50, LINHA); b.ret(im, 493, 248, 1, 50, LINHA)
    F = [c(x) for x in ("#fff3c0", "#ffcf5a", "#ff8b3a", "#d8432c", "#7c1f30", "#2a1220")]; m2 = b.ruido(81, 4)          # boca da fornalha
    for y in range(254, 297):
        for x in range(12, 60):
            u, v = (x - 36) / 23, (y - 296) / 40; borda = u * u + max(0, -v - .45) ** 2 * 3.2
            if borda < 1:
                k = (296 - y) / 38 + (m2(x, y) - .5) * .9 + abs(u) * .35; im.putpixel((x, y), F[max(0, min(5, int(k * 5.4)))])
            elif borda < 1.32:
                im.putpixel((x, y), LINHA if borda > 1.24 else FERRO[2 if x < 36 else 3])
    t = tela(500, 298); ov.pau(t, 0, 242, 500, 241, 13, ov.PAU, 560, .6); im.alpha_composite(b.contornar(t, LINHA)); t = tela(500, 298); ov.pau(t, 0, 10, 500, 11, 17, ov.PAU, 561, .8); im.alpha_composite(b.contornar(t, LINHA))
    for x in (58, 246, 436):                                        # cintas de ferro na viga
        b.ret(im, x, 0, 12, 21, LINHA); b.ret(im, x + 1, 1, 10, 19, FERRO[2]); b.ret(im, x + 1, 1, 2, 19, FERRO[1]); b.ret(im, x + 4, 4, 3, 3, FERRO[0]); b.ret(im, x + 4, 14, 3, 3, FERRO[0]); b.ret(im, x + 5, 5, 2, 2, FERRO[4]); b.ret(im, x + 5, 15, 2, 2, FERRO[4])
    return im


def gancho():
    """Onde a peça fica pendurada na parede da ferraria. 44x44."""
    im = tela(44, 44); t = tela(44, 44); K = [c(x) for x in ("#9aa4ac", "#6b7480", "#474e5e")]
    b.ret(t, 21, 0, 2, 8, K[1]); b.ret(t, 21, 0, 1, 8, K[0]); im.alpha_composite(b.contornar(t, LINHA)); n = b.ruido(41, 4)
    for y in range(8, 44):                                          # tábua escura atrás da peça, para ela se destacar
        for x in range(4, 40):
            f = min(x - 4, 39 - x, y - 8, 43 - y) + (n(x, y) - .5) * 1.6
            if f > .2:
                im.putpixel((x, y), LINHA if f < 1.2 else c("#6a4a3a") if y < 11 else c("#3c2a2e") if (y + (x > 22)) % 9 else c("#2c1f26"))
    return im


def estrela(cheia):
    """Marca de qualidade: um cravo dourado. 7x7."""
    im = tela(7, 7); k = [c("#fff0b0"), c("#f0b840"), c("#a86a28")] if cheia else [c("#6a5a58"), c("#4e4246"), c("#3a3038")]
    for y, l in enumerate(("..kkk..", ".kabbk.", "kabbbck", "kbbbbck", "kbbbcck", ".kbcck.", "..kkk..")):
        for x, z in enumerate(l):
            if z != ".":
                im.putpixel((x, y), LINHA if z == "k" else k["abc".index(z)])
    return im


def janela_mochila():
    """Mochila de couro aberta, com costura e fivelas. 460x240."""
    import objetos_vila as ov
    im, n, n2 = tela(460, 240), b.ruido(71, 9), b.ruido(72, 3); COURO = [c(x) for x in ("#b07a4c", "#94613f", "#784b37", "#5a3630", "#3c2428")]
    for y in range(240):
        for x in range(460):
            dx, dy = max(0, 14 - x, x - 445), max(0, 22 - y, y - 225); fora = math.hypot(dx, dy) > 13 or y < 8 + 2 * math.sin(x / 40)
            if fora:
                continue
            borda = min(x, 459 - x, y - 8, 239 - y); v = 1.4 + (n(x, y) - .5) * 1.1 + (n2(x, y) - .5) * .5 + (-.8 if y < 14 or x < 5 else .9 if y > 231 or x > 454 else 0); im.putpixel((x, y), COURO[max(0, min(4, int(v)))])
    im = b.contornar(im, LINHA)
    for x in range(12, 448, 6):                                     # costura
        for y in (15, 229):
            b.ret(im, x, y + (x % 4 == 0), 3, 1, c("#e2c088")); b.ret(im, x, y + 1 + (x % 4 == 0), 3, 1, COURO[4])
    for y in range(22, 224, 6):
        for x in (8, 450):
            b.ret(im, x, y, 1, 3, c("#e2c088"))
    for x in (70, 372):                                             # correias com fivela
        t = tela(460, 240)
        for y in range(0, 24):
            for i in range(14):
                t.putpixel((x + i, y), COURO[3 if i in (0, 13) else 2 if i > 8 else 1])
        im.alpha_composite(b.contornar(t, LINHA)); b.ret(im, x - 2, 13, 18, 9, LINHA); b.ret(im, x - 1, 14, 16, 7, c("#c9a050")); b.ret(im, x + 1, 16, 12, 3, COURO[3]); b.ret(im, x - 1, 14, 16, 1, c("#f0d890")); b.ret(im, x + 6, 15, 2, 5, c("#8a6a34"))
    b.ret(im, 14, 42, 262, 134, COURO[4]); b.ret(im, 15, 43, 260, 132, c("#2f2024")); folha_de_papel(im, 286, 40, 160, 184, 15); return im


def janela_bau():
    """O baú do pai aberto, visto de cima, com a mochila encostada do lado: madeira e cinta de ferro, couro e costura. 576x224."""
    import objetos_vila as ov
    im, n, n2 = tela(576, 224), b.ruido(83, 9), b.ruido(84, 3); COURO = [c(x) for x in ("#b07a4c", "#94613f", "#784b37", "#5a3630", "#3c2428")]; FERRO = [c(x) for x in ("#9aa4ac", "#6b7480", "#474e5e", "#2e3142", "#1d1c2c")]
    for y in range(4, 224):                                         # mochila, atrás
        for x in range(280, 576):
            if math.hypot(max(0, x - 561), max(0, 20 - y, y - 209)) > 14 or y < 7 + 2 * math.sin(x / 37):
                continue
            borda = min(575 - x, y - 7, 223 - y); v = 1.4 + (n(x, y) - .5) * 1.1 + (n2(x, y) - .5) * .5 + (-.8 if y < 13 else .9 if y > 215 or x > 570 else 0) + max(0, (298 - x) / 9); im.putpixel((x, y), COURO[max(0, min(4, int(v)))])
    im = b.contornar(im, LINHA)
    for x in range(300, 562, 6):
        for y in (14, 213):
            b.ret(im, x, y + (x % 4 == 0), 3, 1, c("#e2c088")); b.ret(im, x, y + 1 + (x % 4 == 0), 3, 1, COURO[4])
    for y in range(22, 208, 6):
        b.ret(im, 567, y, 1, 3, c("#e2c088"))
    t = tela(576, 224); b.ret(t, 8, 8, 276, 211, LINHA); im.alpha_composite(t)
    for k, y in enumerate(range(18, 212, 21)):                      # tábuas do baú, cada uma com o seu tom
        t = tela(576, 224); ov.pau(t, 12, y, 281, y + (k * 5 % 3) - 1, 22, (ov.PAU, ov.CLARO, ov.PAU, ov.PAU)[k * 3 % 4], 610 + k, .5); im.alpha_composite(b.contornar(t, LINHA))
    for x in (3, 279):                                              # cintas de ferro com cravos
        b.ret(im, x, 5, 12, 215, LINHA); b.ret(im, x + 1, 6, 10, 213, FERRO[2]); b.ret(im, x + 1, 6, 2, 213, FERRO[1]); b.ret(im, x + 9, 6, 2, 213, FERRO[3])
        for k, y in enumerate((13, 52, 96, 141, 183, 209)):
            b.ret(im, x + 4, y + k % 2, 4, 4, FERRO[4]); b.ret(im, x + 4, y + k % 2, 3, 3, FERRO[0]); b.ret(im, x + 5, y + 1 + k % 2, 2, 2, FERRO[1])
        for y in range(8, 216):
            if n(x * 3, y * 2) > .66:
                b.ret(im, x + 3 + int(n2(x, y) * 5), y, 2, 1, c("#7a4a3a"))
    for x, fundo, beira in ((17, "#241a20", FERRO[4]), (300, "#2f2024", COURO[4])):
        b.ret(im, x - 1, 44, 262, 134, beira); b.ret(im, x, 45, 260, 132, c(fundo)); b.ret(im, x, 45, 260, 2, LINHA)
    return im


def caderno():
    """Página do caderno de pessoas, por cima da mochila. 432x186."""
    im = tela(432, 188); folha_de_papel(im, 1, 1, 430, 186, 23)
    for y in range(30, 180, 26):
        for x in range(10, 420):
            if (x * 7 + y) % 23 > 1:
                im.putpixel((x, y), PAPEL[2])
    for y in range(6, 182, 3):
        im.putpixel((215, y), PAPEL[3])
    return im


def placa(ativa):
    """Tabuleta que troca entre comprar e vender. 76x22."""
    import objetos_vila as ov
    im = tela(76, 24); t = tela(76, 24); ov.pau(t, 2, 13, 74, 12, 17, ov.PAU, 471 + ativa, .5); im.alpha_composite(b.contornar(t, LINHA))
    for x in (8, 66):
        b.ret(im, x, 0, 2, 6, ov.CORDA[1]); b.ret(im, x, 5, 2, 2, c("#4a4450"))
    if ativa:
        b.ret(im, 6, 21, 64, 1, c("#f0c050"))
    return im


def etiqueta():
    """Preço pendurado na prateleira. 40x16."""
    im = tela(40, 18); t = tela(40, 18)
    for y in range(3, 17):
        for x in range(2 + (abs(y - 10) > 5), 38 - (abs(y - 10) > 5)):
            t.putpixel((x, y), PAPEL[0] if y < 6 else PAPEL[1] if y < 14 else PAPEL[2])
    im.alpha_composite(b.contornar(t, c("#4a3230"))); b.ret(im, 19, 0, 2, 5, c("#b39866")); im.putpixel((19, 5), c("#4a3230")); return im


def cestinho():
    """Cesto raso onde o produto fica na prateleira. 52x15."""
    import objetos_vila as ov
    im = tela(52, 16); t = tela(52, 16)
    for y in range(3, 15):
        w = 23 - (y - 3) * .5
        for x in range(int(26 - w), int(26 + w)):
            t.putpixel((x, y), ov.PALHA[0] if y == 3 else ov.PALHA[1 + ((x // 2 + y) % 2) + (1 if x > 38 else 0)])
    im.alpha_composite(b.contornar(t, LINHA)); return im


def foco():
    """Cantos claros em volta do produto escolhido. 24x24, de nove partes."""
    im = tela(24, 24); k = c("#ffe08a")
    for x0, y0, dx, dy in ((0, 0, 1, 1), (23, 0, -1, 1), (0, 23, 1, -1), (23, 23, -1, -1)):
        for q in range(7):
            for e in range(2):
                b.ponto(im, x0 + dx * q, y0 + dy * e, k); b.ponto(im, x0 + dx * e, y0 + dy * q, k)
    return im


def balao_fala():
    """Balão de fala da vendedora. 28x24, de nove partes, com a ponta à esquerda."""
    im = tela(28, 24); t = tela(28, 24)
    for y in range(1, 23):
        for x in range(6 + (y in (1, 22)) * 2, 27 - (y in (1, 22)) * 2):
            t.putpixel((x, y), PAPEL[0] if y < 18 else PAPEL[1])
    for k in range(5):
        b.ret(t, 1 + k, 10 - k // 2, 1, 1 + k, PAPEL[0])
    im.alpha_composite(b.contornar(t, c("#4a3230"))); return im


# ------------------------------------------------------------------ vida, energia e especial
FERRO = [c(x) for x in ("#b8b2a2", "#7c7a80", "#4c4c5c", "#2e2e40", "#1a1a2a")]
CALC = [c(x) for x in ("#e4c88c", "#b59768", "#806c56", "#544a4c")]
VAOS = ((44, 9, 112, 10), (44, 24, 96, 7), (44, 36, 80, 6))             # vida, energia e especial, dentro da moldura


def moldura_vitais():
    """Placa de ferro presa em pedra antiga, com um medalhão de coração. 168x50."""
    im = tela(168, 50); n, n2 = b.ruido(121, 4), b.ruido(122, 9); t = tela(168, 50)
    for x0, y0, w, h in VAOS:                                          # trilhos de pedra lascada
        for y in range(y0 - 4, y0 + h + 4):
            for x in range(x0 - 12, x0 + w + 5 + int(3 * n(3, y))):
                if n(x * 1.3, y * 1.3) > .10 or x < x0 + w:
                    k = .7 + (y - y0 + 4) / (h + 8) * 2.0 + (n(x, y) - .5) * 1.3 + (n2(x, y) - .5); t.putpixel((x, y), CALC[max(0, min(3, int(k)))])
    im.alpha_composite(b.contornar(t, LINHA)); t = tela(168, 50)
    for x0, y0, w, h in VAOS:                                          # caneleta escura, com friso de ferro
        b.ret(t, x0 - 2, y0 - 2, w + 4, h + 4, FERRO[1]); b.ret(t, x0 - 2, y0 - 2, w + 4, 1, FERRO[0]); b.ret(t, x0 - 2, y0 + h + 1, w + 4, 1, FERRO[3]); b.ret(t, x0 - 1, y0 - 1, w + 2, h + 2, LINHA); b.ret(t, x0, y0, w, h, c("#1c1626")); b.ret(t, x0, y0, w, 1, c("#100c18"))
        for k in range(1, 4):
            b.ret(t, x0 + w * k // 4, y0 - 2, 1, 2, FERRO[3]); b.ret(t, x0 + w * k // 4, y0 + h + 1, 1, 1, LINHA)
        for x in (x0 - 2, x0 + w + 1):
            b.ret(t, x, y0 + h // 2 - 1, 1, 2, CALC[0])
    im.alpha_composite(t); t = tela(168, 50)
    for y in range(50):                                                # medalhão
        for x in range(46):
            d = math.hypot(x - 22, (y - 24.5) * 1.02) + (n(x, y) - .5) * 1.4
            if d < 21.5:
                a = (x - 22 + y - 24) / 30; t.putpixel((x, y), CALC[max(0, min(3, int(1.2 + a * 1.6 + (n(x * 1.5, y) - .5))))] if d > 17 else FERRO[max(0, min(4, int(1.6 - a * 1.3)))] if d > 14 else c("#1c1626") if d > 13 else c("#2a1a2a"))
    im.alpha_composite(b.contornar(t, LINHA))
    for k in range(8):                                                 # cravos
        a = k * math.pi / 4 + .39; b.ret(im, int(22 + math.cos(a) * 19), int(24.5 + math.sin(a) * 18.6), 2, 2, FERRO[0]); b.ponto(im, int(23 + math.cos(a) * 19), int(25.5 + math.sin(a) * 18.6), FERRO[3])
    V = [c(x) for x in ("#ffd0b8", "#f0705a", "#c83a40", "#8a2234", "#4e1428")]
    for y in range(-10, 12):                                           # coração lapidado
        for x in range(-11, 12):
            u, v = x / 9.4, -(y - 1) / 9.0
            if (u * u + v * v - 1) ** 3 - u * u * v ** 3 < 0:
                k = 2 + (x + y * 1.2) / 10 + (.9 if abs(x) < 1 else 0) - (1.2 if x < -3 and y < -3 else 0) + (.7 if (x + y) % 7 == 0 else 0); im.putpixel((22 + x, 24 + y), V[max(0, min(4, int(k)))])
    b.ret(im, 16, 18, 3, 2, V[0]); b.ponto(im, 16, 20, V[0]); r = random.Random(6)
    for x, y0, q in ((150, 20, 9), (158, 20, 5), (34, 44, 4), (143, 32, 7)):         # raiz seca que pende
        for k in range(q):
            b.ponto(im, x + (k > 4), y0 + k, c("#7d8a4c") if k % 3 else c("#a9a85e"))
    return im


def recheio(qual):
    """Interior de cada barra, com brilho em cima e veios que correm."""
    _, _, w, h = VAOS[("vida", "energia", "especial").index(qual)]; T_ = {"vida": ("#ffb49a", "#ee5f4c", "#cc3a3e", "#96263a", "#621a30"), "energia": ("#e6f0a0", "#a8cc62", "#76a44e", "#4a7a46", "#30543c"), "especial": ("#fff0c0", "#ffb654", "#f0683c", "#b0329c", "#5a1a86")}[qual]
    im = tela(w, h); n = b.ruido(130 + h, 7); T_ = [c(x) for x in T_]
    for y in range(h):
        for x in range(w):
            k = .4 + y / h * 3.2 + (n(x * .8 + y * 1.6, y) - .5) * 1.5 + (3 * x / w - 1.4 if qual == "especial" else 0) * .5; im.putpixel((x, y), T_[max(0, min(4, int(k)))])
    b.ret(im, 0, 0, w, 1, T_[0] if qual != "vida" else T_[1]); return im


def coracaozinho(cheio):
    """Coração de 9x8, para as fileiras de dez."""
    im = tela(9, 8)
    for j, l in enumerate((".kk.kk...", "krrkrrk..", "kwrrrRk..", "krrrrRk..", ".krrRk...", "..kRk....", "...k.....")):
        for i, k in enumerate(l):
            if k == "k":
                im.putpixel((i, j), c("#7a2632") if cheio else c("#8a7262"))
            elif k != "." and cheio:
                im.putpixel((i, j), c({"r": "#d8483f", "R": "#a83440", "w": "#ffb0a0"}[k]))
    return im


MARCAS = {"conversa": (".kkkkkkkkk.", "kaaaaaaaaak", "kaaaaaaaaak", "kaakakakaak", "kaaaaaaaaak", "kAAAAAAAAAk", ".kkkAAkkkk.", "...kAk.....", "...kk......"),
          "companhia": ("..kk.......", ".kook...kk.", ".kook..koOk", "kooook.koOk", "kooookkOOOk", "kooookOOOOk", "kooookOOOOk", ".kkkkkOOOOk", ".......kkk."),
          "presente": (".....kk.k..", "..kkkvvkvk.", ".kvvvkvvk..", "..kkkkvkk..", ".koooooook.", "koowoooooOk", "koooooooOOk", ".koooooOOk.", "..kkkkkkk..")}


def marca(nome, feita):
    """Marca do caderno: balão de conversa, duas pessoas juntas ou um agrado da horta. 11x10."""
    im = tela(11, 10); cor = {"a": "#7fae9c", "A": "#5a8a80", "o": "#d98a45", "O": "#a85f3a", "v": "#74a058", "w": "#f6cf8a", "k": "#5a3a34"}
    for y, l in enumerate(MARCAS[nome]):
        for x, k in enumerate(l):
            if k != "." and (feita or k == "k"):
                im.putpixel((x, y), c(cor[k]) if feita else c("#b39a78"))
    return im


def balao_cena():
    """Balão de fala das cenas: papel claro, contorno escuro e uma sombra fina embaixo. 24x24, em nove partes."""
    im = tela(24, 24)
    for y in range(24):
        for x in range(24):
            canto = min(x, 23 - x) + min(y, 23 - y)
            if canto < 2:
                continue
            beira = canto == 2 or x in (0, 23) or y in (0, 23); im.putpixel((x, y), LINHA if beira else PAPEL[2] if y > 20 or x > 21 else PAPEL[0] if y < 3 else PAPEL[1] if y > 17 else PAPEL[0])
    return im


def balao_ponta():
    """A ponta, um pouco torta, que encaixa por cima da beira de baixo."""
    im = tela(12, 9)
    for y, l in enumerate(("oooooooooooo", "kpppppppppk.", ".kpppppppk..", ".kppppppk...", "..kppppk....", "..kpppk.....", "...kpk......", "...kk.......", "............")):
        for x, z in enumerate(l):
            if z != ".":
                im.putpixel((x, y), {"k": LINHA, "p": PAPEL[1], "o": PAPEL[1]}[z])
    im.putpixel((0, 0), LINHA); im.putpixel((11, 0), LINHA); return im


def balao_seta():
    im = tela(7, 5)
    for y, l in enumerate(("kkkkkkk", ".kkkkk.", "..kkk..", "...k...", ".......")):
        [im.putpixel((x, y), c("#96482e")) for x, z in enumerate(l) if z == "k"]
    return im


PECAS = {"balao_cena": balao_cena, "balao_ponta": balao_ponta, "balao_seta": balao_seta, "janela_loja": janela_loja, "janela_ferraria": janela_ferraria, "gancho": gancho, "qualidade": lambda: estrela(True), "qualidade_vazia": lambda: estrela(False), "janela_mochila": janela_mochila, "janela_bau": janela_bau, "caderno": caderno, "placa": lambda: placa(False), "placa_ativa": lambda: placa(True), "etiqueta": etiqueta, "cestinho": cestinho, "foco": foco, "balao_fala": balao_fala, "vitais": moldura_vitais, "vida_cheia": lambda: recheio("vida"), "energia_cheia": lambda: recheio("energia"), "especial_cheia": lambda: recheio("especial"), "coracao_cheio": lambda: coracaozinho(True), "coracao_vazio": lambda: coracaozinho(False),
         **{f"marca_{n}{f}": (lambda n=n, f=f: marca(n, not f)) for n in MARCAS for f in ("", "_vazia")}, "painel": painel, "papel": papel, "espaco": espaco, "espaco_escolhido": lambda: espaco(True), **{f"oferta_{e}": (lambda e=e: oferta(e)) for e in ("normal", "sobre", "escolhida")},
         **{f"botao_{e}": (lambda e=e: botao(e)) for e in ("normal", "sobre", "apertado", "apagado")}, "aba_ativa": lambda: aba(True), "aba": lambda: aba(False), "cesta": cesta, "prateleira": prateleira}


def exportar(pasta):
    os.makedirs(pasta, exist_ok=True)
    for n, f in PECAS.items():
        f().save(f"{pasta}/{n}.png")


if __name__ == "__main__":
    s = Image.new("RGBA", (980, 560), (140, 187, 115, 255)); s.alpha_composite(janela_loja(), (4, 4)); s.alpha_composite(janela_mochila(), (510, 4)); s.alpha_composite(caderno(), (4, 320)); x = 450
    for n in ("placa", "placa_ativa", "etiqueta", "cestinho", "foco", "balao_fala", "coracao_cheio", "coracao_vazio", "marca_conversa", "marca_companhia", "marca_presente", "marca_conversa_vazia", "marca_companhia_vazia", "marca_presente_vazia", "espaco", "espaco_escolhido"):
        im = PECAS[n](); s.alpha_composite(im, (x, 330 + (0 if x < 800 else 90))); x += im.width + 5
        if x > 900:
            x = 450
    s.resize((1960, 1120), 0).convert("RGB").save(sys.argv[1])
