"""Interior da casa da família: sala única com duas camas, fogão, mesa e lembranças."""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

b, c = m.base, m.base.c
MAD = [c(x) for x in ("#241519", "#3d2526", "#5a382f", "#77503c", "#946a4b", "#b58b62", "#d2ad80")]
CHAO = [c(x) for x in ("#2e1d20", "#4a302b", "#674538", "#7d5843", "#926b50")]
PED = b.PEDRA
LINHA = c("#120d18")
LARG, ALT, PAREDE, LADO = 416, 288, 86, 12       # sala, altura da parede do fundo, espessura lateral


def tela(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def tabuas(im, x, y, w, h, rampa, alto, sem, vertical=False):
    """Tábuas com veio, nós e emendas."""
    r = random.Random(sem)
    n = (w if vertical else h) // alto + 1
    for k in range(n):
        tom = r.choice((2, 2, 3, 3, 3))
        for j in range(alto):
            for i in range(h if vertical else w):
                xx, yy = (x + k * alto + j, y + i) if vertical else (x + i, y + k * alto + j)
                if not (x <= xx < x + w and y <= yy < y + h):
                    continue
                t = tom + 1 if j == 0 else 1 if j == alto - 1 else tom
                im.putpixel((xx, yy), rampa[min(len(rampa) - 1, t)])
        for _ in range((h if vertical else w) // 26):                # veios
            i, j, comp = r.randrange(h if vertical else w), r.randrange(2, alto - 2), r.randrange(6, 20)
            for q in range(comp):
                xx, yy = (x + k * alto + j, y + i + q) if vertical else (x + i + q, y + k * alto + j)
                if x <= xx < x + w and y <= yy < y + h:
                    im.putpixel((xx, yy), rampa[max(1, tom - 1)])
        for _ in range(1 + (h if vertical else w) // 150):           # emendas
            i = r.randrange(8, (h if vertical else w) - 8)
            for j in range(alto):
                xx, yy = (x + k * alto + j, y + i) if vertical else (x + i, y + k * alto + j)
                if x <= xx < x + w and y <= yy < y + h:
                    im.putpixel((xx, yy), rampa[0 if j else 1])


def caixa(im, x, y, w, h, cor, claro, escuro):
    b.ret(im, x, y, w, h, cor); b.ret(im, x, y, w, 1, claro); b.ret(im, x, y, 1, h, claro); b.ret(im, x, y + h - 1, w, 1, escuro); b.ret(im, x + w - 1, y, 1, h, escuro)


def fundo():
    im = tela(LARG, ALT)
    b.ret(im, 0, 0, LARG, ALT, LINHA)
    tabuas(im, LADO, 6, LARG - 2 * LADO, PAREDE - 6, MAD[1:], 11, 4)
    tabuas(im, LADO, PAREDE, LARG - 2 * LADO, ALT - PAREDE - 12, CHAO, 14, 9)
    for y, t in ((PAREDE - 7, 4), (PAREDE - 6, 3), (PAREDE - 5, 2), (PAREDE - 4, 2), (PAREDE - 3, 1), (PAREDE - 2, 0), (PAREDE - 1, 0)):
        b.ret(im, LADO, y, LARG - 2 * LADO, 1, MAD[t])               # rodapé
    for y in range(12):                                             # sombra da parede no chão
        for x in range(LADO, LARG - LADO):
            if (x + y) % 2 == 0 or y < 7:
                p = im.getpixel((x, PAREDE + y)); f = .62 + y * .03
                im.putpixel((x, PAREDE + y), tuple(int(v * f) for v in p[:3]) + (255,))
    for x in (LADO, 146, 270, LARG - LADO - 8):                       # vigas
        for i in range(8):
            b.ret(im, x + i, 6, 1, PAREDE - 8, MAD[4 if i == 0 else 3 if i < 4 else 2 if i < 7 else 0])
    for j in range(8):
        b.ret(im, LADO, 4 + j, LARG - 2 * LADO, 1, MAD[4 if j == 0 else 3 if j < 5 else 1 if j < 7 else 0])
    for x0, s in ((0, 1), (LARG - LADO, -1)):                         # paredes laterais, vistas de cima
        b.ret(im, x0, 0, LADO, ALT, MAD[1]); b.ret(im, x0 + (LADO - 2 if s > 0 else 0), 0, 2, ALT, MAD[3 if s > 0 else 0])
    b.ret(im, 0, ALT - 12, LARG, 12, MAD[1]); b.ret(im, 0, ALT - 12, LARG, 2, MAD[3])
    px = LARG // 2                                                  # porta de saída, embaixo
    b.ret(im, px - 22, ALT - 14, 44, 14, CHAO[1]); caixa(im, px - 20, ALT - 26, 40, 20, c("#5b4a3a"), c("#8a7355"), c("#33272a"))
    for i in range(0, 36, 4):
        b.ret(im, px - 18 + i, ALT - 24, 2, 16, c("#6d5a45"))
    for x in (px - 24, px + 20):
        b.ret(im, x, ALT - 16, 4, 16, MAD[4]); b.ret(im, x + 3, ALT - 16, 1, 16, MAD[1])
    # janela inteira (à esquerda, do lado de fora com flores) e janela pregada
    for x, pregada in ((64, False), (302, True)):
        b.ret(im, x - 3, 21, 40, 40, MAD[0]); caixa(im, x - 2, 22, 38, 38, MAD[4], MAD[5], MAD[1])
        b.ret(im, x + 1, 25, 32, 32, c("#5f97a0") if not pregada else c("#191522"))
        if not pregada:
            for i in range(32):
                for j in range(32):
                    if 18 < i + j < 27 or 32 < i + j < 36:
                        b.ponto(im, x + 1 + i, 25 + j, c("#a5cdc9"))
            b.ret(im, x + 16, 25, 2, 32, MAD[4]); b.ret(im, x + 1, 40, 32, 2, MAD[4])
        else:
            for d in range(34):
                for e in range(5):
                    b.ponto(im, x + d, 26 + d * .82 + e, MAD[5 - min(4, e)]); b.ponto(im, x + 33 - d, 27 + d * .82 + e, MAD[4 - min(3, e)])
        b.ret(im, x - 5, 60, 44, 4, MAD[4]); b.ret(im, x - 5, 60, 44, 1, MAD[6]); b.ret(im, x - 5, 64, 44, 1, MAD[0])
    # foto do pai
    caixa(im, 214, 27, 26, 30, MAD[4], MAD[6], MAD[1]); b.ret(im, 217, 30, 20, 24, c("#cdb893")); b.ret(im, 217, 44, 20, 10, c("#94805f"))
    b.ret(im, 219, 35, 9, 9, c("#6e5a45")); b.ret(im, 218, 33, 11, 3, c("#54443a"))
    b.ret(im, 230, 36, 4, 4, c("#8a6f58")); b.ret(im, 229, 40, 6, 9, c("#4c3f3a")); b.ret(im, 230, 34, 4, 2, c("#4c3a32"))
    # desenhos da Lina na parede
    for x, y, cor in ((156, 30, "#e6dcc4"), (174, 38, "#ddd0b4"), (192, 28, "#e6dcc4")):
        b.ret(im, x, y, 14, 17, c(cor)); b.ret(im, x, y + 16, 14, 1, c("#a89a7e")); b.ret(im, x + 6, y - 1, 2, 2, c("#a94a2c"))
    for x, y, k in ((159, 40, "#6aa56b"), (160, 38, "#6aa56b"), (161, 37, "#6aa56b"), (162, 38, "#6aa56b"), (163, 40, "#6aa56b"), (161, 41, "#8a5f45"), (161, 42, "#8a5f45"),
                    (177, 48, "#a94a2c"), (178, 47, "#a94a2c"), (179, 46, "#a94a2c"), (180, 45, "#a94a2c"), (181, 46, "#a94a2c"), (182, 47, "#a94a2c"), (183, 48, "#a94a2c"), (179, 49, "#54443a"), (181, 49, "#54443a"),
                    (196, 34, "#3f7884"), (196, 35, "#3f7884"), (196, 36, "#3f7884"), (196, 33, "#c25a34"), (200, 36, "#e3b653"), (200, 35, "#c25a34"), (200, 37, "#e3b653")):
        b.ret(im, x, y, 1, 1 if k != "#3f7884" else 2, c(k)); b.ponto(im, x + 1, y, c(k))
    return im


def cama(manta, sem):
    """Cama de solteiro com a cabeceira no fundo, 44x74."""
    r, im = random.Random(sem), tela(46, 76)
    caixa(im, 2, 2, 42, 16, MAD[3], MAD[5], MAD[1]); b.ret(im, 2, 9, 42, 1, MAD[2])
    b.ret(im, 4, 16, 38, 54, MAD[2])
    caixa(im, 5, 15, 36, 48, c("#d9c8aa"), c("#f4ead2"), c("#a8927d"))
    caixa(im, 9, 17, 28, 13, c("#efe4ca"), c("#fdf5de"), c("#bca78b")); b.ret(im, 12, 23, 22, 1, c("#d3c2a4"))
    for y in range(32, 66):
        for x in range(4, 42):
            onda = math.sin(x / 5 + y / 9 + sem) + math.sin(y / 4 + x / 11)
            t = 0 if y < 34 else 1 if onda > .9 else 3 if onda < -1.1 or x > 38 or y > 62 else 2
            im.putpixel((x, y), c(manta[t]))
    for x in range(4, 42, 8):                                       # retalhos
        for y in range(36, 64, 9):
            if r.random() < .4:
                b.ret(im, x + 1, y, 5, 5, c(manta[1])); b.ret(im, x + 1, y + 4, 5, 1, c(manta[3]))
    caixa(im, 2, 64, 42, 10, MAD[3], MAD[5], MAD[0])
    return b.contornar(im, LINHA)


def fogao():
    """Fogão a lenha de pedra, com chaminé que sobe pela parede. 66x96."""
    im, r = tela(68, 98), random.Random(2)
    def pedras(x, y, w, h):
        b.ret(im, x, y, w, h, PED[1])
        for fila in range(h // 8 + 1):
            xx = x - (fila % 2) * 6
            while xx < x + w:
                l = r.randrange(9, 16); a0, a1 = max(x, xx), min(x + w, xx + l - 1); y0, y1 = y + fila * 8, min(y + h, y + fila * 8 + 7)
                if a1 > a0 and y1 > y0:
                    k = r.choice((2, 3, 3)); b.ret(im, a0, y0, a1 - a0, y1 - y0, PED[k]); b.ret(im, a0, y0, a1 - a0, 1, PED[k + 1]); b.ret(im, a0, y1 - 1, a1 - a0, 1, PED[k - 1])
                xx += l
    pedras(18, 2, 32, 46); pedras(3, 46, 62, 48)
    caixa(im, 1, 42, 66, 7, PED[4], PED[5], PED[1])
    for y in range(58, 92):                                         # boca em arco
        w = 17 if y > 66 else int(17 * math.sqrt(max(0, 1 - ((66 - y) / 9) ** 2)))
        b.ret(im, 34 - w, y, 2 * w, 1, c("#17101a"))
    for x, y, w in ((22, 86, 24), (25, 82, 18)):
        b.ret(im, x, y, w, 4, MAD[2]); b.ret(im, x, y, w, 1, MAD[3])
    b.ret(im, 24, 32, 20, 10, c("#3a3640")); b.ret(im, 24, 32, 20, 2, c("#5b5663")); b.ret(im, 21, 35, 3, 2, c("#3a3640")); b.ret(im, 44, 35, 3, 2, c("#3a3640"))
    return b.contornar(im, LINHA)


def fogo():
    im = tela(68, 98)
    for x, h in ((24, 8), (27, 13), (30, 17), (33, 20), (36, 16), (39, 12), (42, 7)):
        for j in range(h):
            f = j / h
            b.ret(im, x + (j % 3 == 1), 85 - j, 3 if f < .7 else 2, 1, c("#fbe3a2") if f < .35 and 26 < x < 41 else c("#f6a540") if f < .7 else c("#d9572c"))
    return im


def mesa():
    im = tela(68, 50)
    for x in (6, 56):
        b.ret(im, x, 28, 6, 18, MAD[2]); b.ret(im, x, 28, 1, 18, MAD[4])
    tabuas(im, 2, 4, 64, 26, MAD[1:], 9, 21); b.ret(im, 2, 30, 64, 5, MAD[2]); b.ret(im, 2, 30, 64, 1, MAD[1]); b.ret(im, 2, 4, 64, 1, MAD[6])
    for x, y in ((14, 14), (48, 12)):                                # pratos
        b.ret(im, x, y, 10, 6, c("#cfc6b0")); b.ret(im, x + 1, y - 1, 8, 8, c("#e9e0c8")); b.ret(im, x + 3, y + 1, 4, 4, c("#cfc6b0"))
    b.ret(im, 31, 8, 7, 11, c("#3f7884")); b.ret(im, 31, 8, 2, 11, c("#7db4b8")); b.ret(im, 32, 4, 2, 4, b.FOLHA[3]); b.ret(im, 34, 2, 2, 6, b.FOLHA[4]); b.ret(im, 33, 1, 4, 3, c("#e8b04e"))
    return b.contornar(im, LINHA)


def cadeira():
    im = tela(24, 34)
    caixa(im, 3, 2, 18, 13, MAD[3], MAD[5], MAD[1]); b.ret(im, 6, 5, 12, 2, MAD[1]); b.ret(im, 6, 10, 12, 2, MAD[1])
    caixa(im, 2, 15, 20, 9, MAD[4], MAD[6], MAD[2])
    for x in (3, 18):
        b.ret(im, x, 24, 3, 8, MAD[2])
    return b.contornar(im, LINHA)


def estante():
    im, r = tela(54, 74), random.Random(8)
    caixa(im, 2, 2, 50, 70, MAD[3], MAD[5], MAD[1])
    for y in (6, 27, 48):
        b.ret(im, 6, y, 42, 18, MAD[0]); b.ret(im, 5, y + 18, 44, 3, MAD[4])
        x = 8
        while x < 44:
            if r.random() < .3:
                b.ret(im, x, y + 9, 6, 9, c(r.choice(("#8f9f8a", "#b59a6d", "#7d8f9b")))); b.ret(im, x + 1, y + 7, 4, 2, c("#c9bda0")); x += 8; continue
            h, w = r.randrange(10, 16), r.randrange(3, 5)
            k = r.choice((("#8c4a3a", "#b0654d"), ("#4c6b5a", "#6c8f78"), ("#5b5470", "#7a7392"), ("#a07c42", "#c7a35f"), ("#3f5f73", "#5d8298")))
            b.ret(im, x, y + 18 - h, w, h, c(k[0])); b.ret(im, x, y + 18 - h, 1, h, c(k[1])); b.ret(im, x, y + 21 - h, w, 1, c(k[1])); x += w + (r.random() < .2) * 2
    return b.contornar(im, LINHA)


def bau():
    im = tela(38, 30)
    tabuas(im, 2, 12, 34, 16, MAD[1:], 8, 3); tabuas(im, 2, 2, 34, 11, MAD[2:], 6, 5)
    for x in (6, 29):
        b.ret(im, x, 2, 3, 26, PED[1]); b.ret(im, x, 2, 1, 26, PED[3])
    b.ret(im, 2, 12, 34, 1, MAD[0]); b.ret(im, 17, 10, 5, 6, c("#a5773a")); b.ret(im, 17, 10, 5, 1, c("#e8c069")); b.ret(im, 19, 13, 1, 2, MAD[0])
    return b.contornar(im, LINHA)


def tapete():
    im = tela(124, 66)
    cores = [c(x) for x in ("#7d3a35", "#a4553f", "#d9b27a", "#3f5f6b")]
    for y in range(62):
        for x in range(120):
            d = min(x, 119 - x, y, 61 - y)
            losango = (abs((x % 24) - 12) + abs((y % 20) - 10)) if d > 9 else 99
            k = 0 if d < 3 else 2 if d < 5 else 3 if d < 8 else 2 if d == 8 else 2 if losango in (8, 9) else 3 if losango < 4 else 1 if (x + y) % 2 else 0
            im.putpixel((x + 2, y + 2), tuple(int(v * (.92 if (x * 3 + y * 5) % 7 == 0 else 1)) for v in cores[k][:3]) + (255,))
    for y in range(0, 62, 3):
        b.ret(im, 0, y + 2, 2, 1, cores[2]); b.ret(im, 122, y + 2, 2, 1, cores[2])
    return im


PECAS = {"interior_fundo": fundo, "cama_heroi": lambda: cama(("#8cc0bd", "#4f8288", "#34606d", "#244556"), 1), "cama_lina": lambda: cama(("#f8e096", "#e3b653", "#bd8a3a", "#875c2f"), 4),
         "fogao": fogao, "fogao_fogo": fogo, "mesa": mesa, "cadeira": cadeira, "estante": estante, "bau": bau, "tapete": tapete}
# nome, centro x e base y, em pixels da sala
POSICOES = [("tapete", 208, 210), ("cama_heroi", 42, 160), ("cama_lina", 118, 160), ("bau", 168, 116), ("fogao", 370, 118), ("estante", 270, 108), ("mesa", 312, 206), ("cadeira", 262, 200)]


def exportar(pasta):
    os.makedirs(pasta, exist_ok=True)
    for n, f in PECAS.items():
        f().save(f"{pasta}/{n}.png")


def previa(arq):
    im = Image.new("RGBA", (LARG, ALT)); im.alpha_composite(fundo())
    for n, x, y in POSICOES:
        q = PECAS[n](); im.alpha_composite(q, (round(x - q.width / 2), y - q.height))
        if n == "fogao":
            im.alpha_composite(fogo(), (round(x - q.width / 2), y - q.height))
    for f, x, y, l in (("heroina", 196, 236, 0), ("lina", 170, 200, 1)):
        q = Image.open(f"{m.SAIDA}/{f}.png").crop((0, l * 80, 80, l * 80 + 80)); im.alpha_composite(q, (x - 40, y - 65))
    im.convert("RGB").resize((LARG * 3, ALT * 3), 0).save(arq)


if __name__ == "__main__":
    exportar(f"{m.SAIDA}/interior")
    if len(sys.argv) > 1:
        previa(sys.argv[1])
