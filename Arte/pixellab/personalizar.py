"""Personalização do protagonista: marca as partes do corpo e prepara as trocas de cor.

Cada parte ganha tons só dela. A marca fica no último bit de cada canal, uma diferença que o olho não vê, e
acompanha o corpo por todas as folhas, inclusive as dos golpes. No jogo, trocar uma cor é procurar o tom na tabela.
"""
import json
import sys
from PIL import Image

sys.dont_write_bytecode = True
import figurino as f  # noqa: E402
import montar as m  # noqa: E402

PARTES = ("nada", "pele", "cabelo", "casaco", "cachecol", "calca", "bota", "camisa")
DE = {"pele": "pele", "mao": "pele", "rosto": "pele", "cabelo": "cabelo", "manga": "casaco", "tronco": "casaco", "barra": "casaco", "gola": "cachecol", "ponta": "cachecol", "calca": "calca", "bota": "bota", "couro": "bota", "camisa": "camisa"}

# o primeiro de cada lista é sempre o original. A cor é a do tom mais claro; os outros tons saem daqui, puxando para o roxo na sombra
CORES = {
    "pele": [("Clara", None), ("Porcelana", "#ffe6d6"), ("Trigo", "#eec08e"), ("Canela", "#cf9264"), ("Terra", "#a5683f"), ("Ébano", "#744430")],
    "cabelo": [("Ruivo", None), ("Preto", "#565064"), ("Castanho", "#8c5e40"), ("Mel", "#d2a05a"), ("Loiro", "#f0d488"), ("Grisalho", "#ccc8cc"), ("Vinho", "#a84654"), ("Azul-noite", "#5c7ab4"), ("Musgo", "#7ea062"), ("Lilás", "#b592cc")],
    "casaco": [("Original", None), ("Azul-petróleo", "#5f9ea6"), ("Vinho", "#b46a7a"), ("Musgo", "#829a5c"), ("Mostarda", "#d2a04a"), ("Ferrugem", "#c87448"), ("Ameixa", "#9474ae"), ("Carvão", "#747284"), ("Areia", "#d8c49c")],
    "cachecol": [("Original", None), ("Laranja", "#de8248"), ("Verde-água", "#58aaa4"), ("Vermelho", "#d05650"), ("Amarelo", "#e8c45c"), ("Azul", "#6892cc"), ("Creme", "#efe2c4"), ("Roxo", "#a47cbe")],
    "calca": [("Original", None), ("Marrom", "#98785a"), ("Cinza", "#8c8c98"), ("Azul", "#6880a0"), ("Verde", "#7c8a60"), ("Preta", "#5c5868")],
}


def codigo(p):
    return (p[0] & 1) | (p[1] & 1) << 1 | (p[2] & 1) << 2


def marcar_cor(cor, parte):
    k = PARTES.index(parte)
    return tuple((v & ~1) | (k >> i & 1) for i, v in enumerate(cor[:3])) + (255,)


def marcar(q, d, guia=None):
    """Marca um quadro. O corpo já penteado e com olhos pintados; guia é o desenho de antes, de onde saem as partes."""
    seg, topo, x0, x1 = f.partes(guia or q, d); o = q.copy(); meio = (x0 + x1 + 1) / 2; fios = {tuple(c) for c in f.h.FIO}
    for y in range(q.height):
        for x in range(q.width):
            p = q.getpixel((x, y))
            if not p[3]:
                continue
            r, g, b = p[:3]; k = seg.get((x, y)); parte = DE.get(k, "nada"); alto = y - topo
            if p[:3] in fios and (k == "cabelo" or guia is None or guia.getpixel((x, y)) != p):       # os fios vão por cima de tudo. O que já estava no desenho com essa cor é roupa
                parte = "cabelo"
            elif k in ("rosto", "linha") and alto < 15 and 48 < r < 150 and r > g * 1.35 and r > b + 8 and any(seg.get((x + i, y + j)) == "cabelo" for i in (-1, 0, 1) for j in (-1, 0, 1)):
                parte = "cabelo"                                         # sombra da franja: escura demais para o separador, mas é fio
            elif k == "ponta" and (d == 2 and x > meio and alto > 19 or d == 1 and x < meio + 3 and alto > 20 or d == 0 and x < meio + 1 and alto > 20):
                parte = "bota"                                           # a bolsa e a alça têm a cor do cachecol
            elif parte == "cachecol" and alto < 15 and seg.get((x, y + 1)) in ("pele", "rosto"):
                parte = "nada"                                           # a boca
            # branco e íris dos olhos, boca e linhas não mudam com a pele
            elif parte == "pele" and (k == "rosto" and not (r > 120 and r > g * 1.12 and r - b > 18) or b >= g):
                parte = "nada"
            o.putpixel((x, y), marcar_cor(p, parte))
    return o


def tabela(tons):
    """parte -> opções; cada opção leva os tons do desenho aos novos, na mesma ordem."""
    t = {}
    for parte, opcoes in CORES.items():
        velhos = sorted(tons[parte], key=lambda p: -sum(p)); alto = sum(velhos[max(0, len(velhos) // 20)]) / 3; t[parte] = {"de": velhos, "opcoes": []}
        for nome, claro in opcoes:
            if claro is None:
                t[parte]["opcoes"].append((nome, velhos)); continue
            c = m.base.c(claro)[:3]; r = f.rampas(c, (.86, .70, .52, .36) if parte == "pele" else (.80, .60, .43, .29)); novos = []
            for p in velhos:
                v = min(1, sum(p) / 3 / alto); passo = min(3.999, max(0, (1 - v) / (.62 if parte == "pele" else .68) * 4)); i = int(passo + .5)
                novos.append(tuple(max(0, min(255, int(x))) for x in r[i]))
            t[parte]["opcoes"].append((nome, novos))
    return t


def trocar(im, tab, escolha):
    mapa = {}
    for parte, i in escolha.items():
        mapa.update({a: b for a, b in zip(tab[parte]["de"], tab[parte]["opcoes"][i][1])})
    o = im.copy(); o.putdata([mapa.get(p[:3], p[:3]) + (p[3],) if p[3] else p for p in im.getdata()]); return o


def colher(im, tons):
    for p in set(im.getdata()):
        if p[3] and codigo(p):
            tons.setdefault(PARTES[codigo(p)], set()).add(p[:3])


# ------------------------------------------------------------------ penteados e acessórios, desenhados sobre o corpo parado
import math  # noqa: E402
import acoes  # noqa: E402
import golpes  # noqa: E402
import heroina  # noqa: E402
import objetos_vila as ov  # noqa: E402
import rosto  # noqa: E402

c, Q, LINHA = m.base.c, m.Q, f.LINHA
CORPOS = (("heroi", (70, 118, 150)), ("heroina", (74, 140, 110)))
PALHA, LA, FOLHA, LATAO, COURO = [c(x) for x in ("#f0d68e", "#d6ae5c", "#a87c3e", "#74512f")], [c(x) for x in ("#c65a50", "#9c3c3e", "#6e2a34", "#48202c")], [c(x) for x in ("#a2b862", "#74904a", "#4e6a3e", "#334a34")], [c(x) for x in ("#f0cf78", "#c09240", "#7e5a30")], [c(x) for x in ("#8a6446", "#644634", "#45302c", "#2e2124")]


def camada(o, desenho):
    t = Image.new("RGBA", o.size, (0, 0, 0, 0)); desenho(t); o.alpha_composite(ov.contorno(t)); return o


def copa(t, cx, y0, y1, rx, tons, torto=0.0):
    """Copa de chapéu: arredondada em cima, com luz à esquerda."""
    for y in range(y0, y1):
        k = (y - y0 + .8) / (y1 - y0); w = rx * min(1, math.sqrt(1 - (1 - min(1, k * 1.7)) ** 2))
        for x in range(int(cx - w + torto * (y1 - y)), int(cx + w + torto * (y1 - y)) + 1):
            u = (x - cx) / rx; ov.pt(t, x, y, tons[0 if u < -.45 and k > .2 else 1 if u < .25 else 2 if u < .8 else 3])


def chapeu_palha(o, d, topo, meio):
    def g(t):
        copa(t, meio, topo - 4, topo + 5, 8, PALHA); [ov.pt(t, x, topo + 3 + j, LA[1 if x < meio + 2 else 2]) for x in range(int(meio - 8), int(meio + 9)) for j in range(2)]
        ov.elipse(t, meio, topo + 6, 13.5, 3.3, lambda x, y, e: PALHA[0 if y < topo + 5 else 1 if (x + y) % 5 else 2] if e > .0 and not (y < topo + 5 and abs(x - meio) < 8) else None)
    return camada(o, g)


def boina(o, d, topo, meio):
    lado = (3, 1, -3, -2, -3)[d]
    def g(t):
        ov.elipse(t, meio + lado * .5, topo + 1, 9.6, 4.4, lambda x, y, e: LA[0 if x < meio - 2 and y < topo else 1 if x < meio + 5 else 2]); ov.elipse(t, meio + lado * 2.1, topo + 3, 5, 3.4, lambda x, y, e: LA[1 if x < meio + lado * 2 else 2]); ov.pt(t, meio + lado * .5, topo - 4, LA[2])
    return camada(o, g)


def gorro(o, d, topo, meio):
    def g(t):
        copa(t, meio, topo - 3, topo + 6, 8.4, FOLHA); [ov.pt(t, x, topo + 5 + j, FOLHA[0 if x % 3 == 0 else 1 if x < meio + 4 else 2]) for x in range(int(meio - 8), int(meio + 9)) for j in range(3)]; ov.elipse(t, meio + (1, -1, -2, -1, 0)[d], topo - 5, 3, 2.8, lambda x, y, e: c("#efe2c4") if x + y < meio + topo - 5 else c("#c0ab8a"))
    return camada(o, g)


def olhos_de(d):
    guia = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); guia.alpha_composite(acoes.rot_heroi(m.DIRECOES[d]), (14, 14)); return [(xb, xp, y) for xb, xp, y, _ in rosto.achar_olhos(guia, d)] if d < 3 else []


def oculos(o, d, topo, meio, dy=0):
    E = olhos_de(d); A = LATAO[1]
    for xb, xp, y in E:
        x0, x1 = min(xb, xp) - 1, max(xb, xp) + 1
        for x in range(x0, x1 + 1):
            for yy in range(y - 1 + dy, y + 3 + dy):
                if x in (x0, x1) or yy in (y - 1 + dy, y + 2 + dy):
                    o.putpixel((x, yy), LATAO[0] if yy == y - 1 + dy and x < x1 else A)
    if len(E) == 2:
        a, z = sorted((min(e[0], e[1]), max(e[0], e[1])) for e in E); [o.putpixel((x, E[0][2] + dy), LATAO[2]) for x in range(a[1] + 2, z[0] - 1)]
    return o


def tapa_olho(o, d, topo, meio, dy=0):
    E = olhos_de(d)
    if E:
        xb, xp, y = max(E, key=lambda e: e[0]) if d != 1 else min(E, key=lambda e: e[0]); [o.putpixel((x, yy + dy), COURO[3 if yy < y + 2 else 2]) for x in range(min(xb, xp) - 1, max(xb, xp) + 2) for yy in range(y - 1, y + 3)]
    for x in range(int(meio - 8), int(meio + 9)):                          # a tira dá a volta na cabeça
        y = topo + 6 + round((x - meio) * (.12 if d in (0, 1) else -.05))
        if o.getpixel((x, y))[3] and sum(o.getpixel((x, y))[:3]) > 90:
            o.putpixel((x, y), COURO[2])
    return o


def flor(o, d, topo, meio):
    x, y = (meio + 6, meio + 3, meio - 3, meio - 5, meio - 6)[d], topo + 5
    def g(t):
        for i, j in ((0, -2), (2, 0), (0, 2), (-2, 0)):
            ov.elipse(t, x + i, y + j, 1.6, 1.6, lambda a, b_, e: c("#f6e2e0") if a + b_ < x + y else c("#dca0a8"))
        ov.pt(t, x, y, LATAO[0]); ov.pt(t, x + 1, y, LATAO[1]); ov.pt(t, x - 3, y + 3, FOLHA[1]); ov.pt(t, x - 4, y + 3, FOLHA[2])
    return camada(o, g)


def laco(o, d, topo, meio):
    x, y = (meio - 5, meio - 5, meio - 5, meio + 3, meio)[d], topo + 1
    def g(t):
        for s in (-1, 1):
            for i in range(5):
                [ov.pt(t, x + s * (1 + i), y + j, LA[0 if j < 0 else 1 if i < 3 else 2]) for j in range(-(i + 1) // 2 - 0, (i + 1) // 2 + 1)]
        ov.pt(t, x, y, LA[2]); ov.pt(t, x, y + 1, LA[2])
    return camada(o, g)


def coroa(o, d, topo, meio):
    """Coroa de folhas e frutinhas, de quem passou a tarde no mato."""
    for k, x in enumerate(range(int(meio - 8), int(meio + 9))):
        y = topo + 4 + round(1.6 * math.sin((x - meio) / 8 * 1.5) ** 2 * (1 if d < 3 else -.4)); alto = (1, 2, 2, 1, 3)[k % 5]
        for j in range(alto):
            o.putpixel((x, y - j), FOLHA[(k + j) % 3])
        o.putpixel((x, y + 1), FOLHA[3])
        if k % 6 == 3:
            o.putpixel((x, y - 1), LA[0]); o.putpixel((x, y), LA[1])
    return o


def faixa(o, d, topo, meio):
    for x in range(int(meio - 9), int(meio + 10)):
        for j in range(3):
            y = topo + 5 + j + (1 if abs(x - meio) > 6 and d < 3 else 0)
            if o.getpixel((x, y))[3] and sum(o.getpixel((x, y))[:3]) > 80:
                o.putpixel((x, y), LA[0 if j == 0 and x < meio else 1 if j < 2 else 2])
    if d > 1:
        x = int((0, 0, meio - 8, meio - 4, meio)[d]); camada(o, lambda t: [ov.pt(t, x - k // 3 + (k % 2) * (3 if d == 4 else 1), topo + 7 + k, LA[1 if k < 4 else 2]) for k in range(9)])
    return o


ACESSORIOS = [("Nenhum", None), ("Chapéu de palha", chapeu_palha), ("Boina", boina), ("Gorro", gorro), ("Óculos", oculos), ("Tapa-olho", tapa_olho), ("Flor", flor), ("Laço", laco), ("Coroa de folhas", coroa), ("Faixa", faixa)]


def coque(o, q, d, topo, x0, x1):
    """Coque baixo e frouxo, assentado na parte de trás da cabeça, com fios que escapam."""
    x, y = int(((x0 + x1) / 2 + 1, (x0 + x1) / 2 - 4, x0 + 1, x0 + 4, (x0 + x1) / 2)[d]), topo + (0, 1, 3, 3, 3)[d]
    R = (("..01122..", ".0011223.", "010112233", "101221223", "112112334", ".2233344.") if d < 3 else ("..01112..", ".0011223.", "001122233", "101221123", "112112234", "122223334", ".2333344."))
    px = {(x - 4 + i, y - 4 + j): int(k) for j, l in enumerate(R) for i, k in enumerate(l) if k != "."}
    f.fio(px, x + 4, y - 3, 3, 1, 1.2, tom=2); f.fio(px, x - 4, y, 4, 1.2, -1.2, tom=2)
    return f.soltar(o, px, emenda=0 if d < 2 else 2)


# cheio e solto: cada mecha faz uma curva larga, e as pontas acabam em alturas diferentes
ONDAS = f.afinar(f.anel(98, 262, 7, 24, 21, larg=6, var=2.2, abre=1.3, onda=1.1, ponta=.5), 4, .8, 184) + [
    f.mecha(-88, 22, 5.4, 2, onda=1.2, fase=.5, cima=.5, ponta=.55), f.mecha(88, 20.5, 5.2, 1.8, onda=1.2, fase=2.8, cima=.5, ponta=.55),
    f.mecha(-72, 17.5, 3.8, 1.6, onda=1, fase=1.6, cima=.9, ponta=.6), f.mecha(74, 16.5, 3.6, 1.4, onda=1, fase=4, cima=.9, ponta=.6)]


def ondulado(o, d, topo, x0, x1):
    """Cabelo solto até os ombros, em ondas largas. A franja continua a de sempre."""
    ax = int((x0 + x1 + 1) / 2); tras, frente = f.tecer(d, ONDAS, vol=.3, nuca=0, junta=.06); dentro = lambda x, y: 0 <= x < Q and 0 <= y < Q
    corte = {0: 6, 1: 6, 2: 5}.get(d, 4); livre = {0: (-6, 6), 1: (-4, 9), 2: (0, 9)}.get(d)
    atras = {(x + ax, y + topo): n for (x, y), n in tras.items() if y >= corte and dentro(x + ax, y + topo)}
    fora = {(x + ax, y + topo): n for (x, y), n in frente.items() if y >= corte + (abs(x) < 5) and not (livre and livre[0] <= x <= livre[1]) and dentro(x + ax, y + topo)}
    return f.soltar(f.soltar(o, atras, True), fora, emenda=8)


FRANJA = f.anel(-62, 62, 5, 10.6, 6, var=.5, larg=5, ponta=.35)
TOPETE = [f.mecha(fi, k, w, abre=.3, sobe=sb, vira=vi, ponta=.7, cima=c) for fi, k, w, sb, vi, c in ((-34, 6.6, 5.2, 4, 22, 1), (-8, 6.4, 5.6, 5.4, 26, 1.4), (20, 6.6, 5.2, 4.6, 24, 1.2), (46, 7, 4.8, 2.6, 14, .8))]


def franja_reta(o, q, d, topo, x0, x1):
    """Franja cheia e reta, logo acima dos olhos."""
    if d > 2:
        return o
    ax = int((x0 + x1 + 1) / 2); olhos = f.olhos_de(q, d); frente = f.tecer(d, FRANJA, nuca=0, vol=-.2)[1]
    px = {(x + ax, y + topo): n for (x, y), n in frente.items() if 1 < y < 10 and (x + ax, y + topo) not in olhos and o.getpixel((x + ax, y + topo))[3]}
    return f.soltar(o, px, emenda=8)


def topete(o, q, d, topo, x0, x1):
    """A frente do cabelo penteada para cima e para o lado."""
    if d > 2:                                                          # de costas não aparece
        return o
    ax = int((x0 + x1 + 1) / 2); px = {(x + ax, y + topo): n for p in f.tecer(d, TOPETE, nuca=0, alto=-.4) for (x, y), n in p.items() if y < 4}
    return f.soltar(o, {p: n for p, n in px.items() if p[1] < topo + 2 or f.e_fio(o.getpixel(p))}, emenda=99)


def do_vilarejo(nome, *a):
    """Peças de cabelo que os moradores já usam."""
    def por(o, q, d, s):
        import moradores as mo
        peca = getattr(mo, nome); peca = peca(*a) if a else peca; return peca(o, d, 0, 0, s[1], int((s[2] + s[3] + 1) / 2))
    return por


PENTEADOS = [("Natural", None), ("Ondulado", lambda o, q, d, s: ondulado(o, d, *s[1:])), ("Espetado", lambda o, q, d, s: f.espetado(o, *s[1:], d)), ("Coque", lambda o, q, d, s: coque(o, q, d, *s[1:])), ("Rabo de cavalo", lambda o, q, d, s: f.rabo(o, q, d, 0, 0, *s[1:], 17)),
             ("Franja reta", lambda o, q, d, s: franja_reta(o, q, d, *s[1:])), ("Topete", lambda o, q, d, s: topete(o, q, d, *s[1:])), ("Coque baixo", do_vilarejo("coque_baixo")), ("Trança", do_vilarejo("tranca_no_ombro", -1, 13)), ("Maria-chiquinha", do_vilarejo("maria_chiquinha"))]


def carimbo(antes, depois, topo, meio):
    """Só o que mudou, em um quadro de 48x48 com o alto da cabeça em (24, 20)."""
    t = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    for y in range(Q):
        for x in range(Q):
            a, b = antes.getpixel((x, y)), depois.getpixel((x, y)); i, j = x - int(meio) + 24, y - topo + 20
            if b[3] and a != b and 0 <= i < 48 and 0 <= j < 48:
                t.putpixel((i, j), marcar_cor(b, "cabelo") if b[:3] in {tuple(k) for k in f.h.FIO} else b)
    return t


# ------------------------------------------------------------------ exportar
def parado(nome):
    q = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); q.alpha_composite(acoes.rot_heroi(nome), (14, 14)); return q


def onde_a_cabeca(folha, lado, codigos):
    """Para cada quadro: quanto o corpo andou, a vista e se está espelhado (1) ou deitado (2). Vista -1: sem cabeça à mostra."""
    px = folha.load(); o = []
    for l in range(folha.height // lado):
        for i in range(folha.width // lado):
            votos = {}
            for y in range(lado):
                for x in range(lado):
                    k = codigos.get(px[i * lado + x, l * lado + y][:3]) if px[i * lado + x, l * lado + y][3] else None
                    if k:
                        d, a, b = k
                        for h in ((d, 0, x - a, y - b), (d, 1, x + a, y - b), (d, 2, x + b, y - a)):
                            votos[h] = votos.get(h, 0) + 1
            if votos:
                (d, modo, dx, dy), n = max(votos.items(), key=lambda q: q[1]); o.append((dx, dy, d, modo) if n > 5 else (0, 0, -1, 0))
            else:
                o.append((0, 0, -1, 0))
    return o


def exportar(pasta, pasta_ui, pasta_dados):
    guia = Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA"); dados = {"looks": []}; pele, manga0 = list(acoes.PELE), list(acoes.MANGA)
    for n, iris in CORPOS:
        base = Image.open(f"{m.SAIDA}/{n}.png").convert("RGBA"); base = heroina.pentear_folha(base) if n == "heroi" else base; olhos = rosto.folha_olhos(base, guia, iris); fecha = rosto.piscar(olhos, guia); folhas, cabecas, tons = {}, {}, {}
        # andar, correr e piscar: cada quadro é um desenho próprio
        for nome, im, fonte in (("", olhos, guia), ("piscar", fecha, None)):
            s, lugar = Image.new("RGBA", im.size, (0, 0, 0, 0)), []
            for l in range(im.height // Q):
                for i in range(im.width // Q):
                    d = l % 5 if fonte else i; g = guia.crop((i * Q, l * Q, i * Q + Q, l * Q + Q)) if fonte else guia.crop((0, d * Q, Q, d * Q + Q)); caixa = (i * Q, l * Q, i * Q + Q, l * Q + Q); s.paste(marcar(im.crop(caixa), d, g), caixa[:2]); t, a, z = heroina.achar_cabeca(g); T, A, Z = heroina.achar_cabeca(parado(m.DIRECOES[d])); lugar.append((int((a + z + 1) / 2) - int((A + Z + 1) / 2), t - T, d, 0))
            folhas[nome], cabecas[nome] = s, lugar
        # golpes, trabalho, comida e derrota: o corpo parado passa pela marionete
        corpo, manga = heroina.corpo_do(n, iris); feitos, cod, codigos = {}, {}, {}
        def marcado(nome):
            if nome not in feitos:
                q = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); q.alpha_composite(corpo(nome), (14, 14)); feitos[nome] = marcar(q, m.DIRECOES.index(nome), parado(nome))
            return feitos[nome].crop((14, 14, 66, 66))
        def codificado(nome):
            if nome not in cod:
                marcado(nome); q = feitos[nome].copy(); d = m.DIRECOES.index(nome); topo = heroina.achar_cabeca(parado(nome))[0]
                for y in range(topo, topo + 9):
                    for x in range(Q):
                        p = q.getpixel((x, y))
                        if p[3] and PARTES[codigo(p)] == "cabelo":
                            k = (200 + d * 8, 60 + (x - 20) * 2, 40 + (y - 8) * 3); codigos[k] = (d, x, y); q.putpixel((x, y), k + (255,))
                cod[nome] = q
            return cod[nome].crop((14, 14, 66, 66))
        acoes.PELE[:] = [marcar_cor(p, "pele") for p in pele]; mg = [marcar_cor(p, "casaco") for p in (manga or manga0)]
        folhas["acoes"] = acoes.folha(marcado, mg); folhas.update(golpes.folhas(marcado, mg)); cabecas["acoes"] = onde_a_cabeca(acoes.folha(codificado, mg), Q, codigos)
        for k, s in golpes.folhas(codificado, mg).items():
            cabecas[k] = onde_a_cabeca(s, golpes.D, codigos)
        for nome in m.DIRECOES:
            colher(feitos[nome], tons)
        colher(folhas[""], tons); colher(folhas["piscar"], tons)
        tons["casaco"] |= {p[:3] for p in mg}; tons["pele"] |= {p[:3] for p in acoes.PELE}; tons["cabelo"] |= {marcar_cor(p, "cabelo")[:3] for p in f.h.FIO}; acoes.PELE[:] = pele
        corpo_todo = {p[:3] for s in (folhas[""], folhas["piscar"], *feitos.values()) for p in s.getdata() if p[3]} | {p[:3] for p in mg}
        for nome, s in folhas.items():
            s.save(f"{pasta}/{n}{'_' + nome if nome else ''}.png")
        tab = tabela(tons); inteiro = lambda p: p[0] << 16 | p[1] << 8 | p[2]
        # penteados e acessórios: cinco vistas lado a lado
        for lista, tipo in ((PENTEADOS, "cabelo"), (ACESSORIOS, "acessorio")):
            for k, (_, desenho) in enumerate(lista):
                if desenho:
                    s = Image.new("RGBA", (240, 48), (0, 0, 0, 0))
                    for d, nome in enumerate(m.DIRECOES):
                        q = feitos[nome]; g = parado(nome); topo, x0, x1 = heroina.achar_cabeca(g); meio = (x0 + x1 + 1) / 2; o = desenho(q.copy(), g, d, (f.partes(g, d)[0], topo, x0, x1)) if tipo == "cabelo" else desenho(q.copy(), d, topo, meio); s.paste(carimbo(q, o, topo, meio), (d * 48, 0))
                    s.save(f"{pasta}/{n}_{tipo}_{k}.png")
        cab = {}
        for d, nome in enumerate(m.DIRECOES):
            topo, x0, x1 = heroina.achar_cabeca(parado(nome)); cab[d] = (int((x0 + x1 + 1) / 2), topo)
        dados["looks"].append({"body": n, "bodyColors": sorted(inteiro(p) for p in corpo_todo), "headX": [cab[d][0] for d in range(5)], "headY": [cab[d][1] for d in range(5)],
                               "parts": [{"id": k, "from": [inteiro(p) for p in v["de"]], "options": [{"name": a, "to": [inteiro(p) for p in b]} for a, b in v["opcoes"]]} for k, v in tab.items()],
                               "sheets": [{"name": k, "heads": [x for q in v for x in q]} for k, v in cabecas.items()]})
    dados["hairs"], dados["accessories"] = [a for a, _ in PENTEADOS], [a for a, _ in ACESSORIOS]; json.dump(dados, open(f"{pasta_dados}/wardrobe.json", "w"), separators=(",", ":"))
    for n, folha in (("homem", "heroi"), ("mulher", "heroina")):
        Image.open(f"{pasta}/{folha}.png").crop((18, 13, 62, 67)).save(f"{pasta_ui}/escolha_{n}.png")
    return dados
