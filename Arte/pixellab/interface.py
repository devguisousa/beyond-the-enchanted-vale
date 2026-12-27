"""Molduras da interface: madeira por fora, papel nos cartões. Imagens de nove partes.

Os cantos têm os detalhes. As bordas são iguais ao longo do comprimento, porque esticam.
"""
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
    im = tela(48, 48); b.ret(im, 4, 4, 40, 40, AZUL); perfil = [LINHA, MAD[0], MAD[1], MAD[1], MAD[2], MAD[2], MAD[3], LINHA]
    b.ret(im, 9, 9, 30, 2, FUNDO); b.ret(im, 9, 9, 2, 30, FUNDO)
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
    im = tela(24, 24); b.ret(im, 0, 0, 24, 24, c("#f0c050") if sel else c("#5e4a48")); b.ret(im, 1, 1, 22, 22, c("#2f4a5c") if sel else c("#1f2a42")); b.ret(im, 1, 1, 22, 2, FURO if not sel else c("#223648")); b.ret(im, 1, 1, 2, 22, FURO if not sel else c("#223648"))
    for x, y in ((0, 0), (23, 0), (0, 23), (23, 23)):
        im.putpixel((x, y), (0, 0, 0, 0))
    b.ret(im, 3, 22, 18, 1, c("#8a94a4") if sel else c("#34425e"))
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


PECAS = {"painel": painel, "papel": papel, "espaco": espaco, "espaco_escolhido": lambda: espaco(True), **{f"oferta_{e}": (lambda e=e: oferta(e)) for e in ("normal", "sobre", "escolhida")},
         **{f"botao_{e}": (lambda e=e: botao(e)) for e in ("normal", "sobre", "apertado", "apagado")}, "aba_ativa": lambda: aba(True), "aba": lambda: aba(False), "cesta": cesta, "prateleira": prateleira}


def exportar(pasta):
    os.makedirs(pasta, exist_ok=True)
    for n, f in PECAS.items():
        f().save(f"{pasta}/{n}.png")


if __name__ == "__main__":
    s = Image.new("RGBA", (330, 60), (140, 187, 115, 255)); x = 4
    for f in PECAS.values():
        im = f(); s.alpha_composite(im, (x, 4)); x += im.width + 4
    import horta
    for i, n in enumerate(horta.FIGURAS):
        s.alpha_composite(horta.sementes(n, "#c4562e"), (4 + i * 20, 42 + 0)) if False else None
    s.resize((1980, 360), 0).convert("RGB").save(sys.argv[1])
