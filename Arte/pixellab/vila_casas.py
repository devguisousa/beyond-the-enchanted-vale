"""Construções de formatos variados e vida do vilarejo, com os mesmos recortes de vila.py."""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import vila as v  # noqa: E402
from vila import CASA, LINHA, MAD, PEDRA, PEDRAS, TELHADOS, b, c, chamine, entrada, fileira, janela, limpar, paredes, pedra, madeira, pintar, predio, reboco, tabuleta, tela, telhado, tom, viga  # noqa: E402

PALHA = [c(x) for x in ("#4f3129", "#80552d", "#a87a3c", "#c99a4e", "#e2be70")]


def porta_simples(cor=None):
    """Batente, porta e degrau, sem frontão. 52x86; a base da parede fica 10 px acima do fim."""
    p = entrada((0, 0, 0), cor).crop((9, 37, 61, 123))
    b.ret(p, 0, 0, 52, 2, LINHA)
    return p


def janelinha():
    """Janela pequena, sem flores."""
    im = tela(20, 22); b.ret(im, 0, 0, 20, 22, LINHA); im.paste(viga(18, True), (1, 1)); im.paste(viga(18, True).crop((0, 0, 18, 4)), (1, 17))
    im.paste(janela().crop((5, 7, 19, 18)), (3, 6)); b.ret(im, 9, 6, 2, 11, MAD[4]); return im


def alicerce(im, x, base, w, sem):
    b.ret(im, x - 1, base - 14, w + 2, 14, LINHA); im.alpha_composite(limpar(fileira(w, PEDRAS[:2], random.Random(sem), False, 14)), (x, base - 14))


def empena(larg, alt_parede, oitao, cor, parede, sem, quebra=None):
    """Casa com o telhado de frente: a parede sobe em triângulo e as telhas aparecem nas bordas.

    quebra: (fração da altura, fração da largura) para telhado de celeiro, com duas inclinações.
    Devolve a imagem e a altura da base.
    """
    aba = 11; w = larg + 2 * aba; base = oitao + alt_parede; im = tela(w, base + 10); meio = w / 2
    q = paredes(parede, larg, base, sem); telhas = telhado(w, w, oitao + 14, TELHADOS[cor], sem)

    def metade(y):                                                  # meia largura do telhado em cada altura
        f = y / (oitao + 8)
        if quebra:
            fy, fx = quebra; f = f / fy * fx if f < fy else fx + (f - fy) / (1 - fy) * (1 - fx)
        return 7 + f * (meio - 7)
    for y in range(base):
        mw = metade(y) if y < oitao + 8 else larg / 2
        for x in range(w):
            d = mw - abs(x - meio + .5)
            if y < oitao + 8:
                if d < 0:
                    continue
                borda = d < 1 or y == 0 or y == oitao + 7
                faixa = d < 15 and not (y < 8 and d >= 15)
                if borda or 14 <= d < 16:
                    im.putpixel((x, y), LINHA)
                elif faixa:
                    p = telhas.getpixel((x, min(telhas.height - 1, y + 9))); im.putpixel((x, y), p if p[3] else LINHA)
                elif 16 <= d < 20:
                    im.putpixel((x, y), MAD[4 if d < 17 else 3 if d < 19 else 1])
                elif aba <= x < aba + larg:
                    p = q.getpixel((x - aba, y)); im.putpixel((x, y), tuple(int(k * (.52 if d < 26 else 1)) for k in p[:3]) + (255,))
            elif aba - 1 <= x <= aba + larg:
                p = q.getpixel((min(larg - 1, max(0, x - aba)), y)); im.putpixel((x, y), LINHA if x in (aba - 1, aba + larg) else p)
    for x in (aba, aba + larg - 6):
        b.ret(im, x - 1, oitao + 8, 8, alt_parede - 8, LINHA); im.paste(viga(alt_parede - 8), (x, oitao + 8))
    for x in range(aba, aba + larg):                                # viga que separa o oitão
        for j in range(8):
            if metade(oitao - 4 + j) - abs(x - meio + .5) > 20 or oitao - 4 + j >= oitao + 8:
                im.putpixel((x, oitao - 4 + j), LINHA if j in (0, 7) else viga(8, True).getpixel(((x * 3) % 8, j - 1)))
    alicerce(im, aba, base, larg, sem)
    return im, base


def por_porta(im, x, base, cor=None):
    im.alpha_composite(porta_simples(cor), (x - 26, base - 76))


def por_janelas(im, base, janelas):
    vid = []
    for x, h in janelas:
        p = (x - 20, base - h); im.alpha_composite(janela(), p); vid.append((p[0] + 5, p[1] + 6, p[0] + 33, p[1] + 24))
    return vid


def por_janelinha(im, x, y):
    im.alpha_composite(janelinha(), (x - 10, y)); return (x - 7, y + 6, x + 7, y + 17)


def chale():
    im, base = empena(132, 78, 84, "verde", "madeira", 61)
    vid = por_janelas(im, base, [(46, 68)]); por_porta(im, 104, base, (72, 104, 130)); vid.append(por_janelinha(im, 77, 46)); return im, vid


def casa_pedra():
    """Frente de pedra, telhado azul, chaminé e hera."""
    corpo, base = empena(150, 88, 86, "azul", "pedra", 87); im = tela(corpo.width, corpo.height)
    im.alpha_composite(chamine(), (122, 10)); im.alpha_composite(corpo)
    vid = por_janelas(im, base, [(42, 68), (130, 68)]); por_porta(im, 86, base, (140, 74, 60)); vid.append(por_janelinha(im, 86, 48))
    h = CASA.crop((8, 112, 36, 199))
    for j in range(h.height):
        for i in range(h.width):
            p = h.getpixel((i, j))
            if p[3] and (p[1] > p[0] + 8 or sum(p[:3]) < 90) and i < 5 + j * .22:
                im.putpixel((im.width - 10 - i, base - h.height + j), p)
    return im, vid


def chale2():
    """Chalé largo, caiado, com anexo de madeira de telhado baixo."""
    ala, base = empena(128, 80, 76, "ocre", "reboco", 85)
    anexo, _ = empena(84, 56, 40, "ocre", "madeira", 86); im = tela(206, ala.height)
    im.alpha_composite(anexo, (100, ala.height - anexo.height)); im.alpha_composite(ala, (0, 0))
    vid = por_janelas(im, base, [(48, 68)]); por_porta(im, 108, base, (96, 130, 108)); vid += [por_janelinha(im, 75, 42), por_janelinha(im, 166, base - 46)]
    return im, vid


def chale_alto():
    im, base = empena(126, 124, 72, "terracota", "misto", 63)
    vid = por_janelas(im, base, [(48, 122), (100, 122), (106, 66)]); por_porta(im, 52, base, (150, 112, 60)); vid.append(por_janelinha(im, 74, 40)); return im, vid


def casa_l():
    """Corpo principal com uma ala de frente."""
    corpo, vid = predio(196, 84, 76, "azul", "reboco", [(168, 68)], 118, 65, (128, 74, 58), 156)
    ala, base = empena(88, 84, 62, "azul", "pedra", 66)
    im = tela(corpo.width, corpo.height); im.alpha_composite(corpo); dy = corpo.height - ala.height; im.alpha_composite(ala, (0, dy))
    vid += por_janelas(im, corpo.height - 10, [(55, 66)]); vid.append(por_janelinha(im, 55, dy + 34)); return im, vid


def sobrado():
    im, vid = predio(150, 176, 74, "vinho", "misto", [(26, 116), (124, 116), (26, 164), (75, 164), (124, 164)], 75, 67, (76, 112, 86), 112)
    return im, vid


def estalagem():
    """Dois andares, sacada, águas-furtadas e placa de caneca."""
    im, vid = predio(270, 138, 92, "terracota", "misto", [(40, 66), (90, 66), (182, 66), (232, 66), (40, 126), (90, 126), (182, 126), (232, 126)], 136, 68, (134, 62, 50), 214, ("caneca", "#80552d"))
    base = im.height - 10; y = base - 82                             # sacada entre os andares
    for x0, w in ((14, 88), (188, 88)):
        b.ret(im, x0, y - 2, w, 20, LINHA)
        for x in range(x0 + 2, x0 + w - 4, 7):
            b.ret(im, x, y, 4, 11, MAD[3]); b.ret(im, x, y, 1, 11, MAD[5])
        im.paste(viga(w - 2, True).crop((0, 0, w - 2, 4)), (x0 + 1, y - 1)); im.paste(viga(w - 2, True), (x0 + 1, y + 11))
        for x in (x0 + 6, x0 + w - 14):
            for k in range(6):
                b.ret(im, x + 1 + k // 2, y + 18 + k, 5 - k // 2, 1, MAD[2 if k % 2 else 3])
    frontao = entrada(TELHADOS["terracota"]).crop((0, 0, 71, 36))
    for x in (56, 160):
        im.alpha_composite(frontao, (x, 56)); im.alpha_composite(janelinha(), (x + 25, 70)); vid.append((x + 28, 76, x + 42, 87))
    return im, vid


def cabana():
    """Paredes caiadas, telhado de palha grosso e hera."""
    larg, alt, tel = 136, 66, 80; w = larg + 28; base = tel + alt - 10; im = tela(w, base + 10); r = random.Random(71)
    b.ret(im, 13, tel - 14, larg + 2, base - tel + 14, LINHA); im.paste(reboco(larg, alt + 4, 72), (14, base - alt - 4))
    for x in (14, 14 + larg - 6):
        b.ret(im, x - 1, tel - 10, 8, base - tel + 10, LINHA); im.paste(viga(base - tel + 10), (x, tel - 10))
    alicerce(im, 14, base, larg, 73)
    vid = por_janelas(im, base, [(48, 62)]); por_porta(im, 108, base, (92, 116, 78))
    n = m.base.ruido(71, 4)
    fios = {}
    for x in range(w):                                              # cada coluna é um feixe, com tom próprio
        u = abs(x - w / 2 + .5) / (w / 2); topo = round(3 + 40 * u ** 3.4 + (n(x, 3) - .5) * 5); fim = round(tel - 2 - 16 * u ** 9 + (x * 7 % 5) - 2)
        if u > .985:
            continue
        tomb = r.choice((2, 2, 3, 3, 3, 4)) - (1 if x > w * .68 else 0)
        for y in range(topo, fim):
            k = tomb
            camada = (y - round(9 * u * u) + round((n(x * 1.6, 40) - .5) * 9) + x * 3 % 4) % 19      # camadas de palha sobrepostas
            if camada < 2:
                k = 0 if camada == 0 else 1
            elif camada < 6:
                k -= 1
            if (x * 5 + y * 3) % 17 == 0:
                k += 1
            fios[(x, y)] = PALHA[max(0, min(4, k))]
        fios[(x, topo)] = LINHA; fios[(x, fim)] = LINHA
    for (x, y) in [q for q in fios if (q[0] - 1, q[1]) not in fios or (q[0] + 1, q[1]) not in fios]:
        fios[(x, y)] = LINHA
    for (x, y), k in fios.items():
        im.putpixel((x, y), k)
    for x in range(26, w - 26):                                     # cumeeira amarrada
        y0 = min(y for (a, y) in fios if a == x)
        for j in range(7):
            im.putpixel((x, y0 + j), LINHA if j in (0, 6) else PALHA[4 if j < 3 else 3 if (x + j) % 8 > 1 else 1])
    h = CASA.crop((8, 112, 36, 199))                                 # hera subindo pelo canto
    for j in range(h.height):
        for i in range(h.width):
            p = h.getpixel((i, j)); y = base - h.height + j
            if p[3] and j > 22 + i * .8 and (p[1] > p[0] + 8 or sum(p[:3]) < 90) and i < 24 - max(0, 60 - j) * .2:
                im.putpixel((8 + i, y), p)
    return im, vid


def celeiro():
    im, base = empena(176, 78, 92, "ardosia", "celeiro", 74, (.42, .62)); meio = im.width // 2
    b.ret(im, meio - 37, base - 72, 74, 72, LINHA)                   # porta dupla com travas em X
    for x0 in (meio - 35, meio + 1):
        im.paste(tom(paredes("celeiro", 34, 68, 75), .82), (x0, base - 69)); q = c("#d9cba9"); s = c("#a8967a")
        b.ret(im, x0, base - 69, 34, 4, q); b.ret(im, x0, base - 5, 34, 4, s); b.ret(im, x0, base - 69, 4, 68, q); b.ret(im, x0 + 30, base - 69, 4, 68, s); b.ret(im, x0, base - 38, 34, 4, q)
        for k in range(28):
            for x, y in ((x0 + 3 + k, base - 65 + k), (x0 + 30 - k, base - 34 + k)):
                b.ret(im, x, y, 3, 2, q if k % 7 else s)
    b.ret(im, meio - 12, 44, 24, 26, LINHA); b.ret(im, meio - 10, 46, 20, 22, c("#1d1220"))     # porta do feno
    for i in range(20):
        b.ret(im, meio - 10 + i, 60 - (i * 7 % 5), 1, 8 + (i * 7 % 5), PALHA[2 + i % 3])
    im.paste(viga(22, True).crop((0, 0, 22, 3)), (meio - 11, 68))
    return im, []


def moinho():
    """Torre de pedra que afina para cima, com cobertura em cone. As pás são outra imagem, animada."""
    w, alt = 104, 218; base = alt - 10; im = tela(w, alt); p = limpar(pedra(w, 170, 76))
    for y in range(42, base):
        f = (y - 42) / (base - 42); mw = 31 + 13 * f
        for x in range(w):
            d = mw - abs(x - w / 2 + .5)
            if d < 0:
                continue
            u = (x - w / 2) / mw; k = 1.12 if -.7 < u < -.25 else .62 if u > .72 else .8 if u > .4 or u < -.88 else 1
            q = p.getpixel((x, y - 42)); im.putpixel((x, y), LINHA if d < 1 else tuple(min(255, int(a * k)) for a in q[:3]) + (255,))
    t = telhado(w, w, 60, TELHADOS["vinho"], 77)
    for y in range(52):
        mw = 5 + 40 * (y / 51) ** .9
        for x in range(w):
            d = mw - abs(x - w / 2 + .5)
            if d >= 0:
                q = t.getpixel((x, min(59, y + 8))); im.putpixel((x, y), LINHA if d < 1 or y in (0, 51) or not q[3] else q)
    b.ret(im, w // 2 - 6, 60, 12, 12, LINHA); b.ret(im, w // 2 - 4, 62, 8, 8, MAD[3])
    por_porta(im, w // 2, base, (104, 70, 48)); return im, [por_janelinha(im, w // 2, 100)]


def pas():
    """Seis quadros das pás, em um giro de 90 graus. 144x144 cada."""
    o = tela(144 * 6, 144)
    for k in range(6):
        im = tela(144, 144); px = {}
        for a in range(4):
            t = math.radians(a * 90 + k * 15); dx, dy = math.cos(t), math.sin(t); nx, ny = -dy, dx
            for i in range(0, 260):
                s = i / 4
                for j in range(-6, 60):
                    z = j / 4; x, y = 72 + dx * s + nx * z, 72 + dy * s + ny * z
                    if s > 64:
                        continue
                    haste = -1.2 <= z <= 1.2; pano = s > 16 and 1.2 < z < 13
                    if haste:
                        px[(int(x), int(y))] = MAD[4] if z < 0 else MAD[2]
                    elif pano:
                        grade = (s % 12) < 1.4 or z > 11.8 or s > 62.5 or s < 17.4
                        px.setdefault((int(x), int(y)), MAD[3] if grade else c("#e2d2ad") if (int(s) // 6 + int(z) // 4) % 3 else c("#c9b48c"))
        for (x, y) in list(px):
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + i, y + j) not in px and 0 <= x + i < 144 and 0 <= y + j < 144:
                    im.putpixel((x + i, y + j), LINHA)
        for q, cor in px.items():
            im.putpixel(q, cor)
        b.ret(im, 67, 67, 10, 10, LINHA); b.ret(im, 68, 68, 8, 8, MAD[4]); b.ret(im, 70, 70, 4, 4, MAD[1]); o.paste(im, (k * 144, 0))
    return o


def carpintaria():
    """Metade casa, metade oficina aberta, com bancada, ferramentas e toras."""
    im, vid = predio(214, 84, 82, "ardosia", "madeira", [(152, 68)], 194 - 88, 78, (92, 92, 108), 176, ("serrote", "#504650"))
    base = im.height - 10; x0 = 12; b.ret(im, x0, base - 74, 62, 74, LINHA); b.ret(im, x0 + 2, base - 70, 58, 70, c("#1d1220"))
    f = tom(madeira(58, 44, 79), .42); im.paste(f, (x0 + 2, base - 68))
    im.paste(viga(62, True), (x0, base - 74)); im.paste(viga(68), (x0, base - 68)); im.paste(viga(68), (x0 + 56, base - 68))
    for x, h in ((22, 16), (32, 12), (42, 18), (50, 13)):                # ferramentas na parede
        b.ret(im, x0 + x - 1, base - 63, 4, h + 1, LINHA); b.ret(im, x0 + x, base - 62, 2, h - 5, MAD[4]); b.ret(im, x0 + x - 1, base - 62 + h - 6, 5, 5, PEDRA[3]); b.ret(im, x0 + x - 1, base - 62 + h - 6, 5, 1, PEDRA[4])
    b.ret(im, x0 + 7, base - 31, 48, 9, LINHA); im.paste(tom(viga(46, True), 1.15), (x0 + 8, base - 30))
    for x in (x0 + 10, x0 + 46):
        b.ret(im, x, base - 23, 6, 19, LINHA); b.ret(im, x + 1, base - 23, 4, 18, MAD[3])
    b.ret(im, x0 + 20, base - 36, 18, 6, LINHA); b.ret(im, x0 + 21, base - 35, 16, 4, PALHA[3]); b.ret(im, x0 + 21, base - 35, 16, 1, PALHA[4])
    b.ret(im, x0 + 2, base - 5, 58, 4, PALHA[1])
    for i in range(18):
        b.ret(im, x0 + 6 + (i * 13) % 50, base - 6 + i % 4, 3, 1, PALHA[3 + i % 2])
    return im, vid


# ------------------------------------------------------------------ objetos
def toras():
    im = tela(64, 40)
    for y, xs in ((26, (0, 16, 32, 48)), (13, (8, 24, 40)), (0, (16, 32))):
        for x in xs:
            for j in range(14):
                for i in range(16):
                    d = math.hypot(i - 7.5, j - 6.5)
                    if d < 7.6:
                        im.putpixel((x + i, y + j), LINHA if d > 6.4 else MAD[1] if d > 5.2 else PALHA[3] if int(d) % 2 else PALHA[2])
            b.ponto(im, x + 7, y + 6, MAD[2])
    return im


def feno():
    im = tela(44, 36); r = random.Random(81)
    for y in range(36):
        for x in range(44):
            d = ((x - 21.5) / 21.5) ** 2 + ((y - 20) / 17) ** 2 if y < 20 else ((x - 21.5) / 21.5) ** 2 + max(0, (y - 32) / 4) ** 2
            if d < 1:
                im.putpixel((x, y), PALHA[max(1, min(4, 3 + (x < 16) - (y > 26) - (x > 34) + r.choice((-1, 0, 0, 0))))])
    for _ in range(46):
        x, y = r.randrange(4, 38), r.randrange(6, 32)
        for i in range(r.randrange(3, 7)):
            if im.getpixel((min(43, x + i // 2), min(35, y + i)))[3]:
                im.putpixel((min(43, x + i // 2), min(35, y + i)), PALHA[r.choice((1, 2, 4))])
    return b.contornar(im, LINHA)


def carroca():
    im = tela(76, 46); b.ret(im, 2, 12, 56, 18, LINHA); im.paste(tom(madeira(54, 16, 82), 1.05), (3, 13)); f = feno().crop((2, 0, 42, 16)); im.alpha_composite(f, (10, 0))
    im.paste(tom(viga(54, True), 1.1).crop((0, 0, 54, 4)), (3, 13)); b.ret(im, 57, 23, 19, 5, LINHA); b.ret(im, 57, 24, 18, 3, MAD[4])
    for y in range(25):
        for x in range(25):
            d = math.hypot(x - 12, y - 12)
            if d < 12.4:
                raio = min(abs(x - 12), abs(y - 12), abs(abs(x - 12) - abs(y - 12))) < 1.2
                if d > 8 or raio or d < 3:
                    im.putpixel((16 + x, 20 + y), LINHA if d > 11.3 or 8 < d < 8.9 else MAD[4] if x + y < 22 else MAD[3])
    return im


def varal():
    im = tela(96, 58)
    for x in (2, 88):
        b.ret(im, x - 1, 2, 8, 56, LINHA); im.paste(viga(54), (x, 3))
    for x in range(8, 88):
        b.ponto(im, x, round(8 + 4 * math.sin((x - 8) / 80 * math.pi)), c("#d9cba9"))
    for x, w, h, k in ((12, 22, 30, ("#efe3c2", "#d9cba9", "#a8967a")), (37, 14, 20, ("#4f8296", "#33586c", "#24405a")), (54, 10, 15, ("#d98a8a", "#b0604a", "#8a4338")), (67, 18, 26, ("#efe3c2", "#d9cba9", "#a8967a"))):
        y = 10; b.ret(im, x - 1, y, w + 2, h + 1, LINHA); b.ret(im, x, y, w, h, c(k[1]))
        for i in range(w):
            q = (i * 5 // 3) % 7; b.ret(im, x + i, y, 1, h, c(k[0] if q < 2 else k[2] if q == 5 else k[1]))
        b.ret(im, x, y + h - 2, w, 2, c(k[2]))
        if w == 10:                                                 # vestidinho: cintura fina
            for j in range(4, 8):
                for i in (0, 1, 8, 9):
                    im.putpixel((x + i, y + j), LINHA if i in (1, 8) else (0, 0, 0, 0))
                im.putpixel((x - 1, y + j), (0, 0, 0, 0)); im.putpixel((x + 10, y + j), (0, 0, 0, 0))
        b.ret(im, x + 2, y - 2, 2, 4, MAD[5]); b.ret(im, x + w - 4, y - 2, 2, 4, MAD[5])
    return im


def balanco():
    im = tela(60, 72)
    for x in (3, 51):
        b.ret(im, x - 1, 4, 8, 68, LINHA); im.paste(viga(66), (x, 5))
    b.ret(im, 0, 2, 60, 8, LINHA); im.paste(viga(58, True), (1, 3))
    for x in (21, 37):
        b.ret(im, x, 9, 2, 42, c("#a8967a")); b.ret(im, x, 9, 1, 42, c("#d9cba9"))
    b.ret(im, 17, 50, 26, 6, LINHA); im.paste(tom(viga(24, True), 1.1).crop((0, 0, 24, 4)), (18, 51))
    return im


def quadro():
    im = tela(60, 62)
    for x in (4, 50):
        b.ret(im, x - 1, 12, 8, 50, LINHA); im.paste(viga(48), (x, 13))
    b.ret(im, 1, 14, 58, 32, LINHA); im.paste(tom(madeira(56, 30, 83), 1.08, .7), (2, 15)); t = telhado(60, 50, 14, TELHADOS["terracota"], 84); im.alpha_composite(t, (0, 0)); b.ret(im, 1, 13, 58, 2, LINHA)
    for x, y, w, h in ((6, 18, 14, 17), (23, 20, 12, 13), (39, 18, 14, 20)):
        b.ret(im, x - 1, y - 1, w + 2, h + 2, LINHA); b.ret(im, x, y, w, h, c("#d9cba9")); b.ret(im, x, y + h - 2, w, 2, c("#a8967a")); b.ret(im, x + w // 2 - 1, y, 2, 2, c("#b8482f"))
        for j in range(4, h - 3, 3):
            b.ret(im, x + 2, y + j, w - 4 - (j * 5) % 4, 1, c("#7d6a68"))
    return im


def espantalho():
    im = tela(48, 64); b.ret(im, 21, 22, 6, 42, LINHA); b.ret(im, 22, 22, 4, 41, MAD[3]); b.ret(im, 3, 27, 42, 6, LINHA); b.ret(im, 4, 28, 40, 4, MAD[4])
    b.ret(im, 11, 24, 26, 22, LINHA); v.b.ret(im, 12, 25, 24, 20, c("#8a4338"))
    for i in range(24):
        q = (i * 5) % 7; b.ret(im, 12 + i, 25, 1, 20 - (i * 3 % 4), c("#b0604a" if q < 2 else "#5e2f33" if q == 4 else "#8a4338"))
    for x in (4, 7, 38, 41, 14, 20, 28, 33):
        b.ret(im, x, 30 if x < 10 or x > 36 else 43, 2, 6, PALHA[3 + x % 2])
    for y in range(8, 24):
        for x in range(15, 33):
            d = math.hypot((x - 23.5) / 8, (y - 15.5) / 8)
            if d < 1.05:
                im.putpixel((x, y), LINHA if d > .92 else PALHA[4 if x < 21 else 3 if x < 28 else 2])
    b.ret(im, 19, 14, 2, 3, LINHA); b.ret(im, 26, 14, 2, 3, LINHA)
    for x, y in ((18, 18), (19, 19), (20, 20), (21, 20), (22, 20), (23, 20), (24, 20), (25, 20), (26, 20), (27, 19), (28, 18)):
        b.ponto(im, x, y, c("#b8482f"))
    b.ret(im, 11, 8, 26, 4, LINHA); b.ret(im, 12, 9, 24, 2, PALHA[2]); b.ret(im, 16, 1, 16, 8, LINHA); b.ret(im, 17, 2, 14, 7, PALHA[3]); b.ret(im, 17, 2, 5, 7, PALHA[4]); b.ret(im, 17, 7, 14, 2, c("#33586c"))
    return im


def plantio(planta, sem):
    """Três leiras cheias de plantas maduras. 128x66."""
    im = tela(128, 72); solo = Image.open(f"{m.SAIDA}/horta/canteiro_molhado.png").convert("RGBA"); pl = Image.open(f"{m.SAIDA}/horta/{planta}.png").convert("RGBA"); q = pl.width // 4; r = random.Random(sem)
    for j in range(3):
        for i in range(4):
            im.alpha_composite(solo, (i * 32, 8 + j * 21))
        for i in range(8):
            k = 3 if r.random() < .75 else 2; im.alpha_composite(pl.crop((k * q, 0, k * q + q, pl.height)), (i * 16, max(0, 8 + j * 21 + solo.height // 2 + 2 - pl.height)))
    return im


def lago():
    """Quatro quadros de um lago pequeno, com margem de pedras e reflexos que andam. 176x104 cada."""
    n, o = m.base.ruido(91, 14), tela(176 * 4, 104); agua = [c(x) for x in ("#24405a", "#2f5a72", "#3f7690", "#69a4b4")]; pedras = [(140, 187, 145, 191), (161, 186, 172, 191), (176, 186, 187, 191), (143, 193, 153, 198), (155, 192, 166, 198)]
    for k in range(4):
        im = tela(176, 104)
        def d(x, y):
            return ((x - 88) / 78) ** 2 + ((y - 52) / 42) ** 2 + (n(x, y) - .5) * .3
        for y in range(104):
            for x in range(176):
                e = d(x, y)
                if e < 1:
                    s = .5 * math.sin(x / 9 + y / 3 + k * math.pi / 2) + .5 * math.sin(y / 2.4 - x / 21 - k * math.pi / 2)
                    im.putpixel((x, y), LINHA if e > .965 else agua[0] if e > .84 or d(x, y - 7) > 1 else agua[3] if s > .86 and e < .7 else agua[2] if s > .5 and e < .76 else agua[1])
        r = random.Random(92)
        for a in range(0, 360, 9):
            t = math.radians(a); f = next((q / 100 for q in range(130, 60, -1) if d(88 + 78 * q / 100 * math.cos(t), 52 + 42 * q / 100 * math.sin(t)) < 1), 1)
            q = tom(limpar(CASA.crop(r.choice(pedras))), r.choice((.95, 1.08))); x, y = int(88 + 78 * f * math.cos(t) - q.width / 2), int(52 + 42 * f * math.sin(t) - q.height / 2)
            if r.random() < .86:
                x, y = max(1, min(174 - q.width, x)), max(1, min(102 - q.height, y)); b.ret(im, x - 1, y - 1, q.width + 2, q.height + 2, LINHA); im.paste(q, (x, y))
        for x, y, w in ((58, 40, 11), (70, 48, 8), (112, 64, 12), (104, 32, 9)):                 # vitórias-régias
            for j in range(w // 2):
                l = round(w / 2 * math.sqrt(max(0, 1 - ((j - w / 4 + .5) / (w / 4)) ** 2))); b.ret(im, x - l, y + j, 2 * l, 1, c("#4d8a3c" if j < w // 4 else "#2f6a40"))
            b.ret(im, x, y, 2, 2, agua[1])
        b.ret(im, 57, 37, 4, 3, c("#d98a8a")); b.ret(im, 58, 36, 2, 2, c("#efe3c2")); o.paste(im, (k * 176, 0))
    return o


def fumaca():
    """Oito quadros de fumaça de chaminé, em bolas de borda dura. 32x56 cada."""
    o = tela(32 * 8, 56); cores = [(226, 222, 214), (198, 196, 196), (168, 168, 176)]
    for k in range(8):
        im = tela(32, 56)
        for p in range(4):
            f = ((k / 8) + p / 4) % 1; y = 52 - f * 46; x = 12 + 5 * math.sin(f * 4 + 1) + f * 8; raio = 2.2 + f * 4.4; alfa = int(200 * (1 - f) ** .8)
            for j in range(-8, 9):
                for i in range(-8, 9):
                    if i * i + j * j < raio * raio and 0 <= x + i < 32 and 0 <= y + j < 56:
                        im.putpixel((int(x + i), int(y + j)), cores[0 if i + j < -raio * .4 else 1 if i + j < raio * .7 else 2] + (alfa,))
        o.paste(im, (k * 32, 0))
    return o


GALINHA = (  # W claro, w sombra, R crista, Y bico e pés, K contorno, . vazio
    ("....KK......", "...KRRK.....", "...KWWK.....", "..YWKWK..KK.", "...KWWWKKWWK", "...KWWWWWWWK", "...KWwWWWwK.", "....KwwwwK..", ".....KKKK...", ".....Y.Y....", "....YY.YY..."),
    ("....KK......", "...KRRK.....", "...KWWK.....", "..YWKWK..KK.", "...KWWWKKWWK", "...KWWWWWWWK", "...KWwWWWwK.", "....KwwwwK..", ".....KKKK...", "....Y...Y...", "...YY...YY.."),
    ("............", "............", ".........KK.", "...KKKKKKWWK", "..KWWWWWWWWK", ".KRWWWWWWWK.", ".KWKWwWWwK..", "..YWKwwwK...", "..Y.KKKK....", ".....Y.Y....", "....YY.YY..."),
)


def galinhas():
    """Três quadros (parada, passo, ciscando) de duas galinhas, uma por linha. 16x14 cada."""
    o = tela(48, 28)
    for l, (claro, som) in enumerate((("#efe3c2", "#c9b48c"), ("#b0643c", "#80402c"))):
        pal = {"W": c(claro), "w": c(som), "R": c("#b8302c"), "Y": c("#e0a03c"), "K": LINHA}
        for q, des in enumerate(GALINHA):
            for j, lin in enumerate(des):
                for i, k in enumerate(lin):
                    if k != ".":
                        o.putpixel((q * 16 + 2 + i, l * 14 + 2 + j), pal[k])
    return o


PREDIOS = {**v.PREDIOS, "estalagem": estalagem, "sobrado": sobrado, "casa_pedra": casa_pedra, "chale": chale, "chale2": chale2, "chale_alto": chale_alto, "casa_l": casa_l, "cabana": cabana, "celeiro": celeiro, "moinho": moinho, "carpintaria": carpintaria}
OBJETOS = {**v.OBJETOS, "toras": toras, "feno": feno, "carroca": carroca, "varal": varal, "balanco": balanco, "quadro": quadro, "espantalho": espantalho,
           "plantio1": lambda: plantio("planta_cenoura", 1), "plantio2": lambda: plantio("planta_couve", 2)}
ANIMADOS = {"pas": (pas, 144), "lago": (lago, 176), "fumaca": (fumaca, 32), "galinhas": (galinhas, 16)}
# largura da parede, porta e janela (distância ao centro; sem porta = None) e boca da chaminé (centro, altura acima da base da imagem)
DADOS = {"biblioteca": (214, 0, -71, None), "loja": (182, 3, -55, None), "ferraria": (188, 4, -56, (55, 199)), "clinica": (186, 1, -57, (-63, 197)), "moradia1": (168, -26, 50, (45, 189)), "moradia2": (164, 28, -50, (-58, 191)),
         "estalagem": (270, 1, -95, (86, 255)), "sobrado": (150, 0, -49, (43, 281)), "casa_pedra": (150, 0, -44, (51, 174)), "chale": (132, 27, -31, None), "chale2": (180, 5, -55, None), "chale_alto": (126, -22, 32, None), "casa_l": (196, 20, 70, (64, 191)),
         "cabana": (136, 26, -34, None), "celeiro": (176, 0, None, None), "moinho": (84, 0, None, None), "carpintaria": (214, -1, 45, (84, 197))}


def exportar(pasta):
    v.exportar(pasta, PREDIOS, OBJETOS)
    for n, (f, w) in ANIMADOS.items():                              # um arquivo por quadro
        im = f(); alt = im.height // (2 if n == "galinhas" else 1)
        for l in range(im.height // alt):
            for k in range(im.width // w):
                im.crop((k * w, l * alt, k * w + w, l * alt + alt)).save(f"{pasta}/{n}{'_' + str(l) if n == 'galinhas' else ''}_{k}.png")
        im.save(f"{m.SAIDA}/vila/{n}.png")


if __name__ == "__main__":
    pasta = f"{m.SAIDA}/vila"; exportar(pasta)
    s = Image.new("RGBA", (1060, 800), (140, 187, 115, 255)); x, y = 8, 290
    for n in list(PREDIOS)[6:]:
        im = Image.open(f"{pasta}/{n}.png"); print(n, im.size, end=" ")
        if x + im.width > 1050:
            x, y = 8, 520
        s.alpha_composite(im, (x, y - im.height)); x += im.width + 12
        if n == "moinho":
            s.alpha_composite(Image.open(f"{pasta}/pas.png").crop((144, 0, 288, 144)), (x - im.width - 12 - 20, y - im.height - 6))
            x += 22
    x = 8
    for n in list(OBJETOS)[8:]:
        im = Image.open(f"{pasta}/{n}.png"); s.alpha_composite(im, (x, 610 - im.height)); x += im.width + 12
    s.alpha_composite(Image.open(f"{pasta}/lago.png").crop((0, 0, 352, 104)), (8, 630)); s.alpha_composite(Image.open(f"{pasta}/galinhas.png"), (380, 640)); s.alpha_composite(Image.open(f"{pasta}/fumaca.png"), (450, 640))
    s.alpha_composite(Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((0, 0, 80, 80)), (740, 640))
    s.resize((2120, 1600), 0).convert("RGB").save(sys.argv[1])
