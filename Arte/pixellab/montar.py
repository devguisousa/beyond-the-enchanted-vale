"""Monta a cena de teste com as peças geradas no PixelLab (pasta original/).

- personagens: junta as animações numa folha única por personagem, com paleta compartilhada;
- chão: monta o tileset Wang de 32 px e ajusta as cores à paleta do jogo;
- objetos: recorta as sobras e corrige cores.
"""
import colorsys
import glob
import json
import math
import os
import random
import sys
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "teste-visual"))
sys.dont_write_bytecode = True
import cenario as base  # noqa: E402

ORI, SAIDA = os.path.join(AQUI, "original"), os.path.join(AQUI, "png")
W, H, T, Q = 640, 360, 32, 80
DIRECOES = ("south", "south-east", "east", "north-east", "north")
CORES_HEROI = 56


def colar(folha, im, col, lin):
    folha.paste(im, (col * Q + (Q - im.width) // 2, lin * Q + (Q - im.height) // 2))


def andar_costas(rot):
    """Caminhada de costas feita por código: usada quando o PixelLab não gerou a direção norte."""
    b = rot.getbbox()
    pe, saia, meio = b[3] - 4, b[3] - 13, (b[0] + b[2]) // 2
    passos = ((0, -1), (0, -2), (0, -1), (0, 0), (-1, 0), (-2, 0), (-1, 0), (0, 0))
    for i, (e, d) in enumerate(passos):
        q = Image.new("RGBA", rot.size, (0, 0, 0, 0))
        for x0, x1, dy in ((0, meio, e), (meio, rot.width, d)):
            q.paste(rot.crop((x0, pe, x1, rot.height)), (x0, pe + dy))
        sobe, lado = -1 if i in (1, 2, 5, 6) else 0, 1 if i in (1, 2) else -1 if i in (5, 6) else 0
        barra, corpo = rot.crop((0, saia, rot.width, pe + 1)), rot.crop((0, 0, rot.width, saia + 1))
        q.alpha_composite(barra, (max(0, lado), saia)) if lado >= 0 else q.alpha_composite(barra.crop((1, 0, barra.width, barra.height)), (0, saia))
        if sobe:
            q.paste(corpo.crop((0, 1, corpo.width, corpo.height)), (0, 0))
        else:
            q.paste(corpo, (0, 0))
        yield q


def realcar_roxo(im):
    """O roxo saturado é reservado para a Morgana e a magia."""
    im = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            p = im.getpixel((x, y))
            h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in p[:3]))
            if p[3] and .70 < h < .82 and s > .26 and v > .22:
                c = colorsys.hsv_to_rgb(h, min(1, s * 1.22), min(1, v * 1.22))
                im.putpixel((x, y), tuple(round(k * 255) for k in c) + (p[3],))
    return im


def personagem(pasta, anims, cores=CORES_HEROI, ajuste=None):
    """Linhas: parado e cada animação, x 5 direções. Pés na linha 65 de cada quadro de 80 px."""
    folha = Image.new("RGBA", (Q * 8, Q * 5 * (len(anims) + 1)), (0, 0, 0, 0))
    for d, nome in enumerate(DIRECOES):
        rot = Image.open(f"{ORI}/{pasta}/rotations/{nome}.png").convert("RGBA")
        for i in range(8):                               # respiração: o tronco sobe 1 px
            q = Image.new("RGBA", (Q, Q), (0, 0, 0, 0))
            q.alpha_composite(rot, (14, 14))
            if i in (3, 4, 5):
                tronco = q.crop((0, 0, Q, 48))
                q.paste(tronco.crop((0, 1, Q, 48)), (0, 0))
            folha.paste(q, (i * Q, d * Q))
        for a, anim in enumerate(anims):
            quadros = [Image.open(f).convert("RGBA") for f in sorted(glob.glob(f"{ORI}/{pasta}/animations/{anim}/{nome}/*.png"))[:8]]
            if not quadros and nome == "north":
                quadros = list(andar_costas(rot))
            for i, im in enumerate(quadros):
                colar(folha, im, i, (a + 1) * 5 + d)
    alfa = folha.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    fundo = Image.new("RGB", folha.size, (20, 14, 26))
    fundo.paste(folha.convert("RGB"), (0, 0), alfa)
    q = fundo.quantize(cores, method=Image.MEDIANCUT, dither=0).convert("RGB").convert("RGBA")
    q.putalpha(alfa)
    return ajuste(q) if ajuste else q


def por_canal(p, de, para):
    return tuple(max(0, min(255, round(v * b / a))) for v, a, b in zip(p[:3], de, para)) + (255,)


def tileset():
    im = Image.open(f"{ORI}/tileset/grama_terra.png").convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[1] >= p[0]:
                px[x, y] = por_canal(p, (165, 196, 95), (140, 187, 115))
            else:
                px[x, y] = por_canal(p, (249, 206, 126), (212, 183, 134))
    tiles = {}
    for t in json.load(open(f"{ORI}/tileset/grama_terra.json"))["tileset_data"]["tiles"]:
        b, c = t["bounding_box"], t["corners"]
        k = tuple(c[i] == "upper" for i in ("NW", "NE", "SW", "SE"))
        tiles[k] = im.crop((b["x"], b["y"], b["x"] + b["width"], b["y"] + b["height"]))
    im.save(f"{SAIDA}/tileset_grama_terra.png")
    return tiles


TERRA = {(9, 6), (9, 7), (9, 8), (10, 8), (9, 9), (10, 9), (11, 9), (12, 9), (12, 8), (13, 8), (14, 8), (15, 8), (16, 8), (16, 9), (17, 9),
         (18, 9), (19, 9), (20, 9), (21, 9), (8, 9), (8, 10), (9, 10), (8, 11), (7, 11), (7, 12), (8, 12)}


def tile_liso(cheio):
    """O mesmo tile de grama, sem os tufos."""
    cor = max(cheio.getcolors(4096))[1]
    liso = cheio.copy()
    for y in range(T):
        for x in range(T):
            if sum(cheio.getpixel((x, y))[:3]) < sum(cor[:3]) - 14:
                liso.putpixel((x, y), cor)
    return liso


def grade(r):
    """Qual tile vai em cada célula: (cantos, variante), com variante normal, liso ou espelhado."""
    linhas = []
    for j in range(math.ceil(H / T)):
        linhas.append([])
        for i in range(W // T):
            k = tuple((i + a, j + b) not in TERRA for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)))
            v = r.choices(("liso", "normal", "espelhado"), (6, 2, 2))[0] if all(k) else "normal"
            linhas[-1].append((k, v))
    return linhas


def chao_base(linhas, tiles):
    ch, liso = Image.new("RGBA", (W, H)), tile_liso(tiles[(True,) * 4])
    for j, linha in enumerate(linhas):
        for i, (k, v) in enumerate(linha):
            t = liso if v == "liso" else tiles[k].transpose(Image.FLIP_LEFT_RIGHT) if v == "espelhado" else tiles[k]
            ch.paste(t, (i * T, j * T))
    return ch


def chao():
    r = random.Random(5)
    tiles = tileset()
    tile_liso(tiles[(True,) * 4]).save(f"{SAIDA}/tile_grama_lisa.png")
    ch = chao_base(grade(r), tiles)
    n = base.ruido(1, 74)
    n3 = base.ruido(3, 5)
    grama = lambda p: p[1] > p[0]
    for y in range(H):                                   # manchas largas de tom, para quebrar a repetição
        for x in range(W):
            p = ch.getpixel((x, y))
            if grama(p):
                v = n(x, y * 1.5) + (n3(x, y) - .5) * .16
                if v > .72 or v < .30:
                    f = 1.07 if v > .72 else .93
                    ch.putpixel((x, y), tuple(min(255, int(c * f)) for c in p[:3]) + (255,))
    c = base.c
    for i in range(3):                                   # horta
        y = 226 + i * 17
        for x in range(56, 160):
            t = 11 + int(1.6 * n3(x, y * 3))
            base.ret(ch, x, y, 1, t, c("#5d4035")); base.ret(ch, x, y, 1, 3, c("#7b5642")); base.ret(ch, x, y + t - 2, 1, 2, c("#3f2a2a"))
        for x in range(63, 158, 13):
            for a, b in ((0, 0), (-1, -1), (1, -1), (-2, -2), (2, -2), (-3, -2), (3, -2), (0, -1), (0, -2), (-1, -3), (1, -4), (0, -3)):
                base.ponto(ch, x + a, y + 4 + b, base.FOLHA[5 if b < -1 and a < 1 else 4 if a < 1 else 3])
            if i == 1:
                base.ret(ch, x, y + 3, 3, 3, c("#cf6a3c")); base.ponto(ch, x, y + 3, c("#f0a868"))
    for cx, cy, cor in ((196, 262, "#f4ead2"), (452, 224, "#e8b04e"), (506, 336, "#f4ead2"), (150, 326, "#d9798a"), (400, 336, "#e8b04e"), (30, 306, "#e8b04e"), (346, 330, "#d9798a")):
        for _ in range(11):
            x, y = int(cx + r.gauss(0, 15)), int(cy + r.gauss(0, 7))
            if 2 < x < W - 4 and 2 < y < H - 4 and grama(ch.getpixel((x, y))):
                base.ret(ch, x, y + 1, 1, 3, base.GRAMA[0]); base.ret(ch, x - 1, y, 3, 1, c(cor)); base.ponto(ch, x, y - 1, c(cor)); base.ponto(ch, x, y, c("#c9853f"))
    return ch


def objeto(nome):
    im = Image.open(f"{ORI}/objetos/{nome}.png").convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v > 127 else 0))
    if nome == "cerca":                                  # veio rosada; vai para o marrom da casa
        for y in range(im.height):
            for x in range(im.width):
                p = im.getpixel((x, y))
                if p[3] and p[0] > p[1]:
                    im.putpixel((x, y), por_canal(p, (124, 84, 84), (128, 90, 62)))
    if nome == "muro":
        for y in range(im.height):
            for x in range(im.width):
                p = im.getpixel((x, y))
                if p[3]:
                    im.putpixel((x, y), tuple(min(255, int(v * 1.28 + 6)) for v in p[:3]) + (255,))
    return im.crop(im.getbbox())


# nome, centro x e base y (onde o objeto toca o chão)
POSICOES = [("arvore1", 462, 70), ("arvore1", 34, 112), ("arvore2", 128, 122), ("arvore1", 540, 126), ("arvore2", 622, 168), ("casa", 288, 210),
       ("barril", 164, 216), ("toco", 446, 214), ("lampiao", 348, 236), ("cerca", 112, 226), ("muro", 566, 236), ("arvore1", -18, 350), ("arvore1", 640, 398)]


def main():
    os.makedirs(SAIDA, exist_ok=True)
    import estavel
    estavel.folha(personagem("heroi", ("andar", "correr"))).save(f"{SAIDA}/heroi.png")
    bolsa_de_couro(personagem("morgana", ("andar",), ajuste=realcar_roxo)).save(f"{SAIDA}/morgana.png")
    ch = chao()
    ob = {n: objeto(n) for n in ("casa", "arvore1", "arvore2", "muro", "cerca", "barril", "toco", "lampiao")}
    ordem = []
    for n, x, b in sorted(POSICOES, key=lambda p: p[2]):
        im = ob[n]
        w = im.width
        if n.startswith("arvore"):
            base.sombra(ch, [(x + 14, b - 3, w * .42, 15)])
        elif n == "casa":
            base.sombra(ch, [(x + 8, b - 8, w * .55, 14)])
        else:
            base.sombra(ch, [(x + 4, b - 2, w * .5 + 3, 5 if w < 60 else 6)])
        ordem.append({"n": n, "x": round(x - w / 2), "y": b - im.height, "b": b - (12 if n == "casa" else 5)})
    ch.convert("RGB").save(f"{SAIDA}/chao.png")
    for n, im in ob.items():
        im.save(f"{SAIDA}/{n}.png")
    json.dump(ordem, open(f"{SAIDA}/cena.json", "w"))
    cena = ch.copy()
    p = Image.open(f"{SAIDA}/heroi.png").crop((0, 0, Q, Q))
    feito = False
    for o in ordem + [{"b": 999}]:
        if not feito and o["b"] > 276:
            cena.paste(p, (298 - 40, 276 - 65), p); feito = True
        if "n" in o:
            cena.paste(ob[o["n"]], (o["x"], o["y"]), ob[o["n"]])
    cena.convert("RGB").save(f"{SAIDA}/cena_dia.png")
    print({n: i.size for n, i in ob.items()}, [(o["n"], o["x"], o["y"], o["b"]) for o in ordem])


def bolsa_de_couro(im):
    """De lado, andando, a bolsinha do cinto tinha a cor da pele e parecia uma terceira mão."""
    o = im.copy()
    for c in range(8):
        q = im.crop((c * 80, 7 * 80, c * 80 + 80, 8 * 80)); topo = q.getbbox()[1]
        falta = {(x, y) for y in range(topo + 26, topo + 38) for x in range(80) for r, g, b, a in (q.getpixel((x, y)),) if a and r > 140 and r > g * 1.15 and b > 70 and r - b > 30}
        while falta:
            fila, grupo = [falta.pop()], []
            while fila:
                x, y = fila.pop(); grupo.append((x, y))
                for v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if v in falta:
                        falta.discard(v); fila.append(v)
            if min(x for x, _ in grupo) in (36, 37) and sum(q.getpixel(k)[1] for k in grupo) / len(grupo) < 184:
                for x, y in grupo:
                    o.putpixel((x + c * 80, y + 7 * 80), (150, 104, 66, 255) if q.getpixel((x, y))[1] > 160 else (116, 76, 54, 255))
    return o


if __name__ == "__main__":
    main()
