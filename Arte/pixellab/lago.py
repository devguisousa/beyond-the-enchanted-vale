"""As coisas que só existem no Lago Fundo: a vila sobre estacas, o rancho das redes, a casa de barcos e o que ficou amarrado no cais.

Mesmo traço de ruinas.py. FICHAS entra na lista de lá, com as mesmas colunas: desenho, quadros, colisões, onde cobre o herói e luz.
"""
import math
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import agua  # noqa: E402
import objetos_vila as ov  # noqa: E402
import ruinas as ru  # noqa: E402
import vila as v  # noqa: E402
import vila_casas as vc  # noqa: E402
from ruinas import BREU, CORDA, FERRO, LINHA, MUSGO, PALHA, PANO, PAU, PEDRA, VELHO, b, c, contorno, elipse, pau, pt, tela  # noqa: E402

CASCA = [c(x) for x in ("#a08c78", "#7c6a5e", "#5c4e4c", "#433a40", "#2c2630")]
FOLHA = [c(x) for x in ("#b4c98c", "#8fae74", "#6b8e64", "#4b6e58", "#33504c")]
LODO = [c(x) for x in ("#8f8468", "#746a58", "#5a524c", "#443e42")]
PINTURA = {"azul": [c(x) for x in ("#7f9db0", "#5d7c94", "#445d76", "#33455c")], "verde": [c(x) for x in ("#8fae94", "#6a8c78", "#4f6c62", "#3a504e")], "vermelho": [c(x) for x in ("#b87a68", "#965a52", "#734244", "#523138")]}
MALHA = [c(x) for x in ("#cdbf9c", "#a3947a", "#77695e")]


# ------------------------------------------------------------------ pedaços que se repetem
def rede(im, x0, x1, topo, fundo, sem, dobra=5):
    """Rede pendurada: a corda de cima faz barriga, a malha é em losango e a barra tem boias de cortiça."""
    r = random.Random(sem); n = b.ruido(sem, 9); w = x1 - x0; cima = lambda x: topo + dobra * math.sin((x - x0) / w * math.pi); baixo = lambda x: fundo + 5 * math.sin((x - x0) / w * 7 + sem) + (n(x, 3) - .5) * 9
    for x in range(int(x0), int(x1) + 1):
        for y in range(int(cima(x)), int(baixo(x)) + 1):
            u, z = (x + y) % 7, (x - y) % 7
            if u == 0 or z == 0:
                pt(im, x, y, MALHA[0 if u == z else 1 if n(x, y) > .42 else 2])
        for j, k in ((0, CORDA[0]), (1, CORDA[-1])):
            pt(im, x, int(cima(x)) + j, k)
    for i in range(int(w // 13)):
        x = x0 + 6 + i * 13 + r.randrange(3); y = int(baixo(x)); b.ret(im, int(x) - 2, y - 1, 5, 4, LINHA); b.ret(im, int(x) - 1, y, 3, 2, c("#d09a64"))


def janela_escura(im, x, y, w=26, h=24):
    """Janela inteira e fechada, com cortina: ninguém quebrou nada, só foram embora."""
    b.ret(im, x - 3, y - 3, w + 6, h + 6, LINHA); b.ret(im, x - 2, y - 2, w + 4, h + 4, PAU[2]); b.ret(im, x - 2, y - 2, w + 4, 1, PAU[0]); b.ret(im, x, y, w, h, c("#27324a"))
    for i in range(w):
        q = 7 + 3 * math.sin(i / 3.2); lado = i < 7 or i > w - 8
        for j in range(h if lado else int(q) - 2):
            pt(im, x + i, y + j, PANO[1 if (i + (j > 12)) % 4 else 2])
    b.ret(im, x + w // 2 - 1, y, 2, h, PAU[2]); b.ret(im, x, y + h // 2, w, 2, PAU[2]); pt(im, x + 9, y + h // 2 + 5, c("#5d7391")); pt(im, x + 10, y + h // 2 + 4, c("#5d7391"))


def remo(t, x0, y0, x1, y1, sem):
    pau(t, x0, y0, x1, y1, 4, PAU, sem); d = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / d, (y1 - y0) / d
    for i in range(20):
        g = 5 * math.sin(min(1, (i + 3) / 9) * math.pi / 2); x, y = x1 - ux * (i - 3), y1 - uy * (i - 3)
        for j in range(-int(g), int(g) + 1):
            pt(t, x - uy * j, y + ux * j, PAU[0 if j < -1 else 1 if j < 3 else 2])


def estacas(casa, base, alto, porta, sem, passos=3):
    """Ergue a casa em cima de estacas, com breu e água parada embaixo e uma escadinha na porta."""
    w = casa.width; im = tela(w + 8, base + alto + 8); novo = base + alto; t = tela(im.width, im.height); r = random.Random(sem)
    b.ret(im, 14, base - 4, w - 20, alto, BREU)
    for x in range(16, w - 6):
        if r.random() < .5:
            pt(im, x, novo - 6 + r.randrange(4), c("#2b4a5c"))
    for i in range(5):
        x = 15 + i * (w - 26) / 4 + 3; pau(t, x, novo - (0 if i % 2 else 3), x, base - 8, 8, VELHO, sem + i)
    pau(t, 18, novo - 6, 18 + (w - 26) / 4, base, 4, VELHO, sem + 8); pau(t, w - 6, novo - 6, w - 6 - (w - 26) / 4, base, 4, VELHO, sem + 9); im.alpha_composite(contorno(t)); im.alpha_composite(casa, (4, 0)); t = tela(im.width, im.height)
    pau(t, 8, base - 1, w, base - 1, 9, PAU, sem + 10); im.alpha_composite(contorno(t)); t = tela(im.width, im.height)
    for i in range(passos):
        y = base + 4 + i * (alto - 3) / (passos - 1); pau(t, porta + 4 - 17 - i, y, porta + 4 + 17 + i, y, 6, PAU, sem + 20 + i)
    im.alpha_composite(contorno(t))
    for y in range(novo - 9, novo + 2):                                         # a marca da água nas estacas
        for x in range(im.width):
            if im.getpixel((x, y))[3] and (x * 3 + y * 5) % 7 < 3 and sum(im.getpixel((x, y))[:3]) > 190:
                im.putpixel((x, y), MUSGO[1 if (x + y) % 2 else 2])
    return im, novo


# ------------------------------------------------------------------ a vila
def casa_estaca(q):
    """As três casas que abrem são parentes, mas cada uma tem o seu jeito."""
    cor, parede, w, alto, oitao, porta, tinta = (("ardosia", "madeira", 128, 74, 74, 104, (88, 122, 140)), ("ocre", "madeira", 112, 70, 82, 36, (108, 132, 104)), ("azul", "reboco", 140, 76, 70, 112, (150, 104, 74)))[q]
    casa, base = vc.empena(w, alto, oitao, cor, parede, 301 + q); casa = ru.desbotar(casa, .34, .92); vc.por_porta(casa, porta, base, tinta); jx = (36, 74, 34)[q]; janela_escura(casa, jx, base - 58); im, novo = estacas(casa, base, 26, porta, 310 + q * 30); t = tela(im.width, im.height)
    if q == 0:                                                                  # remos encostados
        remo(t, 80, novo - 4, 86, base - 52, 341); remo(t, 74, novo - 2, 74, base - 46, 342); im.alpha_composite(contorno(t))
    elif q == 1:                                                                # rede no oitão
        rede(im, 28, 104, base - 82, base - 62, 343, 6)
    else:                                                                       # boias na parede
        for i, k in enumerate(("#c86a58", "#e0d4bc", "#c86a58")):
            x, y = 76 + i * 9, base - 44 + i % 2 * 8; b.ret(t, x, y - 12, 1, 9, CORDA[0]); elipse(t, x, y, 4.4, 5.6, lambda u, z, e, k=k, x=x, y=y: tuple(int(g * (1 if u + z < x + y + 2 else .74)) for g in c(k)[:3]) + (255,))
        im.alpha_composite(contorno(t))
    return ru.musgo(im, 350 + q, .22), novo


def casa_fechada():
    """Casa da vila que não abre: tábua na porta, sem pressa e bem pregada."""
    casa, base = vc.empena(120, 72, 78, "verde", "madeira", 361); casa = ru.desbotar(casa, .48, .84); vc.por_porta(casa, 98, base, (96, 88, 84)); ru.tapar(casa, 34, base - 62, 362); t = tela(casa.width, casa.height)
    pau(t, 80, base - 46, 118, base - 34, 7, VELHO, 363); pau(t, 81, base - 20, 117, base - 28, 7, VELHO, 364); casa.alpha_composite(contorno(t)); im, novo = estacas(casa, base, 24, 98, 365); return ru.musgo(im, 366, .36), novo


def casa_ponta():
    """A casa afastada das outras. Alguém ficou muito tempo sentado no degrau da frente: a pedra afundou no meio."""
    casa, base = vc.empena(124, 78, 92, "vinho", "reboco", 371); casa = ru.desbotar(casa, .30, .90); vc.por_porta(casa, 73, base, (126, 78, 70)); janela_escura(casa, 24, base - 60, 24, 22); janela_escura(casa, 100, base - 60, 24, 22); im = tela(casa.width + 8, casa.height + 14); im.alpha_composite(casa, (4, 0)); novo = base + 12; t = tela(im.width, im.height)
    for x in range(77 - 30, 77 + 31):
        d = abs(x - 77) / 30; fundo = 5 * math.exp(-((x - 72) / 9) ** 2)         # gasto um pouco para o lado, onde a pessoa sentava
        for y in range(int(base - 2 + fundo), base + 13):
            pt(t, x, y, PEDRA[0 if y < base + 1 + fundo else 1 if d < .8 else 2])
    for x in range(66, 79):
        pt(t, x, base + 4, PEDRA[2])
    im.alpha_composite(contorno(t)); return ru.musgo(im, 373, .20), novo


# ------------------------------------------------------------------ o rancho do Otávio e o porto
def rancho():
    """Telhado de junco sobre quatro esteios, aberto na frente, com rede, banco e lampião. 196x150."""
    w, h, base = 196, 150, 140; im = tela(w, h); r = random.Random(401); n = b.ruido(402, 5); fundo = ru.desbotar(v.limpar(v.madeira(156, 62, 403)), .15, .72); im.paste(fundo, (20, base - 76)); t = tela(w, h)
    for x in (24, 172):
        pau(t, x, base - 16, x, 44, 8, PAU, 404 + x)
    im.alpha_composite(contorno(t)); rede(im, 92, 160, base - 68, base - 34, 405, 7); t = tela(w, h)
    remo(t, 38, base - 18, 44, base - 66, 406); remo(t, 50, base - 18, 53, base - 62, 407)
    pau(t, 60, base - 24, 88, base - 24, 7, PAU, 408); pau(t, 64, base - 12, 64, base - 22, 4, PAU, 409); pau(t, 84, base - 12, 84, base - 22, 4, PAU, 410); ov.cesto(t, 134, base - 18, 26, lambda *a: None); im.alpha_composite(contorno(t)); t = tela(w, h)
    for x in (12, 184):
        pau(t, x, base, x, 56, 9, PAU, 411 + x)
    im.alpha_composite(contorno(t)); t = tela(w, h)
    for y in range(8, 74):                                                      # palha em camadas, com a beira desfiada
        g = (y - 8) / 66; mw = 62 + 34 * g ** .8
        for x in range(int(98 - mw), int(98 + mw) + 1):
            camada = (y + int(3 * math.sin(x / 13))) % 16; franja = y > 66 - 0 and (x * 7 % 11) < (y - 66) * 1.7
            if not franja:
                pt(t, x, y, PALHA[max(0, min(4, (4 if camada < 3 else 3 if camada < 8 else 2 if camada < 13 else 1) - (x > 98 + mw * .55) - (n(x * 2, y / 2) > .66)))])
    t = ru.desbotar(t, .42, .88); pau(t, 38, 8, 158, 8, 7, VELHO, 414); im.alpha_composite(contorno(t)); t = tela(w, h); b.ret(t, 97, 74, 2, 8, FERRO[1]); b.ret(t, 93, 82, 10, 12, FERRO[2]); b.ret(t, 95, 84, 6, 8, c("#ffd98a")); im.alpha_composite(contorno(t)); return im, base


def casa_barcos():
    """Galpão grande na beira da água, com o portão entreaberto. Lá dentro, uma escada desce. 214x196."""
    casa, base = vc.empena(190, 92, 88, "ardosia", "madeira", 421, (.42, .52)); casa = ru.desbotar(casa, .42, .84); cx = 106; b.ret(casa, cx - 44, base - 70, 88, 70, LINHA); b.ret(casa, cx - 42, base - 68, 84, 68, BREU); t = tela(casa.width, casa.height)
    for lado, x0, vao in ((-1, cx - 42, 34), (1, cx + 42 - 26, 26)):
        for i in range(vao // 6):
            pau(t, x0 + 3 + i * 6, base - 66 + (i % 2), x0 + 3 + i * 6, base - 1 - (i * lado % 3), 6, VELHO, 430 + i + lado * 7)
        for y in (base - 56, base - 16):
            b.ret(t, x0, y, vao, 3, FERRO[2]); b.ret(t, x0, y, vao, 1, FERRO[0])
    casa.alpha_composite(contorno(t)); ru.rasgo(casa, 52, 54, 17, 12, 431); rede(casa, 30, 58, base - 52, base - 22, 432, 3); t = tela(casa.width, casa.height)
    pau(t, cx, 34, cx, 62, 6, PAU, 433); pau(t, cx - 16, 40, cx + 16, 40, 6, PAU, 434); elipse(t, cx, 62, 12, 10, lambda i, j, e: FERRO[1 if i < cx else 2] if e > .55 and j > 62 else None); casa.alpha_composite(contorno(t)); return ru.musgo(casa, 435, .34), base


# ------------------------------------------------------------------ barcos e redes
def casco(comp, alto, tinta, sem, dentro=True):
    """Barco a remo visto de lado e um pouco de cima."""
    im = tela(comp + 12, alto + 22); t = tela(im.width, im.height); cx = im.width / 2; T = PINTURA[tinta]; n = b.ruido(sem, 5)
    for x in range(6, comp + 7):
        u = (x - cx) / (comp / 2); bico = abs(u) ** 2.6; topo = 12 - 7 * bico; pe = 12 + alto * (1 - bico * .72); fundo_ = topo + 8 * math.sqrt(max(0, 1 - u * u))
        for y in range(int(topo), int(pe) + 1):
            if dentro and y < fundo_ and abs(u) < .95:
                pt(t, x, y, VELHO[3 if y < topo + 4 else 2])
            else:
                g = (y - fundo_) / max(1, pe - fundo_); k = 0 if g < .16 else 1 if g < .5 else 2 if g < .86 else 3; pt(t, x, y, VELHO[min(3, k + 1)] if n(x, y * 2) > .68 else T[k])
    im.alpha_composite(contorno(t))
    if dentro:
        t = tela(im.width, im.height)
        for u in (-.42, .30):
            x = cx + u * comp / 2; pau(t, x - 3, 9, x + 3, 19, 6, PAU, sem + int(u * 10))
        im.alpha_composite(contorno(t))
    return im


def barco_margem():
    """Puxado para a terra, pronto para sair. O único que alguém ainda cuida."""
    im = casco(92, 24, "verde", 451); t = tela(im.width, im.height); remo(t, 30, 8, 88, 16, 452); im.alpha_composite(contorno(t)); return im, im.height - 9


def barco_virado():
    """De barriga para cima, com limo na quilha. 100x40."""
    im = tela(100, 42); t = tela(100, 42); T = PINTURA["azul"]; n = b.ruido(453, 5)
    for x in range(6, 95):
        u = (x - 50) / 45; topo = 34 - 24 * math.sqrt(max(0, 1 - abs(u) ** 2.4))
        for y in range(int(topo), 36):
            g = (y - topo) / max(1, 36 - topo); pt(t, x, y, VELHO[2] if n(x, y * 2) > .70 else T[0 if g < .16 else 1 if g < .48 else 2 if g < .85 else 3])
    pau(t, 14, 17, 86, 17, 3, PAU, 454); im.alpha_composite(contorno(t)); return ru.musgo(im, 455, .34), 36


def barco_afundado(k, sem=0):
    """Cheio de água até a borda e ainda amarrado. Só aparecem a proa e os bancos. Fica por cima do desenho do lago."""
    q = casco(88, 26, ("azul", "vermelho", "verde")[sem], 460 + sem); im = tela(q.width + 8, q.height + 8); q = ru.desbotar(q, .30, .82); sobe = (0, 0, 1, 1)[k % 4]; inclina = (.10, -.13, .07)[sem]
    for x in range(q.width):
        for y in range(q.height):
            p = q.getpixel((x, y)); yy = y + 3 + sobe + int((x - q.width / 2) * inclina); linha = 20 + math.sin(x / 9 + k * math.pi / 2) * 1.2
            if p[3] and 0 <= yy < im.height:
                if yy < linha:
                    im.putpixel((x + 4, yy), p)
                elif yy < linha + 13:
                    f = 1 - (yy - linha) / 13; im.putpixel((x + 4, yy), tuple(int(p[i] * .35 * f + agua.MEIO[i] * (1 - .35 * f)) for i in range(3)) + (int(190 * f),))
    for x in range(4, q.width + 4):                                             # espuma onde a água encosta
        if (x + k * 2) % 9 < 6 and im.getpixel((x, 20 + sobe))[3]:
            im.putpixel((x, 20 + sobe), agua.CLARO if x % 3 else agua.ESPUMA)
    return im, 24


def varal_rede():
    """Rede secando entre três estacas. Está seca faz tempo. 132x70."""
    im = tela(132, 70); t = tela(132, 70)
    for x, y in ((8, 8), (66, 5), (124, 10)):
        pau(t, x, 64, x + 1, y, 6, VELHO, 470 + x)
    im.alpha_composite(contorno(t)); rede(im, 9, 66, 12, 48, 473, 7); rede(im, 67, 124, 12, 42, 474, 8); return im, 64


def varal_peixe():
    """Secador de peixe vazio: só os ganchos. 104x66."""
    im = tela(104, 66); t = tela(104, 66)
    for x in (12, 90):
        pau(t, x - 8, 60, x + 3, 6, 5, PAU, 480 + x); pau(t, x + 9, 60, x - 2, 6, 5, PAU, 481 + x)
    for y in (10, 27):
        pau(t, 6, y, 98, y + 1, 5, PAU, 484 + y)
    im.alpha_composite(contorno(t))
    for i in range(9):
        x = 20 + i * 8; y = 14 if i % 2 else 31; b.ret(im, x, y, 1, 6, CORDA[-1]); b.ret(im, x, y + 6, 3, 1, FERRO[1]); pt(im, x + 2, y + 5, FERRO[0])
    return im, 60


def espinhel():
    """Caixote com linha enrolada e boias. 40x36."""
    im = tela(44, 38); q = ov.caixote(); q = q[0] if isinstance(q, tuple) else q; im.alpha_composite(q.crop((0, 0, min(q.width, 44), min(q.height, 38)))); t = tela(44, 38)
    for i, k in enumerate(("#c86a58", "#e0d4bc")):
        elipse(t, 14 + i * 11, 7 + i * 2, 5, 4.4, lambda u, z, e, k=k, i=i: tuple(int(g * (1 if u + z < 21 + i * 13 else .76)) for g in c(k)[:3]) + (255,))
    im.alpha_composite(contorno(t)); return im, 33


# ------------------------------------------------------------------ trapiches: por eles se anda sobre a água
def trapiche(comp, deitado, sem, faltam=()):
    """Tábuas atravessadas sobre estacas. deitado: vai da esquerda para a direita. faltam: tábuas que caíram."""
    larg = 58; w, h = (comp, larg + 20) if deitado else (larg + 14, comp + 12); im = tela(w, h); t = tela(w, h); r = random.Random(sem)
    if deitado:
        for x in range(14, comp, 58):
            pau(t, x, h - 1, x, larg - 4, 8, VELHO, sem + x); pau(t, x, 14, x, 0, 8, VELHO, sem + x + 1)
        im.alpha_composite(contorno(t)); b.ret(im, 2, 12, comp - 4, larg - 10, c("#1d3448")); t = tela(w, h)
        for y in (14, larg - 1):
            pau(t, 2, y, comp - 3, y, 5, VELHO, sem + y)
        for i, x in enumerate(range(5, comp - 4, 9)):
            if i not in faltam:
                pau(t, x, 10 + r.randrange(3), x + r.randrange(-1, 2), larg + r.randrange(3), 8, (PAU, PAU, VELHO)[r.randrange(3)], sem + 100 + i)
    else:
        for y in range(20, comp, 58):
            pau(t, 6, y + 12, 6, y - 8, 8, VELHO, sem + y); pau(t, w - 7, y + 12, w - 7, y - 8, 8, VELHO, sem + y + 1)
        b.ret(im, 9, 2, larg - 6, comp - 4, c("#1d3448"))
        for i, y in enumerate(range(5, comp - 2, 9)):
            if i not in faltam:
                pau(t, 7 + r.randrange(3), y, larg + 5 + r.randrange(3), y + r.randrange(-1, 2), 8, (PAU, PAU, VELHO)[r.randrange(3)], sem + 100 + i)
    im.alpha_composite(contorno(t)); return im


def cais_vila():
    im = trapiche(352, True, 501, (31,)); return im, 44


def cais_rancho():
    im = trapiche(224, True, 502); return im, 44


def cais_barcos():
    im = trapiche(128, False, 503, (9,)); return im, 70


def baixio(linha, sem=520):
    """O que aparece quando a água desce: um banco de lodo com pedras e conchas. linha em pixels. Devolve a imagem e o canto de cima, à esquerda."""
    P = agua.curva_suave(linha); R = 46; x0, y0 = int(min(p[0] for p in P)) - R, int(min(p[1] for p in P)) - R; w, h = int(max(p[0] for p in P)) + R - x0, int(max(p[1] for p in P)) + R - y0; n, f = b.ruido(sem, 9), b.ruido(sem + 1, 3); im = tela(w, h); D = {}
    for a, z in P:
        for y in range(int(z - y0) - R + 4, int(z - y0) + R - 4):
            for x in range(int(a - x0) - R + 4, int(a - x0) + R - 4):
                q = math.hypot(x + x0 - a, y + y0 - z)
                if q < D.get((x, y), 99):
                    D[x, y] = q
    for (x, y), q in D.items():
        q += (n(x, y) - .5) * 16
        if q < 37:
            pt(im, x, y, agua.CLARO if q > 35 else agua.RASO if q > 32.5 else LODO[3] if q > 30.5 else LODO[2] if q > 26 else LODO[0 if f(x, y * 1.6) > .74 else 1 if f(x, y * 1.6) > .3 else 2])
    r = random.Random(sem + 2); t = tela(w, h)
    for _ in range(len(P) // 3):
        a, z = r.choice(P); x, y, g = a - x0 + r.uniform(-24, 24), z - y0 + r.uniform(-22, 22), r.uniform(2.4, 6.5); elipse(t, x, y, g, g * .66, lambda i, j, e, x=x, y=y: PEDRA[0 if i + j * 2 < x + y * 2 - 4 else 1 if i < x + 1 else 2])
    im.alpha_composite(contorno(t)); return im, x0, y0


# ------------------------------------------------------------------ o salgueiro
def salgueiro(k):
    """Chorão de galhos que descem até quase o chão e balançam devagar. 168x176."""
    w, h, base = 168, 176, 164; im = tela(w, h); t = tela(w, h); f = k / 4 * math.tau
    for x0, y0, x1, y1, e_, z in ((84, base, 80, 84, 24, 1), (80, 100, 46, 50, 12, 2), (82, 96, 118, 46, 12, 3), (81, 90, 84, 34, 10, 4), (72, base + 1, 84, base - 16, 12, 5), (102, base + 2, 88, base - 16, 12, 6)):
        pau(t, x0, y0, x1, y1, e_, CASCA, 510 + z, 2, .4)
    im.alpha_composite(contorno(t)); r = random.Random(511); n = b.ruido(512, 8); copa = tela(w, h)
    for x, y, rx, ry in ((84, 36, 48, 26), (46, 52, 34, 24), (122, 50, 34, 24), (84, 56, 52, 24)):
        elipse(copa, x, y, rx, ry, lambda i, j, e, x=x, y=y, rx=rx, ry=ry: FOLHA[0 if (i - x) / rx + (j - y) / ry * 1.4 + (n(i, j) - .5) * 1.6 < -1.0 else 1 if (i - x) / rx + (j - y) / ry * 1.4 + (n(i, j) - .5) * 1.6 < -.1 else 2 if n(i + 40, j) < .62 else 3] if e < .86 + (n(i, j) - .5) * .5 else None)
    for _ in range(170):                                                        # tufos: luz em cima, sombra embaixo
        a, q = r.uniform(0, math.tau), math.sqrt(r.random()); x, y = 84 + 66 * q * math.cos(a), 44 + 30 * q * math.sin(a); luz = (x - 84) / 90 + (y - 44) / 30 + r.uniform(-.5, .5); k = 0 if luz < -.55 else 1 if luz < .15 else 2 if luz < .75 else 3; l = r.randrange(5, 10)
        if 0 < y < h and copa.getpixel((int(x), int(y)))[3]:
            for i in range(l):
                for j in range(3):
                    pt(copa, x + (i * .35 if x > 84 else -i * .35) + j, y + i, FOLHA[k if j < 2 else min(4, k + 1)])
    fios = [(14 + i * 140 / 45 + r.uniform(-1.4, 1.4), r.random()) for i in range(46)]
    for camada in (0, 1):                                                       # os de trás são escuros; os da frente deixam ver o tronco
        for i, (x, q) in enumerate(fios):
            if i % 2 != camada or camada and abs(x - 84) < 15 and q < .75:
                continue
            u = (x - 84) / 72; y0 = 34 + 26 * u * u + q * 12; y1 = base - 16 - 46 * u * u * q - q * 34 - (18 if abs(x - 84) < 20 else 0)
            for y in range(int(y0), int(y1)):
                g = (y - y0) / max(1, y1 - y0); dx = math.sin(f + x / 23 + g * 1.7) * 3.2 * g * g; xx = x + u * 9 * math.sin(g * math.pi * .55) + dx; z = (y + i * 5) % 6; larg = 2 if g < .85 else 1
                for j in range(-larg, larg + 1):
                    if abs(j) < 2 or z in (1, 2, 4):
                        pt(copa, xx + j, y, FOLHA[min(4, (2 if camada == 0 else 1) + (j > 0) - (z == 1 and camada and u < .2) + (g > .8 and camada == 0))])
    im.alpha_composite(contorno(copa)); return im, base


_c = lambda w, h=12, d=0: [(-w // 2, d, w, h)]
_casa = lambda w: _c(w, 46, 14)
FICHAS = {
    "casa_estaca1": (lambda: casa_estaca(0), 0, _casa(132), 46, None), "casa_estaca2": (lambda: casa_estaca(1), 0, _casa(116), 46, None), "casa_estaca3": (lambda: casa_estaca(2), 0, _casa(144), 46, None), "casa_fechada": (casa_fechada, 0, _casa(124), 46, None),
    "casa_ponta": (casa_ponta, 0, _c(128, 48, 10), 50, None), "rancho": (rancho, 0, [(-92, 0, 16, 10), (78, 0, 16, 10), (-78, 24, 156, 26)], 56, (0, 52, .8, 3.4)), "casa_barcos": (casa_barcos, 0, _c(192, 46, 2), 50, None),
    "barco_margem": (barco_margem, 0, _c(78, 14, 2), 0, None), "barco_virado": (barco_virado, 0, _c(82, 14), 0, None), "barco_afundado1": (lambda k: barco_afundado(k, 0), 4, [], 0, None), "barco_afundado2": (lambda k: barco_afundado(k, 1), 4, [], 0, None), "barco_afundado3": (lambda k: barco_afundado(k, 2), 4, [], 0, None),
    "varal_rede": (varal_rede, 0, _c(122, 8), 0, None), "varal_peixe": (varal_peixe, 0, _c(92, 10), 0, None), "espinhel": (espinhel, 0, _c(28, 10), 0, None),
    "cais_vila": (cais_vila, 0, [], 0, None), "cais_rancho": (cais_rancho, 0, [], 0, None), "cais_barcos": (cais_barcos, 0, [], 0, None), "salgueiro": (salgueiro, 4, _c(30, 14), 60, None),
}
PLANAS = ("cais_vila", "cais_rancho", "cais_barcos", "barco_afundado1", "barco_afundado2", "barco_afundado3")
ru.FICHAS.update(FICHAS)

if __name__ == "__main__":
    H = Image.open(f"{ru.m.SAIDA}/heroi.png").convert("RGBA").crop((14, 10, 66, 70)); s = Image.new("RGBA", (1180, 980), (132, 160, 128, 255)); x = y = 8; alto = 0
    for n, f in FICHAS.items():
        im = (f[0](1) if f[1] else f[0]())[0]
        if x + im.width > 1170:
            x, y, alto = 8, y + alto + 8, 0
        if n in PLANAS:
            b.ret(s, x - 4, y - 2, im.width + 8, im.height + 4, agua.MEIO)
        s.alpha_composite(im, (x, y)); x += im.width + 14; alto = max(alto, im.height)
    s.alpha_composite(H, (1110, 910)); s.convert("RGB").resize((1770, 1470), 0).save(sys.argv[1])
