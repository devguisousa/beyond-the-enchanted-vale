"""Animações de plantar e regar do herói, feitas por código sobre os sprites aprovados.

Cada ação tem 8 quadros em 5 direções, na mesma grade de 80 px do restante. Quando
houver saldo no PixelLab, dá para trocar por animações desenhadas sem mudar o jogo.
"""
import math
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import horta  # noqa: E402

b, c = m.base, m.base.c
MANGA = [c(x) for x in ("#5b98a0", "#3f7884", "#2b5768", "#1c3b4c")]
PELE = [c(x) for x in ("#fbd3b4", "#e0a585", "#a9705c")]
LINHA = c("#0d0f1c")
AGUA = [c("#a5cdc9"), c("#5b8b9b"), c("#dff2ee")]
PERNAS = 38                                    # linha em que o casaco termina e as pernas começam


def rot_heroi(nome):
    return Image.open(f"{m.ORI}/heroi/rotations/{nome}.png").convert("RGBA")


rot = rot_heroi                                # folha() troca pela versão pedida


def agachar(im, k, inclina=0):
    """Desce o corpo k pixels sobre as pernas; inclina desloca a parte de cima para o lado."""
    o = Image.new("RGBA", im.size, (0, 0, 0, 0))
    o.paste(im.crop((0, PERNAS + k, 52, 52)), (0, PERNAS + k))
    corpo = im.crop((0, 0, 52, PERNAS + 3))
    for y in range(corpo.height):
        d = round(inclina * (1 - y / corpo.height))
        o.alpha_composite(corpo.crop((0, y, 52, y + 1)), (max(0, d), y + k)) if d >= 0 else o.alpha_composite(corpo.crop((-d, y, 52, y + 1)), (0, y + k))
    return o


def braco(im, ombro, mao):
    """Braço estendido, com manga, punho e mão."""
    n = 24
    pts = [(ombro[0] + (mao[0] - ombro[0]) * i / n, ombro[1] + (mao[1] - ombro[1]) * i / n, i / n) for i in range(n + 1)]
    for raio, pintar in ((2.9, lambda t, u: LINHA), (2.0, None)):
        for x, y, t in pts:
            for j in range(-3, 4):
                for i in range(-3, 4):
                    if i * i + j * j <= raio * raio:
                        k = LINHA if pintar else (PELE[0 if i + j < 0 else 1] if t > .86 else MANGA[0 if t > .74 and i + j < 1 else 1 if i + j < 0 else 2])
                        b.ponto(im, x + i, y + j, k)


def regador(vira, angulo):
    im = horta.desenho(horta.ICONES["regador"])
    q = Image.new("RGBA", (24, 24), (0, 0, 0, 0)); q.alpha_composite(im, (4, 5))
    if vira:
        q = q.transpose(Image.FLIP_LEFT_RIGHT)
    return q.rotate(-angulo if vira else angulo, Image.NEAREST) if angulo else q


def gotas(im, x, y, fase, chao):
    """Três fios de água, do bico até o chão."""
    for i, dx in enumerate((-2, 0, 2)):
        for s in range(0, 22, 5):
            yy = y + (s + fase * 3 + i * 2) % 22
            if yy < chao:
                b.ponto(im, x + dx + (yy - y) * .10 * (dx or .5), yy, AGUA[(i + s) % 3])
                b.ponto(im, x + dx + (yy - y) * .10 * (dx or .5), yy + 1, AGUA[1])
    if fase % 2:
        for dx in (-4, 4, 1):
            b.ponto(im, x + dx, chao - (dx == 1), AGUA[2])


# por direção: ombro, mão, canto do regador, bico, chão, regador atrás do corpo?
REGAR = {
    "south": ((35, 24), (39, 32), (23, 27), (24, 38), 57, False, False),
    "south-east": ((29, 24), (36, 31), (30, 24), (53, 35), 56, True, False),
    "east": ((26, 24), (36, 30), (31, 22), (54, 33), 54, True, False),
    "north-east": ((33, 23), (39, 26), (32, 17), (54, 27), 44, True, True),
    "north": ((35, 22), (38, 24), (29, 12), (50, 22), 36, True, True),
}
ANGULOS = (0, 14, 26, 30, 30, 30, 18, 4)


def regar(nome, i):
    ombro, mao, canto, bico, chao, vira, atras = REGAR[nome]
    ang = ANGULOS[i]
    corpo = agachar(rot(nome), 1 if 1 <= i <= 6 else 0, (1 if nome in ("east", "south-east") else 0) if 1 <= i <= 6 else 0)
    q = Image.new("RGBA", (m.Q, m.Q), (0, 0, 0, 0))
    can = Image.new("RGBA", (m.Q, m.Q), (0, 0, 0, 0))
    sobe = -2 if 1 <= i <= 6 else 0
    can.alpha_composite(regador(vira, ang), (canto[0] + 14, canto[1] + 14 + sobe))
    frente = Image.new("RGBA", (m.Q, m.Q), (0, 0, 0, 0))
    braco(frente, (ombro[0] + 14, ombro[1] + 14), (mao[0] + 14, mao[1] + 14 + sobe))
    if atras:
        q.alpha_composite(can); q.alpha_composite(frente); q.alpha_composite(corpo, (14, 14))
    else:
        q.alpha_composite(corpo, (14, 14)); q.alpha_composite(can); q.alpha_composite(frente)
    if 2 <= i <= 6:
        gotas(q, bico[0] + 14, bico[1] + 14, i, chao + 14)
    return q


PLANTAR = {
    "south": ((33, 25), (29, 44), (28, 58)),
    "south-east": ((29, 25), (40, 42), (44, 56)),
    "east": ((26, 25), (42, 42), (46, 53)),
    "north-east": ((34, 24), (43, 33), (46, 40)),
    "north": ((36, 24), (39, 28), (28, 34)),
}
DESCIDA = (1, 3, 5, 6, 6, 6, 4, 1)


def plantar(nome, i):
    ombro, mao, chao = PLANTAR[nome]
    k = DESCIDA[i]
    f = min(1, k / 6)
    lado = {"east": 3, "south-east": 2, "north-east": 2}.get(nome, 0)
    corpo = agachar(rot(nome), k, lado * f)
    q = Image.new("RGBA", (m.Q, m.Q), (0, 0, 0, 0))
    frente = Image.new("RGBA", (m.Q, m.Q), (0, 0, 0, 0))
    ox, oy = ombro[0] + 14 + lado * f, ombro[1] + 14 + k
    px, py = ombro[0] + 2 + (mao[0] - ombro[0] - 2) * f, ombro[1] + 11 + (mao[1] - ombro[1] - 11) * f
    if k >= 3:
        braco(frente, (ox, oy), (px + 14, py + 14 + (2 if i == 4 else 0)))
    if nome in ("north", "north-east"):
        q.alpha_composite(frente); q.alpha_composite(corpo, (14, 14))
    else:
        q.alpha_composite(corpo, (14, 14)); q.alpha_composite(frente)
    if 3 <= i <= 5:                              # sementes caindo e poeira
        for n, dx in enumerate((-2, 0, 2)):
            yy = py + 14 + 4 + (i - 3) * 4 + n
            if yy < chao[1] + 14:
                b.ponto(q, px + 14 + dx, yy, c("#f0d9a0"))
    if 4 <= i <= 6:
        for dx in (-5, -3, 3, 5):
            b.ponto(q, chao[0] + 14 + dx * (i - 3) * .8, chao[1] + 14 - (i - 3), c("#b98c66"))
    return q


def folha(fonte=rot_heroi, manga=None, corrida="heroi"):
    """30 linhas: regar, plantar, três golpes e guarda com conjuro, cada um em 5 direções. fonte devolve o sprite parado de cada direção."""
    import combate
    combate.corrida = Image.open(f"{m.SAIDA}/{corrida}.png").convert("RGBA")
    global rot
    rot, original = fonte, list(MANGA)
    MANGA[:] = manga or original
    f = Image.new("RGBA", (m.Q * 8, m.Q * 30), (0, 0, 0, 0))
    for a, acao in enumerate((regar, plantar, combate.cortar, combate.voltar, combate.estocar, combate.guarda_ou_conjuro)):
        for d, nome in enumerate(m.DIRECOES):
            for i in range(8):
                q = acao(nome, i)
                q.putalpha(q.getchannel("A").point(lambda v: 255 if v > 127 else 0))
                f.paste(q, (i * m.Q, (a * 5 + d) * m.Q))
    rot, MANGA[:] = rot_heroi, original
    return f


if __name__ == "__main__":
    folha().save(f"{m.SAIDA}/heroi_acoes.png")
