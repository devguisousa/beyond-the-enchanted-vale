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


# água que ninguém mexe: os mesmos cinco tons de agua.py, mais escuros e esverdeados
TURVA = dict(zip((agua.FUNDO, agua.MEIO, agua.RASO, agua.CLARO, agua.ESPUMA, agua.SOMBRA), [c(x) for x in ("#1a3440", "#234450", "#33595e", "#5d8a88", "#a8c2b4", "#13262f")]))
BREJO = [TURVA[k] for k in (agua.ESPUMA, agua.CLARO, agua.RASO, agua.MEIO, agua.FUNDO)]


def turvar(im):
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if p[x, y] in TURVA:
                p[x, y] = TURVA[p[x, y]]
    return im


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


def inclinar(im, base, quanto):
    """Entorta a casa inteira para um lado, a partir do chão."""
    o = tela(im.width + int(abs(quanto) * base) + 4, im.height); dx = int(abs(quanto) * base) if quanto < 0 else 2
    for y in range(im.height):
        o.alpha_composite(im.crop((0, y, im.width, y + 1)), (dx + int(quanto * max(0, base - y)), y))
    return o


def casa_torta():
    """As estacas de um lado cederam, e a casa se apoia no ar."""
    casa, base = vc.empena(116, 74, 80, "ardosia", "madeira", 601); casa = ru.desbotar(casa, .52, .76); ru.breu_na_porta(casa, 98, base); janela_escura(casa, 32, base - 58, 26, 22); ru.rasgo(casa, 44, 46, 14, 12, 602); im, novo = estacas(casa, base, 26, 98, 603); return ru.musgo(inclinar(im, novo - 26, .075), 604, .34), novo


def casa_ruina():
    """O telhado caiu para dentro. Sobraram as paredes e o breu."""
    casa, base = vc.empena(132, 76, 82, "vinho", "reboco", 611); casa = ru.desbotar(casa, .55, .74); ru.rasgo(casa, 50, 44, 26, 24, 612); ru.rasgo(casa, 112, 62, 15, 17, 613); ru.breu_na_porta(casa, 104, base); ru.tapar(casa, 36, base - 60, 614); ru.entulho(casa, 16, 78, base + 6, 615, VELHO, 9); return ru.musgo(casa, 616, .40), base


def casa_afundada(k, q=0):
    """A água subiu até o telhado. Só ele ficou de fora, com a janela do sótão. Fica por cima do desenho do lago."""
    casa, base = vc.empena((132, 116)[q], 70, (92, 82)[q], ("ardosia", "ocre")[q], "madeira", 621 + q); casa = ru.desbotar(casa, .50, .70); janela_escura(casa, casa.width // 2 - 9, 44, 18, 16); ru.rasgo(casa, (40, 88)[q], 62, 13, 11, 623 + q); casa = inclinar(ru.musgo(casa, 625 + q, .44, .3), base, (.10, -.13)[q]); corte = (84, 72)[q]; im = tela(casa.width + 12, corte + 34); sobe = (0, 0, 1, 1)[k]
    for x in range(casa.width):
        linha = corte + math.sin(x / 11 + k * math.pi / 2) * 1.3 + (x - casa.width / 2) * (.05, -.06)[q]
        for y in range(casa.height):
            p = casa.getpixel((x, y))
            if p[3] and y < linha:
                im.putpixel((x + 6, y), p)
            elif p[3] and y < linha + 26:
                f = 1 - (y - linha) / 26; im.putpixel((x + 6, y), tuple(int(p[i] * .4 * f + BREJO[3][i] * (1 - .4 * f)) for i in range(3)) + (int(210 * f),))
        if casa.getpixel((x, int(linha) - 1))[3] and (x + k * 3) % 11 < 8:
            im.putpixel((x + 6, int(linha)), BREJO[0 if x % 4 else 1])
    return im, corte


def peixe_placa(im, x, y):
    """Tabuleta de ferro com um peixe recortado, pendurada torta."""
    t = tela(im.width, im.height); b.ret(t, x - 2, y - 7, 34, 3, FERRO[1]); b.ret(t, x + 6, y - 4, 1, 6, FERRO[2]); b.ret(t, x + 24, y - 4, 1, 9, FERRO[2]); elipse(t, x + 14, y + 8, 12, 6, lambda i, j, e: VELHO[0 if j < y + 6 else 1 if j < y + 10 else 2])
    for i in range(8):
        b.ret(t, x + 25 + i // 2, y + 8 - i, 2, 2 * i + 1, VELHO[1])
    pt(t, x + 6, y + 7, BREU); im.alpha_composite(contorno(t))


def venda():
    """Venda de iscas e linha: balcão na janela, porta trancada e a tabuleta."""
    casa, base = vc.empena(156, 80, 74, "verde", "misto", 631); casa = ru.desbotar(casa, .46, .80); vc.por_porta(casa, 136, base, (96, 104, 96)); b.ret(casa, 26, base - 58, 74, 34, LINHA); b.ret(casa, 28, base - 56, 70, 30, BREU); t = tela(casa.width, casa.height)
    for i in range(6):                                                          # postigo meio arriado
        pau(t, 28, base - 54 + i * 3, 98, base - 54 + i * 3 + 2, 3, VELHO, 632 + i)
    pau(t, 22, base - 24, 104, base - 24, 8, PAU, 640); casa.alpha_composite(contorno(t)); peixe_placa(casa, 48, 52)
    for i in range(5):                                                          # linhas de pesca penduradas
        b.ret(casa, 38 + i * 12, base - 36, 1, 7 + i * 3 % 5, CORDA[-1]); b.ret(casa, 37 + i * 12, base - 29 + i * 3 % 5, 3, 2, FERRO[0])
    return ru.musgo(casa, 641, .28), base


def salgadeira():
    """Galpão comprido onde se salgava o peixe. As portas de correr não fecham mais, e os ganchos ficaram. 262x190."""
    casa, base = vc.empena(236, 88, 84, "ardosia", "madeira", 651, (.40, .56)); casa = ru.desbotar(casa, .52, .76); t = tela(casa.width, casa.height)
    for x0 in (30, 158):
        b.ret(casa, x0, base - 66, 70, 66, LINHA); b.ret(casa, x0 + 2, base - 64, 66, 64, BREU)
        for i in range(5):                                                      # ganchos no escuro
            b.ret(casa, x0 + 9 + i * 13, base - 64, 1, 12 + i * 5 % 9, FERRO[2]); b.ret(casa, x0 + 9 + i * 13, base - 52 + i * 5 % 9, 4, 1, FERRO[0]); pt(casa, x0 + 12 + i * 13, base - 53 + i * 5 % 9, FERRO[0])
    for x0, n in ((30, 4), (208, 3)):
        for i in range(n):
            pau(t, x0 + 4 + i * 7, base - 64, x0 + 4 + i * 7, base - 1, 7, VELHO, 652 + i + x0)
        b.ret(t, x0, base - 52, n * 7 + 2, 3, FERRO[2]); b.ret(t, x0, base - 18, n * 7 + 2, 3, FERRO[2])
    casa.alpha_composite(contorno(t)); ru.tapar(casa, 114, base - 56, 660, 30, 24); ru.rasgo(casa, 72, 50, 20, 13, 661); ru.rasgo(casa, 196, 60, 13, 11, 662); peixe_placa(casa, 114, 52)
    for x in list(range(32, 100)) + list(range(160, 226)):                      # sal que escorreu pela soleira
        if (x * 7) % 5 < 3:
            b.ret(casa, x, base - 1 - (x * 3 % 4 == 0), 1, 3 + x * 5 % 4, c("#cfd0c4"))
    return ru.musgo(casa, 663, .32), base


def fumeiro():
    """Defumador: alto, estreito e preto de fuligem por dentro e por fora. 92x186."""
    casa, base = vc.empena(66, 112, 58, "ardosia", "pedra", 671); casa = ru.desbotar(casa, .55, .62); ru.breu_na_porta(casa, 44, base, 24, 46); f = b.ruido(672, 9)
    for y in range(26, base - 40):                                              # fuligem que subiu da porta e das frestas
        for x in range(casa.width):
            p = casa.getpixel((x, y))
            if p[3] and f(x, y * .6) + (1 - abs(x - 44) / 40) * .35 > .80:
                casa.putpixel((x, y), tuple(int(k * .52) for k in p[:3]) + (255,))
    for y in (74, 88):
        b.ret(casa, 32, y, 24, 5, LINHA); b.ret(casa, 33, y + 1, 22, 3, BREU)
    return ru.musgo(casa, 673, .18), base


def farol(aceso=False):
    """O farol baixo do lago: torre de pedra, varanda e a lanterna apagada. Vê-se de qualquer margem. 112x262."""
    w, h, base = 112, 262, 250; im = tela(w, h); q = ru.desbotar(v.limpar(v.pedra(96, 190, 681)), .48, .80); n = b.ruido(682, 8); cx = 56
    for y in range(66, base):
        g = (y - 66) / (base - 66); mw = 25 + 14 * g ** 1.4
        for x in range(int(cx - mw - 1), int(cx + mw + 2)):
            d = mw - abs(x - cx)
            if d < 1:
                pt(im, x, y, LINHA); continue
            p = q.getpixel((max(0, min(95, x - 8)), min(189, y - 62))); u = (x - cx) / mw; luz = 1.12 if u < -.45 else 1 if u < .25 else .80 if u < .68 else .60; faixa = 98 < y - u * u * 5 < 128 or 164 < y - u * u * 6 < 194
            if p[3]:                                                            # duas faixas de tinta vermelha, descascadas
                k = c("#8c4a44") if faixa and n(x, y) < .66 else p; pt(im, x, y, tuple(int(min(255, (k[i] * .62 + p[i] * .38 if faixa else p[i]) * luz)) for i in range(3)) + (255,))
    b.ret(im, cx - 2 - 5, 134, 13, 20, LINHA); b.ret(im, cx - 5, 136, 9, 16, BREU); b.ret(im, cx - 5, 80, 9, 13, LINHA); b.ret(im, cx - 4, 81, 7, 11, BREU); ru.breu_na_porta(im, cx, base, 28, 50); t = tela(w, h)
    b.ret(t, cx - 15, 28, 30, 34, c("#1c2834") if not aceso else c("#ffd98a"))
    for x in (cx - 16, cx - 6, cx + 5, cx + 14):
        b.ret(t, x, 28, 2, 34, FERRO[1 if x < cx else 2])
    b.ret(t, cx - 16, 44, 32, 2, FERRO[2]); pt(t, cx - 11, 34, c("#7d95a4")); pt(t, cx - 10, 33, c("#7d95a4")); pt(t, cx - 12, 35, c("#7d95a4"))
    for y in range(8, 28):                                                      # chapéu de cobre esverdeado
        m_ = 3 + (y - 8) * .85; [pt(t, x, y, [c(k) for k in ("#8fae9c", "#64867c", "#456460", "#304a4c")][0 if x < cx - m_ * .4 else 1 if x < cx + m_ * .2 else 2 if x < cx + m_ * .7 else 3]) for x in range(int(cx - m_), int(cx + m_) + 1)]
    b.ret(t, cx - 1, 1, 2, 8, FERRO[1]); b.ret(t, cx - 33, 62, 66, 6, FERRO[2]); b.ret(t, cx - 33, 62, 66, 2, FERRO[0])
    for i in range(9):                                                          # varanda, com um pedaço do gradil caído
        if i != 6:
            b.ret(t, cx - 32 + i * 8, 49, 2, 14, FERRO[1 if i < 5 else 2])
    b.ret(t, cx - 33, 48, 46, 2, FERRO[0]); pau(t, cx + 13, 49, cx + 24, 74, 3, FERRO, 683); im.alpha_composite(contorno(t)); ru.entulho(im, 14, 98, base + 4, 684, PEDRA, 11); return ru.musgo(im, 685, .30, .6), base


def estaleiro():
    """Um barco que nunca ficou pronto. De longe, parece a costela de um bicho grande. 208x112."""
    w, h, base = 208, 112, 102; im = tela(w, h); quilha = lambda x: 80 - 26 * abs((x - 104) / 92) ** 3; t = tela(w, h)
    for x in (44, 104, 164):
        pau(t, x - 16, base, x + 3, quilha(x) + 4, 6, PAU, 690 + x); pau(t, x + 16, base, x - 3, quilha(x) + 4, 6, PAU, 691 + x)
    im.alpha_composite(contorno(t)); OSSUDO = [c(x) for x in ("#b8ab94", "#93866f", "#6d6256", "#4b4342", "#322c33")]
    for lado in (0, 1):                                                         # costelas do fundo, depois as da frente
        t = tela(w, h)
        for i in range(12):
            x = 24 + i * 14.6; u = (x - 104) / 92; alto = 56 * math.sqrt(max(.12, 1 - u * u * .8)); quebra = (.45 if i in (3, 8) else 1) if lado else (.62 if i == 6 else 1); y0 = quilha(x)
            for k in range(int(alto * quebra)):
                g = k / alto; dx = (9 if lado else -7) * math.sin(g * math.pi * .62) * (1 if lado else .8); yy = y0 - k * (.86 if lado else 1) + (6 if lado else -4) * math.sin(g * math.pi * .5)
                for j in range(4 if g < .7 else 3):
                    pt(t, x + dx + j, yy, OSSUDO[(0 if j == 0 else 1 if j < 3 else 2) + (0 if lado else 2)])
        im.alpha_composite(contorno(t))
    t = tela(w, h)
    for x in range(10, 199):
        for j in range(8):
            pt(t, x, quilha(x) + j, OSSUDO[0 if j < 2 else 1 if j < 5 else 3])
    pau(t, 12, quilha(12), 4, 14, 7, OSSUDO, 699, 4); im.alpha_composite(contorno(t)); ru.entulho(im, 60, 150, base + 2, 700, VELHO, 8); return ru.musgo(im, 701, .22), base


def remos_fincados(q):
    """Remos de pé no chão, um por barco que não voltou. Alguns têm um trapo amarrado. 104x84."""
    w, h, base = 104, 84, 76; im = tela(w, h); r = random.Random(710 + q)
    for i in range(6):
        x, y = 12 + i * 16 + r.randrange(-3, 4), base - (14 if i % 2 else 0) + r.randrange(-2, 3); t = tela(w, h); topo = y - r.randrange(44, 58); torto = r.randrange(-6, 7)
        if r.random() < .10:
            pau(t, x, y, x + torto * .5, y - 20, 4, VELHO, 720 + i + q * 7)         # quebrado
        else:
            pau(t, x, y, x + torto * .6, topo + 14, 4, VELHO, 720 + i + q * 7)
            for j in range(20):
                g = 6 * math.sin(min(1, (j + 2) / 8) * math.pi / 2) * (1 if j < 18 else .85); [pt(t, x + torto * (.6 + .4 * (1 - j / 20)) + k, topo + 19 - j, VELHO[0 if k < -1 else 1 if k < 3 else 2]) for k in range(-int(g), int(g) + 1)]
            if r.random() < .45:
                b.ret(t, int(x + torto * .5) - 3, topo + 22, 8, 4, c("#7f3b3c")); b.ret(t, int(x + torto * .5) + 3, topo + 25, 3, 11, c("#5e2c33"))
        for k in range(-6, 7):
            pt(t, x + k, y + 1 + (abs(k) > 3), LODO[2 if k < 2 else 3]); pt(t, x + k, y, LODO[1 if k < 0 else 2])
        im.alpha_composite(contorno(t))
    return im, base


def varal_capas(falta_uma=False):
    """Capas de oleado penduradas pelo capuz, ainda pingando. De longe, são quatro pessoas paradas. 156x96."""
    w, h, base = 156, 96, 90; im = tela(w, h); t = tela(w, h); OLEADO = [c(x) for x in ("#8a8350", "#676440", "#494a36", "#30332d", "#1f2324")]; f = 1.2
    for x in (8, 148):
        pau(t, x, base, x, 8, 6, VELHO, 730 + x)
    pau(t, 4, 12, 152, 14, 4, VELHO, 732); im.alpha_composite(contorno(t))
    for i, (x, alto, falta) in enumerate(((34, 66, 0), (65, 70, 0), (94, 58, 0), (124, 68, 0))):
        if falta_uma and i == 1:                                                # sobrou o gancho
            b.ret(im, x, 14, 2, 6, FERRO[0]); continue
        t = tela(w, h); dx = math.sin(f + i * 1.9) * 1.6
        for y in range(16, 16 + alto):
            g = (y - 16) / alto; mw = 7.5 * math.sqrt(min(1, g * 9)) if g < .22 else 8 + 7 * min(1, (g - .22) * 5) + 3 * g; s_ = dx * g
            for u in range(-int(mw), int(mw) + 1):
                e = u / max(1, mw); barra = y > 16 + alto - 4 and (u + i) % 5 == 0
                if not barra:
                    pt(t, x + u + s_, y, OLEADO[0 if e < -.62 else 1 if e < -.05 else 2 if e < .6 else 3] if (u + y // 9) % 7 else OLEADO[3])
        elipse(t, x + dx * .1, 25, 5, 6.4, lambda a, z, e: BREU)                    # o capuz está vazio
        im.alpha_composite(contorno(t)); q = i * 7 % 20; b.ret(im, x - 6 + i * 3, 16 + alto + q % 10, 1, 2, BREJO[1]) if 16 + alto + q % 10 < base else None
    for i, x in enumerate((34, 65, 94, 124)):
        for u in range(-10, 11):
            pt(im, x + u, base + 1, BREJO[2 if abs(u) < 7 else 3]); pt(im, x + u * .7, base + 3, BREJO[3])
    return im, base


AMBAR = [c(x) for x in ("#ffe08a", "#ffb347", "#ee8a2e", "#b85a24", "#6e3420")]


def janela_acesa(im, x, y, w, h, sem=1):
    """Vidro laranja, quente, com o escuro da casa em volta. É a única cor viva da rua."""
    r = random.Random(sem); b.ret(im, x - 3, y - 3, w + 6, h + 6, LINHA); b.ret(im, x - 2, y - 2, w + 4, h + 4, VELHO[3])
    for j in range(h):
        for i in range(w):
            g = j / h + abs(i - w / 2) / w * .5; pt(im, x + i, y + j, AMBAR[0 if g < .22 else 1 if g < .55 else 2 if g < .95 else 3])
    for i in range(0, w - 5, 9):                                                # garrafas e copos na prateleira de dentro
        a = r.randrange(5, 11); b.ret(im, x + 2 + i, y + h - a, 4, a, AMBAR[4]); b.ret(im, x + 3 + i, y + h - a - 3, 2, 3, AMBAR[4])
    for i in range(w // 3, w - 2, w // 3):
        b.ret(im, x + i, y, 2, h, VELHO[3])
    b.ret(im, x, y + h // 2 - 2, w, 2, VELHO[3])


def telhas(base, topo, alt, cor, sem, escuro=.68):
    return ru.desbotar(v.limpar(v.telhado(base, topo, alt, vc.TELHADOS[cor], sem)), .55, escuro)


def taverna(aceso=True):
    """Dois andares, alpendre e janelas acesas. A mesa está posta, o fogo está aceso, e não há ninguém. 262x206."""
    w, h, base = 262, 206, 190; im = tela(w, h); cx = w // 2; par = ru.desbotar(v.limpar(v.madeira(216, 160, 781)), .45, .66)
    b.ret(im, 32, 52, 198, 76, LINHA); im.paste(par.crop((0, 0, 194, 72)), (34, 54)); b.ret(im, 22, base - 66, 218, 66, LINHA); im.paste(par.crop((0, 80, 214, 144)), (24, base - 64)); q = telhas(226, 178, 54, "ardosia", 782); im.alpha_composite(q, (cx - q.width // 2, 6))
    for x in (56, 180):
        janela_escura(im, x, 72, 26, 24)
    im.alpha_composite(v.chamine().resize((26, 40)), (198, 0)); t = tela(w, h); b.ret(t, cx - 34, 66, 68, 24, VELHO[2]); b.ret(t, cx - 34, 66, 68, 2, VELHO[0]); b.ret(t, cx - 34, 88, 68, 2, VELHO[3]); im.alpha_composite(contorno(t))
    elipse(im, cx - 14, 78, 13, 6, lambda i, j, e: OCRE_ if e < .8 else None); [b.ret(im, cx - 3 + i // 2, 78 - (8 - i) // 2, 2, 9 - i, OCRE_) for i in range(8)]; b.ret(im, cx + 12, 72, 9, 12, OCRE_); b.ret(im, cx + 21, 75, 3, 6, OCRE_); b.ret(im, cx + 12, 72, 9, 2, c("#d8cdb0"))      # um peixe e uma caneca
    q = telhas(250, 222, 30, "ardosia", 783, .60); im.alpha_composite(q, (cx - q.width // 2, base - 92)); b.ret(im, 24, base - 62, 214, 9, BREU)
    janela_acesa(im, 38, base - 50, 48, 28, 784); janela_acesa(im, 176, base - 50, 48, 28, 785); b.ret(im, cx - 19, base - 54, 38, 54, LINHA); b.ret(im, cx - 17, base - 52, 34, 52, AMBAR[3])
    for x in range(-17, 17):
        for y in range(52):
            g = abs(x) / 17 + (1 - y / 52) * .5; pt(im, cx + x, base - 52 + y, AMBAR[0 if g < .4 else 1 if g < .8 else 2 if g < 1.15 else 3])
    t = tela(w, h)                                                              # meia-porta de vaivém, uma folha aberta
    for i in range(4):
        pau(t, cx - 15 + i * 4, base - 38, cx - 15 + i * 4, base - 12, 4, VELHO, 786 + i)
    b.ret(t, cx + 11, base - 40, 5, 30, VELHO[2]); im.alpha_composite(contorno(t)); t = tela(w, h)
    for x in (18, 88, 174, 244):
        pau(t, x, base + 6, x, base - 62, 7, VELHO, 790 + x)
    pau(t, 12, base + 4, 250, base + 4, 9, VELHO, 795)
    for x0, x1 in ((22, 84), (178, 240)):
        pau(t, x0, base - 14, x1, base - 14, 4, VELHO, 796 + x0); [pau(t, x, base, x, base - 13, 3, VELHO, 797 + x) for x in range(x0 + 7, x1, 10)]
    im.alpha_composite(contorno(t)); limpo = im.copy().load(); im = ru.musgo(im, 799, .20); p = im.load()
    for y in range(h):                                                          # o vidro aceso fica sem musgo
        for x in range(w):
            if limpo[x, y] in AMBAR:
                p[x, y] = limpo[x, y]
    return im, base + 8


OCRE_ = c("#a8905c")


def taverna_apagada():
    """De dia, só o vidro escuro."""
    im, base = taverna(); p = im.load(); T_ = dict(zip(AMBAR, [c(x) for x in ("#33425a", "#2a3850", "#222e44", "#1b2436", "#121a28")]))
    for y in range(im.height):
        for x in range(im.width):
            if p[x, y] in T_:
                p[x, y] = T_[p[x, y]]
    return im, base


def taverna_luz():
    """Só o vidro e a porta acesos, para a noite."""
    im, base = taverna(); p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if p[x, y] not in AMBAR:
                p[x, y] = (0, 0, 0, 0)
    return im, base


def igreja():
    """Igreja de madeira de quem vivia da água: torre alta, sino e tinta branca que caiu quase toda. 212x336."""
    w, h, base = 212, 336, 326; im = tela(w, h); cx = w // 2; n = b.ruido(801, 7); nave, nb = vc.empena(180, 84, 92, "ardosia", "madeira", 802); nave = ru.desbotar(nave, .50, .70); im.alpha_composite(nave, (cx - nave.width // 2, base - nb)); tab = ru.desbotar(v.limpar(v.madeira(80, 190, 803)), .50, .74)
    def corpo(x0, y0, x1, y1, branco):
        b.ret(im, x0 - 1, y0 - 1, x1 - x0 + 2, y1 - y0 + 2, LINHA)
        for y in range(y0, y1):
            for x in range(x0, x1):
                p = tab.getpixel(((x - x0) % 80, (y - y0) % 190)); k = c("#b9b3a0") if (y - y0) % 9 and n(x, y * 1.6) > 1 - branco else p; u = (x - x0) / (x1 - x0); luz = 1.06 if u < .2 else 1 if u < .62 else .78; pt(im, x, y, tuple(int(min(255, k[i] * luz)) for i in range(3)) + (255,))
        t = tela(w, h); [pau(t, x, y1, x, y0, 6, VELHO, 804 + x) for x in (x0 + 2, x1 - 3)]; im.alpha_composite(contorno(t))
    corpo(cx - 34, 150, cx + 34, base, .44); corpo(cx - 28, 100, cx + 28, 150, .34); t = tela(w, h)
    for y in (152, 100, 228):
        pau(t, cx - 38, y, cx + 38, y, 7, VELHO, 810 + y)
    im.alpha_composite(contorno(t))
    for y in range(110, 146):                                                   # vão do sino, em ogiva
        mw = 15 if y > 124 else 15 * math.sqrt(max(0, 1 - ((124 - y) / 15) ** 2)); b.ret(im, int(cx - mw) - 1, y, int(mw * 2) + 2, 1, LINHA); b.ret(im, int(cx - mw), y, int(mw * 2), 1, BREU)
    t = tela(w, h)
    for y in range(20):
        m_ = 3 + (y / 19) ** 2 * 6; [pt(t, cx + x + (y > 3), 119 + y, FERRO[0 if x < -m_ * .3 else 1 if x < m_ * .4 else 2]) for x in range(-int(m_), int(m_) + 1)]
    b.ret(t, cx, 139, 3, 4, FERRO[2]); im.alpha_composite(contorno(t)); telha = telhas(120, 120, 100, "ardosia", 821, .62)
    for y in range(18, 101):                                                    # agulha: abre embaixo, como chapéu
        g = (y - 18) / 82; mw = 2 + 17 * g + 17 * max(0, g - .74) / .26
        for x in range(int(cx - mw), int(cx + mw) + 1):
            p = telha.getpixel((min(119, max(0, x - cx + 60)), min(telha.height - 1, y - 12))); u = (x - cx) / (mw + .1); luz = 1.15 if u < -.3 else .95 if u < .3 else .66
            pt(im, x, y, LINHA if abs(x - cx) > mw - 1 or y == 100 else tuple(int(min(255, k * luz)) for k in (p if p[3] else VELHO[3])[:3]) + (255,))
    t = tela(w, h); b.ret(t, cx - 1, 0, 3, 20, FERRO[0]); b.ret(t, cx - 6, 6, 13, 3, FERRO[1]); im.alpha_composite(contorno(t))
    elipse(im, cx, 190, 15, 15, lambda i, j, e: LINHA if e > .84 else VELHO[1] if e > .56 else c("#22303c")); b.ret(im, cx - 1, 179, 2, 23, VELHO[2]); b.ret(im, cx - 11, 189, 23, 2, VELHO[2])
    ru.breu_na_porta(im, cx, base, 34, 62, False); t = tela(w, h)
    for i in range(8):                                                          # porta de duas folhas, uma entreaberta
        if i not in (3, 4):
            pau(t, cx - 15 + i * 4.3, base - 58 + (2 if i < 3 else 0), cx - 15 + i * 4.3, base - 1, 5, VELHO, 830 + i)
    for y in (base - 46, base - 16):
        b.ret(t, cx - 17, y, 13, 3, FERRO[2]); b.ret(t, cx + 5, y, 13, 3, FERRO[2])
    im.alpha_composite(contorno(t))
    for x in (26, 162):                                                         # janelas altas da nave
        for y in range(base - 66, base - 22):
            mw = 9 if y > base - 56 else 9 * math.sqrt(max(0, 1 - ((base - 56 - y) / 10) ** 2)); b.ret(im, int(x + 12 - mw) - 1, y, int(mw * 2) + 2, 1, LINHA); b.ret(im, int(x + 12 - mw), y, int(mw * 2), 1, c("#26343c") if (y * 3 + x) % 17 > 3 else c("#41575a"))
        b.ret(im, x + 11, base - 66, 2, 44, VELHO[3]); b.ret(im, x + 3, base - 44, 18, 2, VELHO[3])
    return ru.musgo(im, 840, .24, .8), base


def casarao():
    """Casarão de pedra, alto e torto, com o telhado que cedeu para um lado. 268x248."""
    ala, ab = vc.empena(104, 84, 70, "ardosia", "madeira", 851); corpo, base = vc.empena(152, 126, 104, "ardosia", "pedra", 852); im = tela(278, corpo.height); im.alpha_composite(v.chamine().resize((32, 62)), (62, 22)); im.alpha_composite(ru.desbotar(ala, .55, .66), (0, base - ab)); im.alpha_composite(corpo, (88, 0)); im = ru.desbotar(im, .50, .70); o = tela(im.width, im.height)
    for x in range(im.width):                                                   # a cumeeira afunda no meio de cada água
        d = 0
        for y in range(im.height):
            q = max(0, 1 - y / 120); d = int(7 * q * math.sin(x / 278 * math.pi * 2.3 + .8)); yy = y - d
            if 0 <= yy < im.height:
                p = im.getpixel((x, yy))
                if p[3]:
                    o.putpixel((x, y), p)
    im = inclinar(o, base, .035); vc.por_porta(im, 196, base, (82, 70, 72)); janela_escura(im, 122, base - 62, 26, 26); janela_escura(im, 126, base - 118, 24, 24); janela_escura(im, 182, base - 118, 24, 24); ru.tapar(im, 26, base - 58, 853); janela_escura(im, 160, 58, 18, 18); return ru.musgo(im, 854, .28), base


def estatua(k):
    """Mulher de pedra, de véu, com as mãos juntas, olhando para a água. Alguém ainda acende as velas. 84x146."""
    w, h, base = 84, 146, 136; im = tela(w, h); n, f = b.ruido(861, 6), b.ruido(862, 2.4); P = [c(x) for x in ("#a3a79c", "#7e8480", "#5b6264", "#40474c", "#2b3138")]; cx = 42; t = tela(w, h)
    for y0, y1, mw in ((base - 14, base, 34), (base - 38, base - 14, 25), (base - 44, base - 38, 29)):
        for y in range(y0, y1):
            for x in range(cx - mw, cx + mw + 1):
                e = (x - cx) / mw; pt(t, x, y, P[min(4, (0 if y < y0 + 2 else 1 if e < -.3 else 2 if e < .45 else 3) + (f(x, y) > .80))])
    im.alpha_composite(contorno(t)); t = tela(w, h)
    for y in range(18, base - 43):                                              # o manto cai em dobras
        g = (y - 18) / (base - 61); mw = 9 * math.sqrt(min(1, g * 8)) if g < .13 else 9 + 4 * math.sin(min(1, (g - .13) * 5) * math.pi / 2) + 8 * max(0, g - .5)
        for x in range(int(cx - mw), int(cx + mw) + 1):
            e = (x - cx) / (mw + .1); dobra = math.sin(e * 8 + g * 2.2) * min(1, g * 2.4); k_ = e * 1.2 + dobra * .5 + (n(x, y) - .5) * .5; pt(t, x, y, P[0 if k_ < -.75 else 1 if k_ < -.05 else 2 if k_ < .65 else 3])
    elipse(t, cx, 28, 5.4, 7, lambda i, j, e: P[4] if j < 27 or e > .7 else P[3]); im.alpha_composite(contorno(t)); t = tela(w, h)
    pau(t, cx - 11, 58, cx - 1, 47, 6, P, 863); pau(t, cx + 11, 58, cx + 1, 47, 6, P[1:], 864); pau(t, cx, 50, cx, 40, 5, P, 865); im.alpha_composite(contorno(t)); ru.musgo(im, 866, .30, .55)
    for i, (x, y, a) in enumerate(((14, base + 1, 9), (22, base + 4, 6), (58, base + 4, 8), (68, base, 11), (36, base + 5, 5), (31, base - 45, 6), (54, base - 45, 5))):
        b.ret(im, x - 2, y - a - 1, 5, a + 2, LINHA); b.ret(im, x - 1, y - a, 3, a, ru.CERA[1]); b.ret(im, x - 1, y - a, 1, a, ru.CERA[0]); z = (k + i) % 4; b.ret(im, x, y - a - 5 + (z == 1), 1, 5 - (z == 1), ru.FOGO[1]); pt(im, x, y - a - 2, ru.FOGO[0]); pt(im, x + (1 if z == 2 else -1 if z == 3 else 0), y - a - 3, ru.FOGO[2])
    return im, base


def espinheiro(q):
    """Arbusto seco, só galho e espinho. 58x46."""
    im = tela(58, 46); t = tela(58, 46); r = random.Random(870 + q); G = [c(x) for x in (("#7c6a62", "#5c4b4c", "#43373e", "#2c252e"), ("#7a5a50", "#5b3f40", "#402e35", "#2a2029"))[q % 2]]
    for i in range(9 + q):
        a = math.pi * (.10 + .80 * i / (8 + q)) + r.uniform(-.1, .1); L = r.uniform(17, 27); x1, y1 = 29 + math.cos(a) * L, 40 - math.sin(a) * L * .95; pau(t, 29 + math.cos(a) * 3, 40, x1, y1, 3, G, 871 + i + q * 9, r.uniform(-4, 4), .4)
        for lado in (-1, 1):
            u, z = 29 + math.cos(a) * L * .55, 40 - math.sin(a) * L * .52; pau(t, u, z, u + math.cos(a + lado * .8) * 9, z - math.sin(a + lado * .8) * 9, 2, G, 880 + i, 0, .5)
    im.alpha_composite(contorno(t)); return im, 41


def arvore_seca(q):
    """Árvore que morreu de pé, com a água nas raízes. 120x170."""
    w, h, base = 120, 170, 160; im = tela(w, h); t = tela(w, h); r = random.Random(740 + q * 3); SECO = [c(x) for x in ("#8d8a86", "#6a666a", "#4b4852", "#34323f", "#22212c")]
    def ramo(x, y, a, comp, e_, n):
        x1, y1 = x + math.cos(a) * comp, y - math.sin(a) * comp; pau(t, x, y, x1, y1, max(2, e_), SECO, 741 + n * 5 + int(x) + q, r.uniform(-4, 4), .45)
        if n:
            for lado in ((-1, 1) if r.random() < .82 else (r.choice((-1, 1)),)):
                ramo(x1, y1, a + lado * r.uniform(.32, .85), comp * r.uniform(.58, .80), e_ * .60, n - 1)
    tx = 60 + (-5, 4, 0)[q]; pau(t, 60, base, tx, 96, (17, 14, 19)[q], SECO, 742 + q, (6, -7, 3)[q], .38)
    ramo(tx, 100, 1.57 + (.35, -.4, .1)[q], 32, 9, 3); ramo(tx, 108, 1.57 + (-.75, .8, -.6)[q], 27, 7, 2)
    if q == 2:
        ramo(tx, 116, 1.57 + .95, 25, 6, 2)
    for a in (-1, 1):
        pau(t, 60 + a * 14, base + 2, 60, base - 12, 7, SECO, 750 + a, 2, .3)
    im.alpha_composite(contorno(t)); s = tela(w, h)
    for _ in range(9):                                                          # barba-de-velho que pende dos galhos
        x, y = r.randrange(14, 106), r.randrange(30, 92)
        if im.getpixel((x, y))[3]:
            for j in range(r.randrange(8, 20)):
                pt(s, x + (j % 4 == 0), y + j, MUSGO[2 if j % 3 else 3]); pt(s, x + 1, y + j * .7, MUSGO[1])
    im.alpha_composite(s); return ru.musgo(im, 755 + q, .14), base


def poca(q):
    """Água que subiu do chão e ficou. Rente ao chão."""
    w, h = (92, 62)[q], (40, 30)[q]; im = tela(w, h); n = b.ruido(760 + q, 8)
    for y in range(h):
        for x in range(w):
            d = 1 - math.hypot((x - w / 2) / (w / 2 - 3), (y - h / 2) / (h / 2 - 3)) + (n(x, y) - .5) * .5
            if d > 0:
                pt(im, x, y, LODO[3] if d < .10 else BREJO[2] if d < .22 else BREJO[3] if d < .5 else BREJO[4])
    for i in range(3 + q):
        x, y = w * (.3 + i * .17), h * (.42 + i % 2 * .16); [pt(im, x + j, y, BREJO[1]) for j in range(5 + i * 2)]
    return im, h // 2


def rastro():
    """Marcas molhadas de pé descalço: saem do lago, chegam à porta e não voltam. 46x150."""
    im = tela(46, 150)
    for i in range(8):
        x, y = (15 if i % 2 else 29) + (i * 5 % 4), 142 - i * 18
        for px_, py_, rx, ry in ((0, 0, 3.6, 3), (.5, -6, 3, 4.4)):
            elipse(im, x + px_, y + py_, rx, ry, lambda a, z, e: BREJO[3] if e < .6 else BREJO[2])
        [pt(im, x - 3 + j * 2, y - 12 + (j in (0, 3)), BREJO[3]) for j in range(4)]
    return im, 75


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
                    f = 1 - (yy - linha) / 13; im.putpixel((x + 4, yy), tuple(int(p[i] * .35 * f + BREJO[3][i] * (1 - .35 * f)) for i in range(3)) + (int(190 * f),))
    for x in range(4, q.width + 4):                                             # espuma onde a água encosta
        if (x + k * 2) % 9 < 6 and im.getpixel((x, 20 + sobe))[3]:
            im.putpixel((x, 20 + sobe), BREJO[1] if x % 3 else BREJO[0])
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
            pt(im, x, y, BREJO[1] if q > 35 else BREJO[2] if q > 32.5 else LODO[3] if q > 30.5 else LODO[2] if q > 26 else LODO[0 if f(x, y * 1.6) > .74 else 1 if f(x, y * 1.6) > .3 else 2])
    r = random.Random(sem + 2); t = tela(w, h)
    for _ in range(len(P) // 3):
        a, z = r.choice(P); x, y, g = a - x0 + r.uniform(-24, 24), z - y0 + r.uniform(-22, 22), r.uniform(2.4, 6.5); elipse(t, x, y, g, g * .66, lambda i, j, e, x=x, y=y: PEDRA[0 if i + j * 2 < x + y * 2 - 4 else 1 if i < x + 1 else 2])
    im.alpha_composite(contorno(t)); return im, x0, y0


# ------------------------------------------------------------------ o salgueiro
def chama(k):
    """Fogo de lenha para a fogueira do rancho. 34x40."""
    im = tela(34, 40); f = b.ruido(890, 4)
    for i, (x, h, w) in enumerate(((17, 32, 8), (10, 21, 5.4), (24, 23, 5.4))):
        alto = h + 3 * math.sin(k * math.pi / 2 + i * 2)
        for y in range(int(alto)):
            g = y / alto; mw = w * (1 - g) ** .72 * (1 if g > .12 else .8 + g); dx = 2.4 * math.sin(g * 4 + k * math.pi / 2 + i) * g
            for u in range(-int(mw), int(mw) + 1):
                e = abs(u) / (mw + .1) + g * .55 + (f(u * 2 + k * 9, y) - .5) * .3; pt(im, x + u + dx, 38 - y, ru.FOGO[0 if e < .42 else 1 if e < .85 else 2])
    return im, 38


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
    "casa_torta": (casa_torta, 0, _casa(118), 46, None), "casa_ruina": (casa_ruina, 0, _c(136, 48, 2), 46, None), "venda": (venda, 0, _c(160, 48, 2), 48, None), "salgadeira": (salgadeira, 0, _c(240, 48, 2), 50, None), "fumeiro": (fumeiro, 0, _c(70, 40, 2), 42, None), "farol": (farol, 0, _c(80, 34, 2), 50, None), "estaleiro": (estaleiro, 0, _c(184, 22), 34, None),
    "casa_afundada1": (lambda k: casa_afundada(k, 0), 4, [], 0, None), "casa_afundada2": (lambda k: casa_afundada(k, 1), 4, [], 0, None), "remos_fincados1": (lambda: remos_fincados(0), 0, _c(92, 16), 0, None), "remos_fincados2": (lambda: remos_fincados(1), 0, _c(92, 16), 0, None), "varal_capas": (varal_capas, 0, _c(146, 8), 0, None), "varal_capas2": (lambda: varal_capas(True), 0, [], 0, None),
    "taverna": (taverna_apagada, 0, _c(226, 50, 6), 56, (0, 34, .9, 4.2)), "taverna_luz": (taverna_luz, 0, [], 0, None), "igreja": (igreja, 0, _c(184, 50, 2), 56, None), "casarao": (casarao, 0, [(-128, 2, 258, 50)], 56, None), "estatua": (estatua, 4, _c(66, 22), 0, (0, 14, .8, 3.0)),
    "espinheiro1": (lambda: espinheiro(0), 0, _c(26, 8), 0, None), "espinheiro2": (lambda: espinheiro(1), 0, _c(26, 8), 0, None), "espinheiro3": (lambda: espinheiro(2), 0, _c(28, 8), 0, None),
    "arvore_seca1": (lambda: arvore_seca(0), 0, _c(20, 10), 0, None), "arvore_seca2": (lambda: arvore_seca(1), 0, _c(18, 10), 0, None), "arvore_seca3": (lambda: arvore_seca(2), 0, _c(22, 10), 0, None), "poca1": (lambda: poca(0), 0, [], 0, None), "poca2": (lambda: poca(1), 0, [], 0, None), "rastro": (rastro, 0, [], 0, None), "chama": (chama, 4, [], 0, None),
    "varal_rede": (varal_rede, 0, _c(122, 8), 0, None), "varal_peixe": (varal_peixe, 0, _c(92, 10), 0, None), "espinhel": (espinhel, 0, _c(28, 10), 0, None),
    "cais_vila": (cais_vila, 0, [], 0, None), "cais_rancho": (cais_rancho, 0, [], 0, None), "cais_barcos": (cais_barcos, 0, [], 0, None), "salgueiro": (salgueiro, 4, _c(30, 14), 60, None),
}
PLANAS = ("cais_vila", "cais_rancho", "cais_barcos", "barco_afundado1", "barco_afundado2", "barco_afundado3", "casa_afundada1", "casa_afundada2", "poca1", "poca2", "rastro")
ru.FICHAS.update(FICHAS)
ru.MUDA["varal_capas"] = "varal_capas2"
ru.SOM.update({"igreja": "FarBell", "casa_afundada1": "FarCreak", "estaleiro": "FarCreak", "varal_capas": "Breath", "taverna": "Whisper"})

if __name__ == "__main__":
    H = Image.open(f"{ru.m.SAIDA}/heroi.png").convert("RGBA").crop((14, 10, 66, 70)); s = Image.new("RGBA", (1500, 1900), (98, 118, 104, 255)); x = y = 8; alto = 0
    for n, f in FICHAS.items():
        im = (f[0](1) if f[1] else f[0]())[0]
        if x + im.width > 1490:
            x, y, alto = 8, y + alto + 8, 0
        if n in PLANAS:
            b.ret(s, x - 4, y - 2, im.width + 8, im.height + 4, BREJO[3])
        s.alpha_composite(im, (x, y)); x += im.width + 14; alto = max(alto, im.height)
    s.alpha_composite(H, (1430, 1820)); s.convert("RGB").save(sys.argv[1])
