"""O balanço amarrado no tronco (capítulo 2, missão 1) e o ícone da tranca. Parte do desenho aprovado do balanço."""
from pathlib import Path
from PIL import Image

RAIZ = Path(__file__).resolve().parents[2] / "Jogo/Assets/_Project/Art"
VILA = RAIZ / "Environments/Village"
LINHA, CLARO, MEIO, FUNDO = (18, 11, 28, 255), (220, 199, 148, 255), (179, 152, 102, 255), (125, 102, 68, 255)


def corda(img, pontos):
    """Corda torcida de dois pixels, com contorno, passando pelos pontos."""
    traco = []
    for (x0, y0), (x1, y1) in zip(pontos, pontos[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0))
        traco += [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]
    for x, y in traco:
        for dx, dy in ((0, -1), (0, 2), (-1, 0), (1, 0), (-1, 1), (1, 1)):
            img.putpixel((x + dx, y + dy), LINHA)
    for i, (x, y) in enumerate(traco):
        img.putpixel((x, y), CLARO if i % 4 < 2 else MEIO)
        img.putpixel((x, y + 1), MEIO if i % 4 < 2 else FUNDO)


def balanco():
    img = Image.open(VILA / "balanco_0.png").convert("RGBA")
    corda(img, [(35, 134), (41, 135), (47, 132), (54, 126)])            # do assento ao tronco, com folga
    corda(img, [(53, 125), (59, 127), (65, 127), (69, 126)])            # duas voltas, uma mais torta
    corda(img, [(53, 129), (60, 132), (66, 131), (70, 130)])
    for x, y, c in ((56, 126, CLARO), (57, 126, CLARO), (58, 127, MEIO), (56, 127, CLARO), (57, 127, MEIO), (56, 128, MEIO), (57, 128, FUNDO), (58, 128, FUNDO), (58, 126, MEIO)):
        img.putpixel((x, y), c)                                          # o nó
    corda(img, [(57, 130), (56, 134), (58, 138)])                       # a ponta que sobrou
    img.save(VILA / "balanco_preso_0.png")
    Image.open(VILA / "balanco_sombra.png").save(VILA / "balanco_preso_sombra.png")


def tranca():
    mapa = ["................", "......####......", ".....#abba#.....", "....#a####b#....", "....#a#..#b#....", "....#a#..#b#....", "...##########...", "..#abbbbbbbcd#..",
            "..#bbb###bbcd#..", "..#bbb#e#bccd#..", "..#bbbb#bbccd#..", "..#bbbb#bcccd#..", "..#bbbbbccccd#..", "..#dcccccddd#...", "...#########....", "................"]
    cores = {"#": LINHA, "a": (206, 208, 214, 255), "b": (150, 152, 166, 255), "c": (110, 110, 130, 255), "d": (78, 76, 98, 255), "e": (52, 44, 60, 255)}
    img = Image.new("RGBA", (16, 16))
    for y, linha in enumerate(mapa):
        for x, letra in enumerate(linha):
            if letra in cores:
                img.putpixel((x, y), cores[letra])
    img.save(RAIZ / "Farming/icone_tranca.png")


balanco()
tranca()
