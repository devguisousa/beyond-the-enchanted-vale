"""Combate: golpe de espada e guarda do herói, monstros da primeira gruta e ícones."""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import acoes  # noqa: E402
import figurino as f  # noqa: E402
import objetos_vila as ov  # noqa: E402

b, c = m.base, m.base.c
Q, LINHA = m.Q, c("#0d0f1c")
ACO = [c(x) for x in ("#f1f4ee", "#c3cfd2", "#8c9ca8", "#5c6a7e")]
OURO = [c(x) for x in ("#e2b45c", "#a97a38", "#6c4a2c")]
RASTRO = (c("#fffdf0"), c("#e6ecdc"), c("#bccfca"))

# por direção: ângulo para onde olha, ombro da mão da espada e sentido do golpe
GOLPE = {"south": (90, (18, 25), -1), "south-east": (45, (24, 25), 1), "east": (0, (26, 25), 1), "north-east": (-45, (32, 24), 1), "north": (-90, (35, 24), -1)}
GIRO = (-95, -112, -42, 28, 74, 66)
ESCUDO = {"south": (30, 35, 9, 10), "south-east": (36, 34, 8, 10), "east": (37, 32, 5, 10), "north-east": (39, 26, 6, 9), "north": (13, 27, 8, 9)}
FRENTE = ("south", "south-east", "east")


def corpo_sem_mao(nome):
    """Corpo parado, sem a mão que vai segurar a arma."""
    im = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); im.alpha_composite(acoes.rot(nome), (14, 14))
    guia = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); guia.alpha_composite(acoes.rot_heroi(nome), (14, 14))
    seg, topo, x0, x1 = f.partes(guia, m.DIRECOES.index(nome)); meio = (x0 + x1 + 1) / 2; lado = {"south": -1, "north": 1}.get(nome, 0)
    fora = {p for p, k in seg.items() if (k == "mao" and (not lado or (p[0] - meio) * lado > 4)) or lado and k == "manga" and (p[0] - meio) * lado > 6 and p[1] > topo + 23}
    fora |= {(x, y) for (x, y), k in seg.items() if k == "linha" and lado and (x - meio) * lado > 7 and topo + 20 < y < topo + 37 and any((x + i, y + j) in fora for i in (-1, 0, 1) for j in (-1, 0, 1))}
    for x, y in fora:
        if lado:
            im.putpixel((x, y), (0, 0, 0, 0))
        else:
            cor = next((im.getpixel((x + i, y)) for d in range(1, 7) for i in (-d, d) if (x + i, y) not in fora and im.getpixel((x + i, y))[3] and sum(im.getpixel((x + i, y))[:3]) > 90), None)
            im.putpixel((x, y), cor or (0, 0, 0, 0))
    lim = im.copy()
    for x, y in fora:
        if not lim.getpixel((x, y))[3] and any(lim.getpixel((x + i, y))[3] and lim.getpixel((x + i, y))[:3] != LINHA[:3] for i in (-1, 1)):
            im.putpixel((x, y), LINHA)
    import vegetacao
    vegetacao.sem_soltos(im, 24, False)
    return im


def espada(t, x, y, ang, comp=20):
    """Lâmina um pouco gasta, com guarda de latão e cabo de couro."""
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    for i in range(-10, comp * 2):
        k = i / 2; w = 1.5 if k < comp - 4 else 1.5 * (comp - k) / 4
        if k < 1:
            for j in (-.5, .5):
                b.ponto(t, x + dx * k + nx * j, y + dy * k + ny * j, ov.PAU[2 if j < 0 else 3])
            continue
        for j in (-1, -.5, 0, .5, 1):
            if abs(j) <= w - .4:
                b.ponto(t, x + dx * k + nx * j, y + dy * k + ny * j, ACO[(0 if j * (ny + nx) < 0 else 2) if abs(j) > .4 else 1] if int(k) != 9 else ACO[2])
    for j in range(-6, 7):
        for k in (.5, 1.2):
            b.ponto(t, x + dx * k + nx * j / 2, y + dy * k + ny * j / 2, OURO[0 if j < 0 else 1])
    b.ponto(t, x - dx * 5, y - dy * 5, OURO[1])


def rastro(t, cx, cy, a0, a1):
    """Meia-lua do golpe, mais grossa perto da lâmina e desfeita na ponta."""
    n = b.ruido(77, 3)
    for y in range(Q):
        for x in range(Q):
            d = math.hypot(x - cx, (y - cy) * 1.12); g = math.degrees(math.atan2((y - cy) * 1.12, x - cx)); lo, hi = min(a0, a1), max(a0, a1)
            while g < lo - 1:
                g += 360
            if g > hi:
                continue
            u = max(0, min(1, (g - a0) / (a1 - a0))); dentro = 33 - 15 * u
            if dentro < d < 33.5 and n(x, y) < .42 + u * .9:
                b.ponto(t, x, y, RASTRO[0 if d > 31.5 - 3 * u else 1 if d > dentro + 2 else 2])


def atacar(nome, i):
    frente, ombro, sentido = GOLPE[nome]; ang = frente + GIRO[i] * sentido; a = math.radians(ang)
    ox, oy = ombro[0] + 14, ombro[1] + 14; av = (0, -1, 1, 2, 2, 1)[i]; r = math.radians(frente); px, py = round(math.cos(r) * av), round(math.sin(r) * av * .6)
    mao = (ox + px + math.cos(a) * 11, oy + py + 2 + math.sin(a) * 9); atras = nome not in FRENTE or math.sin(a) < -.5 and nome != "east"
    q, arma, bra = (Image.new("RGBA", (Q, Q), (0, 0, 0, 0)) for _ in range(3))
    espada(arma, *mao, ang); arma = b.contornar(arma, LINHA)
    acoes.braco(bra, (ox + px, oy + py), mao)
    if i in (2, 3):
        rastro(q, 40, 42, frente + GIRO[i - 1] * sentido * (.8 if i == 2 else 1), ang)
    corpo = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); base = corpo_sem_mao(nome); pes = 14 + acoes.PERNAS
    corpo.alpha_composite(base.crop((0, pes, Q, Q)), (0, pes)); corpo.alpha_composite(base.crop((0, 0, Q, pes + 2)), (max(0, px), max(0, py))) if px >= 0 and py >= 0 else corpo.alpha_composite(base.crop((max(0, -px), max(0, -py), Q, pes + 2)), (max(0, px), max(0, py)))
    for im in ((arma, bra, corpo) if atras else (corpo, arma, bra)):
        q.alpha_composite(im)
    return q


def escudo(t, cx, cy, rx, ry):
    """Escudo redondo de tábuas, com aro de ferro e um amassado."""
    n = b.ruido(63, 3)

    def cor(x, y, e):
        if e > .72:
            return ACO[1 if x + y < cx + cy - 4 else 2 if x + y < cx + cy + 5 else 3]
        if ((x - cx) / max(1, rx * .3)) ** 2 + ((y - cy) / max(1, ry * .3)) ** 2 < 1:
            return ACO[0 if x + y < cx + cy - 1 else 2]
        tab = int((x - cx + 20) // max(2, rx * .55)); return ov.CLARO[(1 if tab % 2 else 2) + (1 if n(x * .7, y * 2) > .66 or x > cx + rx * .4 else 0)]
    ov.elipse(t, cx, cy, rx, ry, cor)


def guardar(nome, i):
    cx, cy, rx, ry = ESCUDO[nome]; k = 3 if i == 6 else 0; q = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); e = q.copy(); bra = q.copy()
    escudo(e, cx + 14, cy + 14 + k, rx, ry); e = b.contornar(e, LINHA); corpo = acoes.agachar(acoes.rot(nome), 1); base = q.copy(); base.alpha_composite(corpo, (14, 14))
    if nome in FRENTE:
        q.alpha_composite(base)
        if nome == "east":
            acoes.braco(q, (39, 40), (cx + 13, cy + 14 + k))
        q.alpha_composite(e)
    else:
        acoes.braco(bra, (cx + 14 + (7 if nome == "north" else -5), 38), (cx + 14, cy + 15 + k)); q.alpha_composite(e); q.alpha_composite(base)
    return q


def lutar(nome, i):
    """Seis quadros de golpe e dois de guarda."""
    return atacar(nome, i) if i < 6 else guardar(nome, i)


# ------------------------------------------------------------------ slime
GOSMA = [c(x) for x in ("#e4f4bc", "#a9d68c", "#6fb57c", "#43877a", "#2c6068")]


def slime(w, h, dx=0.0, chao=42, olho=1, ferido=False, abre=0.0):
    """Gota mole, nunca igual dos dois lados. w e h são a meia largura e a altura."""
    im = Image.new("RGBA", (48, 48), (0, 0, 0, 0)); n = b.ruido(19, 5); t = im.copy()
    for y in range(int(chao - h) - 1, chao + 1):
        v = (chao - y) / h
        if not 0 <= v <= 1:
            continue
        larg = w * (1 - v ** 3.1) ** .5 * (1 + .10 * math.sin(v * 5 + 1)) * (.93 if v < .08 else 1); cx = 23.5 + dx * v * v - 1.1 * v
        for x in range(int(cx - larg), int(cx + larg * 1.04) + 1):
            u = (x - cx) / (larg + .01); g = u * .55 - v * .85 + .62 + (n(x, y) - .5) * .5; k = max(0, min(4, int(1 + g * 2.6)))
            if abre and n(x * 1.7 + 9, y * 1.7) < abre:
                continue
            t.putpixel((x, y), GOSMA[k] if not ferido else GOSMA[max(0, k - 1)])
    if h > 9 and not abre:
        fx, fy = int(23 + dx * .3 + w * .32), int(chao - h * .34)                # uma folha engolida
        for i, j, k in ((0, 0, "#5b7f3c"), (1, 0, "#7d9c4a"), (2, -1, "#7d9c4a"), (1, -1, "#5b7f3c"), (3, -1, "#4a6636"), (-1, 1, "#4a6636")):
            t.putpixel((fx + i, fy + j), c(k))
        for bx, by in ((-w * .45, h * .28), (-w * .12, h * .16), (w * .05, h * .66)):
            b.ponto(t, 23 + bx, chao - by, GOSMA[0])
        b.ret(t, int(23 - w * .52 + dx * .6), int(chao - h * .74), 3, 2, c("#f7fce6")); b.ponto(t, 23 - w * .52 + dx * .6 - 1, chao - h * .74 + 2, c("#f7fce6"))
    im.alpha_composite(b.contornar(t, c("#173440")))
    if olho and not abre:
        ex, ey = int(22 + dx * .7), int(chao - h * .5)
        for s in (-4, 3):
            if olho == 1:
                b.ret(im, ex + s, ey, 2, 3, c("#132430")); im.putpixel((ex + s, ey), c("#dff2ee"))
            else:
                b.ret(im, ex + s - 1, ey + 1, 3, 1, c("#132430")); im.putpixel((ex + s + (1 if s < 0 else -1), ey + (0 if olho == 2 else 2)), c("#132430"))
        if olho == 2:
            b.ret(im, ex - 1, ey + 5, 3, 1, c("#132430"))
    return im


def folha_slime():
    """Seis por linha: parado; pulo; apanhar e se desfazer."""
    L = [slime(13 + d, 17 - d * 1.2, .4 * d) for d in (0, .5, 1, 1.2, .8, .3)]
    L += [slime(16, 12, 0), slime(11, 21, 1.5, 40), slime(11.5, 19, 1, 34), slime(12.5, 17, 0, 34), slime(16.5, 11, 0), slime(14, 15.5, 0)]
    L += [slime(14.5, 14, -3, olho=2, ferido=True), slime(16, 11, 0, olho=3), slime(18, 7, 0, olho=0, abre=.12), slime(20, 5, 0, olho=0, abre=.34), slime(21, 3.4, 0, olho=0, abre=.52), slime(21, 2.6, 0, olho=0, abre=.72)]
    return grade(L)


def grade(quadros, col=6):
    w, h = quadros[0].size; o = Image.new("RGBA", (w * col, h * ((len(quadros) + col - 1) // col)), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        o.paste(q, (i % col * w, i // col * h))
    return o


# ------------------------------------------------------------------ fungo vivo
CHAPEU = [c(x) for x in ("#e08a5c", "#c0603f", "#94433a", "#672f37")]
TALO = [c(x) for x in ("#f4e8c8", "#dcc79c", "#b1966f", "#7e664f")]


def fungo(cw, ch, talo, olhos=0, passo=0.0, dx=0.0, ferido=False, abre=0.0, cai=0):
    """Cogumelo gordo e meio torto. Dormindo, é só um cogumelo."""
    im = Image.new("RGBA", (48, 48), (0, 0, 0, 0)); n = b.ruido(31, 4); chao = 43; base = chao - (2 if olhos else 0); topo_t = base - talo + cai
    if olhos:                                                          # pezinhos
        t = im.copy()
        for s in (-1, 1):
            sobe = max(0, math.sin(passo + (0 if s < 0 else math.pi))) * 2.4; ov.elipse(t, 24 + s * 4.2 + dx * .2, chao - 1 - sobe, 3.2, 2, lambda x, y, e: TALO[2 if y < chao - 1 - sobe else 3])
        im.alpha_composite(b.contornar(t, LINHA))
    t = im.copy(); t.paste((0, 0, 0, 0), (0, 0, 48, 48))
    for y in range(int(topo_t), base + 1):
        v = (y - topo_t) / max(1, talo); larg = 5.6 + 2.2 * v ** 2 + .6 * math.sin(v * 6)
        for x in range(int(24 - larg + dx * (1 - v)), int(24 + larg + dx * (1 - v)) + 1):
            u = (x - 24 - dx * (1 - v)) / larg; t.putpixel((x, y), TALO[max(0, min(3, int(1 + u * 1.1 + (.9 if v < .22 else 0) + (n(x, y) - .5) * 1.1)))])
    im.alpha_composite(b.contornar(t, LINHA)); t.paste((0, 0, 0, 0), (0, 0, 48, 48)); cy = topo_t + 2
    for y in range(int(cy - ch), int(cy + 4)):
        v = min(1, (cy - y) / ch); larg = cw * (1 - max(0, v) ** 2.1) ** .5 if v > 0 else cw - 1.4 * (y - cy) ** 1.3; cx = 24 + dx + 1.6 * max(0, v) ** 2
        if larg <= 0:
            continue
        for x in range(int(cx - larg), int(cx + larg) + 1):
            if abre and n(x * 1.5 + 5, y * 1.5) < abre:
                continue
            u = (x - cx) / (larg + .01); g = .5 + u * .55 - v * .6 + (n(x, y + 30) - .5) * .5; t.putpixel((x, y), CHAPEU[max(0, min(3, int(.9 + g * 1.7) + (1 if v < 0 else 0)))])
    if not abre:
        for sx, sy, r_ in ((-.55, .42, 2.2), (.1, .72, 1.9), (.5, .3, 2.5), (-.08, .2, 1.5), (-.82, .1, 1.3)):
            ov.elipse(t, 24 + dx + sx * cw, cy - sy * ch, r_, r_ * .8, lambda x, y, e: c("#f6ead0") if x + y < 24 + dx + sx * cw + cy - sy * ch + 1 else c("#d9c09a"))
    im.alpha_composite(b.contornar(t, LINHA))
    if olhos and not abre:
        ey = int(topo_t + 7); ex = int(23 + dx * .6)
        for s in (-3, 3):
            if olhos == 1:                                             # acordando
                b.ret(im, ex + s, ey + 1, 2, 1, LINHA)
            else:
                b.ret(im, ex + s, ey, 2, 3, LINHA); im.putpixel((ex + s, ey), c("#f2c45a"))
            if olhos == 3:
                b.ponto(im, ex + s + (2 if s < 0 else -1), ey - 1, LINHA); b.ponto(im, ex + s + (1 if s < 0 else 0), ey - 2, LINHA)
        b.ret(im, ex, ey + 5, 2, 2 if olhos == 3 else 1, c("#5c2c34"))
    if ferido:
        for x, y in ((8, 14), (40, 17), (11, 30)):
            b.ret(im, x, y, 2, 2, CHAPEU[0])
    return im


def folha_fungo():
    """Seis por linha: acordar; andar; soltar esporos; apanhar e murchar."""
    L = [fungo(13, 11, 9), fungo(13, 11, 10, dx=.6), fungo(13, 12, 12, 1, dx=-.6), fungo(12.5, 12, 14, 1), fungo(12.5, 12, 14, 2), fungo(12.5, 12, 14, 3)]
    L += [fungo(12.5, 12 + (.6 if i % 3 == 1 else 0), 14 - (i % 3 == 0), 3, i / 6 * 2 * math.pi, 1.4 * math.sin(i / 6 * 2 * math.pi)) for i in range(6)]
    L += [fungo(13, 12, 13, 3), fungo(14.5, 14, 12, 3), fungo(16.5, 16, 10, 3), fungo(18, 10, 11, 3), fungo(14, 9, 12, 1), fungo(13, 10.5, 13, 1)]
    L += [fungo(12, 11, 13, 1, dx=-3, ferido=True), fungo(13.5, 9, 10, 1, dx=3), fungo(15, 7, 7, 0, abre=.12), fungo(15.5, 5, 5, 0, abre=.34), fungo(16, 4, 3, 0, abre=.55), fungo(16, 3, 2, 0, abre=.76)]
    return grade(L)


def esporos():
    """Nuvem que se abre em volta do fungo e some. Seis quadros de 96x72."""
    r = random.Random(3); bolos = [(r.uniform(0, 2 * math.pi), r.uniform(.35, 1), r.uniform(6, 11), r.uniform(0, 6)) for _ in range(17)]; L = []; n = b.ruido(5, 3)
    cor = [c(x) for x in ("#f0e2a0", "#d3bd74", "#a58f58")]
    for k in range(6):
        im = Image.new("RGBA", (96, 72), (0, 0, 0, 0)); u = (k + 1) / 6; ab = u ** .6
        for a, d, t_, z in bolos:
            cx, cy, rr = 48 + math.cos(a) * d * 36 * ab, 38 + math.sin(a) * d * 24 * ab - k, t_ * (.6 + .6 * ab)
            ov.elipse(im, cx, cy, rr, rr * .8, lambda x, y, e: None if n(x + z * 9, y) < (k - 2) * .24 or e > .8 and (x + y) % 2 else cor[0 if x + y < cx + cy - 3 else 1 if x + y < cx + cy + 4 else 2])
        L.append(im)
    return grade(L)


# ------------------------------------------------------------------ ícones
CORES = {"k": "#1a1626", "a": "#f1f4ee", "A": "#c3cfd2", "s": "#8c9ca8", "S": "#5c6a7e", "o": "#e2b45c", "O": "#a97a38", "m": "#94683f", "M": "#6b4634", "l": "#d8ae76", "g": "#a9d68c", "G": "#6fb57c", "v": "#43877a", "w": "#f4fbe0", "r": "#e08a5c", "R": "#c0603f", "d": "#94433a", "p": "#f4e8c8", "P": "#c9b082"}
ICONES = {
    "espada": ("............kkk.", "...........kaAk.", "..........kaAsk.", ".........kaAsk..", "........kaAsk...", ".......kaAsk....", "......kaAsk.....", ".....kaAsk......", ".kk.kaAsk.......", ".kokkAsk........", "..kookk.........", "..kOook.........", ".kmkkOok........", "kmMk.kkk........", "kMk.............", ".k.............."),
    "escudo": ("....kkkkkkk.....", "..kkAAAAAsskk...", ".kAAlmmlmmssk...", ".kAlmmmlmmmSk...", "kAllmmmlmmmMSk..", "kAlmmmkkkmmMSk..", "kAlmmkaAskmMSk..", "kAlmmkAssklMSk..", "kslmmkssSkmMSk..", "kslmmmkkkmmMSk..", "ksmmmmmlmmMMSk..", ".ksmmmmlmmMSk...", ".ksSmmmlmMMSk...", "..kkSSSSSSkk....", "....kkkkkkk.....", "................"),
    "gosma": ("................", "................", ".......kk.......", "......kwgk......", ".....kwggGk.....", "....kwgggGGk....", "...kwwgggGGGk...", "...kwggggGGvk...", "..kwggGggGGvvk..", "..kggggGGGGvvk..", "..kgGggGGGvvvk..", "..kgggGGGvvvvk..", "...kGGGGvvvvk...", "....kkkkkkkk....", "................", "................"),
    "cogumelo": ("................", "....kkkkkk......", "..kkrrrRRRkk....", ".krrppRRRRRdk...", ".krrppRRppRdk...", "krrRRRRRppRddk..", "kRRRRRRRRRRddk..", "kRppRRRRRRdddk..", ".kddddddddddk...", "..kkkpppPkkk....", "....kppPPk......", "....kppPPk......", "....kpppPPk.....", "...kppppPPk.....", "....kkkkkk......", "................"),
}


def icone(nome):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, l in enumerate(ICONES[nome]):
        for x, k in enumerate(l):
            if k != ".":
                im.putpixel((x, y), c(CORES[k]))
    return im


def exportar(monstros, icones):
    os.makedirs(monstros, exist_ok=True); folha_slime().save(f"{monstros}/slime.png"); folha_fungo().save(f"{monstros}/fungo.png"); e_ = esporos(); [e_.crop((i * 96, 0, i * 96 + 96, 72)).save(f"{monstros}/esporos_{i}.png") for i in range(6)]
    Image.new("RGBA", (22, 4), c("#1a1626")).save(f"{monstros}/barra.png"); f_ = Image.new("RGBA", (20, 2), c("#d8483f")); f_.paste(c("#f08a6a"), (0, 0, 20, 1)); f_.save(f"{monstros}/barra_cheia.png")
    for n in ICONES:
        icone(n).save(f"{icones}/icone_{n}.png")


if __name__ == "__main__":
    s = Image.new("RGBA", (8 * 80, 5 * 66), (140, 187, 115, 255))
    for d, nome in enumerate(m.DIRECOES):
        for i in range(8):
            s.alpha_composite(lutar(nome, i).crop((0, 8, 80, 74)), (i * 80, d * 66))
    s.resize((s.width * 3, s.height * 3), 0).convert("RGB").save(sys.argv[1] + "/luta.png")
    a, g, e = folha_slime(), folha_fungo(), esporos(); s = Image.new("RGBA", (580, 192 + 144), (92, 104, 110, 255)); s.alpha_composite(a, (0, 0)); s.alpha_composite(g, (290, 0)); s.alpha_composite(e, (0, 200))
    for i, n in enumerate(ICONES):
        s.alpha_composite(icone(n), (10 + i * 20, 160))
    s.resize((s.width * 3, s.height * 3), 0).convert("RGB").save(sys.argv[1] + "/monstros.png")
