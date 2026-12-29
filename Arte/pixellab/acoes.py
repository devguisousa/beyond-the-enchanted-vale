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


ALCANCE = 14.5                                 # do ombro à palma, com o braço esticado. O parado mede isso
OMBROS = {"south": ((18, 23), (33, 23)), "south-east": ((23, 23), (32, 24)), "east": ((25, 23), (28, 24)), "north-east": ((32, 23), (18, 23)), "north": ((33, 23), (18, 23))}
# até onde vai o tronco quando o braço sai: linha -> última coluna, do lado do braço
BORDA = {
    ("south", 0): (-1, {19: 19, 20: 18, 21: 17, 31: 17, 33: 17, 34: 16}), ("south", 1): (1, {19: 32, 20: 33, 21: 34, 31: 34, 33: 34, 35: 35}),
    ("south-east", 0): (-1, {19: 19, 20: 18, 21: 17, 33: 17, 35: 17, 36: 16}), ("south-east", 1): (1, {27: 35, 28: 34, 33: 34, 35: 34}),
    ("east", 0): (0, {}), ("east", 1): (0, {}),
    ("north-east", 0): (1, {20: 32, 21: 33, 30: 33, 33: 33, 36: 33, 37: 34}), ("north-east", 1): (-1, {21: 17, 22: 16, 28: 17, 33: 17, 35: 16}),
    ("north", 0): (1, {20: 33, 21: 34, 31: 33, 34: 34, 36: 35}), ("north", 1): (-1, {20: 17, 21: 16, 31: 17, 34: 16, 36: 15}),
}


def sem_bracos(im, nome, quais):
    """O corpo parado sem os braços pedidos: 0 é o que segura a ferramenta, 1 o outro. No lugar fica o casaco. Sprite de 52 px."""
    import figurino as f
    import heroina
    guia = Image.new("RGBA", (m.Q, m.Q), (0, 0, 0, 0)); guia.alpha_composite(rot_heroi(nome), (14, 14)); seg = {(x - 14, y - 14): k for (x, y), k in f.partes(guia, m.DIRECOES.index(nome))[0].items()}
    im = im.copy(); px = im.load(); fios = {tuple(v & ~1 for v in k) for k in heroina.FIO}; fio = lambda p: p[3] and tuple(v & ~1 for v in p[:3]) in fios
    pano = sorted({px[q][:3] for q, k in seg.items() if k in ("manga", "tronco", "barra") and px[q][3] and not fio(px[q])}, key=lambda p: -sum(p)); conta = {}
    for q, k in seg.items():
        if k in ("manga", "tronco", "barra") and px[q][3] and not fio(px[q]):
            conta[px[q][:3]] = conta.get(px[q][:3], 0) + 1
    comuns = sorted(sorted(conta, key=conta.get)[-4:], key=lambda p: -sum(p)); tons = [comuns[0], comuns[1], comuns[2], pano[int(len(pano) * .8)]]
    for qual in quais:
        lado, tabela = BORDA[nome, qual]; linhas = sorted(tabela)
        limite = lambda y: tabela[max((k for k in linhas if k <= y), default=linhas[0])]
        # só este braço: as peças dele, a mão, e as linhas que o separavam do corpo
        meio = {"south": 26, "north": 25, "north-east": 24, "south-east": 30}.get(nome, 0); deste = lambda x: lado == 0 or (x - meio) * lado > 0
        braco_ = {q for q, k in seg.items() if k in ("manga", "mao") and deste(q[0]) and 18 < q[1] < 38} if (nome, qual) != ("east", 1) else set()
        if (nome, qual) == ("south-east", 1):
            braco_ = {q for q, k in seg.items() if q[0] >= 33 and 26 < q[1] < 36}
        firme = ("couro", "ponta", "gola", "calca", "camisa", "bota")
        linha = {q for q, k in seg.items() if k == "linha" and 18 < q[1] < 38 and deste(q[0]) and any((q[0] + i, q[1] + j) in braco_ for i in (-1, 0, 1) for j in (-1, 0, 1))}
        dentro = {q for q in linha if not any(seg.get((q[0] + i, q[1] + j)) in firme for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        for x, y in braco_ | linha:
            if fio(px[x, y]):
                continue
            fora = lado and linhas and y >= linhas[0] and (x - limite(y)) * lado > 0
            if fora:
                px[x, y] = (0, 0, 0, 0)
            elif lado and linhas and y >= linhas[0] and x == limite(y):
                px[x, y] = LINHA
            elif (x, y) in dentro or seg[x, y] == "mao" or nome in ("east", "south-east") and seg[x, y] == "manga" and y > 21:
                # o lado do casaco, com uma dobra que desce do ombro
                e = x - (limite(y) if lado and linhas and y >= linhas[0] else 20); e = abs(e)
                px[x, y] = (tons[1 if e < 4 or y < 24 else 2] if e != 5 + (y - 22) // 7 else tons[3]) + (255,) if nome in ("east", "south-east") else tons[2 if y < 30 else 1] + (255,)
        if lado:
            for (x, y), k in seg.items():                               # sobras da mão, de cor que o separador não reconheceu
                if linhas[0] <= y < 37 and (x - limite(y)) * lado > 0 and k not in ("tronco", "barra", "cabelo", "gola", "ponta", "linha") and not fio(px[x, y]):
                    px[x, y] = (0, 0, 0, 0)
            for y in range(linhas[0], 38):                              # a silhueta fecha sem degrau solto
                x = limite(y); dentro_ = px[x - lado, y]
                if dentro_[3] and not px[x, y][3]:
                    px[x, y] = LINHA
                if dentro_[3] and sum(dentro_[:3]) >= 112 and not px[x + lado, y][3] and sum(px[x, y][:3]) >= 112 and not fio(px[x, y]):
                    px[x, y] = LINHA
            for (x, y), k in seg.items():                               # linha solta do lado de fora
                if k == "linha" and 18 < y < 37 and (x - limite(y)) * lado > 0 and sum(px[x + i, y + j][3] > 0 and sum(px[x + i, y + j][:3]) >= 112 for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) == 0:
                    px[x, y] = (0, 0, 0, 0)
    return im


_sem = {}


def corpo_sem(nome, quais):
    chave = (id(rot), nome, quais)
    if chave not in _sem:
        _sem[chave] = sem_bracos(rot(nome), nome, quais)
    return _sem[chave]


def braco(im, ombro, mao, dobra=0, manga=None, pele=None, curta=False, alcance=None):
    """Braço de verdade: coxim do ombro, cotovelo que dobra, punho e mão fechada, sempre do mesmo comprimento.

    Se a mão pedida fica longe demais, o ombro acompanha um pouco e a mão para onde o braço alcança. dobra: ponto perto
    do qual fica o cotovelo, ou 0 para baixo. Devolve onde a mão ficou.
    """
    manga, pele, alcance = manga or MANGA, pele or PELE, alcance or ALCANCE; ox, oy = ombro; mx, my = mao; d = math.dist(ombro, mao)
    if d > alcance:
        u = min(2.5, d - alcance) / d; ox, oy = ox + (mx - ox) * u, oy + (my - oy) * u; d = math.dist((ox, oy), mao)
    if d > alcance:
        mx, my = ox + (mx - ox) * alcance / d, oy + (my - oy) * alcance / d; d = alcance
    d = max(d, .01); meio = alcance / 2; h = math.sqrt(max(0, meio * meio - d * d / 4)); nx, ny = -(my - oy) / d, (mx - ox) / d; alvo = dobra or ((ox + mx) / 2, max(oy, my) + 20)
    lados = [((ox + mx) / 2 + nx * h * s, (oy + my) / 2 + ny * h * s) for s in (-1, 1)]; ex, ey = min(lados, key=lambda p: math.dist(p, alvo)); pts = []
    for (ax, ay), (bx, by), t0 in (((ox, oy), (ex, ey), 0), ((ex, ey), (mx, my), 1)):
        n = max(2, int(math.hypot(bx - ax, by - ay) * 3)); pts += [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n, (t0 + i / n) * meio) for i in range(n + 1)]
    fim = 2 * meio; cor = {}; manga_fim = fim * .42 if curta else fim - 2.3
    for x, y, t in pts:                                                 # t: caminho andado, em pixels. O braço afina até o pulso, e a mão é pequena
        mao_ = t > fim - 1.7; pano = t <= manga_fim; barra = pano and t > manga_fim - 1.3
        raio = 1.4 if mao_ else 1.7 if barra else 1.75 - .25 * t / fim if pano else 1.3 if t < fim - 3 else 1.05
        for j in range(-3, 4):
            for i in range(-3, 4):
                X, Y = round(x) + i, round(y) + j
                if math.hypot(X - x, Y - y) <= raio + .25:
                    l = (X - x) + (Y - y); k = 0 if l < -1.5 else 1 if l < .9 else 2
                    if barra or pano and abs(t - meio) < .7 and l > -.6:
                        k += 1                                          # a barra da manga e a dobra do cotovelo
                    if not pano:
                        k = max(0, k - 1) if mao_ else max(1, k)        # a mão pega luz, e o antebraço fica na sombra
                    tons = manga if pano else pele; cor[X, Y] = tuple(tons[min(k, len(tons) - 1)][:3]) + (255,)
    for x, y in list(cor):
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + i, y + j) not in cor:
                b.ponto(im, x + i, y + j, LINHA)
    for (x, y), k in cor.items():
        b.ponto(im, x, y, k)
    return mx, my


def regador(vira, angulo):
    im = horta.desenho(horta.ICONES["regador"])
    q = Image.new("RGBA", (24, 24), (0, 0, 0, 0)); q.alpha_composite(im, (4, 5))
    if vira:
        q = q.transpose(Image.FLIP_LEFT_RIGHT)
    return q.rotate(-angulo if vira else angulo, Image.NEAREST) if angulo else q


def gotas(im, x, y, fase, chao, vai=1):
    """A água sai do bico em arco, engrossa, cai em gotas compridas e respinga no chão."""
    t_fim = math.sqrt(max(1, (chao - y)) / .52); ponta = lambda t, a: (x + vai * (a * t), y + .52 * t * t)
    for n, a in enumerate((.75, 1.15, 1.6)):
        t = (fase * .9 + n * .55) % 1.35 - .6
        while t < t_fim:
            if t > 0:
                for e in (0, .45, .9):
                    X, Y = ponta(t + e, a)
                    if Y < chao:
                        b.ponto(im, X, Y, AGUA[2] if e == .9 and n == 1 else AGUA[0] if n < 2 else AGUA[1])
            t += 2.0
    for n, a in enumerate((.75, 1.15, 1.6)):                            # respingo: uma coroa que abre e some
        X = x + vai * a * t_fim; k = (fase + n) % 3
        for d in ((0,), (-1, 1), (-2, 2))[k]:
            b.ponto(im, X + d, chao - (1, 2, 0)[k], AGUA[2 if k < 2 else 1])


# por direção: braço, mão, canto do regador, chão, regador virado, regador atrás do corpo, para que lado a água vai
REGAR = {
    "south": (1, (30, 34), (14, 29), 60, False, False, -1),
    "south-east": (0, (35, 31), (29, 24), 58, True, False, 1),
    "east": (0, (36, 30), (31, 22), 55, True, False, 1),
    "north-east": (0, (41, 29), (35, 21), 46, True, True, 1),
    "north": (0, (40, 28), (32, 17), 38, True, True, 1),
}
ANGULOS = (0, 16, 28, 33, 30, 34, 20, 5)
BALANCO = ((0, 1), (0, -1), (1, -3), (2, -2), (1, -3), (0, -2), (0, -1), (0, 1))
PESO = (0, 1, 1, 2, 2, 2, 1, 0)


def regar(nome, i):
    """Ergue, inclina, passa o regador de um lado para o outro e volta. O corpo acompanha com o peso."""
    qual, mao, canto, chao, vira, atras, vai = REGAR[nome]; dx, dy = BALANCO[i]; dx *= 1 if vira else -1
    ombro = OMBROS[nome][qual]; ang = ANGULOS[i]; k = PESO[i]; lado = min(1, k) if nome in ("east", "south-east") else 0
    corpo = agachar(corpo_sem(nome, (qual,)), k, lado)
    q, can, frente = (Image.new("RGBA", (m.Q, m.Q), (0, 0, 0, 0)) for _ in range(3))
    can.alpha_composite(regador(vira, ang), (canto[0] + 14 + dx, canto[1] + 14 + dy))
    braco(frente, (ombro[0] + 14 + lado, ombro[1] + 14 + k), (mao[0] + 14 + dx, mao[1] + 14 + dy))
    if atras:
        q.alpha_composite(can); q.alpha_composite(corpo, (14, 14)); q.alpha_composite(frente)
    else:
        q.alpha_composite(corpo, (14, 14)); q.alpha_composite(can); q.alpha_composite(frente)
    if 2 <= i <= 6:                                                     # a água nasce na ponta do bico, onde quer que ele esteja
        cheios = [(x, y) for y in range(m.Q) for x in range(m.Q) if can.getpixel((x, y))[3]]; ponta = max(cheios, key=lambda p: p[0] * vai)
        gotas(q, ponta[0] + vai, ponta[1], i, chao + 14, vai)
    return q


# por direção: braço, a bolsa das sementes, a mão aberta, a mão na terra, o chão, e o cotovelo
PLANTAR = {
    "south": (1, (30, 33), (31, 36), (29, 37), (28, 58), (40, 34)),
    "south-east": (0, (28, 34), (36, 34), (35, 37), (42, 57), 0),
    "east": (0, (29, 34), (39, 32), (38, 36), (44, 55), 0),
    "north-east": (0, (36, 33), (43, 29), (42, 32), (46, 42), 0),
    "north": (0, (33, 36), (33, 35), (32, 36), (30, 34), (44, 30)),
}
DESCIDA = (0, 2, 3, 4, 6, 7, 4, 1)


def plantar(nome, i):
    """Pega a semente na bolsa, solta, abaixa, aperta a terra com a mão e levanta."""
    qual, bolsa, aberta, terra, chao, dobra = PLANTAR[nome]; ombro = OMBROS[nome][qual]; k = DESCIDA[i]; f = min(1, k / 6); lado = {"east": 3, "south-east": 2, "north-east": 2}.get(nome, 0) * f
    if i in (0, 7):
        q = Image.new("RGBA", (m.Q, m.Q), (0, 0, 0, 0)); q.alpha_composite(agachar(rot(nome), k, 0), (14, 14)); return q
    corpo = agachar(corpo_sem(nome, (qual,)), k, lado); q = Image.new("RGBA", (m.Q, m.Q), (0, 0, 0, 0)); frente = q.copy()
    mao = (bolsa, bolsa, aberta, aberta, terra, terra, terra)[i]; ox, oy = ombro[0] + 14 + lado * .5, ombro[1] + 14 + k
    px, py = braco(frente, (ox, oy), (mao[0] + 14 + lado * .5, mao[1] + 14 + k + (1 if i == 5 else 0)), (dobra[0] + 14, dobra[1] + 14 + k) if dobra else 0)
    if nome == "north":                                                 # de costas, só o cotovelo aparece: a mão trabalha na frente do corpo
        q.alpha_composite(frente); q.alpha_composite(corpo, (14, 14))
    else:
        q.alpha_composite(corpo, (14, 14)); q.alpha_composite(frente)
    if i in (2, 3, 4) and nome != "north":                               # as sementes caem da palma
        for n, dx in enumerate((-1, 1, 0)):
            yy = py + 3 + (i - 2) * 5 + n * 2
            if yy < chao[1] + 14:
                b.ponto(q, px + dx, yy, c("#f0d9a0")); b.ponto(q, px + dx, yy - 1, c("#b98c4e")) if n == 0 else None
    if i in (5, 6):                                                     # a terra levanta um pouco
        for dx in (-6, -4, 4, 6):
            b.ponto(q, chao[0] + 14 + dx * (1 if i == 5 else 1.4), chao[1] + 14 - (1 if i == 5 else 3) - abs(dx) // 6, c("#b98c66")); b.ponto(q, chao[0] + 14 + dx * .8, chao[1] + 14, c("#8a5f48"))
    return q


def folha(fonte=rot_heroi, manga=None):
    """15 linhas: regar, plantar e guarda, cada um em 5 direções. fonte devolve o sprite parado de cada direção."""
    import combate
    global rot
    rot, original = fonte, list(MANGA); _sem.clear()
    MANGA[:] = manga or original
    f = Image.new("RGBA", (m.Q * 8, m.Q * 15), (0, 0, 0, 0))
    for a, acao in enumerate((regar, plantar, lambda nome, i: combate.guardar(nome, 6 + min(i, 1)))):
        for d, nome in enumerate(m.DIRECOES):
            for i in range(8):
                q = acao(nome, i)
                q.putalpha(q.getchannel("A").point(lambda v: 255 if v > 127 else 0))
                f.paste(q, (i * m.Q, (a * 5 + d) * m.Q))
    rot, MANGA[:] = rot_heroi, original; _sem.clear()
    return f


if __name__ == "__main__":
    folha().save(f"{m.SAIDA}/heroi_acoes.png")
