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

# por direção: ângulo para onde olha, ombro da mão da arma e sentido do golpe
GOLPE = {"south": (90, (18, 25), -1), "south-east": (45, (24, 25), 1), "east": (0, (26, 25), 1), "north-east": (-45, (32, 24), 1), "north": (-90, (35, 24), -1)}
# três golpes em sequência: corte, volta e estocada. Cada quadro: ângulo, alcance do braço, avanço e inclinação
CORTE = ((-70, 9, 0, 0), (-104, 9, -2, -2), (-120, 8, -3, -3), (-52, 12, 2, 2), (18, 13, 4, 3), (64, 12, 4, 3), (80, 11, 3, 2), (62, 10, 1, 1))
VOLTA = ((66, 10, 1, 0), (92, 9, -1, -1), (108, 8, -2, -2), (48, 12, 2, 2), (-22, 13, 4, 3), (-70, 12, 4, 2), (-88, 11, 3, 1), (-60, 9, 1, 0))
ESTOCADA = ((20, 7, 0, 0), (8, 3, -3, -3), (4, 0, -4, -4), (0, 14, 5, 4), (0, 17, 7, 5), (0, 16, 7, 5), (6, 12, 4, 3), (20, 9, 1, 1))
ESCUDO = {"south": (30, 35, 9, 10), "south-east": (36, 34, 8, 10), "east": (37, 32, 5, 10), "north-east": (39, 26, 6, 9), "north": (13, 27, 8, 9)}
FRENTE = ("south", "south-east", "east")
corrida = None                                                         # folha do personagem correndo: empresta as pernas abertas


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


def cajado(t, x, y, ang, aceso=0):
    """Galho torcido que prende um cristal. Aceso, brilha."""
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    for i in range(-26, 40):
        k = i / 2; w = math.sin(k * .5) * .7
        for j in (-.6, 0, .6):
            b.ponto(t, x + dx * k + nx * (j + w), y + dy * k + ny * (j + w), ov.PAU[1 if j < 0 else 2 if j == 0 else 3])
    px, py = x + dx * 21, y + dy * 21
    for s in (-1, 1):
        for i in range(9):
            u = i / 8; b.ponto(t, px + dx * (u * 7 - 3) + nx * s * (1 + 3.4 * math.sin(u * 2.7)), py + dy * (u * 7 - 3) + ny * s * (1 + 3.4 * math.sin(u * 2.7)), ov.PAU[1 if s < 0 else 3])
    import magia
    for j in range(-3, 4):
        for i in range(-3, 4):
            if abs(i) + abs(j) < 4:
                b.ponto(t, px + dx * 2 + i, py + dy * 2 + j, magia.R[(0 if i + j < 0 else 1) if aceso else (2 if i + j < 0 else 3)])


def pernas_abertas(nome, base):
    """Metade de baixo tirada da corrida: o corpo avança de verdade no golpe."""
    if corrida is None:
        return base
    d = m.DIRECOES.index(nome); return corrida.crop((2 * Q, (10 + d) * Q, 3 * Q, (11 + d) * Q))


def corpo(nome, avanco, incl, passo):
    """Tronco que avança e se inclina na direção do golpe, sobre as pernas paradas ou abertas."""
    r = math.radians(GOLPE[nome][0]); px, py = round(math.cos(r) * avanco), round(math.sin(r) * avanco * .55); base = corpo_sem_mao(nome); pes = 14 + acoes.PERNAS; o = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); baixo = pernas_abertas(nome, base) if passo else base
    ini = pes - 5 if py < 0 else pes; o.alpha_composite((base if ini < pes else baixo).crop((0, ini, Q, Q)), (0, ini)); lado = round(math.cos(r) * incl)
    for y in range(0, pes + 2):
        f = 1 - y / pes; d = px + round(lado * f); yy = y + py + (1 if passo else 0)
        if 0 <= yy < Q:
            tira = base.crop((0, y, Q, y + 1)); o.alpha_composite(tira.crop((max(0, -d), 0, Q, 1)), (max(0, d), yy))
    return o, px + round(lado * .55), py + (1 if passo else 0)


def golpear(nome, tipo, i):
    frente, ombro, sentido = GOLPE[nome]; giro, alcance, av, incl = tipo[i]; ang = frente + giro * sentido; a = math.radians(ang); tr, px, py = corpo(nome, av, incl, 3 <= i <= 6 and nome not in ("south", "north"))
    ox, oy = ombro[0] + 14 + px, ombro[1] + 14 + py; mao = (ox + math.cos(a) * alcance, oy + 2 + math.sin(a) * alcance * .85); atras = nome not in FRENTE or math.sin(a) < -.5 and nome != "east"
    q, arma, bra = (Image.new("RGBA", (Q, Q), (0, 0, 0, 0)) for _ in range(3)); espada(arma, *mao, ang); arma = b.contornar(arma, LINHA); acoes.braco(bra, (ox, oy), mao)
    for im in ((arma, bra, tr) if atras else (tr, arma, bra)):
        q.alpha_composite(im)
    return q


CONJURO = ((-58, 9, 0, 0, 0), (-82, 12, -2, -2, 1), (-6, 13, 4, 3, 1), (0, 14, 5, 3, 1), (4, 11, 3, 1, 0), (-88, 12, 0, 0, 1))


def conjurar(nome, i):
    """Ergue o cajado, aponta e solta. O último quadro é o de canalizar."""
    frente, ombro, sentido = GOLPE[nome]; giro, alcance, av, incl, luz = CONJURO[i]; ang = -90 + (6 if nome in FRENTE else -6) if i == 5 else frente + giro * sentido; a = math.radians(ang); tr, px, py = corpo(nome, av, incl, i in (2, 3) and nome not in ("south", "north"))
    ox, oy = ombro[0] + 14 + px, ombro[1] + 14 + py; mao = (ox + math.cos(a) * alcance * .9 + (3 if i == 5 else 0), oy + (0 if i == 5 else 2) + math.sin(a) * alcance * (.35 if i == 5 else .85)); atras = nome not in FRENTE
    q, arma, bra = (Image.new("RGBA", (Q, Q), (0, 0, 0, 0)) for _ in range(3)); recuo = 6 if i in (2, 3, 4) else 0; cajado(arma, mao[0] - math.cos(a) * recuo, mao[1] - math.sin(a) * recuo, ang, luz); arma = b.contornar(arma, LINHA); acoes.braco(bra, (ox, oy), mao)
    for im in ((arma, bra, tr) if atras else (tr, arma, bra)):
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


# grupos de oito quadros, na ordem da folha de ações: corte, volta, estocada, e guarda (2) com conjuro (6)
def cortar(nome, i): return golpear(nome, CORTE, i)
def voltar(nome, i): return golpear(nome, VOLTA, i)
def estocar(nome, i): return golpear(nome, ESTOCADA, i)
def guarda_ou_conjuro(nome, i): return guardar(nome, 6 + i) if i < 2 else conjurar(nome, i - 2)


# ------------------------------------------------------------------ slime
GOSMA = [c(x) for x in ("#b8cbb4", "#5f7f74", "#355052", "#1f3038", "#131c26")]
CRANIO = ("..wwwww..", ".wwwwwwW.", "wwwwwwwWW", "wkkwwkkwW", "wkykwkykW", "wwwwkwwWW", ".WwWwWwW.", "..kWkWk..")


def slime(w, h, dx=0.0, chao=42, olho=1, ferido=False, abre=0.0):
    """Lodo escuro que engoliu alguém: um crânio boia lá dentro, com luz nas órbitas."""
    im = Image.new("RGBA", (48, 48), (0, 0, 0, 0)); n = b.ruido(19, 5); n2 = b.ruido(20, 2.4); t = im.copy()
    for y in range(int(chao - h) - 1, chao + 1):
        v = (chao - y) / h
        if not 0 <= v <= 1:
            continue
        larg = w * (1 - v ** 3.1) ** .5 * (1 + .10 * math.sin(v * 5 + 1) + (n2(y, 3) - .5) * .16) * (.95 if v < .08 else 1); cx = 23.5 + dx * v * v - 1.1 * v
        for x in range(int(cx - larg), int(cx + larg * 1.04) + 1):
            u = (x - cx) / (larg + .01); g = u * .5 - v * .75 + .74 + (n(x, y) - .5) * .6; k = max(0, min(4, int(1 + g * 2.6)))
            if abre and n(x * 1.7 + 9, y * 1.7) < abre:
                continue
            t.putpixel((x, y), GOSMA[max(1, k)] if not ferido else GOSMA[max(0, k - 1)])
    r = random.Random(7)
    for _ in range(5):                                                 # fios que escorrem do alto
        x = int(23 + r.uniform(-.7, .7) * w); y = int(chao - h * r.uniform(.4, .8))
        for k in range(r.randrange(3, 8)):
            if 0 <= y + k < 48 and t.getpixel((x, y + k))[3]:
                t.putpixel((x, y + k), GOSMA[1 if k < 2 else 2])
    if not abre:
        b.ret(t, int(23 - w * .55 + dx * .6), int(chao - h * .78), 4, 1, GOSMA[0]); b.ponto(t, 23 - w * .55 + dx * .6 - 1, chao - h * .78 + 1, GOSMA[0])
        for bx, by in ((-w * .62, h * .22), (w * .55, h * .4), (w * .2, h * .12)):
            b.ponto(t, 23 + bx, chao - by, GOSMA[0])
    im.alpha_composite(b.contornar(t, c("#0a0f18")))
    cor = {"w": c("#d9d2ba"), "W": c("#9b9684"), "k": c("#0d1218"), "y": c("#ffb347") if olho != 3 else c("#7a3a24")}
    if h > 6 and abre < .4:
        x0, y0 = int(20 + dx * .5), int(chao - h * .52 - 4) if h > 11 else int(chao - 8)
        for j_, l in enumerate(CRANIO):
            for i_, k in enumerate(l):
                if k != "." and 0 <= y0 + j_ < chao and im.getpixel((x0 + i_, y0 + j_))[3]:
                    p = cor[k]; q = im.getpixel((x0 + i_, y0 + j_)); f = 1 if k == "y" else .78; im.putpixel((x0 + i_, y0 + j_), tuple(int(a * f + e * (1 - f)) for a, e in zip(p[:3], q[:3])) + (255,))
        for i_ in range(4):                                            # um osso atravessado
            b.ponto(im, x0 - 7 + i_, chao - 4 - i_ // 2, cor["W"])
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
CHAPEU = [c(x) for x in ("#b7a48c", "#7f6a5c", "#524248", "#2f2834")]
TALO = [c(x) for x in ("#d8ccb4", "#a89a88", "#756a68", "#48424c")]


def fungo(cw, ch, talo, olhos=0, passo=0.0, dx=0.0, ferido=False, abre=0.0, cai=0):
    """Cogumelo podre. Dormindo, é só um cogumelo. Acordado, tem um rosto que não devia estar ali."""
    im = Image.new("RGBA", (48, 48), (0, 0, 0, 0)); n = b.ruido(31, 4); chao = 43; base = chao - (2 if olhos else 0); topo_t = base - talo + cai
    if olhos:                                                          # raízes que andam
        t = im.copy()
        for s, g in ((-5, 0), (-1.5, 2.1), (2, 4.2), (5.5, 1)):
            sobe = max(0, math.sin(passo + g)) * 2.4
            for k in range(6):
                b.ponto(t, 24 + s + k * s * .12 + dx * .2, chao - 5 + k - sobe, TALO[1 if k < 3 else 2]); b.ponto(t, 25 + s + k * s * .12 + dx * .2, chao - 5 + k - sobe, TALO[2])
        im.alpha_composite(b.contornar(t, LINHA))
    t = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    for y in range(int(topo_t), base + 1):
        v = (y - topo_t) / max(1, talo); larg = 6.2 + 1.8 * v ** 2 + .8 * math.sin(v * 7)
        for x in range(int(24 - larg + dx * (1 - v)), int(24 + larg + dx * (1 - v)) + 1):
            u = (x - 24 - dx * (1 - v)) / larg; t.putpixel((x, y), TALO[max(0, min(3, int(1 + u * 1.1 + (1.2 if v < .25 else 0) + (n(x * .6, y * 1.6) - .5) * 1.5)))])
    im.alpha_composite(b.contornar(t, LINHA)); t.paste((0, 0, 0, 0), (0, 0, 48, 48)); cy = topo_t + 2; r = random.Random(11)
    for y in range(int(cy - ch), int(cy + 4)):
        v = min(1, (cy - y) / ch); larg = (cw * (1 - max(0, v) ** 2.1) ** .5 if v > 0 else cw - 1.4 * (y - cy) ** 1.3) * (1 + (n(y * 2, 4) - .5) * .12); cx = 24 + dx + 1.6 * max(0, v) ** 2
        if larg <= 0:
            continue
        for x in range(int(cx - larg), int(cx + larg) + 1):
            if abre and n(x * 1.5 + 5, y * 1.5) < abre:
                continue
            u = (x - cx) / (larg + .01); g = .5 + u * .55 - v * .6 + (n(x, y + 30) - .5) * .7; t.putpixel((x, y), CHAPEU[max(0, min(3, int(.9 + g * 1.7) + (1 if v < 0 else 0)))])
    if not abre:
        for sx, sy, r_ in ((-.55, .42, 2.3), (.12, .72, 1.8), (.5, .3, 2.6), (-.1, .22, 1.5), (-.84, .12, 1.3)):          # buracos podres
            ov.elipse(t, 24 + dx + sx * cw, cy - sy * ch, r_, r_ * .8, lambda x, y, e: c("#17131f") if e < .5 else CHAPEU[3] if x + y < 24 + dx + sx * cw + cy - sy * ch else CHAPEU[0])
        for k in range(6):                                             # gosma que pinga da aba
            x = 24 + dx + (k - 2.5) * cw * .33; comp = r.randrange(2, 6)
            for j_ in range(comp):
                b.ponto(t, x, cy + 2 + j_, CHAPEU[1 if j_ < comp - 1 else 0])
    im.alpha_composite(b.contornar(t, LINHA))
    if olhos and not abre:
        ey = int(topo_t + 6); ex = int(23 + dx * .6)
        for s in (-4, 2):
            if olhos == 1:
                b.ret(im, ex + s, ey + 1, 3, 1, LINHA)
            else:
                b.ret(im, ex + s, ey, 3, 3, LINHA); b.ponto(im, ex + s, ey + 3, LINHA); im.putpixel((ex + s + 1, ey + 1), c("#ffcf5a") if olhos == 3 else c("#a8702e"))
        alt = 3 if olhos == 3 else 1
        for i_ in range(-4, 6):                                        # boca rasgada, com dentes
            for j_ in range(alt):
                b.ponto(im, ex + i_, ey + 5 + j_ + (abs(i_ - .5) > 3), c("#1a0c12"))
            if alt > 1 and i_ % 2:
                b.ponto(im, ex + i_, ey + 5 + (abs(i_ - .5) > 3), c("#cfc3a4")); b.ponto(im, ex + i_ + 1, ey + 4 + alt, c("#cfc3a4"))
    if ferido:
        for x, y in ((8, 14), (40, 17), (11, 30)):
            b.ret(im, x, y, 2, 2, CHAPEU[1])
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
    cor = [c(x) for x in ("#c9c69a", "#94966e", "#5e6450")]
    for k in range(6):
        im = Image.new("RGBA", (96, 72), (0, 0, 0, 0)); u = (k + 1) / 6; ab = u ** .6
        for a, d, t_, z in bolos:
            cx, cy, rr = 48 + math.cos(a) * d * 36 * ab, 38 + math.sin(a) * d * 24 * ab - k, t_ * (.6 + .6 * ab)
            ov.elipse(im, cx, cy, rr, rr * .8, lambda x, y, e: None if n(x + z * 9, y) < (k - 2) * .24 or e > .8 and (x + y) % 2 else cor[0 if x + y < cx + cy - 3 else 1 if x + y < cx + cy + 4 else 2])
        L.append(im)
    return grade(L)


# ------------------------------------------------------------------ ícones
CORES = {"k": "#1a1626", "a": "#f1f4ee", "A": "#c3cfd2", "s": "#8c9ca8", "S": "#5c6a7e", "o": "#e2b45c", "O": "#a97a38", "m": "#94683f", "M": "#6b4634", "l": "#d8ae76", "g": "#a9d68c", "G": "#6fb57c", "v": "#43877a", "w": "#f4fbe0", "r": "#e08a5c", "R": "#c0603f", "d": "#94433a", "p": "#f4e8c8", "P": "#c9b082", "Q": "#ffffff"}
ICONES = {
    "espada": ("............kkk.", "...........kaAk.", "..........kaAsk.", ".........kaAsk..", "........kaAsk...", ".......kaAsk....", "......kaAsk.....", ".....kaAsk......", ".kk.kaAsk.......", ".kokkAsk........", "..kookk.........", "..kOook.........", ".kmkkOok........", "kmMk.kkk........", "kMk.............", ".k.............."),
    "escudo": ("....kkkkkkk.....", "..kkAAAAAsskk...", ".kAAlmmlmmssk...", ".kAlmmmlmmmSk...", "kAllmmmlmmmMSk..", "kAlmmmkkkmmMSk..", "kAlmmkaAskmMSk..", "kAlmmkAssklMSk..", "kslmmkssSkmMSk..", "kslmmmkkkmmMSk..", "ksmmmmmlmmMMSk..", ".ksmmmmlmmMSk...", ".ksSmmmlmMMSk...", "..kkSSSSSSkk....", "....kkkkkkk.....", "................"),
    "cajado": ("..........kkk...", ".........kPpPk..", "........kmpQpPk.", "........kMpppMk.", ".........kPPMk..", "........kmkkk...", ".......kmMk.....", "......kmMk......", "......kMk.......", ".....kmk........", "....kmMk........", "....kMk.........", "...kmk..........", "..kmMk..........", "..kMk...........", "...k............"),
    "pedra": ("................", "................", "......kkkk......", "....kkAAsskk....", "...kaAAsssSSk...", "...kAAssssSSk...", "..kaAsssSsSSSk..", "..kAAsssSSSSSk..", "..kAsssssSSSSk..", "..kssSsssSSSSk..", "...kSSSssSSSk...", "....kkSSSSkk....", "......kkkk......", "................"),
    "cobre": ("................", "................", "......kkkk......", "....kkAAsskk....", "...kaOoAssSSk...", "...kAoOsssSSk...", "..kaAsssOosSSk..", "..kAoOssoOSSSk..", "..kAOosssSSOok..", "..kssSsOosSoOk..", "...kSSSoOSSSk...", "....kkSSSSkk....", "......kkkk......", "................"),
    "ferro": ("................", "................", "......kkkk......", "....kkMMmmkk....", "...kmaAMmmMMk...", "...kmAaMmMMMk...", "..kmMMMMaAMMMk..", "..kmaAMMAaMMMk..", "..kmAaMMMMMaAk..", "..kMMMMaAMMAak..", "...kMMMAaMMMk...", "....kkMMMMkk....", "......kkkk......", "................"),
    "gosma": ("................", "................", ".......kk.......", "......kwgk......", ".....kwggGk.....", "....kwgggGGk....", "...kwwgggGGGk...", "...kwggggGGvk...", "..kwggGggGGvvk..", "..kggggGGGGvvk..", "..kgGggGGGvvvk..", "..kgggGGGvvvvk..", "...kGGGGvvvvk...", "....kkkkkkkk....", "................", "................"),
    "cogumelo": ("................", "....kkkkkk......", "..kkrrrRRRkk....", ".krrppRRRRRdk...", ".krrppRRppRdk...", "krrRRRRRppRddk..", "kRRRRRRRRRRddk..", "kRppRRRRRRdddk..", ".kddddddddddk...", "..kkkpppPkkk....", "....kppPPk......", "....kppPPk......", "....kpppPPk.....", "...kppppPPk.....", "....kkkkkk......", "................"),
}


def icone(nome):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, l in enumerate(ICONES[nome]):
        for x, k in enumerate(l):
            if k != ".":
                im.putpixel((x, y), c({"p": "#cf97ff", "P": "#9353ea", "Q": "#ffffff"}.get(k, CORES[k]) if nome == "cajado" else CORES[k]))
    return im


def exportar(monstros, icones):
    os.makedirs(monstros, exist_ok=True); folha_slime().save(f"{monstros}/slime.png"); folha_fungo().save(f"{monstros}/fungo.png"); e_ = esporos(); [e_.crop((i * 96, 0, i * 96 + 96, 72)).save(f"{monstros}/esporos_{i}.png") for i in range(6)]
    Image.new("RGBA", (22, 4), c("#1a1626")).save(f"{monstros}/barra.png"); f_ = Image.new("RGBA", (20, 2), c("#d8483f")); f_.paste(c("#f08a6a"), (0, 0, 20, 1)); f_.save(f"{monstros}/barra_cheia.png")
    for n in ICONES:
        icone(n).save(f"{icones}/icone_{n}.png")


if __name__ == "__main__":
    corrida = Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA"); G = (cortar, voltar, estocar, guarda_ou_conjuro); s = Image.new("RGBA", (8 * 80, 12 * 68), (140, 187, 115, 255)); y = 0
    for g in G:
        for nome in ("south", "east", "north-east"):
            for i in range(8):
                s.alpha_composite(g(nome, i).crop((0, 6, 80, 74)), (i * 80, y))
            y += 68
    s.resize((s.width * 2, s.height * 2), 0).convert("RGB").save(sys.argv[1] + "/luta.png")
    s = Image.new("RGBA", (580, 320), (92, 104, 110, 255)); s.alpha_composite(folha_slime(), (0, 0)); s.alpha_composite(folha_fungo(), (290, 0))
    for i, n in enumerate(ICONES):
        s.alpha_composite(icone(n), (10 + i * 20, 200))
    s.resize((s.width * 2, s.height * 2), 0).convert("RGB").save(sys.argv[1] + "/monstros.png")
