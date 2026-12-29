"""Do outro lado do espelho da casa da ponta: água rasa e preta, um círculo de espelhos e o degrau gasto no meio. É onde a Fellen luta.

Também desenha os rostos emprestados e o que cada um diz. FATOS manda na luta: em cada conjunto, a fala certa é a da marca que o jogador tem.
"""
import json
import math
import os
import random
import sys
from PIL import Image, ImageOps

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import moradores  # noqa: E402
import porto as po  # noqa: E402
import registro as rg  # noqa: E402
from ruinas import FERRO, LINHA, PEDRA, VELHO, b, c, contorno, elipse, pt, tela  # noqa: E402

W, H, TAU = 1024, 704, 2 * math.pi
CENTRO, RAIO = (512, 372), (424, 262)
CHAO = [c(x) for x in ("#24465a", "#1a3547", "#122735", "#0c1b27", "#07111a", "#040a10")]

# quem: [(marca, fala)] quando a verdade depende da escolha; (None, certa, errada) quando todo mundo viveu o mesmo
FATOS = {
    "garrick": [[("Escolha:marmita=minha", "Você ficou com a marmita grande."), ("Escolha:marmita=troca", "Você trocou a marmita comigo."), ("Escolha:marmita=meio", "Você dividiu a marmita no meio.")],
                [("Escolha:orgulho=falar", "Você me mandou falar com o Rowan."), ("Escolha:orgulho=balde", "Você pendurou o balde no gancho."), ("Escolha:orgulho=primeira", "Você perguntou da minha primeira peça.")]],
    "morgana": [[("Escolha:preco=cerca", "Você consertou o meu cercado."), ("Escolha:preco=mata", "Você me trouxe os chapéus-de-lua."), ("Escolha:preco=pressa", "Você saiu me devendo.")],
                [("Escolha:segredo=pai", "Você me contou do seu pai."), ("Escolha:segredo=lina", "Você me contou da janela da Lina."), ("Escolha:segredo=vinda", "Você me contou por que veio.")]],
    "marina": [[("Escolha:contava=sim", "Você disse que contava."), ("Escolha:contava=depende", "Você disse que dependia."), ("Escolha:contava=fez", "Você perguntou se eu fiz.")], [("", "O chá tinha sal."), ("!", "O chá estava doce.")]],
    "otavio": [[("Escolha:raiva=duas", "Você disse que eram duas raivas."), ("Escolha:raiva=hoje", "Você disse que ninguém obrigou ela."), ("Escolha:raiva=irmao", "Você me cobrou do meu irmão.")], [("", "A chave estava no meu bolso."), ("!", "A chave estava no barco.")]],
    "cecilia": [[("", "Vinte e dois anos guardando pão pra Rosa."), ("!", "Dez anos guardando pão pra Dalva.")], [("", "O meu bilhete falava do pão."), ("!", "O meu bilhete falava do poço.")]],
}
# o que ela repete do que ouviu no porto
ISCA = {"verdade": "O seu pai cortava o sete no meio.", "mentira": "O seu avô tocava sanfona pra mim."}
AVISOS = {"comeco": "FICA. TODO MUNDO QUE VOCÊ GOSTA ESTÁ AQUI.", "volta": "VOCÊ VOLTOU. NINGUÉM VOLTA.", "escuta": "NÃO OLHA A CARA. ESCUTA.", "errou": "ELA ERROU. E VOCÊ TAMBÉM.", "certo": "É VOCÊ.", "nome": "QUAL ERA O MEU?"}


def fundo():
    im = Image.new("RGBA", (W, H), c("#030508")); px = im.load(); n, n2 = b.ruido(1701, 30), b.ruido(1702, 6); cx, cy = CENTRO
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - cx) / RAIO[0], (y - cy) / RAIO[1])
            if d > 1.12: continue
            onda = math.sin(d * 46 + 2.2 * n(x, y)) * (1 - d * .5); k = 1.1 + d * 3.7 - onda * .42 + (n(x, y * 1.6) - .5) * 1.7 + (n2(x * .6, y * 2) - .5) * .8
            px[x, y] = CHAO[max(0, min(5, int(k)))]
            if onda > .86 and n2(x * .4, y * 2.4) > .60 and d < .94: px[x, y] = c("#3f7a88") if d < .5 else c("#2a5666")
    return im


def moldura(k):
    """Espelhos altos, cada um de um jeito, todos de frente. Dentro, uma silhueta parada. 74x118."""
    im = tela(80, 124); t = tela(80, 124); r = random.Random(1710 + k); reto = k % 2
    f = (lambda x, y: max(abs(x - 40) / 30, abs(y - 60) / 52)) if reto else (lambda x, y: math.hypot((x - 40) / 31, (y - 60) / 54))
    for y in range(4, 120):
        for x in range(4, 76):
            d = f(x, y)
            if d < 1: pt(t, x, y, VELHO[0 if x + y < 74 else 1 if x + y < 116 else 2] if d > .84 else po.AGUA[4] if (x - y * .4) % 31 > 5 else po.AGUA[3])
    im.alpha_composite(contorno(t))
    for y in range(44, 108):                                            # a silhueta: alguém que você quase reconhece
        mw = 6 if y < 56 else 4 if y < 60 else min(13, 5 + (y - 60) * .7)
        for x in range(int(40 - mw), int(40 + mw) + 1):
            if f(x, y) < .82: pt(im, x, y, c("#0a141c"))
    if k in (1, 4):                                                     # dois estão rachados
        x, y = 40, 60
        for i in range(34): pt(im, x, y, po.AGUA[1]); x += r.choice((-1, 0, 1, 1)); y += r.choice((0, 1, 1))
    return im


def degrau():
    """A pedra da porta dela, sozinha no meio do nada, funda de um lado. 96x34."""
    im = tela(96, 36); t = tela(96, 36)
    for x in range(8, 88):
        d = 7 * math.exp(-((x - 42) / 13) ** 2)
        for y in range(int(6 + d), 30): pt(t, x, y, PEDRA[0 if y < 9 + d else 1 if y < 20 else 2])
    im.alpha_composite(contorno(t)); return im


def copia(nome):
    """O rosto emprestado: igual em tudo, menos na água que escorre. O verdadeiro também escorre: a cara não serve de prova."""
    if nome == "morgana": q = Image.open(f"{m.SAIDA}/morgana.png").convert("RGBA").crop((0, 0, 80, 80))
    else: q = moradores.folha(nome).crop((0, 0, 80, 80))
    p = q.load(); r = random.Random(len(nome) * 7)
    for y in range(80):
        for x in range(80):
            if p[x, y][3]: k = p[x, y]; p[x, y] = (int(k[0] * .72), int(k[1] * .90), int(min(255, k[2] * .98 + 14)), 255)
    for _ in range(7):
        x = r.randrange(28, 52); y = next((y for y in range(20, 78) if p[x, y][3]), None)
        if y:
            for j in range(r.randrange(6, 16)):
                if y + 8 + j < 80 and p[x, y + 8 + j][3]: p[x, y + 8 + j] = po.AGUA[0]
    return q


def respingo(q):
    """A cópia desmancha: coluna de água que sobe e cai. 72x80."""
    im = tela(72, 80); r = random.Random(1730); g = q / 5
    for i in range(46):
        a, v = r.uniform(-1.1, 1.1), r.uniform(26, 62); x, y = 36 + math.sin(a) * v * g * 1.1, 70 - v * g * 1.5 + 74 * g * g * (.6 + r.random() * .5); s = max(1, int(5 * (1 - g) * r.uniform(.6, 1.2)))
        if y < 76: b.ret(im, int(x), int(y), s, s + 1, po.AGUA[r.choice((0, 1, 1, 2))])
    elipse(im, 36, 72, 10 + 22 * g, 3 + 4 * g, lambda i, j, e: po.AGUA[0] if .72 < e < 1 else None if q > 2 else po.AGUA[2]); return im


def lanca(q):
    """A água avisa em círculo (0 e 1) e sobe em ponta (2 a 4). 96x104."""
    im = tela(96, 104)
    if q < 2: elipse(im, 48, 82, 40, 18, lambda i, j, e: po.AGUA[0] if e > .90 else po.AGUA[1] if .62 < e < .70 and q else (po.AGUA[2][:3] + (120,))); return im
    alto = (0, 0, 46, 74, 30)[q]
    for dx, h, w in ((0, 1, 11), (-20, .62, 7), (21, .58, 7), (-9, .8, 7), (11, .76, 7)):
        for y in range(int(alto * h)):
            mw = w * (1 - y / (alto * h)) ** .8
            for x in range(int(-mw), int(mw) + 1): pt(im, 48 + dx + x, 84 - y, po.AGUA[0 if x < -mw * .4 else 1 if x < mw * .3 else 2])
    elipse(im, 48, 84, 36, 9, lambda i, j, e: po.AGUA[0] if e > .8 else po.AGUA[1] if e > .5 else None); return im


def tira(texto):
    """A frase em até duas linhas: três rostos lado a lado precisam caber na tela, com o que dizem."""
    import textwrap
    linhas = textwrap.wrap(texto, max(14, len(texto) // 2 + 3)) if len(texto) > 19 else [texto]; L = [rg.jd.frase(q) for q in linhas]; w, h = max(q.width for q in L) + 18, sum(q.height - 3 for q in L) + 12; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); n = b.ruido(len(texto) + 1490, 7)
    for y in range(h):
        for x in range(w):
            if 2 + n(x, y) * 3 < x < w - 2 - n(x + 60, y) * 3 and 1 + n(x, 9) * 3 < y < h - 1 - n(x, 40) * 3: im.putpixel((x, y), rg.PAPEL[0] if n(x * .7, y * .7) < .66 else rg.PAPEL[1])
    im = contorno(im); y = 4
    for q in L: im.alpha_composite(q, ((w - q.width) // 2, y)); y += q.height - 3
    return im


def falas():
    """Uma tira de papel por frase, e a tabela que diz qual vale."""
    tiras, tabela = {}, []
    for quem, grupos in FATOS.items():
        for g, grupo in enumerate(grupos):
            for i, (marca, texto) in enumerate(grupo): n = f"fala_{quem}_{g}_{i}"; tiras[n] = tira(texto); tabela.append({"who": quem, "group": f"{quem}{g}", "mark": marca, "line": n})
    for k, texto in ISCA.items(): tiras[f"isca_{k}"] = tira(texto)
    for k, texto in AVISOS.items(): tiras[f"luta_{k}"] = rg.aviso(texto)
    return tiras, tabela


ESPELHOS = [(i, int(CENTRO[0] + RAIO[0] * .92 * math.cos(a)), int(CENTRO[1] + RAIO[1] * .92 * math.sin(a))) for i, a in enumerate(math.radians(g) for g in (200, 232, 258, 282, 308, 340))]


def exportar(pasta, dados):
    os.makedirs(pasta, exist_ok=True); fundo().save(f"{pasta}/espelhos_fundo.png"); degrau().save(f"{pasta}/degrau.png"); [moldura(k).save(f"{pasta}/moldura{k}.png") for k in range(6)]; [respingo(q).save(f"{pasta}/respingo_{q}.png") for q in range(6)]; [lanca(q).save(f"{pasta}/lanca_{q}.png") for q in range(5)]; [copia(n).save(f"{pasta}/copia_{n}.png") for n in FATOS]
    tiras, tabela = falas(); [q.save(f"{pasta}/{n}.png") for n, q in tiras.items()]; cel = 16; cx, cy = CENTRO
    from regioes import Regiao
    fora = [[math.hypot((i * cel + 8 - cx) / RAIO[0], (j * cel + 8 - cy) / RAIO[1]) > .93 for i in range(W // cel)] for j in range(H // cel)]; solidos = [dict(zip(("x", "y", "width", "height"), k)) for k in Regiao.juntar(fora, cel)]; lista = lambda q: [{"name": n, "x": x, "baseY": y} for n, x, y in q]
    json.dump({"name": "espelhos", "width": W, "height": H, "solids": solidos, "objects": lista([("degrau", cx, cy + 14)] + [(f"moldura{i}", x, y + 20) for i, x, y in ESPELHOS]), "marks": lista([("entrada", cx, cy + 190), ("centro", cx, cy), ("fellen", cx, cy - 110)]), "facts": tabela}, open(dados, "w"), ensure_ascii=False)


def previa(pasta, saida):
    im = Image.open(f"{pasta}/espelhos_fundo.png"); poe = lambda n, x, y: (lambda q: im.alpha_composite(q, (int(x - q.width / 2), int(y - q.height + 6))))(Image.open(f"{pasta}/{n}.png").convert("RGBA"))
    for i, x, y in ESPELHOS: poe(f"moldura{i}", x, y + 20)
    poe("degrau", CENTRO[0], CENTRO[1] + 14)
    for (n, fala), (dx, dy) in zip((("garrick", "fala_garrick_0_2"), ("morgana", "fala_morgana_0_0"), ("marina", "fala_marina_1_1"), ("otavio", "isca_verdade"), ("cecilia", "fala_cecilia_0_0")), ((-190, -40), (0, -104), (190, -40), (-150, 110), (150, 110))): poe(f"copia_{n}", CENTRO[0] + dx, CENTRO[1] + dy); poe(fala, CENTRO[0] + dx, CENTRO[1] + dy - 62)
    im.alpha_composite(Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((14, 10, 66, 70)), (486, 380)); im.convert("RGB").save(saida)


if __name__ == "__main__":
    exportar(sys.argv[1], sys.argv[2]); previa(sys.argv[1], sys.argv[3])
