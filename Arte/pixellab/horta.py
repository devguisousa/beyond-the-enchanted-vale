"""Canteiros, plantas e ícones da horta, desenhados por código na paleta do jogo."""
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

b, c = m.base, m.base.c
ESCURO = c("#1a141f")
CORES = {"v": "#2d5f43", "V": "#447f52", "g": "#66a35f", "G": "#93c272", "L": "#c4dd8e", "o": "#a94a2c", "O": "#d9703a", "Y": "#f0a868", "p": "#7c8f5a", "P": "#a9b98a", "w": "#dfe6c4",
         "a": "#2f5f7d", "A": "#5b8b9b", "B": "#a5cdc9", "m": "#4a464a", "M": "#8d8476", "N": "#cdc4ab", "s": "#6a4437", "S": "#aa7d57", "T": "#dcc39a", "k": "#1a141f", "r": "#8a2430", "R": "#c8382f", "q": "#f0907a", "z": "#8a5a24", "Z": "#d8a03c", "x": "#f6d878"}

PLANTAS = {
    "cenoura": (("....", ".LG.", "G..g", ".VV."),
                ("..G....", "G.gG.G.", ".GgGg..", "..VgV..", "...V..."),
                ("...G..G..", ".G.gG.gG.", "GgGgGGg.G", ".gGVgVgG.", "..VgVgV..", "...VvV..."),
                ("...G...G...", ".G.gG.Gg.G.", "GgG.GgG.GgG", ".gGgGgGgGg.", "..VgVgVgV..", "...VvVvV...", "...YOOOo...", "....OOo....")),
    "couve": (("....", ".LL.", "GggG", ".VV."),
              ("..LG...", ".GGgG..", "GgLGgg.", ".VgVgV.", "..vVv.."),
              ("...LGL...", ".LGgGgG..", "GgLGwGgG.", "GgGwwGggV", ".VgGgGVV.", "..vVvVv.."),
              ("...LGGL.L..", ".LGgGgGGgL.", "LGgLGwLGgGG", "GgLGwwwGLgg", "GGgLwwGgGgV", ".VgGgGgGVV.", "..VvgVgVv..", "...vvVvv...")),
    "tomate": (("....", ".LG.", "G..g", ".VV."),
               ("..G.G..", ".GgGg..", "G.VgG..", ".gVgg..", "..V...."),
               ("..G.GG...", ".GgGgGg..", "GgYVgGgG.", ".gGVgYg..", "GgVgVgG..", "..gVg....", "...V....."),
               ("...G.GG....", ".GgGgGgG...", "GgRqVgGgGg.", ".gRrVGRqgG.", "GgVgVgRrg..", ".GRqVgGgG..", "..RrVgg....", "....V......")),
    "abobora": (("....", ".LG.", "G..g", ".VV."),
                (".G..G..", "GgGgGg.", ".GVgGG.", "..VgV.."),
                ("..GG..G..", ".GggGgGg.", "GgYGgVgG.", ".GgVgGgVG", "..VgVgV.."),
                ("..GG...G...", ".GgGgGgGg..", "GgG.YOOYgG.", ".GgYOOoOOg.", "..gOOoOOoV.", "..VoOOoOoV.", "....ooooo..")),
}
ICONES = {
    "regador": ("..........kk....", ".........kAAk...", "........kA..Ak..", "kk......kA..Ak..", "kBk....kkkkkkAk.", ".kBk..kBBAAAAkk.", "..kBkkBBAAAAaak.", "...kBkBAAAAAaak.", "....kkBAAAAAaakk",
                "......kBAAAAaaAk", "......kBAAAAaaAk", "......kBAAAAaaAk", "......kAAAAAaakk", "......kAAAaaaak.", ".......kkkkkkk.."),
    "cenoura": ("..........G.g...", ".........gG.Gg..", "........GgGgG...", ".........VgVG...", ".......kkkVV....", "......kYOOkk....", ".....kYOOOok....", "....kYOOoOok....", "...kYOOOOok.....", "...kOoOOok......", "..kYOOOok.......", "..kOOook........", ".kOOok..........", ".kOkk...........", "..k............."),
    "couve": ("......kkkk......", "....kkLGGLkk....", "...kLGgGGgGLk...", "..kGgLGwLGgGGk..", ".kLGgGwwwGLgGgk.", ".kGgLGwwwwGgGgk.", ".kGGgLwwGwgGgVk.", ".kgGgGgGGgGgVVk.", ".kVgGgGgGgGgVvk.", "..kVgVgGgVgVvk..", "..kkVVgVVgVvkk..", "....kkvVvvkk....", "......kPPk......", "......kPwk......", ".......kk......."),
    "tomate": ("................", "......G.G.......", ".....kGVGk......", "...kkGgVgGkk....", "..kRRRVRRRRRk...", "..kRqRRRRRRrk...", ".kRqqRRRRRRrrk..", ".kRqRRRRRRRrrk..", ".kRRRRRRRRRrrk..", ".kRRRRRRRRrrrk..", "..kRRRRRRrrrk...", "..krRRRRrrrrk...", "...kkrrrrrkk....", ".....kkkkk......"),
    "abobora": ("........VV......", ".......VgV......", "....kkkVVkkk....", "..kkYOkOOOkOkk..", ".kYOOoOYOOoOOok.", ".kYOoOOYOOOoOok.", "kYOOoOYYOOOoOook", "kYOOoOYOOOOoOook", "kYOOoOYOOOOoOook", "kOOOoOOOOOOoOook", ".kOOoOOOOOOoook.", ".kkOoOOOOOOookk.", "...kkooooookk...", ".....kkkkkk....."),
    "moeda": ("................", ".....kkkkkk.....", "...kkxxZZZZkk...", "..kxxZZZZZZZzk..", ".kxxZZzzzzZZZzk.", ".kxZZzxxZZzZZzk.", "kxxZzxZZZZZzZZzk", "kxZZzxZkkZZzZZzk", "kxZZzZZkkZZzZZzk", "kxZZzZZZZZZzZzzk", ".kZZZzZZZZzZZzk.", ".kZZZZzzzzZZzzk.", "..kZZZZZZZZzzk..", "...kkzzzzzzkk...", ".....kkkkkk....."),
    "pao": ("................", "................", "......kkkkk.....", "....kkTTTTSkk...", "...kTTkTTSSSSk..", "..kTTTkTSkSSZSk.", ".kTTSTTTSkSSZZk.", ".kTSSTkSSSSkZZk.", ".kSSSSkSSZSkZzk.", ".kZSSSSSZZZZzzk.", ".kzZZSZZZZZzzk..", "..kzzZZZzzzzk...", "...kkzzzzzkk....", ".....kkkkk......"),
    "geada": ("................", ".....kk..kk.....", "....kNNkkNNk....", "....kNBNNBNk....", ".....kNxxNk.....", "...kkNBxxBNkk...", "..kNNBNNNNBNNk..", "...kkkNBBNkkk...", ".....kkNNkk.....", ".......kGk......", "...kk..kGk......", "..kVGk.kGkkk....", "...kGGkkGGVk....", "....kkkkGkk....."),
    "lua": ("................", "......kkkk......", "....kkBBBAkk....", "...kBBNBBAAAk...", "..kBNNBBBAAaak..", "..kBBBBNBAAaak..", ".kABBBBBAAAaaak.", ".kkaaaaaaaaaakk.", "...kkNNMNNkk....", ".....kNNMk......", ".....kNNMk......", ".....kNNMk......", "....kNNMMMk.....", ".....kkkkk......"),
    "galho": ("............kk..", "..........kkSk..", "....kk...kSTk...", "....kSk.kSTsk...", ".....kSkSTsk....", ".....kSSTsk.kk..", "......kTSskkSk..", ".....kTSsSSSk...", "....kTSskkkk....", "...kTSsk........", "..kTSsk.........", ".kTSsk..........", ".kSsk...........", "..kk............"),
    "maca": ("........VV......", ".......VkGG.....", "....kkkVkGgk....", "...kRRRVRRRRk...", "..kRqqRRRRRRrk..", ".kRqqRRRRRRRrk..", ".kRqRRRRRRRRrrk.", ".kRRRRRRRRRRrrk.", ".kRRRRRRRRRRrrk.", ".kRRRRRRRRRrrrk.", "..kRRRRRRRrrrk..", "..krRRRRRrrrrk..", "...krrRrrrrrk...", "....kkkrrkkk....", ".......kk......."),
    "gota": (".......k........", "......kBk.......", "......kBk.......", ".....kBAAk......", ".....kBAAk......", "....kBAAAak.....", "....kBAAAak.....", "....kAAAaak.....", ".....kAaak......", "......kkk......."),
}


def desenho(linhas, contorno=None):
    im = Image.new("RGBA", (max(len(l) for l in linhas) + (2 if contorno else 0), len(linhas) + (2 if contorno else 0)), (0, 0, 0, 0))
    d = 1 if contorno else 0
    for j, l in enumerate(linhas):
        for i, k in enumerate(l):
            if k != ".":
                im.putpixel((i + d, j + d), c(CORES[k]))
    return b.contornar(im, contorno) if contorno else im


def folha_plantas(nome):
    """4 fases em quadros de 16x16, com a base encostada embaixo."""
    o = Image.new("RGBA", (64, 16), (0, 0, 0, 0))
    for i, fase in enumerate(PLANTAS[nome]):
        im = desenho(fase, c("#16302c") if i else None)
        o.alpha_composite(im, (i * 16 + (16 - im.width) // 2, 16 - im.height))
    return o


FIGURAS = {  # desenho no saquinho de sementes
    "cenoura": ("..G.G.", "...G..", "..YO..", ".YOOo.", ".OOo..", ".Oo..."), "couve": (".GLLG.", "GLwwLG", "LwwwLg", "GLwLGg", ".GgGg."),
    "tomate": ("..Gg..", ".RVRr.", "RqRRRr", "RRRRRr", ".RRRr."), "abobora": ("...V..", ".YOOo.", "YOoOOo", "YOoOOo", ".OoOo."),
}


def sementes(nome, faixa):
    """Saquinho de papel amassado, amarrado em cima, com a planta desenhada."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); des = ("...kkk.kkk......", "..kTTSkTTSk.....", "...kTTSTSk......", "...kSffsSk......", "..kTSffSSSk.....", ".kTTTTTTTSSk....", ".kTPPPPPPPSk....", "kTTPPPPPPPSSk...", "kTTPPPPPPPSSk...", "kTTPPPPPPPSSk...", "kTTPPPPPPPSSk...", "kTTPPPPPPPSsk...", ".kTTTTTTTSsk....", ".kSSSSSSssk.....", "..kkkkkkkk......")
    cor = {"k": ESCURO, "T": c("#e6d2a6"), "S": c("#c4a273"), "s": c("#94704c"), "P": c("#f6ecd0"), "f": c(faixa)}
    for j, l in enumerate(des):
        for i, k in enumerate(l):
            if k != ".":
                im.putpixel((i + 1, j), cor[k])
    im.alpha_composite(desenho(FIGURAS[nome]), (5, 6)); return im


def canteiro(molhado):
    """Terra lavrada com três sulcos, 30x24."""
    r = random.Random(3)
    base = ("#3a2526", "#4a302d", "#5a3d35", "#6b4a3c") if molhado else ("#4f352e", "#694838", "#7f5a44", "#9a7355")
    im = Image.new("RGBA", (32, 26), (0, 0, 0, 0))
    for y in range(24):
        for x in range(30):
            canto = min(x, 29 - x) + min(y, 23 - y)
            if canto < 3 or (canto < 4 and r.random() < .5) or (min(x, 29 - x, y, 23 - y) == 0 and r.random() < .35):
                continue
            s = y % 8
            tom = 3 if s in (1, 2) else 2 if s in (3, 4) else 1 if s < 7 else 0
            if r.random() < .10:
                tom = max(0, min(3, tom + r.choice((-1, 1))))
            im.putpixel((x + 1, y + 1), c(base[tom]))
    return b.contornar(im, c("#3b2a26" if not molhado else "#2b1c1f"))


def selecao():
    """Moldura do canteiro escolhido: só os cantos."""
    im = Image.new("RGBA", (34, 28), (0, 0, 0, 0))
    claro = c("#f4ead2")
    for x0, y0, dx, dy in ((0, 0, 1, 1), (33, 0, -1, 1), (0, 27, 1, -1), (33, 27, -1, -1)):
        for k in range(7):
            for e in range(2):
                b.ponto(im, x0 + dx * k, y0 + dy * e, claro); b.ponto(im, x0 + dx * e, y0 + dy * k, claro)
    return im


CHAO = {  # soltos no chão, para apanhar com a mão
    "lua": ("................", "......kkkk......", "....kkBBBAkk....", "...kBBNBBAAAk...", "..kBNNBBBAAaak..", "..kBBBBNBAAaak..", ".kABBBBBAAAaaak.", ".kkaaaaaaaaaakk.", "...kkNNMNNkk....", ".....kNNMk......", ".....kNNMk......", ".....kNNMk......", "....kNNMMMk.....", ".....kkkkk......"),
    "galho": ("...k..........kk....", "..kSk...kk...kTk....", "...kSkkkTTkkkTsk....", "....kTTTSSTTSskkkk..", ".kkkSSSsskSSSTTTTSk.", "kSTSsskkk.kkkssSSsk.", ".kkkk........kkkkk.."),
    "maca": ("......VG........", "...kkkVkk.......", "..kRRRVRRk......", ".kRqRRRRrrk.....", ".kRqRRRRrrkkkk..", ".kRRRRRRrrkRRrk.", "..kRRRRrrkRqRRrk", "...krrrrkkRRRRrk", "....kkkk.krRRrk.", "..........kkkk.."),
    "seixos": ("......kkkk......", ".....kNNNMk.....", "...kkNNMMMmk....", "..kNNkMMMmmk.kk.", ".kNNMMkmmmkkkNMk", ".kNMMMmkkk.kNMmk", "..kkkkk.....kkk."),
}


def exportar(pasta):
    os.makedirs(pasta, exist_ok=True)
    for n, l in CHAO.items():
        desenho(l).save(f"{pasta}/chao_{n}.png")
    for n in PLANTAS:
        folha_plantas(n).save(f"{pasta}/planta_{n}.png")
    canteiro(False).save(f"{pasta}/canteiro_seco.png"); canteiro(True).save(f"{pasta}/canteiro_molhado.png"); selecao().save(f"{pasta}/canteiro_selecao.png")
    for n, l in ICONES.items():
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); im.alpha_composite(desenho(l), (0, 0)); im.save(f"{pasta}/icone_{n}.png")
    for n, faixa in (("cenoura", "#c4562e"), ("couve", "#447f52"), ("tomate", "#c8382f"), ("abobora", "#d08a34")):
        sementes(n, faixa).save(f"{pasta}/icone_sementes_{n}.png")


if __name__ == "__main__":
    exportar(f"{m.SAIDA}/horta")
