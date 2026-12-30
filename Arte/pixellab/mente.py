"""O que amanhece errado em casa quando algo pesa no protagonista: a foto virada para a parede, o terceiro prato e alguém coberto na cama.
Tudo sai da própria arte da casa. Uso: python3 mente.py [prévia.png]"""
import os, sys
from PIL import Image

CASA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Jogo/Assets/_Project/Art/Environments/FamilyHouseInterior")
abre = lambda n: Image.open(f"{CASA}/{n}.png").convert("RGBA")
LINHA = (20, 13, 27, 255)


def tom(p, k):
    return tuple(max(0, min(255, int(v * k))) for v in p[:3]) + (255,)


def foto_virada():
    """As costas da moldura: tábua escura, uma ripa torta e o barbante no prego. 21x25, sobre a foto."""
    fundo = abre("interior_fundo"); im = Image.new("RGBA", (21, 25))
    for y in range(25):
        for x in range(21):
            # a madeira vem da parede ao lado, mais escura: ninguém envernizou as costas
            im.putpixel((x, y), LINHA if x in (0, 20) or y in (0, 24) else tom(fundo.getpixel((78 + x, 176 + y)), .8 if x < 11 else .7))
    for x in range(1, 20):
        y = 15 + (x > 7) + (x > 15)
        im.putpixel((x, y), tom((150, 98, 66), 1)); im.putpixel((x, y + 1), tom((112, 68, 50), 1)); im.putpixel((x, y + 2), LINHA)
    for x, y in ((4, 6), (5, 5), (6, 5), (7, 4), (8, 3), (9, 3), (10, 2), (11, 3), (12, 3), (13, 4), (14, 5), (15, 5), (16, 6)):
        im.putpixel((x, y), (201, 184, 148, 255))
    for x, y in ((3, 7), (17, 7), (3, 16), (17, 18)):
        im.putpixel((x, y), (138, 134, 140, 255))
    return im


def terceiro_prato():
    """O prato da esquerda da mesa, igual aos outros dois, na beirada da frente. Do tamanho da mesa, só com o que muda."""
    mesa = abre("mesa"); im = Image.new("RGBA", mesa.size); im.paste(mesa.crop((11, 11, 24, 22)), (26, 20))
    return im


def cama_coberta():
    """A colcha puxada por cima da cabeça de alguém. Do tamanho da cama, só com o que muda."""
    cama = abre("cama_heroi"); im = Image.new("RGBA", cama.size)
    cabeca = lambda x, y: ((x - 26) / 10.5) ** 2 + ((y - 28) / 9.5) ** 2 < 1
    corpo = lambda x, y: ((x - 25) / 18.5) ** 2 + ((y - 50) / 17) ** 2 < 1 and y < 74
    dentro = lambda x, y: cabeca(x, y) or corpo(x, y)
    for y in range(12, 76):
        for x in range(4, 46):
            if not dentro(x, y): continue
            p = cama.getpixel((x, 42 + (y - 18) % 30 if y < 44 else y))
            borda = any(not dentro(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, -1)))
            # luz da esquerda, dobra funda no pescoço e entre as pernas
            k = 1.28 if x < 20 and y < 58 else 1.05 if x < 29 else .8
            if 36 <= y <= 38 and abs(x - 26) < 11 or y > 56 and abs(x - 25 - (y - 56) // 8) < 1: k *= .6
            im.putpixel((x, y), LINHA if borda and y < 46 else tom(p, .62 if borda else k))
    return im


if __name__ == "__main__":
    pecas = {"foto_virada": foto_virada(), "terceiro_prato": terceiro_prato(), "cama_coberta": cama_coberta()}
    for nome, im in pecas.items(): im.save(f"{CASA}/{nome}.png")
    if len(sys.argv) > 1:
        sala = abre("interior_fundo"); mesa, cama, cadeira = abre("mesa"), abre("cama_heroi"), abre("cadeira")
        poe = lambda im, cx, base: sala.alpha_composite(im, (int(cx - im.width / 2), int(base - im.height)))
        poe(cama, 42, 160); poe(abre("cama_lina"), 118, 160); poe(mesa, 312, 206); poe(cadeira, 80, 150)
        sala.alpha_composite(pecas["cama_coberta"], (42 - cama.width // 2, 160 - cama.height)); sala.alpha_composite(pecas["foto_virada"], (219, 31))
        sala.alpha_composite(pecas["terceiro_prato"], (312 - mesa.width // 2, 206 - mesa.height))
        sala.resize((sala.width * 3, sala.height * 3), 0).save(sys.argv[1])
