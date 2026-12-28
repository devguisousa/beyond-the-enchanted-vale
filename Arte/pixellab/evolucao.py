"""Evolução do protagonista: ícones de talento, números de nível e a página do caderno."""
import os
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import interface  # noqa: E402

b, c = m.base, m.base.c
K = "#1a1626"
# ícones de 16x16; cada um com a própria paleta
ICONES = {
    "coracao": ({"a": "#ffd0b8", "r": "#ee5f4c", "R": "#c83a40", "d": "#8a2234"}, (
        "................", "..kkkk...kkk....", ".karrrk.krrrk...", "karrrrrkrrrRRk..", "karrrrrrrrrRRk..", "krrrrrrrrrRRRk..", "krrrrrrrrRRRdk..", ".krrrrrrRRRdk...", ".krrrrrRRRRdk...", "..krrrRRRRdk....", "...krrRRRdk.....", "....krRRdk......", ".....kRdk.......", "......kk........", "................", "................")),
    "folego": ({"a": "#f0fbd0", "g": "#a8cc62", "G": "#76a44e", "d": "#4a7a46"}, (
        "................", "........kkkkk...", ".....kkkaaggGk..", "...kkaaggggGGk..", "..kaagggGgGGdk..", ".kaggggGgGGGdk..", ".kagggGgGgGdk...", "kagggGgGGGGdk...", "kaggGgGgGGdk....", "kagGgGGGGdk.....", "kgGgGgGddk......", ".kGGGddkk.......", "kdkkkkk.........", "kdk.............", ".k..............", "................")),
    "bota": ({"a": "#d8ae76", "m": "#a9744a", "M": "#744a38", "d": "#4a2f30", "f": "#e8dfc4"}, (
        "................", "...kkkkkkk......", "...kfffffk......", "...kaammMk......", "....kammMk......", "....kammMk......", "....kammMk......", "....kafmMk......", "....kammMkk.....", "....kafmmmMkk...", "....kammmmmmMk..", "....kammmmmmMMk.", "....kdddddddddk.", "....kdkkkddddk..", ".....k...kkkk...", "................")),
    "tigela": ({"v": "#fff4dc", "o": "#f0a24a", "O": "#c8662e", "g": "#8fbf5a", "a": "#d8b48a", "m": "#a9744a", "M": "#744a38"}, (
        "................", ".....v....v.....", "......v..v......", ".....v....v.....", "................", "...kkkkkkkkkk...", "..kooogooOooOk..", ".koogooooOogOOk.", "kaaaaaaaaaaaaamk", "kammmmmmmmmmmMMk", ".kammmmmmmmmMMk.", ".kammmmmmmmmMMk.", "..kammmmmmmMMk..", "...kkmmmmMMkk...", ".....kkkkkk.....", "................")),
    "ampulheta": ({"a": "#ffe8a8", "o": "#d8a048", "O": "#8a5a2c", "w": "#dfe9ee", "s": "#9fb4c8", "p": "#cf97ff", "P": "#9353ea"}, (
        "...kkkkkkkkk....", "...kaooooooOk...", "...kkkkkkkkkk...", "....kwpppPsk....", "....kwpppPsk....", "....kwwpPssk....", ".....kwpPsk.....", "......kpPk......", "......kwpk......", ".....kwwpsk.....", "....kwwwpssk....", "....kwwpppsk....", "....kwpppPPk....", "...kkkkkkkkkk...", "...kaooooooOk...", "...kkkkkkkkkk...")),
    "runa": ({"w": "#ffffff", "p": "#cf97ff", "P": "#9353ea", "d": "#5a2fb0", "x": "#2b1a5e"}, (
        "................", ".....kkkkkk.....", "...kkpPPPPpkk...", "..kpPxxxxxxPdk..", ".kpPxxxwwxxxPdk.", ".kPxxxwxxwxxxdk.", "kpPxxwxxxxwxxPdk", "kPxxxxwxxwxxxxdk", "kPxxxxxwwxxxxxdk", "kpPxxxxwwxxxxPdk", ".kPxxwwwwwwxxdk.", ".kpPxxxwwxxxPdk.", "..kpPxxxxxxPdk..", "...kkdPPPPdkk...", ".....kkkkkk.....", "................")),
}
DIGITOS = ("xxx x.x x.x x.x xxx", ".x. xx. .x. .x. xxx", "xxx ..x xxx x.. xxx", "xxx ..x .xx ..x xxx", "x.x x.x xxx ..x ..x", "xxx x.. xxx ..x xxx", "xxx x.. xxx x.x xxx", "xxx ..x .x. .x. .x.", "xxx x.x xxx x.x xxx", "xxx x.x xxx ..x xxx")
CRITICO = ("......k......", ".k...kyk...k.", ".kyk.kyk.kyk.", "..kyykwkyyk..", "...kywwwyk...", ".kkkwwwwwkkk.", "kyyywwwwwyyyk", ".kkkwwwwwkkk.", "...kywwwyk...", "..kyykwkyyk..", ".kyk.kyk.kyk.", ".k...kyk...k.", "......k......")


def icone(nome):
    cores, linhas = ICONES[nome]; im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, l in enumerate(linhas):
        for x, z in enumerate(l):
            if z != ".":
                im.putpixel((x, y), c(K if z == "k" else cores[z]))
    return im


def digito(n):
    """Número de 3x5 com contorno, em 6x8 (medidas pares)."""
    im = Image.new("RGBA", (6, 8), (0, 0, 0, 0))
    for y, l in enumerate(DIGITOS[n].split()):
        for x, z in enumerate(l):
            if z == "x":
                im.putpixel((x + 1, y + 1), c("#ffffff"))
    return b.contornar(im, c(K))


def critico():
    im = Image.new("RGBA", (14, 14), (0, 0, 0, 0))
    for y, l in enumerate(CRITICO):
        for x, z in enumerate(l):
            if z != ".":
                im.putpixel((x, y), c({"k": K, "y": "#ffb03a", "w": "#fff7e0"}[z]))
    return im


def pagina():
    """Página de talentos: dobra à esquerda e um risco à mão acima da descrição. 432x188."""
    P = interface.PAPEL; im = Image.new("RGBA", (432, 188), (0, 0, 0, 0)); interface.folha_de_papel(im, 1, 1, 430, 186, 29); n = b.ruido(44, 7)
    for y in range(6, 182):
        if y % 7:
            im.putpixel((116, y), P[3])
    for x in range(126, 420):
        y = 131 + round(n(x, 3) * 2); im.putpixel((x, y), P[3]) if (x * 5) % 31 else None
    for k in (224, 324):                                               # colunas, só marcadas em cima e embaixo
        for y in list(range(10, 20)) + list(range(112, 124)):
            im.putpixel((k, y), P[2])
    return im


def exportar(icones, monstros, molduras):
    for n in ICONES:
        icone(n).save(f"{icones}/icone_{n}.png")
    for i in range(10):
        digito(i).save(f"{monstros}/nivel_{i}.png")
    critico().save(f"{monstros}/sinal_critico.png"); pagina().save(f"{molduras}/caderno_talentos.png")
    import nivel; nivel.faixa().save(f"{molduras}/faixa_nivel.png")


if __name__ == "__main__":
    s = Image.new("RGBA", (440, 230), (90, 100, 90, 255)); s.alpha_composite(pagina(), (4, 4))
    for i, n in enumerate(ICONES):
        s.alpha_composite(icone(n).resize((32, 32), 0), (130 + i * 44, 30))
    for i in range(10):
        s.alpha_composite(digito(i), (10 + i * 7, 205))
    s.alpha_composite(critico(), (100, 202)); s.resize((1320, 690), 0).convert("RGB").save(sys.argv[1] + "/evolucao.png")
