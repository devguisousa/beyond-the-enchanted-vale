"""Leva a arte aprovada para o projeto da Unity (Jogo/Assets/_Project/Art).

Além das imagens, grava a disposição da cena de teste em JSON, lida pelo
construtor de cena do editor.
"""
import json
import os
import random
import shutil
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

PROJ = os.path.join(m.AQUI, "..", "..", "Jogo", "Assets", "_Project")
ART = os.path.join(PROJ, "Art")
OBJETOS = ("casa", "arvore1", "arvore2", "muro", "cerca", "barril", "toco", "lampiao")
JANELA = (38, 136, 72, 156)          # vidros da casa, acima das flores (no recorte da casa)


def pasta(*p):
    d = os.path.join(ART, *p)
    os.makedirs(d, exist_ok=True)
    return d


def sombra(w, nome):
    """Sombra em massa única, com borda irregular, separada do objeto."""
    if nome.startswith("arvore"):
        rx, ry = w * .42, 15
    elif nome == "casa":
        rx, ry = w * .55, 14
    else:
        rx, ry = w * .5 + 3, 5 if w < 60 else 6
    im = Image.new("RGBA", (int(rx) * 2 + 8, int(ry) * 2 + 6), (0, 0, 0, 0))
    n = m.base.ruido(int(w) + 7, 5)
    cx, cy = im.width / 2, im.height / 2
    for y in range(im.height):
        for x in range(im.width):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + (n(x, y) - .5) * .35 < 1:
                im.putpixel((x, y), (12, 44, 44, 118))
    return im


def janela_acesa(casa):
    """Só os vidros, em cor de luz: aparece à noite por cima da casa."""
    o = Image.new("RGBA", casa.size, (0, 0, 0, 0))
    x0, y0, x1, y1 = JANELA
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = casa.getpixel((x, y))
            if a and b > r + 14 and b >= g - 4:
                k = min(1, (r + g + b) / 380)
                o.putpixel((x, y), (255, int(150 + 60 * k), int(60 + 60 * k), 255))
    return o


LETRAS = {"E": ("######", "##....", "##....", "#####.", "##....", "##....", "######")}


def tecla(letra):
    """Ícone de tecla de 16x16 px (medidas pares: com ímpar, o centro cai no meio de um pixel), mostrado sobre quem pode conversar."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    m.base.ret(im, 1, 0, 14, 16, (28, 44, 70, 255)); m.base.ret(im, 0, 1, 16, 14, (28, 44, 70, 255))
    m.base.ret(im, 1, 1, 14, 12, (244, 234, 210, 255)); m.base.ret(im, 1, 13, 14, 2, (174, 146, 110, 255))
    for j, l in enumerate(LETRAS[letra]):
        for i, c in enumerate(l):
            if c == "#":
                im.putpixel((5 + i, 3 + j), (28, 44, 70, 255))
    return im


def main():
    shutil.copy(f"{m.SAIDA}/heroi.png", pasta("Characters", "Hero"))
    sombra(20, "heroi").save(f"{pasta('Characters', 'Hero')}/heroi_sombra.png")
    mor = pasta("Characters", "Morgana")
    shutil.copy(f"{m.SAIDA}/morgana.png", mor)
    sombra(18, "morgana").save(f"{mor}/morgana_sombra.png")
    # rosto provisório para o diálogo: recorte do próprio sprite, até existir um retrato
    Image.open(f"{m.SAIDA}/morgana.png").convert("RGBA").crop((26, 15, 54, 43)).save(f"{mor}/morgana_rosto.png")
    tecla("E").save(f"{pasta('UI')}/tecla_e.png")
    amb, chao = pasta("Environments", "FamilyHouse"), pasta("Tilesets", "GrassDirt")
    for n in OBJETOS:
        im = Image.open(f"{m.SAIDA}/{n}.png").convert("RGBA")
        im.save(f"{amb}/{n}.png")
        sombra(im.width, n).save(f"{amb}/{n}_sombra.png")
        if n == "casa":
            janela_acesa(im).save(f"{amb}/casa_janela_acesa.png")
    shutil.copy(f"{m.SAIDA}/tileset_grama_terra.png", f"{chao}/grama_terra.png")
    shutil.copy(f"{m.SAIDA}/tile_grama_lisa.png", f"{chao}/grama_lisa.png")

    # grade do chão: 0 a 15 = tile da folha; 16 = grama lisa; 17 = grama com tufos espelhada
    indice = {}
    for t in json.load(open(f"{m.ORI}/tileset/grama_terra.json"))["tileset_data"]["tiles"]:
        b, c = t["bounding_box"], t["corners"]
        indice[tuple(c[i] == "upper" for i in ("NW", "NE", "SW", "SE"))] = b["y"] // m.T * 4 + b["x"] // m.T
    linhas = m.grade(random.Random(5))
    tiles = [16 if v == "liso" else 17 if v == "espelhado" else indice[k] for l in linhas for k, v in l]

    # decoração: tudo o que foi pintado por cima dos tiles (manchas de tom, flores e horta)
    base, final = m.chao_base(linhas, m.tileset()), m.chao()
    deco = Image.new("RGBA", base.size, (0, 0, 0, 0))
    for y in range(base.height):
        for x in range(base.width):
            p = final.getpixel((x, y))
            if p != base.getpixel((x, y)):
                deco.putpixel((x, y), p)
    deco.save(f"{amb}/chao_decoracao.png")

    cena = {"width": m.W, "height": m.H, "tile": m.T, "columns": m.W // m.T, "rows": len(linhas), "fullGrass": indice[(True,) * 4], "tiles": tiles,
            "objects": [{"name": n, "x": x, "baseY": b} for n, x, b in m.POSICOES]}
    ed = os.path.join(PROJ, "Editor", "TestScene")
    os.makedirs(ed, exist_ok=True)
    json.dump(cena, open(f"{ed}/family_house_layout.json", "w"), indent=1)
    print("exportado:", sum(len(f) for _, _, f in os.walk(ART)), "imagens")


if __name__ == "__main__":
    main()
